# instruction.md — Proyecto Backend FastAPI para Agente Asistente Tributario Autónomo con RAG, planificación y RL opcional

## 1. Propósito del documento

Este archivo contiene las instrucciones de desarrollo orientadas a **SDD — Spec Driven Development** para que un agente de programación implemente un backend en **Python + FastAPI** para un **Agente Asistente Tributario Autónomo**.

El sistema debe responder preguntas complejas de investigación fiscal en España, especialmente sobre IRPF, autónomos, deducciones, regímenes fiscales, gastos deducibles, riesgos y restricciones legales.

---

## 2. Objetivo funcional principal

Implementar un backend dockerizado que exponga una API REST con Swagger/OpenAPI capaz de:

1. Recibir un objetivo de investigación fiscal de alto nivel.
2. Descomponerlo en subtareas.
3. Planificar una estrategia de resolución.
4. Recuperar información relevante de un corpus documental usando RAG.
5. Razonar sobre la información recuperada.
6. Generar una respuesta final estructurada, explicando:
   - Supuestos usados.
   - Fuentes consultadas.
   - Razonamiento aplicado.
   - Recomendaciones.
   - Riesgos y restricciones legales.
7. Ejecutar el proceso en múltiples episodios.
8. Permitir retroalimentación del usuario para mejorar la estrategia de respuesta mediante un mecanismo opcional de aprendizaje por refuerzo simplificado.

---

## 3. Principios de diseño SDD

El desarrollo debe seguir el enfoque **Spec Driven Development**:

1. **Primero especificar, luego implementar.**
   - Antes de codificar una funcionalidad, debe existir una especificación clara de entradas, salidas, reglas de negocio y criterios de aceptación.

2. **Cada módulo debe tener contrato explícito.**
   - Usar modelos Pydantic para request/response.
   - Usar interfaces o clases abstractas para servicios principales.

3. **Cada endpoint debe tener definición completa.**
   - Método HTTP.
   - Ruta.
   - Request body.
   - Response body.
   - Errores esperados.
   - Casos de prueba mínimos.

4. **Cada decisión del agente debe ser trazable.**
   - Registrar plan inicial.
   - Registrar subtareas.
   - Registrar consultas RAG.
   - Registrar documentos recuperados.
   - Registrar respuesta final.
   - Registrar feedback.

5. **La solución debe ser extensible.**
   - El proveedor LLM debe ser intercambiable.
   - El vector store debe poder cambiarse sin afectar la API.
   - El mecanismo RL debe ser opcional y desacoplado.

---

## 4. Stack tecnológico obligatorio

### Backend

- Python 3.12+
- FastAPI
- Uvicorn
- Pydantic v2
- SQLAlchemy 2.x
- Alembic
- PostgreSQL
- Qdrant como vector database recomendado
- LangChain
- langchain-ollama
- langchain-qdrant
- pypdf o pymupdf para extracción de PDF
- httpx para descargas/documentos remotos
- pytest para pruebas
- ruff para linting
- mypy opcional para tipado estático

### LLM local

Usar **Ollama** como runtime local de modelos.

Modelo recomendado:

```bash
ollama pull qwen2.5:3b
```

Motivo:

- Es liviano.
- Tiene buen soporte multilingüe.
- Es adecuado para razonamiento general y generación en español.
- Funciona razonablemente bien en entornos locales con recursos moderados.

Modelo alternativo:

```bash
ollama pull llama3.2:3b
```

Modelo de embeddings recomendado:

```bash
ollama pull nomic-embed-text
```

---

## 5. Arquitectura general

La solución debe organizarse con una arquitectura limpia por capas:

