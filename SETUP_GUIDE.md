# PriceDrop — Setup Guide (Basic → Advanced)

**PriceDrop — Smart Online Shopping & Price Tracking System (Python + Django)**

This guide takes you from a completely empty computer to a running application, and then on to the
advanced things: MySQL, automatic price alerts, email notifications and deployment.

Read **Part 1** if you have never used Python or Django before. If Python is already installed, you
can jump straight to **Part 2**.

---

## Contents

| Part | What it covers |
|---|---|
| 1 | Installing Python (Windows / macOS / Linux) |
| 2 | Getting the project onto your computer |
| 3 | Creating a virtual environment |
| 4 | Installing the project's packages |
| 5 | Setting up the database |
| 6 | Loading the sample data |
| 7 | Creating your admin account |
| 8 | Running the website |
| 9 | Taking a tour (what to click first) |
| 10 | Everyday commands you will use |
| 11 | Advanced — demonstrating a live price-drop alert |
| 12 | Advanced — automatic alert checks (cron / Task Scheduler) |
| 13 | Advanced — real email notifications |
| 14 | Advanced — switching from SQLite to MySQL |
| 15 | Advanced — adding your own products and images |
| 16 | Advanced — preparing for deployment |
| 17 | Troubleshooting — every common error and its fix |

---

# PART 1 — Install Python

You need **Python 3.10 or newer**.

### Check whether you already have it

Open a terminal and type:

* **Windows** — press `Win + R`, type `cmd`, press Enter, then run:
  ```cmd
  python --version
  ```
* **macOS / Linux** — open Terminal and run:
  ```bash
  python3 --version
  ```

If you see something like `Python 3.12.4`, you are done — go to Part 2.

### Windows

1. Go to <https://www.python.org/downloads/> and click the big yellow **Download Python** button.
2. Run the installer.
3. **Very important:** tick the box **"Add python.exe to PATH"** at the bottom of the first screen
   before clicking Install. If you miss this, Windows will not find the `python` command.
4. Click **Install Now** and wait.
5. Close and reopen the Command Prompt, then check: `python --version`

### macOS

The easiest way is Homebrew. If you do not have Homebrew, install it first from <https://brew.sh>.

```bash
brew install python
python3 --version
```

Or download the installer from <https://www.python.org/downloads/macos/> and run it.

### Linux (Ubuntu / Debian)

```bash
sudo apt update
sudo apt install python3 python3-pip python3-venv
python3 --version
```

> **Note on the command name.** On Windows the command is usually `python`. On macOS and Linux it
> is usually `python3`. Throughout this guide I write `python3` — Windows users should type
> `python` instead. The same applies to `pip3` / `pip`.

---

# PART 2 — Get the project onto your computer

You received a zip file called **`PriceDrop.zip`**.

1. Move it somewhere easy to find — your Desktop or Documents folder.
2. Unzip it:
   * **Windows** — right-click the file → **Extract All…** → **Extract**
   * **macOS** — double-click the file
   * **Linux** — `unzip PriceDrop.zip`
3. You now have a folder called **`PriceDrop`**. Open a terminal **inside that folder**:
   * **Windows** — open the folder in File Explorer, click the address bar, type `cmd`, press Enter
   * **macOS** — right-click the folder → Services → **New Terminal at Folder**
   * **Any system** — use `cd`, for example:
     ```bash
     cd ~/Desktop/PriceDrop
     ```

### Check you are in the right place

Run `dir` (Windows) or `ls` (macOS/Linux). You should see **`manage.py`** in the list. Every
command in this guide must be run from this folder — the one containing `manage.py`.

---

# PART 3 — Create a virtual environment

A virtual environment is a private box of Python packages for this project only, so it cannot
clash with anything else on your computer. You create it once.

**Windows**
```cmd
python -m venv venv
venv\Scripts\activate
```

**macOS / Linux**
```bash
python3 -m venv venv
source venv/bin/activate
```

When it works, your prompt gets a `(venv)` prefix:

```
(venv) C:\Users\You\Desktop\PriceDrop>
```

