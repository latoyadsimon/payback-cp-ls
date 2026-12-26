import { Link } from "react-router";
import { focusRing } from "../components/ui";

export default function NotFoundPage() {
  return (
    <section className="py-16 text-center">
      <h1 className="-rotate-2 font-marker text-5xl text-coral [text-shadow:0_0_14px_color-mix(in_srgb,var(--color-coral)_45%,transparent)]">404</h1>
      <p className="mt-4">That page doesn't exist, or it isn't yours to see.</p>
      <Link to="/" className={`mt-6 inline-block font-semibold text-lime underline ${focusRing}`}>Go home</Link>
    </section>
  );
}