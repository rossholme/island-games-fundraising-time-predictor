# AGENTS.md — Engineering Standards & Workflow

This file defines the repository's engineering practices, naming conventions, Git workflow, and security boundaries for both human contributors and AI coding agents.

---

## 1. Tech Stack & Architecture
- **Language / Framework:** Python 3.12+ & Django
- **Database:** PostgreSQL in production (SQLite for local dev/tests) via Django ORM
- **Payments:** Stripe Python SDK (`stripe`) — Checkout Sessions + verified Webhooks
- **Frontend:** Django Templates + Tailwind CSS + HTMX
- **Quality & Testing:** `pytest` + `pytest-django`, `ruff` (lint & format)

### Architectural Boundaries
- **Thin Views, Fat Services:** Keep `views.py` focused on HTTP request/response handling. Put all business logic (prize-pool math, cutoff checks, tie-breaking, Stripe webhook fulfillment) in dedicated `services.py` functions.
- **Integer Units Only:**
  - Store all money in **integer pence** (`ticket_price_pence = 250`, `prize_cap_pence = 2500` or `5000`). Never use `float` for currency.
  - Store all race times in **integer milliseconds** (`predicted_time_ms`, `actual_time_ms`).

---

## 2. Git Workflow & Naming Conventions

### Commit Messages (Conventional Commits)
Use the format `<type>(<scope>): <imperative summary>` (subject line <= 72 characters):
- `feat:` New user-facing feature or model/endpoint
- `fix:` Bug fix
- `docs:` Documentation, FRS, ADRs, README updates
- `test:` Adding or updating `pytest` tests
- `refactor:` Code restructuring without changing behavior
- `chore:` Tooling, dependencies, `.gitignore`, config
- `ci:` GitHub Actions workflows

**Examples:**
- `docs: add functional requirements specification`
- `feat(races): add 20% capped prize pool calculator`
- `test(stripe): verify webhook idempotency on duplicate events`

### Commit Granularity
- For issue-driven work, prefer one focused commit per independently verifiable checklist item.
- Keep an item's implementation and directly related tests together.
- Combine checklist items when they are tightly coupled or separating them would leave a broken or incoherent intermediate state; avoid splitting solely to increase the commit count.

### Branch Naming
Work on feature branches and merge into `main` via Pull Requests:
- `feat/<kebab-case-summary>` (e.g. `feat/stripe-checkout-flow`)
- `fix/<kebab-case-summary>` (e.g. `fix/cutoff-timezone-check`)
- `docs/<kebab-case-summary>` (e.g. `docs/architecture-decisions`)
- `chore/<kebab-case-summary>` (e.g. `chore/ci-pipeline`)

---

## 3. Python & Django Conventions
- Follow **PEP 8** and enforce with `ruff`.
- Add concise docstrings and Python type annotations to all service functions.
- **Naming:**
  - Models: `PascalCase` singular (`Race`, `Order`, `Ticket`, `StripeEvent`)
  - Functions / variables / URL names: `snake_case` (`calculate_prize_pool_pence`)
  - Constants: `UPPER_SNAKE_CASE` (`DEFAULT_TICKET_PRICE_PENCE = 250`)
  - Templates: `snake_case.html` inside `templates/<app_name>/`

---

## 4. Security & Payment Integrity (Non-Negotiable)
- **Never commit secrets:** `.env` files, Stripe secret/webhook keys, and `SECRET_KEY` must stay out of Git.
- **Server-side pricing:** Never trust ticket prices or totals sent from the browser. Compute `quantity * race.ticket_price_pence` on the server when creating a Stripe Checkout Session.
- **Webhook-only confirmation:** Tickets must only transition to `CONFIRMED` inside a verified `stripe.Webhook.construct_event(...)` handler, deduplicated by `stripe_event_id` in a database transaction.

---

## 5. Definition of Done
Before committing or opening a PR:
1. Relevant `pytest` unit/integration tests pass.
2. `ruff check .` passes with zero errors.
3. No secrets, debug prints, or unrelated changes are included in `git diff`.
