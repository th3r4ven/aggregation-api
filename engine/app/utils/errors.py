from flask import json, jsonify
from werkzeug.exceptions import default_exceptions, HTTPException
import logging

log = logging.getLogger("mercado_livre." + __name__)


def handle_any_error(e):
    response = e.get_response()
    response.data = json.dumps({
        "code": e.code,
        "name": e.name,
        "message": e.description,
    })
    response.content_type = "application/json"
    return response, e.code


def handle_any_exception(e):
    if isinstance(e, HTTPException):
        return e
    log.exception("Uncaught Exception occurred: {}".format(e))

    return jsonify({
        "code": 500,
        "name": "Internal Server Error",
        "message": "The server encountered an internal error and was unable to complete your request. Either the "
                   "server is overloaded or there is an error in the application.",
    }), 500


def register_error_handler(app):
    for ex in default_exceptions:
        app.register_error_handler(ex, handle_any_error)
    app.register_error_handler(Exception, handle_any_exception)