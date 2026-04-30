# 🛒 GreenCart — Full-Stack Grocery Delivery App

A full-featured grocery delivery web application inspired by BigBasket/Instamart, built with **React** (frontend) and **Django REST Framework** (backend).

---

## 🚀 Quick Start

### Prerequisites
- Python 3.10+
- Node.js 18+
- npm 9+

---

## Backend Setup

```bash
cd backend

# Install Python dependencies
pip install django djangorestframework djangorestframework-simplejwt django-cors-headers Pillow django-filter

# Run migrations
python manage.py migrate

# Seed sample data (categories, products, coupons, users)
python manage.py seed_data

# Start the development server
python manage.py runserver
```

Backend runs at: **http://localhost:8000**

Django Admin: **http://localhost:8000/admin** (admin / admin123)

---

## Frontend Setup

```bash
cd frontend

# Install dependencies
npm install

# Start the development server
npm start
```

Frontend runs at: **http://localhost:3000**

---

## 🔑 Demo Accounts

| Role  | Username   | Password  |
|-------|------------|-----------|
| User  | testuser   | test123   |
| Admin | admin      | admin123  |

---

## 🗄️ MySQL Setup (Optional)

By default the app uses SQLite for easy setup. To switch to MySQL:

1. Install mysqlclient: `pip install mysqlclient`
2. Create a MySQL database: `CREATE DATABASE greencart_db CHARACTER SET utf8mb4;`
3. Update `backend/backend/settings.py`:

```python
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.mysql',
        'NAME': 'greencart_db',
        'USER': 'root',
        'PASSWORD': 'your_password',
        'HOST': 'localhost',
        'PORT': '3306',
    }
}
```

4. Re-run migrations: `python manage.py migrate`
5. Re-seed data: `python manage.py seed_data`

---

## 📁 Project Structure

```
project/
├── backend/
│   ├── backend/          # Django project settings & URLs
│   ├── users/            # Auth, profiles, addresses
│   ├── products/         # Products, categories, wishlist, coupons
│   ├── cart/             # Shopping cart
│   ├── orders/           # Order management
│   └── manage.py
│
└── frontend/
    └── src/
        ├── components/   # Navbar, ProductCard, Footer
        ├── context/      # AuthContext, CartContext, WishlistContext
        ├── pages/        # All page components
        └── services/     # api.js (Axios client)
```

---

## 🌐 API Endpoints

| Method | Endpoint                        | Description                  | Auth     |
|--------|---------------------------------|------------------------------|----------|
| POST   | /api/auth/register/             | Register new user            | Public   |
| POST   | /api/auth/login/                | Login, get JWT tokens        | Public   |
| POST   | /api/auth/token/refresh/        | Refresh access token         | Public   |
| GET    | /api/auth/profile/              | Get user profile             | Required |
| PATCH  | /api/auth/profile/              | Update profile               | Required |
| GET    | /api/auth/addresses/            | List addresses               | Required |
| POST   | /api/auth/addresses/            | Add address                  | Required |
| DELETE | /api/auth/addresses/<id>/       | Delete address               | Required |
| GET    | /api/products/                  | List products (filterable)   | Public   |
| GET    | /api/products/<id>/             | Product detail               | Public   |
| GET    | /api/products/featured/         | Featured products            | Public   |
| GET    | /api/products/categories/       | All categories               | Public   |
| GET    | /api/products/search-suggestions/ | Live search               | Public   |
| GET    | /api/products/wishlist/         | Get wishlist                 | Required |
| POST   | /api/products/wishlist/         | Toggle wishlist item         | Required |
| POST   | /api/products/coupons/validate/ | Validate coupon code         | Required |
| GET    | /api/cart/                      | Get cart with totals         | Required |
| POST   | /api/cart/                      | Add item to cart             | Required |
| PUT    | /api/cart/<id>/                 | Update item quantity         | Required |
| DELETE | /api/cart/<id>/                 | Remove item from cart        | Required |
| DELETE | /api/cart/clear/                | Clear entire cart            | Required |
| GET    | /api/orders/                    | User's order history         | Required |
| GET    | /api/orders/<id>/               | Order detail                 | Required |
| POST   | /api/orders/place/              | Place order from cart        | Required |
| POST   | /api/orders/<id>/cancel/        | Cancel order                 | Required |
| GET    | /api/orders/admin/              | All orders (admin)           | Admin    |
| PATCH  | /api/orders/admin/<id>/         | Update order status (admin)  | Admin    |

### Query Parameters for /api/products/
- `search=tomato` — full-text search
- `category=1` — filter by category ID
- `category_slug=vegetables` — filter by slug
- `min_price=10&max_price=100` — price range
- `is_featured=true` — featured only
- `is_organic=true` — organic only
- `ordering=price` or `-price`, `-rating`, `-created_at`
- `page=2` — pagination (12 per page)

---

## ✨ Features

### User
- JWT authentication (register, login, token refresh)
- Profile management with phone number
- Multiple delivery addresses with default selection

### Shopping
- Browse by category with emoji icons
- Product grid with discount badges, organic labels, ratings
- Live search suggestions (debounced, 300ms)
- Filters: category, price range, featured, organic
- Sort by price, rating, newest
- Pagination (12 per page)

### Product Detail
- Full product info with quantity selector
- Related products from same category
- Wishlist toggle

### Cart
- Add/remove/update quantities
- Persists in backend (logged in) or localStorage (guest)
- Free delivery progress bar (free above ₹499)
- Real-time subtotal calculation

### Checkout
- Select saved address or add new one
- 4 payment methods (COD, Card, UPI, Wallet) — mock
- Coupon code validation
- Order notes

### Orders
- Full order history with status
- Status timeline (Pending → Confirmed → Processing → Shipped → Delivered)
- Cancel pending orders

### Wishlist
- Toggle products in/out of wishlist
- Add to cart directly from wishlist

### Admin Panel
- Dashboard with stats (products, categories, orders, revenue)
- Add/edit/delete products
- View all categories
- Manage all orders with status dropdown

---

## 🎟️ Sample Coupon Codes

| Code       | Type    | Value | Min Order | Max Discount |
|------------|---------|-------|-----------|--------------|
| WELCOME10  | 10% off | 10%   | ₹200      | ₹100         |
| FLAT50     | Flat    | ₹50   | ₹500      | —            |
| FRESH20    | 20% off | 20%   | ₹300      | ₹150         |

---

## 🛠️ Tech Stack

**Frontend:** React 18, React Router v6, Axios, React Toastify, CSS3 (custom, no UI library)

**Backend:** Django 4, Django REST Framework, SimpleJWT, django-cors-headers, django-filter

**Database:** SQLite (dev) / MySQL (production)
