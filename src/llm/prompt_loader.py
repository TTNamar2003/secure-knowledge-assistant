from pathlib import Path
PROJECT_ROOT = Path(__file__).resolve().parents[2]

class PromptLoader:
    def load_prompt(self, prompt_name, version="v1"):
        prompt_file = PROJECT_ROOT / "prompts" / prompt_name / f"{version}.txt"

        if not prompt_file.exists():
            raise FileNotFoundError(
                f"Prompt not found: {prompt_file}"
            )

        content = prompt_file.read_text(encoding="utf-8")
        return content