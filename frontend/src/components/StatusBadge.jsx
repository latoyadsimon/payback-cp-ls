// Style guide: PENDING purple, CONFIRMED lime, DISPUTED coral outline, DECLINED gray, PAID lime stamp.
// Badges sit on both cream cards and the dark page, so DISPUTED uses the surrounding text color
// (coral text is too faint on cream).
const PLAIN = "rounded px-2 py-0.5 text-xs font-bold";
const STYLES = {
  pending: `${PLAIN} bg-grape text-asphalt`,
  confirmed: `${PLAIN} bg-lime text-asphalt`,
  disputed: `${PLAIN} border-2 border-coral`,
  declined: `${PLAIN} bg-gray-300 text-gray-700`,
  // A rubber stamp: crooked, with a double ink border around marker lettering.
  paid: "-rotate-6 rounded-md border-5 border-double border-asphalt bg-lime px-2.5 text-base leading-snug tracking-widest text-asphalt font-marker",
};

export default function StatusBadge({ status, overdue = false }) {
  return (
    <span className="inline-flex flex-wrap items-center gap-1.5">
      <span className={`uppercase ${STYLES[status]}`}>{status}</span>
      {overdue && <span className={`${PLAIN} bg-coral uppercase text-asphalt`}>overdue</span>}
    </span>
  );
}