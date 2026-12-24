import { Link } from "react-router";
import { buttonPrimary, buttonSecondary } from "../components/ui";

export default function LandingPage() {
  return (
    <section className="py-12 text-center">
      <h1 className="font-marker text-5xl text-lime">Payback</h1>
      <p className="mx-auto mt-4 max-w-md text-lg">
        Keep an honest record of money between friends. Both of you agree on the debt, Payback sends the
        reminders, and nobody has to have the awkward conversation.
      </p>
      <p className="mt-2 text-sm text-sticker/70">Payback never moves money. It only records what happened.</p>
      <div className="mt-8 flex justify-center gap-4">
        <Link to="/signup" className={buttonPrimary}>Create an account</Link>
        <Link to="/login" className={buttonSecondary}>Log in</Link>
      </div>
    </section>
  );
}