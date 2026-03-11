"use client";

import {
  Plus,
  Library,
  Bell,
  ExternalLink,
  Download,
} from "lucide-react";
import Item from "./sidebar/Item";
import LibraryFlyout from "./sidebar/LibraryFlyout";
import { SignedIn, SignedOut, UserButton } from "@clerk/nextjs";
import { useRouter } from "next/navigation";
import Link from "next/link";

export default function AppSidebar() {
  const router = useRouter();
  return (
    <aside className="fixed left-0 top-0 z-40 h-dvh w-16 border-r border-neutral-200/80 bg-neutral-50/90 backdrop-blur supports-[backdrop-filter]:bg-neutral-50/70">
      <div className="flex h-full flex-col items-center justify-between py-4">
        <div className="flex flex-col items-center gap-3">
          <Link
            href="/"
            className="grid size-10 place-items-center rounded-xl text-neutral-900"
            aria-label="Home"
          >
            <img
              src="/perplexity-color.svg"
              alt="Perplexity"
              className="h-6 w-6"
            />
          </Link>

          <button
            className="grid size-10 place-items-center rounded-full bg-neutral-900 text-neutral-50 shadow-sm transition hover:bg-neutral-800"
            title="New"
            aria-label="New"
            onClick={() => router.push("/")}
          >
            <Plus className="size-5" strokeWidth={1.75} />
          </button>

          <div className="mt-1 flex flex-col items-center gap-4">
            <LibraryFlyout>
              <Item label="Library" href="/library">
                <Library className="size-5" strokeWidth={1.75} />
              </Item>
            </LibraryFlyout>
          </div>
        </div>

        <div className="flex flex-col items-center gap-4">
          <Item label="Notifications">
            <Bell className="size-5" strokeWidth={1.75} />
          </Item>
          <SignedIn>
            <div className="grid size-10 place-items-center">
              <UserButton
                appearance={{
                  elements: {
                    userButtonAvatarBox: "size-10",
                    userButtonPopoverCard: "rounded-xl",
                  },
                }}
              />
            </div>
          </SignedIn>
          <SignedOut>
            <div className="grid size-10 place-items-center rounded-full bg-neutral-200/80 text-neutral-700">
              <span className="text-[11px] font-medium">AU</span>
            </div>
          </SignedOut>
          <Item label="Upgrade">
            <ExternalLink className="size-5" strokeWidth={1.75} />
          </Item>
          <Item label="Install">
            <Download className="size-5" strokeWidth={1.75} />
          </Item>
        </div>
      </div>
    </aside>
  );
}
