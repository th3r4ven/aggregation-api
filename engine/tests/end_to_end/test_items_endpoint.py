from engine.tests.end_to_end import ItemDetailAPIE2ETest
from engine.app.models.items import ItemsModel
from engine.app.models.reviews import ReviewsModel

from jsonschema import validate


class ItemEndpointE2ETest(ItemDetailAPIE2ETest):

    def test_list_items(self):
        self.client.post("/api/items", json={
            "category_name": "Tech",
            "currency": "BRL",
            "description": "Notebook com 16GB RAM e RTX",
            "photos": [
                "https://example.com/notebook-1.jpg",
                "https://example.com/notebook-2.jpg"
            ],
            "price": 4999.9,
            "seller_id": "seller-123",
            "stock": 20,
            "title": "Desktop Gamer 3"
        })

        response = self.client.get("/api/items")

        self.assertEqual(response.status_code, 200)

        data = response.get_json()

        assert_schema(data, LIST_ITEMS_SCHEMA)

        self.assertEqual(data["pagination"]["total"], 1)



    def test_get_item_detail(self):
        create = self.client.post("/api/items", json={
            "category_name": "Tech",
            "currency": "BRL",
            "description": "Notebook com 16GB RAM e RTX",
            "photos": [
                "https://example.com/notebook-1.jpg",
                "https://example.com/notebook-2.jpg"
            ],
            "price": 4999.9,
            "seller_id": "seller-123",
            "stock": 20,
            "title": "Desktop Gamer 3"
        })

        item_id = create.get_json()["id"]

        response = self.client.get(f"/api/items/{item_id}")

        self.assertEqual(response.status_code, 200)

        data = response.get_json()

        assert_schema(data, ITEM_DETAIL_SCHEMA)


    def test_create_item_success(self):
        payload = {
            "category_name": "Tech",
            "currency": "BRL",
            "description": "Notebook com 16GB RAM e RTX",
            "photos": [
                "https://example.com/notebook-1.jpg",
                "https://example.com/notebook-2.jpg"
            ],
            "price": 4999.9,
            "seller_id": "seller-123",
            "stock": 20,
            "title": "Desktop Gamer 3"
        }

        response = self.client.post("/api/items", json=payload)

        self.assertEqual(response.status_code, 201)

        data = response.get_json()
        item_id = data["id"]

        assert_schema(data, ITEM_SCHEMA)

        db_item = ItemsModel.query.get(item_id)

        self.assertIsNotNone(db_item)
        self.assertEqual(db_item.title, "Desktop Gamer 3")
        self.assertEqual(float(db_item.price), 4999.9)


    def test_update_item(self):
        create = self.client.post("/api/items", json={
            "category_name": "Tech",
            "currency": "BRL",
            "description": "Notebook com 16GB RAM e RTX",
            "photos": [
                "https://example.com/notebook-1.jpg",
                "https://example.com/notebook-2.jpg"
            ],
            "price": 4999.9,
            "seller_id": "seller-123",
            "stock": 20,
            "title": "Desktop Gamer 3"
        })

        item_id = create.get_json()["id"]

        response = self.client.put(f"/api/items/{item_id}", json={
            "category_name": "Tech",
            "currency": "BRL",
            "description": "Notebook com 16GB RAM e RTX",
            "photos": [
                "https://example.com/notebook-1.jpg",
                "https://example.com/notebook-2.jpg"
            ],
            "price": 100,
            "seller_id": "seller-123",
            "stock": 20,
            "title": "New"
        })

        self.assertEqual(response.status_code, 200)

        db_item = ItemsModel.query.get(item_id)

        self.assertEqual(db_item.title, "New")
        self.assertEqual(float(db_item.price), 100.0)


    def test_delete_item(self):
        create = self.client.post("/api/items", json={
            "category_name": "Tech",
            "currency": "BRL",
            "description": "Notebook com 16GB RAM e RTX",
            "photos": [
                "https://example.com/notebook-1.jpg",
                "https://example.com/notebook-2.jpg"
            ],
            "price": 4999.9,
            "seller_id": "seller-123",
            "stock": 20,
            "title": "Desktop Gamer 3"
        })

        item_id = create.get_json()["id"]

        response = self.client.delete(f"/api/items/{item_id}")

        self.assertEqual(response.status_code, 204)

        db_item = ItemsModel.query.get(item_id)

        self.assertIsNone(db_item)


    def test_create_review(self):
        create = self.client.post("/api/items", json={
            "category_name": "Tech",
            "currency": "BRL",
            "description": "Notebook com 16GB RAM e RTX",
            "photos": [
                "https://example.com/notebook-1.jpg",
                "https://example.com/notebook-2.jpg"
            ],
            "price": 4999.9,
            "seller_id": "seller-123",
            "stock": 20,
            "title": "Desktop Gamer 3"
        })

        item_id = create.get_json()["id"]

        response = self.client.post(f"/api/items/{item_id}/review", json={
            "author": "Taynna",
            "comment": "Muito bom",
            "rating": 5
        })

        self.assertEqual(response.status_code, 201)

        db_review = ReviewsModel.query.filter_by(item_id=item_id).first()

        data = response.get_json()

        assert_schema(data, REVIEW_SCHEMA)

        self.assertIsNotNone(db_review)
        self.assertEqual(float(db_review.rating), 5.0)


