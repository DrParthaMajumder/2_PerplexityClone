/**
 * useStreamingAnswer
 *
 * Side-effect hook that streams a new answer for the current `query` + `libId` and
 * appends the final result into the thread via `setItems`.
 *
 * What it does:
 * - Starts a streaming POST request to `/api/v1/agentic-search/stream`.
 * - Incrementally builds `streamText` from SSE `delta` events.
 * - Extracts and tracks sources from SSE `sources` events as `activeReferences`.
 * - On SSE `final`, it constructs a `ConversationItem` and appends it to the thread,
 *   then clears transient streaming state.
 *
 * Safety/UX behaviors:
 * - Skips streaming if `libId` or `query` is missing.
 * - Avoids re-streaming if the last thread item already matches the same `query`.
 * - Uses `AbortController` to cancel the request on unmount/session switch.
 *
 * Returns:
 * - `loading`: whether the stream is active
 * - `streamText`: the in-progress answer text
 * - `activeReferences`: the currently known sources for this stream
 */
import { useLayoutEffect, useRef, useState } from "react";

import { useUser } from "@clerk/nextjs";

import type {
  AgenticResult,
  ConversationItem,
  Reference,
} from "../shared/types";

import { runSseStream } from "./runSseStream";

export function useStreamingAnswer({
  libId,
  query,
  items,
  setItems,
}: {
  libId: string | null;
  query: string;
  items: ConversationItem[];
  setItems: React.Dispatch<React.SetStateAction<ConversationItem[]>>;
}) {
  const [loading, setLoading] = useState(false);
  const [streamText, setStreamText] = useState("");
  const [activeReferences, setActiveReferences] = useState<Reference[]>([]);
  const activeReferencesRef = useRef<Reference[]>([]);
  const { user, isLoaded } = useUser();
  const email = isLoaded
    ? user?.primaryEmailAddress?.emailAddress ??
      user?.emailAddresses?.[0]?.emailAddress ??
      null
    : null;

  useLayoutEffect(() => {
    if (!isLoaded || !libId || !query) {
      setLoading(false);
      setStreamText("");
      setActiveReferences([]);
      activeReferencesRef.current = [];
      return;
    }

    const last = items[items.length - 1];
    if (last && last.query === query) {
      setLoading(false);
      setStreamText("");
      setActiveReferences([]);
      activeReferencesRef.current = [];
      return;
    }

    const controller = new AbortController();
    const baseUrl =
      process.env.NEXT_PUBLIC_BACKEND_URL || "http://127.0.0.1:8000";

    const run = async () => {
      setLoading(true);
      setStreamText("");
      setActiveReferences([]);
      activeReferencesRef.current = [];
      let accumulatedText = "";
      try {
        await runSseStream({
          url: `${baseUrl}/api/v1/agentic-search/stream`,
          init: {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({
              query,
              session_id: libId,
              email,
              verbose: false,
            }),
          },
          signal: controller.signal,
          onEvents: (events) => {
            for (const evt of events) {
              if (evt.event === "delta") {
                try {
                  const obj = JSON.parse(evt.data) as { text?: unknown };
                  const delta = typeof obj?.text === "string" ? obj.text : "";
                  if (delta) {
                    accumulatedText += delta;
                    setStreamText(accumulatedText);
                  }
                } catch {
                  // ignore
                }
              }

              if (evt.event === "sources") {
                try {
                  const obj = JSON.parse(evt.data) as {
                    raw_results?: unknown;
                    images?: unknown;
                  };
                  const rr = Array.isArray(obj?.raw_results)
                    ? obj.raw_results
                    : [];
                  const refs: Reference[] = rr
                    .map((r: unknown, idx: number) => {
                      const row = (r ?? {}) as {
                        url?: unknown;
                        title?: unknown;
                      };
                      const url = typeof row.url === "string" ? row.url : "";
                      const title =
                        typeof row.title === "string" ? row.title : url;
                      if (!url) return null;
                      return { index: idx + 1, title, url };
                    })
                    .filter(Boolean) as Reference[];
                  setActiveReferences(refs);
                  activeReferencesRef.current = refs;
                } catch {
                  // ignore
                }
              }

              if (evt.event === "final") {
                try {
                  const payload = JSON.parse(evt.data) as AgenticResult;
                  const rid =
                    typeof payload?.request_id === "string" && payload.request_id
                      ? payload.request_id
                      : `tmp:${Date.now()}`;
                  const finalQuery =
                    typeof payload?.query === "string" && payload.query
                      ? payload.query
                      : query;
                  const finalSummary =
                    typeof payload?.summary === "string"
                      ? payload.summary
                      : accumulatedText;
                  const finalRefs = Array.isArray(
                    payload?.summary_json?.references,
                  )
                    ? (payload.summary_json!.references as Reference[])
                    : activeReferencesRef.current;

                  setItems((prev) => {
                    if (prev.some((p) => p.request_id === rid)) return prev;
                    return [
                      ...prev,
                      {
                        request_id: rid,
                        query: finalQuery,
                        summary: finalSummary,
                        references: finalRefs,
                      },
                    ];
                  });
                } catch {
                  // ignore
                }

                setLoading(false);
                setStreamText("");
                setActiveReferences([]);
                activeReferencesRef.current = [];
                controller.abort();
                return true;
              }
            }

            return false;
          },
        });
      } catch {
        // ignore
      }
      if (!controller.signal.aborted) setLoading(false);
    };

    run();
    return () => controller.abort();
  }, [email, isLoaded, items, libId, query, setItems]);

  return { loading, streamText, activeReferences };
}
