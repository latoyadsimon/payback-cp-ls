import { useCallback, useEffect, useState } from "react";
import { Link, useNavigate, useOutletContext, useParams } from "react-router";
import Avatar from "../components/Avatar";
import DisputeForm from "../components/DisputeForm";
import EmptyState from "../components/EmptyState";
import HonestyBadge from "../components/HonestyBadge";
import Spinner from "../components/Spinner";
import StatusBadge from "../components/StatusBadge";
import { buttonDanger, buttonPrimary, buttonSecondary, card, focusRing, input, textButton } from "../components/ui";
import { useConfirm } from "../hooks/useConfirm";
import { api, formatDate, formatMoney, readErrors } from "../utilities";

import Money, {CurrencyNote} from "../components/Money";

// Day 4: Payback confirms an unanswered repayment 7 days after it was submitted.
function autoConfirmDate(repayment) {
  const date = new Date(repayment.submitted_at);
  date.setDate(date.getDate() + 7);
  return date.toLocaleDateString("en-US", { month: "short", day: "numeric" });
}

export default function DebtDetailsPage() {
  const { id } = useParams();
  const { user } = useOutletContext();
  const navigate = useNavigate();
  const [debt, setDebt] = useState(null);
  const [message, setMessage] = useState("");
  const [error, setError] = useState("");
  const [editing, setEditing] = useState(null); // { id, amount } of the repayment being fixed
  const [disputing, setDisputing] = useState(null); // "debt", or the id of the repayment being disputed
  const [remindedToday, setRemindedToday] = useState(false);
  const [confirm, confirmDialog] = useConfirm(); // the "Are you sure?" pop-up

  // useCallback keeps the same function between renders, so useEffect doesn't loop.
  const load = useCallback(() => {
    api.get(`debts/${id}/`)
      .then((response) => {
        setDebt(response.data);
        // The lender may send one reminder a day. Grey the button out if it was used in the last 24 hours.
        const last = response.data.last_reminded_at;
        setRemindedToday(Boolean(last) && Date.now() - new Date(last).getTime() < 24 * 60 * 60 * 1000);
      })
      .catch((err) => setError(err.response?.status === 404 ? "not-found" : "Couldn't load this debt."));
  }, [id]);

  useEffect(load, [load]);

  // Asks "Are you sure?" first, then runs an API call, reloads the debt and shows a message (or the error).
  // ask = { title, message, confirmLabel, danger } for the pop-up.
  async function act(ask, request, successMessage) {
    if (!(await confirm(ask))) return false; // "Go back" or Esc: nothing is sent
    setError("");
    setMessage("");
    try {
      await request();
      setMessage(successMessage);
      setDisputing(null);
      load();
      return true;
    } catch (err) {
      const errors = readErrors(err);
      setError(errors.detail || errors.status || errors.amount || errors.dispute_note || Object.values(errors).join(" "));
      return false;
    }
  }

  async function cancelDebt() {
    const ok = await confirm({
      title: "Cancel this debt?",
      message: `"${debt.reason}" (${formatMoney(debt.amount, debt.currency)}) will be deleted for both of you. This can't be undone.`,
      confirmLabel: "Yes, cancel it",
      danger: true,
    });
    if (!ok) return;
    try {
      await api.delete(`debts/${id}/`);
      navigate("/dashboard");
    } catch (err) {
      setError(readErrors(err).detail);
    }
  }

  if (error === "not-found") {
    return <p>This debt doesn't exist, or it isn't yours. <Link to="/dashboard" className={`underline ${focusRing}`}>Back home</Link></p>;
  }
  if (error && !debt) return <p role="alert" className="text-coral">{error}</p>;
  if (!debt) return <Spinner />;

  const other = debt.other_person;
  const iCreatedIt = debt.created_by === user.tag;
  const iAmBorrower = debt.my_role === "borrower";
  const canRecord = debt.status === "confirmed";
  const total = formatMoney(debt.amount, debt.currency);
  const repaymentMoney = (repayment) => formatMoney(repayment.amount, debt.currency);

  return (
    <section className="space-y-6">
      {confirmDialog}
      <div className={card}>
        <div className="flex items-center gap-4">
          <Avatar tag={other.tag} size={56} />
          <div className="flex-1">
            <p className="text-lg font-semibold">{other.display_name} <span className="font-normal text-asphalt/70">@{other.tag}</span></p>
            {other.honesty && <HonestyBadge honesty={other.honesty} />}
          </div>
          <StatusBadge status={debt.status} overdue={debt.is_overdue} />
        </div>

        <p className="mt-4 text-sm text-asphalt/70">{iAmBorrower ? "You borrowed" : "You lent"}</p>
        <Money debt={debt} field="amount" className="text-4xl font-bold" />
        <p className="mt-1">{debt.reason}</p>

        <dl className="mt-4 grid grid-cols-3 gap-4 text-sm">
          <div><dt className="text-gray-500">Repaid</dt><dd><Money debt={debt} field="total_repaid" className="font-semibold" /></dd></div>
          <div><dt className="text-gray-500">Remaining</dt><dd><Money debt={debt} field="remaining" className="font-semibold" /></dd></div>
          <div><dt className="text-asphalt/70">Due</dt><dd className="font-semibold">{formatDate(debt.due_date)}</dd></div>
        </dl>
        {Number(debt.total_pending) > 0 && (
          <p className="mt-3 text-sm text-asphalt/70">
            <span className="money font-semibold">{formatMoney(debt.total_pending, debt.currency)}</span> more is
            waiting to be confirmed. It counts once both of you agree.
          </p>
        )}
      </div>

      {message && <p role="status" className="font-semibold text-lime">{message}</p>}
      {error && <p role="alert" className="font-semibold text-coral">{error}</p>}

      {/* ---- What YOU can do depends on the status and your role ---- */}
      <div className="flex flex-wrap gap-3">
        {debt.status === "pending" && !iCreatedIt && (
          <>
            <button className={buttonPrimary} onClick={() => act({
              title: "Accept this debt?",
              message: iAmBorrower
                ? `You agree that you owe @${other.tag} ${total} for "${debt.reason}", due ${formatDate(debt.due_date)}.`
                : `You agree that @${other.tag} owes you ${total} for "${debt.reason}", due ${formatDate(debt.due_date)}.`,
              confirmLabel: "Yes, accept",
            }, () => api.patch(`debts/${id}/`, { status: "confirmed" }), "Confirmed. It now counts on both dashboards.")}>Accept</button>
            <button className={buttonSecondary} onClick={() => act({
              title: "Decline this debt?",
              message: `@${other.tag}'s request for ${total} will be declined. They can delete it, but you can't accept it later.`,
              confirmLabel: "Yes, decline",
              danger: true,
            }, () => api.patch(`debts/${id}/`, { status: "declined" }), "Declined.")}>Decline</button>
            <button className={buttonDanger} onClick={() => setDisputing("debt")}>Dispute</button>
          </>
        )}
        {disputing === "debt" && (
          <DisputeForm id="debt-dispute" onCancel={() => setDisputing(null)}
            onSubmit={(note) => act({
              title: "Send this dispute?",
              message: `@${other.tag} will see: "${note}". They can fix the debt or cancel it.`,
              confirmLabel: "Send dispute",
              danger: true,
            }, () => api.patch(`debts/${id}/`, { status: "disputed", dispute_note: note }),
              `Disputed. @${other.tag} can fix it or cancel it.`)} />
        )}
        {debt.status === "pending" && iCreatedIt && (
          <>
            <p className="w-full text-sm text-sticker/70">Waiting for @{other.tag} to respond.</p>
            <Link to={`/debts/${id}/edit`} className={buttonSecondary}>Edit</Link>
            <button className={buttonDanger} onClick={cancelDebt}>Cancel debt</button>
          </>
        )}
        {/* Day 4: a disputed debt isn't stuck. The creator fixes or cancels it; the other person can still accept. */}
        {debt.status === "disputed" && (
          <p className="w-full rounded-lg border border-coral/60 p-3 text-sm">
            {iCreatedIt ? `@${other.tag} disputed this` : "You disputed this"}: "{debt.dispute_note}"
          </p>
        )}
        {debt.status === "disputed" && iCreatedIt && (
          <>
            <Link to={`/debts/${id}/edit`} className={buttonPrimary}>Fix it</Link>
            <button className={buttonDanger} onClick={cancelDebt}>Cancel debt</button>
          </>
        )}
        {debt.status === "disputed" && !iCreatedIt && (
          <button className={buttonSecondary} onClick={() => act({
            title: "Accept after all?",
            message: `Your dispute is dropped and you agree to ${total} for "${debt.reason}".`,
            confirmLabel: "Yes, accept",
          }, () => api.patch(`debts/${id}/`, { status: "confirmed" }), "Accepted after all.")}>Accept after all</button>
        )}
        {debt.status === "declined" && iCreatedIt && (
          <button className={buttonDanger} onClick={cancelDebt}>Delete</button>
        )}
        {canRecord && (
          <Link to={`/debts/${id}/repay`} className={iAmBorrower ? buttonPrimary : buttonSecondary}>
            {iAmBorrower ? "Record a repayment" : "Record money you received"}
          </Link>
        )}
        {debt.status === "confirmed" && !iAmBorrower && (
          <button className={buttonPrimary} disabled={remindedToday}
            onClick={() => act({
              title: "Send a reminder?",
              message: `@${other.tag} gets a friendly reminder about ${formatMoney(debt.remaining, debt.currency)} by email and in the app. You can send one a day.`,
              confirmLabel: "Send reminder",
            }, () => api.post(`debts/${id}/remind/`), `Reminder sent to @${other.tag}.`)}>
            {remindedToday ? "Reminder sent today" : "Send reminder"}
          </button>
        )}
      </div>

      {/* ---- Repayments: the person who didn't record one confirms or disputes it ---- */}
      <div>
        <h2 className="mb-3 text-xl font-bold">Repayments</h2>
        {debt.repayments.length === 0 ? (
          <EmptyState doodle="coin" title="No repayments yet"
            {...(canRecord && { to: `/debts/${id}/repay`, action: iAmBorrower ? "Record a repayment" : "Record money you received" })}>
            {canRecord ? "Has some of it been paid back?" : "They'll show up here once there are some."}
          </EmptyState>
        ) : (
          <ul className="space-y-2">
            {debt.repayments.map((repayment) => {
              const mine = repayment.recorded_by === user.tag;
              const open = repayment.status !== "confirmed"; // pending or disputed: not settled yet
              return (
                <li key={repayment.id} className="flex flex-wrap items-center gap-3 rounded-lg bg-sticker/5 p-3">
                  <span className="flex-1">
                    {formatDate(repayment.paid_on)} · <span className="money font-semibold">{formatMoney(repayment.amount, debt.currency)}</span>
                    {repayment.note && <span className="text-sticker/70"> · {repayment.note}</span>}
                    <span className="block text-sm text-sticker/70">
                      Recorded by {mine ? "you" : `@${repayment.recorded_by}`}
                      {repayment.status === "pending" && (mine
                        ? ` · waiting for @${other.tag} (confirms automatically ${autoConfirmDate(repayment)})`
                        : ` · confirms automatically ${autoConfirmDate(repayment)} unless you dispute it`)}
                    </span>
                    {repayment.status === "disputed" && (
                      <span className="block text-sm text-coral">
                        {mine ? `@${other.tag} disputed it` : "You disputed it"}: "{repayment.dispute_note}"
                      </span>
                    )}
                  </span>
                  <StatusBadge status={repayment.status} />

                  {/* The other person: confirm, or dispute (a disputed one can still be confirmed later) */}
                  {!mine && open && (
                    <>
                      <button className={`text-lime ${textButton}`}
                        onClick={() => act({
                          title: "Confirm this repayment?",
                          message: `You confirm you received ${repaymentMoney(repayment)} from @${repayment.recorded_by}. It will count toward the balance and can't be changed afterwards.`,
                          confirmLabel: "Yes, I got it",
                        }, () => api.patch(`repayments/${repayment.id}/`, { status: "confirmed" }), "Repayment confirmed.")}>
                        {repayment.status === "disputed" ? "Confirm after all" : "Confirm"}
                      </button>
                      {repayment.status === "pending" && (
                        <button className={`text-coral ${textButton}`} onClick={() => setDisputing(repayment.id)}>Dispute</button>
                      )}
                    </>
                  )}
                  {disputing === repayment.id && (
                    <DisputeForm id={`dispute-${repayment.id}`} onCancel={() => setDisputing(null)}
                      onSubmit={(note) => act({
                        title: "Send this dispute?",
                        message: `@${repayment.recorded_by} will see: "${note}". The ${repaymentMoney(repayment)} won't count until it's sorted out.`,
                        confirmLabel: "Send dispute",
                        danger: true,
                      }, () => api.patch(`repayments/${repayment.id}/`, { status: "disputed", dispute_note: note }),
                        `Disputed. @${repayment.recorded_by} can fix it or withdraw it.`)} />
                  )}

                  {/* The recorder: fix or withdraw it until it's confirmed. Confirmed ones are locked. */}
                  {mine && open && (editing?.id === repayment.id ? (
                    <form className="flex items-center gap-2" onSubmit={async (event) => {
                      event.preventDefault();
                      const saved = await act({
                        title: "Change this repayment?",
                        message: `It becomes ${formatMoney(editing.amount || 0, debt.currency)} and goes back to @${other.tag} to confirm.`,
                        confirmLabel: "Save change",
                      }, () => api.patch(`repayments/${repayment.id}/`, { amount: editing.amount }), `Updated. @${other.tag} will review it again.`);
                      if (saved) setEditing(null); // on "Go back" or an error, keep the box open
                    }}>
                      <label className="sr-only" htmlFor={`amount-${repayment.id}`}>New amount</label>
                      <input id={`amount-${repayment.id}`} type="number" step="0.01" min="0.01" value={editing.amount}
                        onChange={(event) => setEditing({ ...editing, amount: event.target.value })} className={`${input} mt-0 w-28`} />
                      <button className={`text-sm font-semibold text-lime ${focusRing}`}>Save</button>
                      <button type="button" className={`text-sm ${focusRing}`} onClick={() => setEditing(null)}>Cancel</button>
                    </form>
                  ) : (
                    <>
                      <button className={textButton} onClick={() => setEditing({ id: repayment.id, amount: repayment.amount })}>
                        {repayment.status === "disputed" ? "Fix it" : "Edit"}
                      </button>
                      <button className={`text-coral ${textButton}`} onClick={() => act({
                        title: "Withdraw this repayment?",
                        message: `The ${repaymentMoney(repayment)} record is removed (the History keeps a note that you withdrew it).`,
                        confirmLabel: "Yes, withdraw",
                        danger: true,
                      }, () => api.delete(`repayments/${repayment.id}/`), "Repayment withdrawn.")}>Withdraw</button>
                    </>
                  ))}
                </li>
              );
            })}
          </ul>
        )}
      </div>

      {/* ---- History: every step, oldest first. Nothing is ever erased. ---- */}
      <div>
        <h2 className="mb-3 text-xl font-bold">History</h2>
        <ol className="space-y-1 border-l-2 border-sticker/20 pl-4 text-sm">
          {debt.history.map((event) => (
            <li key={event.id}>
              <span className="text-sticker/70">{formatDate(event.created_at)} · </span>{event.message}
            </li>
          ))}
        </ol>
      </div>
    </section>
  );
}