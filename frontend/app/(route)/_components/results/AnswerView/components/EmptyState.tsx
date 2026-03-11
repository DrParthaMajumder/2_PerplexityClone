/**
  * EmptyState
  *
  * Small helper component used by the AnswerView to render UI for "empty" cases.
  * - variant="no-session": no session/library is selected
  * - variant="no-result": a session exists but there is no saved thread item yet and nothing is currently streaming
  */
export function EmptyState({
  variant,
}: {
  variant: "no-session" | "no-result";
}) {
  if (variant === "no-session") {
    return (
      <div className="mt-4 rounded-xl border border-dashed border-neutral-300 p-4">
        No session selected.
      </div>
    );
  }

  return (
    <div className="mt-4 rounded-xl border border-dashed border-neutral-300 p-4">
      No result found for this session. Try searching again.
    </div>
  );
}
