---
name: test-driven-development
description: Follow Red-Green-Refactor with pytest-django for all business logic, prize-pool math, cutoff checks, tie-breakers, and Stripe webhooks.
---

# Test-Driven Development (TDD)

Use this skill whenever implementing or modifying business logic in `services.py` or models.

## Cycle: Red -> Green -> Refactor
1. **Red:** Write a failing `pytest` test first describing the expected behavior and edge cases:
   - Example: 20% prize pool below cap, at cap (£25 / £50), and above cap.
   - Example: Duplicate `stripe_event_id` does not create duplicate `Ticket` rows.
   - Example: Prediction submitted after `race.closes_at` is rejected.
   - Run `pytest` and confirm it fails for the expected reason.
2. **Green:** Write the simplest clean implementation in `services.py` to make the test pass. Re-run `pytest`.
3. **Refactor:** Remove duplication, add type annotations and docstrings, and run `ruff check .` + `pytest` to confirm everything stays green.
