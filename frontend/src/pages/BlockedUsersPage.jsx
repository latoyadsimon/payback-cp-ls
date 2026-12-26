import { useEffect, useState } from "react";
import Avatar from "../components/Avatar";
import EmptyState from "../components/EmptyState";
import FieldError from "../components/FieldError";
import Spinner from "../components/Spinner";
import { buttonPrimary, card, focusRing, heading, input, label, textButtonDanger } from "../components/ui";
import { useConfirm } from "../hooks/useConfirm";
import { api, readErrors } from "../utilities";

export default function BlockedUsersPage() {
  const [blocks, setBlocks] = useState(null); // null until the list has loaded
  const [form, setForm] = useState({ blocked_tag: "", level: "pause", reason: "" });
  const [loadError, setLoadError] = useState("");
  const [errors, setErrors] = useState({});
  const [confirm, confirmDialog] = useConfirm();

  function load() {
    api.get("blocks/")
      .then((response) => {
        setBlocks(response.data);
        setLoadError("");
      })
      .catch(() => setLoadError("Couldn't load your list. Try refreshing the page."));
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
      <p className="mb-6 text-sm text-sticker/70">
        <strong>Pause</strong>: they can't send you new debts. <strong>Block</strong>: they also can't find you in
        search. Either way, debts you already have together stay on record.
      </p>

      <form onSubmit={handleAdd} className={`${card} mb-6 grid gap-3 sm:grid-cols-4 sm:items-end`} noValidate>
        <div>
          <label htmlFor="blocked_tag" className={label}>@tag</label>
          <input id="blocked_tag" value={form.blocked_tag} onChange={(event) => setForm({ ...form, blocked_tag: event.target.value })} className={input} aria-describedby="blocked_tag-error" />
        </div>
        <div>
          <label htmlFor="level" className={label}>Level</label>
          <select id="level" value={form.level} onChange={(event) => setForm({ ...form, level: event.target.value })} className={input} aria-describedby="level-error">
            <option value="pause">Pause</option>
            <option value="block">Block</option>
          </select>
        </div>
        <div>
          <label htmlFor="reason" className={label}>Reason (only you see it)</label>
          <input id="reason" value={form.reason} onChange={(event) => setForm({ ...form, reason: event.target.value })} className={input} aria-describedby="reason-error" />
        </div>
        <button className={buttonPrimary}>Add</button>
        <div className="sm:col-span-4">
          <FieldError errors={errors} name="blocked_tag" />
          <FieldError errors={errors} name="level" />
          <FieldError errors={errors} name="reason" />
          <FieldError errors={errors} name="non_field_errors" />
          <FieldError errors={errors} name="detail" />
        </div>
      </form>

      {loadError && <p role="alert" className="text-coral">{loadError}</p>}
      {!blocks && !loadError && <Spinner />}
      {blocks?.length === 0 && <EmptyState doodle="shield" title="All good here">You haven't paused or blocked anyone.</EmptyState>}
      <ul className="space-y-3">
        {blocks?.map((block) => (
          <li key={block.id} className={`${card} flex flex-wrap items-center gap-4`}>
            <Avatar tag={block.blocked_tag} />
            <div className="flex-1">
              <p className="font-semibold">{block.blocked_name} <span className="font-normal text-asphalt/70">@{block.blocked_tag}</span></p>
              {block.reason && <p className="text-sm text-asphalt/70">{block.reason}</p>}
            </div>
            <label className="sr-only" htmlFor={`level-${block.id}`}>Level for @{block.blocked_tag}</label>
            <select id={`level-${block.id}`} value={block.level} onChange={(event) => changeLevel(block, event.target.value)} className={`border px-2 py-1 ${focusRing}`}>
              <option value="pause">Pause</option>
              <option value="block">Block</option>
            </select>
            <button onClick={() => remove(block)} className={textButtonDanger}>Remove</button>
          </li>
        ))}
      </ul>
    </section>
  );
}