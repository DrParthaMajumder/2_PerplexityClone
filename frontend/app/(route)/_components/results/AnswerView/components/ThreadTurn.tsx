import ReactMarkdown from "react-markdown";
import remarkGfm from "remark-gfm";
import rehypeSanitize from "rehype-sanitize";

import type { Components } from "react-markdown";
import type { ConversationItem } from "../shared/types";

export function ThreadTurn({
  item,
  markdownComponents,
}: {
  item: ConversationItem;
  markdownComponents: Components;
}) {
  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div className="text-xs text-neutral-500">
          Reviewed {item.references.length} sources
        </div>
        <div className="rounded-full bg-neutral-100 px-4 py-2 text-sm text-neutral-800">
          {item.query}
        </div>
      </div>

      <div className="prose prose-slate prose-lg max-w-none">
        <ReactMarkdown
          remarkPlugins={[remarkGfm]}
          rehypePlugins={[rehypeSanitize]}
          components={markdownComponents}
        >
          {item.summary || ""}
        </ReactMarkdown>
      </div>

      {item.references.length > 0 && (
        <div className="mt-6">
          <h3 className="text-sm font-semibold text-neutral-900">Sources</h3>
          <div className="mt-2 space-y-2">
            {item.references.map((r) => (
              <a
                key={r.index}
                href={r.url}
                target="_blank"
                rel="noreferrer"
                className="block rounded-lg border border-neutral-200 bg-white p-3 text-sm hover:bg-neutral-50"
              >
                <div className="font-medium text-neutral-900">
                  [{r.index}] {r.title}
                </div>
                <div className="mt-1 truncate text-neutral-500">{r.url}</div>
              </a>
            ))}
          </div>
        </div>
      )}
    </div>
  );
}
