
---
name: payback-ui
description: Payback's visual style and React UI conventions. Use when styling, restyling or adding any page or component in frontend/src, so the result follows the graffiti style guide while money, dates and status text stay calm and readable.
---
# Payback UI conventions

## The look

Street-graffiti personality, calm money. Graffiti (the marker font, tilted stickers, spray
effects) is for the logo, page headings, empty states and celebration moments such as the
PAID stamp. It is NEVER used for amounts, dates, status text, form labels or error messages.

## Colors (Tailwind theme names from `frontend/src/index.css`)

| Token       | Hex     | Use                                                    |
| ----------- | ------- | ------------------------------------------------------ |
| `asphalt` | #141414 | Page background, nav bar                               |
| `sticker` | #F7F5EF | Cards, main text on dark                               |
| `lime`    | #C6F432 | Primary actions only (one per screen), CONFIRMED, PAID |
| `grape`   | #A77BFF | Secondary accents, "You owe" card, info notes, PENDING |
| `teal`    | #3DDBC9 | Supporting status, "Owed to you" card                  |
| `coral`   | #FF6B5B | Errors, overdue, DISPUTED, destructive actions only    |

Do not add new colors. Text on `asphalt` must be `sticker` (or `sticker/70` for quiet text);
text on `lime`, `grape`, `teal` and `sticker` must be `asphalt`.

## Fonts

- `font-marker` (Permanent Marker): logo and `h1` headings only.
- `font-sans` (Inter): everything else. Money uses the `money` class (tabular numbers).

## Where styles live

- Shared class lists are in `frontend/src/components/ui.js` (`card`, `buttonPrimary`,
  `buttonSecondary`, `buttonDanger`, `input`, `label`, `heading`). Change them there first.
- Status colors are in `StatusBadge.jsx`, honesty colors in `HonestyBadge.jsx`.
- Use Tailwind utility classes. No new CSS files, no inline `style` except for sizes computed
  from props.

## Layout

- Mobile-first, one column, `max-w-3xl` content. On small screens, the main links move to a
  bottom nav bar: Home, Debts, Search, Alerts, Settings.
- One lime primary button per screen. Secondary buttons are outlined.
- Every action that changes money, a dispute or a block asks first through `useConfirm()`
  (`frontend/src/hooks/useConfirm.jsx`), with a message that names the amount and the other person.
  Keep "Go back" as the focused button. Never remove a confirmation step.
- Every page has loading, empty and error states.

## Accessibility (must keep)

- Every input keeps its `<label htmlFor>`; errors stay in `FieldError` next to the field.
- Keep `focus-visible` rings on everything clickable.
- Keep contrast at WCAG AA or better. Animations must respect `motion-reduce:`.

## Do not change

- Anything in `frontend/src/utilities.jsx` (API calls, the refresh interceptor).
- Routes in `router.jsx`, or what data a page loads or sends.
- Button and label text that tests or the demo rely on, unless asked.

## Check your work

Run `docker compose exec frontend npm run lint`, check `docker compose logs frontend` ends with `built in`
(the watcher rebuilds on every save), then use the `qa-tester` agent.
