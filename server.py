"""Simple Server-Sent Events (SSE) server that streams a response token by token.

Run:
    uvicorn server:app --reload

Endpoints:
    GET /        Health check.
    GET /events  SSE stream: one `token` event per word, then a final `done` event.
"""

import asyncio
import json
from collections.abc import AsyncIterator
from datetime import datetime

from fastapi import FastAPI
from fastapi.responses import StreamingResponse

RESPONSE_TEXT = (
    "Hello! I am an AI assistant. "
    "I can generate responses token by token "
    "using Server-Sent Events."
)
TOKEN_DELAY_SECONDS = 0.2

SSE_HEADERS = {
    "Cache-Control": "no-cache",
    "Connection": "keep-alive",
    "X-Accel-Buffering": "no",  # Disable proxy buffering (e.g. nginx).
}

app = FastAPI(title="Simple SSE Server")


def format_sse(data: dict, event: str, event_id: int | None = None) -> str:
    """Serialize one SSE message. Each message ends with a blank line."""
    lines = []
    if event_id is not None:
        lines.append(f"id: {event_id}")
    lines.append(f"event: {event}")
    lines.append(f"data: {json.dumps(data)}")
    return "\n".join(lines) + "\n\n"


def tokenize(text: str) -> list[str]:
    """Split text into word tokens, keeping the trailing space on all but the last."""
    words = text.split(" ")
    return [word + " " for word in words[:-1]] + words[-1:]


async def generate_tokens() -> AsyncIterator[str]:
    """Yield `token` events one by one, followed by a `done` event."""
    tokens = tokenize(RESPONSE_TEXT)

    for event_id, token in enumerate(tokens, start=1):
        payload = {
            "id": event_id,
            "token": token,
            "timestamp": datetime.now().isoformat(),
        }
        yield format_sse(payload, event="token", event_id=event_id)
        await asyncio.sleep(TOKEN_DELAY_SECONDS)

    yield format_sse({"total_tokens": len(tokens)}, event="done")


@app.get("/")
async def root() -> dict:
    return {"message": "SSE token streaming server is running"}


@app.get("/events")
async def stream_events() -> StreamingResponse:
    return StreamingResponse(
        generate_tokens(),
        media_type="text/event-stream",
        headers=SSE_HEADERS,
    )
