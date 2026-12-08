import sqlite3
import pandas as pd

DB_NAME = "galla.db"

def init_db():
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute('''CREATE TABLE IF NOT EXISTS ledger (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        date TEXT DEFAULT (date('now','localtime')),
        customer_name TEXT,
        item TEXT,
        quantity REAL,
        amount REAL,
        payment_type TEXT,
        transaction_type TEXT
    )''')
    conn.commit()
    conn.close()

def add_transaction(customer_name, item, quantity, amount, payment_type, transaction_type):
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute(
        "INSERT INTO ledger (customer_name, item, quantity, amount, payment_type, transaction_type) VALUES (?, ?, ?, ?, ?, ?)",
        (customer_name, item, quantity, amount, payment_type, transaction_type)
    )
    conn.commit()
    conn.close()

def delete_transaction(entry_id):
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute("DELETE FROM ledger WHERE id = ?", (entry_id,))
    conn.commit()
    conn.close()

def clear_all_transactions():
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute("DELETE FROM ledger")
    conn.commit()
    conn.close()

def run_query(sql_query):
    conn = sqlite3.connect(DB_NAME)
    df = pd.read_sql_query(sql_query, conn)
    conn.close()
    return df