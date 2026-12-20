
import ollama


MODEL_NAME = "llama3.2"


def generate_response(prompt, system_prompt=None):
    """
    Generate a response using the locally running Ollama model.

    Args:
        prompt (str): User's input prompt.
        system_prompt (str, optional): Instructions for the model.

    Returns:
        str: Generated response.
    """

    messages = []

    if system_prompt:
        messages.append({
            "role": "system",
            "content": system_prompt
        })

    messages.append({
        "role": "user",
        "content": prompt
    })

    try:
        response = ollama.chat(
            model=MODEL_NAME,
            messages=messages
        )

        return response["message"]["content"]

    except Exception as error:
        raise RuntimeError(
            f"Failed to generate response using Ollama: {error}"
        ) from error


if __name__ == "__main__":
    test_prompt = "Explain the Gole Number System in simple words."

    result = generate_response(test_prompt)

    print("\nOllama Response:\n")
    print(result)
