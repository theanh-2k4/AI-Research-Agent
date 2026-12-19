
from openai import OpenAI

from src.config import (
    GROQ_API_KEY,
    GROQ_BASE_URL,
    GROQ_MODEL,
    validate_config
)


def get_llm_client():
    """
    Initialize the Groq client.
    """

    validate_config()

    return OpenAI(
        api_key=GROQ_API_KEY,
        base_url=GROQ_BASE_URL,
        timeout=30.0,
        max_retries=2
    )


def generate_response(
    messages: list[dict],
    temperature: float = 0.3
) -> str:
    """
    Send messages to the LLM and return its response.
    """

    client = get_llm_client()

    response = client.chat.completions.create(
        model=GROQ_MODEL,
        messages=messages,
        temperature=temperature
    )

    content = response.choices[0].message.content

    if not content:
        raise ValueError("The LLM returned an empty response.")

    return content.strip()


def ask_llm(
    question: str,
    system_prompt: str = "You are a helpful AI assistant."
) -> str:
    """
    Simple interface for asking the LLM.
    """

    messages = [
        {
            "role": "system",
            "content": system_prompt
        },
        {
            "role": "user",
            "content": question
        }
    ]

    return generate_response(messages)
