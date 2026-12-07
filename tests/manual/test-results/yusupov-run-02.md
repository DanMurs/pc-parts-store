# Журнал прогона 02 (Retest + Regression) — модуль `order-checkout` (`yusupov-run-02`)

- **Исполнитель (тестировщик):** Юсупов Айдар Альбертович (`@AidarYusupov`)
- **Проверяемый объект:** `modules/order-checkout/checkout_module.py` (`OrderCheckoutService`, исправления в ветке `fix/bug-01-02-checkout` коммитом `9e267e3`)
- **Полный хеш проверяемого коммита:** `29ace8cb5a225a036b5e0a618e9555a1b7abff7e`
- **Дата прогона:** 2026-12-07
- **Окружение:** `Windows-11-10.0.26300-SP0`, `Python 3.14.5`
- **Предыдущий прогон:** [yusupov-run-01.md](yusupov-run-01.md) (сохранён без изменений)

---

## Результаты повторной проверки дефектов (Confirmation Testing)

| TC / прогон | Ожидалось | Получено (фактическое поведение) | Статус | Закрытый дефект |
| :--- | :--- | :--- | :---: | :--- |
| `TC-ORD-03b` / 02 | `phone="----------"` → отказ `INVALID_CUSTOMER_DATA` | `success=False`, `code=INVALID_CUSTOMER_DATA` («Введите корректный номер телефона (10–18 символов, 10–15 цифр).») | **Passed** | [BUG-01](../bug-reports/BUG-01.md) ([Issue #2](https://github.com/DanMurs/pc-parts-store/issues/2)) |
| `TC-ORD-07` / 02 | Заказ 1: скидка `3198`; заказ 2 (`" ivanov@example.ru "`): скидка `0` | Заказ 1: `discount_rub=3198`; заказ 2: `discount_rub=0` («Промокод «PCBUILD10» уже был использован ранее.») | **Passed** | [BUG-02](../bug-reports/BUG-02.md) ([Issue #3](https://github.com/DanMurs/pc-parts-store/issues/3)) |

## Результаты регрессионной проверки (Regression Testing)

| TC / прогон | Ожидалось | Получено (фактическое поведение) | Статус |
| :--- | :--- | :--- | :---: |
| `TC-ORD-01` / 02 | `ORDER_CREATED`, «Оплачен», `28782`, `stock=13` | `success=True`, `ORD-2026-1001`, `total_rub=28782`, `stock=13` | **Passed** |
| `TC-ORD-02a` / 02 | `full_name=""` → `INVALID_CUSTOMER_DATA` | `success=False`, `code=INVALID_CUSTOMER_DATA` | **Passed** |
| `TC-ORD-02b` / 02 | `full_name="А"` → `INVALID_CUSTOMER_DATA` | `success=False`, `code=INVALID_CUSTOMER_DATA` | **Passed** |
| `TC-ORD-02c` / 02 | `full_name="Ян"` → `ORDER_CREATED` | `success=True`, `code=ORDER_CREATED` | **Passed** |
| `TC-ORD-03a` / 02 | `phone="123"` → `INVALID_CUSTOMER_DATA` | `success=False`, `code=INVALID_CUSTOMER_DATA` | **Passed** |
| `TC-ORD-04` / 02 | `OUT_OF_STOCK`, заказов `0` | `success=False`, `code=OUT_OF_STOCK`, заказов `0` | **Passed** |
| `TC-ORD-05` / 02 | `PAYMENT_DECLINED`, `reserve_released=True`, `stock=1` | `code=PAYMENT_DECLINED`, `reserve_released=True`, `stock=1`, `reserved=0` | **Passed** |
| `TC-ORD-06a` / 02 | Сумма `< 10000` → `discount_rub=0` | `discount_rub=0` (минимальная сумма 10 000 руб.) | **Passed** |
| `TC-ORD-06b` / 02 | Просроченный `OLDCODE` → `discount_rub=0` | `discount_rub=0` (срок истёк) | **Passed** |
| `TC-ORD-06c` / 02 | Категорийный `GPU5` для `CPU` → `discount_rub=0` | `discount_rub=0` (не применим) | **Passed** |
| `TC-ORD-08a` / 02 | `cash_on_delivery` → «Новый», `tx=None`, `stock=5` | `success=True`, `status=Новый`, `transaction_id=None`, `stock=5` | **Passed** |
| `TC-ORD-08b` / 02 | `"crypto"` → `INVALID_PAYMENT_METHOD` | `success=False`, `code=INVALID_PAYMENT_METHOD` | **Passed** |

---

## Итог прогона Run 02 (`order-checkout`)
- **Всего проверок:** 14 (8 тест-кейсов) | **Passed:** 14 | **Failed:** 0 | **Blocked:** 0 | **Not Run:** 0.
