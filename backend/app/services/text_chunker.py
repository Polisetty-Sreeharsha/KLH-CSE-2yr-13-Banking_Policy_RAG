
from langchain_text_splitters import RecursiveCharacterTextSplitter


def chunk_document_pages(
    pages: list[dict],
    chunk_size: int = 800,
    chunk_overlap: int = 120
) -> list[dict]:
    """
    Split extracted PDF pages into smaller text chunks.
    Each chunk retains its original PDF page number.
    """

    splitter = RecursiveCharacterTextSplitter(
        chunk_size=chunk_size,
        chunk_overlap=chunk_overlap,
        separators=["\n\n", "\n", ". ", " ", ""]
    )

    all_chunks = []

    for page in pages:

        page_number = page["page_number"]
        content = page["content"].strip()

        if not content:
            continue

        text_chunks = splitter.split_text(content)

        for chunk_index, chunk in enumerate(text_chunks):

            all_chunks.append({
                "page_number": page_number,
                "chunk_index": chunk_index,
                "content": chunk,
                "character_count": len(chunk)
            })

    return all_chunks


if __name__ == "__main__":
    print("Text chunking service is ready.")
