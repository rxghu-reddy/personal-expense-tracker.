
import csv
import sqlite3
from datetime import date
from pathlib import Path

DB = Path(__file__).parent / "expenses.db"

def connect():
    return sqlite3.connect(DB)

def setup():
    with connect() as con:
        con.execute("""
            CREATE TABLE IF NOT EXISTS expenses (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                expense_date TEXT NOT NULL,
                category TEXT NOT NULL,
                amount REAL NOT NULL CHECK(amount > 0),
                note TEXT
            )
        """)

def add_expense():
    day = input("Date (YYYY-MM-DD, blank=today): ").strip()
    day = day or date.today().isoformat()

    try:
        date.fromisoformat(day)
        amount = float(input("Amount: "))
        if amount <= 0:
            raise ValueError
    except ValueError:
        print("Enter a valid date and positive amount.")
        return

    category = input("Category: ").strip() or "Other"
    note = input("Note: ").strip()

    with connect() as con:
        con.execute(
            """INSERT INTO expenses
            (expense_date, category, amount, note)
            VALUES (?, ?, ?, ?)""",
            (day, category, amount, note)
        )
    print("Expense saved!")

def view_expenses():
    with connect() as con:
        rows = con.execute(
            "SELECT * FROM expenses ORDER BY expense_date DESC"
        ).fetchall()

    for row in rows:
        print(row)

def summary():
    with connect() as con:
        total = con.execute(
            "SELECT COALESCE(SUM(amount), 0) FROM expenses"
        ).fetchone()[0]
        groups = con.execute(
            "SELECT category, SUM(amount) FROM expenses GROUP BY category"
        ).fetchall()

    print("Total spending:", total)
    for category, amount in groups:
        print(category, amount)

def export_csv():
    with connect() as con:
        rows = con.execute("SELECT * FROM expenses").fetchall()

    with open("expenses_export.csv", "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["ID", "Date", "Category", "Amount", "Note"])
        writer.writerows(rows)

    print("CSV exported successfully!")

def main():
    setup()
    while True:
        print("\nPERSONAL EXPENSE TRACKER")
        print("1. Add expense")
        print("2. View expenses")
        print("3. Spending summary")
        print("4. Export CSV")
        print("5. Exit")

        choice = input("Choose: ")

        if choice == "1":
            add_expense()
        elif choice == "2":
            view_expenses()
        elif choice == "3":
            summary()
        elif choice == "4":
            export_csv()
        elif choice == "5":
            break
        else:
            print("Invalid choice")

if __name__ == "__main__":
    main()
  
