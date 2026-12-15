
from flask import Flask, render_template, request, redirect, url_for
from datetime import date
from database import create_tables, get_db_connection

app = Flask(__name__)

create_tables()



@app.route("/")
def home():
    connection = get_db_connection()

    transactions = connection.execute(
        "SELECT * FROM transactions ORDER BY date DESC"
    ).fetchall()

    summary = connection.execute("""
        SELECT
            COALESCE(SUM(CASE
                WHEN type = 'Income' THEN amount ELSE 0
            END), 0) AS total_income,

            COALESCE(SUM(CASE
                WHEN type = 'Expense' THEN amount ELSE 0
            END), 0) AS total_expenses

        FROM transactions
    """).fetchone()

    connection.close()

    total_income = summary["total_income"]
    total_expenses = summary["total_expenses"]
    balance = total_income - total_expenses

    return render_template(
        "dashboard.html",
        transactions=transactions,
        total_income=total_income,
        total_expenses=total_expenses,
        balance=balance
    )



@app.route("/add", methods=["GET", "POST"])
def add_transaction():

    if request.method == "POST":

        transaction_type = request.form["type"]
        amount = float(request.form["amount"])
        category = request.form["category"]
        description = request.form["description"]
        date = request.form["date"]

        connection = get_db_connection()

        connection.execute(
            """
            INSERT INTO transactions
            (type, amount, category, description, date)
            VALUES (?, ?, ?, ?, ?)
            """,
            (transaction_type, amount, category, description, date)
        )

        connection.commit()
        connection.close()

        return redirect(url_for("home"))

    return render_template("add_transaction.html")


@app.route("/edit/<int:transaction_id>", methods=["GET", "POST"])
def edit_transaction(transaction_id):

    connection = get_db_connection()

    if request.method == "POST":
        transaction_type = request.form["type"]
        amount = float(request.form["amount"])
        category = request.form["category"]
        description = request.form["description"]
        date = request.form["date"]

        connection.execute("""
            UPDATE transactions
            SET type = ?, amount = ?, category = ?,
                description = ?, date = ?
            WHERE id = ?
        """, (
            transaction_type,
            amount,
            category,
            description,
            date,
            transaction_id
        ))

        connection.commit()
        connection.close()

        return redirect(url_for("home"))

    transaction = connection.execute(
        "SELECT * FROM transactions WHERE id = ?",
        (transaction_id,)
    ).fetchone()

    connection.close()

    if transaction is None:
        return "Transaction not found", 404

    return render_template(
        "edit_transaction.html",
        transaction=transaction
    )

@app.route("/delete/<int:transaction_id>", methods=["POST"])
def delete_transaction(transaction_id):

    connection = get_db_connection()

    connection.execute(
        "DELETE FROM transactions WHERE id = ?",
        (transaction_id,)
    )

    connection.commit()
    connection.close()

    return redirect(url_for("home"))


@app.route("/transactions")
def transactions_page():

    search = request.args.get("search", "").strip()
    transaction_type = request.args.get("type", "").strip()
    category = request.args.get("category", "").strip()

    connection = get_db_connection()

    query = "SELECT * FROM transactions WHERE 1=1"
    parameters = []

    if search:
        query += " AND (category LIKE ? OR description LIKE ?)"
        parameters.extend([
            f"%{search}%",
            f"%{search}%"
        ])

    if transaction_type in ["Income", "Expense"]:
        query += " AND type = ?"
        parameters.append(transaction_type)

    if category:
        query += " AND category = ?"
        parameters.append(category)

    query += " ORDER BY date DESC"

    transactions = connection.execute(
        query,
        parameters
    ).fetchall()

    categories = connection.execute(
        "SELECT DISTINCT category FROM transactions ORDER BY category"
    ).fetchall()

    connection.close()

    return render_template(
        "transactions.html",
        transactions=transactions,
        categories=categories,
        search=search,
        selected_type=transaction_type,
        selected_category=category
    )

