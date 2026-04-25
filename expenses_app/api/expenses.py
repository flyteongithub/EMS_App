from flask import Blueprint, jsonify, request
from marshmallow import ValidationError

from ..db import get_db
from ..models import Expense
from ..schemas import expense_schema


api_bp = Blueprint("api", __name__)


VALID_TYPES = {"travel", "food", "other"}


def query_expenses(expense_type=None, date_from=None, date_to=None):
    """Run the filtered SELECT and return a list of Expense objects."""
    # build the filter query bit by bit
    sql = "SELECT id, date, cost_gbp, description, expense_type FROM expenses"
    clauses = []
    params = []
    if expense_type and expense_type in VALID_TYPES:
        clauses.append("expense_type = ?")
        params.append(expense_type)
    if date_from:
        clauses.append("date >= ?")
        params.append(date_from)
    if date_to:
        clauses.append("date <= ?")
        params.append(date_to)
    if clauses:
        sql += " WHERE " + " AND ".join(clauses)
    sql += " ORDER BY date DESC, id DESC"

    rows = get_db().execute(sql, params).fetchall()
    return [Expense.from_row(r) for r in rows]


@api_bp.get("/expenses")
def list_expenses():
    expenses = query_expenses(
        expense_type=request.args.get("expense_type"),
        date_from=request.args.get("date_from"),
        date_to=request.args.get("date_to"),
    )
    return jsonify([e.to_dict() for e in expenses])


@api_bp.post("/expenses")
def create_expense():
    payload = request.get_json(silent=True) or {}
    try:
        data = expense_schema.load(payload)
    except ValidationError as err:
        return jsonify({"error": "Validation failed", "details": err.messages}), 400

    db = get_db()
    cur = db.execute(
        "INSERT INTO expenses (date, cost_gbp, description, expense_type) VALUES (?, ?, ?, ?)",
        (data["date"], data["cost_gbp"], data["description"], data["expense_type"]),
    )
    db.commit()
    new_id = cur.lastrowid

    row = db.execute(
        "SELECT id, date, cost_gbp, description, expense_type FROM expenses WHERE id = ?",
        (new_id,),
    ).fetchone()
    return jsonify(Expense.from_row(row).to_dict()), 201


@api_bp.get("/expenses/<int:expense_id>")
def get_expense(expense_id):
    db = get_db()
    row = db.execute(
        "SELECT id, date, cost_gbp, description, expense_type FROM expenses WHERE id = ?",
        (expense_id,),
    ).fetchone()
    if row is None:
        return jsonify({"error": "Not found"}), 404
    return jsonify(Expense.from_row(row).to_dict())


@api_bp.get("/expenses/summary")
def summary():
    db = get_db()
    rows = db.execute(
        "SELECT expense_type, SUM(cost_gbp) AS total FROM expenses GROUP BY expense_type"
    ).fetchall()
    totals = {"travel": 0.0, "food": 0.0, "other": 0.0}
    for r in rows:
        totals[r["expense_type"]] = float(r["total"] or 0.0)
    return jsonify(totals)


@api_bp.delete("/expenses/<int:expense_id>")
def delete_expense(expense_id):
    db = get_db()
    # check if expense exists
    row = db.execute("SELECT id FROM expenses WHERE id = ?", (expense_id,)).fetchone()
    if row is None:
        return jsonify({"error": "Not found"}), 404
    db.execute("DELETE FROM expenses WHERE id = ?", (expense_id,))
    db.commit()
    return "", 204
