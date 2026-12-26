import { useEffect, useState } from "react";
import { useNavigate } from "react-router";
import EmptyState from "../components/EmptyState";
import Spinner from "../components/Spinner";
import { buttonSecondary, focusRing, heading } from "../components/ui";
import { api } from "../utilities";

export default function NotificationsPage() {
  const [notes, setNotes] = useState(null);
  const [error, setError] = useState("");
  const navigate = useNavigate();

  function load() {
    api.get("notifications/")
      .then((response) => setNotes(response.data))
      .catch(() => setError("Couldn't load your notifications. Try refreshing the page."));
  }
  useEffect(load, []);

  async function open(note) {
    if (!note.is_read) await api.patch(`notifications/${note.id}/`, { is_read: true });
    navigate(`/debts/${note.debt}`); // every notification links to its debt
  }

  async function markAllRead() {
    await api.post("notifications/read-all/");
    load();
  }

  async function remove(note) {
    await api.delete(`notifications/${note.id}/`);
    setNotes(notes.filter((item) => item.id !== note.id));
  }

  if (error && !notes) return <p role="alert" className="text-coral">{error}</p>;
  if (!notes) return <Spinner />;

  // Group by day: { "Mon, Dec 21": [note, note], ... } (the API already sends newest first)
  const groups = {};
  for (const note of notes) {
    const day = new Date(note.created_at).toLocaleDateString("en-US", { weekday: "short", month: "short", day: "numeric" });
    (groups[day] ||= []).push(note);
  }

  return (
    <section>
      <div className="flex items-center justify-between">
        <h1 className={heading}>Notifications</h1>
        {notes.some((note) => !note.is_read) && (
          <button onClick={markAllRead} className={buttonSecondary}>Mark all read</button>
        )}
      </div>
      {notes.length === 0 && <EmptyState doodle="bell" title="You're all caught up.">New alerts will show up here.</EmptyState>}
      {Object.entries(groups).map(([day, dayNotes]) => (
        <div key={day} className="mb-6">
          <h2 className="mb-2 text-sm font-bold uppercase text-sticker/70">{day}</h2>
          <ul className="space-y-2">
            {dayNotes.map((note) => (
              <li key={note.id} className={`flex items-start gap-3 rounded-lg p-3 ${note.is_read ? "bg-sticker/5" : "bg-sticker text-asphalt"}`}>
                <button onClick={() => open(note)} className={`flex-1 text-left ${focusRing}`}>
                  <span className="block text-xs font-bold uppercase">{note.kind_label}{!note.is_read && " · new"}</span>
                  <span className={note.is_read ? "" : "font-semibold"}>{note.message}</span>
                </button>
                <button onClick={() => remove(note)} aria-label="Delete notification" className={`px-1 text-sm opacity-70 hover:opacity-100 ${focusRing}`}>✕</button>
              </li>
            ))}
          </ul>
        </div>
      ))}
    </section>
  );
}