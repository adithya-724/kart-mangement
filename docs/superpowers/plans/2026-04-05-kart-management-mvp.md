# Go-Kart Track Management MVP — Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build a Django-based MVP for single-track go-kart ops: driver profiles, kart fleet, staff booking, session run with manual lap entry, and a public TV scoreboard.

**Architecture:** Django 5.x monolith with multiple apps (accounts, core, drivers, karts, sessions, bookings, racing, scoreboard). Server-rendered templates with HTMX partials for dynamic updates. PostgreSQL database. No background workers or Redis in MVP.

**Tech Stack:** Python 3.12, Django 5.x, PostgreSQL, HTMX, Alpine.js, Tailwind CSS (via django-tailwind or CDN), pytest-django, factory-boy, ruff.

**Spec:** `docs/superpowers/specs/2026-04-05-kart-management-design.md`

---

## File Structure

```
kartmgmt/                         # Django project package
├── settings.py
├── urls.py
├── wsgi.py
└── asgi.py
accounts/                         # User groups, login
├── apps.py
├── views.py
├── urls.py
├── migrations/
└── management/commands/setup_groups.py
core/                             # Shared templates, decorators, nav
├── apps.py
├── decorators.py
├── views.py (dashboard)
├── urls.py
├── templates/core/
│   ├── base.html
│   ├── _nav.html
│   └── dashboard.html
└── static/core/
drivers/
├── models.py (Driver)
├── admin.py
├── forms.py
├── views.py
├── urls.py
├── templates/drivers/
└── tests/
karts/
├── models.py (Kart, MaintenanceLog)
├── admin.py
├── forms.py
├── views.py
├── urls.py
├── templates/karts/
└── tests/
sessions/                         # SlotTemplate, Slot
├── models.py
├── admin.py
├── management/commands/generate_slots.py
└── tests/
bookings/
├── models.py (Booking)
├── forms.py
├── views.py
├── urls.py
├── templates/bookings/
└── tests/
racing/                           # SessionEntry, LapTime, session run
├── models.py
├── forms.py
├── views.py
├── urls.py
├── templates/racing/
└── tests/
scoreboard/                       # Public read-only
├── views.py
├── urls.py
├── templates/scoreboard/
└── tests/
tests/                            # Cross-app integration tests
└── test_integration.py
manage.py
pyproject.toml
pytest.ini
.github/workflows/ci.yml
README.md
```

---

## Phase 0 — Project Bootstrap

### Task 0.1: Initialize Python project and dependencies

**Files:**
- Create: `pyproject.toml`
- Create: `.gitignore`
- Create: `README.md`

- [ ] **Step 1: Create `pyproject.toml`**

```toml
[project]
name = "kartmgmt"
version = "0.1.0"
requires-python = ">=3.12"
dependencies = [
    "django>=5.0,<5.2",
    "psycopg[binary]>=3.1",
    "django-htmx>=1.17",
    "whitenoise>=6.6",
    "python-decouple>=3.8",
]

[project.optional-dependencies]
dev = [
    "pytest>=8.0",
    "pytest-django>=4.8",
    "factory-boy>=3.3",
    "ruff>=0.4",
]

[tool.ruff]
line-length = 100
target-version = "py312"

[tool.ruff.lint]
select = ["E", "F", "I", "B", "DJ"]
```

- [ ] **Step 2: Create `.gitignore`**

```
__pycache__/
*.pyc
.venv/
venv/
.env
db.sqlite3
staticfiles/
media/
.pytest_cache/
.ruff_cache/
```

- [ ] **Step 3: Create virtual environment and install**

Run:
```bash
python -m venv .venv
source .venv/Scripts/activate  # Windows bash
pip install -e ".[dev]"
```
Expected: all packages install without error.

- [ ] **Step 4: Commit**

```bash
git add pyproject.toml .gitignore README.md
git commit -m "chore: bootstrap python project with django + dev deps"
```

---

### Task 0.2: Initialize Django project

**Files:**
- Create: `manage.py`, `kartmgmt/settings.py`, `kartmgmt/urls.py`, `kartmgmt/wsgi.py`, `kartmgmt/asgi.py`, `kartmgmt/__init__.py`
- Create: `.env.example`

- [ ] **Step 1: Start the Django project**

Run: `django-admin startproject kartmgmt .`
Expected: `manage.py` and `kartmgmt/` package created.

- [ ] **Step 2: Configure `kartmgmt/settings.py` for Postgres + env vars**

Replace `DATABASES`, `SECRET_KEY`, `DEBUG`, `ALLOWED_HOSTS` to read from env via `python-decouple`:

```python
from decouple import config, Csv

SECRET_KEY = config("DJANGO_SECRET_KEY")
DEBUG = config("DJANGO_DEBUG", default=False, cast=bool)
ALLOWED_HOSTS = config("DJANGO_ALLOWED_HOSTS", default="localhost,127.0.0.1", cast=Csv())

DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.postgresql",
        "NAME": config("DB_NAME"),
        "USER": config("DB_USER"),
        "PASSWORD": config("DB_PASSWORD"),
        "HOST": config("DB_HOST", default="localhost"),
        "PORT": config("DB_PORT", default="5432"),
    }
}
```

Add to `INSTALLED_APPS`: `"django_htmx"`.
Add to `MIDDLEWARE` (after `CommonMiddleware`): `"django_htmx.middleware.HtmxMiddleware"`.
Add WhiteNoise middleware right after `SecurityMiddleware`.
Set `STATIC_ROOT = BASE_DIR / "staticfiles"`.
Set `LOGIN_URL = "/staff/login/"` and `LOGIN_REDIRECT_URL = "/staff/"`.

- [ ] **Step 3: Create `.env.example`**

```
DJANGO_SECRET_KEY=change-me
DJANGO_DEBUG=true
DJANGO_ALLOWED_HOSTS=localhost,127.0.0.1
DB_NAME=kartmgmt
DB_USER=postgres
DB_PASSWORD=postgres
DB_HOST=localhost
DB_PORT=5432
```

- [ ] **Step 4: Create local `.env`** (not committed) and create the Postgres DB.

Run:
```bash
createdb kartmgmt   # or via pgAdmin
cp .env.example .env
# edit .env with real SECRET_KEY
```

- [ ] **Step 5: Verify Django runs**

Run: `python manage.py check`
Expected: `System check identified no issues (0 silenced).`

Run: `python manage.py migrate`
Expected: all built-in migrations apply.

- [ ] **Step 6: Commit**

```bash
git add manage.py kartmgmt/ .env.example
git commit -m "chore: init django project with postgres + htmx"
```

---

### Task 0.3: Configure pytest + first smoke test

**Files:**
- Create: `pytest.ini`
- Create: `tests/__init__.py`, `tests/test_smoke.py`

- [ ] **Step 1: Create `pytest.ini`**

```ini
[pytest]
DJANGO_SETTINGS_MODULE = kartmgmt.settings
python_files = tests.py test_*.py *_tests.py
addopts = -ra --tb=short
```

- [ ] **Step 2: Write smoke test**

```python
# tests/test_smoke.py
import pytest
from django.core.management import call_command

@pytest.mark.django_db
def test_migrations_apply_clean():
    call_command("migrate", verbosity=0)

def test_check_passes():
    call_command("check")
```

- [ ] **Step 3: Run the tests**

Run: `pytest tests/test_smoke.py -v`
Expected: 2 passed.

- [ ] **Step 4: Commit**

```bash
git add pytest.ini tests/
git commit -m "test: add pytest config and smoke tests"
```

---

## Phase 1 — Accounts & Core

### Task 1.1: Create accounts app with staff/admin groups

**Files:**
- Create: `accounts/` via `python manage.py startapp accounts`
- Create: `accounts/management/commands/setup_groups.py`
- Create: `accounts/tests/test_groups.py`

- [ ] **Step 1: Create the app and register in settings**

Run: `python manage.py startapp accounts`
Add `"accounts"` to `INSTALLED_APPS`.

- [ ] **Step 2: Write failing test for group creation**

```python
# accounts/tests/test_groups.py
import pytest
from django.contrib.auth.models import Group
from django.core.management import call_command

@pytest.mark.django_db
def test_setup_groups_creates_staff_and_admin():
    call_command("setup_groups")
    assert Group.objects.filter(name="staff").exists()
    assert Group.objects.filter(name="admin").exists()

@pytest.mark.django_db
def test_setup_groups_is_idempotent():
    call_command("setup_groups")
    call_command("setup_groups")
    assert Group.objects.filter(name="staff").count() == 1
```

- [ ] **Step 3: Run test to see it fail**

Run: `pytest accounts/tests/test_groups.py -v`
Expected: FAIL (`Unknown command: 'setup_groups'`).

- [ ] **Step 4: Implement the management command**

```python
# accounts/management/commands/setup_groups.py
from django.core.management.base import BaseCommand
from django.contrib.auth.models import Group

class Command(BaseCommand):
    help = "Create staff and admin groups (idempotent)."

    def handle(self, *args, **opts):
        for name in ("staff", "admin"):
            Group.objects.get_or_create(name=name)
        self.stdout.write(self.style.SUCCESS("Groups ensured."))
```

Also create empty `accounts/management/__init__.py` and `accounts/management/commands/__init__.py`.

- [ ] **Step 5: Run test to verify pass**

Run: `pytest accounts/tests/test_groups.py -v`
Expected: 2 passed.

- [ ] **Step 6: Commit**

```bash
git add accounts/
git commit -m "feat(accounts): add setup_groups command"
```

---

### Task 1.2: Staff login/logout views

**Files:**
- Create: `accounts/urls.py`, `accounts/views.py` (or use Django built-ins)
- Modify: `kartmgmt/urls.py`
- Create: `accounts/templates/registration/login.html`
- Create: `accounts/tests/test_auth.py`

- [ ] **Step 1: Write failing test**

```python
# accounts/tests/test_auth.py
import pytest
from django.urls import reverse
from django.contrib.auth.models import User, Group

@pytest.mark.django_db
def test_login_page_renders(client):
    response = client.get(reverse("login"))
    assert response.status_code == 200
    assert b"username" in response.content.lower() or b"Username" in response.content

@pytest.mark.django_db
def test_staff_user_can_login(client):
    user = User.objects.create_user("alice", password="pass12345")
    Group.objects.get_or_create(name="staff")[0].user_set.add(user)
    ok = client.login(username="alice", password="pass12345")
    assert ok
```

- [ ] **Step 2: Wire Django built-in auth URLs in `kartmgmt/urls.py`**

```python
from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    path("admin/", admin.site.urls),
    path("staff/", include("django.contrib.auth.urls")),  # provides /staff/login/, /staff/logout/, etc.
]
```

- [ ] **Step 3: Create minimal login template**

```html
<!-- accounts/templates/registration/login.html -->
{% extends "core/base.html" %}
{% block content %}
  <h1 class="text-2xl font-bold mb-4">Staff Login</h1>
  <form method="post" class="space-y-4 max-w-sm">
    {% csrf_token %}
    {{ form.as_p }}
    <button type="submit" class="px-4 py-2 bg-blue-600 text-white rounded">Log in</button>
  </form>
{% endblock %}
```

