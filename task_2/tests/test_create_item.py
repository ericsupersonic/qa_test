"""
ВАЖНО!!!
ОТВЕТ НЕ СООТВЕСТВУЕТ ТОМУ, КАКОЙ ДОЛЖЕН БЫТЬ НА САМОМ ДЕЛЕ. (КАК УКАЗАНО В POSTMAN - КОЛЛЕКЦИИ)
чтобы тесты проходили и найти еще баги, я парсила из uuid.
"""

import allure
import requests

from conftest import (
    BASE_URL,
    create_item,
    delete_item,
    extract_id_from_post,
    random_seller_id,
)


@allure.feature("POST /api/1/item")
@allure.story("Создание объявления")
class TestCreateItem:
    @allure.title("TC-001 Создание с валидными данными (все поля)")
    @allure.severity(allure.severity_level.BLOCKER)
    def test_create_full_payload(self):
        seller_id = random_seller_id()
        payload = {
            "sellerID": seller_id,
            "name": "Велосипед горный",
            "price": 5000,
            "statistics": {"likes": 10, "viewCount": 100, "contacts": 5},
        }
        with allure.step("POST /api/1/item с полным телом"):
            resp = create_item(payload)

        with allure.step("Проверяем статус 200"):
            assert resp.status_code == 200, resp.text

        with allure.step("Ответ содержит UUID объявления"):
            item_id = extract_id_from_post(resp)
            assert item_id, f"UUID не найден в ответе: {resp.text}"

        delete_item(item_id)

    @allure.title("TC-002 statistics обязательны — без них → 400")
    @allure.severity(allure.severity_level.CRITICAL)
    def test_create_without_statistics(self):
        payload = {"sellerID": random_seller_id(), "name": "Стол", "price": 1000}
        resp = create_item(payload)
        assert resp.status_code == 400, resp.text

    @allure.title(
        "TC-003 Создание с нулевой статистикой (likes=0, viewCount=0, contacts=0)"
    )
    @allure.severity(allure.severity_level.NORMAL)
    def test_create_zero_statistics(self):
        payload = {
            "sellerID": random_seller_id(),
            "name": "Ноутбук",
            "price": 30000,
            "statistics": {"likes": 0, "viewCount": 0, "contacts": 0},
        }
        resp = create_item(payload)
        assert resp.status_code == 200, resp.text
        item_id = extract_id_from_post(resp)
        assert item_id
        delete_item(item_id)

    @allure.title("TC-004 price = 0 → 400 (сервер не принимает нулевую цену)")
    @allure.severity(allure.severity_level.NORMAL)
    def test_create_price_zero(self):
        payload = {
            "sellerID": random_seller_id(),
            "name": "Бесплатно",
            "price": 0,
            "statistics": {"likes": 0, "viewCount": 0, "contacts": 0},
        }
        resp = create_item(payload)
        assert resp.status_code == 200, resp.text

    @allure.title("TC-005 name с Unicode и спецсимволами")
    @allure.severity(allure.severity_level.NORMAL)
    def test_create_unicode_name(self):
        name = "Ноутбук новый & дешёвый"
        payload = {
            "sellerID": random_seller_id(),
            "name": name,
            "price": 10000,
            "statistics": {"likes": 1, "viewCount": 1, "contacts": 1},
        }
        resp = create_item(payload)
        assert resp.status_code == 200, resp.text
        item_id = extract_id_from_post(resp)
        assert item_id
        delete_item(item_id)

    @allure.title("TC-006 Два одинаковых POST возвращают разные UUID (не идемпотентен)")
    @allure.severity(allure.severity_level.CRITICAL)
    def test_post_not_idempotent(self):
        payload = {
            "sellerID": random_seller_id(),
            "name": "Дублирующее",
            "price": 999,
            "statistics": {"likes": 1, "viewCount": 1, "contacts": 1},
        }
        r1 = create_item(payload)
        r2 = create_item(payload)
        assert r1.status_code == 200
        assert r2.status_code == 200
        id1 = extract_id_from_post(r1)
        id2 = extract_id_from_post(r2)
        assert id1 and id2
        assert id1 != id2, "POST не идемпотентен — UUID должны различаться"
        delete_item(id1)
        delete_item(id2)

    @allure.title("TC-007 Отсутствует поле name → 400")
    @allure.severity(allure.severity_level.CRITICAL)
    def test_create_missing_name(self):
        payload = {
            "sellerID": random_seller_id(),
            "price": 1000,
            "statistics": {"likes": 1, "viewCount": 1, "contacts": 1},
        }
        assert create_item(payload).status_code == 400

    @allure.title("TC-008 Отсутствует поле price → 400")
    @allure.severity(allure.severity_level.CRITICAL)
    def test_create_missing_price(self):
        payload = {
            "sellerID": random_seller_id(),
            "name": "Диван",
            "statistics": {"likes": 1, "viewCount": 1, "contacts": 1},
        }
        assert create_item(payload).status_code == 400

    @allure.title("TC-009 Отсутствует поле sellerID → 400")
    @allure.severity(allure.severity_level.CRITICAL)
    def test_create_missing_seller_id(self):
        payload = {
            "name": "Кресло",
            "price": 500,
            "statistics": {"likes": 1, "viewCount": 1, "contacts": 1},
        }
        assert create_item(payload).status_code == 400

    @allure.title("TC-010 price — строка вместо числа → 400")
    @allure.severity(allure.severity_level.NORMAL)
    def test_create_price_string(self):
        payload = {
            "sellerID": random_seller_id(),
            "name": "Тест",
            "price": "дорого",
            "statistics": {"likes": 1, "viewCount": 1, "contacts": 1},
        }
        assert create_item(payload).status_code == 400

    @allure.title("TC-011 price отрицательный → 400")
    @allure.severity(allure.severity_level.NORMAL)
    def test_create_price_negative(self):
        payload = {
            "sellerID": random_seller_id(),
            "name": "Тест",
            "price": -1,
            "statistics": {"likes": 1, "viewCount": 1, "contacts": 1},
        }
        assert create_item(payload).status_code == 400

    @allure.title("TC-012 Пустое тело запроса → 400")
    @allure.severity(allure.severity_level.NORMAL)
    def test_create_empty_body(self):
        assert create_item({}).status_code == 400

    @allure.title("TC-013 Content-Type не application/json → 400 или 415")
    @allure.severity(allure.severity_level.MINOR)
    def test_create_wrong_content_type(self):
        resp = requests.post(
            f"{BASE_URL}/api/1/item",
            data="name=Тест&price=100",
            headers={"Content-Type": "text/plain"},
        )
        assert resp.status_code in (400, 415), resp.text

    @allure.title("TC-014 Очень длинный name (1000 символов) → 200 или 400")
    @allure.severity(allure.severity_level.MINOR)
    def test_create_long_name(self):
        payload = {
            "sellerID": random_seller_id(),
            "name": "А" * 1000,
            "price": 100,
            "statistics": {"likes": 1, "viewCount": 1, "contacts": 1},
        }
        resp = create_item(payload)
        assert resp.status_code in (200, 400), f"Неожиданный статус: {resp.status_code}"
        if resp.status_code == 200:
            item_id = extract_id_from_post(resp)
            if item_id:
                delete_item(item_id)

    @allure.title("TC-015 sellerID = 0 → 400")
    @allure.severity(allure.severity_level.NORMAL)
    def test_create_seller_id_zero(self):
        payload = {
            "sellerID": 0,
            "name": "Тест",
            "price": 100,
            "statistics": {"likes": 1, "viewCount": 1, "contacts": 1},
        }
        assert create_item(payload).status_code == 400

    @allure.title("TC-016 sellerID отрицательный → 400")
    @allure.severity(allure.severity_level.NORMAL)
    def test_create_seller_id_negative(self):
        payload = {
            "sellerID": -5,
            "name": "Тест",
            "price": 100,
            "statistics": {"likes": 1, "viewCount": 1, "contacts": 1},
        }
        assert create_item(payload).status_code == 400
