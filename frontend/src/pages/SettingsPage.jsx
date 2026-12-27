import { useState } from "react";
import { Link, useOutletContext } from "react-router";
import Avatar from "../components/Avatar";
import FieldError from "../components/FieldError";
import { buttonPrimary, card, focusRing, heading, input, label } from "../components/ui";
import { api, CURRENCIES, readErrors } from "../utilities";

export default function SettingsPage() {
  const { user, setUser } = useOutletContext();
  const [form, setForm] = useState({
    display_name: user.display_name,
    email: user.email,
    home_currency: user.home_currency,
    reminders_enabled: user.reminders_enabled,
    password: "",
  });
  const [errors, setErrors] = useState({});
  const [message, setMessage] = useState("");

  function handleChange(event) {
    const { name, type, checked, value } = event.target;
    setForm({ ...form, [name]: type === "checkbox" ? checked : value }); // checkboxes use .checked
  }

  async function handleSubmit(event) {
    event.preventDefault();
    setErrors({});
    setMessage("");
    const changes = { ...form };
    if (!changes.password) delete changes.password; // blank = keep the current password
    if (user.is_demo) {
      delete changes.email; // Day 5: the shared demo's login can't change
      delete changes.password;
    }
    try {
      const response = await api.patch("users/me/", changes);
      setUser(response.data); // the NavBar and every page see the new values right away
      setForm({ ...form, password: "" });
      setMessage("Saved.");
    } catch (error) {
      setErrors(readErrors(error));
    }
  }

  return (
    <section>
      <h1 className={heading}>Settings</h1>
      <form onSubmit={handleSubmit} className={`${card} space-y-4`} noValidate>
        <FieldError errors={errors} name="detail" />
        <div className="flex items-center gap-4">
          <Avatar tag={user.tag} size={64} />
          <p>Your tag is <strong>@{user.tag}</strong>. Your avatar comes from DiceBear and is made from your tag.</p>
        </div>
        <div>
          <label htmlFor="display_name" className={label}>Display name</label>
          <input id="display_name" name="display_name" value={form.display_name} onChange={handleChange} className={input} aria-describedby="display_name-error" />
          <FieldError errors={errors} name="display_name" />
        </div>
        <div>
          <label htmlFor="email" className={label}>Email</label>
          <input id="email" name="email" type="email" value={form.email} onChange={handleChange} className={input}
            disabled={user.is_demo} aria-describedby={user.is_demo ? "demo-login-note" : undefined} />
          <FieldError errors={errors} name="email" />
        </div>
        <div>
          <label htmlFor="home_currency" className={label}>Home currency (Dashboard totals use this)</label>
          <select id="home_currency" name="home_currency" value={form.home_currency} onChange={handleChange} className={input} aria-describedby="home_currency-error">
            {CURRENCIES.map((code) => <option key={code}>{code}</option>)}
          </select>
          <FieldError errors={errors} name="home_currency" />
        </div>
        <label htmlFor="reminders_enabled" className="flex items-center gap-2">
          <input id="reminders_enabled" type="checkbox" name="reminders_enabled" checked={form.reminders_enabled} onChange={handleChange} className={focusRing} />
          Email me reminders (you always see them under Alerts)
        </label>
        <div>
          <label htmlFor="password" className={label}>New password (leave blank to keep yours)</label>
          <input id="password" name="password" type="password" autoComplete="new-password" value={form.password} onChange={handleChange} className={input}
            disabled={user.is_demo} aria-describedby={user.is_demo ? "demo-login-note" : undefined} />
          {user.is_demo && (
            <p id="demo-login-note" className="mt-1 text-sm text-sticker/70">The demo account's email and password can't be changed.</p>
          )}
          <FieldError errors={errors} name="password" />
        </div>
        {message && <p role="status" className="rounded-lg bg-teal/30 px-3 py-2 font-semibold">{message}</p>}
        <button type="submit" className={buttonPrimary}>Save changes</button>
      </form>
      <p className="mt-6">
        <Link to="/settings/safety" className={`font-semibold text-lime underline ${focusRing}`}>Blocked and paused people →</Link>
      </p>
    </section>
  );
}