import ReactMarkdown from "react-markdown";
import remarkGfm from "remark-gfm";
import rehypeSanitize from "rehype-sanitize";

import type { Components } from "react-markdown";

export function LoadingPlaceholder({
  query,
  streamText,
  markdownComponents,
}: {
  query: string;
  streamText: string;
  markdownComponents: Components;
}) {
  return (
    <div className="mt-4 rounded-xl border border-neutral-200 bg-white p-4">
      <div className="space-y-4">
        <div className="flex items-center justify-between">
          <div className="text-xs text-neutral-500">Generating answer…</div>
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
            <div className="text-neutral-600">Loading…</div>
          )}
        </div>
      </div>
    </div>
  );
}
