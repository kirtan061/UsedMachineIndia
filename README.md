# UsedMachineIndia — Used Industrial Machinery Marketplace

A Python Django web marketplace connecting industrial machinery **Buyers**, **Sellers**, and **Administrators** across India.

## Week 1 Scope (Project Initialization & Django Setup)
- Django project `UsedMachineIndia` configured with SQLite, environment-based settings (`python-dotenv`), `templates/`, `static/`, and `media/` folders.
- Six registered apps:
  - `core` — Home, About, Contact (validated form), and `seed_categories` command.
  - `accounts` — Custom `User` model with `BUYER`, `SELLER`, and `ADMIN` roles, registration, login/logout, profile edit, and role decorators.
  - `listings` — `Category` and `MachineryListing` models, search/filters, detail view, seller CRUD with image uploads.
  - `enquiries` — `BuyerEnquiry` submission, buyer sent enquiries, seller received enquiries & status updates.
  - `sellers` — `SellerProfile` directory, detail view, seller dashboard, and profile management.
  - `admin_panel` — Centralized admin dashboard with KPIs and seller verification toggle.
- Shared responsive base template (`templates/base.html`) using Bootstrap 5 + custom CSS (`static/css/style.css`).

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
