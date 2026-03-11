import type { ComponentPropsWithoutRef, ReactNode } from "react";
import type { Components } from "react-markdown";

type CodeProps = ComponentPropsWithoutRef<"code"> & {
  inline?: boolean;
  children?: ReactNode;
};

export const markdownComponents: Components = {
  h1: (props) => (
    <h1 className="mt-8 text-2xl font-semibold text-neutral-900" {...props} />
  ),
  h2: (props) => (
    <h2 className="mt-8 text-xl font-semibold text-neutral-900" {...props} />
  ),
  h3: (props) => (
    <h3 className="mt-7 text-lg font-semibold text-neutral-900" {...props} />
  ),
  p: (props) => <p className="my-4 leading-7 text-neutral-800" {...props} />,
  ul: (props) => <ul className="my-4 list-disc space-y-2 pl-6" {...props} />,
  ol: (props) => <ol className="my-4 list-decimal space-y-2 pl-6" {...props} />,
  li: (props) => <li className="leading-7 text-neutral-800" {...props} />,
  strong: (props) => (
    <strong className="font-semibold text-neutral-900" {...props} />
  ),
  blockquote: (props) => (
    <blockquote
      className="my-4 border-l-2 border-neutral-300 pl-4 italic text-neutral-700"
      {...props}
    />
  ),
  hr: (props) => <hr className="my-8 border-neutral-200" {...props} />,
  code: ({ inline, children, ...props }: CodeProps) =>
    inline ? (
      <code
        className="rounded bg-neutral-100 px-1 py-0.5 text-[0.9em] text-neutral-900"
        {...props}
      >
        {children}
      </code>
    ) : (
      <pre className="my-4 overflow-x-auto rounded-lg bg-neutral-900 p-4 text-sm text-neutral-50">
        <code {...props}>{children}</code>
      </pre>
    ),
};