> **Remember:** every time you open a new terminal to work on this project, run the `activate`
> command again. Everything below assumes `(venv)` is showing.
>
> To leave the virtual environment, type `deactivate`.

---

# PART 4 — Install the project's packages

```bash
pip install -r requirements.txt
```

This installs **Django** (the web framework) and **Pillow** (image handling). It takes under a
minute. You will see a line ending in `Successfully installed Django-… Pillow-…`.

Check it worked:

```bash
python3 -m django --version
```

---

# PART 5 — Set up the database

PriceDrop uses **SQLite**, which needs no installation — it is just a file called `db.sqlite3`
that Django creates for you.

```bash
python3 manage.py makemigrations
python3 manage.py migrate
```

`makemigrations` turns the models into database instructions; `migrate` runs them. You will see a
list of `Applying …  OK` lines. A new `db.sqlite3` file now exists in the folder.

> `makemigrations` will say **"No changes detected"** — that is correct, not an error. The
> migration files already ship with the project; the step is there for when *you* change a model
> later. The important command is `migrate`.

---

# PART 6 — Load the sample data

```bash
python3 manage.py seed_data
```

This fills the empty database with:

* 5 categories — Mobiles, Laptops, Audio, Wearables, Home Appliances
* 3 sellers — ShopKart, MegaMart, DealBazaar
* 20 products with realistic ₹ prices
* 60 seller prices (every product quoted by all three sellers)
* 240 price-history records (12 weekly points per product)
* Product illustrations, written into `media/products/`
* A demo shopper account

You will see a confirmation line:

```
Demo shopper created — username: demo / password: demo12345
Seeded 5 categories, 3 sellers, 20 products, 60 seller prices and 240 price-history records.
```

> If you ever want a clean catalogue again, run `python3 manage.py seed_data --reset`.

---

# PART 7 — Create your admin account

```bash
python3 manage.py createsuperuser
```

It asks three questions:

* **Username** — anything, e.g. `admin`
* **Email address** — anything, e.g. `admin@pricedrop.local`
* **Password** — type it twice. **The screen stays blank while you type — this is normal**, the
  characters are hidden. If it warns the password is too short or too common, you can type `y` to
  use it anyway on your own machine.

---

# PART 8 — Run the website

```bash
python3 manage.py runserver
```

You will see:

```
Starting development server at http://127.0.0.1:8000/
Quit the server with CONTROL-C.
```

Open **<http://127.0.0.1:8000/>** in your browser. PriceDrop is live.

| Address | What it is |
|---|---|
| <http://127.0.0.1:8000/> | The website |
| <http://127.0.0.1:8000/admin/> | The admin dashboard (log in with the superuser you just made) |

**Demo shopper login:** username `demo`, password `demo12345`

> **Leave this terminal open** — it is the running server. To stop it, click the terminal and press
> `Ctrl + C`. To use other commands while the server runs, open a second terminal, `cd` into the
> project and activate the virtual environment there too.
>
> **Port already in use?** Run it somewhere else: `python3 manage.py runserver 8080`, then open
> <http://127.0.0.1:8080/>.

---

# PART 9 — Take a tour

A suggested five-minute walkthrough, which also works well as a demo for a viva:

1. **Home page** — the hero shows today's biggest drops; scroll to the category grid and the
   product cards.
2. **Search** — type `laptop` in the top search bar. Then open **All Products** and try the
   category, seller, price-range and sort filters.
3. **A product page** — click any product. You get the best price, the saving versus MRP, the
   seller comparison table and a mini price-history chart.
4. **Compare** — click **Compare sellers**. Every seller is listed with how much extra they charge
   versus the best deal, plus a bar chart of the spread.
5. **Price history** — click **View price history**. An interactive twelve-week line chart with the
   lowest, highest and average price, and a "good time to buy?" verdict.
6. **Log in as `demo`** — now the heart and cart icons work. Add a few products to the wishlist and
   the cart.
7. **Set an alert** — on any product, type a target price and click **Set alert**.
8. **Dashboard** — the top navigation has **Dashboard**: statistics, a wishlist chart, your alerts
   and recent notifications.
9. **Admin** — log in at `/admin/`, open **Products**, change a seller price and save. The price
   history updates itself and any matching alert fires immediately.