```text
app/
  main.py
  core/
    config.py
    logging.py
    exceptions.py
    security.py
  api/
    v1/
      router.py
      endpoints/
        health.py
        documents.py
        research.py
        episodes.py
        feedback.py
        admin.py
  domain/
    entities/
      document.py
      chunk.py
      episode.py
      agent_step.py
      feedback.py
    value_objects/
      research_goal.py
      agent_action.py
      citation.py
    services/
      agent_service.py
      planning_service.py
      rag_service.py
      document_service.py
      feedback_service.py
      rl_policy_service.py
  application/
    use_cases/
      ingest_document.py
      run_research_episode.py
      submit_feedback.py
      get_episode_trace.py
      list_corpus_documents.py
  infrastructure/
    db/
      session.py
      base.py
      models.py
      repositories.py
      migrations/
    llm/
      ollama_client.py
      prompt_templates.py
    vectorstore/
      qdrant_client.py
      retriever.py
    loaders/
      pdf_loader.py
      web_pdf_downloader.py
    telemetry/
      trace_logger.py
  schemas/
    documents.py
    research.py
    episodes.py
    feedback.py
    common.py
  tests/
    unit/
    integration/
```

---

## 6. Patrones de diseño requeridos

Aplicar los siguientes patrones:

### 6.1 Repository Pattern

Usar repositorios para aislar el acceso a PostgreSQL.

Ejemplos:

- `DocumentRepository`
- `EpisodeRepository`
- `FeedbackRepository`
- `AgentStepRepository`

### 6.2 Service Layer

La lógica de negocio no debe estar en los endpoints.

Ejemplos:

- `DocumentService`
- `RagService`
- `PlanningService`
- `AgentService`
- `FeedbackService`
- `RLPolicyService`

### 6.3 Strategy Pattern

Usar estrategia para seleccionar acciones del agente.

Ejemplos de estrategias:

- `RetrieveStrategy`
- `SummarizeStrategy`
- `RefineAnswerStrategy`
- `StopStrategy`

### 6.4 Factory Pattern

Usar factory para crear clientes de LLM, embeddings y vector store.

Ejemplo:

```python
LLMFactory.create(provider="ollama", model="qwen2.5:3b")
VectorStoreFactory.create(provider="qdrant")
```

### 6.5 Dependency Injection

Usar dependencias de FastAPI para inyectar servicios y sesiones de base de datos.

---

## 7. Componentes funcionales principales

### 7.1 Módulo de ingesta documental

Debe permitir cargar documentos PDF oficiales al corpus.

Corpus inicial obligatorio:

1. Manual práctico de Renta 2024 — Tomo 1:
   - `https://sede.agenciatributaria.gob.es/static_files/Sede/Biblioteca/Manual/Practicos/IRPF/IRPF-2024/ManualRenta2024Tomo1_es_es.pdf`

2. Manual práctico de Renta 2024 — Deducciones autonómicas — Tomo 2:
   - `https://sede.agenciatributaria.gob.es/static_files/Sede/Biblioteca/Manual/Practicos/IRPF/IRPF-2024-Deducciones-autonomicas/ManualRenta2024Tomo2_es_es.pdf`

La ingesta debe:

1. Descargar el PDF si se proporciona URL.
2. Extraer texto.
3. Dividirlo en chunks.
4. Generar embeddings.
5. Guardar metadata en PostgreSQL.
6. Guardar vectores en Qdrant.
7. Mantener trazabilidad de fuente, página y fragmento.

Metadata mínima por chunk:

```json
{
  "document_id": "uuid",
  "source_url": "string",
  "title": "string",
  "page_number": 10,
  "chunk_index": 15,
  "text": "string",
  "created_at": "datetime"
}
```

---

### 7.2 Módulo RAG

Debe implementar recuperación aumentada por generación.

Flujo mínimo:

1. Recibir pregunta o subtarea.
2. Generar embedding de consulta.
3. Buscar chunks relevantes en Qdrant.
4. Aplicar top-k configurable.
5. Opcional: aplicar reranking simple por similitud o score.
6. Construir contexto con citas.
7. Enviar contexto al LLM.
8. Retornar respuesta parcial y fuentes.

Configuración recomendada:

```env
RAG_TOP_K=6
RAG_CHUNK_SIZE=1000
RAG_CHUNK_OVERLAP=150
RAG_MIN_SCORE=0.50
```

