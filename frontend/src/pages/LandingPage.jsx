import { Link } from "react-router";
import { buttonPrimary, buttonSecondary } from "../components/ui";

// Paint drips under the title: where each one hangs, how long it is, and when it starts to run.
const drips = ["left-[14%] h-7 delay-150", "left-[21%] h-3 delay-500", "left-[58%] h-10 delay-300", "left-[83%] h-5 delay-700"];

export default function LandingPage() {
  return (
    <section className="py-12 text-center">
      <div className="mx-auto w-fit -rotate-3">
        <h1 className="font-marker text-7xl text-lime [text-shadow:0_0_6px_color-mix(in_srgb,var(--color-lime)_60%,transparent),0_0_28px_color-mix(in_srgb,var(--color-lime)_50%,transparent),0_0_64px_color-mix(in_srgb,var(--color-lime)_30%,transparent)] sm:text-9xl">
          Payback
        </h1>
        {/* Decoration only. The drips run down once on load; with reduced motion they're simply there. */}
        <div aria-hidden="true" className="relative mx-auto h-2 w-11/12 rounded-full bg-lime shadow-[0_0_18px_color-mix(in_srgb,var(--color-lime)_50%,transparent)]">
          {drips.map((drip) => (
            <span key={drip} className={`absolute top-1 w-1.5 origin-top rounded-b-full bg-lime transition-transform duration-1000 ease-out starting:scale-y-0 motion-reduce:transition-none ${drip}`} />
          ))}
        </div>
      </div>
      <p className="mx-auto mt-16 max-w-md text-lg">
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