@app.route("/budget", methods=["GET", "POST"])
def budget_page():

    current_month = date.today().strftime("%Y-%m")

    if request.method == "POST":

        category = request.form["category"].strip()
        amount = float(request.form["amount"])
        month = request.form["month"]

        connection = get_db_connection()

        existing_budget = connection.execute(
            """
            SELECT id FROM budgets
            WHERE category = ? AND month = ?
            """,
            (category, month)
        ).fetchone()

        if existing_budget:
            connection.execute(
                """
                UPDATE budgets
                SET amount = ?
                WHERE id = ?
                """,
                (amount, existing_budget["id"])
            )
        else:
            connection.execute(
                """
                INSERT INTO budgets (category, amount, month)
                VALUES (?, ?, ?)
                """,
                (category, amount, month)
            )

        connection.commit()
        connection.close()

        return redirect(url_for("budget_page"))

    connection = get_db_connection()

    budgets = connection.execute(
        """
        SELECT
            budgets.id,
            budgets.category,
            budgets.amount,
            budgets.month,
            COALESCE(SUM(transactions.amount), 0) AS spent
        FROM budgets
        LEFT JOIN transactions
            ON budgets.category = transactions.category
            AND transactions.type = 'Expense'
            AND substr(transactions.date, 1, 7) = budgets.month
        GROUP BY budgets.id
        ORDER BY budgets.month DESC
        """
    ).fetchall()

    connection.close()

    return render_template(
        "budget.html",
        budgets=budgets,
        current_month=current_month
    )

@app.route("/budget/edit/<int:budget_id>", methods=["GET", "POST"])
def edit_budget(budget_id):

    connection = get_db_connection()

    budget = connection.execute(
        "SELECT * FROM budgets WHERE id = ?",
        (budget_id,)
    ).fetchone()

    if budget is None:
        connection.close()
        return "Budget not found", 404

    if request.method == "POST":

        category = request.form["category"].strip()
        amount = float(request.form["amount"])
        month = request.form["month"]

        connection.execute(
            """
            UPDATE budgets
            SET category = ?, amount = ?, month = ?
            WHERE id = ?
            """,
            (category, amount, month, budget_id)
        )

        connection.commit()
        connection.close()

        return redirect(url_for("budget_page"))

    connection.close()

    return render_template(
        "edit_budget.html",
        budget=budget
    )


@app.route("/budget/delete/<int:budget_id>", methods=["POST"])
def delete_budget(budget_id):

    connection = get_db_connection()

    connection.execute(
        "DELETE FROM budgets WHERE id = ?",
        (budget_id,)
    )

    connection.commit()
    connection.close()

    return redirect(url_for("budget_page"))

@app.route("/analytics")
def analytics_page():

    connection = get_db_connection()

    # 1. Expenses grouped by category
    category_data = connection.execute("""
        SELECT category, SUM(amount) AS total
        FROM transactions
        WHERE type = 'Expense'
        GROUP BY category
        ORDER BY total DESC
    """).fetchall()

    # 2. Monthly income
    monthly_income = connection.execute("""
        SELECT substr(date, 1, 7) AS month,
               SUM(amount) AS total
        FROM transactions
        WHERE type = 'Income'
        GROUP BY month
        ORDER BY month
    """).fetchall()

    # 3. Monthly expenses
    monthly_expenses = connection.execute("""
        SELECT substr(date, 1, 7) AS month,
               SUM(amount) AS total
        FROM transactions
        WHERE type = 'Expense'
        GROUP BY month
        ORDER BY month
    """).fetchall()


    # 4. Monthly financial summary
    monthly_summary = connection.execute("""
        SELECT
            substr(date, 1, 7) AS month,

            SUM(CASE
                WHEN type = 'Income' THEN amount
                ELSE 0
            END) AS income,

            SUM(CASE
                WHEN type = 'Expense' THEN amount
                ELSE 0
            END) AS expenses,

            SUM(CASE
                WHEN type = 'Income' THEN amount
                ELSE -amount
            END) AS savings

        FROM transactions
        GROUP BY month
        ORDER BY month DESC
    """).fetchall()


    # Convert SQLite Row objects into dictionaries
    category_data = [dict(row) for row in category_data]

    monthly_income = [dict(row) for row in monthly_income]

    monthly_expenses = [dict(row) for row in monthly_expenses]

    monthly_summary = [dict(row) for row in monthly_summary]

    connection.close()

    return render_template(
        "analytics.html",
        category_data=category_data,
        monthly_income=monthly_income,
        monthly_expenses=monthly_expenses,
        monthly_summary=monthly_summary
    )

if __name__ == "__main__":
    app.run(debug=True)
