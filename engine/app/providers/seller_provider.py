import logging

from werkzeug.exceptions import BadGateway, NotFound


log = logging.getLogger("mercado-livre." + __name__)


class MockSellerResponse:

    def __init__(self, payload: dict, status_code: int = 200):
        self._payload = payload
        self.status_code = status_code

    def json(self):
        return self._payload

    def raise_for_status(self):
        if self.status_code == 404:
            raise NotFound("Seller not found")

        if self.status_code >= 400:
            raise BadGateway("Could not fetch seller data")


class SellerProvider:

    BASE_URL = "https://api.mock.mercadolivre.com/sellers/{seller_id}"

    def get_seller_info(self, seller_id: str):
        try:
            if not seller_id or not str(seller_id).strip():
                log.warning("Invalid seller_id received while fetching seller data")
                raise NotFound("Seller not found")

            url = self.BASE_URL.format(seller_id=seller_id)
            log.info(f"Fetching seller data from external provider: {url}")

            response = self._mock_request(url, str(seller_id).strip())
            response.raise_for_status()

            seller_data = response.json()
            log.info(f"Seller data fetched successfully for seller_id={seller_id}")
            return seller_data
        except NotFound as e:
            log.exception(f"Seller not found for seller_id={seller_id}. Error: {e}")
            raise
        except BadGateway as e:
            log.exception(f"External provider error while fetching seller_id={seller_id}. Error: {e}")
            raise
        except Exception as e:
            log.exception(f"Unexpected error while fetching seller_id={seller_id}. Error: {e}")
            raise BadGateway("Unexpected error while fetching seller data")

    def _mock_request(self, url: str, seller_id: str):
        log.info(f"Mocking external seller request to: {url}")

        mocked_sellers = {
            "seller-123": {
                "id": "seller-123",
                "nickname": "Loja Tech Brasil",
                "seller_level": "MercadoLider Gold",
                "official_store": True,
                "sales_completed": 1543,
                "positive_rating": 4.8,
                "location": {
                    "city": "Sao Paulo",
                    "state": "SP"
                }
            },
            "seller-456": {
                "id": "seller-456",
                "nickname": "Casa do Gamer",
                "seller_level": "MercadoLider",
                "official_store": False,
                "sales_completed": 824,
                "positive_rating": 4.6,
                "location": {
                    "city": "Belo Horizonte",
                    "state": "MG"
                }
            }
        }

        payload = mocked_sellers.get(seller_id)
        if not payload:
            return MockSellerResponse({"message": "Seller not found"}, status_code=404)

        return MockSellerResponse(payload, status_code=200)
