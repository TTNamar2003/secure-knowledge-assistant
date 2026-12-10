from src.rag.document_reranker import (
    DocumentReranker,
    detect_policy_intent
)

# Create an instance without loading the CrossEncoder model.
reranker = DocumentReranker.__new__(DocumentReranker)

# Simulate the retrieval results
retrieved_chunks = [
    {
        "content": "Employees receive 20 days of annual leave.",
        "metadata": {
            "document_title": "Leave Policy",
            "section_path": "Leave Policy (Old Version) > Annual Leave",
            "status": "superseded"
        }
    },
    {
        "content": "Employees receive 24 days of annual leave.",
        "metadata": {
            "document_title": "Leave Policy",
            "section_path": "Leave Policy > Annual Leave",
            "status": "current"
        }
    }
]

question = "How many annual leaves do employees get?"

intent = detect_policy_intent(question)

final_results = reranker.apply_policy_preference(
    retrieved_chunks,
    intent
)

for index, chunk in enumerate(final_results):
    print(
        index + 1,
        chunk["metadata"]["section_path"],
        chunk["metadata"]["status"]
    )

assert final_results[0]["metadata"]["status"] == "current"
assert final_results[1]["metadata"]["status"] == "superseded"

print("\nPolicy preference test PASSED")