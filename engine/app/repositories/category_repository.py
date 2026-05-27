import logging

from sqlalchemy.exc import SQLAlchemyError

from engine.app.models import db
from engine.app.models.category import CategoryModel


log = logging.getLogger("mercado-livre." + __name__)


class CategoryRepository:

    def get_by_id(self, category_id: str):
        try:
            return CategoryModel.query.filter_by(id=category_id).first()
        except SQLAlchemyError as e:
            log.exception(f"Database error while searching category by id: {category_id}. Error: {e}")
            raise

    def get_by_name(self, name: str):
        try:
            return CategoryModel.query.filter_by(name=name).first()
        except SQLAlchemyError as e:
            log.exception(f"Database error while searching category by name: {name}. Error: {e}")
            raise

    def create(self, name: str):
        try:
            category = CategoryModel(name=name)
            db.session.add(category)
            db.session.commit()
            log.info(f"Category created successfully: {name}")
            return category
        except SQLAlchemyError as e:
            db.session.rollback()
            log.exception(f"Database error while creating category: {name}. Error: {e}")
            raise