---

# PART 10 — Everyday commands

Run these from the project folder with `(venv)` active.

| Command | What it does |
|---|---|
| `python3 manage.py runserver` | Start the website |
| `python3 manage.py runserver 8080` | Start it on a different port |
| `python3 manage.py createsuperuser` | Create another admin user |
| `python3 manage.py seed_data` | Load / top up the sample catalogue |
| `python3 manage.py seed_data --reset` | Wipe the catalogue and reload it fresh |
| `python3 manage.py check_alerts` | Check every alert against current prices and notify users |
| `python3 manage.py update_prices` | Simulate a seller price refresh (up or down) |
| `python3 manage.py update_prices --drop` | Simulate a refresh that only lowers prices |
| `python3 manage.py makemigrations` + `migrate` | Apply model changes to the database |
| `python3 manage.py check` | Verify the project has no configuration errors |

---

# PART 11 — Advanced: demonstrate a live price-drop alert

This is the single best thing to show off. It proves the whole tracking engine works.

1. Log in as `demo` (or your own account).
2. Open any product — note its current lowest price, say **₹26,960**.
3. Set an alert with a target **slightly above** that price, e.g. **₹27,500**. Tick *Also email me*
   if you want to see the email too.
4. Open a **second terminal**, `cd` into the project, activate the virtual environment and run:
   ```bash
   python3 manage.py check_alerts
   ```
   It prints `Price check complete: 1 alert(s) triggered.`
5. Back in the browser, the bell icon in the navigation now shows a red badge. Open
   **Notifications** — your price-drop message is there.

**Variation — let the prices move on their own.** Set a target *below* the current price, then run:

```bash
python3 manage.py update_prices --drop
```

Every seller price falls by a few percent, new price-history points are recorded, and any alert
whose target is now met fires automatically.

**Variation — from the admin.** Open a product in the admin, lower one seller's price below
someone's target and save. The alert fires on save, with no command needed.

There is also a **Run price check** button on the Notifications page and on My Alerts, which does
exactly the same thing from the browser.

---

# PART 12 — Advanced: automatic alert checks

In real life nobody runs a command by hand. The check is a management command precisely so your
operating system can run it on a schedule.

### macOS / Linux — cron

Find your full paths first:

```bash
pwd                 # e.g. /Users/you/Desktop/PriceDrop
which python3       # with (venv) active, e.g. /Users/you/Desktop/PriceDrop/venv/bin/python3
```

Then open the crontab:

```bash
crontab -e
```

Add this line to run the check every day at 9 am (use your own paths):

```cron
0 9 * * * cd /Users/you/Desktop/PriceDrop && /Users/you/Desktop/PriceDrop/venv/bin/python3 manage.py check_alerts >> alerts.log 2>&1
```

Every hour instead: `0 * * * *`. Every 15 minutes: `*/15 * * * *`.

### Windows — Task Scheduler

1. Open **Task Scheduler** → **Create Basic Task**.
2. Name it `PriceDrop alert check`, choose **Daily**, set the time.
3. Action: **Start a program**.
   * **Program/script:** `C:\Users\You\Desktop\PriceDrop\venv\Scripts\python.exe`
   * **Add arguments:** `manage.py check_alerts`
   * **Start in:** `C:\Users\You\Desktop\PriceDrop`
4. Finish, then right-click the task and choose **Run** to test it.

### What to say about it

Alerts are checked in three ways, so nothing is ever missed:

1. **Automatically on every price change** — `SellerPrice.save()` records history and runs the check.
2. **On a schedule** — the `check_alerts` command via cron or Task Scheduler.
3. **On demand** — the *Run price check* button in the interface.

---

# PART 13 — Advanced: real email notifications

Out of the box, emails are *printed into the terminal* instead of being sent. That is deliberate —
it lets you demonstrate the feature with no account setup. Set an alert with **Also email me**
ticked, trigger it, and the full email appears in the terminal running the server.

To send real email, open **`pricedrop/settings.py`**, find the email block at the bottom and
replace it with:

