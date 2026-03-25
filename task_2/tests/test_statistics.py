import allure

from conftest import (
    create_item,
    delete_item,
    extract_id_from_post,
    get_statistic_v1,
    get_statistic_v2,
    random_seller_id,
)


@allure.feature("GET /api/1/statistic/:id")
@allure.story("Статистика по объявлению v1")
class TestStatisticV1:
    @allure.title("TC-301 Статистика существующего объявления → 200")
    @allure.severity(allure.severity_level.BLOCKER)
    def test_get_statistic_existing(self, created_item_id):
        resp = get_statistic_v1(created_item_id)
        assert resp.status_code == 200, resp.text
        body = resp.json()
        assert isinstance(body, list)
        assert len(body) > 0

    @allure.title("TC-302 Значения статистики совпадают с переданными при создании")
    @allure.severity(allure.severity_level.CRITICAL)
    def test_statistic_values_match_post(self):
        stats = {"likes": 7, "viewCount": 42, "contacts": 3}
        payload = {
            "sellerID": random_seller_id(),
            "name": "Статистика тест",
            "price": 500,
            "statistics": stats,
        }
        with allure.step("Создаём объявление"):
            r = create_item(payload)
        assert r.status_code == 200
        item_id = extract_id_from_post(r)
        assert item_id

        with allure.step("Получаем статистику"):
            resp = get_statistic_v1(item_id)
        assert resp.status_code == 200
        stat = resp.json()[0]

        with allure.step("Сравниваем значения"):
            assert stat["likes"] == stats["likes"]
            assert stat["viewCount"] == stats["viewCount"]
            assert stat["contacts"] == stats["contacts"]

        delete_item(item_id)

    @allure.title("TC-303 Типы данных статистики — integer")
    @allure.severity(allure.severity_level.NORMAL)
    def test_statistic_types(self, created_item_id):
        resp = get_statistic_v1(created_item_id)
        assert resp.status_code == 200
        stat = resp.json()[0]
        assert isinstance(stat["likes"], int)
        assert isinstance(stat["viewCount"], int)
        assert isinstance(stat["contacts"], int)

    @allure.title(
        "TC-304 Несуществующий ID → 400 (фактическое поведение, ожидалось 404)"
    )
    @allure.severity(allure.severity_level.CRITICAL)
    def test_statistic_nonexistent_id(self):
        resp = get_statistic_v1("00000000-0000-0000-0000-000000000000")
        assert resp.status_code == 404, resp.text

    @allure.title("TC-305 GET statistic идемпотентен")
    @allure.severity(allure.severity_level.NORMAL)
    def test_statistic_idempotent(self, created_item_id):
        r1 = get_statistic_v1(created_item_id)
        r2 = get_statistic_v1(created_item_id)
        assert r1.status_code == 200
        assert r2.status_code == 200
        assert r1.json() == r2.json()


@allure.feature("GET /api/2/statistic/:id")
@allure.story("Статистика по объявлению v2")
class TestStatisticV2:
    @allure.title("TC-401 Статистика v2 совпадает с v1 для одного объявления")
    @allure.severity(allure.severity_level.CRITICAL)
    def test_statistic_v1_equals_v2(self, created_item_id):
        r1 = get_statistic_v1(created_item_id)
        r2 = get_statistic_v2(created_item_id)
        assert r1.status_code == 200
        assert r2.status_code == 200
        assert r1.json() == r2.json(), f"v1: {r1.json()}\nv2: {r2.json()}"

    @allure.title("TC-402 Несуществующий ID в v2 → 400 или 404")
    @allure.severity(allure.severity_level.NORMAL)
    def test_statistic_v2_nonexistent(self):
        resp = get_statistic_v2("00000000-0000-0000-0000-000000000000")
        assert resp.status_code in (400, 404), resp.text
