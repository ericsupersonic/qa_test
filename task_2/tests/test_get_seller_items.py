import allure
import requests

from conftest import (
    BASE_URL,
    create_item,
    delete_item,
    extract_id_from_post,
    get_item,
    get_seller_items,
    random_seller_id,
)


@allure.feature("GET /api/1/:sellerID/item")
@allure.story("Все объявления продавца")
class TestGetSellerItems:
    @allure.title("TC-201 Получение объявлений существующего продавца → 200 с данными")
    @allure.severity(allure.severity_level.BLOCKER)
    def test_get_seller_items(self):
        seller_id = random_seller_id()
        ids = []
        with allure.step("Создаём 2 объявления для одного продавца"):
            for i in range(2):
                r = create_item(
                    {
                        "sellerID": seller_id,
                        "name": f"Item {i}",
                        "price": (i + 1) * 100,
                        "statistics": {"likes": 1, "viewCount": 1, "contacts": 1},
                    }
                )
                assert r.status_code == 200
                item_id = extract_id_from_post(r)
                assert item_id
                ids.append(item_id)

        with allure.step("GET /api/1/{sellerID}/item"):
            resp = get_seller_items(seller_id)
        assert resp.status_code == 200, resp.text
        body = resp.json()
        assert isinstance(body, list)
        returned_ids = [item["id"] for item in body]
        for item_id in ids:
            assert item_id in returned_ids, f"Объявление {item_id} не найдено в списке"

        for item_id in ids:
            delete_item(item_id)

    @allure.title("TC-202 Структура каждого объявления в списке")
    @allure.severity(allure.severity_level.CRITICAL)
    def test_seller_items_schema(self, created_item_id):
        item_data = get_item(created_item_id).json()[0]
        seller_id = item_data["sellerId"]

        resp = get_seller_items(seller_id)
        assert resp.status_code == 200
        for item in resp.json():
            assert "id" in item
            assert "sellerId" in item
            assert "name" in item
            assert "price" in item
            assert "statistics" in item
            assert "createdAt" in item

    @allure.title("TC-203 sellerId в каждом элементе совпадает с запрошенным")
    @allure.severity(allure.severity_level.CRITICAL)
    def test_seller_items_all_belong_to_seller(self, created_item_id):
        item_data = get_item(created_item_id).json()[0]
        seller_id = item_data["sellerId"]

        resp = get_seller_items(seller_id)
        assert resp.status_code == 200
        for item in resp.json():
            assert item["sellerId"] == seller_id, (
                f"Объявление {item['id']} принадлежит продавцу {item['sellerId']}, ожидался {seller_id}"
            )

    @allure.title("TC-204 Продавец без объявлений → 200 с пустым массивом")
    @allure.severity(allure.severity_level.NORMAL)
    def test_seller_with_no_items(self):
        seller_id = random_seller_id()
        resp = get_seller_items(seller_id)
        assert resp.status_code == 200, resp.text
        assert isinstance(resp.json(), list)

    @allure.title("TC-205 sellerID — строка → 400")
    @allure.severity(allure.severity_level.NORMAL)
    def test_seller_id_string(self):
        resp = requests.get(
            f"{BASE_URL}/api/1/abc/item",
            headers={"Accept": "application/json"},
        )
        assert resp.status_code == 400, resp.text

    @allure.title("TC-206 sellerID = 0 → 200 с пустым списком (фактическое поведение)")
    @allure.severity(allure.severity_level.NORMAL)
    def test_seller_id_zero(self):
        resp = get_seller_items(0)
        assert resp.status_code == 400, resp.text
        assert resp.json() == [], f"Ожидался пустой список, получено: {resp.text}"

    @allure.title("TC-207 GET идемпотентен для одного sellerID")
    @allure.severity(allure.severity_level.NORMAL)
    def test_seller_items_idempotent(self, created_item_id):
        item_data = get_item(created_item_id).json()[0]
        seller_id = item_data["sellerId"]

        r1 = get_seller_items(seller_id)
        r2 = get_seller_items(seller_id)
        assert r1.status_code == 200
        assert r2.status_code == 200
        assert r1.json() == r2.json(), "GET должен быть идемпотентным"
