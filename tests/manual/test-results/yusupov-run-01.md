# Журнал прогона 01 — модуль `order-checkout` (`yusupov-run-01`)

- **Исполнитель (тестировщик):** Юсупов Айдар Альбертович (`@AidarYusupov`)
- **Проверяемый объект:** `modules/order-checkout/checkout_module.py` (`OrderCheckoutService`, разработчик Мурзаковский Д.Р.)
- **Полный хеш проверяемого коммита:** `da1e46df3da42ae9b397f210134501f1497d52b8`
- **Дата прогона:** 2026-12-07
- **Окружение:** `Windows-11-10.0.26300-SP0`, `Python 3.14.5` (CLI / `PCStoreApp` с `tests/manual/test-data/test_catalog.json`)
- **Тест-кейсы:** [yusupov.md](../test-cases/yusupov.md)

---

## Результаты выполнения (Run 01)

| TC / прогон | Ожидалось | Получено (фактическое поведение) | Статус | Связанный дефект |
| :--- | :--- | :--- | :---: | :--- |
| `TC-ORD-01` / 01 | `ORDER_CREATED`, «Оплачен», скидка `3198`, итого `28782`, `stock=13`, `offer_registration=True` | `success=True`, `code=ORDER_CREATED`, `ORD-2026-1001`, `total_rub=28782`, `stock=13`, `reserved=0` | **Passed** | — |
| `TC-ORD-02a` / 01 | `full_name=""` → отказ `INVALID_CUSTOMER_DATA` | `success=False`, `code=INVALID_CUSTOMER_DATA` | **Passed** | — |
| `TC-ORD-02b` / 01 | `full_name="А"` → отказ `INVALID_CUSTOMER_DATA` | `success=False`, `code=INVALID_CUSTOMER_DATA` | **Passed** | — |
| `TC-ORD-02c` / 01 | `full_name="Ян"` → успех `ORDER_CREATED` | `success=True`, `code=ORDER_CREATED` | **Passed** | — |
| `TC-ORD-03a` / 01 | `phone="123"` → отказ `INVALID_CUSTOMER_DATA` | `success=False`, `code=INVALID_CUSTOMER_DATA` («Введите корректный номер телефона (10–18 символов, цифры).») | **Passed** | — |
| `TC-ORD-03b` / 01 | `phone="----------"` → отказ `INVALID_CUSTOMER_DATA` | `success=True`, `code=ORDER_CREATED`, создан заказ `ORD-2026-1001` (статус «Оплачен») | **Failed** | [BUG-01](../bug-reports/BUG-01.md) ([Issue #2](https://github.com/DanMurs/pc-parts-store/issues/2)) |
| `TC-ORD-04` / 01 | `stock=0` → отказ `OUT_OF_STOCK`, заказов `0` | `success=False`, `code=OUT_OF_STOCK`, заказов `0` | **Passed** | — |
| `TC-ORD-05` / 01 | `PAYMENT_DECLINED`, `reserve_released=True`, `stock=1`, `reserved=0` | `code=PAYMENT_DECLINED`, `reserve_released=True`, `stock=1`, `reserved=0` | **Passed** | — |
| `TC-ORD-06a` / 01 | Сумма 9890 < 10000 → `discount_rub=0` + причина порога | `discount_rub=0`, `promo_note`: «Минимальная сумма заказа для промокода «PCBUILD10» — 10000 руб.» | **Passed** | — |
| `TC-ORD-06b` / 01 | Просроченный `OLDCODE` → `discount_rub=0` + причина срока | `discount_rub=0`, `promo_note`: «Срок действия промокода «OLDCODE» истёк (2026-12-06).» | **Passed** | — |
| `TC-ORD-06c` / 01 | Категорийный `GPU5` для `CPU` → `discount_rub=0` + причина | `discount_rub=0`, `promo_note`: «Промокод «GPU5» не применим к выбранным комплектующим.» | **Passed** | — |
| `TC-ORD-07` / 01 | Заказ 1: скидка `3198`; заказ 2 (`" ivanov@example.ru "`): скидка `0` | Заказ 1: `discount_rub=3198`; заказ 2: `discount_rub=3198`, промокод применён повторно | **Failed** | [BUG-02](../bug-reports/BUG-02.md) ([Issue #3](https://github.com/DanMurs/pc-parts-store/issues/3)) |
| `TC-ORD-08a` / 01 | `cash_on_delivery` → `ORDER_CREATED`, «Новый», `tx=None`, `stock=5` | `success=True`, `status=Новый`, `transaction_id=None`, `stock=5` | **Passed** | — |
| `TC-ORD-08b` / 01 | `"crypto"` → отказ `INVALID_PAYMENT_METHOD` | `success=False`, `code=INVALID_PAYMENT_METHOD` | **Passed** | — |

---

## Итог прогона Run 01 (`order-checkout`)
- **Всего проверок (вариантов запуска):** 14 (8 тест-кейсов).
- **Passed:** 12 (6 тест-кейсов).
- **Failed:** 2 (`TC-ORD-03b` — заведён `BUG-01` / Issue `#2`; `TC-ORD-07` — заведён `BUG-02` / Issue `#3`).
- **Blocked:** 0 | **Not Run:** 0.
