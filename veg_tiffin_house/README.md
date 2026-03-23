# Veg South Indian Restaurant Ordering System

This is a full stack Django project for a 4th semester Python submission. The restaurant brand in the app is **Annapurna Veg Tiffins**, and the system is designed like a simplified Swiggy or Zomato style ordering flow for **South Indian vegetarian tiffin items only**.

## Features

- User registration, login, logout, password hashing, and session management
- Customer role and admin role using Django authentication and `is_staff`
- Menu listing with image, name, price, category, and search
- Cart with add, increase, decrease, update, and remove actions
- Checkout flow with order summary and success confirmation
- Orders stored in database with order items and billing totals
- Custom admin dashboard to add, update, delete menu items, and view all orders
- Django admin panel for extra management
- REST API endpoints for menu, cart, checkout, and orders
- SQLite database for simple local setup

## Tech Stack

- Python
- Django
- SQLite
- HTML
- CSS
- JavaScript

## Complete Folder Structure

```text
veg_tiffin_house/
|-- .gitignore
|-- database_schema.sql
|-- manage.py
|-- README.md
|-- requirements.txt
|-- restaurant/
|   |-- admin.py
|   |-- apps.py
|   |-- context_processors.py
|   |-- forms.py
|   |-- models.py
|   |-- urls.py
|   |-- views.py
|   |-- __init__.py
|   |-- management/
|   |   |-- __init__.py
|   |   `-- commands/
|   |       |-- seed_menu.py
|   |       `-- __init__.py
|   `-- migrations/
|       |-- 0001_initial.py
|       |-- 0002_menuitem_image_url.py
|       `-- __init__.py
|-- static/
|   |-- css/
|   |   `-- styles.css
|   |-- images/
|   |   `-- menu/
|   |       |-- curd-rice.svg
|   |       |-- default-menu.svg
|   |       |-- dosa-with-chutney.svg
|   |       |-- gulab-jamun.svg
|   |       |-- idly-with-sambar-and-chutney.svg
|   |       |-- mirchi-bajji.svg
|   |       |-- pakoda-with-chilli.svg
|   |       |-- payasam.svg
|   |       |-- pulihora.svg
|   |       |-- puri-with-kurma.svg
|   |       |-- punugulu.svg
|   |       |-- samosa-with-green-chutney.svg
|   |       |-- vada-with-sambar-and-chutney.svg
|   |       `-- veg-full-meals.svg
|   `-- js/
|       `-- app.js
|-- templates/
|   |-- accounts/
|   |   |-- login.html
|   |   `-- register.html
|   |-- restaurant/
|   |   |-- admin_menu_confirm_delete.html
|   |   |-- admin_menu_form.html
|   |   |-- admin_menu_list.html
|   |   |-- admin_orders.html
|   |   |-- cart_detail.html
|   |   |-- checkout.html
|   |   |-- dashboard.html
|   |   |-- home.html
|   |   |-- menu_list.html
|   |   |-- order_detail.html
|   |   `-- order_list.html
|   `-- base.html
`-- veg_tiffin_house/
    |-- asgi.py
    |-- settings.py
    |-- urls.py
    |-- wsgi.py
    `-- __init__.py
```

## Main Database Tables

- `auth_user` for users and admin accounts
- `restaurant_customerprofile` for phone and address
- `restaurant_menuitem` for food items
- `restaurant_cart` for user cart
- `restaurant_cartitem` for cart line items
- `restaurant_order` for orders
- `restaurant_orderitem` for items inside each order
- `django_session` for session management

Full SQL reference is included in [`database_schema.sql`](database_schema.sql).

## Menu Items and Average Prices

- Idly with Sambar and Chutney: Rs. 50
- Dosa with Chutney: Rs. 70
- Vada with Sambar and Chutney: Rs. 65
- Veg Full Meals: Rs. 160
- Curd Rice: Rs. 70
- Pulihora: Rs. 75
- Puri with Kurma: Rs. 80
- Punugulu: Rs. 55
- Pakoda with Chilli: Rs. 50
- Mirchi Bajji: Rs. 45
- Samosa with Green Chutney: Rs. 40
- Gulab Jamun: Rs. 45
- Payasam: Rs. 60

## REST API Endpoints

### Public

- `GET /api/menu/`
- `GET /api/menu/<item_id>/`

### Logged In User

- `GET /api/cart/`
- `POST /api/cart/add/`
- `POST /api/cart/<cart_item_id>/update/`
- `POST /api/cart/<cart_item_id>/remove/`
- `POST /api/checkout/`
- `GET /api/orders/`
- `GET /api/orders/<order_id>/`

### Admin Only

- `GET /api/admin/orders/`

### Example POST Body for API Checkout

```json
{
  "full_name": "Ashok Kumar",
  "phone": "9876543210",
  "address": "Door No. 10-2, Main Road, Vijayawada",
  "note": "Please ring the bell",
  "payment_method": "cod"
}
```

Note: the project uses Django session authentication and CSRF protection, so POST API endpoints are easiest to test after logging in through the browser.

## Step-by-Step Setup in VS Code

1. Install Python 3.11 or later from the official Python website.
2. Open the `veg_tiffin_house` folder in VS Code.
3. Open a new terminal in VS Code.
4. Create a virtual environment.

```powershell
python -m venv .venv
```

5. Activate the virtual environment.

```powershell
.venv\Scripts\Activate.ps1
```

6. Install dependencies.

```powershell
pip install -r requirements.txt
```

7. Apply migrations to initialize the database.

```powershell
python manage.py migrate
```

8. Seed the South Indian menu items with images and prices.

```powershell
python manage.py seed_menu
```

9. Create an admin account.

```powershell
python manage.py createsuperuser
```

10. Start the Django development server.

```powershell
python manage.py runserver
```

11. Open these URLs in your browser:

- `http://127.0.0.1:8000/`
- `http://127.0.0.1:8000/accounts/register/`
- `http://127.0.0.1:8000/accounts/login/`
- `http://127.0.0.1:8000/dashboard/` for staff users
- `http://127.0.0.1:8000/admin/` for Django admin

## How to Initialize the Database

Use these commands in order:

```powershell
python manage.py migrate
python manage.py seed_menu
python manage.py createsuperuser
```

This will:

- create all tables
- insert the South Indian menu items
- create an admin user for admin login

## Demo Flow for Your Submission

1. Register a customer account.
2. Login with the customer account.
3. Browse the menu and show dish images, prices, and categories.
4. Add items to the cart and change quantities.
5. Proceed to checkout and place the order.
6. Show the order summary page.
7. Login with the admin account.
8. Open the dashboard and manage menu items.
9. View all customer orders from the admin panel.

## Important Notes

- Delivery fee is `Rs. 30` for orders below `Rs. 300`.
- GST is calculated at `5%`.
- Admin login uses the same login page as customers, but only staff users can access dashboard pages.
- The app uses Django's built-in password hashing and session system automatically.
- SQLite is the default database because it is easy to run for college submission.
- If VS Code shows `python is not recognized`, install Python first and reopen the terminal.
