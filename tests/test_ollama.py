"""Manual Ollama smoke test. Run with: python tests/test_ollama.py"""

if __name__ == "__main__":
    from src.llm.ollama_client import generate_content

    response = generate_content(
        "Summarize in 3 simple sentences what a secure company knowledge assistant does."
    )
    print(response)
