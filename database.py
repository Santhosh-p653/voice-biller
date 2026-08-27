import os
import sqlite3
from typing import Optional, List, Dict, Any
from dotenv import load_dotenv

load_dotenv()

DB_PATH = os.getenv("DATABASE_PATH", "data/products.db")


def get_connection() -> sqlite3.Connection:
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_connection()
    cursor = conn.cursor()

    # Products Table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS products (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT UNIQUE NOT NULL COLLATE NOCASE,
            unit TEXT NOT NULL,
            unit_price REAL NOT NULL
        );
    """)

    # Transactions / Orders Table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS orders (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            total_amount REAL NOT NULL
        );
    """)

    # Order Items Table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS order_items (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            order_id INTEGER NOT NULL,
            product_name TEXT NOT NULL,
            quantity REAL NOT NULL,
            unit_price REAL NOT NULL,
            subtotal REAL NOT NULL,
            FOREIGN KEY (order_id) REFERENCES orders (id)
        );
    """)

    # Seed initial items if empty
    cursor.execute("SELECT COUNT(*) FROM products;")
    if cursor.fetchone()[0] == 0:
        sample_inventory = [
            ("apple", "kg", 120.0),
            ("banana", "dozen", 40.0),
            ("milk", "liter", 30.0),
            ("bread", "packet", 40.0),
            ("egg", "piece", 6.0),
            ("rice", "kg", 60.0),
            ("sugar", "kg", 45.0),
            ("tea", "pack", 90.0),
        ]
        cursor.executemany(
            "INSERT INTO products (name, unit, unit_price) VALUES (?, ?, ?);",
            sample_inventory
        )
    
    conn.commit()
    conn.close()


def find_product(product_name: str) -> Optional[Dict[str, Any]]:
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM products WHERE name = ? COLLATE NOCASE;", (product_name.strip(),))
    row = cursor.fetchone()
    conn.close()
    return dict(row) if row else None


def record_transaction(cart_items: List[Dict[str, Any]], total_amount: float) -> int:
    conn = get_connection()
    cursor = conn.cursor()
    
    cursor.execute("INSERT INTO orders (total_amount) VALUES (?);", (total_amount,))
    order_id = cursor.lastrowid

    items_data = [
        (order_id, item["name"], item["quantity"], item["unit_price"], item["subtotal"])
        for item in cart_items
    ]
    cursor.executemany("""
        INSERT INTO order_items (order_id, product_name, quantity, unit_price, subtotal)
        VALUES (?, ?, ?, ?, ?);
    """, items_data)

    conn.commit()
    conn.close()
    return order_id


def get_daily_transactions() -> List[Dict[str, Any]]:
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT 
            o.id AS order_id, 
            o.created_at, 
            i.product_name, 
            i.quantity, 
            i.unit_price, 
            i.subtotal,
            o.total_amount
        FROM orders o
        JOIN order_items i ON o.id = i.order_id
        WHERE date(o.created_at) = date('now', 'localtime')
        ORDER BY o.id ASC;
    """)
    rows = cursor.fetchall()
    conn.close()
    return [dict(r) for r in rows]
