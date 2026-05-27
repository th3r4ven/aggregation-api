import json
import logging

from sqlalchemy.exc import SQLAlchemyError
from werkzeug.exceptions import BadRequest, InternalServerError, NotFound

from engine.app.repositories import CategoryRepository


log = logging.getLogger("mercado-livre." + __name__)


class CategoryService:

    def __init__(self, category_repository=None):
        self.category_repository = category_repository or CategoryRepository()

    def get_or_create_category_id(self, category_name: str):

        category_name = category_name.strip()
        if not category_name:
            log.warning("Empty category_name received")
            raise BadRequest("category_name cannot be empty")

        try:
            category = self.category_repository.get_by_name(category_name)
            if category:
                log.info(f"Category found for name: {category_name}")
                return category.id

            category = self.category_repository.create(category_name)
            log.info(f"Category created and resolved for name: {category_name}")
            return category.id
        except SQLAlchemyError as e:
            log.exception(f"Failed to resolve category id for category_name: {category_name}. Error: {e}")
            raise InternalServerError("Could not resolve category, try again")
        except Exception as e:
            log.exception(f"Unexpected error while resolving category id for category_name: {category_name}. Error: {e}")
            raise InternalServerError("Unexpected error while resolving category")

    def get_category_detail(self, category_id: str):
        try:
            category = self.category_repository.get_by_id(category_id)
            if not category:
                log.warning(f"Category not found for category_id={category_id}")
                raise NotFound("Category not found")

            return {
                "id": category.id,
                "name": category.name
            }
        except SQLAlchemyError as e:
            log.exception(f"Failed to get category detail for category_id={category_id}. Error: {e}")
            raise InternalServerError("Could not fetch category detail")
        except NotFound:
            raise
        except Exception as e:
            log.exception(f"Unexpected error while getting category detail for category_id={category_id}. Error: {e}")
            raise InternalServerError("Unexpected error while fetching category detail")


