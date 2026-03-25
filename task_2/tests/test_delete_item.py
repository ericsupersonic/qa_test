import allure

from conftest import (
    create_item,
    delete_item,
    extract_id_from_post,
    get_item,
    random_seller_id,
)


def _make_item() -> str:
    """Создаёт объявление и возвращает его ID."""
    payload = {
        "sellerID": random_seller_id(),
        "name": "Delete test item",
        "price": 100,
        "statistics": {"likes": 1, "viewCount": 1, "contacts": 1},
    }
    r = create_item(payload)
    assert r.status_code == 200, r.text
    item_id = extract_id_from_post(r)
    assert item_id
    return item_id


@allure.feature("DELETE /api/2/item/:id")
@allure.story("Удаление объявления")
class TestDeleteItem:
    @allure.title("TC-501 Удаление существующего объявления → 200")
    @allure.severity(allure.severity_level.BLOCKER)
    def test_delete_existing_item(self):
        item_id = _make_item()
        with allure.step(f"DELETE /api/2/item/{item_id}"):
            resp = delete_item(item_id)
        assert resp.status_code == 200, resp.text

    @allure.title("TC-502 Объявление недоступно после удаления → GET возвращает 404")
    @allure.severity(allure.severity_level.BLOCKER)
    def test_deleted_item_not_found(self):
        item_id = _make_item()

        with allure.step("Удаляем объявление"):
            d = delete_item(item_id)
        assert d.status_code == 200

        with allure.step("GET после удаления → 404"):
            g = get_item(item_id)
        assert g.status_code == 404, (
            f"Ожидается 404, получено {g.status_code}: {g.text}"
        )

    @allure.title(
        "TC-503 DELETE с невалидным ID → 400 (фактическое поведение, ожидалось 404)"
    )
    @allure.severity(allure.severity_level.CRITICAL)
    def test_delete_nonexistent_item(self):
        resp = delete_item("invalid-id-format")
        assert resp.status_code == 404, resp.text

    @allure.title("TC-504 Повторное удаление → первый 200, второй 400 или 404")
    @allure.severity(allure.severity_level.NORMAL)
    def test_delete_twice(self):
        item_id = _make_item()

        with allure.step("Первое DELETE → 200"):
            d1 = delete_item(item_id)
        assert d1.status_code == 200

        with allure.step("Второе DELETE → 400 или 404"):
            d2 = delete_item(item_id)
        assert d2.status_code in (400, 404), (
            f"Повторное удаление должно вернуть 400 или 404, получено: {d2.status_code}"
        )

    @allure.title("TC-505 ID с пробелом → 400 или 404")
    @allure.severity(allure.severity_level.MINOR)
    def test_delete_space_id(self):
        resp = delete_item(" ")
        assert resp.status_code in (400, 404), resp.text