```python
EMAIL_BACKEND = "django.core.mail.backends.smtp.EmailBackend"
EMAIL_HOST = "smtp.gmail.com"
EMAIL_PORT = 587
EMAIL_USE_TLS = True
EMAIL_HOST_USER = "youraddress@gmail.com"
EMAIL_HOST_PASSWORD = "your-16-character-app-password"
DEFAULT_FROM_EMAIL = "PriceDrop <youraddress@gmail.com>"
```

**Gmail will not accept your normal password.** You need an App Password:

1. Turn on 2-Step Verification at <https://myaccount.google.com/security>.
2. Go to <https://myaccount.google.com/apppasswords>.
3. Create an app password, and paste the 16-character code into `EMAIL_HOST_PASSWORD`.

Restart the server and test from a terminal:

```bash
python3 manage.py shell
```
```python
from django.core.mail import send_mail
send_mail("Test", "It works", None, ["yourfriend@example.com"])
```

> **Never commit a real password to GitHub.** Read it from an environment variable instead:
> `EMAIL_HOST_PASSWORD = os.environ.get("EMAIL_PASSWORD", "")`

---

# PART 14 — Advanced: switch from SQLite to MySQL

The models use nothing SQLite-specific, so the switch is three steps.

**1. Create the database.** In MySQL Workbench or the `mysql` client:

```sql
CREATE DATABASE pricedrop CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
```

**2. Install the driver.**

```bash
pip install mysqlclient
```

If that fails to build on Windows, use `pip install mysql-connector-python` and set the engine to
`mysql.connector.django` instead. On Ubuntu you may first need
`sudo apt install python3-dev default-libmysqlclient-dev build-essential`.

**3. Point Django at it.** In `pricedrop/settings.py`, comment out the SQLite `DATABASES` block and
uncomment the MySQL one just below it, filling in your own password:

```python
DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.mysql",
        "NAME": "pricedrop",
        "USER": "root",
        "PASSWORD": "your-mysql-password",
        "HOST": "127.0.0.1",
        "PORT": "3306",
    }
}
```

Then rebuild the data in the new database:

```bash
python3 manage.py migrate
python3 manage.py createsuperuser
python3 manage.py seed_data
```

> Switching databases does **not** carry your old data across. If you want to move it, export first
> with `python3 manage.py dumpdata > data.json`, switch, migrate, then
> `python3 manage.py loaddata data.json`.

---

# PART 15 — Advanced: add your own products and images

### Through the admin (recommended)

1. Go to <http://127.0.0.1:8000/admin/> and log in.
2. **Categories → Add** if you need a new category. The *icon* field takes a Font Awesome class
   name such as `fa-camera` — browse them at <https://fontawesome.com/icons>.
3. **Sellers → Add** for a new seller. *Colour* is a hex code like `#1d4ed8`, used for the dot
   beside the seller's name.
4. **Products → Add.** Fill in the name, category, brand, description and MRP, and upload an image.
   Leave the slug blank and Django fills it in from the name.
5. Scroll to **Seller prices** at the bottom of the same page and add a price per seller, each with
   its purchase link. Save.
6. That is it — the moment you save, a price-history point is recorded and matching alerts fire.

### Images

Uploaded images land in `media/products/`. Any product without an image gets a generated
illustration instead, so the catalogue never looks broken. Square images of about 800×800 pixels
look best in the product cards.

### Adding many products at once

Edit the `PRODUCTS` list near the top of
`apps/products/management/commands/seed_data.py` — each row is
`(name, category, brand, MRP, rating, description)` — then run `python3 manage.py seed_data`.
Existing products are updated rather than duplicated.

---

# PART 16 — Advanced: preparing for deployment

The development server (`runserver`) is for your own machine only. Before putting PriceDrop on a
real host, change these things.

**1. Turn off debug mode and lock down the host.** In `pricedrop/settings.py`:

```python
import os

DEBUG = False
ALLOWED_HOSTS = ["yourdomain.com", "www.yourdomain.com"]
SECRET_KEY = os.environ.get("DJANGO_SECRET_KEY", "fallback-only-for-development")
```

Generate a fresh secret key:

```bash
python3 -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"
```

**2. Collect the static files.** Add to settings:

