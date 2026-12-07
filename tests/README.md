# Тестирование программного продукта (`tests`)

Раздел содержит тестовые данные, ручные тест-кейсы перекрёстного и сквозного (`E2E`) тестирования, журналы ручных прогонов и реестр дефектов, подготовленные в рамках ПЗ № 7.

---

## 1. Структура каталога `tests/`

```
tests/
├── README.md                              # Навигация, регламент перекрёстного тестирования и сводка прогонов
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

## 3. Порядок запуска для ручной проверки

1. Переключиться на ветку `main` и убедиться в наличии актуальных файлов.
2. Запустить приложение из корня репозитория:
   ```bash
   python projects/src/app.py
   ```
3. Использовать тестовые наборы из [`test-data/README.md`](manual/test-data/README.md) и перед каждым новым тест-кейсом выполнять сброс состояния (пункт `0` в меню CLI).
4. Программная автоматизация проверок (на основе кандидатов, отобранных в ПЗ № 7) запланирована на ПЗ № 8.
