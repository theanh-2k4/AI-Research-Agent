
from openai import OpenAI, RateLimitError, APIError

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
    temperature: float = 0.3,
    max_tokens: int = 1000
) -> str:
    """
    Send messages to the LLM and return its response.

    Args:
        messages: Chat messages.
        temperature: Sampling temperature.
        max_tokens: Maximum number of output tokens.
    """

    if max_tokens <= 0:
        raise ValueError("max_tokens must be greater than 0.")

    client = get_llm_client()

    try:
        response = client.chat.completions.create(
            model=GROQ_MODEL,
            messages=messages,
            temperature=temperature,
            max_tokens=max_tokens
        )

        content = response.choices[0].message.content

        if not content:
            raise ValueError("The LLM returned an empty response.")

        return content.strip()

    except RateLimitError as error:
        raise RuntimeError(
            "Groq API rate limit exceeded. "
            "Please wait before trying again."
        ) from error

    except APIError as error:
        raise RuntimeError(
            f"Groq API error: {error}"
        ) from error


def ask_llm(
    question: str,
    system_prompt: str = "You are a helpful AI assistant.",
    max_tokens: int = 8120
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

    return generate_response(
        messages,
        max_tokens=max_tokens
    )

# Tóm lại thay đổi
# Trước đây	                        Sau khi chỉnh sửa
# Không đặt giới hạn đầu ra	        Có max_tokens
# Không kiểm tra giá trị giới hạn	Kiểm tra giá trị hợp lệ
# Chưa xử lý riêng lỗi 429	        Có thông báo Rate Limit
# Lỗi API chưa được phân loại	    Có xử lý APIError