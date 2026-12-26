import { useState } from "react";
import { Link, useNavigate, useOutletContext } from "react-router";
import FieldError from "../components/FieldError";
import { buttonPrimary, card, focusRing, heading, input, label } from "../components/ui";
import { readErrors, userLogIn } from "../utilities";

export default function LogInPage() {
  const { setUser } = useOutletContext();
  const navigate = useNavigate();
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [errors, setErrors] = useState({});
  const [saving, setSaving] = useState(false);

  async function handleSubmit(event) {
    event.preventDefault();
    setSaving(true);
    setErrors({});
    try {
      setUser(await userLogIn(email, password));
      navigate("/dashboard");
    } catch (error) {
      setErrors(readErrors(error));
    } finally {
      setSaving(false);
    }
  }

  return (
    <section>
      <h1 className={heading}>Log in</h1>
      <form onSubmit={handleSubmit} className={`${card} space-y-4`} noValidate>
        <FieldError errors={errors} name="detail" />
        <div>
          <label htmlFor="email" className={label}>Email</label>
          <input id="email" type="email" autoComplete="email" value={email}
            onChange={(event) => setEmail(event.target.value)} className={input} aria-describedby="email-error" />
          <FieldError errors={errors} name="email" />
        </div>
        <div>
          <label htmlFor="password" className={label}>Password</label>
          <input id="password" type="password" autoComplete="current-password" value={password}
            onChange={(event) => setPassword(event.target.value)} className={input} aria-describedby="password-error" />
          <FieldError errors={errors} name="password" />
        </div>
        <button type="submit" disabled={saving} className={buttonPrimary}>
          {saving ? "Logging in…" : "Log in"}
        </button>
        <p className="text-sm">
          New here? <Link to="/signup" className={`font-semibold underline ${focusRing}`}>Create an account</Link>
        </p>
      </form>
    </section>
  );
}