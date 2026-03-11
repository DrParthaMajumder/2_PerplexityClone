"use client";

import {
  SignedIn,
  SignedOut,
  SignInButton,
  SignUpButton,
  SignOutButton,
  UserButton,
} from "@clerk/nextjs";
import Link from "next/link";

export default function Header() {
  return (
    <header className="border-b border-neutral-200/80 bg-white/80 backdrop-blur">
      <div className="mx-auto max-w-6xl px-6 h-16 flex items-center justify-between">
        <Link href="/" className="flex items-center gap-2 text-neutral-900">
          <img src="/perplexity-color.svg" alt="Logo" className="h-6 w-6" />
          <span className="text-sm font-medium">Perplexity</span>
        </Link>
        <div className="flex items-center gap-2">
          <SignedOut>
            <SignInButton mode="modal">
              <button className="px-3 py-1.5 rounded-md border border-neutral-200 text-sm font-medium hover:bg-neutral-50">
                Sign in
              </button>
            </SignInButton>
            <SignUpButton mode="modal">
              <button className="px-3 py-1.5 rounded-md bg-neutral-900 text-white text-sm font-medium hover:bg-neutral-800">
                Sign up
              </button>
            </SignUpButton>
          </SignedOut>
          <SignedIn>
            <UserButton />
            <SignOutButton>
              <button className="px-3 py-1.5 rounded-md border border-neutral-200 text-sm font-medium hover:bg-neutral-50">
                Log out
              </button>
            </SignOutButton>
          </SignedIn>
        </div>
      </div>
    </header>
  );
}
