import httpx

from app.core.exceptions import DomainError


class WebPDFDownloader:
    def __init__(self, max_size_mb: int) -> None:
        self.max_size_bytes = max_size_mb * 1024 * 1024

    def download(self, url: str) -> bytes:
        with httpx.Client(timeout=60, follow_redirects=True) as client:
            response = client.get(url)
            response.raise_for_status()
            content_type = response.headers.get("content-type", "")
            if "pdf" not in content_type.lower() and not url.lower().endswith(".pdf"):
                raise DomainError("El recurso descargado no es un PDF.", status_code=400)
            data = response.content
            if len(data) > self.max_size_bytes:
                raise DomainError("El PDF supera el tamaño máximo permitido.", status_code=400)
            return data
