# PowerPoint Presentation Outline
## PriceDrop — Smart Online Shopping & Price Tracking System

Suggested deck: **15 slides**, navy-and-blue theme matching the application.

---

### Slide 1 — Title
* PriceDrop — Smart Online Shopping & Price Tracking System Using Python and Django
* Your name, roll number, course, college, guide's name, date
* Visual: the home-page hero screenshot

### Slide 2 — Problem Statement
* The same product sells at very different prices across websites
* Prices change daily; shoppers have no memory of what "cheap" looks like
* Deals are missed because nobody can watch a price all day
* Result: people regularly overpay

### Slide 3 — Proposed Solution
* One catalogue, every seller's price side by side
* Twelve weeks of recorded price history per product
* "Tell me when it costs ₹X" — automatic drop alerts
* Wishlist + cart that always price at the lowest available offer

### Slide 4 — Objectives
* The eight numbered objectives from the project report

### Slide 5 — Technology Stack
* Backend: Python 3, Django 5/6
* Frontend: HTML5, CSS3, vanilla JavaScript
* Charts: Chart.js 4 · Icons: Font Awesome 6
* Database: SQLite (MySQL-compatible schema)
* Visual: simple stack diagram

### Slide 6 — System Architecture
* Django MTV diagram: Browser → URLconf → View → Model → Database → Template
* The six apps: accounts, products, wishlist, tracker, cart, notifications

### Slide 7 — Database Design
* ER diagram of the eleven models
* Highlight: Product → SellerPrice → Seller, and Product → PriceHistory
* Note the three unique-together constraints

### Slide 8 — Module Overview
* A table of the eight modules and one line of description each

### Slide 9 — Home Page & Catalogue
* Screenshots: hero, category grid, product cards
* Point out search, filters, sorting and pagination

### Slide 10 — Price Comparison
* Screenshot of the comparison page
* Lowest price highlighted, extra cost vs best, saving vs MRP, purchase links

### Slide 11 — Price History Tracking
* Screenshot of the Chart.js line graph
* Lowest / highest / average statistics and the "good time to buy?" verdict

### Slide 12 — Price-Drop Alerts & Notifications
* How an alert flows: target set → price saved → `check_alerts()` → notification (+ optional email)
* Mention the three triggers: on save, scheduled command, manual button
* Screenshot of the notifications page

### Slide 13 — User Dashboard, Wishlist & Cart
* Screenshots of the dashboard statistics, wishlist table and cart summary

### Slide 14 — Admin Dashboard
* Screenshot of the Django admin product page with inline seller prices
* What the admin can manage: products, categories, sellers, prices, history, alerts, users

### Slide 15 — Testing, Future Scope & Conclusion
* Testing summary: all pages, all actions, all admin screens verified
* Future scope: retailer APIs, Celery, push notifications, reviews, REST API
* Closing line: a complete, working Django application that helps people stop overpaying
* Thank you / Questions

---

### Presentation tips
* Keep roughly six bullet points per slide, five words per bullet where possible.
* Use real screenshots rather than mock-ups — the running application is the strongest evidence.
* Keep a live demo ready: log in as `demo`, set a target price above the current price, then run
  `python manage.py check_alerts` in a terminal and refresh the notifications page.
