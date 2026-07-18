import pytest
from app import app, inventory_items


@pytest.fixture(autouse=True)
def restore_inventory():
    original = [item.copy() for item in inventory_items]
    yield
    inventory_items.clear()
    inventory_items.extend(original)


@pytest.fixture
def client():
    with app.test_client() as client:
        yield client


def test_get_all_inventory(client):
    response = client.get("/inventory")
    assert response.status_code == 200
    assert isinstance(response.json, list)
    assert len(response.json) >= 2


def test_get_single_inventory_item(client):
    response = client.get("/inventory/1")
    assert response.status_code == 200
    assert response.json["id"] == 1


def test_add_inventory_item(client, monkeypatch):
    monkeypatch.setattr("app.fetch_product_details", lambda barcode, query: {"product_name": "Test Product", "brands": "Test Brand", "ingredients_text": "Test ingredients."})
    payload = {"name": "Test Item", "price": 9.99, "quantity": 10, "barcode": "123456789012"}
    response = client.post("/inventory", json=payload)
    assert response.status_code == 201
    assert response.json["name"] == "Test Item"
    assert response.json["product_name"] == "Test Product"


def test_update_inventory_item(client):
    response = client.patch("/inventory/1", json={"price": 5.49, "quantity": 0})
    assert response.status_code == 200
    assert response.json["price"] == 5.49
    assert response.json["status"] == "out_of_stock"


def test_delete_inventory_item(client):
    response = client.delete("/inventory/2")
    assert response.status_code == 200
    assert response.json["message"] == "Item deleted"
    assert client.get("/inventory/2").status_code == 404
