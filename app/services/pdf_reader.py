import pymupdf
from pathlib import Path


def extract_text_from_pdf(pdf_path):
    """
    Extract text from a PDF file page by page.
    """

    pdf_path = Path(pdf_path)

    if not pdf_path.exists():
        raise FileNotFoundError(
            f"PDF file not found: {pdf_path}"
        )

    extracted_pages = []

    with pymupdf.open(pdf_path) as document:

        print(f"Number of pages: {len(document)}")

        for page_number, page in enumerate(document, start=1):

            text = page.get_text("text")

            if text.strip():
                extracted_pages.append({
                    "page": page_number,
                    "text": text
                })

    return extracted_pages


if __name__ == "__main__":

    # Locate the main project folder
    project_root = Path(__file__).resolve().parents[2]

    # Define the knowledge base folders
    folders = [
        project_root / "knowledge_base" / "clinical_nutrition",
        project_root / "knowledge_base" / "drug_nutrient"
    ]

    # Test all PDF files
    for folder in folders:

        print("\n" + "=" * 60)
        print(f"Folder: {folder.name}")
        print("=" * 60)

        pdf_files = sorted(folder.glob("*.pdf"))

        if not pdf_files:
            print("No PDF files found in this folder.")
            continue

        for pdf_path in pdf_files:

            print("\n" + "-" * 60)
            print(f"Testing PDF: {pdf_path.name}")
            print("-" * 60)

            try:

                extracted_pages = extract_text_from_pdf(pdf_path)

                total_characters = sum(
                    len(page["text"])
                    for page in extracted_pages
                )

                print(
                    f"Pages with extracted text: "
                    f"{len(extracted_pages)}"
                )

                print(
                    f"Total extracted characters: "
                    f"{total_characters}"
                )

                if extracted_pages:

                    print("\nText sample:")
                    print(
                        extracted_pages[0]["text"][:300]
                    )

                else:

                    print("No readable text found.")

            except Exception as error:

                print(f"Error: {error}")