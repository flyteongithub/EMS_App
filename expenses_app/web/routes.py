from flask import Blueprint, render_template, redirect, url_for, flash, abort

from ..db import get_db
from ..models import Expense
from .forms import ExpenseForm


web_bp = Blueprint("web", __name__)


@web_bp.route("/")
def list_view():
    db = get_db()
    rows = db.execute(
        "SELECT id, date, cost_gbp, description, expense_type FROM expenses ORDER BY date DESC, id DESC"
    ).fetchall()
    expenses = [Expense.from_row(r) for r in rows]
    return render_template("list.html", expenses=expenses)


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
