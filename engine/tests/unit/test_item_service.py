from werkzeug.exceptions import InternalServerError, NotFound

from engine.tests.unit import ItemDetailAPIUnitTest
from engine.app.services.item_service import ItemService

from unittest.mock import MagicMock, patch
from sqlalchemy.exc import SQLAlchemyError



class ItemServiceUnitTest(ItemDetailAPIUnitTest):

    @patch('engine.app.services.item_service.ItemRepository')
    @patch('engine.app.services.item_service.ItemService._item_list_to_dict')
    def test_list_items_paginated_success(self, mock_item_list, mock_repository):

        mock_item = MagicMock()

        mock_repository.return_value.list_paginated.return_value = {"items": [mock_item], "total": 1}

        mock_item_list.return_value = {"mock": "item"}

        result = ItemService().list_items()

        mock_item_list.assert_called_once_with(mock_item)

        mock_repository.return_value.list_paginated.assert_called_once_with(offset=0, limit=10)


        self.assertEqual(result, {"items": [{
            "mock": "item"}],
        "pagination": {
            "offset": 0,
            "limit": 10,
            "total": 1,
            "has_next": False,
            "has_prev": False,
        }})


    @patch('engine.app.services.item_service.ItemRepository')
    def test_list_items_paginated_db_error(self, mock_repository):

        mock_repository.return_value.list_paginated.side_effect = SQLAlchemyError()

        with self.assertRaises(InternalServerError):
            ItemService().list_items()

        mock_repository.return_value.list_paginated.assert_called_once_with(offset=0, limit=10)


    @patch('engine.app.services.item_service.ItemRepository')
    def test_list_items_paginated_unexpected_error(self, mock_repository):

        mock_repository.return_value.list_paginated.side_effect = KeyError()

        with self.assertRaises(InternalServerError):
            ItemService().list_items()

        mock_repository.return_value.list_paginated.assert_called_once_with(offset=0, limit=10)


    @patch('engine.app.services.item_service.ItemRepository')
    @patch('engine.app.services.item_service.CategoryService')
    @patch('engine.app.services.item_service.SellerProvider')
    @patch('engine.app.services.item_service.ItemService._item_to_dict')
    def test_create_item_success(self, mock_item_to_dict, mock_seller_provider, mock_category_service, mock_repository):

        mock_seller_provider.return_value.get_seller_info.return_value = {}
        mock_category_service.return_value.get_or_create_category_id.return_value = "cat1"

        mock_item = MagicMock()
        mock_repository.return_value.create.return_value = mock_item

        mock_item_to_dict.return_value = {"mock": "item"}

        data = {
            "seller_id": "1",
            "category_name": "cat",
            "photos": ["a"]
        }

        result = ItemService().create_item(data)

        mock_item_to_dict.assert_called_once_with(mock_item)
        mock_repository.return_value.create.assert_called_once()

        self.assertEqual(result, {"mock": "item"})


    @patch('engine.app.services.item_service.CategoryService')
    @patch('engine.app.services.item_service.SellerProvider')
    @patch('engine.app.services.item_service.ItemRepository')
    def test_create_item_db_error(self, mock_repository, mock_seller_provider, mock_category_service):

        mock_category_service.return_value.get_or_create_category_id.return_value = "cat1"

        mock_seller_provider.return_value.get_seller_info.return_value = {}

        mock_repository.return_value.create.side_effect = SQLAlchemyError()

        data = {
            "seller_id": "seller1",
            "category_name": "cat"
        }

        with self.assertRaises(InternalServerError):
            ItemService().create_item(data)


    @patch('engine.app.services.item_service.SellerProvider')
    def test_create_item_unexpected_error(self, mock_seller_provider):
        mock_seller_provider.return_value.get_seller_info.side_effect = KeyError()

        data = {
            "seller_id": "seller1",
            "category_name": "cat"
        }

        with self.assertRaises(KeyError):
            ItemService().create_item(data)


    @patch('engine.app.services.item_service.ItemRepository')
    @patch('engine.app.services.item_service.CategoryService')
    @patch('engine.app.services.item_service.SellerProvider')
    @patch('engine.app.services.item_service.ItemService._item_to_dict')
    def test_update_item_success(self, mock_item_to_dict, mock_seller_provider, mock_category_service, mock_repository):
        mock_item = MagicMock()

        mock_repository.return_value.get_by_id.return_value = mock_item
        mock_repository.return_value.update.return_value = mock_item

        mock_category_service.return_value.get_or_create_category_id.return_value = "cat1"
        mock_seller_provider.return_value.get_seller_info.return_value = {}

        mock_item_to_dict.return_value = {"mock": "updated"}

        data = {
            "seller_id": "1",
            "category_name": "cat"
        }

        result = ItemService().update_item("1", data)

        mock_item_to_dict.assert_called_once_with(mock_item)

        self.assertEqual(result, {"mock": "updated"})


    @patch('engine.app.services.item_service.ItemRepository')
    def test_update_item_not_found(self, mock_repository):

        mock_repository.return_value.get_by_id.return_value = None

        with self.assertRaises(NotFound):
            ItemService().update_item("1", {})


    @patch('engine.app.services.item_service.CategoryService')
    @patch('engine.app.services.item_service.SellerProvider')
    @patch('engine.app.services.item_service.ItemRepository')
    def test_update_item_db_error(self, mock_repository, mock_seller_provider, mock_category_service):

        mock_category_service.return_value.get_or_create_category_id.return_value = "cat1"

        mock_seller_provider.return_value.get_seller_info.return_value = {}

        mock_repository.return_value.get_by_id.return_value = MagicMock()
        mock_repository.return_value.update.side_effect = SQLAlchemyError()

        with self.assertRaises(InternalServerError):
            ItemService().update_item("1", {"seller_id": "1", "category_name": "cat"})


    @patch('engine.app.services.item_service.CategoryService')
    @patch('engine.app.services.item_service.SellerProvider')
    @patch('engine.app.services.item_service.ItemRepository')
    def test_update_item_unexpected_error(self, mock_repository, mock_seller_provider, mock_category_service):

        mock_category_service.return_value.get_or_create_category_id.return_value = "cat1"

        mock_seller_provider.return_value.get_seller_info.return_value = {}

        mock_repository.return_value.get_by_id.return_value = MagicMock()
        mock_repository.return_value.update.side_effect = KeyError()

        with self.assertRaises(KeyError):
            ItemService().update_item("1", {"seller_id": "1", "category_name": "cat"})


    @patch('engine.app.services.item_service.ItemRepository')
    def test_delete_item_success(self, mock_repository):
        mock_item = MagicMock()
        mock_repository.return_value.get_by_id.return_value = mock_item

        ItemService().delete_item("1")

        mock_repository.return_value.get_by_id.assert_called_once_with("1")
        mock_repository.return_value.delete.assert_called_once_with(mock_item)


    @patch('engine.app.services.item_service.ItemRepository')
    def test_delete_item_not_found(self, mock_repository):
        mock_repository.return_value.get_by_id.return_value = None

        with self.assertRaises(NotFound):
            ItemService().delete_item("1")


    @patch('engine.app.services.item_service.ItemRepository')
    def test_delete_item_db_error(self, mock_repository):
        mock_item = MagicMock()
        mock_repository.return_value.get_by_id.return_value = mock_item
        mock_repository.return_value.delete.side_effect = SQLAlchemyError()

        with self.assertRaises(InternalServerError):
            ItemService().delete_item("1")


    @patch('engine.app.services.item_service.ItemRepository')
    def test_delete_item_unexpected_error(self, mock_repository):
        mock_item = MagicMock()
        mock_repository.return_value.get_by_id.return_value = mock_item
        mock_repository.return_value.delete.side_effect = KeyError()

        with self.assertRaises(KeyError):
            ItemService().delete_item("1")


    @patch('engine.app.services.item_service.ItemRepository')
    @patch('engine.app.services.item_service.CategoryService')
    @patch('engine.app.services.item_service.ReviewService')
    @patch('engine.app.services.item_service.SellerProvider')
    @patch('engine.app.services.item_service.ItemService._item_to_dict')
    @patch('engine.app.services.item_service.ItemService.get_related_items')
    def test_get_item_detail_success( self, mock_get_related, mock_item_to_dict, mock_seller_provider,
                                      mock_review_service, mock_category_service, mock_repository):

        mock_item = MagicMock()
        mock_item.id = "1"
        mock_item.seller_id = "seller"
        mock_item.category_id = "cat"

        mock_repository.return_value.get_by_id.return_value = mock_item

        mock_item_to_dict.return_value = {"mock": "item"}
        mock_get_related.return_value = ["related"]
        mock_seller_provider.return_value.get_seller_info.return_value = {"seller": 1}
        mock_category_service.return_value.get_category_detail.return_value = {"cat": 1}
        mock_review_service.return_value.get_reviews_data.return_value = {"reviews": []}

        result = ItemService().get_item_detail("1")

        self.assertEqual(result, {
            "item": {"mock": "item"},
            "seller": {"seller": 1},
            "related_items": ["related"],
            "category": {"cat": 1},
            "reviews": {"reviews": []}
        })


        mock_repository.return_value.get_by_id.assert_called_once_with("1")
        mock_item_to_dict.assert_called_once_with(mock_item)
        mock_seller_provider.return_value.get_seller_info.assert_called_once_with("seller")
        mock_get_related.assert_called_once_with(category_id='cat', item_id='1')
        mock_category_service.return_value.get_category_detail.assert_called_once_with("cat")
        mock_review_service.return_value.get_reviews_data.assert_called_once_with("1")


    @patch('engine.app.services.item_service.ItemRepository')
    def test_get_item_detail_not_found(self, mock_repository):
        mock_repository.return_value.get_by_id.return_value = None

        with self.assertRaises(NotFound):
            ItemService().get_item_detail("1")


    @patch('engine.app.services.item_service.ItemRepository')
    def test_get_item_detail_db_error(self, mock_repository):
        mock_repository.return_value.get_by_id.side_effect = SQLAlchemyError()

        with self.assertRaises(InternalServerError):
            ItemService().get_item_detail("1")


    @patch('engine.app.services.item_service.ItemRepository')
    def test_get_item_detail_unexpected_error(self, mock_repository):
        mock_repository.return_value.get_by_id.side_effect = KeyError()

        with self.assertRaises(KeyError):
            ItemService().get_item_detail("1")


    @patch('engine.app.services.item_service.ItemRepository')
    @patch('engine.app.services.item_service.ItemService._item_list_to_dict')
    def test_get_related_items_success(self, mock_item_list, mock_repository):
        mock_item = MagicMock()
        mock_repository.return_value.get_related_by_category.return_value = [mock_item]

        mock_item_list.return_value = {"mock": "item"}

        result = ItemService().get_related_items("cat1", "1")

        mock_item_list.assert_called_once_with(mock_item)

        self.assertEqual(result, [{"mock": "item"}])


    @patch('engine.app.services.item_service.ItemRepository')
    def test_get_related_items_db_error(self, mock_repository):
        mock_repository.return_value.get_related_by_category.side_effect = SQLAlchemyError()

        with self.assertRaises(InternalServerError):
            ItemService().get_related_items("cat1", "1")


    @patch('engine.app.services.item_service.ItemRepository')
    def test_get_related_items_unexpected_error(self, mock_repository):
        mock_repository.return_value.get_related_by_category.side_effect = KeyError()

        with self.assertRaises(InternalServerError):
            ItemService().get_related_items("cat1", "1")


    def test_item_to_dict(self):
        mock_item = MagicMock()
        mock_item.serialized = {
            "id": "1",
            "price": "5000.9",
            "photos": '["a.jpg"]'
        }

        result = ItemService._item_to_dict(mock_item)

        self.assertEqual(result["photos"], ["a.jpg"])


    @patch('engine.app.services.item_service.ReviewService')
    def test_item_list_to_dict(self, mock_review_service):
        mock_review_service.return_value.get_item_rating_summary.return_value = {
            "average": 4.5
        }

        mock_item = MagicMock()
        mock_item.id = "1"
        mock_item.title = "Item"
        mock_item.price = 10
        mock_item.currency = "BRL"
        mock_item.photos = '["a.jpg"]'

        service = ItemService()

        result = service._item_list_to_dict(mock_item)

        self.assertEqual(result["rating"], 4.5)
        self.assertEqual(result["photos"], ["a.jpg"])
