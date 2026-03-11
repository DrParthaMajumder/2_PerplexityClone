"use client";

import React from "react";

export default function Item({
  children,
  label,
  active,
  href = "#",
  title,
}: {
  children: React.ReactNode;
  label: string;
  active?: boolean;
  href?: string;
  title?: string;
}) {
  return (
    <a
      href={href}
      aria-label={title ?? label}
      className="group flex w-16 flex-col items-center gap-1 rounded-xl px-1 py-1 text-center"
      aria-current={active ? "page" : undefined}
    >
      <div
        className={[
          "grid size-10 place-items-center rounded-xl transition-colors",
          active
            ? "bg-neutral-200/80 text-neutral-900"
            : "text-neutral-600 hover:text-neutral-900 hover:bg-neutral-200/60",
        ].join(" ")}
      >
        {children}
      </div>
      <span
        className={[
          "text-[13px] leading-none",
          active ? "text-neutral-800 font-semibold" : "text-neutral-500",
        ].join(" ")}
      >
        {label}
      </span>
    </a>
  );
}
