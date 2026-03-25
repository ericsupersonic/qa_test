import allure
from conftest import (
    create_item,
    delete_item,
    extract_id_from_post,
    get_item,
    random_seller_id,
)


@allure.feature("GET /api/1/item/:id")
@allure.story("Получение объявления по ID")
class TestGetItem:
    @allure.title("TC-101 Получение существующего объявления → 200")
    @allure.severity(allure.severity_level.BLOCKER)
    def test_get_existing_item(self, created_item_id):
        resp = get_item(created_item_id)
        assert resp.status_code == 200, resp.text

    @allure.title("TC-102 Структура ответа соответствует схеме")
    @allure.severity(allure.severity_level.CRITICAL)
    def test_get_item_schema(self, created_item_id):
        resp = get_item(created_item_id)
        assert resp.status_code == 200
        body = resp.json()
        assert isinstance(body, list), f"Ожидается list, получено: {type(body)}"
        assert len(body) > 0, "Список не должен быть пустым"
        item = body[0]
        assert isinstance(item["id"], str)
        assert isinstance(item["sellerId"], int)
        assert isinstance(item["name"], str)
        assert isinstance(item["price"], int)
        assert "statistics" in item
        assert isinstance(item["statistics"]["likes"], int)
        assert isinstance(item["statistics"]["viewCount"], int)
        assert isinstance(item["statistics"]["contacts"], int)
        assert "createdAt" in item

    @allure.title("TC-103 Данные GET совпадают с данными POST")
    @allure.severity(allure.severity_level.CRITICAL)
    def test_get_item_data_matches_post(self):
        seller_id = random_seller_id()
        payload = {
            "sellerID": seller_id,
            "name": "Совпадение данных",
            "price": 777,
            "statistics": {"likes": 1, "viewCount": 2, "contacts": 3},
        }
        post_resp = create_item(payload)
        assert post_resp.status_code == 200
        item_id = extract_id_from_post(post_resp)
        assert item_id

        get_resp = get_item(item_id)
        assert get_resp.status_code == 200
        item = get_resp.json()[0]

        assert item["name"] == payload["name"]
        assert item["price"] == payload["price"]
        assert item["sellerId"] == seller_id
        assert item["statistics"]["likes"] == payload["statistics"]["likes"]
        assert item["statistics"]["viewCount"] == payload["statistics"]["viewCount"]
        assert item["statistics"]["contacts"] == payload["statistics"]["contacts"]

        delete_item(item_id)

    @allure.title("TC-104 Несуществующий ID → 404")
    @allure.severity(allure.severity_level.CRITICAL)
    def test_get_nonexistent_item(self):
        resp = get_item("00000000-0000-0000-0000-000000000000")
        assert resp.status_code == 404, resp.text

    @allure.title("TC-105 Невалидный ID (не UUID) → 400 или 404")
    @allure.severity(allure.severity_level.MINOR)
    def test_get_invalid_id_format(self):
        resp = get_item("not-a-valid-uuid")
        assert resp.status_code in (400, 404), resp.text

    @allure.title("TC-106 ID со спецсимволами → 400 или 404 (без XSS)")
    @allure.severity(allure.severity_level.NORMAL)
    def test_get_xss_id(self):
        resp = get_item("<script>alert(1)</script>")
        assert resp.status_code in (400, 404), resp.text
        assert "<script>" not in resp.text

    @allure.title("TC-107 GET идемпотентен — два запроса дают одинаковый ответ")
    @allure.severity(allure.severity_level.NORMAL)
    def test_get_idempotent(self, created_item_id):
        r1 = get_item(created_item_id)
        r2 = get_item(created_item_id)
        assert r1.status_code == 200
        assert r2.status_code == 200
        assert r1.json() == r2.json(), "GET должен быть идемпотентным"
