import pytest
from expenses_app.schemas import expense_schema
from expenses_app.models import Expense, ExpenseType


class TestSchema:
    def test_valid_expense_passes(self):
        data = expense_schema.load({
            "date": "2026-04-01", "cost_gbp": 12.50,
            "description": "Lunch", "expense_type": "food"
        })
        assert data["expense_type"] == "food"
        assert data["cost_gbp"] == 12.50

    @pytest.mark.parametrize("bad_type", [
        "TRAVEL", "groceries", "", "Travel", "123"
    ])
    def test_rejects_bad_expense_type(self, bad_type):
        errors = expense_schema.validate({
            "date": "2026-04-01", "cost_gbp": 5,
            "description": "test", "expense_type": bad_type
        })
        assert "expense_type" in errors

    @pytest.mark.parametrize("valid_type", ["travel", "food", "other"])
    def test_accepts_valid_types(self, valid_type):
        errors = expense_schema.validate({
            "date": "2026-04-01", "cost_gbp": 5,
            "description": "test", "expense_type": valid_type
        })
        assert "expense_type" not in errors

    def test_rejects_missing_fields(self):
        errors = expense_schema.validate({})
        assert "date" in errors
        assert "cost_gbp" in errors
        assert "description" in errors
        assert "expense_type" in errors

    @pytest.mark.parametrize("bad_cost", [-5, -0.01])
    def test_rejects_negative_cost(self, bad_cost):
        errors = expense_schema.validate({
            "date": "2026-04-01", "cost_gbp": bad_cost,
            "description": "test", "expense_type": "food"
        })
        assert "cost_gbp" in errors

    def test_rejects_empty_description(self):
        errors = expense_schema.validate({
            "date": "2026-04-01", "cost_gbp": 5,
            "description": "", "expense_type": "food"
        })
        assert "description" in errors


class TestModel:
    def test_to_dict_returns_correct_keys(self):
        e = Expense(id=1, date="2026-03-15", cost_gbp=10.0,
                    description="Lunch", expense_type=ExpenseType.FOOD)
        d = e.to_dict()
        assert d["expense_type"] == "food"
        assert d["id"] == 1
        assert set(d.keys()) == {"id", "date", "cost_gbp", "description", "expense_type"}

    def test_to_dict_values(self):
        e = Expense(id=5, date="2026-01-01", cost_gbp=99.99,
                    description="Flight", expense_type=ExpenseType.TRAVEL)
        d = e.to_dict()
        assert d["cost_gbp"] == 99.99
        assert d["date"] == "2026-01-01"

    def test_enum_is_string_comparable(self):
        assert ExpenseType.TRAVEL == "travel"
        assert ExpenseType.FOOD == "food"
        assert ExpenseType.OTHER == "other"
