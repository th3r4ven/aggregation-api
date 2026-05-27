from flask import Blueprint

healthcheck_api = Blueprint("healthcheck_api", __name__, url_prefix="/api")


from engine.app.routes.healthcheck.routes import *
