import { useState } from "react";
import { Link } from "react-router";
import Avatar from "../components/Avatar";
import FieldError from "../components/FieldError";
import HonestyBadge from "../components/HonestyBadge";
import { buttonPrimary, card, heading, input, label } from "../components/ui";
import { useConfirm } from "../hooks/useConfirm";
import { api, readErrors } from "../utilities";

export default function SearchPage() {
  const [tag, setTag] = useState("");
  const [people, setPeople] = useState(null);
  const [errors, setErrors] = useState({});
  const [message, setMessage] = useState("");
  const [confirm, confirmDialog] = useConfirm();

  async function handleSearch(event) {
    event.preventDefault();
    setErrors({});
    setMessage("");
    try {
      const response = await api.get("users/", { params: { tag } });
      setPeople(response.data);
    } catch (error) {
      setErrors(readErrors(error));
      setPeople(null);
    }
  }

  async function limit(person, level) {
    const verb = level === "pause" ? "Pause" : "Block";
    const ok = await confirm({
      title: `${verb} @${person.tag}?`,
      message: level === "pause"
        ? `@${person.tag} won't be able to send you new debts. Your existing debts stay.`
        : `@${person.tag} won't be able to send you new debts or find you in search. Your existing debts stay.`,
      confirmLabel: `Yes, ${verb.toLowerCase()}`,
      danger: true,
    });
    if (!ok) return;
    try {
      await api.post("blocks/", { blocked_tag: person.tag, level });
      setMessage(`${verb}d @${person.tag}. Manage this in Settings → Blocked users.`);
    } catch (error) {
      setMessage(Object.values(readErrors(error)).join(" "));
    }
  }

  return (
    <section>
      {confirmDialog}
      <h1 className={heading}>Find people</h1>
      <form onSubmit={handleSearch} className={`${card} flex flex-wrap items-end gap-3`}>
        <div className="flex-1">
          <label htmlFor="tag" className={label}>Search by @tag</label>
          <input id="tag" value={tag} onChange={(event) => setTag(event.target.value)} placeholder="@sam"
            className={input} aria-describedby="tag-error" />
          <FieldError errors={errors} name="tag" />
        </div>
        <button className={buttonPrimary}>Search</button>
      </form>

      {message && <p role="status" className="mt-4 font-semibold text-lime">{message}</p>}
      {people && people.length === 0 && <p className="mt-6 text-sticker/70">No one found with that tag.</p>}
      <ul className="mt-6 space-y-3">
        {people?.map((person) => (
          <li key={person.tag} className={`${card} flex flex-wrap items-center gap-4`}>
            <Avatar tag={person.tag} size={48} />
            <div className="flex-1">
              <p className="font-semibold">{person.display_name} <span className="font-normal text-gray-500">@{person.tag}</span></p>
              <HonestyBadge honesty={person.honesty} />
            </div>
            <Link to={`/debts/new?friend=${person.tag}`} className={buttonPrimary}>Record a debt</Link>
            <button onClick={() => limit(person, "pause")} className="text-sm font-semibold underline">Pause</button>
            <button onClick={() => limit(person, "block")} className="text-sm font-semibold text-coral underline">Block</button>
          </li>
        ))}
      </ul>
    </section>
  );
}