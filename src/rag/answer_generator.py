from src.llm.ollama_client import generate_content
from src.llm.prompt_loader import PromptLoader
from src.config import ABSTENTION_MESSAGE;

class AnswerGenerator:
    def context_builder(self, retrieved_chunks):
        context_parts = []
        for chunk in retrieved_chunks:
            content = chunk["content"]
            metadata = chunk["metadata"]
            formatted_context = f"""
                Document: {metadata.get("document_title")}
                Section: {metadata.get("section_path")}
                {content}
            """
            context_parts.append(formatted_context)

        context = "\n".join(context_parts)
        return context

    def load_system_prompt(self):
        prompt_loader = PromptLoader();
        return prompt_loader.load_prompt("answer_generator", "v1")

    def generate_answer(self, question, retrieved_chunks):
        if not retrieved_chunks:
            return ABSTENTION_MESSAGE

        context = self.context_builder(retrieved_chunks)
        system_prompt = self.load_system_prompt()
        user_prompt = f"""
            <CONTEXT>
            {context}
            </CONTEXT>
            <EMPLOYEE_QUESTION>
            {question}
            </EMPLOYEE_QUESTION>
        """
        answer = generate_content(system_prompt=system_prompt, user_prompt=user_prompt)
        return answer