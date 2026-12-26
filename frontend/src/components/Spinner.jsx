// Shown while a page loads. Screen readers always hear "Loading…". People who turn off motion
// see the word instead of relying on a ring that no longer spins.
export default function Spinner() {
  return (
    <div role="status" className="flex items-center gap-3 py-6">
      <svg viewBox="0 0 40 40" aria-hidden="true" className="size-10 animate-spin motion-reduce:animate-none">
        <circle cx="20" cy="20" r="15" fill="none" strokeWidth="6" className="stroke-sticker/20" />
        <path d="M20 5a15 15 0 0 1 15 15" fill="none" strokeWidth="6" strokeLinecap="round" className="stroke-grape" />
      </svg>
      <span className="sr-only motion-reduce:not-sr-only">Loading…</span>
    </div>
  );
}
