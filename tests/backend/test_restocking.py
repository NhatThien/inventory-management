"""
Tests for restocking API endpoints.
"""
import pytest
from datetime import datetime

from mock_data import orders


@pytest.fixture
def restore_orders():
    """POST /api/restocking/orders appends to the shared in-memory orders list.

    Snapshot the list before the test and restore it afterwards so restocking
    orders do not leak into other tests.
    """
    snapshot = list(orders)
    yield
    orders[:] = snapshot


class TestRestockingRecommendations:
    """Test suite for GET /api/restocking/recommendations."""

    def test_recommendations_within_budget(self, client):
        """Total cost never exceeds the budget and remaining budget is consistent."""
        response = client.get("/api/restocking/recommendations", params={"budget": 25000})
        assert response.status_code == 200

        data = response.json()
        assert data["budget"] == 25000
        assert data["total_cost"] <= 25000
        assert data["remaining_budget"] == pytest.approx(25000 - data["total_cost"], abs=0.01)

    def test_recommendations_line_math(self, client):
        """Each item's shortfall and line cost follow the documented formula."""
        response = client.get("/api/restocking/recommendations", params={"budget": 25000})
        items = response.json()["items"]
        assert len(items) > 0

        for item in items:
            assert item["shortfall"] > 0
            assert item["shortfall"] == item["forecasted_demand"] - item["quantity_on_hand"]
            assert item["line_cost"] == pytest.approx(item["shortfall"] * item["unit_cost"], abs=0.01)

    def test_recommendations_sorted_by_shortfall(self, client):
        """Items are ordered largest shortfall first."""
        response = client.get("/api/restocking/recommendations", params={"budget": 25000})
        shortfalls = [item["shortfall"] for item in response.json()["items"]]
        assert shortfalls == sorted(shortfalls, reverse=True)

    def test_recommendations_zero_budget_returns_no_items(self, client):
        """A zero budget recommends nothing."""
        response = client.get("/api/restocking/recommendations", params={"budget": 0})
        assert response.status_code == 200

        data = response.json()
        assert data["items"] == []
        assert data["total_cost"] == 0
        assert data["remaining_budget"] == 0

    def test_recommendations_small_budget_excludes_expensive_items(self, client):
        """Every recommended line fits within a small budget."""
        response = client.get("/api/restocking/recommendations", params={"budget": 100})
        data = response.json()

        assert data["total_cost"] <= 100
        for item in data["items"]:
            assert item["line_cost"] <= 100

    def test_recommendations_negative_budget_rejected(self, client):
        """A negative budget returns 400."""
        response = client.get("/api/restocking/recommendations", params={"budget": -1})
        assert response.status_code == 400
        assert "budget" in response.json()["detail"].lower()

    def test_recommendations_missing_budget_rejected(self, client):
        """A missing budget parameter returns 422 from FastAPI validation."""
        response = client.get("/api/restocking/recommendations")
        assert response.status_code == 422


class TestRestockingOrders:
    """Test suite for POST /api/restocking/orders."""

    def test_place_order_returns_201(self, client, restore_orders):
        """A valid order is created with restocking metadata."""
        response = client.post(
            "/api/restocking/orders",
            json={"items": [{"sku": "WDG-001", "quantity": 10}]},
        )
        assert response.status_code == 201

        order = response.json()
        assert order["source"] == "restocking"
        assert order["status"] == "Processing"
        assert order["customer"] == "Internal Restocking"
        assert order["order_number"].startswith("RST-")
        assert order["items"][0]["sku"] == "WDG-001"
        assert order["items"][0]["quantity"] == 10
        assert order["total_value"] == pytest.approx(10 * order["items"][0]["unit_price"], abs=0.01)

    def test_place_order_delivery_uses_lead_time(self, client, restore_orders):
        """Expected delivery is order_date plus lead_time_days."""
        response = client.post(
            "/api/restocking/orders",
            json={"items": [{"sku": "WDG-001", "quantity": 1}]},
        )
        order = response.json()

        assert isinstance(order["lead_time_days"], int)
        assert order["lead_time_days"] > 0

        ordered = datetime.fromisoformat(order["order_date"])
        expected = datetime.fromisoformat(order["expected_delivery"])
        assert (expected - ordered).days == order["lead_time_days"]

    def test_placed_order_visible_in_orders_list(self, client, restore_orders):
        """A placed restocking order appears in GET /api/orders with its source."""
        created = client.post(
            "/api/restocking/orders",
            json={"items": [{"sku": "GSK-203", "quantity": 5}]},
        ).json()

        all_orders = client.get("/api/orders").json()
        match = [o for o in all_orders if o["id"] == created["id"]]

        assert len(match) == 1
        assert match[0]["source"] == "restocking"

    def test_place_order_unknown_sku_returns_404(self, client, restore_orders):
        """An unknown SKU returns 404 and creates no order."""
        before = len(orders)
        response = client.post(
            "/api/restocking/orders",
            json={"items": [{"sku": "NOPE-999", "quantity": 1}]},
        )
        assert response.status_code == 404
        assert len(orders) == before

    def test_place_order_zero_quantity_returns_400(self, client, restore_orders):
        """A quantity below 1 returns 400."""
        response = client.post(
            "/api/restocking/orders",
            json={"items": [{"sku": "WDG-001", "quantity": 0}]},
        )
        assert response.status_code == 400

    def test_place_order_empty_items_returns_400(self, client, restore_orders):
        """An order with no items returns 400."""
        response = client.post("/api/restocking/orders", json={"items": []})
        assert response.status_code == 400


class TestRestockingBusinessRules:
    """Restocking orders are purchases: they must not inflate revenue or re-order the same shortfall."""

    def test_restocking_order_excluded_from_dashboard_revenue(self, client, restore_orders):
        """Placing a restocking order leaves total_orders_value unchanged."""
        before = client.get("/api/dashboard/summary").json()["total_orders_value"]
        client.post(
            "/api/restocking/orders",
            json={"items": [{"sku": "WDG-001", "quantity": 100}]},
        )
        after = client.get("/api/dashboard/summary").json()["total_orders_value"]
        assert after == pytest.approx(before, abs=0.01)

    def test_restocking_order_excluded_from_monthly_trends(self, client, restore_orders):
        """Restocking orders do not add revenue to the monthly trends report."""
        before = client.get("/api/reports/monthly-trends").json()
        client.post(
            "/api/restocking/orders",
            json={"items": [{"sku": "WDG-001", "quantity": 100}]},
        )
        after = client.get("/api/reports/monthly-trends").json()
        assert after == before

    def test_open_restocking_order_removes_item_from_recommendations(self, client, restore_orders):
        """Once an order covers the full shortfall, the item is no longer recommended."""
        budget = 10_000_000
        items = client.get("/api/restocking/recommendations", params={"budget": budget}).json()["items"]
        wdg = next(i for i in items if i["sku"] == "WDG-001")

        client.post(
            "/api/restocking/orders",
            json={"items": [{"sku": "WDG-001", "quantity": wdg["shortfall"]}]},
        )

        after = client.get("/api/restocking/recommendations", params={"budget": budget}).json()["items"]
        assert all(i["sku"] != "WDG-001" for i in after)

    def test_restocking_order_gets_warehouse_and_category(self, client, restore_orders):
        """Restocking orders carry warehouse and category so Orders filters keep them."""
        order = client.post(
            "/api/restocking/orders",
            json={"items": [{"sku": "WDG-001", "quantity": 1}]},
        ).json()
        assert order["warehouse"] is not None
        assert order["category"] is not None
