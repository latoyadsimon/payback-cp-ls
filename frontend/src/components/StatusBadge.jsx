// Style guide: PENDING purple, CONFIRMED lime, DISPUTED coral outline, DECLINED gray, PAID lime stamp.
const STYLES = {
  pending: "bg-grape text-asphalt",
  confirmed: "bg-lime text-asphalt",
  disputed: "border border-coral text-coral",
  declined: "bg-gray-300 text-gray-700",
  paid: "bg-lime text-asphalt -rotate-3 font-marker",
};

export default function StatusBadge({ status, overdue = false }) {
  return (
    <span className="inline-flex gap-1">
      <span className={`rounded px-2 py-0.5 text-xs font-bold uppercase ${STYLES[status]}`}>{status}</span>
      {overdue && <span className="rounded bg-coral px-2 py-0.5 text-xs font-bold uppercase text-asphalt">overdue</span>}
    </span>
  );
}