"""All database work and business rules. No screen code here, so it can be tested."""
import sqlite3
from datetime import date

SCHEMA = """
CREATE TABLE IF NOT EXISTS sales (
    id INTEGER PRIMARY KEY, day TEXT NOT NULL, customer TEXT NOT NULL,
    item TEXT NOT NULL, total INTEGER NOT NULL CHECK (total > 0));
CREATE TABLE IF NOT EXISTS payments (
    id INTEGER PRIMARY KEY, day TEXT NOT NULL,
    sale_id INTEGER NOT NULL REFERENCES sales(id) ON DELETE CASCADE,
    amount INTEGER NOT NULL CHECK (amount > 0));
CREATE TABLE IF NOT EXISTS expenses (
    id INTEGER PRIMARY KEY, day TEXT NOT NULL, category TEXT NOT NULL,
    amount INTEGER NOT NULL CHECK (amount > 0));
"""

# Money is stored as whole poisha (integers), because decimals like 0.1 are inexact.
def to_poisha(taka):
    return round(float(taka) * 100)


def connect(path="khata.db"):
    con = sqlite3.connect(path)
    con.execute("PRAGMA foreign_keys = ON")
    con.executescript(SCHEMA)
    return con


def add_sale(con, customer, item, total, paid=0, day=None):
    customer, item = customer.strip(), item.strip()
    total, paid = to_poisha(total), to_poisha(paid)
    if not customer or not item:
        raise ValueError("Customer and item are required.")
    if total <= 0:
        raise ValueError("Total must be more than zero.")
    if not 0 <= paid <= total:
        raise ValueError("Paid amount must be between 0 and the total.")
    day = str(day or date.today())
    with con:  # both rows are saved, or neither
        sale_id = con.execute(
            "INSERT INTO sales (day, customer, item, total) VALUES (?, ?, ?, ?)",
            (day, customer, item, total)).lastrowid
        if paid:
            con.execute("INSERT INTO payments (day, sale_id, amount) VALUES (?, ?, ?)",
                        (day, sale_id, paid))
    return sale_id


def due_of(con, sale_id):
    """Unpaid amount of one sale, in poisha."""
    row = con.execute(
        "SELECT total - COALESCE((SELECT SUM(amount) FROM payments WHERE sale_id = s.id), 0) "
        "FROM sales s WHERE id = ?", (sale_id,)).fetchone()
    if row is None:
        raise ValueError("Sale not found.")
    return row[0]


def add_payment(con, sale_id, amount, day=None):
    amount = to_poisha(amount)
    if not 0 < amount <= due_of(con, sale_id):
        raise ValueError("Payment must be more than 0 and not more than the due.")
    with con:
        con.execute("INSERT INTO payments (day, sale_id, amount) VALUES (?, ?, ?)",
                    (str(day or date.today()), sale_id, amount))


def add_expense(con, category, amount, day=None):
    category, amount = category.strip(), to_poisha(amount)
    if not category or amount <= 0:
        raise ValueError("Give a category and an amount above zero.")
    with con:
        con.execute("INSERT INTO expenses (day, category, amount) VALUES (?, ?, ?)",
                    (str(day or date.today()), category, amount))


def delete_row(con, table, row_id):
    if table not in ("sales", "expenses"):  # table names cannot be ? parameters
        raise ValueError("Unknown table.")
    with con:
        con.execute(f"DELETE FROM {table} WHERE id = ?", (row_id,))


def _rows(con, sql):
    cur = con.execute(sql)
    names = [c[0] for c in cur.description]
    return [dict(zip(names, row)) for row in cur]


def sales(con):
    return _rows(con, """
        SELECT s.id, s.day, s.customer, s.item, s.total / 100.0 AS total,
               (s.total - COALESCE(SUM(p.amount), 0)) / 100.0 AS due
        FROM sales s LEFT JOIN payments p ON p.sale_id = s.id
        GROUP BY s.id ORDER BY s.day DESC, s.id DESC""")


def expenses(con):
    return _rows(con, "SELECT id, day, category, amount / 100.0 AS amount "
                      "FROM expenses ORDER BY day DESC, id DESC")


def monthly(con):
    """Sales, expenses and profit for each month, oldest first."""
    return _rows(con, """
        SELECT month, SUM(sale) / 100.0 AS sales, SUM(cost) / 100.0 AS expenses,
               (SUM(sale) - SUM(cost)) / 100.0 AS profit
        FROM (SELECT substr(day, 1, 7) AS month, total AS sale, 0 AS cost FROM sales
              UNION ALL
              SELECT substr(day, 1, 7), 0, amount FROM expenses)
        GROUP BY month ORDER BY month""")
