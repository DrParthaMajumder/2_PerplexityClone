"use client";

import { SignUp } from "@clerk/nextjs";
import Image from "next/image";

export default function SignUpPage() {
  return (
    <div className="min-h-dvh bg-neutral-50 grid place-items-center px-6 py-10">
      <div className="w-full max-w-md">
        <div className="text-center mb-6">
          <Image
            src="/perplexity-color.svg"
            alt="Perplexity"
            width={36}
            height={36}
            className="mx-auto"
          />
          <h2 className="mt-4 text-[22px] font-semibold text-neutral-900">
            Create account
          </h2>
          <p className="mt-1 text-sm text-neutral-600">Start your journey</p>
        </div>
        <SignUp
          appearance={{
            elements: {
              card: "shadow-none border border-neutral-200/80 rounded-xl bg-white",
              headerTitle: "hidden",
              headerSubtitle: "hidden",
              formFieldInput:
                "rounded-lg border-neutral-200 focus:border-neutral-400 focus:ring-0",
              socialButtonsBlockButton:
                "border border-neutral-200 text-neutral-800 hover:bg-neutral-50",
              footerActionLink: "text-neutral-900 hover:opacity-80",
              formButtonPrimary:
                "bg-neutral-900 hover:bg-neutral-800 text-white text-sm font-medium rounded-lg",
            },
          }}
          routing="path"
          path="/sign-up"
          signInUrl="/sign-in"
        />
      </div>
    </div>
  );
}
