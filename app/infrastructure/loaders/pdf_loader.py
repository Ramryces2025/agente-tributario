from dataclasses import dataclass
from io import BytesIO


@dataclass(slots=True)
class ExtractedPage:
    page_number: int
    text: str


class PDFLoader:
    def extract_pages(self, content: bytes) -> list[ExtractedPage]:
        from pypdf import PdfReader

        reader = PdfReader(BytesIO(content))
        pages: list[ExtractedPage] = []
        for index, page in enumerate(reader.pages, start=1):
            text = (page.extract_text() or "").strip()
            if text:
                pages.append(ExtractedPage(page_number=index, text=text))
        return pages

    def chunk_pages(self, pages: list[ExtractedPage], chunk_size: int, chunk_overlap: int) -> list[dict]:
        chunks: list[dict] = []
        chunk_index = 0
        for page in pages:
            for part in self._split_text(page.text, chunk_size, chunk_overlap):
                if not part.strip():
                    continue
                chunks.append(
                    {
                        "page_number": page.page_number,
                        "chunk_index": chunk_index,
                        "text": part.strip(),
                    }
                )
                chunk_index += 1
        return chunks

    def _split_text(self, text: str, chunk_size: int, chunk_overlap: int) -> list[str]:
        try:
            from langchain_text_splitters import RecursiveCharacterTextSplitter

            splitter = RecursiveCharacterTextSplitter(
                chunk_size=chunk_size,
                chunk_overlap=chunk_overlap,
            )
            return splitter.split_text(text)
        except ModuleNotFoundError:
            if len(text) <= chunk_size:
                return [text]
            parts: list[str] = []
            start = 0
            step = max(chunk_size - chunk_overlap, 1)
            while start < len(text):
                parts.append(text[start : start + chunk_size])
                start += step
            return parts
