import { useEffect, useState } from "react";
import { Link, useSearchParams } from "react-router";
import DebtCard from "../components/DebtCard";
import EmptyState from "../components/EmptyState";
import Spinner from "../components/Spinner";
import { buttonPrimary, focusRing, heading } from "../components/ui";
import { api } from "../utilities";

const STATUSES = ["", "pending", "confirmed", "paid", "disputed", "declined"];

// One page, used twice: role="owe" for /debts/owed, role="owed" for /debts/lent.
export default function DebtListPage({ role }) {
  const [debts, setDebts] = useState(null);
  const [error, setError] = useState("");
  const [searchParams, setSearchParams] = useSearchParams(); // ?status=pending lives in the URL
  const [sortBy, setSortBy] = useState("due_date");
  const status = searchParams.get("status") || "";

  useEffect(() => {
    // Click "paid" then "pending" quickly: the "paid" answer may arrive last.
    // react.dev's fix: ignore any answer from a request that is no longer the latest.
    let ignore = false;
    api
      .get("debts/", { params: { role, ...(status && { status }) } })
      .then((response) => !ignore && setDebts(response.data))
      .catch(() => !ignore && setError("Couldn't load debts."));
    return () => {
      ignore = true;
    };
  }, [role, status]);



  // Day 5: compare balances in MY currency, so €50 and $50 sort fairly.
  const balance = (debt) => Number(debt.in_my_currency?.available ? debt.in_my_currency.remaining : debt.remaining);
  // Sorting happens in the browser; the API already sends them by due date.
  const sorted = debts
    ? [...debts].sort((a, b) =>
        sortBy === "remaining" ? balance(b) - balance(a) : a.due_date.localeCompare(b.due_date)
      )
    : [];

  return (
    <section>
      <div className="flex flex-wrap items-center justify-between gap-4">
        <h1 className={heading}>{role === "owe" ? "Debts I owe" : "Owed to me"}</h1>
        <Link to="/debts/new" className={buttonPrimary}>+ Add a Debt</Link>
      </div>

      <div className="mb-4 flex flex-wrap items-center gap-2" role="group" aria-label="Filter by status">
        {STATUSES.map((value) => (
          <button
            key={value || "all"}
            onClick={() => setSearchParams(value ? { status: value } : {})}
            aria-pressed={status === value}
            className={`rounded-full px-3 py-1 text-sm font-semibold capitalize focus:outline-none focus-visible:ring-2 focus-visible:ring-grape focus-visible:ring-offset-2 focus-visible:ring-offset-asphalt ${
              status === value ? "bg-grape text-asphalt" : "border border-sticker/30"
            }`}
          >
            {value || "all"}
          </button>
        ))}
        <label htmlFor="sort_by" className="ml-auto text-sm">
          Sort by{" "}
          <select id="sort_by" value={sortBy} onChange={(event) => setSortBy(event.target.value)} className={`bg-sticker px-2 py-1 text-asphalt ${focusRing}`}>
            <option value="due_date">Due date</option>
            <option value="remaining">Balance</option>
          </select>
        </label>
      </div>

      {error && <p role="alert" className="text-coral">{error}</p>}
      {!debts && !error && <Spinner />}
      {debts && sorted.length === 0 && (status ? (
        <EmptyState doodle="can" title="Nothing here yet." to={role === "owe" ? "/debts/owed" : "/debts/lent"} action="Show all debts">
          No {status} debts right now.
        </EmptyState>
      ) : (
        <EmptyState doodle="can" title="Nothing here yet." to="/debts/new" action="Add a Debt">
          {role === "owe" ? "You don't owe anyone." : "Nobody owes you."}
        </EmptyState>
      ))}
      <div className="space-y-3">
        {sorted.map((debt) => <DebtCard key={debt.id} debt={debt} />)}
      </div>
    </section>
  );
}