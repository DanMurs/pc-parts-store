# Журнал прогона 01 — модуль `cart-management` (`murzakovskiy-run-01`)

- **Исполнитель (тестировщик):** Мурзаковский Даниил Романович (`@DanMurs`)
- **Проверяемый объект:** `modules/cart-management/cart_module.py` (`CartManager`, разработчик Юсупов А.А.)
- **Полный хеш проверяемого коммита:** `da1e46df3da42ae9b397f210134501f1497d52b8`
- **Дата прогона:** 2026-12-07
- **Окружение:** `Windows-11-10.0.26300-SP0`, `Python 3.14.5` (CLI / `PCStoreApp` с `tests/manual/test-data/test_catalog.json`)
- **Тест-кейсы:** [murzakovskiy.md](../test-cases/murzakovskiy.md)

---

## Результаты выполнения (Run 01)

| TC / прогон | Ожидалось | Получено (фактическое поведение) | Статус | Связанный дефект |
| :--- | :--- | :--- | :---: | :--- |
| `TC-CART-01` / 01 | `ADDED_TO_CART`, `cookie`, `header_counter=2`, `subtotal_rub=31980` | `success=True`, `code=ADDED_TO_CART`, `storage=cookie`, `header_counter=2`, `subtotal_rub=31980` | **Passed** | — |
| `TC-CART-02` / 01 | `ADDED_TO_CART`, `database`, `header_counter=2`, `subtotal_rub=19780` | `success=True`, `code=ADDED_TO_CART`, `storage=database`, `header_counter=2`, `subtotal_rub=19780` | **Passed** | — |
| `TC-CART-03a` / 01 | `qty=0` → отказ `INVALID_QUANTITY`, `counter=0` | `success=False`, `code=INVALID_QUANTITY`, `header_counter=0` | **Passed** | — |
| `TC-CART-03b` / 01 | `qty=1` → успех `ADDED_TO_CART`, `counter=1` | `success=True`, `code=ADDED_TO_CART`, `header_counter=1` | **Passed** | — |
| `TC-CART-03c` / 01 | `qty=2` → успех `ADDED_TO_CART`, `counter=2` | `success=True`, `code=ADDED_TO_CART`, `header_counter=2` | **Passed** | — |
| `TC-CART-04a` / 01 | `qty=9` → успех `ADDED_TO_CART`, `counter=9` | `success=True`, `code=ADDED_TO_CART`, `header_counter=9` | **Passed** | — |
| `TC-CART-04b` / 01 | `qty=10` → успех `ADDED_TO_CART`, `counter=10` | `success=True`, `code=ADDED_TO_CART`, `header_counter=10` | **Passed** | — |
| `TC-CART-04c` / 01 | `qty=11` → отказ `LIMIT_EXCEEDED`, `counter=0` | `success=False`, `code=LIMIT_EXCEEDED`, `header_counter=0` | **Passed** | — |
| `TC-CART-05` / 01 | Шаг 1 (`+6`) ОК; шаг 2 (`+5`) отказ `LIMIT_EXCEEDED`, `counter=6` | Шаг 1 `ADDED_TO_CART`, шаг 2 `LIMIT_EXCEEDED`, `header_counter=6` | **Passed** | — |
| `TC-CART-06` / 01 | Оба вызова `OUT_OF_STOCK`, в `waitlist` ровно 1 запись для `(77, 3)` | `r1=OUT_OF_STOCK`, `r2=OUT_OF_STOCK`, записей в `waitlist` для `(77, 3)`: **2** (дублирование) | **Failed** | [BUG-03](../bug-reports/BUG-03.md) ([Issue #1](https://github.com/DanMurs/pc-parts-store/issues/1)) |
| `TC-CART-07` / 01 | Отказ `EXCEEDS_STOCK`, `counter=0` | `success=False`, `code=EXCEEDS_STOCK` («запрошено 7 шт., доступно 6 шт.»), `counter=0` | **Passed** | — |
| `TC-CART-08a` / 01 | `qty=-2` → отказ `INVALID_QUANTITY` | `success=False`, `code=INVALID_QUANTITY` | **Passed** | — |
| `TC-CART-08b` / 01 | `product_id=999` → отказ `PRODUCT_NOT_FOUND` | `success=False`, `code=PRODUCT_NOT_FOUND` | **Passed** | — |

---

## Итог прогона Run 01 (`cart-management`)
- **Всего проверок (вариантов запуска):** 13 (8 тест-кейсов).
- **Passed:** 12 (7 тест-кейсов).
- **Failed:** 1 (`TC-CART-06` — заведён дефект `BUG-03` / GitHub Issue `#1`).
- **Blocked:** 0 | **Not Run:** 0.
