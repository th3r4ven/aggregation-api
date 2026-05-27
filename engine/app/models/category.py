from engine.app.models.default import DefaultModel
from engine.app.models import db


class CategoryModel(db.Model, DefaultModel):

    __tablename__ = "categories"

    name = db.Column(db.String(50), nullable=False, unique=True)
    items = db.relationship("ItemsModel", back_populates="category", lazy=True)


