from engine.app.models import db

from datetime import datetime
from uuid import uuid4

import logging
log = logging.getLogger("app_name." + __name__)


def generate_uuid():
    return str(uuid4())


class DefaultModel(object):

    hide_list = ['_sa_instance_state', 'hashed_password']

    id = db.Column(db.String(36), primary_key=True, default=generate_uuid, index=True)
    created_at = db.Column(db.DateTime, default=datetime.now, nullable=False)
    updated_at = db.Column(db.DateTime, default=datetime.now, onupdate=datetime.now, nullable=False)


    @property
    def serialized(self):
        data = {}
        for k, v in self.__dict__.items():
            if k not in self.hide_list:
                if type(v) is datetime:
                    data[k] = v.strftime("%d/%m/%Y %H:%M:%S%z")
                else:
                    data[k] = v
        return data