(Depends on Task 1.3 for `core/base.html` — run tests after both.)

- [ ] **Step 4: Run tests after Task 1.3 completes**

Run: `pytest accounts/tests/test_auth.py -v`
Expected: 2 passed.

- [ ] **Step 5: Commit**

```bash
git add accounts/ kartmgmt/urls.py
git commit -m "feat(accounts): wire login/logout views"
```

---

### Task 1.3: Core app — base template, nav, staff_required decorator

**Files:**
- Create: `core/` via `startapp core`
- Create: `core/templates/core/base.html`, `core/templates/core/_nav.html`
- Create: `core/decorators.py`
- Create: `core/tests/test_decorators.py`

- [ ] **Step 1: Create app, register in settings**

Run: `python manage.py startapp core`
Add `"core"` to `INSTALLED_APPS`.

- [ ] **Step 2: Write failing test for `staff_required` decorator**

```python
# core/tests/test_decorators.py
import pytest
from django.contrib.auth.models import User, Group
from django.http import HttpResponse
from django.test import RequestFactory
from core.decorators import staff_required

def make_view():
    @staff_required
    def view(request):
        return HttpResponse("ok")
    return view

@pytest.mark.django_db
def test_staff_required_redirects_anonymous():
    rf = RequestFactory()
    req = rf.get("/staff/")
    from django.contrib.auth.models import AnonymousUser
    req.user = AnonymousUser()
    resp = make_view()(req)
    assert resp.status_code == 302

@pytest.mark.django_db
def test_staff_required_allows_staff_group_member():
    user = User.objects.create_user("bob", password="x")
    Group.objects.get_or_create(name="staff")[0].user_set.add(user)
    rf = RequestFactory()
    req = rf.get("/staff/")
    req.user = user
    resp = make_view()(req)
    assert resp.status_code == 200

@pytest.mark.django_db
def test_staff_required_forbids_non_staff():
    user = User.objects.create_user("carol", password="x")
    rf = RequestFactory()
    req = rf.get("/staff/")
    req.user = user
    resp = make_view()(req)
    assert resp.status_code == 403
```

- [ ] **Step 3: Implement decorator**

```python
# core/decorators.py
from functools import wraps
from django.http import HttpResponseForbidden
from django.shortcuts import redirect
from django.conf import settings

def staff_required(view_func):
    @wraps(view_func)
    def wrapped(request, *args, **kwargs):
        user = request.user
        if not user.is_authenticated:
            return redirect(settings.LOGIN_URL)
        if user.is_superuser or user.groups.filter(name__in=["staff", "admin"]).exists():
            return view_func(request, *args, **kwargs)
        return HttpResponseForbidden("Staff access required.")
    return wrapped
```

- [ ] **Step 4: Run tests**

Run: `pytest core/tests/test_decorators.py -v`
Expected: 3 passed.

- [ ] **Step 5: Create `base.html` with Tailwind via CDN**

```html
<!-- core/templates/core/base.html -->
<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width,initial-scale=1">
  <title>{% block title %}Kart Management{% endblock %}</title>
  <script src="https://cdn.tailwindcss.com"></script>
  <script src="https://unpkg.com/htmx.org@1.9.12" defer></script>
  <script src="https://unpkg.com/alpinejs@3.13.5/dist/cdn.min.js" defer></script>
</head>
<body class="bg-gray-50 text-gray-900">
  {% if user.is_authenticated %}{% include "core/_nav.html" %}{% endif %}
  <main class="max-w-6xl mx-auto p-6">
    {% if messages %}
      <div class="mb-4 space-y-2">
        {% for message in messages %}
          <div class="p-3 rounded bg-blue-100 text-blue-900">{{ message }}</div>
        {% endfor %}
      </div>
    {% endif %}
    {% block content %}{% endblock %}
  </main>
</body>
</html>
```

- [ ] **Step 6: Create `_nav.html`**

```html
<!-- core/templates/core/_nav.html -->
<nav class="bg-white border-b">
  <div class="max-w-6xl mx-auto p-4 flex items-center gap-6">
    <a href="{% url 'core:dashboard' %}" class="font-bold">Kart MGMT</a>
    <a href="{% url 'drivers:list' %}">Drivers</a>
    <a href="{% url 'karts:list' %}">Karts</a>
    <span class="ml-auto text-sm">{{ user.username }}</span>
    <form method="post" action="{% url 'logout' %}">{% csrf_token %}<button class="text-sm underline">Logout</button></form>
  </div>
</nav>
```

- [ ] **Step 7: Commit**

```bash
git add core/
git commit -m "feat(core): add base template, nav, staff_required decorator"
```

---

### Task 1.4: Core dashboard view (placeholder)

**Files:**
- Create: `core/views.py`, `core/urls.py`, `core/templates/core/dashboard.html`
- Modify: `kartmgmt/urls.py`
- Create: `core/tests/test_views.py`

- [ ] **Step 1: Write failing test**

```python
# core/tests/test_views.py
import pytest
from django.urls import reverse
from django.contrib.auth.models import User, Group

@pytest.mark.django_db
def test_dashboard_requires_login(client):
    resp = client.get(reverse("core:dashboard"))
    assert resp.status_code == 302

@pytest.mark.django_db
def test_dashboard_ok_for_staff(client):
    user = User.objects.create_user("u", password="p")
    Group.objects.get_or_create(name="staff")[0].user_set.add(user)
    client.login(username="u", password="p")
    resp = client.get(reverse("core:dashboard"))
    assert resp.status_code == 200
```

- [ ] **Step 2: Implement view + urls**

```python
# core/views.py
from django.shortcuts import render
from .decorators import staff_required

@staff_required
def dashboard(request):
    return render(request, "core/dashboard.html", {"today_slots": []})
```

```python
# core/urls.py
from django.urls import path
from . import views
app_name = "core"
urlpatterns = [path("", views.dashboard, name="dashboard")]
```

Modify `kartmgmt/urls.py`:
```python
path("staff/", include("core.urls")),
```
(Keep `django.contrib.auth.urls` on a distinct prefix — switch to `path("accounts/", include("django.contrib.auth.urls"))` and update `LOGIN_URL` to `/accounts/login/`, **or** mount auth urls separately. Final wiring: `path("accounts/", include("django.contrib.auth.urls"))`.)

- [ ] **Step 3: Create placeholder template**

```html
<!-- core/templates/core/dashboard.html -->
{% extends "core/base.html" %}
{% block content %}
  <h1 class="text-2xl font-bold mb-4">Today</h1>
  <p class="text-gray-600">Slots will appear here once implemented.</p>
{% endblock %}
```

- [ ] **Step 4: Run tests**

Run: `pytest core/tests/ -v`
Expected: all passing.

- [ ] **Step 5: Commit**

```bash
git add core/ kartmgmt/urls.py
git commit -m "feat(core): add dashboard view with staff auth"
```

---

## Phase 2 — Drivers

### Task 2.1: Driver model

**Files:**
- Create: `drivers/` via `startapp drivers`
- Create: `drivers/models.py`
- Create: `drivers/tests/test_models.py`
- Create: `drivers/factories.py`

- [ ] **Step 1: Create app, register in settings**

Run: `python manage.py startapp drivers`
Add `"drivers"` to `INSTALLED_APPS`.

- [ ] **Step 2: Write failing model tests**

```python
# drivers/tests/test_models.py
import pytest
from django.db import IntegrityError
from drivers.models import Driver

@pytest.mark.django_db
def test_create_driver_with_required_fields():
    d = Driver.objects.create(name="Ada", phone="9876543210")
    assert d.pk is not None
    assert d.is_active is True
    assert d.waiver_signed is False

@pytest.mark.django_db
def test_phone_is_unique():
    Driver.objects.create(name="A", phone="111")
    with pytest.raises(IntegrityError):
        Driver.objects.create(name="B", phone="111")

@pytest.mark.django_db
def test_str_representation():
    d = Driver.objects.create(name="Ada", phone="999")
    assert "Ada" in str(d)
```

- [ ] **Step 3: Implement model**

```python
# drivers/models.py
from django.db import models

class Driver(models.Model):
    name = models.CharField(max_length=200)
    phone = models.CharField(max_length=20, unique=True, db_index=True)
    email = models.EmailField(blank=True)
    date_of_birth = models.DateField(null=True, blank=True)
    waiver_signed = models.BooleanField(default=False)
    waiver_signed_date = models.DateField(null=True, blank=True)
    waiver_version = models.CharField(max_length=20, blank=True)
    is_active = models.BooleanField(default=True)
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return f"{self.name} ({self.phone})"
```

- [ ] **Step 4: Make migrations and run tests**

Run:
```bash
python manage.py makemigrations drivers
pytest drivers/tests/ -v
```
Expected: 3 passed.

- [ ] **Step 5: Create factory**

```python
# drivers/factories.py
import factory
from drivers.models import Driver

class DriverFactory(factory.django.DjangoModelFactory):
    class Meta:
        model = Driver
    name = factory.Sequence(lambda n: f"Driver {n}")
    phone = factory.Sequence(lambda n: f"99000{n:05d}")
    waiver_signed = True
```

- [ ] **Step 6: Commit**

```bash
git add drivers/
git commit -m "feat(drivers): add Driver model + factory"
```

---

### Task 2.2: Driver search & list view

**Files:**
- Create: `drivers/views.py`, `drivers/urls.py`, `drivers/templates/drivers/list.html`, `drivers/templates/drivers/_search_results.html`
- Modify: `kartmgmt/urls.py`
- Create: `drivers/tests/test_views.py`

- [ ] **Step 1: Write failing test**

```python
# drivers/tests/test_views.py
import pytest
from django.urls import reverse
from django.contrib.auth.models import User, Group
from drivers.factories import DriverFactory

@pytest.fixture
def staff_client(client, db):
    u = User.objects.create_user("s", password="p")
    Group.objects.get_or_create(name="staff")[0].user_set.add(u)
    client.login(username="s", password="p")
    return client

@pytest.mark.django_db
def test_driver_list_requires_login(client):
    assert client.get(reverse("drivers:list")).status_code == 302

@pytest.mark.django_db
def test_driver_list_renders(staff_client):
    DriverFactory(name="Alpha", phone="111")
    resp = staff_client.get(reverse("drivers:list"))
    assert resp.status_code == 200
    assert b"Alpha" in resp.content

@pytest.mark.django_db
def test_driver_search_by_phone_returns_partial(staff_client):
    DriverFactory(name="Alpha", phone="9876543210")
    DriverFactory(name="Beta", phone="1234567890")
    resp = staff_client.get(reverse("drivers:search") + "?q=9876", HTTP_HX_REQUEST="true")
    assert resp.status_code == 200
    assert b"Alpha" in resp.content
    assert b"Beta" not in resp.content
```

- [ ] **Step 2: Implement views**

