import re
from pathlib import Path

from app.services.pdf_reader import extract_text_from_pdf

CHUNK_SIZE = 1000
CHUNK_OVERLAP = 150
SHORT_CHUNK_LIMIT = 100


def clean_text(text):
    """
    Clean unnecessary whitespace and standalone editorial codes.
    """

    text = text.replace("\x00", " ")

    text = re.sub(
        r"(?im)^\s*AU\s*:\s*\d+\s*$",
        "",
        text
    )

    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r"\n{3,}", "\n\n", text)

    return text.strip()


def split_text(text, chunk_size=CHUNK_SIZE, overlap=CHUNK_OVERLAP):
    """
    Split text into overlapping chunks.
    """

    if chunk_size <= 0:
        raise ValueError("Chunk size must be greater than zero.")

    if overlap < 0 or overlap >= chunk_size:
        raise ValueError(
            "Overlap must be zero or greater and smaller than chunk size."
        )

    text = clean_text(text)

    if not text:
        return []

    chunks = []
    start = 0
    text_length = len(text)

    while start < text_length:

        end = min(start + chunk_size, text_length)

        if end < text_length:

            minimum_end = start + int(chunk_size * 0.75)

            whitespace_position = text.rfind(
                " ",
                minimum_end,
                end
            )

            if whitespace_position > start:
                end = whitespace_position

        chunk = text[start:end].strip()

        if chunk:
            chunks.append(chunk)

        if end >= text_length:
            break

        next_start = end - overlap

        if next_start <= start:
            next_start = end

        start = next_start

    return chunks


def create_document_chunks(pdf_path):
    """
    Extract a PDF and split its pages into chunks.
    """

    pdf_path = Path(pdf_path)

    extracted_pages = extract_text_from_pdf(pdf_path)

    document_chunks = []

    for page_data in extracted_pages:

        page_number = page_data["page"]
        page_text = page_data["text"]

        page_chunks = split_text(page_text)

        for chunk_index, chunk_text in enumerate(
            page_chunks,
            start=1
        ):

            document_chunks.append({
                "text": chunk_text,
                "metadata": {
                    "source": pdf_path.name,
                    "page": page_number,
                    "chunk": chunk_index
                }
            })

    return document_chunks


def print_quality_report(chunks):
    """
    Display basic quality statistics for document chunks.
    """

    if not chunks:
        print("No chunks available for quality inspection.")
        return

    lengths = [
        len(chunk["text"])
        for chunk in chunks
    ]

    short_chunks = [
        chunk
        for chunk in chunks
        if len(chunk["text"]) < SHORT_CHUNK_LIMIT
    ]

    missing_metadata = [
        chunk
        for chunk in chunks
        if not all(
            key in chunk["metadata"]
            for key in ("source", "page", "chunk")
        )
    ]

    print("\nQuality report:")
    print(f"Total chunks: {len(chunks)}")
    print(f"Average chunk length: {sum(lengths) / len(lengths):.1f}")
    print(f"Shortest chunk: {min(lengths)} characters")
    print(f"Longest chunk: {max(lengths)} characters")
    print(f"Chunks shorter than {SHORT_CHUNK_LIMIT} characters: {len(short_chunks)}")
    print(f"Chunks with missing metadata: {len(missing_metadata)}")


if __name__ == "__main__":

    project_root = Path(__file__).resolve().parents[2]

    folders = [
        project_root / "knowledge_base" / "clinical_nutrition",
        project_root / "knowledge_base" / "drug_nutrient"
    ]

    total_chunks = 0

    for folder in folders:

        print("\n" + "=" * 60)
        print(f"Folder: {folder.name}")
        print("=" * 60)

        pdf_files = sorted(folder.glob("*.pdf"))

        if not pdf_files:
            print("No PDF files found.")
            continue

        for pdf_path in pdf_files:

            print("\n" + "-" * 60)
            print(f"PDF: {pdf_path.name}")
            print("-" * 60)

            try:

                chunks = create_document_chunks(pdf_path)

                total_chunks += len(chunks)

                print(f"Total chunks: {len(chunks)}")

                if chunks:

                    print("\nFirst chunk metadata:")
                    print(chunks[0]["metadata"])

                    print("\nFirst chunk text sample:")
                    print(chunks[0]["text"][:300])

                    print_quality_report(chunks)

            except Exception as error:

                print(f"Error: {error}")

    print("\n" + "=" * 60)
    print(f"Total chunks from all PDFs: {total_chunks}")
    print("=" * 60)