Reglas de calidad RAG:

- No inventar información no presente en el corpus.
- Si el corpus no contiene evidencia suficiente, responder que no hay base documental suficiente.
- Siempre devolver fuentes y páginas cuando sea posible.
- Separar claramente hechos, inferencias y recomendaciones.

---

### 7.3 Módulo de planificación del agente

El agente debe usar un ciclo de planificación/toma de decisiones.

Para cada objetivo de investigación:

1. Crear un plan inicial.
2. Dividir en subtareas.
3. Decidir acción para cada subtarea.
4. Recuperar evidencia.
5. Razonar sobre cada subtarea.
6. Consolidar respuesta final.
7. Evaluar si hace falta refinar.
8. Detenerse cuando la respuesta cumpla criterios mínimos.

Acciones permitidas del agente:

```text
PLAN
RETRIEVE
SUMMARIZE
REASON
REFINE
FINAL_ANSWER
STOP
```

Formato interno recomendado para cada paso:

```json
{
  "step_number": 1,
  "action": "RETRIEVE",
  "input": "Identificar régimen fiscal aplicable a autónomo en España",
  "output": "Fragmentos recuperados sobre actividades económicas e IRPF",
  "sources": [
    {
      "document_title": "Manual Renta 2024 Tomo 1",
      "page_number": 230,
      "score": 0.81
    }
  ],
  "reasoning_summary": "Se recuperan apartados sobre rendimientos de actividades económicas.",
  "created_at": "datetime"
}
```

No guardar cadenas de pensamiento privadas detalladas. Guardar únicamente un resumen de razonamiento seguro y auditable.

---

### 7.4 Módulo de respuesta final

La respuesta final debe seguir esta estructura:

```markdown
# Respuesta final

## 1. Resumen ejecutivo

## 2. Supuestos considerados

## 3. Descomposición de la tarea

## 4. Análisis tributario

## 5. Comparación de regímenes aplicables

## 6. Gastos potencialmente deducibles

## 7. Estrategias de optimización fiscal

## 8. Riesgos y restricciones legales

## 9. Fuentes utilizadas

## 10. Advertencia
Esta respuesta tiene finalidad informativa y no sustituye el asesoramiento profesional de un asesor fiscal o la consulta directa a la Agencia Tributaria.
```

---

### 7.5 Módulo RL opcional

Implementar un mecanismo simple de aprendizaje por refuerzo o adaptación basada en feedback.

No se requiere entrenar el modelo LLM.

El objetivo es adaptar decisiones del agente, por ejemplo:

- Número de chunks recuperados.
- Estrategia de búsqueda.
- Profundidad de planificación.
- Si se ejecuta o no fase de refinamiento.
- Plantilla de prompt usada.

Estrategia recomendada:

- Multi-Armed Bandit simple con epsilon-greedy.
- Recompensa basada en feedback del usuario.
- Guardar episodios y puntuaciones en PostgreSQL.

Ejemplo de recompensa:

```text
reward = user_rating + citation_quality_score + answer_completeness_score - hallucination_penalty
```

Escala propuesta:

```text
user_rating: 1 a 5
citation_quality_score: 0 a 1
answer_completeness_score: 0 a 1
hallucination_penalty: 0 a 2
```

Políticas posibles:

```json
{
  "policy_name": "deep_retrieval",
  "rag_top_k": 10,
  "planning_depth": 5,
  "refinement_enabled": true
}
```

```json
{
  "policy_name": "fast_answer",
  "rag_top_k": 4,
  "planning_depth": 3,
  "refinement_enabled": false
}
```

```json
{
  "policy_name": "balanced",
  "rag_top_k": 6,
  "planning_depth": 4,
  "refinement_enabled": true
}
```

---

## 8. Endpoints obligatorios

Todos los endpoints deben exponerse bajo el prefijo:

```text
/api/v1
```

FastAPI debe generar Swagger automáticamente en:

```text
/docs
```

Y OpenAPI JSON en:

```text
/openapi.json
```

---

### 8.1 Health check

