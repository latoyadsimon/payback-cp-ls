import { useState } from "react";
import { buttonDanger, input, label } from "./ui";

// Day 4: a dispute must say what's wrong, so the other person knows what to fix.
// Used for both debts and repayments. onSubmit gets the note; onCancel closes the form.
export default function DisputeForm({ id, onSubmit, onCancel }) {
  const [note, setNote] = useState("");

  return (
    <form
      className="w-full space-y-2 rounded-lg border border-coral/60 p-3"
      onSubmit={(event) => {
        event.preventDefault();
        onSubmit(note.trim());
      }}
    >
      <label htmlFor={id} className={label}>What's wrong?</label>
      <input id={id} value={note} maxLength={200} required autoFocus
        onChange={(event) => setNote(event.target.value)}
        placeholder="I only got $10, not $15" className={input} />
      <div className="flex gap-3">
        <button className={buttonDanger} disabled={!note.trim()}>Send dispute</button>
        <button type="button" className="text-sm font-semibold underline" onClick={onCancel}>Never mind</button>
      </div>
    </form>
  );
}