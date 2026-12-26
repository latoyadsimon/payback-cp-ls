
# Payback

Payback is a full-stack app where friends record informal loans: a debt is pending until the
other person accepts it, either person records a repayment and the other confirms it, and
Payback sends reminders and live alerts.
**For now, Payback never moves money; it only records what happened.** Sending money in the
app (like Zelle or Cash App) is planned for a future version. Until that work is started on
purpose, don't add payment features, bank or card fields, or payment APIs, and when it starts
it gets its own plan first (a licensed payment provider, security, fraud and refunds).

## Layout

- `server/`: Django 6 + Django REST Framework API (`user_app`, `debt_app`), tests in `server/tests/`
- `frontend/`: React (Vite) + Tailwind + axios, pages in `src/pages/`, shared UI in `src/components/`, custom hooks in `src/hooks/`
- `db/`: the PostgreSQL image. `nginx/`: web server (serves the React build from `frontend/dist`).
- `docker-compose.yml`: one file for your laptop and EC2; `.env` decides dev or production

## Commands

- Start everything: `docker compose up -d` (the `frontend` watcher rebuilds `frontend/dist`, Nginx serves it on :80, Django on :8000)
- Back-end tests: `docker compose exec backend python manage.py test`
- Front-end checks: `docker compose exec frontend npm run lint` (watch the build with `docker compose logs -f frontend`)
- Reset the demo account: `docker compose exec backend python manage.py seed_demo`

## How the app works (keep these true)

- **Both people agree.** A debt is pending until the other person accepts, declines or disputes it, and
  a repayment only counts once the other person confirms it (or after 7 days with no answer).
  Disputes never lower the honesty score.
- **Every money action asks first.** Accepting, declining, disputing, repaying, removing and reminding
  open the `useConfirm()` pop-up (`src/hooks/useConfirm.jsx`) before anything is sent.
- **Alerts.** Create notifications only through `notify()` in `debt_app/notify.py`. The front end checks
  for new ones every 15 seconds (`src/hooks/useAlerts.jsx`, polling, not WebSockets); pages put
  `refreshKey` in their `useEffect` dependencies to reload by themselves.
- **Currencies.** A debt is always repaid in its own currency. Converted amounts (`in_my_currency`,
  the note in alerts, `accepted_rates`) are for showing only: never store them as balances or
  convert repayments at an old rate.
- **Demo account.** Users with `is_demo=True` only see each other, never get emails, can't change their
  login, and are rebuilt every night by `seed_demo`. Tags starting with "demo" are reserved.

## Rules

- Never read, print or commit `.env`, keys, or passwords. Secrets come from environment variables.
- Follow the `payback-api` skill for API work and the `payback-ui` skill for UI work.
- Django commands that touch the database run inside the backend container.
- After a UI change, ask the `qa-tester` agent to click through the app.
- Tests never call the internet: mock the APIs, or put fake rates in the cache.
