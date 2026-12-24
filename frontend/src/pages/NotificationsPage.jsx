import { useEffect, useState } from "react";
import { useNavigate } from "react-router";
import { buttonSecondary, heading } from "../components/ui";
import { api } from "../utilities";

export default function NotificationsPage() {
  const [notes, setNotes] = useState(null);
  const navigate = useNavigate();

  function load() {
    api.get("notifications/").then((response) => setNotes(response.data));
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

  if (!notes) return <p>Loading…</p>;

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
      {notes.length === 0 && <p className="text-sticker/70">You're all caught up.</p>}
      {Object.entries(groups).map(([day, dayNotes]) => (
        <div key={day} className="mb-6">
          <h2 className="mb-2 text-sm font-bold uppercase text-sticker/60">{day}</h2>
          <ul className="space-y-2">
            {dayNotes.map((note) => (
              <li key={note.id} className={`flex items-start gap-3 rounded-lg p-3 ${note.is_read ? "bg-white/5" : "bg-sticker text-asphalt"}`}>
                <button onClick={() => open(note)} className="flex-1 text-left">
                  <span className="block text-xs font-bold uppercase">{note.kind_label}{!note.is_read && " · new"}</span>
                  <span className={note.is_read ? "" : "font-semibold"}>{note.message}</span>
                </button>
                <button onClick={() => remove(note)} aria-label="Delete notification" className="text-sm opacity-70 hover:text-coral">✕</button>
              </li>
            ))}
          </ul>
        </div>
      ))}
    </section>
  );
}