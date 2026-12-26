import { useState } from "react";
import { Link, useNavigate, useOutletContext } from "react-router";
import FieldError from "../components/FieldError";
import { buttonPrimary, card, focusRing, heading, input, label } from "../components/ui";
import { readErrors, userSignUp } from "../utilities";

export default function SignUpPage() {
  const { setUser } = useOutletContext();
  const navigate = useNavigate();
  const [form, setForm] = useState({ email: "", password: "", tag: "", display_name: "" });
  const [errors, setErrors] = useState({});
  const [saving, setSaving] = useState(false);

  // One handler for every input: the input's name says which key to change.
  function handleChange(event) {
    setForm({ ...form, [event.target.name]: event.target.value });
  }

  async function handleSubmit(event) {
    event.preventDefault(); // stop the browser from reloading the page
    setSaving(true);
    setErrors({});
    try {
      const user = await userSignUp({ ...form, tag: form.tag.replace(/^@/, "").toLowerCase() });
      setUser(user); // Django already set the login cookies
      navigate("/dashboard");
    } catch (error) {
      setErrors(readErrors(error)); // keep what they typed; show what's wrong
    } finally {
      setSaving(false);
    }
  }

  return (
    <section>
      <h1 className={heading}>Sign up</h1>
      <form onSubmit={handleSubmit} className={`${card} space-y-4`} noValidate>
        <FieldError errors={errors} name="detail" />
        <div>
          <label htmlFor="email" className={label}>Email</label>
          <input id="email" name="email" type="email" autoComplete="email" required
            value={form.email} onChange={handleChange} className={input} aria-describedby="email-error" />
          <FieldError errors={errors} name="email" />
        </div>
        <div>
          <label htmlFor="password" className={label}>Password</label>
          <input id="password" name="password" type="password" autoComplete="new-password" required
            value={form.password} onChange={handleChange} className={input} aria-describedby="password-error" />
          <FieldError errors={errors} name="password" />
        </div>
        <div>
          <label htmlFor="tag" className={label}>Your @tag (how friends find you)</label>
          <input id="tag" name="tag" placeholder="e.g. latoya_s" required
            value={form.tag} onChange={handleChange} className={input} aria-describedby="tag-help tag-error" />
          <p id="tag-help" className="mt-1 text-xs text-asphalt/70">3–20 lowercase letters, numbers or _</p>
          <FieldError errors={errors} name="tag" />
        </div>
        <div>
          <label htmlFor="display_name" className={label}>Display name</label>
          <input id="display_name" name="display_name" required
            value={form.display_name} onChange={handleChange} className={input} aria-describedby="display_name-error" />
          <FieldError errors={errors} name="display_name" />
        </div>
        <button type="submit" disabled={saving} className={buttonPrimary}>
          {saving ? "Creating…" : "Create account"}
        </button>
        <p className="text-sm">
          Already have an account? <Link to="/login" className={`font-semibold underline ${focusRing}`}>Log in</Link>
        </p>
      </form>
    </section>
  );
}