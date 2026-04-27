import pytest


class TestPostExpense:
    def test_creates_expense_returns_201(self, client):
        res = client.post("/api/expenses", json={
            "date": "2026-04-10", "cost_gbp": 15.40,
            "description": "Lunch", "expense_type": "food"
        })
        assert res.status_code == 201
        body = res.get_json()
        assert "id" in body
        assert body["cost_gbp"] == 15.40

    def test_created_expense_has_all_fields(self, client):
        res = client.post("/api/expenses", json={
            "date": "2026-04-10", "cost_gbp": 5.00,
            "description": "Bus", "expense_type": "travel"
        })
        body = res.get_json()
        assert set(body.keys()) == {"id", "date", "cost_gbp", "description", "expense_type"}

    def test_invalid_type_returns_400(self, client):
        res = client.post("/api/expenses", json={
            "date": "2026-04-10", "cost_gbp": 5,
            "description": "test", "expense_type": "groceries"
        })
        assert res.status_code == 400
        assert "expense_type" in res.get_json()["details"]

    def test_missing_fields_returns_400(self, client):
        res = client.post("/api/expenses", json={"date": "2026-04-10"})
        assert res.status_code == 400
        details = res.get_json()["details"]
        assert "cost_gbp" in details
        assert "description" in details

    def test_negative_cost_returns_400(self, client):
        res = client.post("/api/expenses", json={
            "date": "2026-04-10", "cost_gbp": -5,
            "description": "test", "expense_type": "food"
        })
        assert res.status_code == 400

    def test_no_body_returns_400(self, client):
        res = client.post("/api/expenses", data="not json",
                          content_type="text/plain")
        assert res.status_code == 400

    def test_sql_injection_is_safe(self, client):
        res = client.post("/api/expenses", json={
            "date": "2026-04-10", "cost_gbp": 5,
            "description": "'; DROP TABLE expenses; --",
            "expense_type": "other"
        })
        assert res.status_code == 201
        # table still works after injection attempt
        res2 = client.get("/api/expenses")
        assert res2.status_code == 200
        assert len(res2.get_json()) == 1


class TestGetExpenses:
    def test_empty_db_returns_empty_list(self, client):
        res = client.get("/api/expenses")
        assert res.status_code == 200
        assert res.get_json() == []

    def test_returns_seeded_expenses(self, client, seeded):
        res = client.get("/api/expenses")
        assert len(res.get_json()) == 3

    def test_ordered_by_date_desc(self, client, seeded):
        data = client.get("/api/expenses").get_json()
        dates = [e["date"] for e in data]
        assert dates == sorted(dates, reverse=True)

    def test_filter_by_type(self, client, seeded):
        res = client.get("/api/expenses?expense_type=food")
        data = res.get_json()
        assert len(data) == 1
        assert data[0]["expense_type"] == "food"

    def test_filter_by_date_range(self, client, seeded):
        res = client.get("/api/expenses?date_from=2026-03-05&date_to=2026-03-10")
        data = res.get_json()
        assert len(data) == 2


class TestGetExpenseById:
    def test_returns_expense(self, client, seeded):
        res = client.get("/api/expenses/1")
        assert res.status_code == 200
        assert res.get_json()["description"] == "Coffee"

    def test_nonexistent_returns_404(self, client):
        res = client.get("/api/expenses/999")
        assert res.status_code == 404


class TestDeleteExpense:
    def test_delete_returns_204(self, client, seeded):
        res = client.delete("/api/expenses/1")
        assert res.status_code == 204

    def test_delete_actually_removes(self, client, seeded):
        client.delete("/api/expenses/1")
        assert client.get("/api/expenses/1").status_code == 404

    def test_delete_nonexistent_returns_404(self, client):
        res = client.delete("/api/expenses/999")
        assert res.status_code == 404

    def test_delete_reduces_count(self, client, seeded):
        before = len(client.get("/api/expenses").get_json())
        client.delete("/api/expenses/1")
        after = len(client.get("/api/expenses").get_json())
        assert after == before - 1


class TestSummary:
    def test_summary_returns_200(self, client, seeded):
        res = client.get("/api/expenses/summary")
        assert res.status_code == 200

    def test_summary_has_all_types(self, client, seeded):
        data = client.get("/api/expenses/summary").get_json()
        assert "travel" in data
        assert "food" in data
        assert "other" in data

    def test_summary_totals_correct(self, client, seeded):
        data = client.get("/api/expenses/summary").get_json()
        assert data["food"] == 4.50
        assert data["travel"] == 22.00
        assert data["other"] == 8.99

    def test_summary_empty_db(self, client):
        data = client.get("/api/expenses/summary").get_json()
        assert all(v == 0.0 for v in data.values())