#### GET `/api/v1/health`

Verifica si la API está activa.

Response:

```json
{
  "status": "ok",
  "service": "tax-agent-api",
  "version": "0.1.0"
}
```

---

### 8.2 Estado de dependencias

#### GET `/api/v1/health/dependencies`

Verifica conexión con PostgreSQL, Qdrant y Ollama.

Response:

```json
{
  "postgres": "ok",
  "qdrant": "ok",
  "ollama": "ok",
  "model": "qwen2.5:3b",
  "embedding_model": "nomic-embed-text"
}
```

---

### 8.3 Registrar documento desde URL

#### POST `/api/v1/documents/ingest-url`

Request:

```json
{
  "url": "https://sede.agenciatributaria.gob.es/static_files/Sede/Biblioteca/Manual/Practicos/IRPF/IRPF-2024/ManualRenta2024Tomo1_es_es.pdf",
  "title": "Manual Renta 2024 Tomo 1",
  "document_type": "pdf",
  "metadata": {
    "source": "Agencia Tributaria",
    "tax_year": "2024"
  }
}
```

Response:

```json
{
  "document_id": "uuid",
  "status": "indexed",
  "chunks_created": 1234
}
```

Errores:

- `400`: URL inválida.
- `409`: documento ya indexado.
- `500`: error de descarga, parseo o vectorización.

---

### 8.4 Subir documento PDF

#### POST `/api/v1/documents/upload`

Debe permitir subir un PDF mediante `multipart/form-data`.

Campos:

- `file`: PDF.
- `title`: título del documento.
- `metadata`: JSON opcional.

Response:

```json
{
  "document_id": "uuid",
  "status": "indexed",
  "chunks_created": 800
}
```

---

### 8.5 Listar documentos del corpus

#### GET `/api/v1/documents`

Response:

```json
{
  "items": [
    {
      "document_id": "uuid",
      "title": "Manual Renta 2024 Tomo 1",
      "source_url": "string",
      "chunks_count": 1234,
      "created_at": "datetime"
    }
  ]
}
```

---

### 8.6 Obtener detalle de documento

#### GET `/api/v1/documents/{document_id}`

Response:

```json
{
  "document_id": "uuid",
  "title": "Manual Renta 2024 Tomo 1",
  "source_url": "string",
  "metadata": {},
  "chunks_count": 1234,
  "created_at": "datetime"
}
```

---

### 8.7 Eliminar documento del corpus

#### DELETE `/api/v1/documents/{document_id}`

Debe eliminar metadata en PostgreSQL y vectores asociados en Qdrant.

Response:

```json
{
  "document_id": "uuid",
  "status": "deleted"
}
```

---

### 8.8 Ejecutar investigación autónoma

#### POST `/api/v1/research/run`

Endpoint principal del sistema.

Request:

```json
{
  "goal": "Analizar la situación fiscal de un ingeniero de software autónomo en España, comparar los regímenes fiscales aplicables, identificar gastos deducibles y proponer estrategias de optimización fiscal, incluyendo riesgos y restricciones legales.",
  "tax_year": "2024",
  "autonomous_mode": true,
  "max_steps": 8,
  "policy_name": "balanced",
  "include_sources": true
}
```

Response:

```json
{
  "episode_id": "uuid",
  "goal": "string",
  "status": "completed",
  "plan": [
    "Identificar perfil fiscal del contribuyente",
    "Determinar regímenes fiscales aplicables",
    "Analizar gastos deducibles",
    "Identificar riesgos legales",
    "Generar recomendaciones"
  ],
  "final_answer": "markdown string",
  "sources": [
    {
      "document_title": "Manual Renta 2024 Tomo 1",
      "page_number": 230,
      "chunk_id": "uuid",
      "score": 0.82
    }
  ],
  "steps_executed": 7,
  "policy_used": "balanced"
}
```

Errores:

- `400`: objetivo vacío o inválido.
- `422`: parámetros fuera de rango.
- `500`: error en LLM, RAG o base de datos.

---

