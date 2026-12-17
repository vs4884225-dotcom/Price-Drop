# Project Report

## PriceDrop — Smart Online Shopping & Price Tracking System Using Python and Django

---

### 1. Introduction

Online shoppers in India routinely buy the same product at very different prices depending on which
website they happen to open, and on which day. Prices move constantly, discounts appear and vanish,
and there is no simple way to know whether today's price is a good one.

**PriceDrop** is a web application that solves this. It keeps one catalogue of products, stores the
price every seller quotes for each of them, remembers how those prices have moved over the last
twelve weeks, and lets a shopper say "tell me when this costs ₹25,000 or less". When the target is
reached the shopper gets a notification — in the app and, optionally, by email.

### 2. Objectives

1. Let users browse and search a product catalogue with categories, filters and sorting.
2. Show every seller's price for a product and highlight the best available deal.
3. Record price history and display it as an interactive chart with meaningful statistics.
4. Let users maintain a wishlist and set a target price per product.
5. Generate notifications automatically when a target price is reached.
6. Provide a shopping cart that totals the lowest available prices.
7. Give an administrator full control over products, sellers, prices and users.
8. Deliver all of this behind a clean, responsive, professional interface.

### 3. Scope

PriceDrop is a price-comparison platform, not a retailer. It does not process payments; the cart
summarises what the user intends to buy and links out to each seller's own website to complete the
purchase. Seller prices are sample data entered through the admin or loaded by a management
command — no website is scraped, which keeps the project both legal and reproducible.

### 4. Technology used

| Layer | Technology | Why |
|---|---|---|
| Programming language | Python 3 | Readable, large standard library, the project's core requirement |
| Web framework | Django 5/6 | Batteries included: ORM, auth, admin, forms, templates, CSRF protection |
| Markup & styling | HTML5, CSS3 | Full control of the interface with no front-end framework |
| Interactivity | Vanilla JavaScript | Mobile navigation, toasts, quantity controls, chart setup |
| Charts | Chart.js 4 | Lightweight, responsive, interactive line and bar charts |
| Icons | Font Awesome 6 | Consistent, recognisable iconography |
| Database | SQLite (MySQL-compatible) | Zero configuration for development, portable to MySQL |

### 5. System architecture

PriceDrop follows Django's **MTV (Model–Template–View)** pattern, split into six focused apps:

```
Browser  ──HTTP──►  URLconf  ──►  View  ──►  Model  ──►  Database
   ▲                                │
   └──────── rendered Template ◄────┘
```

| App | Responsibility |
|---|---|
| `accounts` | Registration, login/logout, profile, user dashboard |
| `products` | Categories, sellers, products, seller prices, search, comparison |
| `wishlist` | Saved products per user |
| `tracker` | Price history, price alerts, the alert engine |
| `cart` | Cart and cart items |
| `notifications` | In-app notification feed |

Cross-cutting behaviour lives in two places: `apps/tracker/services.py` holds the alert engine, and
two context processors publish the navigation counters and category list to every template.

### 6. Modules in detail

**Module 1 — User authentication.** Registration extends Django's `UserCreationForm` with a name
and a unique email. Passwords are hashed with PBKDF2 and validated for length, commonness and
similarity to the username. A `Profile` row (phone, city, email preference) is created
automatically by a `post_save` signal. Protected pages use the `@login_required` decorator.

**Module 2 — Product management.** `Category`, `Seller`, `Product` and `SellerPrice` model the
catalogue. Slugs are generated automatically and de-duplicated. The listing page supports keyword
search across name, brand, description and category; filters by category, seller and price range;
five sort orders; and pagination at nine products per page.

**Module 3 — Price comparison.** `Product.best_offer` returns the cheapest in-stock quote, and the
comparison page tabulates every seller with the extra cost versus the best deal, the saving versus
MRP, stock status and an outbound purchase link. A bar chart visualises the spread.

**Module 4 — Wishlist.** A unique `(user, product)` pair prevents duplicates. The wishlist page
shows the best price and seller for each saved product, lets the user set a target price inline and
totals the potential savings.

**Module 5 — Price history tracker.** Every time a `SellerPrice` is saved, the model's `save()`
method records the new lowest price in `PriceHistory` — so history can never be forgotten. The
history page renders a Chart.js line graph plus the lowest, highest and average recorded prices, a
trend badge and a "good time to buy?" verdict based on the twelve-week average.

**Module 6 — Price-drop alerts.** A `PriceAlert` stores the user's target. `check_alerts()` compares
every active alert with the current lowest price; when the target is met it creates a
`Notification`, optionally sends an email, and marks the alert as triggered so the user is not
notified twice. The check runs (a) automatically on every price save, (b) from the
`check_alerts` management command for cron/Task Scheduler, and (c) on demand from a button in the
interface.

**Module 7 — Shopping cart.** One cart per user. Quantities are validated between 1 and 10,
subtotals use the current lowest price, and the summary shows total MRP, best-price total and the
saving. Checkout deliberately links out to the seller instead of taking a payment.

**Module 8 — Admin dashboard.** Every model is registered with searchable, filterable list views.
Seller prices are editable inline on the product page and directly in the list view, categories and
sellers show product/offer counts, and the alert admin has a "Run the price-drop check now" action.

### 7. Database design

Eleven models with eleven relationships. Referential integrity is enforced in the database:
`Product.category` uses `PROTECT` so a category in use cannot be deleted, while user-owned rows
cascade when the account is removed. Three `unique_together` constraints stop duplicate seller
prices, duplicate wishlist entries and duplicate alerts. Monetary fields are `DecimalField` — never
`FloatField` — so rupee amounts stay exact.

### 8. User interface design

The interface uses a single design system defined in one stylesheet: a white canvas, dark-navy
structure, a blue accent, 16-pixel rounded corners, soft layered shadows and a 6-level type scale.
Product cards, statistic tiles and tables share the same card surface, so every page reads as one
product. The layout is responsive down to 380 pixels: the navigation collapses behind a menu
button, grids reflow from four columns to one and tables scroll horizontally rather than breaking.
Feedback is never silent — every action produces a toast message that fades away on its own.

### 9. Testing

The application was verified end to end with Django's test client:

* All fourteen pages return HTTP 200 for the relevant user type.
* Protected pages redirect anonymous visitors to the login page.
* Registration, login, logout and profile editing work, with validation errors shown in place.
* Wishlist toggle, cart add/update/remove/clear, alert set/remove, notification read/delete and the
  manual price check all complete and redirect correctly.
* All ten admin screens load, including the product change form with inline seller prices.
* `seed_data`, `check_alerts` and `update_prices` run cleanly, and `manage.py check` reports no issues.

### 10. Limitations and future scope

The current build uses sample seller data. Natural extensions are an official retailer API
integration, Celery for background price refreshes instead of cron, browser push notifications,
product reviews, a recommendation engine based on wishlist overlap, and a REST API so a mobile app
can reuse the same backend.

### 11. Conclusion

PriceDrop delivers all eight required modules as a working Django application: authentication,
catalogue, multi-seller comparison, wishlist, price history, automated drop alerts, a shopping cart
and a complete admin dashboard — presented through a responsive interface built with nothing more
than HTML, CSS and JavaScript. It demonstrates practical use of Django's ORM, forms, authentication,
template system, management commands and admin, together with front-end data visualisation.
