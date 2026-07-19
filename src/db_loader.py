# =============================================================
# src/db_loader.py
# Loads sample e-commerce database OR user-uploaded CSV
# =============================================================

import sqlite3, os, random
import pandas as pd
from datetime import datetime, timedelta

def load_sample_db(db_path: str = "data/ecommerce.db") -> str:
    """
    Creates a realistic sample e-commerce SQLite database.
    Mimics Olist/Flipkart style data with 5 tables.
    Run this once — skips if DB already exists.
    """
    os.makedirs("data", exist_ok=True)

    if os.path.exists(db_path):
        return db_path

    conn = sqlite3.connect(db_path)
    c    = conn.cursor()

    # ── Create tables ─────────────────────────────────────────
    c.executescript("""
    CREATE TABLE IF NOT EXISTS customers (
        customer_id   TEXT PRIMARY KEY,
        customer_name TEXT,
        city          TEXT,
        state         TEXT,
        zip_code      TEXT
    );

    CREATE TABLE IF NOT EXISTS products (
        product_id       TEXT PRIMARY KEY,
        product_name     TEXT,
        category         TEXT,
        price            REAL,
        weight_kg        REAL
    );

    CREATE TABLE IF NOT EXISTS sellers (
        seller_id   TEXT PRIMARY KEY,
        seller_name TEXT,
        city        TEXT,
        state       TEXT,
        rating      REAL
    );

    CREATE TABLE IF NOT EXISTS orders (
        order_id          TEXT PRIMARY KEY,
        customer_id       TEXT,
        order_date        TEXT,
        delivery_date     TEXT,
        status            TEXT,
        payment_method    TEXT,
        total_value       REAL,
        FOREIGN KEY (customer_id) REFERENCES customers(customer_id)
    );

    CREATE TABLE IF NOT EXISTS order_items (
        item_id     INTEGER PRIMARY KEY AUTOINCREMENT,
        order_id    TEXT,
        product_id  TEXT,
        seller_id   TEXT,
        quantity    INTEGER,
        unit_price  REAL,
        FOREIGN KEY (order_id)   REFERENCES orders(order_id),
        FOREIGN KEY (product_id) REFERENCES products(product_id),
        FOREIGN KEY (seller_id)  REFERENCES sellers(seller_id)
    );
    """)

    # ── Sample data ───────────────────────────────────────────
    random.seed(42)

    cities  = ['Mumbai', 'Delhi', 'Bengaluru', 'Chennai', 'Hyderabad',
               'Pune', 'Kolkata', 'Ahmedabad', 'Jaipur', 'Surat']
    states  = ['Maharashtra', 'Delhi', 'Karnataka', 'Tamil Nadu', 'Telangana',
               'Maharashtra', 'West Bengal', 'Gujarat', 'Rajasthan', 'Gujarat']
    cats    = ['Electronics', 'Clothing', 'Books', 'Home & Kitchen',
               'Sports', 'Beauty', 'Toys', 'Automotive', 'Grocery', 'Furniture']
    methods = ['Credit Card', 'Debit Card', 'UPI', 'Net Banking', 'COD', 'Wallet']
    statuses = ['delivered', 'delivered', 'delivered', 'cancelled', 'processing', 'shipped']
    products_list = [
        ('Laptop 15"', 'Electronics', 55000), ('Smartphone Pro', 'Electronics', 28000),
        ('Cotton T-Shirt', 'Clothing', 499), ('Jeans Premium', 'Clothing', 1299),
        ('Python Crash Course', 'Books', 699), ('Data Science Handbook', 'Books', 999),
        ('Air Fryer 4L', 'Home & Kitchen', 4500), ('Mixer Grinder', 'Home & Kitchen', 2200),
        ('Yoga Mat', 'Sports', 899), ('Dumbbell Set', 'Sports', 3500),
        ('Face Serum', 'Beauty', 799), ('Shampoo Pro', 'Beauty', 399),
        ('LEGO Set', 'Toys', 2499), ('Remote Car', 'Toys', 1299),
        ('Car Mat Set', 'Automotive', 1800), ('Headphones BT', 'Electronics', 3500),
        ('Wooden Chair', 'Furniture', 8500), ('Study Table', 'Furniture', 12000),
        ('Rice 5kg', 'Grocery', 350), ('Olive Oil 1L', 'Grocery', 850),
    ]

    # Insert customers
    customers = []
    for i in range(500):
        cid  = f"C{i+1:04d}"
        cidx = random.randint(0, len(cities)-1)
        customers.append((cid, f"Customer {i+1}",
                          cities[cidx], states[cidx],
                          f"{random.randint(100000, 999999)}"))
    c.executemany("INSERT INTO customers VALUES (?,?,?,?,?)", customers)

    # Insert products
    products = []
    for i, (name, cat, price) in enumerate(products_list):
        products.append((f"P{i+1:04d}", name, cat,
                         price, round(random.uniform(0.2, 15), 2)))
    c.executemany("INSERT INTO products VALUES (?,?,?,?,?)", products)

    # Insert sellers
    sellers = []
    for i in range(50):
        cidx = random.randint(0, len(cities)-1)
        sellers.append((f"S{i+1:04d}", f"Seller {i+1}",
                        cities[cidx], states[cidx],
                        round(random.uniform(3.0, 5.0), 1)))
    c.executemany("INSERT INTO sellers VALUES (?,?,?,?,?)", sellers)

    # Insert orders + items
    base_date = datetime(2023, 1, 1)
    orders, items = [], []
    for i in range(2000):
        oid      = f"O{i+1:06d}"
        cid      = f"C{random.randint(1,500):04d}"
        odate    = base_date + timedelta(days=random.randint(0, 364))
        ddate    = odate + timedelta(days=random.randint(2, 10))
        status   = random.choice(statuses)
        method   = random.choice(methods)
        n_items  = random.randint(1, 4)
        total    = 0

        order_items_tmp = []
        for j in range(n_items):
            pid   = f"P{random.randint(1,20):04d}"
            sid   = f"S{random.randint(1,50):04d}"
            qty   = random.randint(1, 3)
            price = products_list[int(pid[1:])-1][2]
            total += price * qty
            order_items_tmp.append((oid, pid, sid, qty, float(price)))

        orders.append((oid, cid, odate.strftime('%Y-%m-%d'),
                       ddate.strftime('%Y-%m-%d'),
                       status, method, round(total, 2)))
        items.extend(order_items_tmp)

    c.executemany("INSERT INTO orders VALUES (?,?,?,?,?,?,?)", orders)
    c.executemany(
        "INSERT INTO order_items (order_id,product_id,seller_id,quantity,unit_price) VALUES (?,?,?,?,?)",
        items
    )

    conn.commit()
    conn.close()
    print(f"Sample DB created: {db_path}")
    print(f"  500 customers | 20 products | 50 sellers | 2000 orders")
    return db_path


def load_csv_to_db(csv_file, table_name: str,
                   db_path: str = "data/user_data.db") -> str:
    """
    Load user-uploaded CSV into SQLite.
    Cleans column names, infers types.
    """
    os.makedirs("data", exist_ok=True)

    df = pd.read_csv(csv_file)

    # Clean column names (no spaces or special chars)
    df.columns = (df.columns
                  .str.strip()
                  .str.lower()
                  .str.replace(r'[^a-z0-9_]', '_', regex=True))

    conn = sqlite3.connect(db_path)
    df.to_sql(table_name, conn, if_exists='replace', index=False)
    conn.close()

    print(f"CSV loaded: {len(df)} rows × {len(df.columns)} cols → table '{table_name}'")
    return db_path
