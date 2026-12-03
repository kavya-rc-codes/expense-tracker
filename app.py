from flask import Flask, render_template, request, redirect
import sqlite3

app = Flask(__name__)
CATEGORIES = ["Food", "Travel", "Shopping", "Bills", "Other"]

def get_db():
    conn = sqlite3.connect("expenses.db")
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    with get_db() as db:
        db.execute("""CREATE TABLE IF NOT EXISTS expenses (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            amount REAL NOT NULL,
            category TEXT NOT NULL,
            date TEXT NOT NULL,
            note TEXT)""")

init_db()

@app.route("/")
def index():
    selected = request.args.get("category", "")
    db = get_db()
    if selected:
        rows = db.execute(
            "SELECT * FROM expenses WHERE category=? ORDER BY date DESC",
            (selected,)).fetchall()
    else:
        rows = db.execute("SELECT * FROM expenses ORDER BY date DESC").fetchall()
    totals = db.execute(
        "SELECT category, SUM(amount) AS total FROM expenses GROUP BY category"
    ).fetchall()
    db.close()
    return render_template(
        "index.html",
        expenses=rows,
        categories=CATEGORIES,
        selected=selected,
        total=sum(r["amount"] for r in rows),
        labels=[t["category"] for t in totals],
        values=[t["total"] for t in totals],
    )

@app.route("/add", methods=["POST"])
def add():
    amount = float(request.form["amount"])
    category = request.form["category"]
    date = request.form["date"]
    note = request.form.get("note", "")
    with get_db() as db:
        db.execute(
            "INSERT INTO expenses (amount, category, date, note) VALUES (?, ?, ?, ?)",
            (amount, category, date, note))
    return redirect("/")

@app.route("/delete/<int:id>", methods=["POST"])
def delete(id):
    with get_db() as db:
        db.execute("DELETE FROM expenses WHERE id=?", (id,))
    return redirect("/")

if __name__ == "__main__":
    app.run(debug=True)