from flask import Blueprint

items_api = Blueprint("items_api", __name__, url_prefix="/api")


from engine.app.routes.items.routes import *
