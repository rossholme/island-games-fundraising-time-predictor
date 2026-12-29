---
name: code-review
description: Run a structured quality, security, and AGENTS.md compliance review before committing or opening a Pull Request.
---

# Pre-Commit & PR Code Review

Use this skill before committing or opening a Pull Request.

## Checklist
1. **Architecture (`AGENTS.md`):**
   - Are `views.py` thin and business rules inside `services.py`?
   - Are all monetary values in integer **pence** and race times in integer **milliseconds**?
2. **Security & Stripe Integrity:**
   - Are `.env` files and secret keys excluded from `git status` / `git diff`?
   - Is ticket pricing computed server-side?
   - Are tickets confirmed only inside a verified, idempotent Stripe webhook handler?
3. **Code Quality & Tests:**
   - Does `ruff check .` pass with zero warnings/errors?
   - Does `pytest` pass with all new/changed behavior covered?
   - Does the commit message follow Conventional Commits (`<type>(<scope>): <imperative summary>`)?
