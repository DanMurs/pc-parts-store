# Тестирование программного продукта (`tests`)

Раздел содержит ручные тест-кейсы и журналы прогонов ПЗ № 7 ([`manual/`](manual/test-data/README.md)), а также автоматизированные модульные и интеграционные тесты `pytest` из ПЗ № 8 ([`automated/`](automated/conftest.py)), переиспользуемые в контейнере ПЗ № 9 ([`Dockerfile.test`](../Dockerfile.test)).

---

## 1. Структура каталога `tests/`

```
tests/
├── README.md                              # Навигация, команды запуска и сводка прогонов
├── automated/                             # Автотесты pytest (ПЗ № 8) и Dockerfile.test (ПЗ № 9)
│   ├── conftest.py                        # Изолированные фикстуры store_app, cart_manager, checkout_service
│   ├── test_cart_management.py            # 12 проверок модуля cart-management (Мурзаковский Д.Р.)
│   ├── test_order_checkout.py             # 14 проверок модуля order-checkout (Юсупов А.А.)
│   └── test_store_integration.py          # 2 интеграционных теста PCStoreApp (TC-E2E-01, TC-E2E-02)
└── manual/
    ├── test-data/
    │   ├── README.md                      # Описание каталога, промокодов, профилей и инструкция по сбросу
    │   └── test_catalog.json              # Единый набор тестовых данных (товары, промокоды, клиенты)
    ├── test-cases/
    │   ├── murzakovskiy.md                # 8 тест-кейсов (13 вариантов) для модуля cart-management
    │   ├── yusupov.md                     # 8 тест-кейсов (14 вариантов) для модуля order-checkout
    │   └── e2e.md                         # 2 сквозных сценария (PCStoreApp)
    ├── test-results/
    │   ├── murzakovskiy-run-01.md         # Run 01 на базовом коммите da1e46d (12 Passed, 1 Failed)
    │   ├── yusupov-run-01.md              # Run 01 на базовом коммите da1e46d (12 Passed, 2 Failed)
    │   ├── e2e-run-01.md                  # Run 01 E2E на базовом коммите da1e46d (2 Passed)
    │   ├── murzakovskiy-run-02.md         # Run 02 Retest + Regression на 29ace8c (13 Passed, 0 Failed)
    │   ├── yusupov-run-02.md              # Run 02 Retest + Regression на 29ace8c (14 Passed, 0 Failed)
    │   └── e2e-run-02.md                  # Run 02 E2E Regression на 29ace8c (2 Passed)
    └── bug-reports/
        ├── BUG-01.md                      # Валидация цифр в телефоне (Issue #2)
        ├── BUG-02.md                      # Повторный промокод с пробелами в email (Issue #3)
        └── BUG-03.md                      # Дублирование подписки в waitlist (Issue #1)
```

---

## 2. Распределение перекрёстного тестирования

| Тестировщик | Объект проверки | Автор модуля | Тест-кейсы | Run 01 (`da1e46d`) | Run 02 (`29ace8c`) |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Мурзаковский Д.Р.** (`@DanMurs`) | Модуль корзины `cart-management` | Юсупов А.А. | [murzakovskiy.md](manual/test-cases/murzakovskiy.md) | [murzakovskiy-run-01.md](manual/test-results/murzakovskiy-run-01.md) (`12/13 Passed`, 1 `Failed`) | [murzakovskiy-run-02.md](manual/test-results/murzakovskiy-run-02.md) (`13/13 Passed`) |
| **Юсупов А.А.** (`@AidarYusupov`) | Модуль заказа `order-checkout` | Мурзаковский Д.Р. | [yusupov.md](manual/test-cases/yusupov.md) | [yusupov-run-01.md](manual/test-results/yusupov-run-01.md) (`12/14 Passed`, 2 `Failed`) | [yusupov-run-02.md](manual/test-results/yusupov-run-02.md) (`14/14 Passed`) |
| **Команда (совместно)** | Контроллер `projects/src/app.py` (`E2E`) | Совместно | [e2e.md](manual/test-cases/e2e.md) | [e2e-run-01.md](manual/test-results/e2e-run-01.md) (`2/2 Passed`) | [e2e-run-02.md](manual/test-results/e2e-run-02.md) (`2/2 Passed`) |

---

## 3. Порядок запуска проверок (ПЗ № 7–9)

1. **Автоматизированный запуск (`pytest 9.2.0`, [`pytest.ini`](../pytest.ini), [`requirements-dev.txt`](../requirements-dev.txt)):**
   ```bash
   python -m pytest -q                    # полный набор (28 проверок)
   python -m pytest -m smoke -q           # быстрые smoke-проверки (3 проверки)
   python -m pytest -m "not smoke" -q     # основной регрессионный набор (25 проверок)
   python -m pytest -m integration -v     # интеграционные проверки PCStoreApp (2 проверки)
   ```
2. **Контейнеризированный запуск тестов (ПЗ № 9):**
   ```bash
   docker build -f Dockerfile.test -t pz9-tests:1.0 .
   docker run --rm pz9-tests:1.0
   ```
3. **Ручная проверка CLI (ПЗ № 7):** переключиться на `main`, запустить `python projects/src/app.py` и перед каждым тест-кейсом сбрасывать состояние (пункт `0` в меню CLI) по [`test-data/README.md`](manual/test-data/README.md).
