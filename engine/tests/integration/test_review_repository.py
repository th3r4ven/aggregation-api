from engine.tests.integration import ItemDetailAPIIntegrationTest
from engine.app.repositories.review_repository import ReviewRepository, ReviewsModel

from unittest.mock import patch
from sqlalchemy.exc import SQLAlchemyError


class ReviewRepositoryIntegrationTest(ItemDetailAPIIntegrationTest):


    def test_create_review(self):

        repo = ReviewRepository()

        data = {
            "item_id": "item1",
            "rating": 4,
            "comment": "good",
            "author": "mock user"
        }

        review = repo.create(data)

        self.assertIsNotNone(review.id)

        saved = ReviewsModel.query.filter_by(id=review.id).first()

        self.assertEqual(saved.rating, 4)
        self.assertEqual(saved.item_id, "item1")


    @patch("engine.app.repositories.review_repository.db.session.commit")
    @patch("engine.app.repositories.review_repository.db.session.rollback")
    def test_create_item_rollback_on_error(self, mock_rollback, mock_commit):
        repo = ReviewRepository()

        mock_commit.side_effect = SQLAlchemyError()

        data = {
            "item_id": "item1",
            "rating": 4,
            "comment": "good",
            "author": "mock user"
        }

        with self.assertRaises(SQLAlchemyError):
            repo.create(data)

        mock_rollback.assert_called()



    def test_get_item_rating_summary_with_data(self):
        repo = ReviewRepository()

        repo.create({
            "item_id": "item1",
            "rating": 4,
            "comment": "ok",
            "author": "mock user"
        })

        repo.create({
            "item_id": "item1",
            "rating": 2,
            "comment": "bad",
            "author": "mock user"
        })

        result = repo.get_item_rating_summary("item1")

        self.assertEqual(result["count"], 2)
        self.assertEqual(result["average"], 3.0)


    def test_get_item_rating_summary_empty(self):

        repo = ReviewRepository()

        result = repo.get_item_rating_summary("item1")

        self.assertEqual(result["count"], 0)
        self.assertEqual(result["average"], 0)


    def test_list_by_item_id(self):
        repo = ReviewRepository()

        r1 = repo.create({
            "item_id": "item1",
            "rating": 3,
            "comment": "first",
            "author": "mock user"
        })

        r2 = repo.create({
            "item_id": "item1",
            "rating": 5,
            "comment": "second",
            "author": "mock user"
        })

        reviews = repo.list_by_item_id("item1")

        self.assertEqual(len(reviews), 2)

        self.assertEqual(reviews[0].id, r2.id)
        self.assertEqual(reviews[1].id, r1.id)


    def test_list_by_item_id_filters(self):
        repo = ReviewRepository()

        repo.create({
            "item_id": "item1",
            "rating": 4,
            "comment": "ok",
            "author": "mock user"
        })

        repo.create({
            "item_id": "item2",
            "rating": 1,
            "comment": "bad",
            "author": "mock user"
        })

        reviews = repo.list_by_item_id("item1")

        self.assertEqual(len(reviews), 1)
        self.assertEqual(reviews[0].item_id, "item1")

