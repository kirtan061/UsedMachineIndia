# UsedMachineIndia — Used Industrial Machinery Marketplace

A Python Django web marketplace connecting industrial machinery **Buyers**, **Sellers**, and **Administrators** across India.

## Key Features
- Django project `UsedMachineIndia` configured with SQLite, environment-based settings (`python-dotenv`), `templates/`, `static/`, and `media/` folders.
- Six registered apps:
  - `core` — Public marketplace pages (**Home**, **About**, **How It Works**, **Seller Information**, and **Contact** with support details + validated form) plus `seed_categories` command.
  - `accounts` — Custom `User` model with `BUYER`, `SELLER`, and `ADMIN` roles, role-aware registration (`?role=BUYER` / `?role=SELLER`), login/logout, profile edit, password change, and role decorators.
  - `listings` — `Category` and `MachineryListing` CRUD, search/filter, **sorting** (`Newest`, `Price Low–High`, `Price High–Low`, `Year Newest`), active filter chips, **pagination**, **related machinery** suggestions, reusable listing card partial (`templates/partials/_listing_card.html`), media image upload, and Indian Rupee (`₹`) formatting.
  - `enquiries` — `BuyerEnquiry` submission, buyer sent enquiries, seller received enquiries & status updates.
  - `sellers` — `SellerProfile` directory, detail view, seller dashboard, and profile management.
  - `admin_panel` — Centralized admin dashboard with KPIs, seller verification toggle, **listings status moderation**, recent buyer enquiries, and contact messages inbox.
- Shared responsive UI (`templates/base.html`) using Bootstrap 5, bespoke industrial SVG artwork (`static/images/`), lazy-loaded images, async fonts, and deferred scripts for fast rendering.

## Local Setup

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
Copy-Item .env.example .env   # set your own DJANGO_SECRET_KEY
.\.venv\Scripts\python.exe manage.py migrate
.\.venv\Scripts\python.exe manage.py seed_categories
.\.venv\Scripts\python.exe manage.py createsuperuser
.\.venv\Scripts\python.exe manage.py runserver
```

## Run Tests

```powershell
.\.venv\Scripts\python.exe manage.py check
.\.venv\Scripts\python.exe manage.py test
```

## Security Notes
- Never commit `.env`, `db.sqlite3`, `.venv/`, or user uploads inside `media/`.
- `DJANGO_SECRET_KEY` is required whenever `DJANGO_DEBUG=False`.
