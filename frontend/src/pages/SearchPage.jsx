import { useState } from "react";
import { Link } from "react-router";
import Avatar from "../components/Avatar";
import EmptyState from "../components/EmptyState";
import FieldError from "../components/FieldError";
import HonestyBadge from "../components/HonestyBadge";
import { buttonPrimary, buttonSecondary, card, heading, input, label, textButton, textButtonDanger } from "../components/ui";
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
          <FieldError errors={errors} name="detail" />
        </div>
        <button className={buttonPrimary}>Search</button>
      </form>

      {message && <p role="status" className="mt-4 font-semibold text-lime">{message}</p>}
      {people && people.length === 0 && (
        <div className="mt-6">
          <EmptyState doodle="search" title="No one found with that tag.">Check the spelling, or ask your friend for their exact @tag.</EmptyState>
        </div>
      )}
      <ul className="mt-6 space-y-3">
        {people?.map((person) => (
          <li key={person.tag} className={`${card} flex flex-wrap items-center gap-4`}>
            <Avatar tag={person.tag} size={48} />
            <div className="flex-1">
              <p className="font-semibold">{person.display_name} <span className="font-normal text-asphalt/70">@{person.tag}</span></p>
              <HonestyBadge honesty={person.honesty} />
            </div>
            <Link to={`/debts/new?friend=${person.tag}`} className={buttonSecondary}>Record a debt</Link>
            <button onClick={() => limit(person, "pause")} className={textButton}>Pause</button>
            <button onClick={() => limit(person, "block")} className={textButtonDanger}>Block</button>
          </li>
        ))}
      </ul>
    </section>
  );
}