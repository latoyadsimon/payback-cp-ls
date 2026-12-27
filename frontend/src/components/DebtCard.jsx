import { Link } from "react-router";
import { formatDate } from "../utilities";
import Avatar from "./Avatar";
import StatusBadge from "./StatusBadge";
import { card } from "./ui";
import Money from "./Money";

// One row in a list of debts. The whole card is a link to its details page.
export default function DebtCard({ debt }) {
  const other = debt.other_person;
  const direction = debt.my_role === "borrower" ? "You owe" : "Owes you";
  return (
    <Link
      to={`/debts/${debt.id}`}
      className={`${card} flex items-center gap-4 hover:ring-2 hover:ring-lime focus:outline-none focus-visible:ring-2 focus-visible:ring-grape focus-visible:ring-offset-2 focus-visible:ring-offset-asphalt`}
    >
      <Avatar tag={other.tag} />
      <div className="min-w-0 flex-1">
        <p className="truncate font-semibold">
          {other.display_name} <span className="font-normal text-asphalt/70">@{other.tag}</span>
        </p>
        <p className="truncate text-sm text-asphalt/70">{debt.reason}</p>
        <div className="mt-1">
          <StatusBadge status={debt.status} overdue={debt.is_overdue} />
        </div>
      </div>
      <div className="text-right">
        <p className="text-xs text-asphalt/70">{direction}</p>
        <p className="money text-lg font-bold"><Money debt={debt} field="remaining" className="text-lg font-bold" /></p>
        <p className="text-xs text-asphalt/70">due {formatDate(debt.due_date)}</p>
      </div>
    </Link>
  );
}