from flask import jsonify

from engine.app.configs import NAME, VERSION, STARTED_AT, HOSTNAME
from engine.app.routes.healthcheck import healthcheck_api

import logging
log = logging.getLogger("mercado-livre." + __name__)


@healthcheck_api.route("/status", methods=['GET'])
def show_status():
    return jsonify({
        "status": "up",
        "hostname": HOSTNAME,
        "app-name": NAME,
        "version": VERSION,
        "started_at": STARTED_AT,
    })