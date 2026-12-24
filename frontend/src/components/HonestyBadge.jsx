// The honesty rating, shown only where someone decides whether to lend.
export default function HonestyBadge({ honesty }) {
  if (!honesty) return null;
  const color =
    honesty.score === null ? "bg-gray-200 text-gray-700"
    : honesty.score >= 90 ? "bg-lime text-asphalt"
    : honesty.score >= 70 ? "bg-teal text-asphalt"
    : "bg-coral text-asphalt";
  return (
    <span
      className={`rounded px-2 py-0.5 text-xs font-bold ${color}`}
      title={`${honesty.on_time} on time, ${honesty.late} late, ${honesty.overdue} overdue`}
    >
      {honesty.label}
      {honesty.score !== null && ` · ${honesty.score}%`}
    </span>
  );
}