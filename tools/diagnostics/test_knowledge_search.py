
from app.services.vector_store import (
    get_persistent_client,
    get_or_create_collection,
    search_chunks
)


def test_search(query, collection):

    print("\n" + "=" * 70)
    print(f"Search question: {query}")
    print("=" * 70)

    results = search_chunks(
        collection,
        query,
        n_results=5
    )

    documents = results["documents"][0]
    metadatas = results["metadatas"][0]
    distances = results["distances"][0]

    for index, (document, metadata, distance) in enumerate(
        zip(documents, metadatas, distances),
        start=1
    ):

        print(f"\nResult {index}")
        print("-" * 50)

        print(f"Category: {metadata.get('category')}")
        print(f"Source: {metadata.get('source')}")
        print(f"Page: {metadata.get('page')}")
        print(f"Chunk: {metadata.get('chunk')}")
        print(f"Distance: {distance:.4f}")

        print("\nText:")
        print(document[:500])


if __name__ == "__main__":

    print("=" * 70)
    print("QOOT Knowledge Search Test")
    print("=" * 70)

    try:

        # Connect to the persistent database.
        client = get_persistent_client()

        collection = get_or_create_collection(client)

        print(f"\nTotal chunks in database: {collection.count()}")

        if collection.count() == 0:
            raise RuntimeError("The knowledge database is empty.")

        # Arabic search test.
        test_search(
            "ما فوائد الألياف الغذائية لصحة الجهاز الهضمي؟",
            collection
        )

        # English search test.
        test_search(
            "What are the benefits of dietary fiber for digestive health?",
            collection
        )

        # Drug-nutrient search test.
        test_search(
            "كيف يمكن أن يؤثر الطعام على امتصاص الأدوية؟",
            collection
        )

        print("\n" + "=" * 70)
        print("All search tests completed!")
        print("=" * 70)

    except Exception as error:

        print("\nSearch test failed:")
        print(error)