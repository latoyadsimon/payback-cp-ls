
---
name: payback-api
description: Payback's Django REST API conventions. Use when adding or changing any endpoint, serializer, view, URL or API test in server/ (user_app, debt_app), so new code matches the existing auth, ownership, status-code and test patterns.
---
# Payback API conventions

Payback is a Django REST Framework API for recording informal loans between friends.
Payback never moves money; it only records debts and repayments.

## Layout

- `server/user_app/`: `AppUser` (email login, `@tag`), `Block` (pause/block), auth views, user search.
- `server/debt_app/`: `Debt`, `Repayment`, `honesty.py` (honesty rating), debt and repayment views.
- `server/tests/`: one numbered test per file (`test_NN_<what_it_checks>.py`).
- All URLs live under `/api/v1/` and use plural nouns: `debts/`, `debts/<id>/`, `repayments/<id>/`, `blocks/`.

## Authentication

- JWTs live in HttpOnly cookies named `access` and `refresh`, never in the response body or headers.
- `user_app.authentication.CookieAuthentication` is the default authentication class, and
  `IsAuthenticated` is the default permission (see `REST_FRAMEWORK` in settings).
- Protected views inherit `AuthenticatedView`. Public views (register, login, refresh) inherit
  `PublicView`, which has `authentication_classes = []` and `AllowAny`.
- Set and clear cookies only with `user_app.cookies.set_auth_cookies` / `clear_auth_cookies`.

## Ownership and privacy rules (must never be broken)

1. Every lookup is scoped to `request.user`: `get_object_or_404(my_debts(request.user), id=id)`.
   Someone else's object returns **404**, never 403, so users can't learn it exists.
2. A debt is visible only to its lender and borrower.
3. Only the person who did NOT create a debt can respond to it (`confirmed`, `declined`, `disputed`).
4. Only the creator can edit or cancel a debt, and only while it is `pending` (cancel also allowed when `declined`).
5. Only the borrower records repayments. Only the person who recorded a repayment can change or delete it.
6. After any repayment change, call `debt.refresh_paid_status()`.
7. Confirmed and paid debts are never deleted.
8. The honesty rating (`honesty_for(user)`) is shown only where someone decides whether to lend:
   user search results and `other_person` on a **pending** debt. Never on lists of confirmed debts.
9. A `Block` from user A to user B (pause or block) stops B from creating new debts with A.
   Only `level="block"` hides A from B's search. Existing debts are always kept.

## Views

- `APIView` classes named in the course pattern: `AllDebts` (list + create), `ADebt` (one item).
- Import status as `from rest_framework import status as s` and always return an explicit status.
- Validate with `ser.is_valid(raise_exception=True)`; never call `objects.create()` with request data.
- Reuse model `clean()` rules in serializers through `django_errors_to_drf`.

## Status codes

| Situation                                                              | Code                |
| ---------------------------------------------------------------------- | ------------------- |
| Created                                                                | 201                 |
| Deleted, logged out, refreshed                                         | 204                 |
| Bad input or a rule about state (e.g. "already confirmed", overpaying) | 400 with field keys |
| Not logged in, bad or expired token                                    | 401                 |
| Logged in but the wrong person for this action                         | 403 with `detail` |
| Not yours, or doesn't exist                                            | 404 with `detail` |

## Money

- Always `Decimal` and `DecimalField(max_digits=10, decimal_places=2)`, never float.
- Money goes out in JSON as strings like `"20.00"`.
- Currency codes are 3 letters, stored upper-case.

## Tests

- Continue the numbering from the highest existing `tests/test_NN_*.py`. One test per file.
- Start every file with a docstring: `User story: As a ..., I want ... so that ...`, then what the
  test sends and exactly what it expects.
- Class `Test_<name>(APITestCase)`, method `test_0NN_<name>`.
- Create users through the API with a `register(client, email, tag)` helper; the client keeps the
  cookies. Use a separate `APIClient()` for each extra person.
- Run one file: `python manage.py test tests.test_NN_name`. Run all: `python manage.py test`.
  Both run inside the backend container: `docker compose exec backend bash`.
