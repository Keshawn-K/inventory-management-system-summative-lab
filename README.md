# Inventory Management System

A Flask-based REST API and CLI interface for managing inventory with optional product enrichment from OpenFoodFacts.

## Features

- CRUD inventory operations via REST API
- In-memory simulated storage using a Python list
- External product lookup from OpenFoodFacts by barcode or name
- CLI tool for add/view/list/update/delete/lookup
- Unit tests for API routes and CLI helpers

## Installation

1. Create a virtual environment:

```bash
python3 -m venv venv
source venv/bin/activate
```

2. Install dependencies:

```bash
pip install -r requirements.txt
```

## Running the API

Start the Flask server:

```bash
python app.py
```

The API will be available at `http://127.0.0.1:5000`.

## API Endpoints

- `GET /inventory` - Fetch all inventory items
- `GET /inventory/<id>` - Fetch one item by ID
- `POST /inventory` - Create a new item
- `PATCH /inventory/<id>` - Update an item
- `DELETE /inventory/<id>` - Delete an item

### Example POST payload

```json
{
  "name": "Organic Almond Milk",
  "price": 3.99,
  "quantity": 20,
  "barcode": "072120074620",
  "brand": "Silk"
}
```

## CLI Usage

Run the CLI after starting the Flask server.

List items:

```bash
python cli.py list
```

View an item:

```bash
python cli.py view 1
```

Add an item:

```bash
python cli.py add --name "New Snack" --price 2.49 --quantity 12 --barcode 123456789012 --brand "Acme"
```

Update an item:

```bash
python cli.py update 1 --price 4.99 --quantity 15
```

Delete an item:

```bash
python cli.py delete 1
```

Lookup product details from OpenFoodFacts:

```bash
python cli.py lookup --barcode 072120074620
```

## Tests

Run tests with:

```bash
pytest
```

## Notes

- The inventory is stored in memory and resets when the app restarts.
- External product lookups use the OpenFoodFacts public API.
- The CLI uses the API server at `http://127.0.0.1:5000` by default.
