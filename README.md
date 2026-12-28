# Payback

**Live site:** [payback-personal-proj-ls.duckdns.org](https://payback-personal-proj-ls.duckdns.org/)
**Demo video:** _add your link here_
**Try it without signing up:** press **Try the demo** on the home page

Payback keeps an honest, shared record of money between friends. One person records a loan,
the other accepts it, repayments count once both people confirm them, and Payback sends the
reminders so nobody has to have the awkward conversation.

> For now, Payback doesn't move money. It only records what happened. Sending money in the
> app is planned for a future version (see Future work).

## Features

- **Accounts:** sign up, log in, log out and update your account. JWTs are kept in HttpOnly
  cookies and refresh themselves quietly (15-minute access, 7-day refresh with rotation).
- **Debts (CRUD):** record a debt with a friend by their @tag; it stays *pending* until they
  accept, decline or dispute it. The creator can edit or cancel it while it's pending, or fix it
  after a dispute.
- **Repayments (CRUD), confirmed by both people:** either person records a full or partial
  repayment, and the other confirms or disputes it (with a reason). Only confirmed repayments
  count. A disputed one can be fixed or withdrawn; unanswered ones confirm automatically after
  7 days. At $0 remaining the debt is marked **PAID**. Every step is kept in the debt's history.
- **Dashboard:** what you owe and what you're owed, converted to your home currency, requests
  waiting on you, and the next due date.
- **Live alerts:** the app checks for new alerts every 15 seconds, shows a pop-up, and reloads
  the page you're on, so nobody has to refresh. You're told when a request is accepted or declined.
- **Two currencies:** a debt sent in another currency is shown in yours too, at today's rate
  ("≈ $54.11, €50.00 agreed in EUR"), next to the rate on the day it was accepted. It's always
  repaid in the agreed currency, so a rate change never short-changes the lender.
- **Reminders:** in-app notifications plus email, 3 days before the due date, on the due date,
  and every 3 days while overdue. Lenders can also send one friendly reminder a day.
- **Honesty rating:** a score from someone's repayment history, shown only when you're deciding
  whether to lend (search results and pending requests).
- **Pause and block:** stop someone sending you new debts (pause), or also hide from their
  search (block). Existing records always stay.
- **Demo account:** one click logs in to a shared account full of sample debts in every
  status. Demo users only meet each other, never get emails, and are reset every night.

## External APIs

| API                                                 | Where it's called                                                    | What it does                                                                     |
| --------------------------------------------------- | -------------------------------------------------------------------- | -------------------------------------------------------------------------------- |
| [ExchangeRate-API](https://www.exchangerate-api.com) | Server-side (`requests`, key in `.env`, cached in Redis for 6 h) | Converts debts in other currencies for Dashboard totals and the Add Debt preview |
| [Resend](https://resend.com)                         | Server-side (`requests`, key in `.env`)                          | Sends reminder emails                                                            |
| [DiceBear](https://www.dicebear.com)                 | Client-side (image URL, no key)                                      | Draws an avatar for every @tag                                                   |

API keys are never sent to the browser or committed to git.

## Tech stack

- **Back end:** Python, Django 6, Django REST Framework, Simple JWT, PostgreSQL 15, Redis, Gunicorn, WhiteNoise
- **Front end:** React 19, Vite, React Router, axios, Tailwind CSS 4
- **Infrastructure:** Docker Compose, Nginx, AWS EC2 (Ubuntu 24.04), DuckDNS, Let's Encrypt (Certbot)
- **AI tooling:** Claude Code with project skills, a QA agent, and Playwright + PostgreSQL MCP servers

## Run it locally

You need Docker Desktop and Git.

```bash
git clone https://github.com/<you>/personal-project-payback-ls.git
cd personal-project-payback-ls
cp .env.example .env          # then fill in SECRET_KEY, POSTGRES_PASSWORD and the API keys
sudo mkdir -p /etc/letsencrypt  # Nginx shares this folder (empty on a laptop)
docker compose up -d --build   # FRONTEND_COMMAND=watcher in .env rebuilds React on every save
docker compose exec backend python manage.py migrate
docker compose exec backend python manage.py createsuperuser
```

- App (React built by the watcher, served by Nginx): http://localhost  (refresh the browser after a save)
- API: http://localhost:8000/api/v1/
- Admin: http://localhost:8000/admin/

Demo account: `docker compose exec backend python manage.py seed_demo`

Optional sample data: `docker compose exec backend python manage.py loaddata user_data block_data debt_data repayment_data`

### Environment variables

Every variable is listed with a placeholder in [`.env.example`](.env.example). The app runs
without the API keys; exchange-rate conversion and emails are then skipped.

## Tests

88 back-end tests cover models, every endpoint (success and failure cases), ownership rules,
two-person confirmation and disputes, the honesty rating, the reminder schedule, and both server-side APIs (mocked, so tests never
call the internet).

```bash
docker compose exec backend python manage.py test
docker compose exec frontend npm run lint
```

## API overview

All routes are under `/api/v1/` and need a logged-in user unless marked public.

| Resource      | Routes                                                                                                            |
| ------------- | ----------------------------------------------------------------------------------------------------------------- |
| Auth (public) | `POST auth/register/`, `POST auth/login/`, `POST auth/demo/`, `POST auth/refresh/`, `POST auth/logout/` |
| Account       | `GET/PATCH users/me/`, `GET users/?tag=`                                                                      |
| Debts         | `GET/POST debts/`, `GET debts/summary/`, `GET/PATCH/DELETE debts/<id>/`, `POST debts/<id>/remind/`        |
| Repayments    | `GET/POST debts/<id>/repayments/`, `GET/PATCH/DELETE repayments/<id>/`                                        |
| Blocks        | `GET/POST blocks/`, `GET/PATCH/DELETE blocks/<id>/`                                                           |
| Notifications | `GET notifications/`, `POST notifications/read-all/`, `PATCH/DELETE notifications/<id>/`                    |
| Rates         | `GET rates/convert/?amount=&from=&to=`                                                                          |

## Deployment

The same `docker-compose.yml` runs on one EC2 instance; only `.env` differs (`DEBUG=False`,
`COOKIE_SECURE=True`, `NGINX_CONF=https`, the domain). Nginx (ports 80/443) serves the React build
and proxies `/api` and `/admin` to Gunicorn + Django, with PostgreSQL and Redis behind them.
HTTPS comes from Let's Encrypt via Certbot (standalone mode, with renewal hooks that stop and
restart the containers). Daily cron jobs run `python manage.py send_reminders` and `python manage.py seed_demo`.

```bash
git pull
sudo docker compose up -d --build
```

## Claude Code setup

- `CLAUDE.md`: project overview and rules for Claude Code
- `.claude/skills/payback-api/SKILL.md`: API conventions (auth, ownership, status codes, tests)
- `.claude/skills/payback-ui/SKILL.md`: the style guide as rules for UI work
- `.claude/agents/qa-tester.md`: a subagent that clicks through the app with Playwright and reports bugs
- `.mcp.json`: Playwright (browser) and PostgreSQL (read-only) MCP servers; the database URL comes from the `PAYBACK_DATABASE_URI` environment variable
- `.claude/settings.json`: permissions (allowed test/lint commands, `.env` and SSH keys denied)

## Future work

- Send money in the app (like Zelle or Cash App), recorded as an in-app repayment
- Password recovery, onboarding, and an activity history page
- A verified sending domain for Resend, so every user receives emails

## Credits

Built by LaToya for Code Platoon (Eagle cohort), December 2026.
