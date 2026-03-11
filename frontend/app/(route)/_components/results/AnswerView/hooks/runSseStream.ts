import { _parseSseChunk } from "../shared/utils";

type ParsedSseEvent = {
  event: string;
  data: string;
};

export async function runSseStream({
  url,
  init,
  signal,
  onEvents,
}: {
  url: string;
  init: Omit<RequestInit, "signal">;
  signal: AbortSignal;
  onEvents: (events: ParsedSseEvent[]) => void | boolean | Promise<void | boolean>;
}) {
  const resp = await fetch(url, { ...init, signal });

  if (!resp.ok || !resp.body) {
    throw new Error(`Streaming request failed: ${resp.status}`);
  }

  const reader = resp.body.getReader();
  const decoder = new TextDecoder("utf-8");
  let buffer = "";

  while (!signal.aborted) {
    const { value, done } = await reader.read();
    if (done) break;

    buffer += decoder.decode(value, { stream: true });

    const splitIndex = buffer.lastIndexOf("\n\n");
    if (splitIndex === -1) continue;

    const complete = buffer.slice(0, splitIndex);
    buffer = buffer.slice(splitIndex + 2);

    const events = _parseSseChunk(complete) as ParsedSseEvent[];
    const shouldStop = await onEvents(events);
    if (shouldStop) break;
  }
}
