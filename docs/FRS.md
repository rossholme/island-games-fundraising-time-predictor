# Functional Requirements Specification (FRS)
**Project:** Island Games Time Prediction Fundraiser  
**Status:** Draft v2.0  
**Last Updated:** 2027-01-01  

---

## 1. Executive Summary & Purpose
This web application enables supporters to fundraise for an athlete competing in the **Island Games** by purchasing time-prediction tickets for upcoming races. Supporters pay **£2.50 per ticket** to predict the athlete's official finish time. Once the official race result is recorded, the supporter whose prediction is closest to the actual finish time wins the **jackpot prize**, while the majority of funds go directly toward the Island Games fundraising goal.

Beyond serving as a live fundraising tool, this repository is designed as a **portfolio-grade software engineering project** demonstrating:
- Structured requirements engineering and Architecture Decision Records (ADRs)
- Secure payment processing with Stripe Checkout & idempotent webhooks
- Relational data modeling and transactional integrity
- AI-assisted development workflows using structured agent skills (`AGENTS.md`, `.agents/skills/`)

---

## 2. Prize Pool & Ticket Economics
| Rule | Specification |
| :--- | :--- |
| **Ticket Price** | Fixed at **£2.50** per prediction (multi-ticket purchases supported in a single checkout). |
| **Prize Pool Formula** | **20% (1/5th)** of gross ticket revenue for that race, **capped** at a configurable maximum (e.g. **£25.00** or **£50.00** per race). |
| **Fundraising Allocation** | **80%** of gross revenue, plus **100%** of any revenue above the prize cap threshold (e.g. once total raised exceeds £125 for a £25 cap, or £250 for a £50 cap). |
| **Example (Cap = £25)** | 20 tickets sold (£50 total) → Jackpot = £10 (20%), Fund = £40.<br>80 tickets sold (£200 total) → 20% = £40, capped at **£25** Jackpot, Fund = **£175**. |
| **Processing Fees** | Stripe fees (typically ~1.5% + 20p UK cards) are absorbed from the fundraising share for MVP so supporters pay a flat **£2.50 × tickets** at checkout. |

---

## 3. User Personas
1. **Supporter (Guesser):** Wants a fast, mobile-friendly way to pick a race, enter a predicted finish time, see the current jackpot & fundraising progress, and pay £2.50 via card/Apple Pay/Google Pay without creating an account.
2. **Athlete / Organizer (Admin):** Needs to create/manage races, set entry deadlines and jackpot caps (£25 or £50), monitor ticket sales, enter the official finish time, and determine/verify the winner.

---

## 4. Functional Requirements

### 4.1 Public Race & Fundraising Hub
- **FR-1.1 Hero & Story:** Display athlete profile, Strava profile link, total funds raised across all races, and a cost.
- **FR-1.2 Race Cards:** List upcoming, closed (awaiting result), and completed races with:
  - Race name, distance, date/time, and countdown to prediction cutoff
  - Current total raised, current jackpot size (live-calculated up to cap), and ticket count
  - Optional link (`race_url`) to the official race/course page so supporters can research the course
- **FR-1.3 Live Guess Board / Activity Feed:** Show anonymized or first-name/initial guesses (e.g. *"Alex M. — 18:42"*) and optional supporter cheer messages to create social proof and prevent duplicate-feeling blind guesses.

### 4.2 Prediction & Ticket Purchase Flow
- **FR-2.1 Time Input:** Intuitive time picker (`HH:MM:SS` or `MM:SS` depending on race distance, with optional tenths/hundredths if relevant) with clear validation against impossible times.
- **FR-2.2 Multi-Ticket Cart:** Supporters can submit 1 or more time predictions in a single transaction (£2.50 × N).
- **FR-2.3 Duplicate Guess Policy:** Multiple supporters may pick the same predicted time; exact ties split the jackpot equally.
- **FR-2.4 Cutoff Enforcement:** Predictions automatically lock at a configured `closes_at` timestamp (e.g., 15 minutes before race start), enforced on both UI and backend API.

### 4.3 Payments & Ticket Persistence (Stripe)
- **FR-3.1 Checkout Session:** Create a **Stripe Checkout Session** on the backend for `quantity × £2.50`, storing pending guess metadata or a pending `order_id` in the database.
- **FR-3.2 Webhook Fulfillment:** Listen to `checkout.session.completed` via a verified Stripe webhook (`stripe-signature`).
  - Tickets are only marked `CONFIRMED` once the webhook succeeds.
  - Webhook handler must be **idempotent** (using `stripe_event_id` deduplication) so retries never create duplicate tickets.
- **FR-3.3 Confirmation & Shareable Card:** After payment, redirect to a confirmation page displaying ticket ID(s), predicted time(s), and a one-click share button to drive more donations.

