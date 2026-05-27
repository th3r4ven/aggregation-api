from engine.tests.integration import ItemDetailAPIIntegrationTest
from engine.app.repositories.item_repository import ItemRepository

from unittest.mock import patch
from sqlalchemy.exc import SQLAlchemyError


class ItemRepositoryIntegrationTest(ItemDetailAPIIntegrationTest):

    def test_create_and_get_by_id(self):
        repo = ItemRepository()

        data = {
            "title": "Item 1",
            "price": 10.0,
            "currency": "BRL",
            "photos": "[]",
            "category_id": "cat1",
            "stock": 5,
            "description": "mock description",
            "seller_id": "seller1"
        }

        item = repo.create(data)

        self.assertIsNotNone(item.id)

        found = repo.get_by_id(item.id)

        self.assertEqual(found.id, item.id)
        self.assertEqual(found.title, "Item 1")


    @patch("engine.app.repositories.item_repository.db.session.commit")
    @patch("engine.app.repositories.item_repository.db.session.rollback")
    def test_create_item_rollback_on_error(self, mock_rollback, mock_commit):
        repo = ItemRepository()

        mock_commit.side_effect = SQLAlchemyError()

        data = {
            "title": "Item 1",
            "price": 10.0,
            "currency": "BRL",
            "photos": "[]",
            "category_id": "cat1",
            "stock": 5,
            "description": "mock description",
            "seller_id": "seller1"
        }

        with self.assertRaises(SQLAlchemyError):
            repo.create(data)

        mock_rollback.assert_called()


    def test_list_paginated(self):
        repo = ItemRepository()

        for i in range(3):
            repo.create({
                "title": f"Item {i}",
                "price": 10,
                "currency": "BRL",
                "photos": "[]",
                "category_id": "cat1",
                "stock": 5,
                "description": "mock description",
                "seller_id": "seller1"
            })

        result = repo.list_paginated(offset=0, limit=2)

        self.assertEqual(len(result["items"]), 2)
        self.assertEqual(result["total"], 3)


    def test_get_related_by_category(self):
        repo = ItemRepository()

        item1 = repo.create({
            "title": "Item 1",
            "price": 10,
            "currency": "BRL",
            "photos": "[]",
            "category_id": "cat1",
            "stock": 5,
            "description": "mock description",
            "seller_id": "seller1"
        })

        item2 = repo.create({
            "title": "Item 2",
            "price": 20,
            "currency": "BRL",
            "photos": "[]",
            "category_id": "cat1",
            "stock": 5,
            "description": "mock description",
            "seller_id": "seller1"
        })

        related = repo.get_related_by_category("cat1", item1.id)

        self.assertEqual(len(related), 1)
        self.assertEqual(related[0].id, item2.id)


    def test_update(self):
        repo = ItemRepository()

        item = repo.create({
            "title": "Old",
            "price": 10,
            "currency": "BRL",
            "photos": "[]",
            "category_id": "cat1",
            "stock": 5,
            "description": "mock description",
            "seller_id": "seller1"
        })

        updated = repo.update(item, {"title": "New"})

        self.assertEqual(updated.title, "New")

        found = repo.get_by_id(item.id)

        self.assertEqual(found.title, "New")


    def test_update_item_rollback_on_error(self):

        repo = ItemRepository()

        item = repo.create({
            "title": "Old",
            "price": 10,
            "currency": "BRL",
            "photos": "[]",
            "category_id": "cat1",
            "stock": 5,
            "description": "mock description",
            "seller_id": "seller1"
        })

        with patch("engine.app.repositories.item_repository.db.session.commit") as mock_commit:
            with patch("engine.app.repositories.item_repository.db.session.rollback") as mock_rollback:

                mock_commit.side_effect = SQLAlchemyError()
                with self.assertRaises(SQLAlchemyError):
                    repo.update(item, {"title": "New"})

                mock_rollback.assert_called()


    def test_delete(self):
        repo = ItemRepository()

        item = repo.create({
            "title": "Item",
            "price": 10,
            "currency": "BRL",
            "photos": "[]",
            "category_id": "cat1",
            "stock": 5,
            "description": "mock description",
            "seller_id": "seller1"
        })

        repo.delete(item)

        found = repo.get_by_id(item.id)

        self.assertIsNone(found)


    def test_delete_category_rollback_on_error(self):
        repo = ItemRepository()

        item = repo.create({
            "title": "Old",
            "price": 10,
            "currency": "BRL",
            "photos": "[]",
            "category_id": "cat1",
            "stock": 5,
            "description": "mock description",
            "seller_id": "seller1"
        })

        with patch("engine.app.repositories.item_repository.db.session.commit") as mock_commit:
            with patch("engine.app.repositories.item_repository.db.session.rollback") as mock_rollback:
                mock_commit.side_effect = SQLAlchemyError()
                with self.assertRaises(SQLAlchemyError):
                    repo.update(item, {"title": "New"})

                mock_rollback.assert_called()


