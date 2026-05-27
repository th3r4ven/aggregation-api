from flask import Flask
from flasgger import Flasgger
from os import environ

from engine.app.utils.errors import register_error_handler
from engine.app.utils.requests import register_after_request_log
from engine.app.configs import configure_logging, get_config_by_environment, NAME, VERSION, STARTED_AT
from engine.app.routes import healthcheck_api, items_api
from engine.app.models import db

import logging
log = logging.getLogger("mercado-livre." + __name__)


def create_app():

    app = Flask(__name__)

    configure_logging(environ)
    log.info("Logs configuration is done")

    log.info("Configuring app environment")
    app.config.from_object(get_config_by_environment(environ)())

    log.info("Registering handlers")
    register_after_request_log(app)
    register_error_handler(app)
    log.info("Handlers registered successfully")

    log.info("Starting Blueprints registering")
    app.register_blueprint(items_api)
    app.register_blueprint(healthcheck_api)
    log.info("Finished Blueprints registering")

    log.info("Initiating Database model")
    db.init_app(app)
    with app.app_context():
        db.create_all()  # TODO add flask-migrate to handle DB versions

    log.info("Initiating API Docs yaml file")
    Flasgger(app, template_file='../apidocs.yaml')

    log.info(f"{NAME}:{VERSION} Server Started Successfully at {STARTED_AT}")
    return app
