import os

from dotenv import load_dotenv
from openai import APIError, OpenAI
from tenacity import retry, retry_if_exception_type, stop_after_attempt, wait_exponential

from offline import offline_completion

load_dotenv()

_OFFLINE = (
    os.getenv("STORYTIME_OFFLINE", "").strip().lower() in ("1", "true", "yes")
    or not bool(os.getenv("OPENAI_API_KEY"))
)


def set_offline(value: bool) -> None:
    global _OFFLINE
    _OFFLINE = value


def is_offline() -> bool:
    return _OFFLINE


@retry(
    stop=stop_after_attempt(3),
    wait=wait_exponential(multiplier=1.5, min=1, max=10),
    retry=retry_if_exception_type(APIError),
)
def _live_completion(**kwargs):
    # Construct lazily so offline mode works on a fresh clone with no API key.
    client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
    return client.chat.completions.create(**kwargs)


def safe_chat_completion(**kwargs):
    """Single choke point for offline routing and retry behavior."""
    return offline_completion(**kwargs) if _OFFLINE else _live_completion(**kwargs)
