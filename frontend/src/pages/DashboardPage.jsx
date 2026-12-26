import { useEffect, useState } from "react";
import { Link, useOutletContext } from "react-router";
import DebtCard from "../components/DebtCard";
import EmptyState from "../components/EmptyState";
import Spinner from "../components/Spinner";
import { buttonPrimary, focusRing, heading } from "../components/ui";
import { api, formatMoney } from "../utilities";

// A total that looks like a sticker slapped on the wall. Only the background layer is tilted:
// the label and amount sit on top of it, so the money stays perfectly straight.
function TotalSticker({ to, label, amount, look }) {
  return (
    <Link to={to} className="group relative block p-6 text-asphalt focus:outline-none">
      <span aria-hidden="true" className={`absolute inset-0 rounded-2xl border-4 border-asphalt group-focus-visible:ring-4 group-focus-visible:ring-grape group-focus-visible:ring-offset-2 group-focus-visible:ring-offset-asphalt ${look}`} />
      <span className="relative block font-semibold">{label}</span>
      <span className="money relative mt-1 block text-4xl font-bold wrap-anywhere">{amount}</span>
    </Link>
  );
}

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
  if (!summary) return <Spinner />;

  const home = summary.home_currency;
  return (
    <section className="space-y-8">
      <div className="flex flex-wrap items-center justify-between gap-4">
        <h1 className={`${heading} mb-0!`}>Hey, {user.display_name}</h1>
        <Link to="/debts/new" className={buttonPrimary}>+ Add a Debt</Link>
      </div>

      {/* The gap leaves room for the tilted corners, which lean toward each other when stacked on a phone. */}
      <div className="grid gap-8 py-2 sm:grid-cols-2">
        <TotalSticker to="/debts/owed" label="You owe" amount={formatMoney(summary.you_owe, home)}
          look="-rotate-2 bg-grape shadow-[0_0_0_2px_var(--color-sticker),5px_5px_0_0_var(--color-teal)]" />
        <TotalSticker to="/debts/lent" label="Owed to you" amount={formatMoney(summary.owed_to_you, home)}
          look="rotate-2 bg-teal shadow-[0_0_0_2px_var(--color-sticker),5px_5px_0_0_var(--color-grape)]" />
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
                  className={`block p-3 ${focusRing} ${item.kind === "confirm_repayment" ? "bg-grape/20" : "border border-coral/60"}`}>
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
          <EmptyState doodle="star" title="All clear">No requests to review. Nice.</EmptyState>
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
          <EmptyState doodle="can" title="Nothing due" to="/debts/new" action="Add a debt to get started" />
        )}
      </div>
    </section>
  );
}