```python
# drivers/views.py
from django.shortcuts import render
from django.db.models import Q
from core.decorators import staff_required
from .models import Driver

@staff_required
def driver_list(request):
    q = request.GET.get("q", "").strip()
    drivers = Driver.objects.filter(is_active=True)
    if q:
        drivers = drivers.filter(Q(name__icontains=q) | Q(phone__icontains=q))
    return render(request, "drivers/list.html", {"drivers": drivers[:50], "q": q})

@staff_required
def driver_search(request):
    q = request.GET.get("q", "").strip()
    drivers = Driver.objects.filter(is_active=True)
    if q:
        drivers = drivers.filter(Q(name__icontains=q) | Q(phone__icontains=q))
    return render(request, "drivers/_search_results.html", {"drivers": drivers[:20]})
```

```python
# drivers/urls.py
from django.urls import path
from . import views
app_name = "drivers"
urlpatterns = [
    path("", views.driver_list, name="list"),
    path("search/", views.driver_search, name="search"),
]
```

Modify `kartmgmt/urls.py`: add `path("staff/drivers/", include("drivers.urls"))`.

> **Note:** If you moved auth urls under `/accounts/` in Task 1.4, update `LOGIN_URL = "/accounts/login/"` in `kartmgmt/settings.py` now.

- [ ] **Step 3: Create templates**

```html
<!-- drivers/templates/drivers/list.html -->
{% extends "core/base.html" %}
{% block content %}
<h1 class="text-2xl font-bold mb-4">Drivers</h1>
<input type="search" name="q" value="{{ q }}"
  placeholder="Search name or phone"
  hx-get="{% url 'drivers:search' %}" hx-trigger="keyup changed delay:200ms"
  hx-target="#results" class="border p-2 rounded w-full max-w-md mb-4">
<div id="results">{% include "drivers/_search_results.html" %}</div>
{% endblock %}
```

```html
<!-- drivers/templates/drivers/_search_results.html -->
<table class="min-w-full bg-white">
  <thead><tr class="text-left"><th class="p-2">Name</th><th class="p-2">Phone</th><th class="p-2">Waiver</th></tr></thead>
  <tbody>
  {% for d in drivers %}
    <tr class="border-t"><td class="p-2">{{ d.name }}</td><td class="p-2">{{ d.phone }}</td><td class="p-2">{% if d.waiver_signed %}✓{% else %}—{% endif %}</td></tr>
  {% empty %}
    <tr><td colspan="3" class="p-2 text-gray-500">No drivers.</td></tr>
  {% endfor %}
  </tbody>
</table>
```

- [ ] **Step 4: Run tests**

Run: `pytest drivers/tests/ -v`
Expected: 3 passed.

- [ ] **Step 5: Commit**

```bash
git add drivers/ kartmgmt/urls.py
git commit -m "feat(drivers): add list + HTMX live search"
```

---

### Task 2.3: Driver create & profile view

**Files:**
- Create: `drivers/forms.py`
- Modify: `drivers/views.py`, `drivers/urls.py`
- Create: `drivers/templates/drivers/create.html`, `drivers/templates/drivers/profile.html`
- Modify: `drivers/tests/test_views.py`

- [ ] **Step 1: Write failing tests**

```python
@pytest.mark.django_db
def test_create_driver_valid(staff_client):
    resp = staff_client.post(reverse("drivers:create"), {
        "name": "New", "phone": "5551234567", "waiver_signed": "on",
    })
    assert resp.status_code == 302
    from drivers.models import Driver
    assert Driver.objects.filter(phone="5551234567").exists()

@pytest.mark.django_db
def test_create_driver_duplicate_phone_rejected(staff_client):
    DriverFactory(phone="5551234567")
    resp = staff_client.post(reverse("drivers:create"), {
        "name": "Dup", "phone": "5551234567",
    })
    assert resp.status_code == 200  # re-renders form with errors
    assert b"already exists" in resp.content.lower() or b"unique" in resp.content.lower() or b"error" in resp.content.lower()

@pytest.mark.django_db
def test_profile_page_renders(staff_client):
    d = DriverFactory(name="Zed")
    resp = staff_client.get(reverse("drivers:profile", args=[d.pk]))
    assert resp.status_code == 200
    assert b"Zed" in resp.content
```

- [ ] **Step 2: Implement form and views**

```python
# drivers/forms.py
from django import forms
from .models import Driver

class DriverForm(forms.ModelForm):
    class Meta:
        model = Driver
        fields = ["name", "phone", "email", "date_of_birth",
                  "waiver_signed", "waiver_signed_date", "waiver_version", "notes"]
```

Add to `drivers/views.py`:
```python
from django.shortcuts import get_object_or_404, redirect
from .forms import DriverForm

@staff_required
def driver_create(request):
    form = DriverForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        driver = form.save()
        return redirect("drivers:profile", pk=driver.pk)
    return render(request, "drivers/create.html", {"form": form})

@staff_required
def driver_profile(request, pk):
    driver = get_object_or_404(Driver, pk=pk)
    return render(request, "drivers/profile.html", {"driver": driver})
```

Update `drivers/urls.py`:
```python
path("new/", views.driver_create, name="create"),
path("<int:pk>/", views.driver_profile, name="profile"),
```

- [ ] **Step 3: Create templates**

```html
<!-- drivers/templates/drivers/create.html -->
{% extends "core/base.html" %}
{% block content %}
<h1 class="text-2xl font-bold mb-4">New Driver</h1>
<form method="post" class="space-y-3 max-w-md">
  {% csrf_token %}
  {{ form.as_p }}
  <button class="px-4 py-2 bg-blue-600 text-white rounded">Save</button>
</form>
{% endblock %}
```

```html
<!-- drivers/templates/drivers/profile.html -->
{% extends "core/base.html" %}
{% block content %}
<h1 class="text-2xl font-bold mb-2">{{ driver.name }}</h1>
<div class="text-gray-600 mb-4">{{ driver.phone }} · {{ driver.email }}</div>
<div class="grid grid-cols-3 gap-4 max-w-xl">
  <div><div class="text-xs text-gray-500">Waiver</div><div>{% if driver.waiver_signed %}Signed {{ driver.waiver_signed_date }}{% else %}NOT SIGNED{% endif %}</div></div>
  <div><div class="text-xs text-gray-500">DOB</div><div>{{ driver.date_of_birth|default:"—" }}</div></div>
</div>
<h2 class="text-lg font-semibold mt-6 mb-2">Notes</h2>
<p class="whitespace-pre-wrap">{{ driver.notes }}</p>
{% endblock %}
```

- [ ] **Step 4: Run tests**

Run: `pytest drivers/tests/ -v`
Expected: all passing.

- [ ] **Step 5: Commit**

```bash
git add drivers/
git commit -m "feat(drivers): add create + profile views"
```

---

### Task 2.4: Driver admin registration

**Files:** `drivers/admin.py`

- [ ] **Step 1: Register in Django admin**

```python
# drivers/admin.py
from django.contrib import admin
from .models import Driver

@admin.register(Driver)
class DriverAdmin(admin.ModelAdmin):
    list_display = ("name", "phone", "waiver_signed", "is_active", "created_at")
    search_fields = ("name", "phone")
    list_filter = ("waiver_signed", "is_active")
```

- [ ] **Step 2: Verify via `manage.py check` and commit**

```bash
python manage.py check
git add drivers/admin.py
git commit -m "feat(drivers): register admin"
```

---

## Phase 3 — Karts

### Task 3.1: Kart model + MaintenanceLog

**Files:**
- Create: `karts/` via `startapp karts`
- Create: `karts/models.py`, `karts/factories.py`, `karts/tests/test_models.py`

- [ ] **Step 1: startapp + settings**

Run: `python manage.py startapp karts`. Add `"karts"` to `INSTALLED_APPS`.

- [ ] **Step 2: Write failing tests**

```python
# karts/tests/test_models.py
import pytest
from django.db import IntegrityError
from karts.models import Kart

@pytest.mark.django_db
def test_kart_defaults():
    k = Kart.objects.create(number=1)
    assert k.status == Kart.Status.AVAILABLE

@pytest.mark.django_db
def test_kart_number_unique():
    Kart.objects.create(number=1)
    with pytest.raises(IntegrityError):
        Kart.objects.create(number=1)

@pytest.mark.django_db
def test_kart_str():
    k = Kart.objects.create(number=7)
    assert "7" in str(k)
```

- [ ] **Step 3: Implement models**

```python
# karts/models.py
from django.db import models
from django.conf import settings

class Kart(models.Model):
    class Status(models.TextChoices):
        AVAILABLE = "available", "Available"
        MAINTENANCE = "maintenance", "Maintenance"
        RETIRED = "retired", "Retired"

    number = models.PositiveIntegerField(unique=True)
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.AVAILABLE)
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["number"]

    def __str__(self):
        return f"Kart #{self.number}"


class MaintenanceLog(models.Model):
    kart = models.ForeignKey(Kart, on_delete=models.CASCADE, related_name="maintenance_logs")
    date = models.DateField()
    description = models.TextField()
    staff_user = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.SET_NULL)
    created_at = models.DateTimeField(auto_now_add=True)
```

- [ ] **Step 4: Factory**

```python
# karts/factories.py
import factory
from karts.models import Kart

class KartFactory(factory.django.DjangoModelFactory):
    class Meta:
        model = Kart
    number = factory.Sequence(lambda n: n + 1)
```

- [ ] **Step 5: Migrate and run tests**

```bash
python manage.py makemigrations karts
pytest karts/tests/ -v
```
Expected: 3 passed.

- [ ] **Step 6: Commit**

```bash
git add karts/
git commit -m "feat(karts): add Kart and MaintenanceLog models"
```

---

### Task 3.2: Kart list view with status toggle (HTMX)

**Files:**
- Create: `karts/views.py`, `karts/urls.py`, `karts/admin.py`
- Create: `karts/templates/karts/list.html`, `karts/templates/karts/_row.html`
- Modify: `kartmgmt/urls.py`
- Create: `karts/tests/test_views.py`

- [ ] **Step 1: Write failing tests**

```python
# karts/tests/test_views.py
import pytest
from django.urls import reverse
from django.contrib.auth.models import User, Group
from karts.factories import KartFactory
from karts.models import Kart

@pytest.fixture
def staff_client(client, db):
    u = User.objects.create_user("s", password="p")
    Group.objects.get_or_create(name="staff")[0].user_set.add(u)
    client.login(username="s", password="p")
    return client

@pytest.mark.django_db
def test_kart_list_renders(staff_client):
    KartFactory(number=5)
    resp = staff_client.get(reverse("karts:list"))
    assert resp.status_code == 200
    assert b"Kart #5" in resp.content

@pytest.mark.django_db
def test_toggle_maintenance_changes_status(staff_client):
    k = KartFactory(number=3)  # starts AVAILABLE
    resp = staff_client.post(reverse("karts:toggle_maintenance", args=[k.pk]), HTTP_HX_REQUEST="true")
    assert resp.status_code == 200
    k.refresh_from_db()
    assert k.status == Kart.Status.MAINTENANCE
    # toggle back
    staff_client.post(reverse("karts:toggle_maintenance", args=[k.pk]), HTTP_HX_REQUEST="true")
    k.refresh_from_db()
    assert k.status == Kart.Status.AVAILABLE
```

