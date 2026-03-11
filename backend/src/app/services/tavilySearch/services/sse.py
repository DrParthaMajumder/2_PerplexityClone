"""sse.py

Helpers for generating **SSE (Server-Sent Events)** messages.

These functions take normal Python values (event name + payload) and return a **string** already
formatted for the SSE protocol. You can `yield` that string from a FastAPI `StreamingResponse`.

`sse_event(event, data, event_id=None) -> str`
 - **Input**
   - `event`: a short event name the frontend listens for (e.g. "delta", "sources", "final").
   - `data`: payload to send.
     - If it's a `dict`/`list`/etc, it will be JSON-encoded.
     - If it's already a `str`, it is sent as-is.
   - `event_id` (optional): an SSE id (rarely used, but useful for reconnection).
 - **Output**
   - A complete SSE message string containing `event:` + one or more `data:` lines, ending with
     a blank line (`\n\n`) to mark the end of the event.

Examples:

1) Dict payload (most common):
   `sse_event("delta", {"text": "Hello"})` produces:

   event: delta
   data: {"text":"Hello"}


2) Multi-line string payload:
   `sse_event("delta", "line1\nline2")` produces:

   event: delta
   data: line1
   data: line2


`sse_comment(text="keep-alive") -> str`
 - **Input**: any text
 - **Output**: an SSE comment frame (`: <text>\n\n`) that clients ignore as data/events.
   Often used as a keep-alive heartbeat.
"""

import json
from typing import Any, Optional


def sse_event(event: str, data: Any, event_id: Optional[str] = None) -> str:
    payload = data
    if not isinstance(payload, str):
        payload = json.dumps(payload, ensure_ascii=False)

    parts = []
    if event_id is not None:
        parts.append(f"id: {event_id}")
    if event:
        parts.append(f"event: {event}")
    lines = str(payload).splitlines() or [""]
    for line in lines:
        parts.append(f"data: {line}")
    return "\n".join(parts) + "\n\n"


def sse_comment(text: str = "keep-alive") -> str:
    return f": {text}\n\n"