### 8.9 Consulta RAG directa

#### POST `/api/v1/research/query`

Permite hacer una pregunta directa contra el corpus sin ciclo completo de agente.

Request:

```json
{
  "question": "¿Qué gastos puede deducir un autónomo en estimación directa?",
  "top_k": 6,
  "include_sources": true
}
```

Response:

```json
{
  "answer": "string",
  "sources": [
    {
      "document_title": "Manual Renta 2024 Tomo 1",
      "page_number": 315,
      "score": 0.79
    }
  ]
}
```

---

### 8.10 Listar episodios

#### GET `/api/v1/episodes`

Query params:

- `limit`: número máximo de resultados.
- `offset`: paginación.

Response:

```json
{
  "items": [
    {
      "episode_id": "uuid",
      "goal": "string",
      "status": "completed",
      "policy_used": "balanced",
      "created_at": "datetime"
    }
  ],
  "total": 1
}
```

---

### 8.11 Obtener traza de episodio

#### GET `/api/v1/episodes/{episode_id}`

Response:

```json
{
  "episode_id": "uuid",
  "goal": "string",
  "status": "completed",
  "plan": [],
  "steps": [
    {
      "step_number": 1,
      "action": "PLAN",
      "input": "string",
      "output": "string",
      "reasoning_summary": "string",
      "sources": []
    }
  ],
  "final_answer": "markdown string",
  "created_at": "datetime"
}
```

---

### 8.12 Enviar feedback de episodio

#### POST `/api/v1/feedback`

Request:

```json
{
  "episode_id": "uuid",
  "rating": 5,
  "comments": "La respuesta fue clara, pero faltó explicar mejor los riesgos de deducir gastos mixtos.",
  "is_answer_useful": true,
  "detected_hallucination": false
}
```

Response:

```json
{
  "feedback_id": "uuid",
  "episode_id": "uuid",
  "reward": 5.8,
  "policy_updated": true
}
```

---

### 8.13 Consultar políticas RL

#### GET `/api/v1/admin/policies`

Response:

```json
{
  "items": [
    {
      "policy_name": "balanced",
      "average_reward": 4.7,
      "times_used": 20,
      "parameters": {
        "rag_top_k": 6,
        "planning_depth": 4,
        "refinement_enabled": true
      }
    }
  ]
}
```

---

### 8.14 Reiniciar estadísticas RL

#### POST `/api/v1/admin/policies/reset`

Request:

```json
{
  "confirm": true
}
```

Response:

```json
{
  "status": "reset_completed"
}
```

---

## 9. Modelos de datos principales

### 9.1 Document

```python
class Document(Base):
    id: UUID
    title: str
    source_url: str | None
    document_type: str
    metadata: dict
    chunks_count: int
    created_at: datetime
```

### 9.2 DocumentChunk

```python
class DocumentChunk(Base):
    id: UUID
    document_id: UUID
    page_number: int | None
    chunk_index: int
    text: str
    vector_id: str
    created_at: datetime
```

### 9.3 Episode

```python
class Episode(Base):
    id: UUID
    goal: str
    status: str
    policy_used: str
    plan: list[str]
    final_answer: str | None
    created_at: datetime
    completed_at: datetime | None
```

### 9.4 AgentStep

```python
class AgentStep(Base):
    id: UUID
    episode_id: UUID
    step_number: int
    action: str
    input_text: str
    output_text: str
    reasoning_summary: str
    sources: list[dict]
    created_at: datetime
```

### 9.5 Feedback

```python
class Feedback(Base):
    id: UUID
    episode_id: UUID
    rating: int
    comments: str | None
    is_answer_useful: bool
    detected_hallucination: bool
    reward: float
    created_at: datetime
```

### 9.6 PolicyStats

```python
class PolicyStats(Base):
    id: UUID
    policy_name: str
    parameters: dict
    times_used: int
    total_reward: float
    average_reward: float
    updated_at: datetime
```

---

## 10. Prompts base

### 10.1 Prompt de planificación