- [ ] **Step 2: Implement views/urls/admin**

```python
# karts/views.py
from django.shortcuts import get_object_or_404, render
from django.views.decorators.http import require_POST
from core.decorators import staff_required
from .models import Kart

@staff_required
def kart_list(request):
    return render(request, "karts/list.html", {"karts": Kart.objects.all()})

@staff_required
@require_POST
def toggle_maintenance(request, pk):
    k = get_object_or_404(Kart, pk=pk)
    if k.status == Kart.Status.MAINTENANCE:
        k.status = Kart.Status.AVAILABLE
    elif k.status == Kart.Status.AVAILABLE:
        k.status = Kart.Status.MAINTENANCE
    # RETIRED karts are not togglable
    k.save()
    return render(request, "karts/_row.html", {"k": k})
```

```python
# karts/urls.py
from django.urls import path
from . import views
app_name = "karts"
urlpatterns = [
    path("", views.kart_list, name="list"),
    path("<int:pk>/toggle-maintenance/", views.toggle_maintenance, name="toggle_maintenance"),
]
```

```python
# karts/admin.py
from django.contrib import admin
from .models import Kart, MaintenanceLog

@admin.register(Kart)
class KartAdmin(admin.ModelAdmin):
    list_display = ("number", "status", "created_at")
    list_filter = ("status",)

admin.site.register(MaintenanceLog)
```

Modify `kartmgmt/urls.py`: `path("staff/karts/", include("karts.urls"))`.

- [ ] **Step 3: Create templates**

```html
<!-- karts/templates/karts/list.html -->
{% extends "core/base.html" %}
{% block content %}
<h1 class="text-2xl font-bold mb-4">Karts</h1>
<table class="min-w-full bg-white">
  <thead><tr class="text-left"><th class="p-2">#</th><th class="p-2">Status</th><th class="p-2">Actions</th></tr></thead>
  <tbody>
    {% for k in karts %}{% include "karts/_row.html" %}{% endfor %}
  </tbody>
</table>
{% endblock %}
```

```html
<!-- karts/templates/karts/_row.html -->
<tr id="kart-{{ k.pk }}" class="border-t">
  <td class="p-2">{{ k.number }}</td>
  <td class="p-2">
    <span class="px-2 py-1 rounded text-xs
      {% if k.status == 'available' %}bg-green-100 text-green-800
      {% elif k.status == 'maintenance' %}bg-yellow-100 text-yellow-800
      {% else %}bg-gray-200 text-gray-700{% endif %}">{{ k.get_status_display }}</span>
  </td>
  <td class="p-2">
    {% if k.status != 'retired' %}
    <button
      hx-post="{% url 'karts:toggle_maintenance' k.pk %}"
      hx-target="#kart-{{ k.pk }}" hx-swap="outerHTML"
      hx-headers='{"X-CSRFToken": "{{ csrf_token }}"}'
      class="text-sm underline">
      {% if k.status == 'available' %}Mark maintenance{% else %}Mark available{% endif %}
    </button>
    {% endif %}
  </td>
</tr>
```

- [ ] **Step 4: Run tests**

Run: `pytest karts/tests/ -v`
Expected: 2 passed.

- [ ] **Step 5: Commit**

```bash
git add karts/ kartmgmt/urls.py
git commit -m "feat(karts): add list + HTMX maintenance toggle"
```

---

## Phase 4 — Sessions (SlotTemplate + Slot)

### Task 4.1: SlotTemplate and Slot models

**Files:**
- Create: `sessions/` via `startapp sessions` (rename app label if conflict — use app_label `"track_sessions"` but keep package name `sessions`, **or** name the package `track_sessions`)

> **Note:** Django has an internal `django.contrib.sessions`. Name our package `track_sessions` to avoid ambiguity.

Replace every occurrence of `sessions` app with `track_sessions` below.

- Create: `track_sessions/models.py`, `track_sessions/factories.py`, `track_sessions/tests/test_models.py`

- [ ] **Step 1: Create app**

Run: `python manage.py startapp track_sessions`. Add `"track_sessions"` to `INSTALLED_APPS`.

- [ ] **Step 2: Write failing tests**

```python
# track_sessions/tests/test_models.py
import pytest
from datetime import date, time
from django.db import IntegrityError
from track_sessions.models import SlotTemplate, Slot

@pytest.mark.django_db
def test_create_template():
    t = SlotTemplate.objects.create(
        name="Weekday", start_time=time(10,0), end_time=time(22,0),
        interval_minutes=15, duration_minutes=8, capacity=10,
        price=500, days_of_week=[0,1,2,3,4], active=True,
    )
    assert t.pk is not None

@pytest.mark.django_db
def test_slot_unique_date_start_time():
    Slot.objects.create(date=date(2026,4,5), start_time=time(10,0),
                        duration_minutes=8, capacity=10, price=500)
    with pytest.raises(IntegrityError):
        Slot.objects.create(date=date(2026,4,5), start_time=time(10,0),
                            duration_minutes=8, capacity=10, price=500)

@pytest.mark.django_db
def test_slot_default_status_scheduled():
    s = Slot.objects.create(date=date(2026,4,5), start_time=time(11,0),
                            duration_minutes=8, capacity=10, price=500)
    assert s.status == Slot.Status.SCHEDULED
```

- [ ] **Step 3: Implement models**

```python
# track_sessions/models.py
from django.db import models
from django.contrib.postgres.fields import ArrayField

class SlotTemplate(models.Model):
    name = models.CharField(max_length=100)
    start_time = models.TimeField()
    end_time = models.TimeField()
    interval_minutes = models.PositiveIntegerField()
    duration_minutes = models.PositiveIntegerField()
    capacity = models.PositiveIntegerField()
    price = models.DecimalField(max_digits=8, decimal_places=2)
    days_of_week = ArrayField(models.IntegerField(), default=list, help_text="0=Mon..6=Sun")
    active = models.BooleanField(default=True)

    def __str__(self):
        return self.name


class Slot(models.Model):
    class Status(models.TextChoices):
        SCHEDULED = "scheduled", "Scheduled"
        RUNNING = "running", "Running"
        FINALIZED = "finalized", "Finalized"
        CANCELLED = "cancelled", "Cancelled"

    date = models.DateField(db_index=True)
    start_time = models.TimeField()
    duration_minutes = models.PositiveIntegerField()
    capacity = models.PositiveIntegerField()
    price = models.DecimalField(max_digits=8, decimal_places=2)
    template = models.ForeignKey(SlotTemplate, null=True, blank=True, on_delete=models.SET_NULL)
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.SCHEDULED)

    class Meta:
        unique_together = [("date", "start_time")]
        ordering = ["date", "start_time"]

    def __str__(self):
        return f"{self.date} {self.start_time}"
```

- [ ] **Step 4: Factories**

```python
# track_sessions/factories.py
import factory
from datetime import date, time
from track_sessions.models import Slot, SlotTemplate

class SlotFactory(factory.django.DjangoModelFactory):
    class Meta:
        model = Slot
    date = factory.LazyFunction(date.today)
    start_time = time(10, 0)
    duration_minutes = 8
    capacity = 10
    price = 500
```

- [ ] **Step 5: Migrate + run tests**

```bash
python manage.py makemigrations track_sessions
pytest track_sessions/tests/ -v
```
Expected: 3 passed.

- [ ] **Step 6: Commit**

```bash
git add track_sessions/ kartmgmt/settings.py
git commit -m "feat(sessions): add SlotTemplate + Slot models"
```

---

### Task 4.2: `generate_slots` management command

**Files:**
- Create: `track_sessions/management/commands/generate_slots.py`
- Create: `track_sessions/tests/test_generate_slots.py`

- [ ] **Step 1: Write failing test**

```python
# track_sessions/tests/test_generate_slots.py
import pytest
from datetime import date, time, timedelta
from django.core.management import call_command
from track_sessions.models import SlotTemplate, Slot

@pytest.mark.django_db
def test_generate_slots_for_matching_day():
    t = SlotTemplate.objects.create(
        name="All days", start_time=time(10,0), end_time=time(11,0),
        interval_minutes=15, duration_minutes=8, capacity=10, price=500,
        days_of_week=[0,1,2,3,4,5,6], active=True,
    )
    start = date.today()
    call_command("generate_slots", "--days", "1")
    # Should create slots at 10:00, 10:15, 10:30, 10:45 (end_time exclusive)
    slots = Slot.objects.filter(date=start).order_by("start_time")
    assert slots.count() == 4
    assert slots[0].start_time == time(10,0)

@pytest.mark.django_db
def test_generate_slots_skips_inactive_templates():
    SlotTemplate.objects.create(
        name="Off", start_time=time(10,0), end_time=time(11,0),
        interval_minutes=30, duration_minutes=8, capacity=10, price=500,
        days_of_week=[0,1,2,3,4,5,6], active=False,
    )
    call_command("generate_slots", "--days", "1")
    assert Slot.objects.count() == 0

@pytest.mark.django_db
def test_generate_slots_idempotent():
    SlotTemplate.objects.create(
        name="x", start_time=time(10,0), end_time=time(10,30),
        interval_minutes=15, duration_minutes=8, capacity=10, price=500,
        days_of_week=[0,1,2,3,4,5,6], active=True,
    )
    call_command("generate_slots", "--days", "1")
    call_command("generate_slots", "--days", "1")
    assert Slot.objects.count() == 2  # 10:00 and 10:15
```

- [ ] **Step 2: Implement command**

```python
# track_sessions/management/commands/generate_slots.py
from datetime import date, datetime, timedelta, time
from django.core.management.base import BaseCommand
from track_sessions.models import SlotTemplate, Slot

class Command(BaseCommand):
    help = "Generate concrete Slot rows from active SlotTemplates (idempotent)."

    def add_arguments(self, parser):
        parser.add_argument("--days", type=int, default=14)

    def handle(self, *args, days, **opts):
        today = date.today()
        templates = SlotTemplate.objects.filter(active=True)
        created = 0
        for offset in range(days):
            d = today + timedelta(days=offset)
            weekday = d.weekday()
            for t in templates:
                if weekday not in t.days_of_week:
                    continue
                cursor = datetime.combine(d, t.start_time)
                end = datetime.combine(d, t.end_time)
                while cursor < end:
                    _, was_created = Slot.objects.get_or_create(
                        date=d, start_time=cursor.time(),
                        defaults=dict(
                            duration_minutes=t.duration_minutes,
                            capacity=t.capacity, price=t.price, template=t,
                        ),
                    )
                    if was_created:
                        created += 1
                    cursor += timedelta(minutes=t.interval_minutes)
        self.stdout.write(self.style.SUCCESS(f"Created {created} slots."))
```

- [ ] **Step 3: Run tests**

Run: `pytest track_sessions/tests/test_generate_slots.py -v`
Expected: 3 passed.

