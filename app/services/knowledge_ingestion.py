from pathlib import Path

from app.services.text_chunker import create_document_chunks
from app.services.vector_store import (
    get_persistent_client,
    get_or_create_collection,
    add_chunks
)


def ingest_knowledge_base():
    """
    Read all PDF files, split their text, and save the chunks
    in the persistent ChromaDB collection.
    """

    project_root = Path(__file__).resolve().parents[2]

    knowledge_base_path = project_root / "knowledge_base"

    folders = [
        knowledge_base_path / "clinical_nutrition",
        knowledge_base_path / "drug_nutrient"
    ]

    print("=" * 60)
    print("QOOT Knowledge Base Ingestion")
    print("=" * 60)

    # Connect to the persistent ChromaDB database.
    client = get_persistent_client()

    collection = get_or_create_collection(client)

    print(f"\nExisting chunks in database: {collection.count()}")

    total_processed = 0
    successful_files = 0
    failed_files = []

    for folder in folders:

        print("\n" + "=" * 60)
        print(f"Category: {folder.name}")
        print("=" * 60)

        if not folder.exists():
            print(f"Folder not found: {folder}")
            continue

        pdf_files = sorted(folder.glob("*.pdf"))

        if not pdf_files:
            print("No PDF files found.")
            continue

        for pdf_path in pdf_files:

            print("\n" + "-" * 60)
            print(f"Processing: {pdf_path.name}")
            print("-" * 60)

            try:

                # Extract and split the PDF into chunks.
                chunks = create_document_chunks(pdf_path)

                # Add the document category to each chunk's metadata.
                for chunk in chunks:
                    chunk["metadata"]["category"] = folder.name

                print(f"Chunks prepared: {len(chunks)}")

                if not chunks:
                    print("No chunks found. Skipping this file.")
                    continue

                # Save chunks in batches using ChromaDB upsert.
                saved_count = add_chunks(
                    collection,
                    chunks
                )

                total_processed += saved_count
                successful_files += 1

                print(f"Successfully saved: {saved_count}")

            except Exception as error:

                failed_files.append(pdf_path.name)

                print(f"Error processing {pdf_path.name}: {error}")

    print("\n" + "=" * 60)
    print("Knowledge Base Ingestion Summary")
    print("=" * 60)

    print(f"Successfully processed files: {successful_files}")
    print(f"Chunks processed in this run: {total_processed}")
    print(f"Total chunks in ChromaDB: {collection.count()}")

    if failed_files:

        print("\nFiles with errors:")

        for filename in failed_files:
            print(f"- {filename}")

    else:

        print("\nAll PDF files were processed successfully.")

    print("\nIngestion process finished.")


if __name__ == "__main__":
    ingest_knowledge_base()