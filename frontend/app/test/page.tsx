import React from "react";
import ReactMarkdown from "react-markdown";
import type { Components } from "react-markdown";
import remarkGfm from "remark-gfm";
import rehypeSanitize from "rehype-sanitize";

type CodeProps = React.ComponentPropsWithoutRef<"code"> & {
  inline?: boolean;
};

const summary = `Python is a widely used, general-purpose computer programming language known for its versatility and ease of use.

### Overview
Python is a general-purpose computer programming language that can be applied to virtually any task. It is recognized for its incredible versatility across various domains.

### Key Features
*   **Versatility:** Python is highly versatile, suitable for a wide range of applications.
*   **Interpreted Language:** It is an interpreted language, meaning it automatically converts code from machine-readable to human-readable formats.
*   **Dynamically Typed:** Python is dynamically typed, distinguishing it from statically typed languages.
*   **Ease of Use:** Its ease of use, flexibility, and scalability contribute significantly to its rapid growth and popularity.

### Common Uses
Python's versatility allows it to be used for:
*   Web development
*   Automation
*   Data analysis
*   Software testing
*   Building web and mobile applications
*   Developing scientific applications
*   Game development

### History & Community
Python was developed in 1991 by Guido van Rossum. Its name was inspired by Rossum’s appreciation for the old BBC series "Monty Python’s Flying Circus." The text mentions specific goals for its creation, but these are not detailed.

### Additional Benefits
Python is one of the most widely used programming languages available, often surpassing others like Java, C#, and R in usage. Its rapid growth is attributed to its flexibility, scalability, and ease of use, enabling developers to build a variety of applications with ease.`;

export function Answer({ markdown }: { markdown: string }) {
  const markdownComponents: Components = {
    h3: (props) => (
      <h3
        className="mt-8 pt-4 text-xl font-semibold border-t border-zinc-200/70 dark:border-zinc-800"
        {...props}
      />
    ),
    p: (props) => (
      <p className="my-4 text-zinc-800 dark:text-zinc-200" {...props} />
    ),
    ul: (props) => (
      <ul
        className="list-disc marker:text-zinc-400 pl-6 space-y-1"
        {...props}
      />
    ),
    li: (props) => (
      <li className="text-zinc-800 dark:text-zinc-200" {...props} />
    ),
    strong: (props) => (
      <strong
        className="font-semibold text-zinc-900 dark:text-zinc-100"
        {...props}
      />
    ),
    hr: (props) => (
      <hr className="my-8 border-zinc-200/70 dark:border-zinc-800" {...props} />
    ),
    blockquote: (props) => (
      <blockquote
        className="border-l-4 border-zinc-300 dark:border-zinc-700 pl-4 italic text-zinc-700 dark:text-zinc-300"
        {...props}
      />
    ),
    code: ({ inline, children, ...props }: CodeProps) =>
      inline ? (
        <code
          className="px-1 py-0.5 rounded bg-zinc-100 dark:bg-zinc-800"
          {...props}
        >
          {children}
        </code>
      ) : (
        <code
          className="block p-4 rounded bg-zinc-950/95 text-zinc-100 text-sm overflow-x-auto"
          {...props}
        >
          {children}
        </code>
      ),
  };

  return (
    <div className="mx-auto max-w-3xl p-6 bg-white dark:bg-zinc-900 rounded-xl border border-zinc-200/60 dark:border-zinc-800 shadow-sm">
      <div className="mb-4 inline-flex items-center gap-2">
        <span className="text-xs font-medium px-2.5 py-1 rounded-full bg-zinc-100 dark:bg-zinc-800 text-zinc-700 dark:text-zinc-200 border border-zinc-200/70 dark:border-zinc-700/70">
          Answer
        </span>
      </div>

      <div className="prose prose-slate prose-lg dark:prose-invert max-w-none leading-relaxed">
        <ReactMarkdown
          remarkPlugins={[remarkGfm]}
          rehypePlugins={[rehypeSanitize]}
          components={markdownComponents}
        >
          {markdown}
        </ReactMarkdown>
      </div>
    </div>
  );
}

export default function Page() {
  return <Answer markdown={summary} />;
}
