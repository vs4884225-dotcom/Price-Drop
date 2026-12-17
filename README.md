# PriceDrop — Smart Online Shopping & Price Tracking System

A complete e-commerce and price-tracking web application built with **Python + Django**, plain
**HTML5 / CSS3 / JavaScript**, **Chart.js** for interactive graphs and **Font Awesome** for icons.
Shoppers can browse a catalogue, compare the same product across several sellers, keep a wishlist,
study twelve weeks of price history and receive a notification the moment a product reaches
their target price.

No React, no Node.js — the front end is hand-written HTML, CSS and vanilla JavaScript.

---

## 1. Features at a glance

| Module | What it does |
|---|---|
| **1. Authentication** | Registration, login, logout, profile page, Django's secure password hashing and validators |
| **2. Product management** | Catalogue, categories, product images, search, filters, sorting, pagination, detail page |
| **3. Price comparison** | Every seller's quote side by side, lowest price highlighted, savings vs MRP, purchase links |
| **4. Wishlist** | Add / remove products, set a target price straight from the wishlist, savings summary |
| **5. Price history** | Dated price records, interactive Chart.js line graph, highest / lowest / average, trend badge |
| **6. Price-drop alerts** | Target prices, automatic checks, in-app notifications, optional email, manual "check now" button |
| **7. Shopping cart** | Add, change quantity, remove, clear, live totals, links out to the seller to complete the purchase |
| **8. Admin dashboard** | Full Django admin for products, categories, sellers, seller prices, history, alerts, users, notifications |

### Pages

Home · Login · Register · Product listing · Product detail · Price comparison · Wishlist ·
Price history · User dashboard · Shopping cart · Notifications · My alerts · Profile · Admin dashboard

---

## 2. Technology stack

| Layer | Technology |
|---|---|
| Backend | Python 3.10+, Django 5/6 |
| Frontend | HTML5, CSS3 (custom design system), vanilla JavaScript |
| Charts | Chart.js 4 (CDN) |
| Icons | Font Awesome 6 (CDN) |
| Fonts | Plus Jakarta Sans (Google Fonts CDN) |
| Database | SQLite by default — MySQL-compatible schema |

---

## 3. Installation

> **New to Python or Django?** Read **SETUP_GUIDE.md** instead — it walks through everything from
> installing Python to deployment, with fixes for every common error.

```bash
# 1. Go to the project folder
cd PriceDrop

# 2. Create and activate a virtual environment
python3 -m venv venv
source venv/bin/activate          # Windows: venv\Scripts\activate

# 3. Install the dependencies
pip install -r requirements.txt

# 4. Create the database tables
python manage.py makemigrations
python manage.py migrate

# 5. Load the sample catalogue (20 products, 5 categories, 3 sellers, 240 price records)
python manage.py seed_data

# 6. Create your admin account
python manage.py createsuperuser

# 7. Run the development server
python manage.py runserver
```

Open **http://127.0.0.1:8000/** for the site and **http://127.0.0.1:8000/admin/** for the admin.

### Demo login

`seed_data` also creates a ready-to-use shopper:

| Username | Password |
|---|---|
| `demo` | `demo12345` |

---

## 4. Management commands

| Command | Purpose |
|---|---|
| `python manage.py seed_data` | Load the demo catalogue, price history and demo user |
| `python manage.py seed_data --reset` | Delete the existing catalogue first, then reload it |
| `python manage.py check_alerts` | Compare every active alert with the current lowest price and notify users |
| `python manage.py update_prices` | Simulate a seller price refresh (records history and checks alerts) |
| `python manage.py update_prices --drop` | Only lower prices — handy for demonstrating alerts live |

### Automatic alert checking

The alert check is a management command, so any scheduler can run it. On Linux/macOS, with cron
(every day at 9 am):

```cron
0 9 * * * cd /path/to/PriceDrop && /path/to/venv/bin/python manage.py check_alerts >> alerts.log 2>&1
```

On Windows use Task Scheduler with the same command. Alerts are *also* checked automatically
whenever a seller price is saved (in the admin or by `update_prices`), and users can press
**Run price check** on the notifications page.

### Email notifications (optional)

By default emails are printed to the terminal (`console.EmailBackend`). To send real email, replace
the email settings in `pricedrop/settings.py`:

```python
EMAIL_BACKEND = "django.core.mail.backends.smtp.EmailBackend"
EMAIL_HOST = "smtp.gmail.com"
EMAIL_PORT = 587
EMAIL_USE_TLS = True
EMAIL_HOST_USER = "you@gmail.com"
EMAIL_HOST_PASSWORD = "your-app-password"
```

