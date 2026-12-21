# Payback — User Stories & Wireframe Index

Style direction: street-graffiti personality, asphalt black, sticker white, electric lime primary actions, graffiti purple secondary accents, teal supporting status, coral for errors/overdue states. Keep financial information calm and readable.

Each page has one primary user story and a matching PNG low-fidelity wireframe. Routes and sample values are illustrative.

## 01. Landing Page
**Route:** `/`

**User story:** As a new visitor, I want to understand what Payback does and how it helps me track money owed between people, so that I can decide whether to create an account.

**Page goal:** Explain the value quickly and invite visitors to sign up or log in.

**Wireframe:** `01_landing_page.png`

## 02. Sign Up
**Route:** `/signup`

**User story:** As a new user, I want to create a secure Payback account, so that I can track debts and repayments with people I know.

**Page goal:** Collect the minimum account details and show clear validation.

**Wireframe:** `02_sign_up.png`

## 03. Log In / Account Recovery
**Route:** `/login`

**User story:** As a returning user, I want to sign in or recover access to my account, so that I can safely return to my debt records.

**Page goal:** Provide sign-in, password recovery, and understandable error states.

**Wireframe:** `03_login_recovery.png`

## 04. Onboarding / Profile Setup
**Route:** `/onboarding`

**User story:** As a new user, I want to choose a unique Payback tag and set my basic preferences, so that friends can find me and reminders work the way I expect.

**Page goal:** Set up identity and reminder preferences before entering the dashboard.

**Wireframe:** `04_onboarding_profile.png`

## 05. Dashboard
**Route:** `/dashboard`

**User story:** As a user, I want to see what I owe, what others owe me, and what needs attention next, so that I know my money situation at a glance.

**Page goal:** Surface totals, upcoming due items, recent activity, and the main next action.

**Wireframe:** `05_dashboard.png`

## 06. Debts — I Owe
**Route:** `/debts/owed`

**User story:** As a borrower, I want to see all confirmed debts I owe, sorted by due date or balance, so that I can plan repayments and avoid missing deadlines.

**Page goal:** List debts owed by the current user with balance, due date, and status.

**Wireframe:** `06_debts_owed.png`

## 07. Debts — Owed to Me
**Route:** `/debts/lent`

**User story:** As a lender, I want to see confirmed debts other people owe me, so that I can track balances and send respectful reminders when needed.

**Page goal:** List outstanding debts owed to the current user without public shaming.

**Wireframe:** `07_debts_lent.png`

## 08. Add / Edit Debt
**Route:** `/debts/new`

**User story:** As either party to an informal loan, I want to enter the other person, amount, reason, and due date, so that we can review a clear record instead of relying on memory or texts.

**Page goal:** Create a pending debt record with validation and a clear confirmation step.

**Wireframe:** `08_add_edit_debt.png`

## 09. Debt Details
**Route:** `/debts/:id`

**User story:** As a borrower or lender, I want to see the agreed amount, remaining balance, due date, status, and repayment history, so that both parties can check the same record.

**Page goal:** Show the full debt timeline and role-appropriate actions.

**Wireframe:** `09_debt_details.png`

## 10. Record Repayment
**Route:** `/debts/:id/repay`

**User story:** As a borrower, I want to record a full or partial repayment against a confirmed debt, so that the remaining balance and repayment history stay accurate.

**Page goal:** Capture repayment amount and method, explain whether money moves, and prevent overpayment.

**Wireframe:** `10_record_repayment.png`

## 11. Search People / Requests
**Route:** `/search`

**User story:** As a user, I want to find someone by their Payback tag and send or respond to a money request, so that I can coordinate with the right person without confusing a request with a confirmed debt.

**Page goal:** Search tags, create a request, and review incoming/outgoing requests.

**Wireframe:** `11_search_requests.png`

## 12. Notifications
**Route:** `/notifications`

**User story:** As a user, I want timely reminders about upcoming due dates, overdue debts, and changes to debt records, so that I can act without having to remember everything myself.

**Page goal:** Group notifications by date and link each one to the relevant record.

**Wireframe:** `12_notifications.png`

## 13. Profile & Settings
**Route:** `/settings`

**User story:** As a user, I want to manage my profile, reminders, privacy, blocked users, and account security, so that Payback works for me and I stay in control.

**Page goal:** Make personal settings easy to find and explain their effects.

**Wireframe:** `13_settings.png`

## 14. Activity / Transaction History
**Route:** `/transactions`

**User story:** As a user, I want to review repayment and request activity with dates, people, amounts, and statuses, so that I can resolve confusion and keep a reliable record.

**Page goal:** Show chronological activity with filters and distinct pending, completed, failed, and reversed statuses.

**Wireframe:** `14_transaction_history.png`

## 15. Dispute Debt / Correction
**Route:** `/debts/:id/dispute`

**User story:** As a person who disagrees with a debt or repayment record, I want to flag the issue and explain why, so that inaccurate information can be reviewed instead of treated as fact.

**Page goal:** Provide a neutral dispute form, status tracking, and correction path.

**Wireframe:** `15_dispute_flow.png`

## 16. Blocked Users & Request Limits
**Route:** `/settings/safety`

**User story:** As a user, I want to block someone or limit their money requests, so that I can control unwanted interactions while preserving legitimate records.

**Page goal:** Let users manage blocks and limits with clear consequences and safe confirmation.

**Wireframe:** `16_blocked_users.png`

## 17. Help & Support
**Route:** `/help`

**User story:** As a user, I want to find help for debt records, repayments, reminders, and account access, so that I can resolve problems without guessing.

**Page goal:** Offer searchable help topics and a clear support contact path.

**Wireframe:** `17_help_support.png`

## Shared acceptance criteria
- Financial records are private to the people involved; authorization is enforced server-side.
- A new debt is pending until the other party confirms it; disputed debts are not treated as confirmed.
- A request, a confirmed debt, a repayment record, and an actual money transfer are distinct concepts.
- Manual repayment records do not imply that Payback moved money.
- Balances are based on confirmed debt amounts, confirmed repayments, and traceable adjustments.
- Every form has labels, validation, helpful error messages, and keyboard-accessible controls.
- Empty, loading, error, pending, disputed, and success states are designed where relevant.
- Graffiti is used for brand personality; money, dates, and status text remain readable.