- [ ] **Step 4: Register admin**

```python
# track_sessions/admin.py
from django.contrib import admin
from .models import SlotTemplate, Slot

@admin.register(SlotTemplate)
class SlotTemplateAdmin(admin.ModelAdmin):
    list_display = ("name", "start_time", "end_time", "capacity", "active")

@admin.register(Slot)
class SlotAdmin(admin.ModelAdmin):
    list_display = ("date", "start_time", "status", "capacity")
    list_filter = ("status", "date")
```

- [ ] **Step 5: Commit**

```bash
git add track_sessions/
git commit -m "feat(sessions): add generate_slots command + admin"
```

---

### Task 4.3: Today dashboard shows today's slots

**Files:**
- Modify: `core/views.py`, `core/templates/core/dashboard.html`
- Modify: `core/tests/test_views.py`

- [ ] **Step 1: Add failing test**

```python
@pytest.mark.django_db
def test_dashboard_shows_today_slots(staff_client):
    from track_sessions.factories import SlotFactory
    SlotFactory(date=date.today())
    resp = staff_client.get(reverse("core:dashboard"))
    assert b"10:00" in resp.content
```

(Add `staff_client` fixture to `core/tests/test_views.py` or import from shared fixtures.)

- [ ] **Step 2: Update view + template**

```python
# core/views.py
from datetime import date
from track_sessions.models import Slot

@staff_required
def dashboard(request):
    slots = Slot.objects.filter(date=date.today()).order_by("start_time")
    return render(request, "core/dashboard.html", {"today_slots": slots})
```

```html
<!-- core/templates/core/dashboard.html -->
{% extends "core/base.html" %}
{% block content %}
<h1 class="text-2xl font-bold mb-4">Today — {{ today_slots.0.date|default:"" }}</h1>
<div class="grid grid-cols-4 gap-3">
  {% for s in today_slots %}
    <a href="#" class="block p-3 border rounded bg-white hover:shadow">
      <div class="font-mono text-lg">{{ s.start_time|time:"H:i" }}</div>
      <div class="text-xs text-gray-500">{{ s.duration_minutes }} min · cap {{ s.capacity }}</div>
      <div class="text-xs mt-1 uppercase">{{ s.get_status_display }}</div>
    </a>
  {% empty %}
    <p class="text-gray-500">No slots for today. Run <code>generate_slots</code>.</p>
  {% endfor %}
</div>
{% endblock %}
```

- [ ] **Step 3: Run tests**

Run: `pytest core/tests/ -v`
Expected: passing.

- [ ] **Step 4: Commit**

```bash
git add core/
git commit -m "feat(core): show today's slots on dashboard"
```

---

## Phase 5 — Bookings

### Task 5.1: Booking model

**Files:**
- Create: `bookings/` via `startapp bookings`
- Create: `bookings/models.py`, `bookings/factories.py`, `bookings/tests/test_models.py`

- [ ] **Step 1: startapp + settings**

Run: `python manage.py startapp bookings`. Add `"bookings"` to `INSTALLED_APPS`.

- [ ] **Step 2: Write failing tests**

```python
# bookings/tests/test_models.py
import pytest
from django.db import IntegrityError
from drivers.factories import DriverFactory
from track_sessions.factories import SlotFactory
from bookings.models import Booking

@pytest.mark.django_db
def test_create_booking():
    b = Booking.objects.create(driver=DriverFactory(), slot=SlotFactory(), amount=500)
    assert b.payment_status == Booking.PaymentStatus.UNPAID

@pytest.mark.django_db
def test_unique_driver_slot():
    d, s = DriverFactory(), SlotFactory()
    Booking.objects.create(driver=d, slot=s, amount=500)
    with pytest.raises(IntegrityError):
        Booking.objects.create(driver=d, slot=s, amount=500)
```

- [ ] **Step 3: Implement model**

```python
# bookings/models.py
from django.db import models
from django.conf import settings

class Booking(models.Model):
    class PaymentStatus(models.TextChoices):
        UNPAID = "unpaid", "Unpaid"
        PAID = "paid", "Paid"
        REFUNDED = "refunded", "Refunded"

    class PaymentMethod(models.TextChoices):
        CASH = "cash", "Cash"
        CARD = "card", "Card"
        OTHER = "other", "Other"

    driver = models.ForeignKey("drivers.Driver", on_delete=models.PROTECT, related_name="bookings")
    slot = models.ForeignKey("track_sessions.Slot", on_delete=models.PROTECT, related_name="bookings")
    amount = models.DecimalField(max_digits=8, decimal_places=2)
    payment_status = models.CharField(max_length=20, choices=PaymentStatus.choices, default=PaymentStatus.UNPAID)
    payment_method = models.CharField(max_length=20, choices=PaymentMethod.choices, blank=True)
    paid_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, on_delete=models.SET_NULL)

    class Meta:
        unique_together = [("driver", "slot")]
```

- [ ] **Step 4: Factory**

```python
# bookings/factories.py
import factory
from bookings.models import Booking
from drivers.factories import DriverFactory
from track_sessions.factories import SlotFactory

class BookingFactory(factory.django.DjangoModelFactory):
    class Meta:
        model = Booking
    driver = factory.SubFactory(DriverFactory)
    slot = factory.SubFactory(SlotFactory)
    amount = 500
```

- [ ] **Step 5: Migrate + run tests**

```bash
python manage.py makemigrations bookings
pytest bookings/tests/ -v
```
Expected: 2 passed.

- [ ] **Step 6: Commit**

```bash
git add bookings/
git commit -m "feat(bookings): add Booking model"
```

---

### Task 5.2: Booking form with capacity/past/waiver validation

**Files:**
- Create: `bookings/forms.py`
- Modify: `bookings/tests/test_models.py` (or create `test_forms.py`)

- [ ] **Step 1: Write failing tests**

```python
# bookings/tests/test_forms.py
import pytest
from datetime import date, timedelta
from drivers.factories import DriverFactory
from track_sessions.factories import SlotFactory
from bookings.factories import BookingFactory
from bookings.forms import BookingForm

@pytest.mark.django_db
def test_form_rejects_full_slot():
    slot = SlotFactory(capacity=1)
    BookingFactory(slot=slot)
    form = BookingForm({"driver": DriverFactory().pk, "amount": "500"}, slot=slot)
    assert not form.is_valid()
    assert "capacity" in str(form.errors).lower() or "full" in str(form.errors).lower()

@pytest.mark.django_db
def test_form_rejects_past_slot():
    past_slot = SlotFactory(date=date.today() - timedelta(days=1))
    form = BookingForm({"driver": DriverFactory().pk, "amount": "500"}, slot=past_slot)
    assert not form.is_valid()
    assert "past" in str(form.errors).lower()

@pytest.mark.django_db
def test_form_warns_on_missing_waiver_without_override():
    slot = SlotFactory()
    driver = DriverFactory(waiver_signed=False)
    form = BookingForm({"driver": driver.pk, "amount": "500"}, slot=slot)
    assert not form.is_valid()
    assert "waiver" in str(form.errors).lower()

@pytest.mark.django_db
def test_form_allows_missing_waiver_with_override():
    slot = SlotFactory()
    driver = DriverFactory(waiver_signed=False)
    form = BookingForm({"driver": driver.pk, "amount": "500", "waiver_override": "on"}, slot=slot)
    assert form.is_valid(), form.errors
```

- [ ] **Step 2: Implement form**

```python
# bookings/forms.py
from datetime import date
from django import forms
from .models import Booking

class BookingForm(forms.ModelForm):
    waiver_override = forms.BooleanField(required=False)

    class Meta:
        model = Booking
        fields = ["driver", "amount"]

    def __init__(self, *args, slot=None, **kwargs):
        super().__init__(*args, **kwargs)
        self.slot = slot

    def clean(self):
        cleaned = super().clean()
        if self.slot is None:
            raise forms.ValidationError("Slot is required.")
        if self.slot.date < date.today():
            raise forms.ValidationError("Cannot book past slots.")
        if self.slot.bookings.count() >= self.slot.capacity:
            raise forms.ValidationError("Slot at capacity (full).")
        driver = cleaned.get("driver")
        if driver and not driver.waiver_signed and not cleaned.get("waiver_override"):
            raise forms.ValidationError("Driver has no valid waiver; check override to proceed.")
        return cleaned

    def save(self, commit=True):
        self.instance.slot = self.slot
        return super().save(commit)
```

- [ ] **Step 3: Run tests**

Run: `pytest bookings/tests/test_forms.py -v`
Expected: 4 passed.

- [ ] **Step 4: Commit**

```bash
git add bookings/
git commit -m "feat(bookings): add BookingForm with full/past/waiver validation"
```

---

### Task 5.3: Book-into-slot view + mark paid HTMX endpoint

**Files:**
- Create: `bookings/views.py`, `bookings/urls.py`
- Create: `bookings/templates/bookings/book.html`, `bookings/templates/bookings/_row.html`
- Modify: `kartmgmt/urls.py`
- Create: `bookings/tests/test_views.py`

- [ ] **Step 1: Write failing tests**

```python
# bookings/tests/test_views.py
import pytest
from django.urls import reverse
from django.contrib.auth.models import User, Group
from drivers.factories import DriverFactory
from track_sessions.factories import SlotFactory
from bookings.factories import BookingFactory
from bookings.models import Booking

@pytest.fixture
def staff_client(client, db):
    u = User.objects.create_user("s", password="p")
    Group.objects.get_or_create(name="staff")[0].user_set.add(u)
    client.login(username="s", password="p")
    return client

@pytest.mark.django_db
def test_create_booking_post(staff_client):
    slot = SlotFactory()
    driver = DriverFactory(waiver_signed=True)
    resp = staff_client.post(reverse("bookings:book", args=[slot.pk]),
                             {"driver": driver.pk, "amount": "500"})
    assert resp.status_code == 302
    assert Booking.objects.filter(driver=driver, slot=slot).exists()

@pytest.mark.django_db
def test_mark_paid_htmx(staff_client):
    b = BookingFactory()
    resp = staff_client.post(reverse("bookings:mark_paid", args=[b.pk]),
                             {"amount": "500", "method": "cash"},
                             HTTP_HX_REQUEST="true")
    assert resp.status_code == 200
    b.refresh_from_db()
    assert b.payment_status == Booking.PaymentStatus.PAID
    assert b.payment_method == Booking.PaymentMethod.CASH
    assert b.paid_at is not None
```

- [ ] **Step 2: Implement views/urls**

