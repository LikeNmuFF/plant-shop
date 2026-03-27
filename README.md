# Verdant Plant Shop

<svg width="240" height="32" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="Paid product">
  <rect width="240" height="32" rx="6" fill="#2e4836"/>
  <text x="16" y="21" fill="#d4e8db" font-family="Arial, Helvetica, sans-serif" font-size="13" font-weight="600">Paid product • commercial use only</text>
</svg>

<svg width="240" height="32" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="Owner">
  <rect width="240" height="32" rx="6" fill="#3d6b4f"/>
  <text x="16" y="21" fill="#ffffff" font-family="Arial, Helvetica, sans-serif" font-size="13" font-weight="600">Owned by Edmir Delos Reyes</text>
</svg>

Verdant Plant Shop is a boutique, paid e-commerce site for curated houseplants. Browsing is open to everyone; purchasing requires an account. This repository contains the Flask app, SQLite schema, seed data, and templates for the storefront, cart, checkout, and admin dashboard.

## Highlights
- Modern Flask + SQLite stack with SQLAlchemy models for users, plants, categories, and orders.
- Auth-required cart/checkout flow (anonymous users see a login modal).
- Admin dashboard for inventory, orders, and low-stock alerts.
- Seed data for featured plants and a default admin account.

## Quick start
```bash
python -m venv .venv
.venv\Scripts\activate        # Windows
pip install -r requirements.txt
python app.py                 # launches Flask dev server at http://127.0.0.1:5000
```

## Accounts
- Default admin: `admin@verdant.com` / `admin123`
- Shoppers: register via the UI (or use the login modal when prompted).

## Project structure
- `app.py` — Flask app, models, routes, auth guards, seed data.
- `templates/` — Jinja pages for storefront, auth, admin, and modals.
- `static/` — CSS/JS; includes login modal behavior.
- `instance/plants.db` — created on first run (SQLite).

## Notes & ownership
- This is a paid product owned by **Edmir Delos Reyes**. Do not redistribute or deploy without permission.
- If you fork for internal review, keep the ownership line and badges intact.

## Development tips
- To edit seed data, adjust `seed_data()` in `app.py` and delete `instance/plants.db` to regenerate.
- Cart/checkout are protected by `login_required`; browsing routes remain public.
- Run `flask run --debug` for live reload during development.
