import json
import re
from typing import Any

import httpx

from app.core.config import Settings
from app.core.exceptions import DomainError


class LLMFactory:
    @staticmethod
    def create(settings: Settings):
        from langchain_ollama import ChatOllama

        return ChatOllama(
            model=settings.ollama_model,
            base_url=settings.ollama_base_url,
            temperature=0.1,
        )


class EmbeddingsFactory:
    @staticmethod
    def create(settings: Settings):
        from langchain_ollama import OllamaEmbeddings

        return OllamaEmbeddings(
            model=settings.ollama_embedding_model,
            base_url=settings.ollama_base_url,
        )


class OllamaClient:
    def __init__(self, settings: Settings) -> None:
        self.settings = settings
        self.chat = LLMFactory.create(settings)

    def healthcheck(self) -> str:
        try:
            response = httpx.get(f"{self.settings.ollama_base_url}/api/tags", timeout=10)
            response.raise_for_status()
            return "ok"
        except Exception:
            return "error"

    def invoke_text(self, prompt: str) -> str:
        from langchain_core.messages import HumanMessage

        result = self.chat.invoke([HumanMessage(content=prompt)])
        return str(result.content).strip()

    def invoke_json_list(self, prompt: str) -> list[str]:
        content = self.invoke_text(prompt)
        parsed = self._extract_string_list(content)
        if parsed:
            return parsed[:5]
        raise DomainError("No se pudo generar un plan valido desde el LLM.", status_code=500)

    def _extract_string_list(self, content: str) -> list[str]:
        candidates = [content.strip(), self._strip_code_fences(content)]

        json_match = re.search(r"\[[\s\S]*\]", content)
        if json_match:
            candidates.append(json_match.group(0).strip())

        for candidate in candidates:
            if not candidate:
                continue
            try:
                parsed: Any = json.loads(candidate)
            except json.JSONDecodeError:
                continue
            if isinstance(parsed, list):
                cleaned = self._normalize_plan_items(parsed)
                if cleaned:
                    return cleaned

        return self._normalize_plan_items(content.splitlines())

    def _strip_code_fences(self, content: str) -> str:
        stripped = content.strip()
        if stripped.startswith("```") and stripped.endswith("```"):
            lines = stripped.splitlines()
            if len(lines) >= 3:
                return "\n".join(lines[1:-1]).strip()
        return stripped

    def _normalize_plan_items(self, items: list[Any]) -> list[str]:
        cleaned: list[str] = []
        for item in items:
            if not isinstance(item, str):
                continue
            text = item.strip()
            text = re.sub(r"^[-*]\s*", "", text)
            text = re.sub(r"^\d+[\).\-\s]+", "", text)
            text = text.strip().strip('"').strip("'").strip(",")
            if len(text) < 5:
                continue
            if text in {"[", "]"}:
                continue
            cleaned.append(text)
        return cleaned
