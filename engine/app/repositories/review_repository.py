import logging

from sqlalchemy import func
from sqlalchemy.exc import SQLAlchemyError

from engine.app.models.reviews import ReviewsModel
from engine.app.models import db


log = logging.getLogger("mercado-livre." + __name__)


class ReviewRepository:

    def create(self, data: dict):
        try:
            review = ReviewsModel(**data)
            db.session.add(review)
            db.session.commit()
            log.info(f"Review created successfully: {review.id}")
            return review
        except SQLAlchemyError as e:
            db.session.rollback()
            log.exception(f"Database error while creating review. Error: {e}")
            raise

    def get_item_rating_summary(self, item_id: str):
        try:
            avg, count = ReviewsModel.query.with_entities(
                func.avg(ReviewsModel.rating),
                func.count(ReviewsModel.id)
            ).filter(ReviewsModel.item_id == item_id).one()
            return {
                "average": float(avg) if avg is not None else 0,
                "count": count
            }
        except SQLAlchemyError as e:
            log.exception(f"Database error while calculating rating summary for item {item_id}. Error: {e}")
            raise

    def list_by_item_id(self, item_id: str):
        try:
            return ReviewsModel.query.filter(
                ReviewsModel.item_id == item_id
            ).order_by(ReviewsModel.created_at.desc()).all()
        except SQLAlchemyError as e:
            log.exception(f"Database error while listing reviews for item {item_id}. Error: {e}")
            raise
