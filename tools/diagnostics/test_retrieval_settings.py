
from app.services.vector_store import (
    get_persistent_client,
    get_or_create_collection,
    search_chunks
)


TEST_QUERIES = [
    {
        "label": "Arabic Original",
        "query": "ما الفرق بين الألياف القابلة للذوبان وغير القابلة للذوبان؟"
    },
    {
        "label": "English Equivalent",
        "query": "What is the difference between soluble and insoluble fiber?"
    },
    {
        "label": "Arabic Alternative 1",
        "query": "ما خصائص الألياف الغذائية الذائبة وغير الذائبة؟"
    },
    {
        "label": "Arabic Alternative 2",
        "query": "ما وظيفة الألياف القابلة للذوبان والألياف غير القابلة للذوبان في الجهاز الهضمي؟"
    },
    {
        "label": "English Alternative",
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


def run_test():

    client = get_persistent_client()
    collection = get_or_create_collection(client)

    print("=" * 80)
    print("BGE-M3 RETRIEVAL DIAGNOSTICS")
    print("=" * 80)

    print("\nTotal chunks:", collection.count())

    for test in TEST_QUERIES:

        label = test["label"]
        query = test["query"]

        print("\n" + "=" * 80)
        print("TEST:", label)
        print("QUERY:", query)
        print("=" * 80)

        results = search_chunks(
            collection,
            query,
            n_results=10,
            category=None,
            max_distance=None
        )

        documents = results["documents"][0]
        distances = results["distances"][0]

        if not documents:
            print("\nNo results found.")
            continue

        for index, (document, distance) in enumerate(
            zip(documents, distances),
            start=1
        ):
            print(f"\n--- Result {index} ---")
            print(f"Distance: {distance:.4f}")
            print("Text:")
            print(document[:600])
            print("-" * 60)


if __name__ == "__main__":
    run_test()