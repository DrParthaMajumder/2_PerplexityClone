"use client";
/**
 * 🧠 ModelRow Component
 *
 * Displays a selectable row (button) with:
 *  - main text label
 *  - an optional badge (e.g., "Pro", "Beta")
 *  - a checkmark icon when selected
 *
 * Props:
 *  • text: string → the name or label to display
 *  • selected?: boolean → whether this row is currently selected
 *  • badge?: string → small tag beside text (optional)
 *  • onSelect: () => void → called when the row is clicked
 *
 * Example:
 *  <ModelRow
 *    text="Gemini Pro"
 *    badge="Default"
 *    selected={true}
 *    onSelect={() => handleModelSelect("Gemini Pro")
 *  />
 */

import React from "react";
import { Check } from "lucide-react";

export default function ModelRow({
  text,
  selected,
  badge,
  onSelect,
}: {
  text: string;
  selected?: boolean;
  badge?: string;
  onSelect: () => void;
}) {
  return (
    <button
      onClick={onSelect}
      className="flex w-full items-center justify-between rounded-lg px-3 py-2 text-[15px] text-neutral-700 hover:bg-neutral-100"
    >
      <div className="flex items-center gap-2">
        <span>{text}</span>
        {badge && (
          <span className="rounded-md border border-yellow-300 bg-yellow-50 px-1.5 py-0.5 text-[11px] font-medium text-yellow-700">
            {badge}
          </span>
        )}
      </div>
      {selected && <Check className="size-4 text-[#1b6b69]" />}
    </button>
  );
}
