"""One function that talks to any OpenAI-compatible provider (Groq, Gemini, OpenRouter...)."""
import asyncio

from django.conf import settings
from openai import AsyncOpenAI, APIConnectionError, APIStatusError

RETRY_STATUS = {429, 500, 502, 503, 504}   # temporary problems: worth trying again
MAX_TRIES = 5


async def chat_completion(messages, tools):
    client = AsyncOpenAI(
        base_url=settings.LLM_BASE_URL,
        api_key=settings.LLM_API_KEY or "missing-key",
        timeout=60,
        max_retries=0,          # we do our own retrying below
    )
    for attempt in range(1, MAX_TRIES + 1):
        try:
            response = await client.chat.completions.create(
                model=settings.LLM_MODEL,
                messages=messages,
                tools=tools,
                tool_choice="auto",
                temperature=0.45,
            )
            return response.choices[0].message
        except APIStatusError as e:
            if e.status_code not in RETRY_STATUS or attempt == MAX_TRIES:
                raise
        except APIConnectionError:
            if attempt == MAX_TRIES:
                raise
        await asyncio.sleep(2 ** attempt)   # waits 2, 4, 8, 16 seconds