---
name: brainstorming
description: Clarify requirements, edge cases, and architecture tradeoffs before writing implementation code or specs.
---

# Brainstorming & Design Discovery

Use this skill before starting any non-trivial feature or architectural change.

## Steps
1. **State the Goal:** Summarize what problem the feature solves for supporters or the athlete/admin.
2. **Identify Edge Cases:**
   - Money: integer pence only, rounding/remainder behavior, £25/£50 cap boundary.
   - Time: timezone handling (`UTC` vs local race time), cutoff lock (`closes_at`), `MM:SS` vs `HH:MM:SS`.
   - Payments: duplicate webhook delivery, expired checkout sessions, race cancellation/refunds.
3. **Compare Options:** Present 2–3 concrete approaches with pros/cons and a clear recommendation.
4. **Confirm Decisions:** Document non-obvious architectural choices as an ADR in `docs/adr/` before coding.
