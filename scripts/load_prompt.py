from src.llm.prompt_loader import PromptLoader

loader = PromptLoader()

prompt = loader.load_prompt("answer_generation", "v1")

print(prompt)