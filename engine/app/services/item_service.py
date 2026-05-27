import json
import logging

from engine.app.repositories import ItemRepository
from engine.app.providers import SellerProvider
from engine.app.services.category_service import CategoryService
from engine.app.services.review_service import ReviewService
from sqlalchemy.exc import SQLAlchemyError
from werkzeug.exceptions import InternalServerError, NotFound


log = logging.getLogger("mercado-livre." + __name__)


class ItemService:

    DEFAULT_OFFSET = 0
    DEFAULT_LIMIT = 10
    MAX_LIMIT = 100

    def __init__(self, item_repository=None, category_service=None, review_service=None, seller_provider=None):
        self.item_repository = item_repository or ItemRepository()
        self.category_service = category_service or CategoryService()
        self.review_service = review_service or ReviewService()
        self.seller_provider = seller_provider or SellerProvider()

    def list_items(self, offset=None, limit=None):
        try:
            offset = max(offset or self.DEFAULT_OFFSET, 0)
            limit = max(limit or self.DEFAULT_LIMIT, 1)
            limit = min(limit, self.MAX_LIMIT)

            result = self.item_repository.list_paginated(offset=offset, limit=limit)

            return {
                "items": [self._item_list_to_dict(item) for item in result["items"]],
                "pagination": {
                    "offset": offset,
                    "limit": limit,
                    "total": result["total"],
                    "has_next": offset + limit < result["total"],
                    "has_prev": offset > 0,
                }
            }
        except SQLAlchemyError as e:
            log.exception(f"Failed to list items with offset={offset} and limit={limit}. Error: {e}")
            raise InternalServerError("Could not list items, try again")
        except Exception as e:
            log.exception(f"Unexpected error while listing items. Error: {e}")
            raise InternalServerError("Unexpected error while listing items")

    def create_item(self, data: dict):
        try:
            payload = dict(data)
            self.seller_provider.get_seller_info(payload["seller_id"])
            payload["category_id"] = self.category_service.get_or_create_category_id(payload.pop("category_name"))
            payload["photos"] = json.dumps(payload.get("photos", []))
            item = self.item_repository.create(payload)
            return self._item_to_dict(item)
        except SQLAlchemyError as e:
            log.exception(f"Failed to create item. Error: {e}")
            raise InternalServerError("Could not create item, try again")
        except Exception as e:
            log.exception(f"Unexpected error while creating item. Error: {e}")
            raise

    def update_item(self, item_id: str, data: dict):
        try:
            item = self.item_repository.get_by_id(item_id)
            if not item:
                log.warning(f"Item not found for update: {item_id}")
                raise NotFound("Item not found")

            payload = dict(data)
            self.seller_provider.get_seller_info(payload["seller_id"])
            payload["category_id"] = self.category_service.get_or_create_category_id(payload.pop("category_name"))
            payload["photos"] = json.dumps(payload.get("photos", []))
            updated_item = self.item_repository.update(item, payload)
            return self._item_to_dict(updated_item)
        except SQLAlchemyError as e:
            log.exception(f"Failed to update item {item_id}. Error: {e}")
            raise InternalServerError("Could not update item, try again")
        except NotFound:
            raise
        except Exception as e:
            log.exception(f"Unexpected error while updating item {item_id}. Error: {e}")
            raise

    def delete_item(self, item_id: str):
        try:
            item = self.item_repository.get_by_id(item_id)
            if not item:
                log.warning(f"Item not found for delete: {item_id}")
                raise NotFound("Item not found")

            self.item_repository.delete(item)
        except SQLAlchemyError as e:
            log.exception(f"Failed to delete item {item_id}. Error: {e}")
            raise InternalServerError("Could not delete item, try again")
        except NotFound:
            raise
        except Exception as e:
            log.exception(f"Unexpected error while deleting item {item_id}. Error: {e}")
            raise

    def get_item_detail(self, item_id: str):
        try:
            item = self.item_repository.get_by_id(item_id)
            if not item:
                log.warning(f"Item not found for detail: {item_id}")
                raise NotFound("Item not found")

            return {
                "item": self._item_to_dict(item),
                "seller": self.seller_provider.get_seller_info(item.seller_id),
                "related_items": self.get_related_items(
                    category_id=item.category_id,
                    item_id=item.id
                ),
                "category": self.category_service.get_category_detail(item.category_id),
                "reviews": self.review_service.get_reviews_data(item.id)
            }
        except NotFound:
            raise
        except SQLAlchemyError as e:
            log.exception(f"Failed to get item detail for item_id={item_id}. Error: {e}")
            raise InternalServerError("Could not fetch item detail")
        except Exception as e:
            log.exception(f"Unexpected error while getting item detail for item_id={item_id}. Error: {e}")
            raise

    def get_related_items(self, category_id: str, item_id: str):
        try:
            items = self.item_repository.get_related_by_category(category_id=category_id, item_id=item_id)
            return [self._item_list_to_dict(item) for item in items]
        except SQLAlchemyError as e:
            log.exception(f"Failed to get related items for category_id={category_id} and item_id={item_id}. Error: {e}")
            raise InternalServerError("Could not fetch related items")
        except Exception as e:
            log.exception(f"Unexpected error while getting related items for category_id={category_id} and item_id={item_id}. Error: {e}")
            raise InternalServerError("Unexpected error while fetching related items")

    @staticmethod
    def _item_to_dict(item):
        data = item.serialized
        photos = data.get("photos")
        data["price"] = float(data.get("price"))
        data["photos"] = json.loads(photos) if photos else []
        return data

    def _item_list_to_dict(self, item):
        photos = json.loads(item.photos) if item.photos else []
        rating_summary = self.review_service.get_item_rating_summary(item.id)

        return {
            "id": item.id,
            "title": item.title,
            "price": float(item.price),
            "currency": item.currency,
            "photos": photos,
            "rating": rating_summary["average"]
        }
