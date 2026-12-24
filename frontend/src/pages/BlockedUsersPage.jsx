import { useEffect, useState } from "react";
import Avatar from "../components/Avatar";
import FieldError from "../components/FieldError";
import { buttonPrimary, card, heading, input, label } from "../components/ui";
import { useConfirm } from "../hooks/useConfirm";
import { api, readErrors } from "../utilities";

export default function BlockedUsersPage() {
  const [blocks, setBlocks] = useState([]);
  const [form, setForm] = useState({ blocked_tag: "", level: "pause", reason: "" });
  const [errors, setErrors] = useState({});
  const [confirm, confirmDialog] = useConfirm();

  function load() {
    api.get("blocks/").then((response) => setBlocks(response.data));
  }
  useEffect(load, []);

  async function handleAdd(event) {
    event.preventDefault();
    const tag = form.blocked_tag.replace(/^@/, "").toLowerCase();
    if (tag) {
      const ok = await confirm({
        title: `${form.level === "block" ? "Block" : "Pause"} @${tag}?`,
        message: "They won't be able to send you new debts. Your existing debts stay.",
        confirmLabel: form.level === "block" ? "Yes, block" : "Yes, pause",
        danger: true,
      });
      if (!ok) return;
    }
    setErrors({});
    try {
      await api.post("blocks/", { ...form, blocked_tag: form.blocked_tag.replace(/^@/, "").toLowerCase() });
      setForm({ blocked_tag: "", level: "pause", reason: "" });
      load();
    } catch (error) {
      setErrors(readErrors(error));
    }
  }

  async function changeLevel(block, level) {
    const ok = await confirm({
      title: `Change @${block.blocked_tag} to ${level}?`,
      message: level === "block" ? "They also won't find you in search any more." : "They'll be able to find you in search again, but still can't send you new debts.",
      confirmLabel: "Change it",
    });
    if (!ok) return; // the dropdown still shows the old level, because it reads block.level
    await api.patch(`blocks/${block.id}/`, { level });
    load();
  }

  async function remove(block) {
    const ok = await confirm({
      title: `Remove the ${block.level} on @${block.blocked_tag}?`,
      message: "They'll be able to send you debt requests again.",
      confirmLabel: "Yes, remove",
      danger: true,
    });
    if (!ok) return;
    await api.delete(`blocks/${block.id}/`);
    load();
  }

  return (
    <section>
      {confirmDialog}
      <h1 className={heading}>Blocked &amp; paused</h1>
      <p className="mb-6 text-sm text-sticker/80">
        <strong>Pause</strong>: they can't send you new debts. <strong>Block</strong>: they also can't find you in
        search. Either way, debts you already have together stay on record.
      </p>

      <form onSubmit={handleAdd} className={`${card} mb-6 grid gap-3 sm:grid-cols-4 sm:items-end`} noValidate>
        <div>
          <label htmlFor="blocked_tag" className={label}>@tag</label>
          <input id="blocked_tag" value={form.blocked_tag} onChange={(event) => setForm({ ...form, blocked_tag: event.target.value })} className={input} />
        </div>
        <div>
          <label htmlFor="level" className={label}>Level</label>
          <select id="level" value={form.level} onChange={(event) => setForm({ ...form, level: event.target.value })} className={input}>
            <option value="pause">Pause</option>
            <option value="block">Block</option>
          </select>
        </div>
        <div>
          <label htmlFor="reason" className={label}>Reason (only you see it)</label>
          <input id="reason" value={form.reason} onChange={(event) => setForm({ ...form, reason: event.target.value })} className={input} />
        </div>
        <button className={buttonPrimary}>Add</button>
        <div className="sm:col-span-4">
          <FieldError errors={errors} name="blocked_tag" />
          <FieldError errors={errors} name="non_field_errors" />
        </div>
      </form>

      {blocks.length === 0 && <p className="text-sticker/70">You haven't paused or blocked anyone.</p>}
      <ul className="space-y-3">
        {blocks.map((block) => (
          <li key={block.id} className={`${card} flex flex-wrap items-center gap-4`}>
            <Avatar tag={block.blocked_tag} />
            <div className="flex-1">
              <p className="font-semibold">{block.blocked_name} <span className="font-normal text-gray-500">@{block.blocked_tag}</span></p>
              {block.reason && <p className="text-sm text-gray-600">{block.reason}</p>}
            </div>
            <label className="sr-only" htmlFor={`level-${block.id}`}>Level for @{block.blocked_tag}</label>
            <select id={`level-${block.id}`} value={block.level} onChange={(event) => changeLevel(block, event.target.value)} className="rounded border px-2 py-1">
              <option value="pause">Pause</option>
              <option value="block">Block</option>
            </select>
            <button onClick={() => remove(block)} className="text-sm font-semibold text-coral underline">Remove</button>
          </li>
        ))}
      </ul>
    </section>
  );
}