import ollama;
from src.config import OLLAMA_MODEL;

def generate_content(system_prompt: str, user_prompt: str) -> str:
    response = ollama.chat(
        model = OLLAMA_MODEL,
        messages=[{
            "role": "system",
            "content": system_prompt
        },
        {
            "role": "user",
            "content": user_prompt
        }],
        think = False,
        options={
            "num_ctx": 4096,
            "num_predict": 512,
            "temperature": 0.3
        },
        keep_alive="10m"
    )
    content = response.message.content or ""
    if not content.strip():
        raise ValueError("Ollama returned an empty response.")

    return content.strip()