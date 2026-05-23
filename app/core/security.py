from urllib.parse import urlparse

from app.core.exceptions import DomainError


def validate_remote_pdf_url(url: str) -> None:
    parsed = urlparse(url)
    if parsed.scheme not in {"http", "https"} or not parsed.netloc:
        raise DomainError("URL inválida.", status_code=400)
    if not parsed.path.lower().endswith(".pdf"):
        raise DomainError("La URL debe apuntar a un PDF.", status_code=400)
