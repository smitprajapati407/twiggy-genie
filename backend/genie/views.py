"""The web door to Genie: the browser sends a message, we stream back what Genie does."""
import asyncio
import json
import logging

from asgiref.sync import sync_to_async
from django.http import HttpResponse, JsonResponse, StreamingHttpResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_POST

from mcp_server.server import db_call, user_from_authorization
from .agent import GenieSession

import edge_tts

log = logging.getLogger(__name__)

# One conversation per token, kept in memory (restarting the server clears it).
SESSIONS = {}


def get_session(token):
    if token not in SESSIONS:
        SESSIONS[token] = (GenieSession(token), asyncio.Lock())
    return SESSIONS[token]


def sse(event):
    """One Server-Sent Event: the word 'data:', some JSON, then a blank line."""
    return f"data: {json.dumps(event, ensure_ascii=False, default=str)}\n\n"


def close_open_tool_calls(messages):
    """If a turn broke halfway, give every unanswered tool call an answer.
    Providers reject a history where a tool call has no result."""
    answered = {m["tool_call_id"] for m in messages if m["role"] == "tool"}
    missing = [c["id"] for m in messages for c in m.get("tool_calls", []) if c["id"] not in answered]
    for call_id in missing:
        messages.append({"role": "tool", "tool_call_id": call_id, "content": "error: interrupted"})


async def event_stream(session, lock, text):
    async with lock:                      # one message at a time per user
        try:
            async for event in session.run_turn(text):
                yield sse(event)
        except Exception:
            log.exception("Genie turn failed")        # full details stay in the server terminal
            yield sse({"type": "error",
                       "text": "Something went wrong. Check your orders before trying again."})
        finally:
            close_open_tool_calls(session.messages)
        yield sse({"type": "done"})


@csrf_exempt            # we use a bearer token, not cookies, so CSRF does not apply
@require_POST
async def chat(request):
    header = request.headers.get("Authorization", "")
    user = await sync_to_async(db_call)(user_from_authorization, header)
    if user is None:
        return JsonResponse({"error": "unauthorized"}, status=401)

    try:
        body = json.loads(request.body)
    except (ValueError, TypeError):
        return JsonResponse({"error": 'Send JSON like {"message": "hello"}'}, status=400)

    if not isinstance(body, dict):
        return JsonResponse({"error": 'Send JSON like {"message": "hello"}'}, status=400)

    if body.get("reset"):      # "New chat" forgets the conversation
        SESSIONS.pop(header.split()[1], None)
        return JsonResponse({"ok": True})

    text = str(body.get("message", "")).strip()
    if not text or len(text) > 1000:
        return JsonResponse({"error": "message must be 1 to 1000 characters"}, status=400)

    session, lock = get_session(header.split()[1])
    response = StreamingHttpResponse(event_stream(session, lock, text),
                                     content_type="text/event-stream")
    response["Cache-Control"] = "no-cache"
    response["X-Accel-Buffering"] = "no"      # stops proxies from holding the stream back
    return response

@csrf_exempt
@require_POST
async def tts(request):
    """Convert Genie reply text to natural Indian female MP3 audio (in memory)."""
    header = request.headers.get("Authorization", "")
    user = await sync_to_async(db_call)(user_from_authorization, header)
    if user is None:
        return JsonResponse({"error": "unauthorized"}, status=401)

    try:
        body = json.loads(request.body)
        text = str(body.get("text", "")).strip()[:400]
    except (ValueError, TypeError):
        return JsonResponse({"error": "invalid json"}, status=400)

    if not text:
        return JsonResponse({"error": "text is required"}, status=400)

    # Natural Indian female voice (use "hi-IN-SwaraNeural" for Hindi, "gu-IN-DhwaniNeural" for Gujarati)
    voice = "en-IN-NeerjaExpressiveNeural"
    communicate = edge_tts.Communicate(text, voice)
    audio_chunks = []
    async for chunk in communicate.stream():
        if chunk["type"] == "audio":
            audio_chunks.append(chunk["data"])

    return HttpResponse(b"".join(audio_chunks), content_type="audio/mpeg")