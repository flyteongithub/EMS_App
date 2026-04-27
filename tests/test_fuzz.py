from hypothesis import given, strategies as st, settings
from expenses_app.schemas import expense_schema


@given(cost=st.floats(max_value=-0.01, allow_nan=True, allow_infinity=True))
@settings(max_examples=50)
def test_rejects_negative_and_weird_costs(cost):
    errors = expense_schema.validate({
        "date": "2026-01-01", "cost_gbp": cost,
        "description": "fuzz", "expense_type": "food"
    })
    assert "cost_gbp" in errors


@given(bad_type=st.text(min_size=1, max_size=20).filter(
    lambda x: x not in ("travel", "food", "other")
))
@settings(max_examples=30)
def test_rejects_random_expense_types(bad_type):
    errors = expense_schema.validate({
        "date": "2026-01-01", "cost_gbp": 5.0,
        "description": "fuzz", "expense_type": bad_type
    })
    assert "expense_type" in errors
