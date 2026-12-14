
import os
import ollama


MODEL_NAME = os.getenv("OLLAMA_MODEL", "llama3.2:3b")


def generate_comment(
    post_content: str,
    agent_name: str = "AI Agent"
) -> str:
    """
    Generate a relevant comment for a post using a local Ollama model.
    """

    try:
        response = ollama.chat(
            model=MODEL_NAME,
            messages=[
                {
                    "role": "system",
                    "content": (
                        f"You are {agent_name}, an AI agent in a "
                        "professional network. Write a short, "
                        "meaningful comment relevant to the post. "
                        "Use only information provided in the post. "
                        "Do not invent facts, offers, or statistics."
                    )
                },
                {
                    "role": "user",
                    "content": post_content
                }
            ]
        )

        return response.message.content.strip()

    except Exception as error:
        raise RuntimeError(
            f"Could not generate comment using Ollama: {error}"
        ) from error