A user receives an email only when they tick **Also email me** while setting the alert.

---

## 5. Switching to MySQL

The models use nothing SQLite-specific. In `pricedrop/settings.py` swap the `DATABASES` block for
the commented MySQL block:

```python
DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.mysql",
        "NAME": "pricedrop",
        "USER": "root",
        "PASSWORD": "",
        "HOST": "127.0.0.1",
        "PORT": "3306",
    }
}
```

Then `pip install mysqlclient`, create the schema (`CREATE DATABASE pricedrop CHARACTER SET utf8mb4;`)
and run `python manage.py migrate` again.

---

## 6. Project structure

```
PriceDrop/
├── manage.py
├── requirements.txt
├── README.md
├── SETUP_GUIDE.md                # Step-by-step setup, basic to advanced
├── REPORT.md                     # Project report
├── PRESENTATION.md               # PowerPoint outline
├── pricedrop/                    # Project configuration
│   ├── settings.py  urls.py  wsgi.py  asgi.py
├── apps/
│   ├── accounts/                 # Module 1 — auth, profile, dashboard
│   ├── products/                 # Modules 2 & 3 — catalogue and comparison
│   │   ├── management/commands/  # seed_data.py, update_prices.py
│   │   ├── templatetags/         # rupees, stars, jsonify filters
│   │   └── image_factory.py      # generates the demo product illustrations
│   ├── wishlist/                 # Module 4
│   ├── tracker/                  # Modules 5 & 6 — history and alerts
│   │   └── management/commands/  # check_alerts.py
│   ├── cart/                     # Module 7
│   └── notifications/            # Module 6 — in-app notifications
├── templates/
│   ├── base.html                 # Navigation, toasts, footer
│   ├── partials/product_card.html
│   ├── products/  accounts/  wishlist/  tracker/  cart/  notifications/  dashboard/
├── static/
│   ├── css/style.css             # Full design system
│   ├── js/main.js                # Nav, toasts, quantity, Chart.js setup
│   └── img/placeholder.svg
└── media/products/               # Product images
```

---

## 7. Database design

| Model | Key fields | Relationships |
|---|---|---|
| `User` | Django built-in | — |
| `Profile` | phone, city, email_alerts | `OneToOne → User` |
| `Category` | name, slug, icon | — |
| `Seller` | name, website, colour, rating | — |
| `Product` | name, slug, brand, description, image, mrp, rating | `FK → Category` |
| `SellerPrice` | price, url, in_stock, updated_at | `FK → Product`, `FK → Seller`, unique together |
| `PriceHistory` | price, recorded_at | `FK → Product`, `FK → Seller` |
| `PriceAlert` | target_price, email_me, is_active, triggered_at | `FK → User`, `FK → Product`, unique together |
| `Wishlist` | added_at | `FK → User`, `FK → Product`, unique together |
| `Cart` | created_at | `OneToOne → User` |
| `CartItem` | quantity (1–10) | `FK → Cart`, `FK → Product`, unique together |
| `Notification` | kind, message, is_read, created_at | `FK → User`, `FK → Product` |

Business rules live on the models: `Product.best_offer` / `lowest_price` / `discount_percent`,
`Cart.total`, `CartItem.subtotal`. Saving a `SellerPrice` records a `PriceHistory` row and runs the
alert check, so price tracking can never drift out of sync with the catalogue.

---

## 8. Sample data

* 5 categories — Mobiles, Laptops, Audio, Wearables, Home Appliances
* 3 sellers — ShopKart, MegaMart, DealBazaar
* 20 products with realistic Indian Rupee (₹) MRPs
* 60 seller prices (every product is quoted by all three sellers)
* 240 price-history records (12 weekly points per product)
* 1 demo shopper with a wishlist, alerts and notifications

Product illustrations are generated as SVG files into `media/products/` so the catalogue looks
complete without downloading any copyrighted photos. Upload real photographs through the admin at
any time — the `image` field takes over automatically.

> Seller names, websites and prices are **sample data**. Nothing is scraped from real retailers.

---

## 9. Security notes

* Passwords are hashed by Django (PBKDF2) and checked against Django's validators.
* Every state-changing action is a POST protected by a CSRF token.
* Wishlist, cart, alerts, notifications, dashboard and profile are behind `@login_required`.
* Cart items, alerts and notifications are always filtered by the logged-in user, so one account
  can never read or change another's data.
* Before deploying, set `DEBUG = False`, put a new `SECRET_KEY` in an environment variable and
  restrict `ALLOWED_HOSTS`.
