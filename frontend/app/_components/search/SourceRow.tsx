"use client";
/**
 * 🧠 SourceRow Component
 *
 * Displays a row with:
 *  - an icon (e.g., source logo)
 *  - title and subtitle text
 *  - a toggle button to enable or disable the source
 *
 * Props:
 *  • icon: React.ReactNode → icon element
 *  • title: string → main label
 *  • subtitle: string → small descriptive text
 *  • active: boolean → current toggle state (on/off)
 *  • onToggle: () => void → callback when toggle is clicked
 *
 * Example:
 *  <SourceRow
 *    icon={<Globe />}
 *    title="Google"
 *    subtitle="Search results"
 *    active={true}
 *    onToggle={() => handleToggle("google")}
 *  />
 */

import React from "react";

export default function SourceRow({
  icon,
  title,
  subtitle,
  active,
  onToggle,
}: {
  icon: React.ReactNode;
  title: string;
  subtitle: string;
  active: boolean;
  onToggle: () => void;
}) {
  return (
    <div className="flex items-center justify-between gap-3 rounded-xl px-2.5 py-2 hover:bg-neutral-100/70">
      <div className="flex items-start gap-3">
        <span className="mt-0.5 text-[#1b6b69]">{icon}</span>
        <div>
          <div className="text-[15px] font-medium text-[#1b6b69]">{title}</div>
          <div className="text-[13px] text-neutral-500">{subtitle}</div>
        </div>
      </div>
      <button
        onClick={onToggle}
        className={[
          "relative h-6 w-10 rounded-full transition-all duration-200 ease-in-out",
          active ? "bg-[#1B7068]" : "bg-gray-500",
        ].join(" ")}
        aria-pressed={active}
      >
        <span
          className={[
            "absolute top-0.5 left-0.5 h-5 w-5 rounded-full shadow-md bg-white transition-all duration-200 ease-in-out",
            active ? "translate-x-4" : "translate-x-0",
          ].join(" ")}
        />
      </button>
    </div>
  );
}
