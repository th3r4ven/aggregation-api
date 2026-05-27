from flask import jsonify, request

from engine.app.routes.items import items_api
from engine.app.schemas import validate_request, ItemSchema, ReviewSchema
from engine.app.services import ItemService, ReviewService

import logging
log = logging.getLogger("mercado-livre." + __name__)


item_service = ItemService()
review_service = ReviewService()


@items_api.route("/items", methods=['GET'])
def get_all_items():
    offset = request.args.get("offset", default=0, type=int)
    limit = request.args.get("limit", default=10, type=int)
    return jsonify(item_service.list_items(offset=offset, limit=limit))

@items_api.route("/items/<id>", methods=['GET'])
def get_item(id):
    return jsonify(item_service.get_item_detail(id))

@items_api.route("/items", methods=['POST'])
@validate_request(ItemSchema)
def create_item():
    return jsonify(item_service.create_item(request.json)), 201

@items_api.route("/items/<id>", methods=['PUT'])
@validate_request(ItemSchema)
def update_item(id):
    return jsonify(item_service.update_item(id, request.json))

@items_api.route("/items/<id>", methods=['DELETE'])
def delete_item(id):
    item_service.delete_item(id)
    return "", 204

@items_api.route("/items/<id>/review", methods=['POST'])
@validate_request(ReviewSchema)
def add_review(id):
    return jsonify(review_service.create_review(id, request.json)), 201
