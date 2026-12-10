from src.rag.document_reranker import detect_policy_intent

questions = [
    "How many annual leaves do employees get?",
    "What is the current annual leave entitlement?",
    "What was the previous annual leave entitlement?"
]

for question in questions:
    intent = detect_policy_intent(question)

    print(f"Question: {question}")
    print(f"Detected intent: {intent}")
    print("-" * 50)