from bs4 import BeautifulSoup


class TestListPage:
    def test_returns_200(self, client):
        assert client.get("/").status_code == 200

    def test_empty_state_message(self, client):
        res = client.get("/")
        assert b"No expenses yet" in res.data

    def test_table_has_aria_label(self, client, seeded):
        soup = BeautifulSoup(client.get("/").data, "html.parser")
        table = soup.find("table")
        assert table is not None
        assert table.get("aria-label") == "List of expenses"

    def test_headers_have_scope(self, client, seeded):
        soup = BeautifulSoup(client.get("/").data, "html.parser")
        headers = soup.find_all("th", scope="col")
        assert len(headers) >= 4

    def test_skip_link_exists(self, client):
        soup = BeautifulSoup(client.get("/").data, "html.parser")
        skip = soup.find("a", class_="skip-link")
        assert skip is not None
        assert skip.get("href") == "#main-content"

    def test_main_landmark(self, client):
        soup = BeautifulSoup(client.get("/").data, "html.parser")
        main = soup.find("main", role="main")
        assert main is not None

    def test_nav_landmark(self, client):
        soup = BeautifulSoup(client.get("/").data, "html.parser")
        nav = soup.find("nav", {"aria-label": "Main navigation"})
        assert nav is not None

    def test_filter_by_type(self, client, seeded):
        soup = BeautifulSoup(
            client.get("/?expense_type=travel").data, "html.parser")
        rows = soup.find("tbody").find_all("tr")
        assert len(rows) == 1

    def test_currency_has_hidden_label(self, client, seeded):
        soup = BeautifulSoup(client.get("/").data, "html.parser")
        sr = soup.find_all("span", class_="visually-hidden")
        pounds = [s for s in sr if "pounds" in s.text]
        assert len(pounds) >= 1

    def test_shows_all_seeded(self, client, seeded):
        soup = BeautifulSoup(client.get("/").data, "html.parser")
        rows = soup.find("tbody").find_all("tr")
        assert len(rows) == 3


class TestNewPage:
    def test_returns_200(self, client):
        assert client.get("/new").status_code == 200

    def test_has_form(self, client):
        soup = BeautifulSoup(client.get("/new").data, "html.parser")
        assert soup.find("form") is not None

    def test_labels_linked_to_inputs(self, client):
        soup = BeautifulSoup(client.get("/new").data, "html.parser")
        for label in soup.find_all("label"):
            target_id = label.get("for")
            if target_id:
                assert soup.find(id=target_id) is not None

    def test_submit_creates_and_redirects(self, client):
        res = client.post("/new", data={
            "date": "2026-04-15", "cost_gbp": "9.99",
            "description": "Sandwich", "expense_type": "food",
        }, follow_redirects=True)
        assert res.status_code == 200
        assert b"Sandwich" in res.data

    def test_flash_message_on_success(self, client):
        res = client.post("/new", data={
            "date": "2026-04-15", "cost_gbp": "5.00",
            "description": "Test", "expense_type": "food",
        }, follow_redirects=True)
        assert b"Expense added" in res.data


class TestDetailPage:
    def test_returns_200(self, client, seeded):
        assert client.get("/detail/1").status_code == 200

    def test_shows_expense_data(self, client, seeded):
        res = client.get("/detail/1")
        assert b"Coffee" in res.data
        assert b"4.50" in res.data

    def test_has_breadcrumb(self, client, seeded):
        soup = BeautifulSoup(client.get("/detail/1").data, "html.parser")
        nav = soup.find("nav", {"aria-label": "breadcrumb"})
        assert nav is not None

    def test_has_delete_button(self, client, seeded):
        soup = BeautifulSoup(client.get("/detail/1").data, "html.parser")
        btn = soup.find("button", string="Delete")
        assert btn is not None

    def test_nonexistent_returns_404(self, client):
        assert client.get("/detail/999").status_code == 404


class TestDeleteAction:
    def test_redirects_to_list(self, client, seeded):
        res = client.post("/delete/1")
        assert res.status_code == 302

    def test_expense_gone_after_delete(self, client, seeded):
        client.post("/delete/1")
        res = client.get("/", follow_redirects=True)
        assert b"Coffee" not in res.data

    def test_flash_message(self, client, seeded):
        res = client.post("/delete/1", follow_redirects=True)
        assert b"Expense deleted" in res.data


class TestSummaryPage:
    def test_returns_200(self, client, seeded):
        assert client.get("/summary").status_code == 200

    def test_shows_totals(self, client, seeded):
        res = client.get("/summary")
        assert b"4.50" in res.data
        assert b"22.00" in res.data

    def test_table_has_aria_label(self, client, seeded):
        soup = BeautifulSoup(client.get("/summary").data, "html.parser")
        table = soup.find("table")
        assert table.get("aria-label") == "Total spend by category"
