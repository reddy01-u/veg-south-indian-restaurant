-- Kitchen Delight - Veg South Indian Restaurant Ordering System
-- SQLite schema reference for the main application tables.
-- Users are stored in Django's built-in auth_user table.

CREATE TABLE auth_user (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    password VARCHAR(128) NOT NULL,
    last_login DATETIME NULL,
    is_superuser BOOLEAN NOT NULL DEFAULT 0,
    username VARCHAR(150) NOT NULL UNIQUE,
    first_name VARCHAR(150) NOT NULL DEFAULT '',
    last_name VARCHAR(150) NOT NULL DEFAULT '',
    email VARCHAR(254) NOT NULL DEFAULT '',
    is_staff BOOLEAN NOT NULL DEFAULT 0,
    is_active BOOLEAN NOT NULL DEFAULT 1,
    date_joined DATETIME NOT NULL
);

CREATE TABLE restaurant_customerprofile (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    phone VARCHAR(15) NOT NULL DEFAULT '',
    address TEXT NOT NULL DEFAULT '',
    user_id INTEGER NOT NULL UNIQUE,
    FOREIGN KEY (user_id) REFERENCES auth_user(id) ON DELETE CASCADE
);

CREATE TABLE restaurant_menuitem (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name VARCHAR(120) NOT NULL,
    slug VARCHAR(50) NOT NULL UNIQUE,
    category VARCHAR(20) NOT NULL,
    description TEXT NOT NULL,
    price DECIMAL(8, 2) NOT NULL,
    image_url VARCHAR(255) NOT NULL DEFAULT '',
    prep_time_minutes INTEGER UNSIGNED NOT NULL DEFAULT 15,
    is_available BOOLEAN NOT NULL DEFAULT 1,
    is_featured BOOLEAN NOT NULL DEFAULT 0,
    created_at DATETIME NOT NULL,
    updated_at DATETIME NOT NULL
);

CREATE TABLE restaurant_cart (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    updated_at DATETIME NOT NULL,
    user_id INTEGER NOT NULL UNIQUE,
    FOREIGN KEY (user_id) REFERENCES auth_user(id) ON DELETE CASCADE
);

CREATE TABLE restaurant_cartitem (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    quantity INTEGER UNSIGNED NOT NULL DEFAULT 1,
    cart_id INTEGER NOT NULL,
    menu_item_id INTEGER NOT NULL,
    FOREIGN KEY (cart_id) REFERENCES restaurant_cart(id) ON DELETE CASCADE,
    FOREIGN KEY (menu_item_id) REFERENCES restaurant_menuitem(id) ON DELETE CASCADE,
    UNIQUE (cart_id, menu_item_id)
);

CREATE TABLE restaurant_order (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    full_name VARCHAR(120) NOT NULL,
    phone VARCHAR(15) NOT NULL,
    address TEXT NOT NULL,
    note TEXT NOT NULL DEFAULT '',
    status VARCHAR(20) NOT NULL DEFAULT 'pending',
    payment_method VARCHAR(10) NOT NULL DEFAULT 'cod',
    subtotal DECIMAL(10, 2) NOT NULL,
    delivery_fee DECIMAL(10, 2) NOT NULL DEFAULT 0.00,
    gst_amount DECIMAL(10, 2) NOT NULL DEFAULT 0.00,
    total_amount DECIMAL(10, 2) NOT NULL,
    created_at DATETIME NOT NULL,
    updated_at DATETIME NOT NULL,
    FOREIGN KEY (user_id) REFERENCES auth_user(id) ON DELETE CASCADE
);

CREATE TABLE restaurant_orderitem (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    order_id INTEGER NOT NULL,
    menu_item_name VARCHAR(120) NOT NULL,
    quantity INTEGER UNSIGNED NOT NULL DEFAULT 1,
    unit_price DECIMAL(8, 2) NOT NULL,
    line_total DECIMAL(10, 2) NOT NULL,
    FOREIGN KEY (order_id) REFERENCES restaurant_order(id) ON DELETE CASCADE
);

CREATE TABLE django_session (
    session_key VARCHAR(40) PRIMARY KEY,
    session_data TEXT NOT NULL,
    expire_date DATETIME NOT NULL
);
