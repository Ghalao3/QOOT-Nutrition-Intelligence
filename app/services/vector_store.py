import requests
import chromadb
import os

from pathlib import Path


# Ollama embedding settings
OLLAMA_EMBED_URL = os.environ.get("QOOT_OLLAMA_EMBED_URL", "http://localhost:11434/api/embed")
EMBEDDING_MODEL = os.environ.get("QOOT_EMBEDDING_MODEL", "bge-m3:latest")

# ChromaDB settings
COLLECTION_NAME = "nutrition_knowledge"
BATCH_SIZE = 32


def get_embedding(text):
    """
    Convert one text into an embedding vector using Ollama.
    """

    response = requests.post(
        OLLAMA_EMBED_URL,
        json={
            "model": EMBEDDING_MODEL,
            "input": text
        },
        timeout=180
    )

    response.raise_for_status()

    result = response.json()

    return result["embeddings"][0]


def get_embeddings(texts):
    """
    Convert multiple texts into embedding vectors.
    """

    response = requests.post(
        OLLAMA_EMBED_URL,
        json={
            "model": EMBEDDING_MODEL,
            "input": texts
        },
        timeout=300
    )

    response.raise_for_status()

    result = response.json()

    embeddings = result["embeddings"]

    if len(embeddings) != len(texts):
        raise ValueError(
            "The number of embeddings does not match the number of texts."
        )

    return embeddings


def get_persistent_client():
    """
    Create a persistent ChromaDB client inside the project.
    """

    project_root = Path(__file__).resolve().parents[2]

    database_path = project_root / "instance" / "chroma_db"

    database_path.mkdir(parents=True, exist_ok=True)

    return chromadb.PersistentClient(
        path=str(database_path)
    )


def get_or_create_collection(client, collection_name=COLLECTION_NAME):
    """
    Get an existing collection or create a new one.
    """

    return client.get_or_create_collection(
        name=collection_name,
        metadata={
            "hnsw:space": "cosine"
        }
    )


def add_chunks(collection, chunks):
    """
    Generate embeddings and save text chunks in ChromaDB.
    """

    total_added = 0

    for start in range(0, len(chunks), BATCH_SIZE):

        batch = chunks[start:start + BATCH_SIZE]

        texts = [
            item["text"]
            for item in batch
        ]

        embeddings = get_embeddings(texts)

        ids = [
            (
                f"{item['metadata']['source']}"
                f"__page_{item['metadata']['page']}"
                f"__chunk_{item['metadata']['chunk']}"
            )
            for item in batch
        ]

        metadatas = [
            item["metadata"]
            for item in batch
        ]

        collection.upsert(
            ids=ids,
            documents=texts,
            metadatas=metadatas,
            embeddings=embeddings
        )

        total_added += len(batch)

        print(
            f"Saved {total_added} of {len(chunks)} chunks"
        )

    return total_added


def search_chunks(
    collection,
    query,
    n_results=5,
    category=None,
    max_distance=None
):
    """
    Search for the most relevant chunks using semantic similarity,
    with optional category metadata filtering and distance threshold.
    """

    query_embedding = get_embedding(query)

    query_kwargs = {
        "query_embeddings": [query_embedding],
        "n_results": n_results,
        "include": [
            "documents",
            "metadatas",
            "distances"
        ]
    }

    if category:
        query_kwargs["where"] = {"category": category}

    results = collection.query(**query_kwargs)

    if max_distance is None:
        return results

    documents = results.get("documents", [[]])[0]
    metadatas = results.get("metadatas", [[]])[0]
    distances = results.get("distances", [[]])[0]

    filtered_documents = []
    filtered_metadatas = []
    filtered_distances = []

    for doc, meta, dist in zip(documents, metadatas, distances):
        if dist <= max_distance:
            filtered_documents.append(doc)
            filtered_metadatas.append(meta)
            filtered_distances.append(dist)

    return {
        "documents": [filtered_documents],
        "metadatas": [filtered_metadatas],
        "distances": [filtered_distances]
    }


if __name__ == "__main__":

    print("=" * 60)
    print("Testing ChromaDB and Ollama Embeddings")
    print("=" * 60)

    try:

        client = chromadb.EphemeralClient()

        collection = get_or_create_collection(
            client,
            collection_name="nutribot_test"
        )

        sample_chunks = [
            {
                "text": (
                    "الألياف الغذائية تساعد على تحسين الهضم "
                    "وتدعم صحة الجهاز الهضمي."
                ),
                "metadata": {
                    "source": "test_arabic.pdf",
                    "page": 1,
                    "chunk": 1
                }
            },
            {
                "text": (
                    "Protein is an essential nutrient "
                    "that supports muscle growth and repair."
                ),
                "metadata": {
                    "source": "test_english.pdf",
                    "page": 2,
                    "chunk": 1
                }
            }
        ]

        added = add_chunks(
            collection,
            sample_chunks
        )

        print(f"\nChunks saved: {added}")

        results = search_chunks(
            collection,
            "ما فوائد الألياف الغذائية؟",
            n_results=2
        )

        print("\nSearch results:")

        for index, document in enumerate(
            results["documents"][0],
            start=1
        ):

            metadata = results["metadatas"][0][index - 1]

            distance = results["distances"][0][index - 1]

            print(f"\nResult {index}:")
            print(f"Text: {document}")
            print(f"Source: {metadata['source']}")
            print(f"Page: {metadata['page']}")
            print(f"Distance: {distance:.4f}")

        print("\nTest completed successfully!")

    except Exception as error:

        print("\nTest failed:")
        print(error)