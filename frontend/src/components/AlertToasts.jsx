import { useEffect } from "react";
import { useNavigate } from "react-router";
import { api } from "../utilities";

// Day 5: the pop-ups in the corner when a new alert arrives.
// Each one closes by itself after 8 seconds; clicking it opens the debt and marks it read.
const SHOW_FOR_MS = 8000;

function Toast({ note, dismiss, onOpened }) {
  const navigate = useNavigate();

  useEffect(() => {
    const timer = setTimeout(() => dismiss(note.id), SHOW_FOR_MS);
    return () => clearTimeout(timer); // closed early: cancel the timer
  }, [note.id, dismiss]);

  async function open() {
    dismiss(note.id);
    try {
      await api.patch(`notifications/${note.id}/`, { is_read: true });
    } finally {
      onOpened(); // the Alerts count goes down right away
      navigate(note.debt ? `/debts/${note.debt}` : "/notifications");
    }
  }

  return (
    <li className="flex items-start gap-3 rounded-xl bg-sticker p-4 text-asphalt shadow-lg ring-2 ring-lime">
      <button type="button" onClick={open} className="flex-1 text-left">
        <span className="block text-xs font-bold uppercase">{note.kind_label}</span>
        <span className="text-sm font-semibold">{note.message}</span>
      </button>
      <button type="button" onClick={() => dismiss(note.id)} aria-label="Close alert" className="text-sm opacity-70 hover:text-coral">
        ✕
      </button>
    </li>
  );
}

export default function AlertToasts({ toasts, dismiss, onOpened }) {
  return (
    // aria-live: screen readers read new alerts out loud without moving the focus
    <ul aria-live="polite" aria-label="New alerts" className="fixed right-4 bottom-4 z-50 w-80 max-w-[calc(100vw-2rem)] space-y-2">
      {toasts.map((note) => (
        <Toast key={note.id} note={note} dismiss={dismiss} onOpened={onOpened} />
      ))}
    </ul>
  );
}