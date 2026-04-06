# Kart Management System

A Django-based MVP for managing a single go-kart track: driver profiles, kart fleet, staff booking, session run with manual lap entry, and a public TV scoreboard.

## Features

- **Driver Management** — Search, create, and manage driver profiles with waiver tracking
- **Kart Fleet** — Track kart status (available/maintenance/retired) with HTMX toggle
- **Session Scheduling** — Slot templates generate concrete time slots
- **Staff Booking** — Book drivers into slots with payment tracking (cash/card)
- **Session Run** — Check-in, kart allocation, lap time entry, and session finalization
- **Live Scoreboard** — Public HTMX-polled leaderboard for TV display

## Tech Stack

- Python 3.12 + Django 5.x
- PostgreSQL (production) / SQLite (development)
- HTMX + Alpine.js + Tailwind CSS
- pytest-django + factory-boy

## Quick Start

### Prerequisites

- Python 3.12
- PostgreSQL 16 (or use SQLite for local dev)

### Setup

```bash
# Clone and enter directory
cd kart-management

# Create virtual environment
python -m venv .venv
source .venv/bin/activate  # Linux/Mac
# or: .venv\Scripts\activate  # Windows

# Install dependencies
pip install -e ".[dev]"

# Configure environment
cp .env.example .env
# Edit .env with your settings

# Create database (PostgreSQL)
createdb kartmgmt

# Run migrations
python manage.py migrate

# Create staff groups
python manage.py setup_groups

# Generate slots for the next 14 days
python manage.py generate_slots --days 14

# Create superuser
python manage.py createsuperuser

# Run server
python manage.py runserver
```

### Access URLs

- Staff Dashboard: http://localhost:8000/staff/
- Admin: http://localhost:8000/admin/
- Scoreboard (example): http://localhost:8000/scoreboard/1/

## Running Tests

```bash
pytest -v
```

## Project Structure

```
kartmgmt/          # Django project settings
accounts/          # User groups, login
 core/              # Shared templates, decorators, nav
drivers/           # Driver profiles
karts/             # Kart fleet
track_sessions/    # Slot templates and slots
bookings/          # Bookings with payment tracking
racing/            # Session run, lap times
scoreboard/        # Public leaderboard
tests/             # Integration tests
```

## License

MIT