```python
# bookings/views.py
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST
from django.db import transaction
from django.utils import timezone
from core.decorators import staff_required
from track_sessions.models import Slot
from .forms import BookingForm
from .models import Booking

@staff_required
def book_slot(request, slot_pk):
    slot = get_object_or_404(Slot, pk=slot_pk)
    if request.method == "POST":
        with transaction.atomic():
            slot = Slot.objects.select_for_update().get(pk=slot_pk)
            form = BookingForm(request.POST, slot=slot)
            if form.is_valid():
                b = form.save(commit=False)
                b.created_by = request.user
                b.save()
                return redirect("core:dashboard")
    else:
        form = BookingForm(slot=slot)
    return render(request, "bookings/book.html", {"form": form, "slot": slot})

@staff_required
@require_POST
def mark_paid(request, pk):
    b = get_object_or_404(Booking, pk=pk)
    b.amount = request.POST.get("amount", b.amount)
    b.payment_method = request.POST.get("method", "cash")
    b.payment_status = Booking.PaymentStatus.PAID
    b.paid_at = timezone.now()
    b.save()
    return render(request, "bookings/_row.html", {"b": b})
```

```python
# bookings/urls.py
from django.urls import path
from . import views
app_name = "bookings"
urlpatterns = [
    path("slot/<int:slot_pk>/book/", views.book_slot, name="book"),
    path("<int:pk>/mark-paid/", views.mark_paid, name="mark_paid"),
]
```

Modify `kartmgmt/urls.py`: `path("staff/bookings/", include("bookings.urls"))`.

- [ ] **Step 3: Create templates**

```html
<!-- bookings/templates/bookings/book.html -->
{% extends "core/base.html" %}
{% block content %}
<h1 class="text-2xl font-bold mb-4">Book {{ slot.date }} {{ slot.start_time|time:"H:i" }}</h1>
<form method="post" class="space-y-3 max-w-md">
  {% csrf_token %}
  {{ form.as_p }}
  <button class="px-4 py-2 bg-blue-600 text-white rounded">Create booking</button>
</form>
{% endblock %}
```

```html
<!-- bookings/templates/bookings/_row.html -->
<tr id="booking-{{ b.pk }}" class="border-t">
  <td class="p-2">{{ b.driver.name }}</td>
  <td class="p-2">{{ b.amount }}</td>
  <td class="p-2">
    {% if b.payment_status == 'paid' %}
      <span class="px-2 py-1 rounded bg-green-100 text-green-800 text-xs">Paid · {{ b.get_payment_method_display }}</span>
    {% else %}
      <form hx-post="{% url 'bookings:mark_paid' b.pk %}" hx-target="#booking-{{ b.pk }}" hx-swap="outerHTML">
        {% csrf_token %}
        <input name="amount" value="{{ b.amount }}" class="w-20 border p-1 rounded text-sm">
        <select name="method" class="border p-1 rounded text-sm"><option value="cash">Cash</option><option value="card">Card</option></select>
        <button class="text-sm px-2 py-1 bg-blue-600 text-white rounded">Mark paid</button>
      </form>
    {% endif %}
  </td>
</tr>
```

- [ ] **Step 4: Run tests**

Run: `pytest bookings/tests/ -v`
Expected: all passing.

- [ ] **Step 5: Commit**

```bash
git add bookings/ kartmgmt/urls.py
git commit -m "feat(bookings): add booking creation + HTMX mark-paid"
```

---

## Phase 6 — Racing (Session Run)

### Task 6.1: SessionEntry and LapTime models

**Files:**
- Create: `racing/` via `startapp racing`
- Create: `racing/models.py`, `racing/factories.py`, `racing/tests/test_models.py`

- [ ] **Step 1: startapp + settings**

Run: `python manage.py startapp racing`. Add `"racing"` to `INSTALLED_APPS`.

- [ ] **Step 2: Write failing tests**

```python
# racing/tests/test_models.py
import pytest
from django.db import IntegrityError
from bookings.factories import BookingFactory
from racing.models import SessionEntry, LapTime

@pytest.mark.django_db
def test_create_session_entry():
    b = BookingFactory()
    e = SessionEntry.objects.create(booking=b)
    assert e.checked_in is False

@pytest.mark.django_db
def test_one_entry_per_booking():
    b = BookingFactory()
    SessionEntry.objects.create(booking=b)
    with pytest.raises(IntegrityError):
        SessionEntry.objects.create(booking=b)

@pytest.mark.django_db
def test_lap_unique_per_entry():
    e = SessionEntry.objects.create(booking=BookingFactory())
    LapTime.objects.create(session_entry=e, lap_number=1, time_ms=42000)
    with pytest.raises(IntegrityError):
        LapTime.objects.create(session_entry=e, lap_number=1, time_ms=40000)
```

- [ ] **Step 3: Implement models**

```python
# racing/models.py
from django.db import models

class SessionEntry(models.Model):
    booking = models.OneToOneField("bookings.Booking", on_delete=models.CASCADE, related_name="entry")
    kart = models.ForeignKey("karts.Kart", null=True, blank=True, on_delete=models.PROTECT)
    checked_in = models.BooleanField(default=False)
    checked_in_at = models.DateTimeField(null=True, blank=True)
    position = models.PositiveIntegerField(null=True, blank=True)
    best_lap_ms = models.PositiveIntegerField(null=True, blank=True)
    total_time_ms = models.PositiveIntegerField(null=True, blank=True)


class LapTime(models.Model):
    session_entry = models.ForeignKey(SessionEntry, on_delete=models.CASCADE, related_name="laps")
    lap_number = models.PositiveIntegerField()
    time_ms = models.PositiveIntegerField()
    recorded_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = [("session_entry", "lap_number")]
        ordering = ["lap_number"]
```

- [ ] **Step 4: Factory + migrate + run tests**

```python
# racing/factories.py
import factory
from racing.models import SessionEntry
from bookings.factories import BookingFactory

class SessionEntryFactory(factory.django.DjangoModelFactory):
    class Meta:
        model = SessionEntry
    booking = factory.SubFactory(BookingFactory)
```

```bash
python manage.py makemigrations racing
pytest racing/tests/ -v
```
Expected: 3 passed.

- [ ] **Step 5: Commit**

```bash
git add racing/
git commit -m "feat(racing): add SessionEntry + LapTime models"
```

---

### Task 6.2: Auto-create SessionEntry per booking (signal)

**Files:**
- Modify: `racing/apps.py`, create `racing/signals.py`
- Modify: `racing/tests/test_models.py`

- [ ] **Step 1: Write failing test**

```python
# add to racing/tests/test_models.py
@pytest.mark.django_db
def test_entry_created_on_booking_save():
    b = BookingFactory()
    assert SessionEntry.objects.filter(booking=b).exists()
```

- [ ] **Step 2: Implement signal**

```python
# racing/signals.py
from django.db.models.signals import post_save
from django.dispatch import receiver
from bookings.models import Booking
from .models import SessionEntry

@receiver(post_save, sender=Booking)
def create_session_entry(sender, instance, created, **kwargs):
    if created:
        SessionEntry.objects.get_or_create(booking=instance)
```

```python
# racing/apps.py
from django.apps import AppConfig

class RacingConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "racing"
    def ready(self):
        from . import signals  # noqa
```

Update `racing/__init__.py`: `default_app_config` not needed in modern Django — ensure `AppConfig` is auto-discovered (it is, from `apps.py`).

- [ ] **Step 3: Run tests**

Run: `pytest racing/tests/ -v`
Expected: passing.

- [ ] **Step 4: Commit**

```bash
git add racing/
git commit -m "feat(racing): auto-create SessionEntry when Booking is created"
```

---

### Task 6.3: Session run page — check-in + kart allocation

**Files:**
- Create: `racing/views.py`, `racing/urls.py`
- Create: `racing/templates/racing/run.html`, `racing/templates/racing/_entry_row.html`
- Modify: `kartmgmt/urls.py`
- Create: `racing/tests/test_views.py`

- [ ] **Step 1: Write failing tests**

```python
# racing/tests/test_views.py
import pytest
from django.urls import reverse
from django.contrib.auth.models import User, Group
from bookings.factories import BookingFactory
from karts.factories import KartFactory
from track_sessions.factories import SlotFactory
from racing.models import SessionEntry

@pytest.fixture
def staff_client(client, db):
    u = User.objects.create_user("s", password="p")
    Group.objects.get_or_create(name="staff")[0].user_set.add(u)
    client.login(username="s", password="p")
    return client

@pytest.mark.django_db
def test_run_page_renders(staff_client):
    slot = SlotFactory()
    BookingFactory(slot=slot)
    resp = staff_client.get(reverse("racing:run", args=[slot.pk]))
    assert resp.status_code == 200

@pytest.mark.django_db
def test_assign_kart_htmx(staff_client):
    slot = SlotFactory()
    b = BookingFactory(slot=slot)
    entry = SessionEntry.objects.get(booking=b)
    kart = KartFactory()
    resp = staff_client.post(reverse("racing:assign_kart", args=[entry.pk]),
                             {"kart": kart.pk}, HTTP_HX_REQUEST="true")
    assert resp.status_code == 200
    entry.refresh_from_db()
    assert entry.kart == kart

@pytest.mark.django_db
def test_cannot_assign_same_kart_twice_in_slot(staff_client):
    slot = SlotFactory(capacity=5)
    b1 = BookingFactory(slot=slot)
    b2 = BookingFactory(slot=slot)
    e1 = SessionEntry.objects.get(booking=b1)
    e2 = SessionEntry.objects.get(booking=b2)
    kart = KartFactory()
    staff_client.post(reverse("racing:assign_kart", args=[e1.pk]), {"kart": kart.pk}, HTTP_HX_REQUEST="true")
    resp = staff_client.post(reverse("racing:assign_kart", args=[e2.pk]), {"kart": kart.pk}, HTTP_HX_REQUEST="true")
    assert resp.status_code == 400

@pytest.mark.django_db
def test_checkin_entry(staff_client):
    slot = SlotFactory()
    b = BookingFactory(slot=slot)
    entry = SessionEntry.objects.get(booking=b)
    resp = staff_client.post(reverse("racing:checkin", args=[entry.pk]), HTTP_HX_REQUEST="true")
    assert resp.status_code == 200
    entry.refresh_from_db()
    assert entry.checked_in is True
```

- [ ] **Step 2: Implement views**

```python
# racing/views.py
from django.shortcuts import get_object_or_404, render
from django.http import HttpResponseBadRequest
from django.views.decorators.http import require_POST
from django.db import transaction
from django.utils import timezone
from core.decorators import staff_required
from track_sessions.models import Slot
from karts.models import Kart
from .models import SessionEntry

def _available_karts_for_slot(slot):
    taken = SessionEntry.objects.filter(booking__slot=slot, kart__isnull=False).values_list("kart_id", flat=True)
    return Kart.objects.filter(status=Kart.Status.AVAILABLE).exclude(pk__in=taken)

@staff_required
def run(request, slot_pk):
    slot = get_object_or_404(Slot, pk=slot_pk)
    entries = SessionEntry.objects.filter(booking__slot=slot).select_related("booking__driver", "kart")
    available = _available_karts_for_slot(slot)
    return render(request, "racing/run.html", {"slot": slot, "entries": entries, "available": available})

@staff_required
@require_POST
def assign_kart(request, pk):
    entry = get_object_or_404(SessionEntry, pk=pk)
    kart_id = request.POST.get("kart")
    with transaction.atomic():
        kart = Kart.objects.select_for_update().get(pk=kart_id)
        # Check not taken in same slot
        clash = SessionEntry.objects.filter(booking__slot=entry.booking.slot, kart=kart).exclude(pk=entry.pk).exists()
        if clash or kart.status != Kart.Status.AVAILABLE:
            return HttpResponseBadRequest("Kart not available for this slot.")
        entry.kart = kart
        entry.save()
    return render(request, "racing/_entry_row.html", {"e": entry, "available": _available_karts_for_slot(entry.booking.slot)})

@staff_required
@require_POST
def checkin(request, pk):
    entry = get_object_or_404(SessionEntry, pk=pk)
    entry.checked_in = True
    entry.checked_in_at = timezone.now()
    entry.save()
    return render(request, "racing/_entry_row.html", {"e": entry, "available": _available_karts_for_slot(entry.booking.slot)})
```

