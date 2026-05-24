# 🏭 Macro Wholesale Platform

A full-featured B2B wholesale marketplace built with Python Flask. Connects suppliers and buyers with tiered pricing, order management, and an admin dashboard.

## ✨ Features

### Buyer Features
- Browse product catalog with search, filter by category, and sort
- View wholesale price tiers (Standard / Bulk pricing)
- Shopping cart with real-time price tier calculation
- Checkout with shipping & payment method selection
- Order history with status tracking
- Buyer tiers: Standard → Silver → Gold → Platinum (0–15% discount)

### Supplier Features
- Product management dashboard
- Create/edit products with dual pricing tiers (wholesale + bulk)
- Inventory tracking with low-stock alerts

### Admin Features
- Dashboard with revenue charts (Chart.js) and KPIs
- Order management with status updates and tracking numbers
- User management with tier assignment
- Category management
- Low stock alerts

## 🚀 Quick Start

```bash
# 1. Clone and enter project
cd macro-wholesale-platform

# 2. Install dependencies
pip install -r requirements.txt

# 3. Seed demo data (creates DB + sample users/products/orders)
python3 seed.py

# 4. Run
python3 run.py
# → Open http://localhost:5000
```

## 🔑 Demo Accounts

| Role     | Email                    | Password      |
|----------|--------------------------|---------------|
| Admin    | admin@macro.com          | admin1234     |
| Buyer    | buyer@example.com        | buyer1234     |
| Supplier | supplier@example.com     | supplier1234  |

## 🗂️ Project Structure

```
macro-wholesale-platform/
├── app/
│   ├── __init__.py          # App factory
│   ├── models/
│   │   ├── user.py          # User, tiers, roles
│   │   ├── product.py       # Product, Category
│   │   └── order.py         # Order, OrderItem, CartItem
│   ├── routes/
│   │   ├── main.py          # Homepage
│   │   ├── auth.py          # Login/register/profile
│   │   ├── products.py      # Catalog, detail, supplier CRUD
│   │   ├── cart.py          # Shopping cart
│   │   ├── orders.py        # Checkout, order history
│   │   └── admin.py         # Admin dashboard
│   ├── templates/           # Jinja2 templates (Bootstrap 5)
│   └── utils/
│       ├── helpers.py       # format_currency, slugify
│       └── decorators.py    # @admin_required, @supplier_required
├── seed.py                  # Demo data seeder
├── run.py                   # Dev server entry point
└── requirements.txt
```

## 💡 Pricing Tiers

| Tier     | Discount | Unlock Criteria |
|----------|----------|-----------------|
| Standard | 0%       | Default         |
| Silver   | 5%       | Admin assigned  |
| Gold     | 10%      | Admin assigned  |
| Platinum | 15%      | Admin assigned  |

Product pricing also has two levels:
- **Wholesale Price** — available from MOQ (minimum order quantity)
- **Bulk Price** — unlocked when qty ≥ bulk_min_qty

## 🛠️ Tech Stack

- **Backend:** Python 3 · Flask 3 · SQLAlchemy · Flask-Login · Flask-WTF (CSRF)
- **Database:** SQLite (dev) — swap `DATABASE_URL` for PostgreSQL in production
- **Frontend:** Bootstrap 5.3 · Bootstrap Icons · Chart.js
- **Font:** Inter (Google Fonts)
