import { useEffect, useState } from "react";
import { useNavigate, useParams } from "react-router";
import FieldError from "../components/FieldError";
import Spinner from "../components/Spinner";
import { buttonPrimary, buttonSecondary, card, heading, input, label } from "../components/ui";
import { useConfirm } from "../hooks/useConfirm";
import { api, formatDate, formatMoney, readErrors, todayISO } from "../utilities";

export default function RecordRepaymentPage() {
  const { id } = useParams();
  const navigate = useNavigate();
  const [debt, setDebt] = useState(null);
  const [form, setForm] = useState({ amount: "", paid_on: todayISO(), note: "" });
  const [loadError, setLoadError] = useState("");
  const [errors, setErrors] = useState({});
  const [saving, setSaving] = useState(false);
  const [confirm, confirmDialog] = useConfirm();

  useEffect(() => {
    api.get(`debts/${id}/`).then((response) => {
      setDebt(response.data);
      // Default: everything that isn't already recorded (confirmed or waiting).
      const open = Number(response.data.remaining) - Number(response.data.total_pending);
      setForm((current) => ({ ...current, amount: open.toFixed(2) }));
    }).catch(() => setLoadError("Couldn't load this debt. Try refreshing the page."));
  }, [id]);

  function handleChange(event) {
    setForm({ ...form, [event.target.name]: event.target.value });
  }

  async function handleSubmit(event) {
    event.preventDefault();
    if (form.amount && form.paid_on) {
      const other = debt.other_person.tag;
      const ok = await confirm({
        title: "Record this repayment?",
        message: `${formatMoney(form.amount, debt.currency)} paid on ${formatDate(form.paid_on)}. @${other} will be asked to confirm it, and it only counts once they do.`,
        confirmLabel: "Record it",
      });
      if (!ok) return;
    }
    setSaving(true);
    setErrors({});
    try {
      await api.post(`debts/${id}/repayments/`, form);
      navigate(`/debts/${id}`);
    } catch (error) {
      setErrors(readErrors(error));
    } finally {
      setSaving(false);
    }
  }

  if (loadError) return <p role="alert" className="text-coral">{loadError}</p>;
  if (!debt) return <Spinner />;

  // Day 4: either person can record a repayment; the other one confirms it.
  const iAmBorrower = debt.my_role === "borrower";
  const other = debt.other_person.tag;
  // Pending repayments aren't counted yet, but they can't add up to more than the debt either.
  const canRecord = (Number(debt.remaining) - Number(debt.total_pending)).toFixed(2);
    // Day 5: what the amount being typed is worth in my currency at today's rate.
  const mine = debt.in_my_currency;
  const typedInMine = mine?.available && Number(form.amount) > 0 ? (Number(form.amount) * Number(mine.rate)).toFixed(2) : null;

  return (
    <section>
      {confirmDialog}
      <h1 className={heading}>Record a repayment</h1>
      <form onSubmit={handleSubmit} className={`${card} space-y-4`} noValidate>
        <p>
          {iAmBorrower ? `You owe @${other} ` : `@${other} owes you `}
          {/* Day 5: what that is in my currency. You still repay in the debt's currency. */}
          {debt.in_my_currency?.available && (
            <span className="block text-sm text-gray-600">
              That's about {formatMoney(debt.in_my_currency.remaining, debt.in_my_currency.currency)} today. Record what
              you paid in {debt.currency}.
            </span>
          )}
          <strong className="money">{formatMoney(debt.remaining, debt.currency)}</strong> for "{debt.reason}".
        </p>
        <p className="rounded-lg bg-grape/20 p-3 text-sm">
          Payback doesn't move money. Pay {iAmBorrower ? "your friend" : "or get paid"} however you usually do
          (cash, Zelle, Cash App), then record it here. @{other} confirms it, and only then does the balance change.
          If they don't answer, it's confirmed automatically after 7 days.
        </p>
        <FieldError errors={errors} name="non_field_errors" />
        <FieldError errors={errors} name="detail" />
        <div>
          <label htmlFor="amount" className={label}>Amount paid ({debt.currency})</label>
          <input id="amount" name="amount" type="number" min="0.01" step="0.01" max={canRecord}
            value={form.amount} onChange={handleChange} className={`${input} money`}
            aria-describedby="amount-error amount-in-my-currency" />
          {/* Day 5: paying in another currency? Send enough at TODAY's rate. */}
          {typedInMine && (
            <p id="amount-in-my-currency" className="mt-1 text-sm text-gray-600">
              {formatMoney(form.amount, debt.currency)} is about {formatMoney(typedInMine, mine.currency)} at today's rate.{" "}
              {iAmBorrower
                ? `If you pay in ${mine.currency}, send at least that much: @${other} confirms it against ${formatMoney(form.amount, debt.currency)}.`
                : `If they paid you in ${mine.currency}, check you got at least that much before you record it.`}
            </p>
          )}
          <FieldError errors={errors} name="amount" />
        </div>
        <div>
          <label htmlFor="paid_on" className={label}>Paid on</label>
          <input id="paid_on" name="paid_on" type="date" max={todayISO()} value={form.paid_on}
            onChange={handleChange} className={input} aria-describedby="paid_on-error" />
          <FieldError errors={errors} name="paid_on" />
        </div>
        <div>
          <label htmlFor="note" className={label}>Payment reference (optional)</label>
          <input id="note" name="note" maxLength={200} value={form.note} onChange={handleChange}
            placeholder="Zelle, Dec 20, ref 4821" className={input} aria-describedby="note-help note-error" />
          <p id="note-help" className="mt-1 text-sm text-asphalt/70">Something @{other} can check, so they can confirm it quickly.</p>
          <FieldError errors={errors} name="note" />
        </div>
        <div className="flex gap-3">
          <button type="submit" disabled={saving} className={buttonPrimary}>{saving ? "Saving…" : "Record repayment"}</button>
          <button type="button" onClick={() => navigate(-1)} className={buttonSecondary}>Cancel</button>
        </div>
      </form>
    </section>
  );
}