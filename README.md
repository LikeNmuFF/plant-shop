# 🌿 Verdant Plant Shop

<div align="center">

![Python](https://img.shields.io/badge/Python-3.10+-green?style=flat-square&logo=python)
![Flask](https://img.shields.io/badge/Flask-Latest-black?style=flat-square&logo=flask)
![SQLite](https://img.shields.io/badge/SQLite-3-blue?style=flat-square&logo=sqlite)
![License](https://img.shields.io/badge/License-Proprietary-red?style=flat-square)

**A boutique e-commerce platform for curated houseplants**

⭐ [Features](#-features) • 🚀 [Quick Start](#-quick-start) • 📚 [Documentation](#-project-structure) • 👨‍💼 [Ownership](#-ownership)

</div>

---

## 📖 About

Verdant Plant Shop is a premium e-commerce application designed for selling curated houseplants. The platform allows everyone to browse our collection, while purchasing requires account registration.

Built with **Flask** and **SQLite**, it features a modern tech stack with SQLAlchemy ORM, secure user authentication, a responsive cart/checkout system, and a comprehensive admin dashboard.

---

## ✨ Features

| Feature                  | Description                                                    |
| ------------------------ | -------------------------------------------------------------- |
| 🛍️ **Storefront**        | Browse curated plant catalog with detailed product information |
| 🔐 **Secure Auth**       | User registration & login with session management              |
| 🛒 **Shopping Cart**     | Add-to-cart functionality with auth-required checkout          |
| 💳 **Checkout Flow**     | Secure order placement with confirmation pages                 |
| 📊 **Admin Dashboard**   | Manage inventory, track orders, and monitor stock levels       |
| 📱 **Responsive Design** | Beautiful UI optimized for desktop and mobile                  |
| 🌱 **Seed Data**         | Pre-populated plants and default admin account for testing     |

---

## 🚀 Quick Start

### Prerequisites

- Python 3.10+
- pip package manager

### Installation

```bash
# Clone the repository
cd virtual_plant_shop

# Create and activate virtual environment
python -m venv .venv
.venv\Scripts\activate        # Windows
# source .venv/bin/activate   # Linux/Mac

# Install dependencies
pip install -r requirements.txt

# Run the application
python app.py
```

The app will launch at **http://127.0.0.1:5000** 🌐

---

## 👤 Account Credentials

### Admin Account (for testing dashboard)

- **Email:** `admin@verdant.com`
- **Password:** `admin123`

### Customer Account

Register through the signup form or use the login modal when attempting checkout.

---

## 📁 Project Structure

```
virtual_plant_shop/
├── app.py                          # Flask app, models, routes, auth, seed data
├── requirements.txt                # Python dependencies
├── instance/
│   └── plants.db                   # SQLite database (auto-generated)
├── templates/
│   ├── base.html                   # Base template layout
│   ├── index.html                  # Home page
│   ├── shop.html                   # Plant catalog
│   ├── product_detail.html         # Individual plant details
│   ├── cart.html                   # Shopping cart
│   ├── checkout.html               # Checkout page
│   ├── order_confirmation.html     # Order success page
│   ├── login.html                  # Login page
│   ├── register.html               # Registration page
│   ├── profile.html                # User profile
│   └── admin/
│       ├── dashboard.html          # Admin dashboard
│       ├── plants.html             # Plant management
│       └── orders.html             # Order management
└── static/
    ├── css/
    │   └── style.css               # Main stylesheet
    └── js/
        └── main.js                 # Front-end logic & modals
```

---

## ⚙️ Technical Stack

- **Backend:** Flask (Python web framework)
- **Database:** SQLite with SQLAlchemy ORM
- **Models:** Users, Plants, Categories, Orders, Cart Items
- **Authentication:** Session-based with `login_required` guards
- **Frontend:** Jinja2 templating, HTML/CSS, Vanilla JavaScript
- **Features:** Login modal, cart protection, admin guards

---

## 🛠️ Development

### Enable Debug Mode

```bash
flask run --debug
```

This enables auto-reload when you save changes.

### Regenerate Seed Data

To reset the database with fresh seed data:

1. Edit `seed_data()` function in `app.py`
2. Delete `instance/plants.db`
3. Restart the app

### Protected Routes

- ✅ Cart & Checkout: `login_required`
- ✅ Admin Dashboard: `admin_required`
- 🔓 Browse & Product Details: Public

---

## �‍💼 Ownership & Rights

<div align="center">

### ⭐ **Bought and Owned by Edmir Delos Reyes**

</div>

⚠️ **IMPORTANT NOTICE:**

- **Verdant Plant Shop** is a proprietary e-commerce application **purchased and owned by Edmir Delos Reyes**
- This is a **paid product** for commercial use only
- **❌ Do not:**
  - Redistribute, fork, or clone without explicit written permission
  - Deploy or use commercially without authorization
  - Modify and resell
  - Remove or alter ownership notices
- **✅ Do:**
  - Keep all ownership attribution intact
  - Contact the owner for licensing inquiries
  - Maintain confidentiality in code reviews

---

## 📜 License

This project is proprietary software. Unauthorized copying or distribution is prohibited.

---

## 📧 Contact & Support

For inquiries or support regarding this application, please contact the project owner.

---

<div align="center">

Made with 💚 for plant enthusiasts

</div>
