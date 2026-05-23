from collections import OrderedDict

from sqlalchemy.orm import Session

from app.core.config import Settings
from app.domain.services.agent_service import AgentService
from app.domain.value_objects.agent_action import AgentAction
from app.infrastructure.db.repositories import EpisodeRepository
from app.infrastructure.llm.ollama_client import OllamaClient
from app.infrastructure.llm.prompt_templates import FINAL_ANSWER_PROMPT, PLANNING_PROMPT, RAG_PROMPT
from app.infrastructure.telemetry.trace_logger import log_episode_event
from app.infrastructure.vectorstore.retriever import QdrantRetriever
from app.schemas.research import RagQueryRequest, ResearchRunRequest, ResearchRunResponse, ResearchSource
from app.application.use_cases.submit_feedback import PolicyService
from app.infrastructure.llm.ollama_client import EmbeddingsFactory


class LangChainPlanningService:
    def __init__(self, settings: Settings) -> None:
        self.client = OllamaClient(settings)

    def create_plan(self, goal: str) -> list[str]:
        plan = self.client.invoke_json_list(PLANNING_PROMPT.format(goal=goal))
        filtered = [item for item in plan if len(item.strip()) >= 5]
        if filtered:
            return filtered
        return [
            "Identificar el perfil fiscal y los supuestos relevantes del contribuyente",
            "Determinar los regimenes fiscales aplicables al caso",
            "Analizar gastos potencialmente deducibles con base documental",
            "Evaluar riesgos y restricciones legales de las deducciones propuestas",
            "Consolidar recomendaciones fiscales y advertencias finales",
        ]


class LangChainRagService:
    def __init__(self, settings: Settings) -> None:
        self.settings = settings
        self.client = OllamaClient(settings)
        self.embeddings = EmbeddingsFactory.create(settings)
        self.retriever = QdrantRetriever(settings)

    def answer_question(self, payload: RagQueryRequest):
        top_k = payload.top_k or self.settings.rag_top_k
        query_vector = self.embeddings.embed_query(payload.question)
        chunks = self.retriever.search(query_vector, top_k)
        context = "\n\n".join(
            f"[{item.document_title} | página {item.page_number}] {item.text}"
            for item in chunks
        )
        if not context:
            answer = "No hay base documental suficiente en el corpus para responder con seguridad."
            return {"answer": answer, "sources": []}
        answer = self.client.invoke_text(RAG_PROMPT.format(question=payload.question, context=context))
        sources = [
            ResearchSource(
                document_title=item.document_title,
                page_number=item.page_number,
                chunk_id=item.chunk_id,
                score=item.score,
            )
            for item in chunks
        ]
        return {"answer": answer, "sources": sources}


class AutonomousAgentService(AgentService):
    def __init__(self, db: Session, settings: Settings) -> None:
        self.db = db
        self.settings = settings
        self.episodes = EpisodeRepository(db)
        self.policy_service = PolicyService(db, settings)
        self.planning_service = LangChainPlanningService(settings)
        self.rag_service = LangChainRagService(settings)
        self.client = OllamaClient(settings)

    def run(self, payload: ResearchRunRequest) -> ResearchRunResponse:
        policy = self.policy_service.choose_policy(payload.policy_name)
        plan = self.planning_service.create_plan(payload.goal)
        episode = self.episodes.create(
            goal=payload.goal,
            status="running",
            policy_used=policy["policy_name"],
            plan=plan,
        )
        log_episode_event("episode_started", {"episode_id": str(episode.id), "policy": policy["policy_name"]})

        partial_answers: list[str] = []
        all_sources: list[ResearchSource] = []
        max_steps = min(payload.max_steps, self.settings.agent_max_steps)

        self._record_step(
            episode_id=episode.id,
            step_number=1,
            action=AgentAction.PLAN.value,
            input_text=payload.goal,
            output_text="\n".join(plan),
            reasoning_summary="Se descompone el objetivo en subtareas auditables.",
            sources=[],
        )

        step_number = 2
        for subtask in plan[: max_steps - 2]:
            rag_response = self.rag_service.answer_question(
                RagQueryRequest(question=subtask, top_k=policy["rag_top_k"], include_sources=True)
            )
            partial_answers.append(f"### {subtask}\n{rag_response['answer']}")
            all_sources.extend(rag_response["sources"])
            self._record_step(
                episode_id=episode.id,
                step_number=step_number,
                action=AgentAction.RETRIEVE.value,
                input_text=subtask,
                output_text=rag_response["answer"],
                reasoning_summary="Se recupera evidencia del corpus y se sintetiza para la subtarea.",
                sources=[source.model_dump(mode="json") for source in rag_response["sources"]],
            )
            step_number += 1

        deduped_sources = list(
            OrderedDict(
                (
                    (
                        f"{source.document_title}:{source.page_number}:{source.chunk_id}",
                        source,
                    )
                    for source in all_sources
                )
            ).values()
        )

        final_answer = self.client.invoke_text(
            FINAL_ANSWER_PROMPT.format(
                goal=payload.goal,
                plan="\n".join(f"- {item}" for item in plan),
                partial_answers="\n\n".join(partial_answers)
                or "No hubo evidencia suficiente para desarrollar análisis parciales.",
                sources="\n".join(
                    f"- {source.document_title}, página {source.page_number}, score={source.score}"
                    for source in deduped_sources
                ),
            )
        )

        if "no sustituye" not in final_answer.lower():
            final_answer += (
                "\n\nAdvertencia: Esta respuesta es informativa y se basa en el corpus documental disponible. "
                "No sustituye el asesoramiento profesional de un asesor fiscal ni la consulta directa a la Agencia Tributaria."
            )

        self._record_step(
            episode_id=episode.id,
            step_number=step_number,
            action=AgentAction.FINAL_ANSWER.value,
            input_text=payload.goal,
            output_text=final_answer,
            reasoning_summary="Se consolida una respuesta final estructurada con fuentes y advertencia.",
            sources=[source.model_dump(mode="json") for source in deduped_sources],
        )

        self.episodes.finalize(episode, final_answer=final_answer, status="completed")
        self.db.commit()
        return ResearchRunResponse(
            episode_id=episode.id,
            goal=payload.goal,
            status="completed",
            plan=plan,
            final_answer=final_answer,
            sources=deduped_sources if payload.include_sources else [],
            steps_executed=step_number,
            policy_used=policy["policy_name"],
        )

    def _record_step(self, **kwargs) -> None:
        self.episodes.add_step(**kwargs)
