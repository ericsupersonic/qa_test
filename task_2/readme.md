# API Tests

Автоматические тесты для API микросервиса объявлений `https://qa-internship.avito.com`.

## Требования

- Python 3.11+
- pip

## Установка

```bash
# Клонируйте репозиторий и перейдите в папку проекта
cd task_2

# Создайте виртуальное окружение
python -m venv .venv
source .venv/bin/activate      # macOS / Linux
.venv\Scripts\activate         # Windows

# Установите зависимости
pip install -r requirements.txt
```

## Запуск тестов

### Все тесты

```bash
pytest
```

### Конкретный файл

```bash
pytest tests/test_create_item.py
```

### Конкретный тест-кейс

```bash
pytest tests/test_create_item.py::TestCreateItem::test_create_full_payload
```

### Только E2E

```bash
pytest tests/test_e2e_and_nonfunctional.py::TestE2E
```

### С выводом подробностей

```bash
pytest -v --tb=long
```

## Запуск с Allure-отчётом

### 1. Установите Allure CLI

```bash
brew install allure # macos
scoop install allure # windows

# Linux
# Скачайте с https://github.com/allure-framework/allure2/releases
# и добавьте bin/ в PATH
```

### 2. Запустите тесты с генерацией отчёта

```bash
pytest --alluredir=allure-results
```

### 3. Откройте отчёт

```bash
allure serve allure-results
```

Либо сгенерируйте статический HTML:

```bash
allure generate allure-results -o allure-report --clean
allure open allure-report
```

## Линтер и форматтер (Ruff)

Конфигурация находится в `ruff.toml`.

### Проверить стиль кода

```bash
ruff check .
```

### Автоматически исправить ошибки

```bash
ruff check . --fix
```

### Отформатировать код

```bash
ruff format .
```

### Проверить форматирование без изменений

```bash
ruff format . --check
```

## Переменные окружения

По умолчанию тесты используют `https://qa-internship.avito.com`.  
Если нужно переопределить хост — измените `BASE_URL` в `conftest.py`.

## Примечания

- `sellerID` генерируется случайно в диапазоне `111111–999999` для избежания пересечений.
- Фикстура `created_item` автоматически удаляет объявление после каждого теста.
- Тесты независимы и воспроизводимы.