```python
STATIC_ROOT = BASE_DIR / "staticfiles"
```

then run:

```bash
python3 manage.py collectstatic
```

With `DEBUG = False` Django stops serving static and media files itself — your web server (Nginx,
Apache) or a package like WhiteNoise has to do it.

**3. Use a real server, not `runserver`.**

```bash
pip install gunicorn
gunicorn pricedrop.wsgi:application --bind 0.0.0.0:8000
```

Put Nginx in front of Gunicorn to handle HTTPS and static files.

**4. Run the pre-flight check.**

```bash
python3 manage.py check --deploy
```

It lists every security setting worth enabling (`SECURE_SSL_REDIRECT`, `SESSION_COOKIE_SECURE`,
`CSRF_COOKIE_SECURE` and friends).

**5. Schedule `check_alerts`** on the server as described in Part 12, so alerts keep working.

Free and cheap hosts that suit this project: **PythonAnywhere** (easiest for a Django beginner),
**Railway**, **Render**, or any small VPS.

---

# PART 17 — Troubleshooting

### `python: command not found` / `'python' is not recognized`
Python is not installed, or not on your PATH. On Windows, reinstall and tick **Add python.exe to
PATH**. On macOS/Linux, try `python3` instead of `python`.

### `No module named django`
The virtual environment is not active, or the packages were never installed. Run the `activate`
command for your system (Part 3) — check for `(venv)` in the prompt — then
`pip install -r requirements.txt`.

### `can't open file 'manage.py': No such file or directory`
You are in the wrong folder. `cd` into the folder that contains `manage.py` and try again.

### `Error: That port is already in use.`
Something else is on port 8000 — often an earlier server you forgot to stop. Either use another
port, `python3 manage.py runserver 8080`, or stop the old one:
* **Windows:** `netstat -ano | findstr :8000` then `taskkill /PID <number> /F`
* **macOS/Linux:** `lsof -ti:8000 | xargs kill`

### `no such table: products_product`
The migrations were never applied. Run `python3 manage.py migrate`, then
`python3 manage.py seed_data`.

### The site loads but looks completely unstyled
The CSS did not load. Confirm `DEBUG = True` in `pricedrop/settings.py` for local use, that
`static/css/style.css` exists, and refresh with `Ctrl + F5` to bypass the browser cache.

### Icons are missing and charts do not appear
Font Awesome and Chart.js come from a CDN, so **the first load of each page needs an internet
connection**. The site still works offline — it just loses the icons and graphs. The browser cache
keeps them available afterwards.

### `CSRF verification failed`
Your session expired or cookies are blocked. Refresh the page, allow cookies for `127.0.0.1` and
log in again.

### `UNIQUE constraint failed` when adding a seller price
That seller already has a price for that product. Edit the existing row instead of adding a second
one — each product may have only one price per seller.

### Pillow fails to install
Upgrade pip first: `pip install --upgrade pip setuptools wheel`, then retry. On Ubuntu you may need
`sudo apt install python3-dev libjpeg-dev zlib1g-dev`.

### I broke the database and want to start over
Delete `db.sqlite3`, then:
```bash
python3 manage.py migrate
python3 manage.py createsuperuser
python3 manage.py seed_data
```
Nothing else is lost — the code never changes.

### I forgot the admin password
```bash
python3 manage.py changepassword yourusername
```

---

## Quick reference card

```bash
cd PriceDrop                             # 1. enter the folder
python3 -m venv venv                     # 2. create the environment   (once)
source venv/bin/activate                 #    macOS/Linux — every session
venv\Scripts\activate                    #    Windows     — every session
pip install -r requirements.txt          # 3. install packages         (once)
python3 manage.py migrate                # 4. build the database       (once)
python3 manage.py seed_data              # 5. load sample data         (once)
python3 manage.py createsuperuser        # 6. make an admin            (once)
python3 manage.py runserver              # 7. start the site           (every time)
```

Then open <http://127.0.0.1:8000/> — and log in as `demo` / `demo12345`.

Further reading: **README.md** for the feature list and project structure, **REPORT.md** for the
written project report, **PRESENTATION.md** for the slide outline.
