import random
import re

import pytest
import requests

BASE_URL = "https://qa-internship.avito.com"

# Реальный формат ответа POST:
# {"status": "Сохранили объявление - <uuid>"}
_UUID_RE = re.compile(r"[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}")


def extract_id_from_post(resp: requests.Response) -> str | None:
    """Извлекает UUID из строки вида 'Сохранили объявление - <uuid>'."""
    try:
        text = resp.json().get("status", "")
        m = _UUID_RE.search(text)
        return m.group(0) if m else None
    except Exception:
        return None


def random_seller_id() -> int:
    return random.randint(111111, 999999)


def create_item(payload: dict) -> requests.Response:
    return requests.post(
        f"{BASE_URL}/api/1/item",
        json=payload,
        headers={"Content-Type": "application/json", "Accept": "application/json"},
    )


def get_item(item_id: str) -> requests.Response:
    return requests.get(
        f"{BASE_URL}/api/1/item/{item_id}",
        headers={"Accept": "application/json"},
    )


def get_seller_items(seller_id: int) -> requests.Response:
    return requests.get(
        f"{BASE_URL}/api/1/{seller_id}/item",
        headers={"Accept": "application/json"},
    )


def get_statistic_v1(item_id: str) -> requests.Response:
    return requests.get(
        f"{BASE_URL}/api/1/statistic/{item_id}",
        headers={"Accept": "application/json"},
    )


def get_statistic_v2(item_id: str) -> requests.Response:
    return requests.get(
        f"{BASE_URL}/api/2/statistic/{item_id}",
        headers={"Accept": "application/json"},
    )


def delete_item(item_id: str) -> requests.Response:
    return requests.delete(
        f"{BASE_URL}/api/2/item/{item_id}",
        headers={"Accept": "application/json"},
    )


# ── Фикстуры ────────────────────────────────────────────────────────────────


@pytest.fixture
def seller_id():
    return random_seller_id()


@pytest.fixture
def created_item_id():
    """Создаёт объявление, возвращает его UUID. Удаляет после теста."""
    payload = {
        "sellerID": random_seller_id(),
        "name": "Fixture Item",
        "price": 1000,
        "statistics": {"likes": 5, "viewCount": 50, "contacts": 3},
    }
    resp = create_item(payload)
    assert resp.status_code == 200, (
        f"Не удалось создать объявление в фикстуре: {resp.text}"
    )
    item_id = extract_id_from_post(resp)
    assert item_id, f"Не удалось извлечь id из ответа: {resp.text}"
    yield item_id
    delete_item(item_id)
