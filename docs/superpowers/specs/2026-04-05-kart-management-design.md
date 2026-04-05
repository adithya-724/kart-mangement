# Go-Kart Track Management System — Design

**Date:** 2026-04-05
**Status:** Draft for review
**Owner:** adithya.madhu

## Purpose

A web-based management system for a single go-kart track business. Inspired by [RaceFacer](https://www.racefacer.com/), scoped down to an MVP that covers day-to-day track operations without timing hardware, online payments, or a customer mobile app.

## Target Context

- **Users:** Track staff (front-desk / marshal combined role) and an admin (configuration, reports).
- **Deployment:** Single track, single Django process + Postgres. Production use.
- **Out of scope for MVP:** Online self-booking, payment gateway, mobile app, timing hardware integration, multi-tenant SaaS, digital waiver capture.

## MVP Scope

1. **Driver profiles** — persistent, phone-indexed, waiver tracking, visit stats.
2. **Kart fleet** — numbered karts, availability/maintenance/retired status.
3. **Slot templates** — recurring schedule that generates concrete time slots.
4. **Staff-only booking** — bookings against slots with payment tracking (cash/card, paid/unpaid, amount).
5. **Session run** — check-in, kart allocation, manual lap-time entry, finalize.
6. **Results display** — staff results page + public TV scoreboard (HTMX polling).
7. **Auth & roles** — Django users in two groups: `staff` and `admin`.
8. **Admin config** — Django admin for karts, slot templates, users.

## Tech Stack

- **Backend:** Django 5.x, PostgreSQL.
- **Frontend:** Django templates + HTMX + Alpine.js + Tailwind CSS. No build pipeline, no SPA.
- **Auth:** Django built-in auth with `staff` and `admin` groups.
- **Deployment:** Single Gunicorn process behind nginx, Postgres alongside. WhiteNoise or nginx for static files. No Redis or Celery in MVP.
- **Testing:** `pytest-django` + `factory_boy`.
- **CI:** GitHub Actions running tests, `ruff`, optional `mypy`.

## Architecture Overview

Single Django monolith organized as multiple apps. Routes:

- `/staff/*` — login-required staff UI (day-to-day operations).
- `/admin/*` — Django admin for power-user configuration.
- `/scoreboard/<slot_id>/` — public read-only live scoreboard for a TV at the track.

One deployable unit, one database, no background services in MVP.

## Domain Model

### `drivers` app
- **Driver**: `name`, `phone` (unique, indexed), `email`, `date_of_birth`, `waiver_signed` (bool), `waiver_signed_date`, `waiver_version`, `is_active` (bool, default True), `notes`, `created_at`.
- Computed: `visits_count`, `best_lap_overall`, `last_visit_date` (via queries / annotations).

### `karts` app
- **Kart**: `number` (unique), `status` (`available` / `maintenance` / `retired`), `notes`, `created_at`.
- **MaintenanceLog** *(lightweight)*: `kart` (FK), `date`, `description`, `staff_user` (FK).

### `sessions` app
- **SlotTemplate**: `name`, `start_time`, `end_time`, `interval_minutes`, `duration_minutes`, `capacity`, `price`, `days_of_week` (Postgres `ArrayField(IntegerField)`, values 0=Mon..6=Sun), `active`.
- **Slot**: `date`, `start_time`, `duration_minutes`, `capacity`, `price`, `template` (FK, nullable), `status` (`scheduled` / `running` / `finalized` / `cancelled`).
- Unique constraint on **Slot**: `(date, start_time)`.

### `bookings` app
- **Booking**: `driver` (FK), `slot` (FK), `payment_status` (`unpaid` / `paid` / `refunded`), `amount`, `payment_method` (`cash` / `card` / `other`), `paid_at`, `created_at`, `created_by` (FK → User).
- Unique constraint: `(driver, slot)`.

### `racing` app
- **SessionEntry**: `booking` (OneToOne), `kart` (FK, nullable until assigned), `checked_in` (bool), `checked_in_at`, `position` (nullable), `best_lap_ms` (nullable), `total_time_ms` (nullable).
- **LapTime**: `session_entry` (FK), `lap_number`, `time_ms`, `recorded_at`.
- Unique constraint: `(session_entry, lap_number)`.

### `accounts` app
- Uses Django's built-in `User`. Two groups: `staff`, `admin`.

### Relationships
```
SlotTemplate → generates → Slot
Driver + Slot → Booking → SessionEntry → LapTime(s)
Kart → (over time) N × SessionEntry
```

## User Flows

### Configure the track (admin, one-time / occasional)
1. Admin creates Kart records (#1..#N).
2. Admin creates a SlotTemplate (e.g. every 15 min, 10:00–22:00, capacity 10, ₹500).
3. A Django management command (`generate_slots`) is run (manually or via cron) to generate concrete Slot rows from active templates for the next N days.

### Book a customer (staff)
1. Staff searches driver by phone; creates profile if not found (incl. waiver flag/date).
2. Staff picks a future slot; system validates capacity.
3. Booking is created; HTMX updates the slot card's remaining capacity.
4. Staff records payment (amount + method), clicks "Mark Paid"; row updates via HTMX.

### Run a session (staff)
1. Staff opens the slot's run page.
2. For each booking: check driver in, assign an available kart from a filtered dropdown.
3. Race happens on the physical track.
4. Staff enters lap times per driver — either one at a time, or paste-multiple as one lap time per line (decimal seconds, e.g. `42.18`).
5. System computes `best_lap_ms`, `total_time_ms`, `position` for each entry.
6. Staff clicks "Finalize Session"; the slot status becomes `finalized` and results are immutable.

### TV scoreboard (public)
1. Someone opens `/scoreboard/<current_slot_id>/` on a TV browser.
2. Page shows leaderboard: position, driver name, kart #, best lap, last lap.
3. HTMX polls every 3 seconds; the `<tbody>` fragment is swapped in with updated data.

## Pages & Endpoints

### Staff pages (server-rendered)
| Path | Purpose |
|---|---|
| `/staff/` | Today dashboard: grid of today's slots + driver search |
| `/staff/drivers/` | Search / list / create drivers |
| `/staff/drivers/<id>/` | Driver profile: contact, waiver, stats, visit history |
| `/staff/slots/<id>/book/` | Add booking to a slot |
| `/staff/sessions/<slot_id>/run/` | Session run: check-in, kart allocation, lap entry, finalize |
| `/staff/karts/` | List karts; toggle maintenance |

### HTMX fragment endpoints
| Path | Returns |
|---|---|
| `POST /staff/bookings/<id>/mark-paid/` | Updated booking row |
| `POST /staff/session-entries/<id>/assign-kart/` | Updated entry row |
| `POST /staff/session-entries/<id>/laps/` | Updated leaderboard row |
| `GET /scoreboard/<slot_id>/leaderboard/` | Leaderboard `<tbody>` |

### Admin pages
Django admin for `Kart`, `SlotTemplate`, one-off `Slot`, `User`/`Group` management.

## Validation & Error Handling

**Business-rule validation (enforced at model + form level):**
- Booking rejected if slot capacity is full.
- Booking rejected for past slots (admin override flag allowed).
- Booking form warns and requires staff sign-off if driver has no valid waiver.
- Kart allocation dropdown shows only `available` karts not already allocated in the same slot.
- LapTime: `lap_number` > 0 and unique per SessionEntry; `time_ms` > 0.
- Finalize requires every checked-in entry to have ≥ 1 lap; confirm prompt if any checked-in entry has zero laps.
- Finalized sessions return 409 Conflict on any lap-edit endpoint.

**Concurrency:**
- Booking creation uses `select_for_update()` on the Slot row inside a transaction.
- Kart allocation uses `select_for_update()` on the Kart row per slot.

**User-facing errors:**
- HTMX endpoints return an error partial (inline red banner) on 4xx.
- Full-page views use Django messages framework.
- 500 pages are generic in prod; full tracebacks in dev.

**Audit trail (lightweight):**
- `Booking`, `SessionEntry`, `LapTime` capture `created_by` (staff user).
- Full history via `django-simple-history` is deferred to post-MVP.

**Data integrity:**
- Drivers are soft-deleted (`is_active=False`) to preserve history.
- Retired karts remain in DB to preserve historical `SessionEntry.kart` references.

## Code Organization

Each Django app owns its models, views, URLs, templates, and tests.
- Cross-app imports only reference models (never views).
- Shared base templates, auth decorators, and navigation live in a `core` app.
- Each view function is small and focused; HTMX fragment endpoints render small partial templates.

## Testing Strategy

1. **Model tests** — constraints, validators, computed properties.
2. **Form tests** — booking validation (full slot, past slot, missing waiver), lap time validation.
3. **View tests** — auth/permission enforcement, correct HTMX partials, status codes.
4. **Integration tests** for critical flows:
   - Book → pay → check-in → allocate kart → lap entry → finalize → scoreboard.
   - Overbooking prevented under concurrency.
   - Kart cannot be double-allocated in same slot.
5. **Smoke test** — `manage.py check`, migrations apply clean, `collectstatic` in CI.

Browser/HTMX interaction tests (Playwright) deferred; manual QA suffices for MVP.

## Post-MVP Backlog

Roughly in order of expected value:
1. Online self-booking + payment gateway (Stripe/Razorpay).
2. Customer-facing driver portal (history, best laps).
3. Automated timing integration (CSV import → live decoder feed).
4. Gift vouchers and multi-session packages.
5. Championships & events with points aggregation.
6. Digital waiver signing (tablet signature capture).
7. Email/SMS notifications (confirmations, reminders, birthday offers).
8. Reporting dashboard (revenue, kart utilization, retention).
9. Multi-role staff (marshal / front-desk / manager).
10. Maintenance scheduler with service intervals.
11. Mobile / tablet kiosk mode for staff UI.
12. Driver-vs-driver challenges and social features.

## Open Questions

None outstanding. Admin can extend SlotTemplate config and kart fleet without code changes.
