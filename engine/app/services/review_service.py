import logging

from sqlalchemy.exc import SQLAlchemyError
from werkzeug.exceptions import InternalServerError, NotFound

from engine.app.repositories import ItemRepository, ReviewRepository


log = logging.getLogger("mercado-livre." + __name__)


class ReviewService:

    def __init__(self, review_repository=None, item_repository=None):
        self.review_repository = review_repository or ReviewRepository()
        self.item_repository = item_repository or ItemRepository()

    def create_review(self, item_id: str, data: dict):
        try:
            item = self.item_repository.get_by_id(item_id)
            if not item:
                log.warning(f"Item not found for review creation: {item_id}")
                raise NotFound("Item not found")

            payload = dict(data)
            payload["item_id"] = item_id
            review = self.review_repository.create(payload)

            data = review.serialized
            data["rating"] = float(data["rating"])
            return data

        except SQLAlchemyError as e:
            log.exception(f"Failed to create review for item {item_id}. Error: {e}")
            raise InternalServerError("Could not create review, try again")
        except NotFound:
            raise
        except Exception as e:
            log.exception(f"Unexpected error while creating review for item {item_id}. Error: {e}")
            raise

    def get_item_rating_summary(self, item_id: str):
        try:
            return self.review_repository.get_item_rating_summary(item_id)
        except SQLAlchemyError as e:
            log.exception(f"Failed to get rating summary for item {item_id}. Error: {e}")
            raise InternalServerError("Could not calculate item rating")
        except Exception as e:
            log.exception(f"Unexpected error while getting rating summary for item {item_id}. Error: {e}")
            raise

    def list_item_reviews(self, item_id: str):
        try:
            reviews = self.review_repository.list_by_item_id(item_id)
            return [self._review_to_dict(review) for review in reviews]
        except SQLAlchemyError as e:
            log.exception(f"Failed to list reviews for item {item_id}. Error: {e}")
            raise InternalServerError("Could not fetch item reviews")
        except Exception as e:
            log.exception(f"Unexpected error while listing reviews for item {item_id}. Error: {e}")
            raise

    def get_reviews_data(self, item_id: str):
        return {
            "summary": self.get_item_rating_summary(item_id),
            "items": self.list_item_reviews(item_id)
        }

    @staticmethod
    def _review_to_dict(review):
        data = review.serialized
        data["rating"] = float(data["rating"])
        return data
