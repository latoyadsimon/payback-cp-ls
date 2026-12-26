import { useEffect, useState } from "react";
import { useNavigate, useOutletContext, useParams, useSearchParams } from "react-router";
import Avatar from "../components/Avatar";
import FieldError from "../components/FieldError";
import HonestyBadge from "../components/HonestyBadge";
import Spinner from "../components/Spinner";
import { buttonPrimary, buttonSecondary, card, focusRing, heading, input, label } from "../components/ui";
import { useConfirm } from "../hooks/useConfirm";
import { api, CURRENCIES, formatDate, formatMoney, readErrors, todayISO } from "../utilities";

// Used for both /debts/new (create) and /debts/:id/edit (edit while pending, or fix after a dispute).
export default function DebtFormPage() {
  const { id } = useParams();
  const isEdit = Boolean(id);
  const { user } = useOutletContext();
  const navigate = useNavigate();
  const [searchParams] = useSearchParams(); // /debts/new?friend=sam comes from Search
  const [form, setForm] = useState({
    friend_tag: searchParams.get("friend") || "",
    i_am: "lender",
    amount: "",
    currency: user.home_currency,
    reason: "",
    due_date: "",
  });
  const [loadedId, setLoadedId] = useState(null); // edit mode: which debt the form is filled with
  const [loadError, setLoadError] = useState("");
  const [errors, setErrors] = useState({});
  const [saving, setSaving] = useState(false);
  const [suggestions, setSuggestions] = useState([]);
  const [converted, setConverted] = useState(null);
  const [confirm, confirmDialog] = useConfirm();

  // Edit mode: fill the form with the debt as it is now.
  useEffect(() => {
    if (!isEdit) return;
    api.get(`debts/${id}/`).then(({ data }) => {
      setForm((current) => ({
        ...current,
        friend_tag: data.other_person.tag,
        i_am: data.my_role,
        amount: data.amount,
        currency: data.currency,
        reason: data.reason,
        due_date: data.due_date,
      }));
      setLoadedId(id);
    }).catch(() => setLoadError("Couldn't load this debt. Try refreshing the page."));
  }, [id, isEdit]);

  // Friend search: after they stop typing for 300 ms, look up matching @tags.
  const friendTag = form.friend_tag.replace(/^@/, "");
  const canSearch = !isEdit && friendTag.length >= 2;
  useEffect(() => {
    if (!canSearch) return;
    let ignore = false;
    const timer = setTimeout(() => {
      api.get("users/", { params: { tag: friendTag } })
        .then((response) => !ignore && setSuggestions(response.data))
        .catch(() => !ignore && setSuggestions([]));
    }, 300);
    return () => {
      clearTimeout(timer); // typed again before 300 ms? cancel the old search...
      ignore = true; // ...and ignore its answer if it was already on its way
    };
  }, [friendTag, canSearch]);

  // Hide the list once the box holds an exact @tag (for example right after clicking a name).
  const visibleSuggestions = canSearch ? suggestions.filter((person) => person.tag !== friendTag.toLowerCase()) : [];

  // External API #1 through OUR server: "≈ $38.50" when the currency isn't your home currency.
  const needsConversion = Number(form.amount) > 0 && form.currency !== user.home_currency;
  useEffect(() => {
    if (!needsConversion) return;
    let ignore = false;
    const timer = setTimeout(() => {
      api.get("rates/convert/", { params: { amount: form.amount, from: form.currency, to: user.home_currency } })
        .then((response) => !ignore && setConverted(response.data.result))
        .catch(() => !ignore && setConverted(null));
    }, 400);
    return () => {
      clearTimeout(timer);
      ignore = true;
    };
  }, [form.amount, form.currency, user.home_currency, needsConversion]);

  function handleChange(event) {
    setForm({ ...form, [event.target.name]: event.target.value });
  }

  async function handleSubmit(event) {
    event.preventDefault();
    // Day 4: spell out the agreement before it's sent. If something is missing, skip the pop-up
    // and let Django's field errors explain what to fill in.
    const complete = form.amount && form.reason && form.due_date && (isEdit || form.friend_tag);
    if (complete) {
      const money = formatMoney(form.amount, form.currency);
      const tag = form.friend_tag.replace(/^@/, "");
      const ok = await confirm(isEdit
        ? {
            title: "Save these changes?",
            message: `The debt becomes ${money} for "${form.reason}", due ${formatDate(form.due_date)}, and goes back to your friend to accept.`,
            confirmLabel: "Save changes",
          }
        : {
            title: "Send this debt?",
            message: `${form.i_am === "lender" ? `@${tag} owes you` : `You owe @${tag}`} ${money} for "${form.reason}", due ${formatDate(form.due_date)}. @${tag} will be asked to accept it.`,
            confirmLabel: "Send it",
          });
      if (!ok) return;
    }
    setSaving(true);
    setErrors({});
    try {
      const response = isEdit
        ? await api.patch(`debts/${id}/`, {
            amount: form.amount, currency: form.currency, reason: form.reason, due_date: form.due_date,
          })
        : await api.post("debts/", form);
      navigate(`/debts/${response.data.id}`);
    } catch (error) {
      setErrors(readErrors(error)); // the form keeps everything they typed
    } finally {
      setSaving(false);
    }
  }

  if (isEdit && loadError) return <p role="alert" className="text-coral">{loadError}</p>;
  if (isEdit && loadedId !== id) return <Spinner />;

  return (
    <section>
      {confirmDialog}
      <h1 className={heading}>{isEdit ? "Edit debt" : "Add a debt"}</h1>
      <form onSubmit={handleSubmit} className={`${card} space-y-4`} noValidate>
        <FieldError errors={errors} name="detail" />
        <FieldError errors={errors} name="non_field_errors" />

        <div>
          <label htmlFor="friend_tag" className={label}>Friend's @tag</label>
          <input id="friend_tag" name="friend_tag" value={form.friend_tag} onChange={handleChange}
            disabled={isEdit} autoComplete="off" placeholder="@sam" className={input} aria-describedby="friend_tag-error" />
          <FieldError errors={errors} name="friend_tag" />
          {visibleSuggestions.length > 0 && (
            <ul className="mt-2 divide-y divide-asphalt/20 rounded-lg border border-asphalt/20" aria-label="Matching people">
              {visibleSuggestions.map((person) => (
                <li key={person.tag}>
                  <button type="button" onClick={() => setForm({ ...form, friend_tag: person.tag })}
                    className={`flex w-full items-center gap-3 p-2 text-left hover:bg-asphalt/5 ${focusRing}`}>
                    <Avatar tag={person.tag} size={32} />
                    <span className="flex-1">{person.display_name} <span className="text-asphalt/70">@{person.tag}</span></span>
                    <HonestyBadge honesty={person.honesty} />
                  </button>
                </li>
              ))}
            </ul>
          )}
        </div>

        <fieldset disabled={isEdit}>
          <legend className={label}>In this debt I am the…</legend>
          <div className="mt-1 flex gap-6">
            <label htmlFor="i_am_lender" className="flex items-center gap-2">
              <input id="i_am_lender" type="radio" name="i_am" value="lender" checked={form.i_am === "lender"} onChange={handleChange} className="focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-grape" />
              Lender (they owe me)
            </label>
            <label htmlFor="i_am_borrower" className="flex items-center gap-2">
              <input id="i_am_borrower" type="radio" name="i_am" value="borrower" checked={form.i_am === "borrower"} onChange={handleChange} className="focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-grape" />
              Borrower (I owe them)
            </label>
          </div>
          <FieldError errors={errors} name="i_am" />
        </fieldset>

        <div className="grid gap-4 sm:grid-cols-3">
          <div className="sm:col-span-2">
            <label htmlFor="amount" className={label}>Amount</label>
            <input id="amount" name="amount" type="number" min="0.01" step="0.01" inputMode="decimal"
              value={form.amount} onChange={handleChange} className={`${input} money`} aria-describedby="amount-error" />
            <FieldError errors={errors} name="amount" />
            {needsConversion && converted && (
              <p className="money mt-1 text-sm text-asphalt/70">≈ {formatMoney(converted, user.home_currency)} at today's rate</p>
            )}
          </div>
          <div>
            <label htmlFor="currency" className={label}>Currency</label>
            <select id="currency" name="currency" value={form.currency} onChange={handleChange} className={input} aria-describedby="currency-error">
              {CURRENCIES.map((code) => <option key={code}>{code}</option>)}
            </select>
            <FieldError errors={errors} name="currency" />
          </div>
        </div>

        <div>
          <label htmlFor="reason" className={label}>What was it for?</label>
          <input id="reason" name="reason" maxLength={120} value={form.reason} onChange={handleChange}
            placeholder="Concert tickets" className={input} aria-describedby="reason-error" />
          <FieldError errors={errors} name="reason" />
        </div>

        <div>
          <label htmlFor="due_date" className={label}>Due date</label>
          <input id="due_date" name="due_date" type="date" min={todayISO()} value={form.due_date}
            onChange={handleChange} className={input} aria-describedby="due_date-error" />
          <FieldError errors={errors} name="due_date" />
        </div>

        {!isEdit && (
          <p className="text-sm text-asphalt/70">
            Your friend gets a request to confirm this. It stays <strong>pending</strong> until they accept.
          </p>
        )}
        <div className="flex gap-3">
          <button type="submit" disabled={saving} className={buttonPrimary}>
            {saving ? "Saving…" : isEdit ? "Save changes" : "Send for confirmation"}
          </button>
          <button type="button" onClick={() => navigate(-1)} className={buttonSecondary}>Cancel</button>
        </div>
      </form>
    </section>
  );
}