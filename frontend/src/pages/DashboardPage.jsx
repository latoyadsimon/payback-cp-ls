import { useEffect, useState } from "react";
import { Link, useOutletContext } from "react-router";
import DebtCard from "../components/DebtCard";
import { buttonPrimary, heading } from "../components/ui";
import { api, formatMoney } from "../utilities";

export default function DashboardPage() {
  const { user } = useOutletContext();
  const [summary, setSummary] = useState(null);
  const [requests, setRequests] = useState([]);
  const [error, setError] = useState("");

  // Load the numbers and the pending requests once, when the page opens.
  useEffect(() => {
    async function load() {
      try {
        const [summaryResponse, pendingResponse] = await Promise.all([
          api.get("debts/summary/"),
          api.get("debts/", { params: { status: "pending" } }),
        ]);
        setSummary(summaryResponse.data);
        // Only the ones waiting on ME (someone else recorded them).
        setRequests(pendingResponse.data.filter((debt) => debt.created_by !== user.tag));
      } catch {
        setError("Couldn't load your dashboard. Try refreshing the page.");
      }
    }
    load();
  }, [user.tag]);

  if (error) return <p role="alert" className="text-coral">{error}</p>;
  if (!summary) return <p>Loading…</p>;

  const home = summary.home_currency;
  return (
    <section className="space-y-8">
      <div className="flex flex-wrap items-center justify-between gap-4">
        <h1 className={`${heading} mb-0`}>Hey, {user.display_name}</h1>
        <Link to="/debts/new" className={buttonPrimary}>+ Add a Debt</Link>
      </div>

      <div className="grid gap-4 sm:grid-cols-2">
        <Link to="/debts/owed" className="rounded-xl bg-grape p-5 text-asphalt shadow">
          <p className="text-sm font-semibold">You owe</p>
          <p className="money text-3xl font-bold">{formatMoney(summary.you_owe, home)}</p>
        </Link>
        <Link to="/debts/lent" className="rounded-xl bg-teal p-5 text-asphalt shadow">
          <p className="text-sm font-semibold">Owed to you</p>
          <p className="money text-3xl font-bold">{formatMoney(summary.owed_to_you, home)}</p>
        </Link>
      </div>
      {!summary.rates_ok && (
        <p className="text-sm text-sticker/70">
          Exchange rates are unavailable right now, so totals in other currencies are approximate.
        </p>
      )}

      {/* Day 4: repayments to confirm, and disputes you need to fix */}
      {summary.needs_attention.length > 0 && (
        <div>
          <h2 className="mb-3 text-xl font-bold">Needs your attention ({summary.needs_attention.length})</h2>
          <ul className="space-y-2">
            {summary.needs_attention.map((item, index) => (
              <li key={index}>
                <Link to={`/debts/${item.debt}`}
                  className={`block rounded-lg p-3 ${item.kind === "confirm_repayment" ? "bg-grape/20" : "border border-coral/60"}`}>
                  {item.text}
                </Link>
              </li>
            ))}
          </ul>
        </div>
      )}

      <div>
        <h2 className="mb-3 text-xl font-bold">Waiting on you ({summary.waiting_on_you})</h2>
        {requests.length === 0 ? (
          <p className="text-sticker/70">No requests to review. Nice.</p>
        ) : (
          <div className="space-y-3">
            {requests.map((debt) => <DebtCard key={debt.id} debt={debt} />)}
          </div>
        )}
      </div>

      <div>
        <h2 className="mb-3 text-xl font-bold">Next due</h2>
        {summary.next_due ? (
          <DebtCard debt={summary.next_due} />
        ) : (
          <p className="text-sticker/70">Nothing due. Add a debt to get started.</p>
        )}
      </div>
    </section>
  );
}