"use client";

import { Cpu } from "lucide-react";
import ModelRow from "./ModelRow";

export interface ModelConfig {
  label: string;
}

export default function ModelSelector({
  open,
  setOpen,
  selectedModel,
  setSelectedModel,
  models,
  closeSources,
}: {
  open: boolean;
  setOpen: (open: boolean) => void;
  selectedModel: string;
  setSelectedModel: (label: string) => void;
  models: ModelConfig[];
  closeSources: () => void;
}) {
  return (
    <div className="relative group">
      <button
        className="rounded-lg p-2 hover:bg-neutral-100"
        onClick={() => {
          setOpen(!open);
          closeSources();
        }}
      >
        <Cpu className="size-4" />
      </button>
      <span className="pointer-events-none absolute -top-10 right-0 z-50 whitespace-nowrap rounded-md bg-black px-2.5 py-1 text-xs font-medium text-white opacity-0 shadow transition-opacity duration-150 group-hover:opacity-100">
        Choose a model
      </span>
      {open && (
        <div
          className="absolute right-0 top-10 z-50 w-56 rounded-2xl border border-neutral-200/80 bg-white p-1 shadow-lg"
          onMouseLeave={() => setOpen(false)}
        >
          <div className="flex items-center justify-between px-3 py-2 text-sm font-medium text-neutral-800">
            <span>Models</span>
            <span className="text-neutral-500 text-xs">
              Selected: {selectedModel}
            </span>
          </div>
          <div className="my-1 h-px bg-neutral-200/80" />
          {models.map((m) => (
            <div key={m.label}>
              <ModelRow
                text={m.label}
                selected={selectedModel === m.label}
                onSelect={() => {
                  setSelectedModel(m.label);
                  setOpen(false);
                }}
              />
            </div>
          ))}
        </div>
      )}
    </div>
  );
}
