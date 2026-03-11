"use client";

import React, { useEffect, useMemo, useState } from "react";
import { useUser } from "@clerk/nextjs";
import { useRouter } from "next/navigation";

type LibraryRecentItem = {
  session_id: string;
  request_id: string;
  query: string;
  created_at: string;
};

export default function LibraryPage() {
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

  const [items, setItems] = useState<LibraryRecentItem[]>([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [q, setQ] = useState("");

  useEffect(() => {
    if (!isLoaded) return;
    if (!email) {
      setItems([]);
      setLoading(false);
      setError(null);
      return;
    }

    const controller = new AbortController();

    const fetchItems = async () => {
      setLoading(true);
      setError(null);
      try {
        const apiBase =
          process.env.NEXT_PUBLIC_API_BASE_URL ?? "http://127.0.0.1:8000";
        const url = new URL("/api/v1/library/recent", apiBase);
        url.searchParams.set("email", email);
        url.searchParams.set("limit", "100");

        const res = await fetch(url.toString(), {
          method: "GET",
          signal: controller.signal,
          headers: { Accept: "application/json" },
        });

        if (!res.ok) throw new Error(`Request failed (${res.status})`);

        const data = (await res.json()) as { results?: LibraryRecentItem[] };
        setItems(Array.isArray(data?.results) ? data.results : []);
      } catch (e) {
        if ((e as any)?.name === "AbortError") return;
        setError(e instanceof Error ? e.message : "Failed to load");
        setItems([]);
      } finally {
        setLoading(false);
      }
    };

    fetchItems();
    return () => controller.abort();
  }, [email, isLoaded]);

  const filtered = useMemo(() => {
    const needle = q.trim().toLowerCase();
    if (!needle) return items;
    return items.filter((it) => (it.query || "").toLowerCase().includes(needle));
  }, [items, q]);

  return (
    <div className="min-h-screen bg-neutral-50">
      <div className="mx-auto max-w-4xl px-6 py-10">
        <div className="mb-6">
          <h1 className="text-[22px] font-semibold text-neutral-900">Library</h1>
          <div className="mt-4 flex items-center gap-3">
            <input
              value={q}
              onChange={(e) => setQ(e.target.value)}
              placeholder="Search your threads..."
              className="h-10 w-full rounded-xl border border-neutral-200 bg-white px-3 text-[14px] text-neutral-900 shadow-sm outline-none focus:ring-2 focus:ring-neutral-200"
            />
          </div>
        </div>

        {!email && isLoaded && (
          <div className="rounded-2xl border border-neutral-200/80 bg-white p-5 text-[14px] text-neutral-600">
            Sign in to see your library.
          </div>
        )}

        {email && loading && (
          <div className="space-y-2">
            {Array.from({ length: 10 }).map((_, idx) => (
              <div
                key={idx}
                className="h-14 w-full animate-pulse rounded-2xl bg-neutral-200/60"
              />
            ))}
          </div>
        )}

        {email && !loading && error && (
          <div className="rounded-2xl border border-red-200 bg-white p-5 text-[14px] text-red-700">
            {error}
          </div>
        )}

        {email && !loading && !error && filtered.length === 0 && (
          <div className="rounded-2xl border border-neutral-200/80 bg-white p-5 text-[14px] text-neutral-600">
            No threads found.
          </div>
        )}

        {email && !loading && !error && filtered.length > 0 && (
          <div className="space-y-2">
            {filtered.map((it) => (
              <button
                key={it.session_id}
                type="button"
                onClick={() => router.push(`/search/${it.session_id}`)}
                className="group w-full rounded-2xl border border-neutral-200/80 bg-white p-4 text-left shadow-sm transition hover:bg-neutral-50"
              >
                <div className="text-[15px] font-medium text-neutral-900">
                  {it.query || "Untitled"}
                </div>
                <div className="mt-1 text-[12px] text-neutral-500">
                  {it.created_at ? new Date(it.created_at).toLocaleString() : ""}
                </div>
              </button>
            ))}
          </div>
        )}
      </div>
    </div>
  );
}
