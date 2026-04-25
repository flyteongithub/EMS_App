from flask import Blueprint, jsonify, request
from marshmallow import ValidationError

from ..db import get_db
from ..models import Expense
from ..schemas import expense_schema


api_bp = Blueprint("api", __name__)


@api_bp.get("/expenses")
def list_expenses():
    db = get_db()
    rows = db.execute(
        "SELECT id, date, cost_gbp, description, expense_type FROM expenses ORDER BY date DESC, id DESC"
    ).fetchall()
    return jsonify([Expense.from_row(r).to_dict() for r in rows])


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
