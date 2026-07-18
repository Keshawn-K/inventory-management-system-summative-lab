inventory_items = [
    {
        "id": 1,
        "name": "Organic Almond Milk",
        "brand": "Silk",
        "barcode": "072120074620",
        "quantity": 40,
        "price": 3.99,
        "status": "in_stock",
        "product_name": "Organic Almond Milk",
        "brands": "Silk",
        "ingredients_text": "Filtered water, almonds, cane sugar, sea salt, gellan gum, locust bean gum, natural flavor, vitamin E (mixed tocopherols)."
    },
    {
        "id": 2,
        "name": "Classic Peanut Butter",
        "brand": "Jif",
        "barcode": "028400104838",
        "quantity": 25,
        "price": 4.49,
        "status": "in_stock",
        "product_name": "Creamy Peanut Butter",
        "brands": "Jif",
        "ingredients_text": "Roasted peanuts, sugar, hydrogenated vegetable oils (rapeseed and cottonseed), mono and diglycerides, salt."
    }
]

def get_next_id():
    if not inventory_items:
        return 1
    return max(item["id"] for item in inventory_items) + 1

def find_item(item_id):
    return next((item for item in inventory_items if item["id"] == item_id), None)
