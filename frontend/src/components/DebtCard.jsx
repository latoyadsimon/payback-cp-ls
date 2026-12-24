import { Link } from "react-router";
import { formatDate, formatMoney } from "../utilities";
import Avatar from "./Avatar";
import StatusBadge from "./StatusBadge";

// One row in a list of debts. The whole card is a link to its details page.
export default function DebtCard({ debt }) {
  const other = debt.other_person;
  const direction = debt.my_role === "borrower" ? "You owe" : "Owes you";
  return (
    <Link
      to={`/debts/${debt.id}`}
      className="flex items-center gap-4 rounded-xl bg-sticker p-4 text-asphalt shadow hover:ring-2 hover:ring-lime"
    >
      <Avatar tag={other.tag} />
      <div className="min-w-0 flex-1">
        <p className="truncate font-semibold">
          {other.display_name} <span className="font-normal text-gray-500">@{other.tag}</span>
        </p>
        <p className="truncate text-sm text-gray-600">{debt.reason}</p>
        <div className="mt-1">
          <StatusBadge status={debt.status} overdue={debt.is_overdue} />
        </div>
      </div>
      <div className="text-right">
        <p className="text-xs text-gray-500">{direction}</p>
        <p className="money text-lg font-bold">{formatMoney(debt.remaining, debt.currency)}</p>
        <p className="text-xs text-gray-500">due {formatDate(debt.due_date)}</p>
      </div>
    </Link>
  );
}