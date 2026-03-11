"use client";

import { Globe } from "lucide-react";
import SourceRow from "./SourceRow";
import type { ReactNode } from "react";

export type SourceKey = "web" | "academic" | "social" | "finance";

export interface SourceItemConfig {
  key: SourceKey;
  title: string;
  subtitle: string;
  icon: ReactNode;
}

export default function SourceSelector({
  open,
  setOpen,
  activeSource,
  setActiveSource,
  items,
}: {
  open: boolean;
  setOpen: (open: boolean) => void;
  activeSource: SourceKey;
  setActiveSource: (key: SourceKey) => void;
  items: SourceItemConfig[];
}) {
  return (
    <div className="relative group">
      <button
        onClick={() => {
          setOpen(!open);
        }}
        className="rounded-lg p-2 hover:bg-neutral-100"
      >
        <Globe className="size-4" />
      </button>
      <span className="pointer-events-none absolute -top-10 right-0 z-50 whitespace-nowrap rounded-md bg-black px-2.5 py-1 text-xs font-medium text-white opacity-0 shadow transition-opacity duration-150 group-hover:opacity-100">
        Set sources for search
      </span>
      {open && (
        <div
          className="absolute right-0 top-10 z-50 w-64 rounded-2xl border border-neutral-200/80 bg-white p-2 shadow-lg"
          onMouseLeave={() => setOpen(false)}
        >
          {items.map(({ key, title, subtitle, icon }) => (
            <SourceRow
              key={key}
              active={activeSource === key}
              icon={icon}
              title={title}
              subtitle={subtitle}
              onToggle={() => setActiveSource(key)}
            />
          ))}
        </div>
      )}
    </div>
  );
}