```text
Eres un agente tributario autónomo especializado en fiscalidad española.

Recibes un objetivo de investigación de alto nivel.
Tu tarea es dividirlo en subtareas concretas, ordenadas y accionables.

Objetivo:
{goal}

Devuelve únicamente una lista JSON con subtareas.
Cada subtarea debe ser específica, verificable y relacionada con el objetivo fiscal.
```

### 10.2 Prompt RAG

```text
Eres un asistente tributario especializado en España.
Responde únicamente usando el contexto documental proporcionado.

Pregunta:
{question}

Contexto:
{context}

Instrucciones:
- No inventes información.
- Si el contexto no es suficiente, dilo claramente.
- Diferencia hechos, inferencias y recomendaciones.
- Incluye referencias a documento y página si están disponibles.
- Usa español claro y profesional.
```

### 10.3 Prompt de respuesta final

```text
Eres un agente tributario autónomo.
Consolida los análisis parciales en una respuesta final estructurada.

Objetivo original:
{goal}

Plan ejecutado:
{plan}

Análisis parciales:
{partial_answers}

Fuentes:
{sources}

La respuesta final debe incluir:
1. Resumen ejecutivo.
2. Supuestos.
3. Análisis tributario.
4. Comparación de regímenes.
5. Gastos deducibles.
6. Estrategias de optimización fiscal.
7. Riesgos y restricciones legales.
8. Fuentes consultadas.
9. Advertencia de que no sustituye asesoramiento fiscal profesional.
```

---

## 11. Configuración por variables de entorno

Crear `.env.example`:

```env
APP_NAME=tax-agent-api
APP_ENV=local
APP_VERSION=0.1.0
API_PREFIX=/api/v1

POSTGRES_HOST=postgres
POSTGRES_PORT=5432
POSTGRES_DB=tax_agent
POSTGRES_USER=tax_agent
POSTGRES_PASSWORD=tax_agent_password
DATABASE_URL=postgresql+psycopg://tax_agent:tax_agent_password@postgres:5432/tax_agent

QDRANT_HOST=qdrant
QDRANT_PORT=6333
QDRANT_COLLECTION=tax_documents

OLLAMA_BASE_URL=http://ollama:11434
OLLAMA_MODEL=qwen2.5:3b
OLLAMA_EMBEDDING_MODEL=nomic-embed-text

RAG_TOP_K=6
RAG_CHUNK_SIZE=1000
RAG_CHUNK_OVERLAP=150
RAG_MIN_SCORE=0.50

AGENT_MAX_STEPS=8
AGENT_DEFAULT_POLICY=balanced
RL_ENABLED=true
```

---

## 12. Dockerización

El proyecto debe ejecutarse completamente con Docker Compose.

Servicios mínimos:

1. `api`: backend FastAPI.
2. `postgres`: base de datos relacional.
3. `qdrant`: base vectorial.
4. `ollama`: runtime local de modelos.

### 12.1 Dockerfile recomendado

```dockerfile
FROM python:3.12-slim

WORKDIR /app

ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    curl \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

EXPOSE 8000

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000", "--reload"]
```

### 12.2 docker-compose.yml recomendado

```yaml
services:
  api:
    build: .
    container_name: tax_agent_api
    ports:
      - "8000:8000"
    env_file:
      - .env
    depends_on:
      - postgres
      - qdrant
      - ollama
    volumes:
      - .:/app

  postgres:
    image: postgres:16
    container_name: tax_agent_postgres
    environment:
      POSTGRES_DB: tax_agent
      POSTGRES_USER: tax_agent
      POSTGRES_PASSWORD: tax_agent_password
    ports:
      - "5432:5432"
    volumes:
      - postgres_data:/var/lib/postgresql/data

  qdrant:
    image: qdrant/qdrant:latest
    container_name: tax_agent_qdrant
    ports:
      - "6333:6333"
    volumes:
      - qdrant_data:/qdrant/storage

  ollama:
    image: ollama/ollama:latest
    container_name: tax_agent_ollama
    ports:
      - "11434:11434"
    volumes:
      - ollama_data:/root/.ollama

volumes:
  postgres_data:
  qdrant_data:
  ollama_data:
```