def assert_schema(data, schema):
    validate(instance=data, schema=schema)


# Endpoints: Create/Detail
ITEM_SCHEMA = {
    "type": "object",
    "required": [
        "id", "title", "price", "currency", "seller_id",
        "category_id", "photos", "stock", "created_at", "updated_at"
    ],
    "properties": {
        "id": {"type": "string"},
        "title": {"type": "string"},
        "description": {"type": "string"},
        "price": {"type": "number"},
        "currency": {"type": "string"},
        "seller_id": {"type": "string"},
        "category_id": {"type": "string"},
        "photos": {
            "type": "array",
            "items": {"type": "string"}
        },
        "stock": {"type": "integer"},
        "created_at": {"type": "string"},
        "updated_at": {"type": "string"}
    }
}


# Endpoints: Related and general items listing
ITEM_LIST_SCHEMA = {
    "type": "object",
    "required": ["id", "title", "price", "currency", "photos", "rating"],
    "properties": {
        "id": {"type": "string"},
        "title": {"type": "string"},
        "price": {"type": "number"},
        "currency": {"type": "string"},
        "photos": {
            "type": "array",
            "items": {"type": "string"}
        },
        "rating": {"type": "number"}
    }
}


# Endpoint: Item listing
PAGINATION_SCHEMA = {
    "type": "object",
    "required": ["offset", "limit", "total", "has_next", "has_prev"],
    "properties": {
        "offset": {"type": "integer"},
        "limit": {"type": "integer"},
        "total": {"type": "integer"},
        "has_next": {"type": "boolean"},
        "has_prev": {"type": "boolean"}
    }
}


# Endpoint: Item listing
LIST_ITEMS_SCHEMA = {
    "type": "object",
    "required": ["items", "pagination"],
    "properties": {
        "items": {
            "type": "array",
            "items": ITEM_LIST_SCHEMA
        },
        "pagination": PAGINATION_SCHEMA
    }
}



# Endpoints: Review
REVIEW_SCHEMA = {
    "type": "object",
    "required": ["id", "item_id", "rating", "comment", "author"],
    "properties": {
        "id": {"type": "string"},
        "item_id": {"type": "string"},
        "rating": {"type": "number"},
        "comment": {"type": "string"},
        "author": {"type": "string"},
        "created_at": {"type": "string"}
    }
}


# Endpoints: Item detail
REVIEWS_CONTAINER_SCHEMA = {
    "type": "object",
    "required": ["items", "summary"],
    "properties": {
        "items": {
            "type": "array",
            "items": REVIEW_SCHEMA
        },
        "summary": {
            "type": "object",
            "required": ["average", "count"],
            "properties": {
                "average": {"type": "number"},
                "count": {"type": "integer"}
            }
        }
    }
}


# Endpoint: Item detail
CATEGORY_SCHEMA = {
    "type": "object",
    "required": ["id", "name"],
    "properties": {
        "id": {"type": "string"},
        "name": {"type": "string"}
    }
}


# Endpoint: Item detail
SELLER_SCHEMA = {
    "type": "object",
    "required": ["id", "nickname"],
    "properties": {
        "id": {"type": "string"},
        "nickname": {"type": "string"},
        "official_store": {"type": "boolean"},
        "positive_rating": {"type": "number"},
        "sales_completed": {"type": "integer"},
        "seller_level": {"type": "string"},
        "location": {
            "type": "object",
            "properties": {
                "city": {"type": "string"},
                "state": {"type": "string"}
            }
        }
    }
}


# Endpoint: Item detail
ITEM_DETAIL_SCHEMA = {
    "type": "object",
    "required": ["item", "seller", "category", "related_items", "reviews"],
    "properties": {
        "item": ITEM_SCHEMA,
        "seller": SELLER_SCHEMA,
        "category": CATEGORY_SCHEMA,
        "related_items": {
            "type": "array",
            "items": ITEM_LIST_SCHEMA
        },
        "reviews": REVIEWS_CONTAINER_SCHEMA
    }
}


