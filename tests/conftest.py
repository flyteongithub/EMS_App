import pytest
from expenses_app import create_app
from expenses_app.config import TestConfig


@pytest.fixture
def app():
    app = create_app(TestConfig)
    with app.app_context():
        yield app


@pytest.fixture
def client(app):
    return app.test_client()


@pytest.fixture
def seeded(client):
    """Put a few test expenses in the database."""
    expenses = [
        {"date": "2026-03-01", "cost_gbp": 4.50,
         "description": "Coffee", "expense_type": "food"},
        {"date": "2026-03-05", "cost_gbp": 22.00,
         "description": "Train to Canterbury", "expense_type": "travel"},
        {"date": "2026-03-10", "cost_gbp": 8.99,
         "description": "Notebook", "expense_type": "other"},
    ]
    for e in expenses:
        client.post("/api/expenses", json=e)
    return expenses
