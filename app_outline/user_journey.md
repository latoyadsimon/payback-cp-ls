# Payback — User Journey

Payback helps friends keep a shared, honest record of informal loans.
**Payback never moves money. It only records what happened.**

## The main loop (see `app.png`)

1. **Opens Payback** → lands on the **Dashboard** and sees what they owe, what they're owed, and what's due next.
2. **Taps "+ Add a Debt".**
3. **Finds a friend by @tag** and enters the amount, reason and due date.
   - ⚠️ Invalid amount or missing details → show an inline error and keep the other fields filled in.
4. **Sends the debt for confirmation.** It is **pending** until the friend responds.
5. **Friend reviews it:** Accept / Decline / Dispute.
   - ⚠️ Disputed → mark it "Disputed" and do **not** count it as confirmed.
6. **The confirmed debt appears on both dashboards.**
7. **The borrower records a repayment** (full or partial) → the remaining balance updates. At $0 it shows **PAID**.

## Debt statuses

`pending` → `confirmed` → `paid`
`pending` → `declined`
`pending` or `confirmed` → `disputed`

## Who can do what

| Action | Borrower | Lender |
|---|---|---|
| Create a debt | ✅ | ✅ |
| Accept / decline / dispute a pending debt | Only the person who did **not** create it | (same) |
| Record a repayment | ✅ | ❌ |
| Send a reminder | ❌ | ✅ (stretch) |
| See the debt at all | Only these two people | (same) |

## MVP for the 5-day build (driven by the grading rubric)

- **Auth (4 pts):** Sign Up, Log In, Log Out, Settings (update account info)
- **CRUD resource 1, Debt (4 pts):** create (Add Debt), read (Dashboard, lists, Details), update (edit while pending; accept/decline), delete (cancel a pending debt)
- **CRUD resource 2, Repayment:** create (Record Repayment), read (history on Details), update (fix a mistake), delete (remove a mistaken record)
- **External APIs (4 pts):** shown on Add Debt / Debt Details / Dashboard
- Stretch: disputes, notifications, search/requests, blocked users, help, onboarding
