---
name: systematic-debugging
description: Diagnose bugs through reproduction, root-cause isolation, and regression tests instead of guesswork.
---

# Systematic Debugging

Use this skill whenever a test fails, a Django view errors, or a Stripe webhook behaves unexpectedly.

## Steps
1. **Reproduce Reliably:** Capture the exact error, traceback, and inputs. Write a minimal failing `pytest` test that reproduces the bug.
2. **Isolate Root Cause:** Trace the data flow (request -> `views.py` -> `services.py` -> ORM/Stripe) to find where actual state diverges from expected state.
3. **Fix at the Source:** Apply a targeted fix rather than patching symptoms.
4. **Verify:** Run the new regression test, the full `pytest` suite, and `ruff check .`.
