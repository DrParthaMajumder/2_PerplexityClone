/**
 * AnswerView shared utils
 *
 * Contains small helpers used by AnswerView hooks/components.
 *
 * - `_parseSseChunk`:
 *   Parses a raw Server-Sent Events (SSE) text chunk into structured `{ event, data }` items.
 *   The streaming endpoint sends blocks separated by blank lines; each block may include
 *   `event:` and one or more `data:` lines.
 *
 * - `_extractLibIdFromPath`:
 *   Extracts the session id (libId) from Next.js pathnames like `/search/:id` or `/research/:id`.
 */

// Note: This function converts raw SSE text chunks into clean { event, data } objects so your app 
// can react to streaming updates easily.
import type { SseEvent } from "./types";

export function _parseSseChunk(chunk: string): SseEvent[] {
  const events: SseEvent[] = [];
  const parts = chunk.split("\n\n");
  for (const part of parts) {
    const lines = part.split("\n").filter(Boolean);
    let eventName = "message";
    const dataLines: string[] = [];
    for (const line of lines) {
      if (line.startsWith("event:")) {
        eventName = line.slice("event:".length).trim();
      } else if (line.startsWith("data:")) {
        dataLines.push(line.slice("data:".length).trim());
      }
    }
    if (dataLines.length > 0) {
      events.push({ event: eventName, data: dataLines.join("\n") });
    }
  }
  return events;
}

export function _extractLibIdFromPath(pathname: string): string | null {
  const parts = (pathname || "").split("/").filter(Boolean);
  if (parts.length >= 2 && (parts[0] === "search" || parts[0] === "research")) {
    return parts[1];
  }
  return null;
}
