---
name: writing-plans
description: Break an approved feature or spec into small, verifiable implementation tasks before editing code.
---

# Implementation Planning

Use this skill after requirements are clear and before writing code.

## Steps
1. **Scope the Branch:** Choose a Conventional Commit branch name (e.g. `feat/prize-pool-service`).
2. **List Exact File Changes:** Identify models, `services.py`, `views.py`, `urls.py`, templates, and `tests/` files to create or modify.
3. **Define Small Tasks (2–5 min each):**
   - Each task must have a clear verification step (`pytest` test or `ruff check .`).
   - Keep business logic in `services.py` and HTTP handling in `views.py`.
4. **Check Security & Data Integrity:**
   - Verify no client-supplied prices or payment statuses are trusted.
   - Verify database transactions (`transaction.atomic()`) for order/ticket/webhook mutations.
