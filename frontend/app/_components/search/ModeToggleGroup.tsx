"use client";

import { Atom, Search } from "lucide-react";

export default function ModeToggleGroup({
  searchType,
  setSearchType,
}: {
  searchType: "search" | "research";
  setSearchType: (type: "search" | "research") => void;
}) {
  return (
    <div className="flex items-center gap-2">
      <div className="relative group">
        <button
          onClick={() => setSearchType("search")}
          className={`grid size-9 place-items-center rounded-lg border ${
            searchType === "search"
              ? "border-teal-700 bg-teal-50 text-teal-800"
              : "border-neutral-300/70 bg-neutral-100 text-neutral-700 hover:bg-neutral-200/70"
          }`}
        >
          <Search className="size-4" />
        </button>
        <div className="pointer-events-none absolute -top-16 left-0 z-50 w-max rounded-md bg-black px-3 py-2 text-xs text-white opacity-0 shadow-lg transition-opacity duration-150 group-hover:opacity-100">
          <div className="text-sm font-semibold">Search</div>
          <div className="mt-0.5 text-[11px] text-neutral-200">
            Fast answers to everyday questions
          </div>
          <span className="absolute left-6 top-full -mt-1 block h-2 w-2 rotate-45 bg-black"></span>
        </div>
      </div>
      <div className="relative group">
        <button
          onClick={() => setSearchType("research")}
          className={`grid size-9 place-items-center rounded-lg border ${
            searchType === "research"
              ? "border-teal-700 bg-teal-50 text-teal-800"
              : "border-neutral-300/70 bg-neutral-100 text-neutral-700 hover:bg-neutral-200/70"
          }`}
        >
          <Atom className="size-4" />
        </button>
        <div className="pointer-events-none absolute -top-16 left-0 z-50 w-max rounded-md bg-black px-3 py-2 text-xs text-white opacity-0 shadow-lg transition-opacity duration-150 group-hover:opacity-100">
          <div className="text-sm font-semibold">Research</div>
          <div className="mt-0.5 text-[11px] text-neutral-200">
            Deep research on any topic
          </div>
          <span className="absolute left-6 top-full -mt-1 block h-2 w-2 rotate-45 bg-black"></span>
        </div>
      </div>
    </div>
  );
}
