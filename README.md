# 🌿 Prakriti — Natural Products E-Commerce Store

A full-stack Flask e-commerce website for selling natural products: cold-pressed oils, sattu, and stone-ground atta.

---

## Project Structure

```
nature_store/
├── run.py                   ← Start the app from here
├── requirements.txt
├── backend/
│   └── app.py               ← Flask application & all routes
├── database/
│   ├── db.py                ← DB connection helper
│   ├── schema.sql           ← Tables + sample data
│   └── store.db             ← Auto-created SQLite database
├── templates/
│   ├── base.html            ← Layout, navbar, footer
│   ├── index.html           ← Home page
│   ├── products.html        ← Product listing + filters
│   ├── product_detail.html  ← Single product page
│   ├── cart.html            ← Cart page
│   ├── login.html           ← Login form
│   ├── register.html        ← Registration form
│   └── partials/
│       └── product_card.html
├── static/
│   ├── css/
│   │   └── main.css
│   ├── js/
│   │   └── main.js
│   └── images/
│       └── *.jpg / placeholder.svg
```

---

## Setup & Run

### 1. Install Python dependencies

```bash
pip install -r requirements.txt
```

### 2. Run the app

```bash
python run.py
```

### 3. Open in browser

```
http://localhost:5000
```

The SQLite database (`database/store.db`) is created automatically on first run with all sample products pre-loaded.

---

## Features

| Feature              | Details                                          |
|----------------------|--------------------------------------------------|
| Home page            | Hero, search bar, category cards, featured items |
| Product listing      | Filter by category (oils / sattu / atta), search |
| Product detail       | Image, description, qty selector, add to cart    |
| Cart                 | Dynamic qty update, remove items, running total  |
| Authentication       | Session-based login / register / logout          |
| Responsive design    | Mobile-friendly layout                           |
| Natural UI           | Warm beige/green palette, Playfair + DM Sans     |

---

## Routes

| URL                   | Description              |
|-----------------------|--------------------------|
| `/`                   | Home page                |
| `/products`           | All products / filter    |
| `/products?category=oils` | Filter by category   |
| `/products?q=sattu`   | Search                   |
| `/product/<id>`       | Product detail           |
| `/cart`               | Cart page (login needed) |
| `/add-to-cart`        | POST — add item          |
| `/update-cart`        | POST — change quantity   |
| `/remove-from-cart`   | POST — remove item       |
| `/login`              | Login                    |
| `/register`           | Register                 |
| `/logout`             | Logout                   |
| `/api/products`       | JSON API endpoint        |

---

## Tech Stack

- **Backend**: Python 3.10+, Flask 2.3+
- **Database**: SQLite (via Python's built-in `sqlite3`)
- **Frontend**: HTML5, CSS3, Vanilla JavaScript
- **Fonts**: Playfair Display + DM Sans (Google Fonts CDN)
- **No external CSS/JS frameworks**
