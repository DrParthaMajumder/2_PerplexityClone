"use client";

import { useMemo, useState } from "react";
import { usePathname, useSearchParams } from "next/navigation";

import { markdownComponents } from "./AnswerView/shared/markdownComponents";
import { _extractLibIdFromPath } from "./AnswerView/shared/utils";
import type { ConversationItem } from "./AnswerView/shared/types";
import { EmptyState } from "./AnswerView/components/EmptyState";
import { LoadingPlaceholder } from "./AnswerView/components/LoadingPlaceholder";
import { StreamingTurn } from "./AnswerView/components/StreamingTurn";
import { ThreadTurn } from "./AnswerView/components/ThreadTurn";
import { useSessionHistory } from "./AnswerView/hooks/useSessionHistory";
import { useStreamingAnswer } from "./AnswerView/hooks/useStreamingAnswer";

export default function AnswerView() {
  const pathname = usePathname();
  const searchParams = useSearchParams();
  const libId = useMemo(() => _extractLibIdFromPath(pathname), [pathname]);
  const query = searchParams?.get("q") || "";
  const [items, setItems] = useState<ConversationItem[]>([]);
  const [historyLoading, setHistoryLoading] = useState(false);

  useSessionHistory({ libId, setItems, setHistoryLoading });
  const { loading, streamText, activeReferences } = useStreamingAnswer({
    libId,
    query,
    items,
    setItems,
  });

  if (!libId) {
    return <EmptyState variant="no-session" />;
  }

  const thread = items;
  const showStreamingTurn = Boolean(query) && (loading || Boolean(streamText));

  // On first navigation from home page, there may be a short gap before the SSE stream starts.
  // If a query exists, show a loading placeholder instead of the empty-state.
  const shouldShowLoadingPlaceholder =
    Boolean(query) &&
    thread.length === 0 &&
    (historyLoading || loading || !streamText);

  if (shouldShowLoadingPlaceholder) {
    return (
      <LoadingPlaceholder
        query={query}
        streamText={streamText}
        markdownComponents={markdownComponents}
      />
    );
  }

  if (thread.length === 0 && !showStreamingTurn) {
    return <EmptyState variant="no-result" />;
  }

  return (
    <div className="space-y-12">
      {thread.map((t) => (
        <div key={t.request_id}>
          <ThreadTurn item={t} markdownComponents={markdownComponents} />
        </div>
      ))}

      <StreamingTurn
        query={query}
        loading={loading}
        streamText={streamText}
        activeReferences={activeReferences}
        markdownComponents={markdownComponents}
      />
    </div>
  );
}
