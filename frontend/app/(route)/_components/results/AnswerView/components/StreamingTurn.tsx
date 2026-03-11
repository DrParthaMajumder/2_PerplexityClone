import ReactMarkdown from "react-markdown";
import remarkGfm from "remark-gfm";
import rehypeSanitize from "rehype-sanitize";

import type { Components } from "react-markdown";
import type { Reference } from "../shared/types";

export function StreamingTurn({
  query,
  loading,
  streamText,
  activeReferences,
  markdownComponents,
}: {
  query: string;
  loading: boolean;
  streamText: string;
  activeReferences: Reference[];
  markdownComponents: Components;
}) {
  if (!query || (!loading && !streamText)) return null;

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div className="text-xs text-neutral-500">
          Reviewed {activeReferences.length} sources
        </div>
        <div className="rounded-full bg-neutral-100 px-4 py-2 text-sm text-neutral-800">
          {query}
        </div>
      </div>
      <div className="prose prose-slate prose-lg max-w-none">
        {streamText ? (
          <ReactMarkdown
            remarkPlugins={[remarkGfm]}
            rehypePlugins={[rehypeSanitize]}
            components={markdownComponents}
          >
            {streamText}
          </ReactMarkdown>
        ) : (
          <div className="text-neutral-600">Generating answer…</div>
        )}
      </div>
    </div>
  );
}
