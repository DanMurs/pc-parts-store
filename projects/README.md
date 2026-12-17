# Программная часть разрабатываемого продукта (`projects`)

В данном каталоге размещается объединённое приложение «Интернет-магазин комплектующих для ПК» (`PCStoreApp`), связывающее индивидуальные модули из `modules/`.

## Структура раздела
- `src/app.py` — общий управляющий компонент (`PCStoreApp`), объединяющий `CartManager` (`modules/cart-management/`) и `OrderCheckoutService` (`modules/order-checkout/`) поверх единого каталога из `tests/manual/test-data/test_catalog.json` без дублирования логики;
- `docs/run-guide.md` — инструкция по запуску, интерактивному тестированию и сбросу тестовых данных;
- `docs/docker-architecture.md` — архитектура контейнеризации (`Dockerfile`, `Dockerfile.test`, `.dockerignore`) и конвейера доставки (`docker-delivery.yml`).

## Требования к среде и запуск (ПЗ № 6–9)
- **Локальное окружение:** Python 3.12+ (зависимости приложения — стандартная библиотека, зафиксировано в [`requirements.txt`](../requirements.txt); для автотестов — [`requirements-dev.txt`](../requirements-dev.txt) с `pytest==9.2.0`).
- **Интерактивное приложение:** `python projects/src/app.py`
- **Сквозная проверка (`--demo`):** `python projects/src/app.py --demo` (возвращает код `0`, оформляет заказ `ORD-2026-1001`).
- **Запуск в Docker-контейнере:**
  ```bash
  docker build -t pz9-app:1.0 .
  docker run --rm pz9-app:1.0
  ```

## Текущий статус (ПЗ № 6–9)
Ветки модулей (`feature/order-checkout`, `feature/cart-management`) интегрированы в `main`; реализованы автотесты [`tests/automated/`](../tests/README.md), CI/CD-конвейер GitHub Actions (`.github/workflows/`) и контейнерные сборки (`Dockerfile`, `Dockerfile.test`). На `main` проверен контейнерный образ `pz9-app:ci` (артефакт `verified-image` ID `17175948684`, [подробнее](docs/docker-architecture.md)).
