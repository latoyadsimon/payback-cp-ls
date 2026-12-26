import { Link } from "react-router";

// Two dots and a smile, so every doodle looks like it belongs to the same crew.
function Face({ x, y }) {
  return (
    <g transform={`translate(${x} ${y})`}>
      <circle cx="-7" cy="-3" r="2.5" stroke="none" className="fill-asphalt" />
      <circle cx="7" cy="-3" r="2.5" stroke="none" className="fill-asphalt" />
      <path d="M-6 4q6 6 12 0" fill="none" strokeWidth="3" className="stroke-asphalt" />
    </g>
  );
}

// Each doodle is drawn on a 96 x 96 grid. The cream outline comes from the <svg> below.
const DOODLES = {
  // A spray can with a puff of paint: nothing on the wall yet.
  can: (
    <>
      <rect x="30" y="36" width="36" height="50" rx="7" className="fill-grape" />
      <path d="M36 36q0-10 12-10t12 10z" className="fill-teal" />
      <rect x="43" y="15" width="10" height="11" rx="2" className="fill-asphalt" />
      <path d="M32 18h-1M22 12h-1M22 24h-1M12 8h-1M11 18h-1M12 28h-1" fill="none" strokeWidth="5" className="stroke-teal" />
      <Face x="48" y="61" />
    </>
  ),
  // A happy star: nothing waiting on you.
  star: (
    <>
      <path d="M48 12l10 23 25 2-19 17 6 25-22-13-22 13 6-25-19-17 25-2z" className="fill-teal" />
      <path d="M14 18v10M9 23h10M82 72v10M77 77h10" fill="none" className="stroke-grape" />
      <Face x="48" y="49" />
    </>
  ),
  // A bell having a nap: no new alerts.
  bell: (
    <>
      <path d="M40 78a8 8 0 0 0 16 0z" className="fill-teal" />
      <path d="M20 76q8-8 8-28a20 20 0 0 1 40 0q0 20 8 28z" className="fill-grape" />
      <path d="M37 52q4 4 8 0M51 52q4 4 8 0M44 62q4 3 8 0" fill="none" strokeWidth="3" className="stroke-asphalt" />
      <path d="M72 10h12l-12 13h12" fill="none" strokeWidth="4" className="stroke-teal" />
    </>
  ),
  // A magnifying glass with raised eyebrows: no match.
  search: (
    <>
      <path d="M62 62l21 21" fill="none" strokeWidth="10" />
      <circle cx="42" cy="42" r="28" className="fill-teal" />
      <path d="M31 31q4-4 8 0M47 29q4-4 8 0" fill="none" strokeWidth="3" className="stroke-asphalt" />
      <circle cx="35" cy="40" r="2.5" stroke="none" className="fill-asphalt" />
      <circle cx="51" cy="40" r="2.5" stroke="none" className="fill-asphalt" />
      <circle cx="43" cy="52" r="4" stroke="none" className="fill-asphalt" />
    </>
  ),
  // A shield that hasn't had to do anything: nobody blocked.
  shield: (
    <>
      <path d="M48 10l32 11v24q0 28-32 41-32-13-32-41V21z" className="fill-grape" />
      <Face x="48" y="46" />
    </>
  ),
  // A coin with a paint drip: no repayments yet.
  coin: (
    <>
      <path d="M30 66v20M42 70v10M62 68v14" fill="none" strokeWidth="6" className="stroke-teal" />
      <circle cx="48" cy="42" r="31" className="fill-teal" />
      <circle cx="48" cy="42" r="22" fill="none" strokeWidth="3" className="stroke-asphalt" />
      <Face x="48" y="42" />
    </>
  ),
};

const actionStyle =
  "mt-1 inline-block rounded py-1 font-semibold text-lime underline focus:outline-none focus-visible:ring-2 focus-visible:ring-grape focus-visible:ring-offset-2 focus-visible:ring-offset-asphalt";

// A friendly "nothing to show" message. `to` + `action` add a link when there's a useful next step.
// The doodle is decoration, so screen readers skip it and just read the words.
export default function EmptyState({ doodle, title, children, to, action }) {
  return (
    <div className="flex items-center gap-5 py-4">
      <svg viewBox="0 0 96 96" aria-hidden="true" strokeWidth="4" strokeLinecap="round" strokeLinejoin="round"
        className="size-20 shrink-0 -rotate-6 stroke-sticker sm:size-24">
        {DOODLES[doodle]}
      </svg>
      <div className="min-w-0">
        <p className="font-marker text-xl">{title}</p>
        {children && <p className="mt-1 text-sticker/70">{children}</p>}
        {to && <Link to={to} className={actionStyle}>{action}</Link>}
      </div>
    </div>
  );
}