```python
# racing/urls.py
from django.urls import path
from . import views
app_name = "racing"
urlpatterns = [
    path("slot/<int:slot_pk>/run/", views.run, name="run"),
    path("entry/<int:pk>/assign-kart/", views.assign_kart, name="assign_kart"),
    path("entry/<int:pk>/checkin/", views.checkin, name="checkin"),
]
```

Modify `kartmgmt/urls.py`: `path("staff/racing/", include("racing.urls"))`.

Also update dashboard slot cards to link to `racing:run`.

- [ ] **Step 3: Create templates**

```html
<!-- racing/templates/racing/run.html -->
{% extends "core/base.html" %}
{% block content %}
<h1 class="text-2xl font-bold mb-2">Session: {{ slot.date }} {{ slot.start_time|time:"H:i" }}</h1>
<div class="text-sm mb-4">Status: {{ slot.get_status_display }}</div>
<table class="min-w-full bg-white">
  <thead><tr class="text-left"><th class="p-2">Driver</th><th class="p-2">Kart</th><th class="p-2">Check-in</th><th class="p-2">Best lap</th></tr></thead>
  <tbody>
    {% for e in entries %}{% include "racing/_entry_row.html" %}{% endfor %}
  </tbody>
</table>
{% endblock %}
```

```html
<!-- racing/templates/racing/_entry_row.html -->
<tr id="entry-{{ e.pk }}" class="border-t">
  <td class="p-2">{{ e.booking.driver.name }}</td>
  <td class="p-2">
    {% if e.kart %}Kart #{{ e.kart.number }}
    {% else %}
    <form hx-post="{% url 'racing:assign_kart' e.pk %}" hx-target="#entry-{{ e.pk }}" hx-swap="outerHTML">
      {% csrf_token %}
      <select name="kart" class="border p-1 rounded text-sm">
        {% for k in available %}<option value="{{ k.pk }}">#{{ k.number }}</option>{% endfor %}
      </select>
      <button class="text-sm px-2 py-1 bg-blue-600 text-white rounded">Assign</button>
    </form>
    {% endif %}
  </td>
  <td class="p-2">
    {% if e.checked_in %}<span class="text-green-700 text-xs">✓ {{ e.checked_in_at|time:"H:i" }}</span>
    {% else %}
    <button hx-post="{% url 'racing:checkin' e.pk %}" hx-target="#entry-{{ e.pk }}" hx-swap="outerHTML"
      hx-headers='{"X-CSRFToken":"{{ csrf_token }}"}' class="text-sm underline">Check in</button>
    {% endif %}
  </td>
  <td class="p-2 font-mono">{% if e.best_lap_ms %}{{ e.best_lap_ms|floatformat:0 }} ms{% else %}—{% endif %}</td>
</tr>
```

- [ ] **Step 4: Run tests**

Run: `pytest racing/tests/ -v`
Expected: all passing.

- [ ] **Step 5: Commit**

```bash
git add racing/ kartmgmt/urls.py
git commit -m "feat(racing): add session run page with check-in + kart allocation"
```

---

### Task 6.4: Lap time entry + recompute best/position

**Files:**
- Create: `racing/forms.py`
- Modify: `racing/views.py`, `racing/urls.py`
- Create: `racing/templates/racing/_laps.html`
- Modify: `racing/tests/test_views.py`

- [ ] **Step 1: Write failing tests**

```python
@pytest.mark.django_db
def test_add_laps_paste_multi(staff_client):
    slot = SlotFactory()
    b = BookingFactory(slot=slot)
    entry = SessionEntry.objects.get(booking=b)
    resp = staff_client.post(reverse("racing:add_laps", args=[entry.pk]),
                             {"laps": "42.18\n41.90\n42.05"}, HTTP_HX_REQUEST="true")
    assert resp.status_code == 200
    entry.refresh_from_db()
    assert entry.laps.count() == 3
    assert entry.best_lap_ms == 41900  # 41.90 s

@pytest.mark.django_db
def test_lap_time_must_be_positive(staff_client):
    slot = SlotFactory()
    b = BookingFactory(slot=slot)
    entry = SessionEntry.objects.get(booking=b)
    resp = staff_client.post(reverse("racing:add_laps", args=[entry.pk]),
                             {"laps": "0\n-1"}, HTTP_HX_REQUEST="true")
    assert resp.status_code == 400

@pytest.mark.django_db
def test_positions_computed_across_slot(staff_client):
    slot = SlotFactory(capacity=3)
    b1 = BookingFactory(slot=slot); b2 = BookingFactory(slot=slot)
    e1 = SessionEntry.objects.get(booking=b1); e2 = SessionEntry.objects.get(booking=b2)
    staff_client.post(reverse("racing:add_laps", args=[e1.pk]), {"laps": "43.0"}, HTTP_HX_REQUEST="true")
    staff_client.post(reverse("racing:add_laps", args=[e2.pk]), {"laps": "42.0"}, HTTP_HX_REQUEST="true")
    e1.refresh_from_db(); e2.refresh_from_db()
    assert e2.position == 1
    assert e1.position == 2
```

- [ ] **Step 2: Implement**

```python
# racing/forms.py
from django import forms

class LapsForm(forms.Form):
    laps = forms.CharField(widget=forms.Textarea)

    def clean_laps(self):
        raw = self.cleaned_data["laps"]
        values = []
        for i, line in enumerate(raw.strip().splitlines(), start=1):
            line = line.strip()
            if not line:
                continue
            try:
                seconds = float(line)
            except ValueError:
                raise forms.ValidationError(f"Line {i}: '{line}' is not a number.")
            if seconds <= 0:
                raise forms.ValidationError(f"Line {i}: lap time must be > 0.")
            values.append(int(round(seconds * 1000)))
        if not values:
            raise forms.ValidationError("No lap times provided.")
        return values
```

Add to `racing/views.py`:
```python
from django.db import transaction
from .forms import LapsForm
from .models import LapTime, SessionEntry
from django.db.models import Sum

def _recompute_entry_and_positions(entry):
    laps = list(entry.laps.all())
    if laps:
        entry.best_lap_ms = min(l.time_ms for l in laps)
        entry.total_time_ms = sum(l.time_ms for l in laps)
    entry.save()
    # recompute positions for all entries in the same slot
    slot = entry.booking.slot
    entries = list(SessionEntry.objects.filter(booking__slot=slot, best_lap_ms__isnull=False)
                   .order_by("best_lap_ms"))
    for i, e in enumerate(entries, start=1):
        if e.position != i:
            e.position = i
            e.save(update_fields=["position"])

@staff_required
@require_POST
def add_laps(request, pk):
    entry = get_object_or_404(SessionEntry, pk=pk)
    if entry.booking.slot.status == Slot.Status.FINALIZED:
        return HttpResponse(status=409)
    form = LapsForm(request.POST)
    if not form.is_valid():
        return HttpResponseBadRequest(form.errors.as_text())
    with transaction.atomic():
        last = entry.laps.order_by("-lap_number").first()
        next_n = (last.lap_number if last else 0) + 1
        for ms in form.cleaned_data["laps"]:
            LapTime.objects.create(session_entry=entry, lap_number=next_n, time_ms=ms)
            next_n += 1
        _recompute_entry_and_positions(entry)
    return render(request, "racing/_entry_row.html", {"e": entry, "available": _available_karts_for_slot(entry.booking.slot)})
```

Update `racing/urls.py`: add `path("entry/<int:pk>/laps/", views.add_laps, name="add_laps")`.

Update `racing/templates/racing/_entry_row.html` to include an inline lap-entry form in a new cell. Add after the "Best lap" cell:

```html
<td class="p-2">
  {% if e.booking.slot.status != 'finalized' %}
  <form hx-post="{% url 'racing:add_laps' e.pk %}" hx-target="#entry-{{ e.pk }}" hx-swap="outerHTML">
    {% csrf_token %}
    <textarea name="laps" rows="2" placeholder="42.18" class="border p-1 rounded text-sm w-24 font-mono"></textarea>
    <button class="text-sm px-2 py-1 bg-blue-600 text-white rounded">Add</button>
  </form>
  {% endif %}
</td>
```

Also add a matching `<th class="p-2">Laps</th>` header to `run.html`.

- [ ] **Step 3: Run tests**

Run: `pytest racing/tests/ -v`
Expected: all passing.

- [ ] **Step 4: Commit**

```bash
git add racing/
git commit -m "feat(racing): add lap entry + best/position recompute"
```

---

### Task 6.5: Finalize session

**Files:**
- Modify: `racing/views.py`, `racing/urls.py`, `racing/templates/racing/run.html`
- Modify: `racing/tests/test_views.py`

- [ ] **Step 1: Write failing tests**

```python
@pytest.mark.django_db
def test_finalize_session_locks_slot(staff_client):
    slot = SlotFactory()
    b = BookingFactory(slot=slot)
    entry = SessionEntry.objects.get(booking=b)
    staff_client.post(reverse("racing:add_laps", args=[entry.pk]), {"laps": "42.1"}, HTTP_HX_REQUEST="true")
    resp = staff_client.post(reverse("racing:finalize", args=[slot.pk]))
    assert resp.status_code == 302
    slot.refresh_from_db()
    assert slot.status == "finalized"

@pytest.mark.django_db
def test_lap_entry_rejected_after_finalize(staff_client):
    slot = SlotFactory(status="finalized")
    b = BookingFactory(slot=slot)
    entry = SessionEntry.objects.get(booking=b)
    resp = staff_client.post(reverse("racing:add_laps", args=[entry.pk]), {"laps": "42.1"}, HTTP_HX_REQUEST="true")
    assert resp.status_code == 409
```

- [ ] **Step 2: Implement**

```python
# racing/views.py (add)
@staff_required
@require_POST
def finalize(request, slot_pk):
    slot = get_object_or_404(Slot, pk=slot_pk)
    slot.status = Slot.Status.FINALIZED
    slot.save()
    return redirect("racing:run", slot_pk=slot.pk)
```

Update `racing/urls.py`: add `path("slot/<int:slot_pk>/finalize/", views.finalize, name="finalize")`.

Add a Finalize button on the run page:
```html
{% if slot.status != 'finalized' %}
<form method="post" action="{% url 'racing:finalize' slot.pk %}">
  {% csrf_token %}<button class="mt-4 px-4 py-2 bg-red-600 text-white rounded">Finalize session</button>
</form>
{% endif %}
```

