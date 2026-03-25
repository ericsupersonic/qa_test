import time

import allure
import pytest
import requests

from conftest import (
    BASE_URL,
    create_item,
    delete_item,
    extract_id_from_post,
    get_item,
    get_seller_items,
    get_statistic_v1,
    get_statistic_v2,
    random_seller_id,
)


@allure.feature("E2E")
@allure.story("Сквозные сценарии")
class TestE2E:
    @allure.title("TC-E2E-001 Создание → Чтение → Статистика → Удаление → Проверка 404")
    @allure.severity(allure.severity_level.BLOCKER)
    def test_full_lifecycle(self):
        seller_id = random_seller_id()
        payload = {
            "sellerID": seller_id,
            "name": "E2E Велосипед",
            "price": 12000,
            "statistics": {"likes": 3, "viewCount": 30, "contacts": 2},
        }

        with allure.step("1. POST — создаём объявление"):
            post_resp = create_item(payload)
            assert post_resp.status_code == 200, post_resp.text
            item_id = extract_id_from_post(post_resp)
            assert item_id, f"UUID не найден в ответе: {post_resp.text}"

        with allure.step("2. GET item — объявление существует"):
            get_resp = get_item(item_id)
            assert get_resp.status_code == 200
            item = get_resp.json()[0]
            assert item["name"] == payload["name"]
            assert item["price"] == payload["price"]

        with allure.step("3. GET statistic — проверяем статистику"):
            stat_resp = get_statistic_v1(item_id)
            assert stat_resp.status_code == 200
            stat = stat_resp.json()[0]
            assert stat["likes"] == payload["statistics"]["likes"]
            assert stat["viewCount"] == payload["statistics"]["viewCount"]
            assert stat["contacts"] == payload["statistics"]["contacts"]

        with allure.step("4. DELETE — удаляем объявление"):
            del_resp = delete_item(item_id)
            assert del_resp.status_code == 200

        with allure.step("5. GET item → 404 после удаления"):
            check_resp = get_item(item_id)
            assert check_resp.status_code == 404, (
                f"Ожидается 404, получено {check_resp.status_code}: {check_resp.text}"
            )

    @allure.title("TC-E2E-002 Создание нескольких объявлений → Список по sellerID")
    @allure.severity(allure.severity_level.CRITICAL)
    def test_multiple_items_for_seller(self):
        seller_id = random_seller_id()
        created_ids = []

        with allure.step("Создаём 3 объявления для одного продавца"):
            for name, price in [("Стул", 500), ("Стол", 2000), ("Шкаф", 8000)]:
                r = create_item(
                    {
                        "sellerID": seller_id,
                        "name": name,
                        "price": price,
                        "statistics": {"likes": 1, "viewCount": 1, "contacts": 1},
                    }
                )
                assert r.status_code == 200
                item_id = extract_id_from_post(r)
                assert item_id
                created_ids.append(item_id)

        with allure.step("GET /api/1/{sellerID}/item"):
            resp = get_seller_items(seller_id)
        assert resp.status_code == 200
        returned_ids = [item["id"] for item in resp.json()]

        with allure.step("Все 3 объявления присутствуют в списке"):
            for item_id in created_ids:
                assert item_id in returned_ids, f"Объявление {item_id} не найдено"

        for item_id in created_ids:
            delete_item(item_id)

    @allure.title("TC-E2E-003 Статистика v1 и v2 совпадают для одного объявления")
    @allure.severity(allure.severity_level.NORMAL)
    def test_statistic_v1_vs_v2(self):
        payload = {
            "sellerID": random_seller_id(),
            "name": "Сравнение статистики",
            "price": 3000,
            "statistics": {"likes": 9, "viewCount": 99, "contacts": 7},
        }
        with allure.step("Создаём объявление"):
            r = create_item(payload)
            assert r.status_code == 200
            item_id = extract_id_from_post(r)
            assert item_id

        with allure.step("Сравниваем v1 и v2"):
            r1 = get_statistic_v1(item_id)
            r2 = get_statistic_v2(item_id)
            assert r1.status_code == 200
            assert r2.status_code == 200
            assert r1.json() == r2.json(), f"v1: {r1.json()}\nv2: {r2.json()}"

        delete_item(item_id)


@allure.feature("Нефункциональные")
@allure.story("Производительность и заголовки")
class TestNonFunctional:
    @pytest.fixture
    def nf_item_id(self):
        r = create_item(
            {
                "sellerID": random_seller_id(),
                "name": "NF тест",
                "price": 1,
                "statistics": {"likes": 1, "viewCount": 1, "contacts": 1},
            }
        )
        assert r.status_code == 200
        item_id = extract_id_from_post(r)
        assert item_id
        yield item_id
        delete_item(item_id)

    @allure.title("TC-NF-001 Время ответа POST < 2000 мс")
    @allure.severity(allure.severity_level.NORMAL)
    def test_post_response_time(self):
        payload = {
            "sellerID": random_seller_id(),
            "name": "Быстрый тест",
            "price": 100,
            "statistics": {"likes": 1, "viewCount": 1, "contacts": 1},
        }
        start = time.time()
        resp = create_item(payload)
        elapsed = (time.time() - start) * 1000
        allure.attach(
            f"{elapsed:.0f} мс",
            name="Время ответа POST",
            attachment_type=allure.attachment_type.TEXT,
        )
        assert resp.status_code == 200
        assert elapsed < 2000, f"POST слишком медленный: {elapsed:.0f} мс"
        item_id = extract_id_from_post(resp)
        if item_id:
            delete_item(item_id)

    @allure.title("TC-NF-002 Время ответа GET < 1000 мс")
    @allure.severity(allure.severity_level.NORMAL)
    def test_get_response_time(self, nf_item_id):
        start = time.time()
        resp = get_item(nf_item_id)
        elapsed = (time.time() - start) * 1000
        allure.attach(
            f"{elapsed:.0f} мс",
            name="Время ответа GET",
            attachment_type=allure.attachment_type.TEXT,
        )
        assert resp.status_code == 200
        assert elapsed < 1000, f"GET слишком медленный: {elapsed:.0f} мс"

    @allure.title("TC-NF-003 Content-Type в ответе = application/json")
    @allure.severity(allure.severity_level.NORMAL)
    def test_response_content_type(self, nf_item_id):
        resp = get_item(nf_item_id)
        assert resp.status_code == 200
        ct = resp.headers.get("Content-Type", "")
        assert "application/json" in ct, f"Content-Type: {ct}"

    @allure.title("TC-NF-004 GET без заголовка Accept работает корректно")
    @allure.severity(allure.severity_level.MINOR)
    def test_get_without_accept_header(self, nf_item_id):
        resp = requests.get(f"{BASE_URL}/api/1/item/{nf_item_id}")
        assert resp.status_code == 200, resp.text
