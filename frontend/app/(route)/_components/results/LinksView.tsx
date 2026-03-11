"use client";

import { useLayoutEffect, useMemo, useState } from "react";
import { usePathname } from "next/navigation";
import axios from "axios";

type RawResult = {
  title?: string;
  url?: string;
  content?: string;
  score?: number;
};

type Reference = {
  index: number;
  title: string;
  url: string;
};

type AgenticResult = {
  raw_results?: RawResult[];
  summary_json?: {
    references?: Reference[];
  };
};

function _extractLibIdFromPath(pathname: string): string | null {
  const parts = (pathname || "").split("/").filter(Boolean);
  if (parts.length >= 2 && (parts[0] === "search" || parts[0] === "research")) {
    return parts[1];
  }
  return null;
}

export default function LinksView() {
  const pathname = usePathname();
  const libId = useMemo(() => _extractLibIdFromPath(pathname), [pathname]);
  const [data, setData] = useState<AgenticResult | null>(null);
  const [loading, setLoading] = useState(false);

  useLayoutEffect(() => {
    if (!libId) return;
    const controller = new AbortController();
    const baseUrl =
      process.env.NEXT_PUBLIC_BACKEND_URL || "http://127.0.0.1:8000";

    const load = async () => {
      setLoading(true);
      setData(null);

      const url = `${baseUrl}/api/v1/session-history-all?session_id=${encodeURIComponent(libId)}`;
      const started = Date.now();
      while (!controller.signal.aborted) {
        try {
          const resp = await axios.get(url, { signal: controller.signal });
          console.log("resp:", resp.data);
          const payload = resp.data as {
            results?: Array<{
              raw_results?: RawResult[];
              summary_json?: AgenticResult["summary_json"];
            }>;
          };
          const latest = payload?.results?.[0];
          const hasLinks =
            (latest?.raw_results && latest.raw_results.length > 0) ||
            (latest?.summary_json?.references &&
              latest.summary_json.references.length > 0);
          if (hasLinks) {
            setData({
              raw_results: latest?.raw_results || [],
              summary_json: latest?.summary_json,
            });
            setLoading(false);
            return;
          }
        } catch {
          // keep polling
        }

        if (Date.now() - started > 120000) {
          break;
        }
        await new Promise((r) => setTimeout(r, 1200));
      }

      if (!controller.signal.aborted) {
        setLoading(false);
      }
    };

    load();
    return () => controller.abort();
  }, [libId]);

  if (!libId) {
    return (
      <div className="mt-4 rounded-xl border border-dashed border-neutral-300 p-4">
        No session selected.
      </div>
    );
  }

  const results = data?.raw_results || [];
  const refs = data?.summary_json?.references || [];

  if (loading) {
    return (
      <div className="mt-4 rounded-xl border border-neutral-200 bg-white p-4">
        Loading links…
      </div>
    );
  }

  if (!data) {
    return (
      <div className="mt-4 rounded-xl border border-dashed border-neutral-300 p-4">
        No links yet. Submit a query.
      </div>
    );
  }

  if (results.length === 0 && refs.length === 0) {
    return <div className="text-sm text-neutral-600">No links available.</div>;
  }

  return (
    <div className="space-y-3">
      {results.length > 0
        ? results.map((r, idx) => (
            <a
              key={idx}
              href={r.url}
              target="_blank"
              rel="noreferrer"
              className="block rounded-xl border border-neutral-200 bg-white p-4 hover:bg-neutral-50"
            >
              <div className="text-sm font-semibold text-neutral-900">
                {r.title || r.url}
              </div>
              {r.url && (
                <div className="mt-1 truncate text-xs text-neutral-500">
                  {r.url}
                </div>
              )}
              {r.content && (
                <div className="mt-2 line-clamp-3 text-sm text-neutral-700">
                  {r.content}
                </div>
              )}
            </a>
          ))
        : refs.map((r) => (
            <a
              key={r.index}
              href={r.url}
              target="_blank"
              rel="noreferrer"
              className="block rounded-xl border border-neutral-200 bg-white p-4 hover:bg-neutral-50"
            >
              <div className="text-sm font-semibold text-neutral-900">
                [{r.index}] {r.title || r.url}
              </div>
              {r.url && (
                <div className="mt-1 truncate text-xs text-neutral-500">
                  {r.url}
                </div>
              )}
            </a>
          ))}
    </div>
  );
}
