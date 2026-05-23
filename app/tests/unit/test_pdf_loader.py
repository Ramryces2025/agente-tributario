from app.infrastructure.loaders.pdf_loader import ExtractedPage, PDFLoader


def test_chunk_pages_preserves_page_numbers() -> None:
    loader = PDFLoader()
    pages = [
        ExtractedPage(page_number=1, text="A" * 1200),
        ExtractedPage(page_number=2, text="B" * 500),
    ]

    chunks = loader.chunk_pages(pages, chunk_size=400, chunk_overlap=50)

    assert len(chunks) >= 4
    assert chunks[0]["page_number"] == 1
    assert chunks[-1]["page_number"] == 2
    assert chunks[0]["chunk_index"] == 0
