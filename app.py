from flask import Flask, jsonify, request, abort
import requests
from inventory_data import inventory_items, get_next_id, find_item

app = Flask(__name__)


def fetch_product_details(barcode=None, query=None):
    if barcode:
        url = f"https://world.openfoodfacts.org/api/v0/product/{barcode}.json"
        params = {}
    elif query:
        url = "https://world.openfoodfacts.org/cgi/search.pl"
        params = {
            "search_terms": query,
            "search_simple": 1,
            "action": "process",
            "json": 1,
            "page_size": 1,
        }
    else:
        raise ValueError("barcode or query is required")

    response = requests.get(url, params=params, timeout=5)
    response.raise_for_status()
    data = response.json()

    if barcode:
        if data.get("status") != 1 or "product" not in data:
            return {}
        product = data["product"]
    else:
        products = data.get("products") or []
        if not products:
            return {}
        product = products[0]

    return {
        "product_name": product.get("product_name", ""),
        "brands": product.get("brands", ""),
        "ingredients_text": product.get("ingredients_text", ""),
        "nutriments": product.get("nutriments", {}),
    }


@app.route("/inventory", methods=["GET"])
def get_inventory():
    return jsonify(inventory_items), 200


@app.route("/inventory/<int:item_id>", methods=["GET"])
def get_inventory_item(item_id):
    item = find_item(item_id)
    if not item:
        abort(404, description="Item not found")
    return jsonify(item), 200


@app.route("/inventory", methods=["POST"])
def add_inventory_item():
    payload = request.get_json(silent=True)
    if not payload:
        abort(400, description="JSON payload required")

    name = payload.get("name")
    price = payload.get("price")
    quantity = payload.get("quantity")
    barcode = payload.get("barcode")
    brand = payload.get("brand")

    if not name or price is None or quantity is None:
        abort(400, description="name, price, and quantity are required")

    new_item = {
        "id": get_next_id(),
        "name": name,
        "brand": brand or "Unknown",
        "barcode": barcode,
        "quantity": quantity,
        "price": price,
        "status": "in_stock" if quantity > 0 else "out_of_stock",
    }

    if barcode or name:
        details = fetch_product_details(barcode=barcode, query=name)
        new_item.update({k: v for k, v in details.items() if v})

    inventory_items.append(new_item)
    return jsonify(new_item), 201


@app.route("/inventory/<int:item_id>", methods=["PATCH"])
def update_inventory_item(item_id):
    item = find_item(item_id)
    if not item:
        abort(404, description="Item not found")

    payload = request.get_json(silent=True)
    if not payload:
        abort(400, description="JSON payload required")

    for key in ["name", "brand", "barcode", "quantity", "price", "status"]:
        if key in payload:
            item[key] = payload[key]

    if "quantity" in payload:
        item["status"] = "in_stock" if item["quantity"] > 0 else "out_of_stock"

    return jsonify(item), 200


@app.route("/inventory/<int:item_id>", methods=["DELETE"])
def delete_inventory_item(item_id):
    item = find_item(item_id)
    if not item:
        abort(404, description="Item not found")

    inventory_items.remove(item)
    return jsonify({"message": "Item deleted"}), 200


if __name__ == "__main__":
    app.run(debug=True)