### 4.4 Result Entry & Winner Resolution
- **FR-4.1 Admin Authentication:** Protected Django Admin (`/admin/`) or custom staff-only dashboard restricted to the organizer.
- **FR-4.2 Official Result Entry:** Admin enters the official finish time in milliseconds/seconds.
- **FR-4.3 Winner Calculation:** System computes `abs(predicted_time_ms - actual_time_ms)` for all `CONFIRMED` tickets in that race and ranks the closest guess(es).
- **FR-4.4 Tie-Breaking Rule:** If two or more confirmed tickets have the exact same absolute difference (e.g., 2 seconds fast vs. 2 seconds slow, or identical guesses), the jackpot is **split equally** among tied winners. This rule must be stated clearly in the public Race Rules section.
- **FR-4.5 DNS / Race Cancellation:** Admin can mark a race as `CANCELLED` (triggering manual/automated Stripe refunds or rolling entries to another race per stated rules).

---

## 5. Non-Functional Requirements
- **NFR-1 Mobile-First UX:** 70%+ of traffic will come from social media/WhatsApp links on mobile. All forms and time pickers must be thumb-friendly.
- **NFR-2 Financial & Data Integrity:** Never trust client-supplied prices or payment status. All ticket confirmations come strictly from verified Stripe webhooks; prize pool math runs server-side.
- **NFR-3 Auditability:** Store raw Stripe `payment_intent_id`, `checkout_session_id`, and `stripe_event_id` for full reconciliation.
- **NFR-4 Accessibility & Performance:** WCAG 2.1 AA contrast, semantic HTML, fast initial load (< 2s).

---

## 6. High-Level Data Model (PostgreSQL)

```text
races
  id (uuid, pk)
  slug (text, unique)
  title (text)                 -- e.g. "Island Games 5000m Final"
  distance_label (text)        -- e.g. "5,000m"
  race_url (text, nullable)    -- optional link to official race/course page
  starts_at (timestamptz)
  closes_at (timestamptz)
  ticket_price_pence (int)     -- default 250 (£2.50)
  prize_cap_pence (int)        -- e.g. 2500 (£25) or 5000 (£50)
  prize_share_bps (int)        -- 2000 (20.00% = 1/5th)
  status (enum: draft | open | closed | completed | cancelled)
  actual_time_ms (int, nullable)
  created_at (timestamptz)

orders
  id (uuid, pk)
  race_id (uuid, fk -> races.id)
  supporter_name (text)
  supporter_email (text)
  cheer_message (text, nullable)
  ticket_count (int)
  amount_total_pence (int)
  stripe_session_id (text, unique)
  stripe_payment_intent_id (text, nullable)
  status (enum: pending | paid | expired | refunded)
  created_at (timestamptz)

tickets
  id (uuid, pk)
  order_id (uuid, fk -> orders.id)
  race_id (uuid, fk -> races.id)
  predicted_time_ms (int)
  status (enum: pending | confirmed | cancelled)
  created_at (timestamptz)

stripe_events
  id (text, pk)                -- Stripe event ID for idempotency
  type (text)
  processed_at (timestamptz)
```

---

## 7. Compliance & Risk Considerations

1. **Gambling / Lottery Regulations (UK & Crown Dependencies):** Paid-entry prize draws can fall under local gambling laws (e.g., UK Gambling Commission or Island-specific equivalents such as Guernsey/Jersey/Isle of Man). Framing the competition around **skill/judgment** (predicting athletic performance based on past times) vs. pure chance, or operating under **small society / incidental lottery** rules, should be verified locally before taking live payments.
2. **Stripe Terms of Service:** Stripe restricts certain gambling/betting activities. Clearly documenting the campaign as a **charity/athlete fundraising skill-based prediction game** (with a clear link to the Island Games athlete profile) helps avoid account holds.

---

## 8. Recommended Tech Stack
- **Backend & Web Framework:** Python + **Django** (MVT architecture, built-in Auth & Admin panel for race/result management, strong ORM & migrations)
- **Frontend & Styling:** Django Templates + **Tailwind CSS** + **HTMX** (or Alpine.js) for responsive, mobile-first interactivity without heavy SPA overhead
- **Database:** **PostgreSQL** in production (SQLite for local dev/testing) via Django ORM
- **Payments:** **Stripe Python SDK** (`stripe`) — Stripe Checkout Sessions + verified Webhooks
- **Testing:** `pytest` + `pytest-django` (unit tests for prize-pool math, cutoff locks, tie-breakers, and mocked Stripe webhook idempotency)
- **Code Quality & CI/CD:** `ruff` (linting/formatting) + GitHub Actions (lint + `pytest` on every PR)

---

## 9. UI & Visual Design Direction
- **Theme:** **Retro Regatta Poster** — thick crisp borders, hard offset shadows, tabular monospace race times, racing stripes, and perforated ticket-stub styling.
- **Color Palette:**
  - **Warm Cream** (canvas): `#F5F0E6`
  - **IOW Flag Navy** (hero, borders, ink, shadows): `#012A87`
  - **IOW Solent Blue** (stripes, badges): `#5881BB`
  - **Crisp White** (card surfaces, dividers): `#FFFFFF`
  - **Ryde Harriers Red** (CTAs, live badges, racing stripe): `#D21F26`
