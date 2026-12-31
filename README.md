# UsedMachineIndia — Used Industrial Machinery Marketplace

A Python Django web marketplace connecting industrial machinery **Buyers**, **Sellers**, and **Administrators** across India.

## Week 1 – Project Initialization & Setup (Step 1)
- Virtual environment (`.venv/`), pinned dependencies (`requirements.txt`), ignore rules (`.gitignore`), and environment variables (`.env` copied from `.env.example` for `DJANGO_SECRET_KEY`, `DJANGO_DEBUG`, and `DJANGO_ALLOWED_HOSTS`).
- Django project `UsedMachineIndia` configured with SQLite, `templates/`, `static/`, and `media/` folders.
- Six registered apps (keeping `dashboard` separate from Django's built-in `admin`):
  - `core` — Public marketplace pages (**Home**, **About**, **How It Works**, **Seller Information**, and **Contact** with support details + validated form) plus `seed_categories` command.
  - `accounts` — Custom `User` model with `BUYER`, `SELLER`, and `ADMIN` roles, role-aware registration (`?role=BUYER` / `?role=SELLER`), login/logout, profile edit, password change, and role decorators.
  - `listings` — `Category`, `MachineryListing`, and `SavedListing` CRUD, search/filter (**including Min/Max price range**), **sorting**, active filter chips, **pagination**, **Saved Shortlist (`/machinery/saved/`)**, **Side-by-Side Comparison (`/machinery/compare/`)**, **Estimated EMI Calculator**, **Copy Share Link**, **Print Spec Sheet**, **related machinery** suggestions, reusable listing card partial (`templates/partials/_listing_card.html`), media image upload, and Indian Rupee (`₹`) formatting.
  - `enquiries` — `BuyerEnquiry` submission, buyer sent enquiries (with open enquiry cancellation), seller received enquiries & status updates.
  - `sellers` — `SellerProfile` directory (with search, city & verified filters), detail view, seller dashboard, and profile management.
  - `dashboard` — Centralized admin management dashboard with KPIs, seller verification toggle, **listings status moderation**, recent buyer enquiries, and contact messages inbox.
- Shared responsive UI (`templates/base.html`) using Bootstrap 5, bespoke industrial SVG artwork (`static/images/`), lazy-loaded images, async fonts, and deferred scripts for fast rendering.

## Local Setup

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
Copy-Item .env.example .env   # set DJANGO_SECRET_KEY and DJANGO_DEBUG
.\.venv\Scripts\python.exe manage.py migrate
.\.venv\Scripts\python.exe manage.py seed_categories
.\.venv\Scripts\python.exe manage.py createsuperuser
.\.venv\Scripts\python.exe manage.py runserver
```

## Testing (Step 2)
- **Week 1 smoke checks** (`Week1SetupSmokeTests`): server/app registration, URL routing, static/media configuration, and responsive base layout (viewport meta tag, collapsible navbar toggler, CSS loading).
- **Feature, form & permission tests** (`MarketplaceWeek1Tests`): registration/auth, validation, role/ownership access checks, sorting, filtering, enquiries, seller directory, Week 2 public pages, and dashboard moderation.

```powershell
.\.venv\Scripts\python.exe manage.py check
.\.venv\Scripts\python.exe manage.py test
```

## Security Notes
- Never commit `.env`, `db.sqlite3`, `.venv/`, or user uploads inside `media/`.
- `DJANGO_SECRET_KEY` is required whenever `DJANGO_DEBUG=False`.
