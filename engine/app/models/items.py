from engine.app.models.default import DefaultModel
from engine.app.models import db


class ItemsModel(db.Model, DefaultModel):

    __tablename__ = 'items'

    title = db.Column(db.String(100), nullable=False)
    price = db.Column(db.Numeric(10, 2), nullable=False)
    currency = db.Column(db.String(3), nullable=False)
    photos = db.Column(db.Text, nullable=False)
    category_id = db.Column(db.String(36), db.ForeignKey('categories.id'), nullable=False)
    seller_id = db.Column(db.String(36), nullable=False)
    stock = db.Column(db.Integer(), nullable=False)
    description = db.Column(db.Text, nullable=False)
    category = db.relationship("CategoryModel", back_populates="items")
    reviews = db.relationship("ReviewsModel", back_populates="item", lazy=True, cascade="all, delete-orphan")


