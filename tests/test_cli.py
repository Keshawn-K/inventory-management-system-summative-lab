import pytest
from unittest.mock import MagicMock
import cli


def test_list_items(monkeypatch):
    fake_response = MagicMock()
    fake_response.raise_for_status.return_value = None
    fake_response.json.return_value = [{"id": 1, "name": "Item One"}]
    monkeypatch.setattr(cli.requests, "get", lambda url: fake_response)

    items = cli.list_items("http://localhost:5000")
    assert items == [{"id": 1, "name": "Item One"}]


def test_view_item(monkeypatch):
    fake_response = MagicMock()
    fake_response.raise_for_status.return_value = None
    fake_response.json.return_value = {"id": 1, "name": "Item One"}
    monkeypatch.setattr(cli.requests, "get", lambda url: fake_response)

    item = cli.view_item("http://localhost:5000", 1)
    assert item["id"] == 1


def test_add_item(monkeypatch):
    fake_response = MagicMock()
    fake_response.raise_for_status.return_value = None
    fake_response.json.return_value = {"id": 3, "name": "New Item"}
    monkeypatch.setattr(cli.requests, "post", lambda url, json: fake_response)

    item = cli.add_item("http://localhost:5000", "New Item", 2.5, 7, barcode="000", brand="BrandX")
    assert item["name"] == "New Item"


def test_fetch_external_details(monkeypatch):
    fake_response = MagicMock()
    fake_response.raise_for_status.return_value = None
    fake_response.json.return_value = {
        "status": 1,
        "product": {"product_name": "Sample", "brands": "SampleBrand", "ingredients_text": "Water, sugar"}
    }
    monkeypatch.setattr(cli.requests, "get", lambda url, params=None, timeout=None: fake_response)

    details = cli.fetch_external_details(barcode="000")
    assert details["product_name"] == "Sample"
