import csv
import sqlite3
from pathlib import Path
from typing import Iterable, Sequence

ROOT_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT_DIR / "data"
DB_PATH = ROOT_DIR / "ecom.db"


def ensure_data_files_exist() -> None:
    expected_files = [
        "customers.csv",
        "products.csv",
        "orders.csv",
        "order_items.csv",
        "payments.csv",
    ]
    missing = [name for name in expected_files if not (DATA_DIR / name).exists()]
    if missing:
        raise FileNotFoundError(f"Missing CSV files in data/: {', '.join(missing)}")


def read_csv_rows(filename: str) -> Iterable[dict[str, str]]:
    path = DATA_DIR / filename
    with path.open(newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            yield row


def drop_tables(conn: sqlite3.Connection) -> None:
    drop_statements = [
        "DROP TABLE IF EXISTS payments",
        "DROP TABLE IF EXISTS order_items",
        "DROP TABLE IF EXISTS orders",
        "DROP TABLE IF EXISTS products",
        "DROP TABLE IF EXISTS customers",
    ]
    for stmt in drop_statements:
        conn.execute(stmt)


def create_tables(conn: sqlite3.Connection) -> None:
    conn.executescript(
        """
        CREATE TABLE customers (
            customer_id INTEGER PRIMARY KEY,
            first_name TEXT NOT NULL,
            last_name TEXT NOT NULL,
            email TEXT NOT NULL,
            phone TEXT,
            city TEXT,
            state TEXT,
            created_at TEXT
        );

        CREATE TABLE products (
            product_id INTEGER PRIMARY KEY,
            name TEXT NOT NULL,
            category TEXT,
            price REAL NOT NULL,
            stock INTEGER NOT NULL,
            created_at TEXT
        );

        CREATE TABLE orders (
            order_id INTEGER PRIMARY KEY,
            customer_id INTEGER NOT NULL,
            order_date TEXT NOT NULL,
            status TEXT NOT NULL,
            total_amount REAL NOT NULL,
            shipping_city TEXT,
            shipping_state TEXT,
            FOREIGN KEY (customer_id) REFERENCES customers(customer_id)
        );

        CREATE TABLE order_items (
            order_item_id INTEGER PRIMARY KEY,
            order_id INTEGER NOT NULL,
            product_id INTEGER NOT NULL,
            quantity INTEGER NOT NULL,
            unit_price REAL NOT NULL,
            line_total REAL NOT NULL,
            FOREIGN KEY (order_id) REFERENCES orders(order_id),
            FOREIGN KEY (product_id) REFERENCES products(product_id)
        );

        CREATE TABLE payments (
            payment_id INTEGER PRIMARY KEY,
            order_id INTEGER NOT NULL,
            payment_date TEXT NOT NULL,
            payment_method TEXT NOT NULL,
            amount REAL NOT NULL,
            status TEXT NOT NULL,
            FOREIGN KEY (order_id) REFERENCES orders(order_id)
        );
        """
    )


def insert_rows(conn: sqlite3.Connection, sql: str, rows: Sequence[Sequence]) -> None:
    conn.executemany(sql, rows)


def load_customers(conn: sqlite3.Connection) -> None:
    rows = [
        (
            int(row["customer_id"]),
            row["first_name"],
            row["last_name"],
            row["email"],
            row["phone"],
            row["city"],
            row["state"],
            row["created_at"],
        )
        for row in read_csv_rows("customers.csv")
    ]
    insert_rows(
        conn,
        "INSERT INTO customers VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
        rows,
    )


def load_products(conn: sqlite3.Connection) -> None:
    rows = [
        (
            int(row["product_id"]),
            row["name"],
            row["category"],
            float(row["price"]),
            int(row["stock"]),
            row["created_at"],
        )
        for row in read_csv_rows("products.csv")
    ]
    insert_rows(
        conn,
        "INSERT INTO products VALUES (?, ?, ?, ?, ?, ?)",
        rows,
    )


def load_orders(conn: sqlite3.Connection) -> None:
    rows = [
        (
            int(row["order_id"]),
            int(row["customer_id"]),
            row["order_date"],
            row["status"],
            float(row["total_amount"]),
            row["shipping_city"],
            row["shipping_state"],
        )
        for row in read_csv_rows("orders.csv")
    ]
    insert_rows(
        conn,
        "INSERT INTO orders VALUES (?, ?, ?, ?, ?, ?, ?)",
        rows,
    )


def load_order_items(conn: sqlite3.Connection) -> None:
    rows = [
        (
            int(row["order_item_id"]),
            int(row["order_id"]),
            int(row["product_id"]),
            int(row["quantity"]),
            float(row["unit_price"]),
            float(row["line_total"]),
        )
        for row in read_csv_rows("order_items.csv")
    ]
    insert_rows(
        conn,
        "INSERT INTO order_items VALUES (?, ?, ?, ?, ?, ?)",
        rows,
    )


def load_payments(conn: sqlite3.Connection) -> None:
    rows = [
        (
            int(row["payment_id"]),
            int(row["order_id"]),
            row["payment_date"],
            row["payment_method"],
            float(row["amount"]),
            row["status"],
        )
        for row in read_csv_rows("payments.csv")
    ]
    insert_rows(
        conn,
        "INSERT INTO payments VALUES (?, ?, ?, ?, ?, ?)",
        rows,
    )


def main() -> None:
    ensure_data_files_exist()
    with sqlite3.connect(DB_PATH) as conn:
        drop_tables(conn)
        create_tables(conn)
        load_customers(conn)
        load_products(conn)
        load_orders(conn)
        load_order_items(conn)
        load_payments(conn)
        conn.commit()
    print(f"Loaded data into {DB_PATH}")


if __name__ == "__main__":
    main()