### 12.3 Comandos iniciales

```bash
docker compose up -d
```

Cargar modelos:

```bash
docker exec -it tax_agent_ollama ollama pull qwen2.5:3b
docker exec -it tax_agent_ollama ollama pull nomic-embed-text
```

Ejecutar migraciones:

```bash
docker compose exec api alembic upgrade head
```

Abrir Swagger:

```text
http://localhost:8000/docs
```

---

## 13. Requisitos de calidad

### 13.1 Calidad de código

- Usar tipado en funciones públicas.
- No colocar lógica de negocio en routers.
- No usar variables globales mutables para estado crítico.
- Separar schemas, entidades, repositorios y servicios.
- Implementar manejo centralizado de errores.
- Usar logging estructurado.

### 13.2 Seguridad

- Validar URLs antes de descargar documentos.
- Limitar tamaño máximo de PDFs.
- No ejecutar código contenido en documentos.
- No permitir rutas locales arbitrarias desde la API.
- Añadir CORS configurable.
- Preparar autenticación futura aunque no sea obligatoria en la primera versión.

### 13.3 Respuestas legales/fiscales

Cada respuesta final debe incluir una advertencia:

```text
Esta respuesta es informativa y se basa en el corpus documental disponible. No sustituye el asesoramiento profesional de un asesor fiscal ni la consulta directa a la Agencia Tributaria.
```

### 13.4 Observabilidad

Guardar por episodio:

- Objetivo original.
- Plan generado.
- Acciones ejecutadas.
- Chunks recuperados.
- Respuesta final.
- Política usada.
- Feedback recibido.
- Reward calculado.

---

## 14. Pruebas mínimas requeridas

### 14.1 Unit tests

Crear pruebas para:

- Chunking de PDFs.
- Cálculo de reward.
- Selección de política RL.
- Construcción de prompts.
- Validación de request schemas.

### 14.2 Integration tests

Crear pruebas para:

- Ingesta de documento desde URL.
- Consulta RAG directa.
- Ejecución de investigación autónoma.
- Registro de episodio.
- Envío de feedback.

### 14.3 Contract tests de API

Validar que los endpoints devuelven los modelos esperados.

---

## 15. Criterios de aceptación

El proyecto se considera completado cuando:

1. `docker compose up -d` levanta todos los servicios.
2. Swagger está disponible en `http://localhost:8000/docs`.
3. Se pueden descargar e indexar los dos PDFs oficiales de IRPF 2024.
4. El endpoint `/api/v1/research/query` responde preguntas usando RAG.
5. El endpoint `/api/v1/research/run` ejecuta un ciclo autónomo con planificación, recuperación, razonamiento y respuesta final.
6. Cada investigación queda registrada como episodio.
7. Se puede consultar la traza de un episodio.
8. Se puede enviar feedback del usuario.
9. El mecanismo RL opcional ajusta o registra estadísticas por política.
10. Las respuestas incluyen fuentes y advertencia fiscal.
11. Existen pruebas unitarias e integración mínimas.
12. El código está organizado por capas y no concentra lógica en los routers.

---

## 16. Roadmap de implementación recomendado para el agente de programación

### Fase 1 — Base del proyecto

1. Crear estructura del proyecto.
2. Configurar FastAPI.
3. Configurar settings con Pydantic.
4. Crear Dockerfile y docker-compose.
5. Crear endpoint de health.
6. Configurar PostgreSQL y Alembic.

### Fase 2 — Corpus documental

1. Crear modelo `Document`.
2. Crear modelo `DocumentChunk`.
3. Implementar descarga de PDF.
4. Implementar extracción de texto.
5. Implementar chunking.
6. Implementar embeddings con Ollama.
7. Guardar vectores en Qdrant.
8. Crear endpoints de documentos.

### Fase 3 — RAG

