from werkzeug.exceptions import InternalServerError, NotFound, BadRequest

from engine.tests.unit import ItemDetailAPIUnitTest
from engine.app.services.category_service import CategoryService

from unittest.mock import MagicMock, patch
from sqlalchemy.exc import SQLAlchemyError



class CategoryServiceUnitTest(ItemDetailAPIUnitTest):

    @patch('engine.app.services.category_service.CategoryRepository')
    def test_get_or_create_category_id_found(self, mock_repository):
        mock_category = MagicMock()
        mock_category.id = "cat1"

        mock_repository.return_value.get_by_name.return_value = mock_category

        result = CategoryService().get_or_create_category_id("cat")

        mock_repository.return_value.get_by_name.assert_called_once_with("cat")
        mock_repository.return_value.create.assert_not_called()

        self.assertEqual(result, "cat1")


    @patch('engine.app.services.category_service.CategoryRepository')
    def test_get_or_create_category_id_empty_name(self, mock_repository):
        with self.assertRaises(BadRequest):
            CategoryService().get_or_create_category_id("   ")


    @patch('engine.app.services.category_service.CategoryRepository')
    def test_get_or_create_category_id_create(self, mock_repository):
        mock_repository.return_value.get_by_name.return_value = None

        mock_category = MagicMock()
        mock_category.id = "cat1"

        mock_repository.return_value.create.return_value = mock_category

        result = CategoryService().get_or_create_category_id("cat")

        mock_repository.return_value.get_by_name.assert_called_once_with("cat")
        mock_repository.return_value.create.assert_called_once_with("cat")

        self.assertEqual(result, "cat1")


    @patch('engine.app.services.category_service.CategoryRepository')
    def test_get_or_create_category_id_db_error(self, mock_repository):
        mock_repository.return_value.get_by_name.side_effect = SQLAlchemyError()

        with self.assertRaises(InternalServerError) as context:
            CategoryService().get_or_create_category_id("cat")


    @patch('engine.app.services.category_service.CategoryRepository')
    def test_get_or_create_category_id_unexpected_error(self, mock_repository):
        mock_repository.return_value.get_by_name.side_effect = KeyError()

        with self.assertRaises(InternalServerError) as context:
            CategoryService().get_or_create_category_id("cat")


    @patch('engine.app.services.category_service.CategoryRepository')
    def test_get_category_detail_success(self, mock_repository):
        mock_category = MagicMock()
        mock_category.id = "1"
        mock_category.name = "cat"

        mock_repository.return_value.get_by_id.return_value = mock_category

        result = CategoryService().get_category_detail("1")

        mock_repository.return_value.get_by_id.assert_called_once_with("1")

        self.assertEqual(result, {
            "id": "1",
            "name": "cat"
        })


    @patch('engine.app.services.category_service.CategoryRepository')
    def test_get_category_detail_not_found(self, mock_repository):
        mock_repository.return_value.get_by_id.return_value = None

        with self.assertRaises(NotFound):
            CategoryService().get_category_detail("1")


    @patch('engine.app.services.category_service.CategoryRepository')
    def test_get_category_detail_db_error(self, mock_repository):
        mock_repository.return_value.get_by_id.side_effect = SQLAlchemyError()

        with self.assertRaises(InternalServerError) as context:
            CategoryService().get_category_detail("1")


    @patch('engine.app.services.category_service.CategoryRepository')
    def test_get_category_detail_unexpected_error(self, mock_repository):
        mock_repository.return_value.get_by_id.side_effect = KeyError()

        with self.assertRaises(InternalServerError) as context:
            CategoryService().get_category_detail("1")

