/**
 * useSessionHistory
 *
 * Side-effect hook that loads the full conversation history for the current `libId`.
 *
 * How it works:
 * - Runs a `useLayoutEffect` whenever `libId` changes.
 * - If `libId` is missing, clears the thread via `setItems([])`.
 * - Otherwise fetches `/api/v1/session-history-all?session_id=...` from the backend.
 * - Normalizes the backend rows into `ConversationItem[]` and reverses order to show oldest first.
 * - Uses an `AbortController` to cancel in-flight requests on unmount/session switch.
 * - Updates parent-owned state via the passed-in setters (`setItems`, `setHistoryLoading`).
 *
 * Backend contract:
 * - Endpoint: GET /api/v1/session-history-all?session_id={libId}
 * - Returns: {"exists": bool, "results": Array<DatabaseRow>}
 * - DatabaseRow includes: request_id, query, summary, summary_json.references
 *
 * Data flow:
 * 1. Backend returns results ordered newest first (desc created_at)
 * 2. Frontend reverses to chronological order (oldest first)
 * 3. Maps DatabaseRow → ConversationItem with type guards
 * 4. Filters out invalid entries (missing request_id or empty query+summary)
 */

// Note:From the ordered array, I iterate over each row, validate its fields using type checks, 
// and collect the valid rows into the mapped array.

import { useLayoutEffect } from "react";

import type { ConversationItem, Reference } from "../shared/types";

export function useSessionHistory({
  libId,
  setItems,
  setHistoryLoading,
}: {
  libId: string | null;
  setItems: (items: ConversationItem[]) => void;
  setHistoryLoading: (loading: boolean) => void;
}) {
  useLayoutEffect(() => {
    if (!libId) {
      setItems([]);
      return;
    }
    const controller = new AbortController();
    const baseUrl =
      process.env.NEXT_PUBLIC_BACKEND_URL || "http://127.0.0.1:8000";
    const load = async () => {
      setHistoryLoading(true);
      try {
        const url = `${baseUrl}/api/v1/session-history-all?session_id=${encodeURIComponent(libId)}`;
        const resp = await fetch(url, { signal: controller.signal });
        const payload = (await resp.json()) as { results?: Array<unknown> };
        const rows = Array.isArray(payload?.results) ? payload.results : [];
        const ordered = [...rows].reverse();
        console.log("ordered", ordered);
        // nullish coalescing
        const mapped: ConversationItem[] = ordered
          .map((r) => {
            const row = (r ?? {}) as {
              request_id?: unknown;
              query?: unknown;
              summary?: unknown;
              summary_json?: { references?: unknown };
            };
            const rid =
              typeof row.request_id === "string" && row.request_id
                ? row.request_id
                : "";
            const q = typeof row.query === "string" ? row.query : "";
            const s = typeof row.summary === "string" ? row.summary : "";
            const refs = Array.isArray(row.summary_json?.references)
              ? (row.summary_json?.references as Reference[])
              : [];
            if (!rid || (!q && !s)) return null;
            return { request_id: rid, query: q, summary: s, references: refs };
          })
          .filter(Boolean) as ConversationItem[];
        if (!controller.signal.aborted) setItems(mapped);
      } catch {
        // ignore
      } finally {
        if (!controller.signal.aborted) setHistoryLoading(false);
      }
    };
    load();
    return () => controller.abort();
  }, [libId, setHistoryLoading, setItems]);
}
