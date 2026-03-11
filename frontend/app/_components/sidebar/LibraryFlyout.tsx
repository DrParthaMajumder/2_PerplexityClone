"use client";

import React, { useEffect, useMemo, useState } from "react";
import { Pin } from "lucide-react";
import { useUser } from "@clerk/nextjs";
import { useRouter } from "next/navigation";

import { useHoverFlyout } from "./useHoverFlyout";

const Row = ({
  text,
  active,
  onClick,
}: {
  text: string;
  active?: boolean;
  onClick?: () => void;
}) => (
  <button
    type="button"
    onClick={onClick}
    className={[
      "block w-full rounded-md px-2.5 py-2 text-left text-[15px]",
      active
        ? "bg-neutral-200/70 text-neutral-800"
        : "text-neutral-600 hover:bg-neutral-200/60",
    ].join(" ")}
  >
    {text}
  </button>
);

type LibraryRecentItem = {
  session_id: string;
  request_id: string;
  query: string;
  created_at: string;
};

export default function LibraryFlyout({
  children,
}: {
  children: React.ReactNode;
}) {
  const { open, onEnter, onLeave } = useHoverFlyout();
  const [pinned, setPinned] = useState(false);
  const router = useRouter();
  const { user, isLoaded } = useUser();

  const email = useMemo(() => {
    if (!isLoaded) return null;
    return (
      user?.primaryEmailAddress?.emailAddress ??
      user?.emailAddresses?.[0]?.emailAddress ??
      null
    );
  }, [isLoaded, user]);

  const [recent, setRecent] = useState<LibraryRecentItem[]>([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    if (!isLoaded) return;
    if (!email) {
      setRecent([]);
      setError(null);
      setLoading(false);
      return;
    }

    const controller = new AbortController();
    const fetchRecent = async () => {
      setLoading(true);
      setError(null);
      try {
        const apiBase =
          process.env.NEXT_PUBLIC_API_BASE_URL ?? "http://127.0.0.1:8000";
        const url = new URL("/api/v1/library/recent", apiBase);
        url.searchParams.set("email", email);
        url.searchParams.set("limit", "20");

        const res = await fetch(url.toString(), {
          method: "GET",
          signal: controller.signal,
          headers: {
            Accept: "application/json",
          },
        });

        if (!res.ok) {
          throw new Error(`Request failed (${res.status})`);
        }

        const data = (await res.json()) as { results?: LibraryRecentItem[] };
        setRecent(Array.isArray(data?.results) ? data.results : []);
      } catch (e) {
        if ((e as any)?.name === "AbortError") return;
        setError(e instanceof Error ? e.message : "Failed to load");
        setRecent([]);
      } finally {
        setLoading(false);
      }
    };

    fetchRecent();
    return () => controller.abort();
  }, [email, isLoaded]);

  return (
    <div className="relative" onMouseEnter={onEnter} onMouseLeave={onLeave}>
      {children}
      {(open || pinned) && (
        <div className="fixed left-16 top-0 bottom-0 z-50 w-80 border border-neutral-200/80 bg-neutral-50/95 shadow-lg">
          <div className="absolute -left-3 top-0 bottom-0 w-3" />

          <div className="flex h-full flex-col p-3">
            <div className="mb-2 flex items-center justify-between px-1">
              <div className="text-[15px] font-semibold text-neutral-800">
                Library
              </div>
              <button
                type="button"
                aria-pressed={pinned}
                onClick={() => setPinned((v) => !v)}
                className={[
                  "text-neutral-500 hover:text-neutral-800",
                  pinned ? "text-neutral-800" : "",
                ].join(" ")}
                title="Pin"
              >
                <Pin
                  className={[
                    "size-4",
                    pinned ? "rotate-[-30deg]" : "",
                  ].join(" ")}
                  strokeWidth={1.75}
                />
              </button>
            </div>

            <div className="my-2 h-px w-full bg-neutral-200/80" />

            <div className="px-1 text-[13px] font-semibold text-neutral-500">
              Recent
            </div>

            <div className="mt-1 flex-1 overflow-y-auto pr-1">
              {!email && isLoaded && (
                <div className="px-2.5 py-2 text-[13px] text-neutral-500">
                  Sign in to see your recent searches.
                </div>
              )}

              {email && loading && (
                <div className="space-y-1">
                  {Array.from({ length: 5 }).map((_, idx) => (
                    <div
                      key={idx}
                      className="h-9 w-full animate-pulse rounded-md bg-neutral-200/60"
                    />
                  ))}
                </div>
              )}

              {email && !loading && error && (
                <div className="px-2.5 py-2 text-[13px] text-red-600">
                  {error}
                </div>
              )}

              {email && !loading && !error && recent.length === 0 && (
                <div className="px-2.5 py-2 text-[13px] text-neutral-500">
                  No recent items.
                </div>
              )}

              {email && !loading && !error && recent.length > 0 &&
                recent.map((item, idx) => (
                  <Row
                    key={item.session_id}
                    text={item.query}
                    active={idx === 0}
                    onClick={() => router.push(`/search/${item.session_id}`)}
                  />
                ))}

              <a
                href="/library"
                className="mt-2 block px-1 text-[13px] font-medium text-neutral-500 hover:text-neutral-700"
              >
                View All
              </a>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
