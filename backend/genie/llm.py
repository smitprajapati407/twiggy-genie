"""Talks to any OpenAI-compatible provider with automatic fallback on 429 rate limits."""
import asyncio
import os

from django.conf import settings
from openai import AsyncOpenAI, APIConnectionError, APIStatusError

RETRY_STATUS = {500, 502, 503, 504}
RATE_LIMIT_STATUS = 429


def _model_chain():
    """Primary model first, then comma-separated fallbacks from env."""
    raw = os.environ.get(
        "LLM_FALLBACK_MODELS",
        "openai/gpt-oss-20b,qwen/qwen3.8-27b,openai/gpt-oss-120b",
    )
    models = [settings.LLM_MODEL] + [m.strip() for m in raw.split(",") if m.strip()]
    # Keep order, drop duplicates
    return list(dict.fromkeys(models))


async def chat_completion(messages, tools):
    client = AsyncOpenAI(
        base_url=settings.LLM_BASE_URL,
        api_key=settings.LLM_API_KEY or "missing-key",
        timeout=45,
        max_retries=0,
    )

    models = _model_chain()
    last_error = None

    for model in models:
        for attempt in range(1, 3):  # up to 2 quick tries per model
            try:
                response = await client.chat.completions.create(
                    model=model,
                    messages=messages,
                    tools=tools,
                    tool_choice="auto",
                    temperature=0.1,
                )
                return response.choices[0].message
            except APIStatusError as e:
                last_error = e
                err_text = str(e).lower()
                if e.status_code == RATE_LIMIT_STATUS:
                    break  # immediately fall back to the next model
                if e.status_code == 400 and ("tool" in err_text or "json" in err_text):
                    if attempt == 2:
                        break  # try next model
                    continue
                if e.status_code not in RETRY_STATUS or attempt == 2:
                    raise
            except APIConnectionError as e:
                last_error = e
                if attempt == 2:
                    break
            await asyncio.sleep(1.5 * attempt)

    raise last_error
