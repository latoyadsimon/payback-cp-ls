// import { formatMoney } from "../utilities";

import { formatDate, formatMoney } from "../utilities";

// Day 5: shows one of a debt's amounts ("amount", "remaining", "total_repaid") in MY home
// currency, with the agreed amount underneath:   ≈ $54.10
//                                                  €50.00 agreed in EUR
// The converted number uses today's rate and is only a guide: the debt is always
// repaid in the currency it was sent in. Same currency (or no rate today): just the amount.
export default function Money({ debt, field = "remaining", className = "" }) {
  const agreed = formatMoney(debt[field], debt.currency);
  const mine = debt.in_my_currency;
  if (!mine?.available) return <span className={`money ${className}`}>{agreed}</span>;
  return (
    <span className="inline-flex flex-col">
      <span className={`money ${className}`}>≈ {formatMoney(mine[field], mine.currency)}</span>
      <span className="money text-xs font-normal opacity-70">{agreed} agreed in {debt.currency}</span>
    </span>
  );
}

// Day 5: the sentence that explains it, for the debt's own page.
export function CurrencyNote({ debt }) {
  const mine = debt.in_my_currency;
  if (!mine) return null; // already in my currency
  const agreed = formatMoney(debt.amount, debt.currency);
  if (!mine.available) {
    return (
      <p className="mt-3 rounded-lg bg-grape/20 p-3 text-sm">
        This debt was sent in {debt.currency}. Today's exchange rate isn't available, so it's shown in {debt.currency} only.
        {mine.accepted_rate && ` When it was accepted, ${agreed} was ${formatMoney(mine.accepted_amount, mine.currency)}.`}
      </p>
    );
  }
  return (
    <div className="mt-3 space-y-1 rounded-lg bg-grape/20 p-3 text-sm">
      <p>
        This debt was sent in <strong>{debt.currency}</strong>, so it's repaid in {debt.currency}: {agreed} is the agreed
        amount, whatever the rate does. The {mine.currency} amounts only help you understand it.
      </p>
      {/* Day 5: the rate saved on the day it was accepted, next to today's, so a change can't confuse anyone */}
      <ul className="money">
        {mine.accepted_rate && (
          <li>
            When accepted{debt.confirmed_at && ` (${formatDate(debt.confirmed_at)})`}: {agreed} ={" "}
            {formatMoney(mine.accepted_amount, mine.currency)} (1 {debt.currency} = {mine.accepted_rate} {mine.currency})
          </li>
        )}
        <li>
          Today: {agreed} = {formatMoney(mine.amount, mine.currency)} (1 {debt.currency} = {mine.rate} {mine.currency}).
          You still repay {agreed}.
        </li>
      </ul>
    </div>
  );
}