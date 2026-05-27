from engine.tests.integration import ItemDetailAPIIntegrationTest
from engine.app.repositories.category_repository import CategoryRepository, CategoryModel

from sqlalchemy.exc import SQLAlchemyError
from unittest.mock import patch


class ReviewRepositoryIntegrationTest(ItemDetailAPIIntegrationTest):


    def test_create_category(self):

        repo = CategoryRepository()

        category = repo.create("electronics")

        self.assertIsNotNone(category.id)

        saved = CategoryModel.query.filter_by(id=category.id).first()

        self.assertEqual(saved.name, "electronics")

    @patch("engine.app.repositories.category_repository.db.session.commit")
    @patch("engine.app.repositories.category_repository.db.session.rollback")
    def test_create_category_rollback_on_error(self, mock_rollback, mock_commit):
        repo = CategoryRepository()

        mock_commit.side_effect = SQLAlchemyError()

        with self.assertRaises(SQLAlchemyError):
            repo.create("fail")

        mock_rollback.assert_called()

    def test_get_by_id(self):
        repo = CategoryRepository()

        category = repo.create("books")

        found = repo.get_by_id(category.id)

        self.assertIsNotNone(found)
        self.assertEqual(found.id, category.id)
        self.assertEqual(found.name, "books")


    def test_get_by_id_not_found(self):
        repo = CategoryRepository()

        result = repo.get_by_id("non-existent-id")

        self.assertIsNone(result)


    def test_get_by_name(self):
        repo = CategoryRepository()

        repo.create("games")

        found = repo.get_by_name("games")

        self.assertIsNotNone(found)
        self.assertEqual(found.name, "games")


    def test_get_by_name_not_found(self):
        repo = CategoryRepository()

        result = repo.get_by_name("unknown")

        self.assertIsNone(result)



