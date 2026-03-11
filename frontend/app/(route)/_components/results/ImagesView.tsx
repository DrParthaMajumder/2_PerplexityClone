"use client";

import { useLayoutEffect, useMemo, useState } from "react";
import { usePathname } from "next/navigation";
import axios from "axios";

type AgenticResult = {
  images?: string[];
};

function _extractLibIdFromPath(pathname: string): string | null {
  const parts = (pathname || "").split("/").filter(Boolean);
  if (parts.length >= 2 && (parts[0] === "search" || parts[0] === "research")) {
    return parts[1];
  }
  return null;
}

export default function ImagesView() {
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
          const payload = resp.data as {
            results?: Array<{ images?: string[] }>;
          };
          const latest = payload?.results?.[0];
          if (latest?.images && latest.images.length > 0) {
            setData({ images: latest.images });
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

  const images = data?.images || [];
  if (loading) {
    return (
      <div className="mt-4 rounded-xl border border-neutral-200 bg-white p-4">
        Loading images…
      </div>
    );
  }

  if (!data) {
    return (
      <div className="mt-4 rounded-xl border border-dashed border-neutral-300 p-4">
        No images yet. Submit a query.
      </div>
    );
  }

  if (images.length === 0) {
    return <div className="text-sm text-neutral-600">No images available.</div>;
  }

  return (
    <div className="grid grid-cols-2 gap-3 md:grid-cols-3">
      {images.map((src, idx) => (
        <a
          key={idx}
          href={src}
          target="_blank"
          rel="noreferrer"
          className="group block overflow-hidden rounded-xl border border-neutral-200 bg-white"
        >
          {/* eslint-disable-next-line @next/next/no-img-element */}
          <img
            src={src}
            alt=""
            className="h-40 w-full object-cover transition-transform duration-200 group-hover:scale-[1.02]"
          />
        </a>
      ))}
    </div>
  );
}
