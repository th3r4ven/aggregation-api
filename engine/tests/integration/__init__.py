
from unittest import TestCase

from engine import app
from engine.app.models import db


class ItemDetailAPIIntegrationTest(TestCase):

    def setUp(self):
        self.app_context = app.app_context()
        self.app_context.push()

        db.create_all()

    def tearDown(self):
        db.session.remove()
        db.drop_all()

        self.app_context.pop()

    @staticmethod
    def create_app():
        return app