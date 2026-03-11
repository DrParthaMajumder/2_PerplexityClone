"use client";

import type { ComponentType } from "react";
import { Image as ImageIcon, Link as LinkIcon, Sparkles } from "lucide-react";

export type ResultView = "answer" | "links" | "images" | "videos";

const RESULT_TABS: Array<{
  id: ResultView;
  label: string;
  icon: ComponentType<{ className?: string }>;
}> = [
  { id: "answer", label: "Answer", icon: Sparkles },
  { id: "links", label: "Links", icon: LinkIcon },
  { id: "images", label: "Images", icon: ImageIcon },
];

export default function ResultTabs({
  activeView,
  basePath,
  query,
}: {
  activeView: ResultView;
  basePath: string;
  query: string;
}) {
  const renderTab = (tab: (typeof RESULT_TABS)[number]) => {
    const isActive = tab.id === activeView;
    const params = new URLSearchParams();
    if (query) params.set("q", query);
    if (tab.id !== "answer") params.set("view", tab.id);
    const href = `${basePath}${params.toString() ? `?${params.toString()}` : ""}`;
    const Icon = tab.icon;
    return (
      <a
        key={tab.id}
        href={href}
        className="relative flex h-12 items-center gap-2"
      >
        <Icon
          className={[
            "size-4",
            isActive ? "text-neutral-900" : "text-neutral-500",
          ].join(" ")}
        />
        <span
          className={[
            "text-[13px] font-medium",
            isActive ? "text-neutral-900" : "text-neutral-500",
          ].join(" ")}
        >
          {tab.label}
        </span>
        {isActive && (
          <span className="absolute bottom-0 left-0 right-0 h-0.5 rounded-full bg-neutral-900" />
        )}
      </a>
    );
  };

  return (
    <div className="flex items-center justify-center gap-10 border-b border-neutral-200/80 text-sm">
      {RESULT_TABS.map(renderTab)}
    </div>
  );
}
