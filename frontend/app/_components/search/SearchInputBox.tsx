"use client";
/**
 * 🧠 SearchInputBox Component
 *
 * Main search interface similar to Perplexity’s homepage.
 * Handles:
 *  - Query input (search bar)
 *  - Mode switching (Search 🔍 or Research ⚛️)
 *  - Model selection popover (Gemini, GPT-5, etc.)
 *  - Source toggling popover (Web, Academic, Social, Finance)
 *  - Authentication flow with Clerk
 *  - Dynamic route navigation using Next.js router
 *
 * Features:
 *  • Saves pending search to localStorage if user not signed in.
 *  • Restores last query/mode when user returns.
 *  • Opens sign-in modal if unauthenticated, else routes to `/search/[id]` or `/research/[id]`.
 *
 * Props:
 *  - initialQ?: string → Optional pre-filled query
 *  - initialMode?: "search" | "research" → Default search mode
 *
 * Example:
 *  <SearchInputBox initialQ="AI in medicine" initialMode="research" />
 */

import { useEffect, useState } from "react";
import {
  Paperclip,
  Mic,
  GraduationCap,
  Share2,
  BadgeDollarSign,
  Globe,
} from "lucide-react";
import { useAuth, useClerk } from "@clerk/nextjs";
import { useRouter } from "next/navigation";
import SearchTextInput from "./SearchTextInput";
import ModeToggleGroup from "./ModeToggleGroup";
import SourceSelector, { SourceKey, SourceItemConfig } from "./SourceSelector";
import ModelSelector, { ModelConfig } from "./ModelSelector";
import SubmitButton from "./SubmitButton";
// Source config used to render the sources popover
const SOURCE_ITEMS: SourceItemConfig[] = [
  {
    key: "web",
    title: "Web",
    subtitle: "Search across the entire Internet",
    icon: <Globe className="size-4" />,
  },
  {
    key: "academic",
    title: "Academic",
    subtitle: "Search academic papers",
    icon: <GraduationCap className="size-4" />,
  },
  {
    key: "social",
    title: "Social",
    subtitle: "Discussions and opinions",
    icon: <Share2 className="size-4" />,
  },
  {
    key: "finance",
    title: "Finance",
    subtitle: "Search SEC filings",
    icon: <BadgeDollarSign className="size-4" />,
  },
];

// Model options for the model picker
const MODELS: ModelConfig[] = [
  { label: "gemini-3-pro-preview" },
  { label: "gemini-3-flash-preview" },
];

