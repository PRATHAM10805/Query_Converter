# =============================================================
# src/db_loader.py
# Loads sample e-commerce database into MySQL
# =============================================================

import mysql.connector
import random
from datetime import datetime, timedelta

def create_mysql_db(host, port, user, password, dbname):
    """
    Connects to MySQL to create the target dbname.
    """
    try:
        conn = mysql.connector.connect(
            host=host,
            port=port,
            user=user,
            password=password
        )
        conn.autocommit = True
        cursor = conn.cursor()
        
        cursor.execute(f"CREATE DATABASE IF NOT EXISTS {dbname}")
        print(f"Database {dbname} created/verified successfully.")
            
        cursor.close()
        conn.close()
    except Exception as e:
        print(f"Error creating database: {e}")
        raise e

def load_sample_mysql_db(host, port, user, password, dbname="ecommercedb"):
    """
    Creates a realistic sample e-commerce MySQL database.
    Mimics Olist/Flipkart style data with 5 tables.
    """
    # 1. Ensure DB exists
    create_mysql_db(host, port, user, password, dbname)
    
    # 2. Connect to the new DB
    conn = mysql.connector.connect(
        host=host,
        port=port,
        user=user,
        password=password,
        database=dbname
    )
    c = conn.cursor()

    # ── Create tables ─────────────────────────────────────────
    c.execute("""
    CREATE TABLE IF NOT EXISTS customers (
        customer_id   VARCHAR(50) PRIMARY KEY,
        customer_name VARCHAR(100),
        city          VARCHAR(100),
        state         VARCHAR(100),
        zip_code      VARCHAR(20)
    );
    """)
    c.execute("""
    CREATE TABLE IF NOT EXISTS products (
        product_id       VARCHAR(50) PRIMARY KEY,
        product_name     VARCHAR(200),
        category         VARCHAR(100),
        price            NUMERIC,
        weight_kg        NUMERIC
    );
    """)
    c.execute("""
    CREATE TABLE IF NOT EXISTS sellers (
        seller_id   VARCHAR(50) PRIMARY KEY,
        seller_name VARCHAR(100),
        city        VARCHAR(100),
        state       VARCHAR(100),
        rating      NUMERIC
    );
    """)
    c.execute("""
    CREATE TABLE IF NOT EXISTS orders (
        order_id          VARCHAR(50) PRIMARY KEY,
        customer_id       VARCHAR(50),
        order_date        DATE,
        delivery_date     DATE,
        status            VARCHAR(50),
        payment_method    VARCHAR(50),
        total_value       NUMERIC,
        FOREIGN KEY (customer_id) REFERENCES customers(customer_id)
    );
    """)
    c.execute("""
    CREATE TABLE IF NOT EXISTS order_items (
        item_id     INT AUTO_INCREMENT PRIMARY KEY,
        order_id    VARCHAR(50),
        product_id  VARCHAR(50),
        seller_id   VARCHAR(50),
        quantity    INTEGER,
        unit_price  NUMERIC,
        FOREIGN KEY (order_id)   REFERENCES orders(order_id),
        FOREIGN KEY (product_id) REFERENCES products(product_id),
        FOREIGN KEY (seller_id)  REFERENCES sellers(seller_id)
    );
    """)

    # ── Check if data already exists ──────────────────────────
    c.execute("SELECT COUNT(*) FROM customers")
    count = c.fetchone()[0]
    if count > 0:
        print("Data already loaded. Skipping.")
        conn.close()
        return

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
    c.executemany(
        "INSERT INTO customers (customer_id, customer_name, city, state, zip_code) VALUES (%s, %s, %s, %s, %s)", customers
    )

    # Insert products
    products = []
    for i, (name, cat, price) in enumerate(products_list):
        products.append((f"P{i+1:04d}", name, cat,
                         price, round(random.uniform(0.2, 15), 2)))
    c.executemany(
        "INSERT INTO products (product_id, product_name, category, price, weight_kg) VALUES (%s, %s, %s, %s, %s)", products
    )

    # Insert sellers
    sellers = []
    for i in range(50):
        cidx = random.randint(0, len(cities)-1)
        sellers.append((f"S{i+1:04d}", f"Seller {i+1}",
                        cities[cidx], states[cidx],
                        round(random.uniform(3.0, 5.0), 1)))
    c.executemany(
        "INSERT INTO sellers (seller_id, seller_name, city, state, rating) VALUES (%s, %s, %s, %s, %s)", sellers
    )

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

        for j in range(n_items):
            pid   = f"P{random.randint(1,20):04d}"
            sid   = f"S{random.randint(1,50):04d}"
            qty   = random.randint(1, 3)
            price = products_list[int(pid[1:])-1][2]
            total += price * qty
            items.append((oid, pid, sid, qty, float(price)))

        orders.append((oid, cid, odate.strftime('%Y-%m-%d'),
                       ddate.strftime('%Y-%m-%d'),
                       status, method, round(total, 2)))

    c.executemany(
        "INSERT INTO orders (order_id, customer_id, order_date, delivery_date, status, payment_method, total_value) VALUES (%s, %s, %s, %s, %s, %s, %s)", orders
    )
    c.executemany(
        "INSERT INTO order_items (order_id, product_id, seller_id, quantity, unit_price) VALUES (%s, %s, %s, %s, %s)", items
    )

    conn.commit()
    conn.close()
    print(f"Sample DB created and populated successfully in MySQL.")