1. Implementar retriever.
2. Implementar prompt RAG.
3. Integrar LangChain con Ollama.
4. Crear endpoint `/research/query`.
5. Devolver fuentes.

### Fase 4 — Agente autónomo

1. Crear `PlanningService`.
2. Crear `AgentService`.
3. Implementar acciones `PLAN`, `RETRIEVE`, `REASON`, `REFINE`, `FINAL_ANSWER`, `STOP`.
4. Registrar episodios y pasos.
5. Crear endpoint `/research/run`.

### Fase 5 — Feedback y RL opcional

1. Crear modelo `Feedback`.
2. Crear modelo `PolicyStats`.
3. Implementar cálculo de reward.
4. Implementar selección epsilon-greedy.
5. Crear endpoints de feedback y políticas.

### Fase 6 — Calidad y documentación

1. Añadir pruebas.
2. Añadir README.md.
3. Añadir ejemplos de uso con curl.
4. Revisar Swagger.
5. Validar criterios de aceptación.

---

## 17. Ejemplos de uso con curl

### 17.1 Ingestar documento oficial

```bash
curl -X POST http://localhost:8000/api/v1/documents/ingest-url \
  -H "Content-Type: application/json" \
  -d '{
    "url": "https://sede.agenciatributaria.gob.es/static_files/Sede/Biblioteca/Manual/Practicos/IRPF/IRPF-2024/ManualRenta2024Tomo1_es_es.pdf",
    "title": "Manual Renta 2024 Tomo 1",
    "document_type": "pdf",
    "metadata": {
      "source": "Agencia Tributaria",
      "tax_year": "2024"
    }
  }'
```

### 17.2 Hacer consulta RAG directa

```bash
curl -X POST http://localhost:8000/api/v1/research/query \
  -H "Content-Type: application/json" \
  -d '{
    "question": "¿Qué gastos puede deducir un autónomo en estimación directa?",
    "top_k": 6,
    "include_sources": true
  }'
```

### 17.3 Ejecutar investigación autónoma

```bash
curl -X POST http://localhost:8000/api/v1/research/run \
  -H "Content-Type: application/json" \
  -d '{
    "goal": "Analizar la situación fiscal de un ingeniero de software autónomo en España, comparar los regímenes fiscales aplicables, identificar gastos deducibles y proponer estrategias de optimización fiscal, incluyendo riesgos y restricciones legales.",
    "tax_year": "2024",
    "autonomous_mode": true,
    "max_steps": 8,
    "policy_name": "balanced",
    "include_sources": true
  }'
```

---

## 18. Definition of Done

El agente de programación debe entregar:

1. Código fuente completo.
2. Dockerfile.
3. docker-compose.yml.
4. `.env.example`.
5. Migraciones Alembic.
6. Endpoints funcionales.
7. Swagger operativo.
8. Pruebas mínimas.
9. README.md.
10. Scripts o instrucciones para cargar modelos Ollama.
11. Scripts o endpoints para ingestar corpus inicial.
12. Evidencia de que el agente ejecuta al menos un episodio completo.

---

## 19. Consideraciones futuras

Estas funciones no son obligatorias en la primera versión, pero deben dejarse preparadas arquitectónicamente:

1. Autenticación JWT.
2. Interfaz frontend.
3. Soporte multiusuario.
4. Versionado de corpus por año fiscal.
5. Evaluación automática de calidad de respuestas.
6. Reranking avanzado.
7. Integración con fuentes públicas adicionales.
8. Exportación de respuesta a PDF o Word.
9. Métricas Prometheus.
10. Panel de administración.

---

## 20. Instrucción final para el agente de programación

Implementa el proyecto de forma incremental siguiendo las fases definidas. No saltes directamente a la lógica del agente sin tener primero funcionando:

1. API base.
2. Docker Compose.
3. Base de datos.
4. Ingesta documental.
5. Vector store.
6. RAG directo.

Después implementa el ciclo autónomo del agente, la trazabilidad de episodios y finalmente el feedback/RL opcional.

El código debe ser claro, modular, testeable y preparado para evolucionar.
