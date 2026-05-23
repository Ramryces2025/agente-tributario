from app.core.config import Settings
from app.infrastructure.llm.ollama_client import OllamaClient
from app.infrastructure.llm.prompt_templates import FINAL_ANSWER_PROMPT, PLANNING_PROMPT, RAG_PROMPT


def test_prompt_templates_include_required_sections() -> None:
    assert "{goal}" in PLANNING_PROMPT
    assert "{question}" in RAG_PROMPT
    assert "Riesgos y restricciones legales" in FINAL_ANSWER_PROMPT


def test_ollama_plan_parser_ignores_json_brackets_and_code_fences() -> None:
    client = OllamaClient.__new__(OllamaClient)
    client.settings = Settings(DATABASE_URL="sqlite:///:memory:")
    parsed = client._extract_string_list(
        """```json
[
  "Identificar perfil fiscal",
  "Analizar gastos deducibles"
]
```"""
    )

    assert parsed == ["Identificar perfil fiscal", "Analizar gastos deducibles"]
