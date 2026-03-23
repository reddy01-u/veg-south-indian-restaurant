# Veg South Indian Restaurant Ordering System

This repository contains a full stack Django project for a college submission based on a South Indian vegetarian restaurant ordering system.

## Project Folder

The main application is inside:

- [`veg_tiffin_house/`](veg_tiffin_house/)

## Main Features

- User registration, login, and logout
- Password hashing and session management
- Menu with South Indian vegetarian items and images
- Cart, checkout, and order summary
- Admin dashboard and menu management
- Order history and order status updates
- SQLite database
- PowerPoint presentation included

## Important Files

- [`veg_tiffin_house/README.md`](veg_tiffin_house/README.md) for full project setup
- [`veg_tiffin_house/database_schema.sql`](veg_tiffin_house/database_schema.sql) for database schema
- [`veg_tiffin_house/presentation/PPT-SOUTH INDIAN.pptx`](veg_tiffin_house/presentation/PPT-SOUTH%20INDIAN.pptx) for class presentation

## Run The Project

```powershell
cd veg_tiffin_house
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python manage.py migrate
python manage.py seed_menu
python manage.py runserver
```

Then open:

- `http://127.0.0.1:8000/`

## Note

This repository is organized with the Django project inside the `veg_tiffin_house` folder.
