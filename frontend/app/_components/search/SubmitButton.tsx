"use client";

import { useEffect, useState } from "react";
import { ArrowUpRight, AudioLines } from "lucide-react";

export default function SubmitButton({
  q,
  onClick,
}: {
  q: string;
  onClick: () => void | Promise<void>;
}) {
  const [mounted, setMounted] = useState(false);

  useEffect(() => {
    setMounted(true);
  }, []);

  const trimmed = q.trim();
  const isEmpty = trimmed === "";
  const showEmptyState = !mounted || isEmpty;

  return (
    <div className="relative group">
      <button
        className="ml-1 grid size-9 place-items-center rounded-lg bg-[#1b6b69] text-white hover:bg-[#145452]"
        onClick={() => {
          void onClick();
        }}
      >
        {showEmptyState ? (
          <AudioLines className="size-4" />
        ) : (
          <ArrowUpRight className="size-4" />
        )}
      </button>
      <span className="pointer-events-none absolute -top-10 right-0 z-50 whitespace-nowrap rounded-md bg-black px-2.5 py-1 text-xs font-medium text-white opacity-0 shadow transition-opacity duration-150 group-hover:opacity-100">
        {showEmptyState ? "Voice mode" : "Press Enter to search"}
      </span>
    </div>
  );
}
