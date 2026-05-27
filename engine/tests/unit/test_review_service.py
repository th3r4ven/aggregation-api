from werkzeug.exceptions import InternalServerError, NotFound

from engine.tests.unit import ItemDetailAPIUnitTest
from engine.app.services.review_service import ReviewService

from unittest.mock import MagicMock, patch
from sqlalchemy.exc import SQLAlchemyError



class ReviewServiceUnitTest(ItemDetailAPIUnitTest):


    @patch('engine.app.services.review_service.ReviewRepository')
    @patch('engine.app.services.review_service.ItemRepository')
    def test_create_review_success(self, mock_item_repository, mock_review_repository):

        mock_item = MagicMock()
        mock_item_repository.return_value.get_by_id.return_value = mock_item

        mock_review = MagicMock()
        mock_review.serialized = {"rating": "4.5"}

        mock_review_repository.return_value.create.return_value = mock_review

        data = {"comment": "ok"}

        result = ReviewService().create_review("1", data)

        mock_item_repository.return_value.get_by_id.assert_called_once_with("1")
        mock_review_repository.return_value.create.assert_called_once()

        self.assertEqual(result["rating"], 4.5)


    @patch('engine.app.services.review_service.ItemRepository')
    def test_create_review_item_not_found(self, mock_item_repository):
        mock_item_repository.return_value.get_by_id.return_value = None

        with self.assertRaises(NotFound):
            ReviewService().create_review("1", {})


    @patch('engine.app.services.review_service.ReviewRepository')
    @patch('engine.app.services.review_service.ItemRepository')
    def test_create_review_db_error(self, mock_item_repository, mock_review_repository):
        mock_item_repository.return_value.get_by_id.return_value = MagicMock()
        mock_review_repository.return_value.create.side_effect = SQLAlchemyError()

        with self.assertRaises(InternalServerError) as context:
            ReviewService().create_review("1", {})


    @patch('engine.app.services.review_service.ItemRepository')
    def test_create_review_unexpected_error(self, mock_item_repository):
        mock_item_repository.return_value.get_by_id.side_effect = KeyError()

        with self.assertRaises(KeyError):
            ReviewService().create_review("1", {})


    @patch('engine.app.services.review_service.ReviewRepository')
    def test_get_item_rating_summary_success(self, mock_review_repository):
        mock_review_repository.return_value.get_item_rating_summary.return_value = {"avg": 4}

        result = ReviewService().get_item_rating_summary("1")

        self.assertEqual(result, {"avg": 4})


    @patch('engine.app.services.review_service.ReviewRepository')
    def test_get_item_rating_summary_db_error(self, mock_review_repository):
        mock_review_repository.return_value.get_item_rating_summary.side_effect = SQLAlchemyError()

        with self.assertRaises(InternalServerError):
            ReviewService().get_item_rating_summary("1")


    @patch('engine.app.services.review_service.ReviewRepository')
    def test_get_item_rating_summary_unexpected_error(self, mock_review_repository):
        mock_review_repository.return_value.get_item_rating_summary.side_effect = KeyError()

        with self.assertRaises(KeyError):
            ReviewService().get_item_rating_summary("1")


    @patch('engine.app.services.review_service.ReviewRepository')
    @patch('engine.app.services.review_service.ReviewService._review_to_dict')
    def test_list_item_reviews_success(self, mock_review_to_dict, mock_repository):
        mock_review = MagicMock()
        mock_repository.return_value.list_by_item_id.return_value = [mock_review]

        mock_review_to_dict.return_value = {"mock": "review"}

        result = ReviewService().list_item_reviews("1")

        mock_review_to_dict.assert_called_once_with(mock_review)

        self.assertEqual(result, [{"mock": "review"}])


    @patch('engine.app.services.review_service.ReviewRepository')
    def test_list_item_reviews_db_error(self, mock_repository):
        mock_repository.return_value.list_by_item_id.side_effect = SQLAlchemyError()

        with self.assertRaises(InternalServerError):
            ReviewService().list_item_reviews("1")


    @patch('engine.app.services.review_service.ReviewRepository')
    def test_list_item_reviews_unexpected_error(self, mock_repository):
        mock_repository.return_value.list_by_item_id.side_effect = KeyError()

        with self.assertRaises(KeyError):
            ReviewService().list_item_reviews("1")


    @patch('engine.app.services.review_service.ReviewService.get_item_rating_summary')
    @patch('engine.app.services.review_service.ReviewService.list_item_reviews')
    def test_get_reviews_data_success(self, mock_list_reviews, mock_summary):
        mock_summary.return_value = {"avg": 4}
        mock_list_reviews.return_value = [{"review": 1}]

        result = ReviewService().get_reviews_data("1")

        self.assertEqual(result, {
            "summary": {"avg": 4},
            "items": [{"review": 1}]
        })

    def test_review_to_dict(self):
        mock_review = MagicMock()
        mock_review.serialized = {"rating": "5"}

        result = ReviewService._review_to_dict(mock_review)

        self.assertEqual(result["rating"], 5.0)