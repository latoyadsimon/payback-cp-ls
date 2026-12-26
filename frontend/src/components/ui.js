// Day 4: shared Tailwind class lists. Change a button here and every button changes.
// Day 5: graffiti-sticker look. The page is asphalt too, so shadows carry a sticker-colored edge
// that keeps the asphalt outline visible on dark backgrounds.
export const card =
  "rounded-2xl border-4 border-asphalt bg-sticker p-5 text-asphalt shadow-[0_0_0_2px_var(--color-sticker),5px_5px_0_0_var(--color-grape)]";
// inline-block: some buttons are <Link>s, and inline elements can't move when pressed.
export const buttonPrimary =
  "inline-block rounded-xl border-2 border-asphalt bg-lime px-4 py-2 font-bold text-asphalt shadow-[3px_3px_0_0_var(--color-asphalt),3px_3px_0_2px_var(--color-sticker)] transition hover:brightness-95 active:translate-x-0.5 active:translate-y-0.5 active:shadow-none disabled:translate-0 disabled:opacity-50 disabled:shadow-none motion-reduce:transition-none motion-reduce:active:translate-0 focus:outline-none focus-visible:ring-2 focus-visible:ring-grape focus-visible:ring-offset-2 focus-visible:ring-offset-asphalt";
export const buttonSecondary =
  "inline-block rounded-xl border-2 border-current px-4 py-2 font-bold hover:bg-current/10 disabled:opacity-50 focus:outline-none focus-visible:ring-2 focus-visible:ring-grape focus-visible:ring-offset-2 focus-visible:ring-offset-asphalt";
export const buttonDanger =
  "inline-block rounded-xl border-2 border-coral px-4 py-2 font-bold hover:bg-coral/10 disabled:opacity-50 focus:outline-none focus-visible:ring-2 focus-visible:ring-grape focus-visible:ring-offset-2 focus-visible:ring-offset-asphalt";
export const input =
  "mt-1 block w-full rounded-xl border-2 border-asphalt bg-white px-3 py-2 text-asphalt focus:border-grape focus:outline-none focus:ring-2 focus:ring-grape/40";
export const label = "block text-sm font-semibold";
// A smaller version of the landing page title: marker font, slight tilt, soft spray glow.
export const heading =
  "mb-6 w-fit origin-left -rotate-1 font-marker text-3xl text-lime [text-shadow:0_0_14px_color-mix(in_srgb,var(--color-lime)_45%,transparent)]";
// For clickable things that aren't one of the buttons above.
export const focusRing =
  "rounded focus:outline-none focus-visible:ring-2 focus-visible:ring-grape focus-visible:ring-offset-2 focus-visible:ring-offset-asphalt";
// Small underlined actions. The danger one has a coral underline, because coral words are too faint on cream cards.
export const textButton = `text-sm font-semibold underline underline-offset-4 ${focusRing}`;
export const textButtonDanger = `${textButton} decoration-coral decoration-2`;