- [ ] **Step 3: Run tests**

Run: `pytest racing/tests/ -v`
Expected: all passing.

- [ ] **Step 4: Commit**

```bash
git add racing/
git commit -m "feat(racing): add finalize endpoint + lock lap entry"
```

---

## Phase 7 — Scoreboard (Public)

### Task 7.1: Public leaderboard view with HTMX polling

**Files:**
- Create: `scoreboard/` via `startapp scoreboard`
- Create: `scoreboard/views.py`, `scoreboard/urls.py`
- Create: `scoreboard/templates/scoreboard/board.html`, `scoreboard/templates/scoreboard/_leaderboard.html`
- Modify: `kartmgmt/urls.py`
- Create: `scoreboard/tests/test_views.py`

- [ ] **Step 1: startapp + settings**

Run: `python manage.py startapp scoreboard`. Add `"scoreboard"` to `INSTALLED_APPS`.

- [ ] **Step 2: Write failing tests**

```python
# scoreboard/tests/test_views.py
import pytest
from django.urls import reverse
from track_sessions.factories import SlotFactory
from bookings.factories import BookingFactory
from racing.models import SessionEntry

@pytest.mark.django_db
def test_scoreboard_public_no_login_required(client):
    slot = SlotFactory()
    resp = client.get(reverse("scoreboard:board", args=[slot.pk]))
    assert resp.status_code == 200

@pytest.mark.django_db
def test_leaderboard_fragment_sorted_by_best_lap(client):
    slot = SlotFactory()
    b1 = BookingFactory(slot=slot); b2 = BookingFactory(slot=slot)
    e1 = SessionEntry.objects.get(booking=b1); e2 = SessionEntry.objects.get(booking=b2)
    e1.best_lap_ms = 43000; e1.position = 2; e1.save()
    e2.best_lap_ms = 42000; e2.position = 1; e2.save()
    resp = client.get(reverse("scoreboard:leaderboard", args=[slot.pk]))
    assert resp.status_code == 200
    content = resp.content.decode()
    assert content.index(b2.driver.name) < content.index(b1.driver.name)
```

- [ ] **Step 3: Implement**

```python
# scoreboard/views.py
from django.shortcuts import get_object_or_404, render
from track_sessions.models import Slot
from racing.models import SessionEntry

def board(request, slot_pk):
    slot = get_object_or_404(Slot, pk=slot_pk)
    return render(request, "scoreboard/board.html", {"slot": slot})

def leaderboard(request, slot_pk):
    slot = get_object_or_404(Slot, pk=slot_pk)
    entries = (SessionEntry.objects.filter(booking__slot=slot)
               .select_related("booking__driver", "kart")
               .order_by("position", "best_lap_ms"))
    return render(request, "scoreboard/_leaderboard.html", {"entries": entries, "slot": slot})
```

```python
# scoreboard/urls.py
from django.urls import path
from . import views
app_name = "scoreboard"
urlpatterns = [
    path("<int:slot_pk>/", views.board, name="board"),
    path("<int:slot_pk>/leaderboard/", views.leaderboard, name="leaderboard"),
]
```

Modify `kartmgmt/urls.py`: `path("scoreboard/", include("scoreboard.urls"))`.

- [ ] **Step 4: Templates**

```html
<!-- scoreboard/templates/scoreboard/board.html -->
<!doctype html><html><head><meta charset="utf-8"><title>Scoreboard</title>
<script src="https://cdn.tailwindcss.com"></script>
<script src="https://unpkg.com/htmx.org@1.9.12"></script>
</head>
<body class="bg-black text-white">
<div class="max-w-4xl mx-auto p-8">
  <h1 class="text-4xl font-bold mb-4">LIVE — {{ slot.date }} {{ slot.start_time|time:"H:i" }}</h1>
  <div hx-get="{% url 'scoreboard:leaderboard' slot.pk %}" hx-trigger="load, every 3s" hx-swap="innerHTML">
    Loading...
  </div>
</div></body></html>
```

```html
<!-- scoreboard/templates/scoreboard/_leaderboard.html -->
<table class="w-full text-2xl">
  <thead><tr class="text-left border-b border-gray-700"><th class="p-2">Pos</th><th class="p-2">Driver</th><th class="p-2">Kart</th><th class="p-2">Best</th></tr></thead>
  <tbody>
  {% for e in entries %}
    <tr class="border-b border-gray-800">
      <td class="p-2 font-mono">{{ e.position|default:"—" }}</td>
      <td class="p-2">{{ e.booking.driver.name }}</td>
      <td class="p-2">{% if e.kart %}#{{ e.kart.number }}{% else %}—{% endif %}</td>
      <td class="p-2 font-mono">{% if e.best_lap_ms %}{{ e.best_lap_ms }} ms{% else %}—{% endif %}</td>
    </tr>
  {% endfor %}
  </tbody>
</table>
```

- [ ] **Step 5: Run tests**

Run: `pytest scoreboard/tests/ -v`
Expected: 2 passed.

- [ ] **Step 6: Commit**

```bash
git add scoreboard/ kartmgmt/urls.py
git commit -m "feat(scoreboard): add public HTMX-polled leaderboard"
```

---

## Phase 8 — Integration Tests

### Task 8.1: End-to-end happy-path test

**Files:**
- Create: `tests/test_integration.py`

- [ ] **Step 1: Write test**

```python
# tests/test_integration.py
import pytest
from django.urls import reverse
from django.contrib.auth.models import User, Group
from track_sessions.factories import SlotFactory
from drivers.factories import DriverFactory
from karts.factories import KartFactory
from bookings.models import Booking
from racing.models import SessionEntry

@pytest.mark.django_db
def test_full_ops_flow(client):
    u = User.objects.create_user("s", password="p")
    Group.objects.get_or_create(name="staff")[0].user_set.add(u)
    client.login(username="s", password="p")

    slot = SlotFactory()
    driver = DriverFactory(waiver_signed=True)
    kart = KartFactory()

    # 1. Book
    resp = client.post(reverse("bookings:book", args=[slot.pk]),
                       {"driver": driver.pk, "amount": "500"})
    assert resp.status_code == 302
    b = Booking.objects.get(driver=driver, slot=slot)

    # 2. Mark paid
    client.post(reverse("bookings:mark_paid", args=[b.pk]),
                {"amount": "500", "method": "cash"}, HTTP_HX_REQUEST="true")
    b.refresh_from_db(); assert b.payment_status == "paid"

    # 3. Check in
    entry = SessionEntry.objects.get(booking=b)
    client.post(reverse("racing:checkin", args=[entry.pk]), HTTP_HX_REQUEST="true")

    # 4. Assign kart
    client.post(reverse("racing:assign_kart", args=[entry.pk]), {"kart": kart.pk}, HTTP_HX_REQUEST="true")

    # 5. Enter laps
    client.post(reverse("racing:add_laps", args=[entry.pk]), {"laps": "42.5\n42.1\n42.3"}, HTTP_HX_REQUEST="true")
    entry.refresh_from_db()
    assert entry.best_lap_ms == 42100
    assert entry.position == 1

    # 6. Finalize
    client.post(reverse("racing:finalize", args=[slot.pk]))
    slot.refresh_from_db(); assert slot.status == "finalized"

    # 7. Scoreboard shows the driver
    resp = client.get(reverse("scoreboard:leaderboard", args=[slot.pk]))
    assert driver.name.encode() in resp.content
```

- [ ] **Step 2: Run test**

Run: `pytest tests/test_integration.py -v`
Expected: 1 passed.

- [ ] **Step 3: Commit**

```bash
git add tests/test_integration.py
git commit -m "test: add end-to-end ops flow integration test"
```

---

### Task 8.2: Concurrency — overbooking test

**Files:**
- Modify: `bookings/tests/test_views.py`

- [ ] **Step 1: Write test**

```python
@pytest.mark.django_db(transaction=True)
def test_cannot_overbook_full_slot(staff_client):
    slot = SlotFactory(capacity=1)
    d1 = DriverFactory(waiver_signed=True)
    d2 = DriverFactory(waiver_signed=True)
    staff_client.post(reverse("bookings:book", args=[slot.pk]), {"driver": d1.pk, "amount": "500"})
    resp = staff_client.post(reverse("bookings:book", args=[slot.pk]), {"driver": d2.pk, "amount": "500"})
    # Second booking should re-render form with error (200) not redirect (302)
    assert resp.status_code == 200
    assert Booking.objects.filter(slot=slot).count() == 1
```

- [ ] **Step 2: Run test**

Run: `pytest bookings/tests/test_views.py::test_cannot_overbook_full_slot -v`
Expected: 1 passed.

- [ ] **Step 3: Commit**

```bash
git add bookings/tests/
git commit -m "test: guard against overbooking full slot"
```

---

## Phase 9 — CI & Docs

### Task 9.1: GitHub Actions CI

**Files:**
- Create: `.github/workflows/ci.yml`

- [ ] **Step 1: Create workflow**

```yaml
name: CI
on: [push, pull_request]
jobs:
  test:
    runs-on: ubuntu-latest
    services:
      postgres:
        image: postgres:16
        env:
          POSTGRES_USER: postgres
          POSTGRES_PASSWORD: postgres
          POSTGRES_DB: kartmgmt
        ports: [5432:5432]
        options: >-
          --health-cmd pg_isready --health-interval 5s --health-timeout 5s --health-retries 10
    env:
      DJANGO_SECRET_KEY: test-key
      DJANGO_DEBUG: "false"
      DB_NAME: kartmgmt
      DB_USER: postgres
      DB_PASSWORD: postgres
      DB_HOST: localhost
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with: { python-version: "3.12" }
      - run: pip install -e ".[dev]"
      - run: ruff check .
      - run: python manage.py check
      - run: pytest -v
```

- [ ] **Step 2: Commit**

```bash
git add .github/
git commit -m "ci: add github actions workflow"
```

---

### Task 9.2: README with setup instructions

**Files:** `README.md`

- [ ] **Step 1: Write README**

Include: project purpose, prerequisites (Python 3.12, Postgres 16), `.env` setup, DB create, `pip install -e ".[dev]"`, `manage.py migrate`, `manage.py setup_groups`, `manage.py generate_slots --days 14`, `manage.py createsuperuser`, `manage.py runserver`, how to run tests.

- [ ] **Step 2: Commit**

```bash
git add README.md
git commit -m "docs: add README setup instructions"
```

---

## Plan complete

All MVP features from the spec are covered:
- Driver profiles + search + waiver tracking
- Kart fleet + status toggle
- Slot templates + generated slots
- Staff booking with payment tracking, capacity/past/waiver validation
- Session run: auto-entry creation, check-in, kart allocation, lap entry, finalize
- Public TV scoreboard with HTMX polling
- Staff + admin auth groups, staff_required decorator
- CI + README

Integration test covers the full ops flow. Concurrency-protected booking + kart allocation via `select_for_update`.
