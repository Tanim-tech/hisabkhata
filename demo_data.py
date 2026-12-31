"""Fills an EMPTY khata with made-up data for trying the app."""
from datetime import date, timedelta

import khata

con = khata.connect()
if khata.sales(con) or khata.expenses(con):
    raise SystemExit("khata.db already has data, so nothing was added.")
people = ["Demo Rahim", "Demo Karim", "Demo Sadia", "Demo Nila"]
items = ["Rice", "Oil", "Notebook", "Soap"]
for i in range(24):
    day = date.today() - timedelta(days=i * 5)
    total = 500 + (i * 370) % 2500
    khata.add_sale(con, people[i % 4], items[(i // 2) % 4], total, total if i % 3 else total / 2, day)
for i in range(8):
    day = date.today() - timedelta(days=i * 15)
    khata.add_expense(con, ["Stock", "Rent", "Transport", "Utilities"][i % 4], 1500 + i * 200, day)
print("Demo data added. To start fresh, delete khata.db")
