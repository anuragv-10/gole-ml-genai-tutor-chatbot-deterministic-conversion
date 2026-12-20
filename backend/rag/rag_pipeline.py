
import re
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(PROJECT_ROOT))

from backend.rag.retrieval import GoleRetriever
from backend.llm.ollama_client import generate_response
from conversion.gole_cli_adapter import convert_to_gole


TOP_K = 5


SYSTEM_PROMPT = """
You are a Gole Number System tutor for learners.

Answer questions about Gole using only the retrieved
information from official eSetu public pages.

STRICT RULES:

1. Use only the supplied context for factual answers.
2. Never invent facts, terminology, examples or history.
3. Do not use general knowledge to fill gaps.
4. If the answer is not available in the context,
   clearly say that the available sources do not provide it.
5. Cite factual claims using the provided source references.
6. Never invent or modify source URLs.
7. Never perform decimal-to-Gole or Gole-to-decimal conversions.
8. Conversion requests are handled by an external deterministic
   conversion tool, not by the language model.

Keep answers clear, concise and suitable for learners.
"""


class GoleRAGPipeline:

    def __init__(self):
        print("Initializing Gole RAG pipeline...")
        self.retriever = GoleRetriever()
        print("Gole RAG pipeline initialized successfully.")


    def extract_conversion_number(self, question):

        patterns = [
            r"(?:convert|change|translate)\s+"
            r"([^\s]+)\s+(?:into|to)\s+gole\b",

            r"(?:convert|change|translate)\s+"
            r"([^\s]+)\s+gole\b",

            r"([^\s]+)\s+to\s+gole\b",

            r"gole\s+conversion\s+(?:of\s+)?([^\s]+)"
        ]

        for pattern in patterns:

            match = re.search(
                pattern,
                question,
                re.IGNORECASE
            )

            if match:
                return match.group(1).rstrip(".,!?")

        return None


    def is_incomplete_conversion_request(self, question):

        patterns = [
            r"(?:convert|change|translate)\s+"
            r"(?:into|to)\s+gole\b",

            r"(?:convert|change|translate)\s+"
            r"gole\b"
        ]

        return any(
            re.search(pattern, question, re.IGNORECASE)
            for pattern in patterns
        )


    def handle_conversion(self, number):

        result = convert_to_gole(number)

        return (
            f"Decimal input: {result['original']}\n"
            f"Digit pairs: {' | '.join(result['pairs'])}\n"
            f"Number of Gole symbols: {result['symbolCount']}\n"
            f"Prepared Gole representation: {result['prepared']}\n\n"
            "The conversion was performed using the official "
            "@gole-number-system/gole-core package."
        )

    def build_context(self, documents):

        context_parts = []
        sources = {}

        for document in documents:

            source_url = document["source"]

            if source_url not in sources:
                sources[source_url] = len(sources) + 1

            source_number = sources[source_url]

            context_parts.append(
                f"""
[Source {source_number}]
URL: {source_url}

Content:
{document["text"]}
"""
            )

        return "\n".join(context_parts), sources


    def answer_knowledge_question(self, question):

        print("\nRetrieving relevant documents...")

        documents = self.retriever.search(
            question,
            top_k=TOP_K
        )

        if not documents:
            return (
                "I could not find relevant information in "
                "the available eSetu knowledge base."
            )

        context, sources = self.build_context(documents)

        prompt = f"""
Use the following retrieved information to answer the question.

RETRIEVED CONTEXT:
{context}

USER QUESTION:
{question}

Remember:
- Use only the retrieved information.
- Cite factual claims using [Source N].
- Do not invent information.
- If the answer is unavailable, say so.
- Do not perform numerical conversions.
"""

        print("Generating answer using Llama 3.2...")

        answer = generate_response(
            prompt=prompt,
            system_prompt=SYSTEM_PROMPT
        )

        source_section = "\n\nSources:\n"

        for url, number in sources.items():

            source_section += (
                f"[Source {number}] {url}\n"
            )

        return answer + source_section


    def ask(self, question):

        if not isinstance(question, str) or not question.strip():
            raise ValueError("Please provide a valid question.")

        question = question.strip()

        if self.is_incomplete_conversion_request(question):

            return (
                "Invalid conversion request. "
                "Please provide a decimal number to convert into Gole."
            )

        number = self.extract_conversion_number(question)

        if number is not None:

            print("\nConversion request detected.")
            print("Using deterministic Gole conversion tool...")

            return self.handle_conversion(number)

        return self.answer_knowledge_question(question)


    def close(self):
        self.retriever.close()


def main():

    pipeline = GoleRAGPipeline()

    try:

        while True:

            question = input(
                "\nAsk a question (type 'exit' to quit): "
            )

            if question.strip().lower() == "exit":
                break

            try:

                answer = pipeline.ask(question)

                print("\n" + "=" * 65)
                print("GOLE TUTOR ANSWER")
                print("=" * 65)
                print(answer)

            except Exception as error:

                print("\nError:", error)

    finally:
        pipeline.close()


if __name__ == "__main__":
    main()
