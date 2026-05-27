from engine.app.models.default import DefaultModel
from engine.app.models import db


class ReviewsModel(db.Model, DefaultModel):

    __tablename__ = "reviews"

    author = db.Column(db.String(50), nullable=False)
    comment = db.Column(db.String(500))
    rating = db.Column(db.Numeric(3, 2), nullable=False)
    item_id = db.Column(db.String(36), db.ForeignKey('items.id'), nullable=False)
    item = db.relationship("ItemsModel", back_populates="reviews")

