from flask import Blueprint, render_template, redirect, url_for, flash, abort, request

from ..db import get_db
from ..models import Expense
from ..api.expenses import query_expenses
from .forms import ExpenseForm


web_bp = Blueprint("web", __name__)


@web_bp.route("/")
def list_view():
    expense_type = request.args.get("expense_type", "")
    date_from = request.args.get("date_from", "")
    date_to = request.args.get("date_to", "")
    expenses = query_expenses(
        expense_type=expense_type or None,
        date_from=date_from or None,
        date_to=date_to or None,
    )
    return render_template(
        "list.html",
        expenses=expenses,
        f_type=expense_type,
        f_from=date_from,
        f_to=date_to,
    )


@web_bp.route("/new", methods=["GET", "POST"])
def new_view():
    form = ExpenseForm()
    if form.validate_on_submit():
        db = get_db()
        db.execute(
            "INSERT INTO expenses (date, cost_gbp, description, expense_type) VALUES (?, ?, ?, ?)",
            (
                form.date.data.isoformat(),
                float(form.cost_gbp.data),
                form.description.data,
                form.expense_type.data,
            ),
        )
        db.commit()
        flash("Expense added", "success")
        return redirect(url_for("web.list_view"))
    return render_template("new.html", form=form)


@web_bp.route("/detail/<int:expense_id>")
def detail_view(expense_id):
    db = get_db()
    row = db.execute(
        "SELECT id, date, cost_gbp, description, expense_type FROM expenses WHERE id = ?",
        (expense_id,),
    ).fetchone()
    if row is None:
        abort(404)
    expense = Expense.from_row(row)
    return render_template("detail.html", expense=expense)


@web_bp.route("/summary")
def summary_view():
    db = get_db()
    rows = db.execute(
        "SELECT expense_type, SUM(cost_gbp) AS total FROM expenses GROUP BY expense_type"
    ).fetchall()
    totals = {"travel": 0.0, "food": 0.0, "other": 0.0}
    for r in rows:
        totals[r["expense_type"]] = float(r["total"] or 0.0)
    grand = sum(totals.values())
    return render_template("summary.html", totals=totals, grand=grand)


@web_bp.route("/delete/<int:expense_id>", methods=["POST"])
def delete_view(expense_id):
    db = get_db()
    row = db.execute("SELECT id FROM expenses WHERE id = ?", (expense_id,)).fetchone()
    if row is None:
        abort(404)
    db.execute("DELETE FROM expenses WHERE id = ?", (expense_id,))
    db.commit()
    flash("Expense deleted", "success")
    return redirect(url_for("web.list_view"))
