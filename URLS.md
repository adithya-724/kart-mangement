# Available URLs

## Public URLs (No Login Required)
| URL | Description |
|-----|-------------|
| `/` | Redirects to /staff/ |
| `/scoreboard/<slot_id>/` | Public live scoreboard for TV |

## Staff URLs (Login Required)
| URL | Description |
|-----|-------------|
| `/staff/` | Dashboard - today's slots |
| `/staff/drivers/` | List all drivers |
| `/staff/drivers/new/` | Create new driver |
| `/staff/drivers/<id>/` | View driver profile |
| `/staff/drivers/search/` | HTMX search endpoint |
| `/staff/karts/` | List all karts |
| `/staff/karts/<id>/toggle-maintenance/` | Toggle kart status |
| `/staff/bookings/slot/<slot_id>/book/` | Book driver into slot |
| `/staff/bookings/<id>/mark-paid/` | Mark booking as paid (HTMX) |
| `/staff/racing/slot/<slot_id>/run/` | Session run page |
| `/staff/racing/entry/<id>/checkin/` | Check-in driver (HTMX) |
| `/staff/racing/entry/<id>/assign-kart/` | Assign kart (HTMX) |
| `/staff/racing/entry/<id>/laps/` | Add lap times (HTMX) |
| `/staff/racing/slot/<slot_id>/finalize/` | Finalize session |

## Auth URLs
| URL | Description |
|-----|-------------|
| `/accounts/login/` | Login page |
| `/accounts/logout/` | Logout |

## Admin URLs
| URL | Description |
|-----|-------------|
| `/admin/` | Django Admin |
