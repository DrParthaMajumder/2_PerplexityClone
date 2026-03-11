"use client";

import { KeyboardEvent } from "react";

/**
 * SearchTextInput Component
 *
 * A reusable search input component that supports both search and research modes.
 * Features keyboard interaction (Enter key submission) and controlled input behavior.
 *
 * @param q - Current search query string (controlled value)
 * @param mode - Operation mode: "search" or "research" - affects placeholder text
 * @param onChange - Callback function triggered when input value changes
 * @param onSubmit - Callback function triggered when user submits (Enter key)
 * @param placeholder - Optional custom placeholder text (overrides mode-based placeholder)
 *
 * @example
 * <SearchTextInput
 *   q={searchQuery}
 *   mode="search"
 *   onChange={setSearchQuery}
 *   onSubmit={handleSearch}
 * />
 */

export default function SearchTextInput({
  q,
  mode,
  onChange,
  onSubmit,
  placeholder,
}: {
  q: string;
  mode: "search" | "research";
  onChange: (value: string) => void;
  onSubmit: () => void | Promise<void>;
  placeholder?: string;
}) {
  const handleKeyDown = (e: KeyboardEvent<HTMLInputElement>) => {
    if (e.key === "Enter") {
      e.preventDefault();
      void onSubmit();
    }
  };

  return (
    <div className="flex items-center gap-3 px-1">
      <input
        value={q}
        onChange={(e) => onChange(e.target.value)}
        onKeyDown={handleKeyDown}
        placeholder={
          placeholder ||
          (mode === "search" ? "Search anything" : "Research anything")
        }
        className="flex-1 border-0 bg-transparent py-2 text-[15px] outline-none placeholder:text-neutral-400"
      />
    </div>
  );
}
