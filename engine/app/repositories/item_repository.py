import logging

from sqlalchemy.exc import SQLAlchemyError

from engine.app.models.items import ItemsModel
from engine.app.models import db


log = logging.getLogger("mercado-livre." + __name__)


class ItemRepository:

    def list_paginated(self, offset: int, limit: int):
        try:
            base_query = ItemsModel.query.order_by(ItemsModel.created_at.desc())
            query = base_query.with_entities(
                ItemsModel.id,
                ItemsModel.title,
                ItemsModel.price,
                ItemsModel.currency,
                ItemsModel.photos
            )

            return {
                "items": query.offset(offset).limit(limit).all(),
                "total": base_query.count()
            }
        except SQLAlchemyError as e:
            log.exception(f"Database error while listing items with offset={offset} and limit={limit}. Error: {e}")
            raise

    def get_by_id(self, item_id: str):
        try:
            return ItemsModel.query.filter_by(id=item_id).first()
        except SQLAlchemyError as e:
            log.exception(f"Database error while searching item by id: {item_id}. Error: {e}")
            raise

    def get_related_by_category(self, category_id: str, item_id: str, limit: int = 4):
        try:
            return ItemsModel.query.with_entities(
                ItemsModel.id,
                ItemsModel.title,
                ItemsModel.price,
                ItemsModel.currency,
                ItemsModel.photos
            ).filter(
                ItemsModel.category_id == category_id,
                ItemsModel.id != item_id
            ).order_by(ItemsModel.created_at.desc()).limit(limit).all()
        except SQLAlchemyError as e:
            log.exception(f"Database error while searching related items for category_id={category_id} and item_id={item_id}. Error: {e}")
            raise

    def create(self, data: dict):
        try:
            item = ItemsModel(**data)
            db.session.add(item)
            db.session.commit()
            log.info(f"Item created successfully: {item.id}")
            return item
        except SQLAlchemyError as e:
            db.session.rollback()
            log.exception(f"Database error while creating item. Error: {e}")
            raise

    def update(self, item: ItemsModel, data: dict):
        try:
            for key, value in data.items():
                setattr(item, key, value)

            db.session.add(item)
            db.session.commit()
            log.info(f"Item updated successfully: {item.id}")
            return item
        except SQLAlchemyError as e:
            db.session.rollback()
            log.exception(f"Database error while updating item: {item.id}. Error: {e}")
            raise

    def delete(self, item: ItemsModel):
        try:
            db.session.delete(item)
            db.session.commit()
            log.info(f"Item deleted successfully: {item.id}")
        except SQLAlchemyError as e:
            db.session.rollback()
            log.exception(f"Database error while deleting item: {item.id}. Error: {e}")
            raise