export default function SearchInputBox({
  initialSearchQuery = "",
  initialSearchType = "search",
  initialLibId,
  variant = "home",
}: {
  initialSearchQuery?: string;
  initialSearchType?: "search" | "research";
  initialLibId?: string;
  variant?: "home" | "bottom";
}) {
  const [searchQuery, setSearchQuery] = useState(() => {
    if (initialSearchQuery) return initialSearchQuery;
    try {
      const saved = localStorage.getItem("pending_search");
      if (!saved) return "";
      const parsed = JSON.parse(saved) as { q?: unknown };
      return typeof parsed?.q === "string" ? parsed.q : "";
    } catch {
      return "";
    }
  });
  const [searchType, setSearchType] = useState<"search" | "research">(() => {
    try {
      const saved = localStorage.getItem("pending_search");
      if (!saved) return initialSearchType;
      const parsed = JSON.parse(saved) as { mode?: unknown };
      return parsed?.mode === "research" ? "research" : initialSearchType;
    } catch {
      return initialSearchType;
    }
  });
  const [libId, setLibId] = useState<string>(initialLibId || "");
  const [source, setSource] = useState<SourceKey>("web");
  const [selectedModel, setSelectedModel] = useState("gemini-3-pro-preview");

  const [submitting, setSubmitting] = useState(false);

  const [openSources, setOpenSources] = useState(false);
  const [openModels, setOpenModels] = useState(false);

  const { isSignedIn } = useAuth();
  const { openSignIn } = useClerk();
  const router = useRouter();

  useEffect(() => {
    console.log("SearchInputBox state changed", {
      searchQuery,
      searchType,
      source,
      selectedModel,
    });
  }, [searchQuery, searchType, source, selectedModel]);

  const handleSubmit = async () => {
    const query = searchQuery.trim();
    if (!query) return;
    const sessionId =
      libId ||
      (typeof crypto !== "undefined" && "randomUUID" in crypto
        ? crypto.randomUUID()
        : `${Date.now()}-${Math.floor(Math.random() * 1e9)}`);
    if (!libId) setLibId(sessionId);

    const dest = `/${searchType}/${sessionId}?q=${encodeURIComponent(query)}`;
    if (!isSignedIn) {
      // Open Clerk modal, no redirect. User stays here; on next submit while signed-in, we'll navigate.
      try {
        localStorage.setItem(
          "pending_search",
          JSON.stringify({ q: query, mode: searchType }),
        );
      } catch {}
      openSignIn();
      return;
    }

    setSubmitting(true);
    router.push(dest);
    setSubmitting(false);
  };
  // chips removed

  if (variant === "bottom") {
    return (
      <section className="mx-auto flex w-full max-w-3xl flex-col gap-3">
        <div className="w-full rounded-2xl border border-neutral-200/80 bg-white p-3 shadow-sm">
          <SearchTextInput
            q={searchQuery}
            mode={searchType}
            onChange={setSearchQuery}
            onSubmit={handleSubmit}
            placeholder="Ask a follow-up"
          />

          <div className="mt-2 flex items-center justify-between">
            <ModeToggleGroup
              searchType={searchType}
              setSearchType={setSearchType}
            />

            <div className="flex items-center gap-2 text-neutral-700">
              <SourceSelector
                open={openSources}
                setOpen={setOpenSources}
                activeSource={source}
                setActiveSource={setSource}
                items={SOURCE_ITEMS}
              />
              <ModelSelector
                open={openModels}
                setOpen={setOpenModels}
                selectedModel={selectedModel}
                setSelectedModel={setSelectedModel}
                models={MODELS}
                closeSources={() => setOpenSources(false)}
              />
              <div className="relative group">
                <button className="rounded-lg p-2 hover:bg-neutral-100">
                  <Paperclip className="size-4" />
                </button>
                <span className="pointer-events-none absolute -top-10 right-0 z-50 whitespace-nowrap rounded-md bg-black px-2.5 py-1 text-xs font-medium text-white opacity-0 shadow transition-opacity duration-150 group-hover:opacity-100">
                  Attach
                </span>
              </div>
              <div className="relative group">
                <button className="rounded-lg p-2 hover:bg-neutral-100">
                  <Mic className="size-4" />
                </button>
                <span className="pointer-events-none absolute -top-10 right-0 z-50 whitespace-nowrap rounded-md bg-black px-2.5 py-1 text-xs font-medium text-white opacity-0 shadow transition-opacity duration-150 group-hover:opacity-100">
                  Dictation
                </span>
              </div>
              <SubmitButton
                q={submitting ? "..." : searchQuery}
                onClick={handleSubmit}
              />
            </div>
          </div>
        </div>
      </section>
    );
  }

  return (
    <section className="mx-auto mt-28 flex w-full max-w-3xl flex-col items-center gap-8">
      <h1 className="text-5xl font-semibold tracking-tight text-[#173d3d]">
        perplexity
      </h1>

      <div className="w-full rounded-2xl border border-neutral-200/80 bg-white p-3 shadow-sm">
        {/* Top row: input */}
        <SearchTextInput
          q={searchQuery}
          mode={searchType}
          onChange={setSearchQuery}
          onSubmit={handleSubmit}
        />

        {/* Bottom control bar inside card */}
        <div className="mt-2 flex items-center justify-between">
          <ModeToggleGroup
            searchType={searchType}
            setSearchType={setSearchType}
          />

          <div className="flex items-center gap-2 text-neutral-700">
            <SourceSelector
              open={openSources}
              setOpen={setOpenSources}
              activeSource={source}
              setActiveSource={setSource}
              items={SOURCE_ITEMS}
            />
            <ModelSelector
              open={openModels}
              setOpen={setOpenModels}
              selectedModel={selectedModel}
              setSelectedModel={setSelectedModel}
              models={MODELS}
              closeSources={() => setOpenSources(false)}
            />
            <div className="relative group">
              <button className="rounded-lg p-2 hover:bg-neutral-100">
                <Paperclip className="size-4" />
              </button>
              <span className="pointer-events-none absolute -top-10 right-0 z-50 whitespace-nowrap rounded-md bg-black px-2.5 py-1 text-xs font-medium text-white opacity-0 shadow transition-opacity duration-150 group-hover:opacity-100">
                Attach
              </span>
            </div>
            <div className="relative group">
              <button className="rounded-lg p-2 hover:bg-neutral-100">
                <Mic className="size-4" />
              </button>
              <span className="pointer-events-none absolute -top-10 right-0 z-50 whitespace-nowrap rounded-md bg-black px-2.5 py-1 text-xs font-medium text-white opacity-0 shadow transition-opacity duration-150 group-hover:opacity-100">
                Dictation
              </span>
            </div>
            <SubmitButton
              q={submitting ? "..." : searchQuery}
              onClick={handleSubmit}
            />
          </div>
        </div>
      </div>

      {/* chips row removed */}
    </section>
  );
}
