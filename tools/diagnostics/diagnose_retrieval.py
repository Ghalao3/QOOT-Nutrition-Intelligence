from app.services.vector_store import (
    get_persistent_client,
    get_or_create_collection,
    search_chunks
)


TEST_QUERIES = [
    {
        "label": "Arabic - Original",
        "query": "ما الفرق بين الألياف القابلة للذوبان وغير القابلة للذوبان؟"
    },
    {
        "label": "English - Equivalent",
        "query": "What is the difference between soluble and insoluble fiber?"
    },
    {
        "label": "Arabic - Alternative 1",
        "query": "ما خصائص الألياف الغذائية الذائبة وغير الذائبة؟"
    },
    {
        "label": "Arabic - Alternative 2",
        "query": "ما وظيفة الألياف القابلة للذوبان والألياف غير القابلة للذوبان في الجهاز الهضمي؟"
    },
    {
        "label": "English - Alternative",
        "query": "How do soluble and insoluble dietary fibers affect digestion?"
    },
    {
        "label": "Arabic - Short",
        "query": "الفرق بين الألياف الذائبة وغير الذائبة"
    },
    {
        "label": "Arabic - Properties",
        "query": "ما خصائص الألياف الغذائية الذائبة وغير الذائبة؟"
    },
    {
        "label": "Arabic - Digestion",
        "query": "كيف تؤثر الألياف الذائبة وغير الذائبة على الهضم وحركة الأمعاء؟"
    },
    {
        "label": "Arabic - Fiber Types",
        "query": "ما أنواع الألياف الغذائية وما وظيفة كل نوع؟"
    },
    {
        "label": "Arabic - Water Absorption",
        "query": "كيف تمتص الألياف الغذائية الماء وما تأثيرها على البراز؟"
    }
]


def diagnose_retrieval():

    print("=" * 75)
    print("QOOT - BGE-M3 Retrieval Diagnostic")
    print("=" * 75)

    client = get_persistent_client()
    collection = get_or_create_collection(client)

    print("\nEmbedding model: bge-m3:latest")
    print("Collection:", collection.name)
    print("Total chunks:", collection.count())

    if collection.count() == 0:
        print("\nERROR: Knowledge database is empty.")
        return

    for number, item in enumerate(TEST_QUERIES, start=1):

        label = item["label"]
        query = item["query"]

        print("\n" + "=" * 75)
        print(f"TEST {number}: {label}")
        print("=" * 75)

        print("Query:", query)

        try:

            results = search_chunks(
                collection,
                query,
                n_results=10,
                category=None,
                max_distance=None
            )

            documents = results["documents"][0]
            metadatas = results["metadatas"][0]
            distances = results["distances"][0]

            if not documents:
                print("\nNo results found.")
                continue

            print(f"\nRetrieved results: {len(documents)}")

            for index, (document, metadata, distance) in enumerate(
                zip(documents, metadatas, distances),
                start=1
            ):

                print("\n" + "-" * 65)
                print(f"RESULT {index}")
                print("-" * 65)

                print(f"Distance: {distance:.4f}")
                print(f"Source: {metadata.get('source', 'Unknown')}")
                print(f"Page: {metadata.get('page', 'Unknown')}")
                print(f"Chunk: {metadata.get('chunk', 'Unknown')}")
                print(f"Category: {metadata.get('category', 'Not specified')}")

                print("\nText preview:")
                print(document[:700])

        except Exception as error:

            print("\nRETRIEVAL ERROR:")
            print(error)

    print("\n" + "=" * 75)
    print("Retrieval diagnostic completed.")
    print("=" * 75)


if __name__ == "__main__":
    diagnose_retrieval()