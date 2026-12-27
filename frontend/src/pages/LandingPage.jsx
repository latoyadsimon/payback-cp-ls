import { useState } from "react";
import { Link, useNavigate, useOutletContext } from "react-router";
import { buttonPrimary, buttonSecondary } from "../components/ui";
import { userDemoLogIn } from "../utilities";

export default function LandingPage() {
  const { setUser } = useOutletContext();
  const navigate = useNavigate();
  const [error, setError] = useState("");

  // Day 5: one click logs in to the shared demo account, already full of sample debts.
  async function tryDemo() {
    try {
      setUser(await userDemoLogIn());
      navigate("/dashboard");
    } catch {
      setError("The demo isn't available right now. Try again in a minute.");
    }
  }

  return (
    <section className="py-12 text-center">
      <h1 className="font-marker text-5xl text-lime">Payback</h1>
      <p className="mx-auto mt-4 max-w-md text-lg">
        Keep an honest record of money between friends. Both of you agree on the debt, Payback sends the
        reminders, and nobody has to have the awkward conversation.
      </p>
      <p className="mt-2 text-sm text-sticker/70">For now, Payback doesn't move money. It only records what happened.</p>
      <div className="mt-8 flex flex-wrap justify-center gap-4">
        <Link to="/signup" className={buttonPrimary}>Create an account</Link>
        <Link to="/login" className={buttonSecondary}>Log in</Link>
        <button type="button" onClick={tryDemo} className={buttonSecondary}>Try the demo</button>
      </div>
      <p className="mt-3 text-sm text-sticker/70">No sign-up needed: the demo is full of sample debts and resets every night.</p>
      {error && <p role="alert" className="mt-3 font-semibold text-coral">{error}</p>}
    </section>
  );
}