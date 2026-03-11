import type { Metadata } from "next";
import { Inter, Roboto_Mono } from "next/font/google";
import "./globals.css";
import AppSidebar from "./_components/AppSidebar";
import Header from "./_components/Header";
import { ClerkProvider } from "@clerk/nextjs";

// 👉 Reuse the same variable names, just swap the fonts
const geistSans = Inter({
  variable: "--font-geist-sans",
  subsets: ["latin"],
  weight: ["400", "500", "600", "700"],
});

const geistMono = Roboto_Mono({
  variable: "--font-geist-mono",
  subsets: ["latin"],
  weight: ["400", "500", "700"],
});

export const metadata: Metadata = {
  title: "Perplexity Clone",
  description: "Perplexity-style UI built with Next.js",
};

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <ClerkProvider>
      <html lang="en">
        <body
          className={`${geistSans.variable} ${geistMono.variable} antialiased bg-[#FFFFFF] text-[#111111]`}
        >
          <AppSidebar />
          <main className="pl-16">
            <Header />
            {children}
          </main>
        </body>
      </html>
    </ClerkProvider>
  );
}
