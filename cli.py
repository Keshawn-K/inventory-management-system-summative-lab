import argparse
import requests
import sys

DEFAULT_SERVER = "http://127.0.0.1:5000"


def list_items(base_url):
    response = requests.get(f"{base_url}/inventory")
    response.raise_for_status()
    return response.json()


def view_item(base_url, item_id):
    response = requests.get(f"{base_url}/inventory/{item_id}")
    response.raise_for_status()
    return response.json()


def add_item(base_url, name, price, quantity, barcode=None, brand=None):
    payload = {
        "name": name,
        "price": price,
        "quantity": quantity,
        "barcode": barcode,
        "brand": brand,
    }
    response = requests.post(f"{base_url}/inventory", json=payload)
    response.raise_for_status()
    return response.json()


def update_item(base_url, item_id, name=None, price=None, quantity=None, barcode=None, brand=None, status=None):
    payload = {}
    if name is not None:
        payload["name"] = name
    if price is not None:
        payload["price"] = price
    if quantity is not None:
        payload["quantity"] = quantity
    if barcode is not None:
        payload["barcode"] = barcode
    if brand is not None:
        payload["brand"] = brand
    if status is not None:
        payload["status"] = status

    response = requests.patch(f"{base_url}/inventory/{item_id}", json=payload)
    response.raise_for_status()
    return response.json()


def delete_item(base_url, item_id):
    response = requests.delete(f"{base_url}/inventory/{item_id}")
    response.raise_for_status()
    return response.json()


def fetch_external_details(barcode=None, query=None):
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
    }


def print_item(item):
    print(f"ID: {item.get('id')}")
    print(f"Name: {item.get('name')}")
    print(f"Brand: {item.get('brand')}")
    print(f"Barcode: {item.get('barcode')}")
    print(f"Quantity: {item.get('quantity')}")
    print(f"Price: ${item.get('price')}")
    print(f"Status: {item.get('status')}")
    for extra in ["product_name", "brands", "ingredients_text"]:
        if item.get(extra):
            print(f"{extra.replace('_', ' ').title()}: {item.get(extra)}")
    print("---")


def main():
    parser = argparse.ArgumentParser(description="Inventory Management CLI")
    parser.add_argument("--server", default=DEFAULT_SERVER, help="Base URL for the inventory API")
    subparsers = parser.add_subparsers(dest="command", required=True)

    subparsers.add_parser("list", help="List all inventory items")

    view_parser = subparsers.add_parser("view", help="View a single inventory item")
    view_parser.add_argument("item_id", type=int)

    add_parser = subparsers.add_parser("add", help="Add a new inventory item")
    add_parser.add_argument("--name", required=True)
    add_parser.add_argument("--price", type=float, required=True)
    add_parser.add_argument("--quantity", type=int, required=True)
    add_parser.add_argument("--barcode")
    add_parser.add_argument("--brand")

    update_parser = subparsers.add_parser("update", help="Update an existing inventory item")
    update_parser.add_argument("item_id", type=int)
    update_parser.add_argument("--name")
    update_parser.add_argument("--price", type=float)
    update_parser.add_argument("--quantity", type=int)
    update_parser.add_argument("--barcode")
    update_parser.add_argument("--brand")
    update_parser.add_argument("--status", choices=["in_stock", "out_of_stock"])

    delete_parser = subparsers.add_parser("delete", help="Delete an inventory item")
    delete_parser.add_argument("item_id", type=int)

    lookup_parser = subparsers.add_parser("lookup", help="Fetch product details from OpenFoodFacts")
    lookup_group = lookup_parser.add_mutually_exclusive_group(required=True)
    lookup_group.add_argument("--barcode")
    lookup_group.add_argument("--query")

    args = parser.parse_args()
    base_url = args.server

    try:
        if args.command == "list":
            items = list_items(base_url)
            for item in items:
                print_item(item)
        elif args.command == "view":
            item = view_item(base_url, args.item_id)
            print_item(item)
        elif args.command == "add":
            item = add_item(base_url, args.name, args.price, args.quantity, barcode=args.barcode, brand=args.brand)
            print("Created item:")
            print_item(item)
        elif args.command == "update":
            item = update_item(base_url, args.item_id, name=args.name, price=args.price, quantity=args.quantity, barcode=args.barcode, brand=args.brand, status=args.status)
            print("Updated item:")
            print_item(item)
        elif args.command == "delete":
            result = delete_item(base_url, args.item_id)
            print(result.get("message"))
        elif args.command == "lookup":
            result = fetch_external_details(barcode=args.barcode, query=args.query)
            if not result:
                print("No product details found.")
            else:
                print("Product details:")
                for key, value in result.items():
                    print(f"{key.replace('_', ' ').title()}: {value}")
    except requests.HTTPError as exc:
        print(f"HTTP error: {exc}", file=sys.stderr)
        sys.exit(1)
    except requests.RequestException as exc:
        print(f"Request failed: {exc}", file=sys.stderr)
        sys.exit(1)
    except ValueError as exc:
        print(f"Invalid request: {exc}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
