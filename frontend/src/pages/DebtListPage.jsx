import { useEffect, useState } from "react";
import { Link, useSearchParams } from "react-router";
import DebtCard from "../components/DebtCard";
import { buttonPrimary, heading } from "../components/ui";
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

  // Sorting happens in the browser; the API already sends them by due date.
  const sorted = debts
    ? [...debts].sort((a, b) =>
        sortBy === "remaining" ? Number(b.remaining) - Number(a.remaining) : a.due_date.localeCompare(b.due_date)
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
            className={`rounded-full px-3 py-1 text-sm font-semibold capitalize ${
              status === value ? "bg-lime text-asphalt" : "border border-white/30"
            }`}
          >
            {value || "all"}
          </button>
        ))}
        <label className="ml-auto text-sm">
          Sort by{" "}
          <select value={sortBy} onChange={(event) => setSortBy(event.target.value)} className="rounded bg-sticker px-2 py-1 text-asphalt">
            <option value="due_date">Due date</option>
            <option value="remaining">Balance</option>
          </select>
        </label>
      </div>

      {error && <p role="alert" className="text-coral">{error}</p>}
      {!debts && !error && <p>Loading…</p>}
      {debts && sorted.length === 0 && <p className="text-sticker/70">Nothing here yet.</p>}
      <div className="space-y-3">
        {sorted.map((debt) => <DebtCard key={debt.id} debt={debt} />)}
      </div>
    </section>
  );
}