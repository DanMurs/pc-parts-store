# Журнал прогона 02 (Retest + Regression) — модуль `cart-management` (`murzakovskiy-run-02`)

- **Исполнитель (тестировщик):** Мурзаковский Даниил Романович (`@DanMurs`)
- **Проверяемый объект:** `modules/cart-management/cart_module.py` (`CartManager`, исправление в ветке `fix/bug-03-cart` коммитом `cd98338`)
- **Полный хеш проверяемого коммита:** `29ace8cb5a225a036b5e0a618e9555a1b7abff7e`
- **Дата прогона:** 2026-12-07
- **Окружение:** `Windows-11-10.0.26300-SP0`, `Python 3.14.5`
- **Предыдущий прогон:** [murzakovskiy-run-01.md](murzakovskiy-run-01.md) (сохранён без изменений)

---

## Результаты повторной проверки дефектов (Confirmation Testing)

| TC / прогон | Ожидалось | Получено (фактическое поведение) | Статус | Закрытый дефект |
| :--- | :--- | :--- | :---: | :--- |
| `TC-CART-06` / 02 | Оба вызова `OUT_OF_STOCK`, ровно 1 запись в `waitlist` для `(77, 3)` | `r1=OUT_OF_STOCK`, `r2=OUT_OF_STOCK`, записей в `waitlist` для `(77, 3)`: **1** | **Passed** | [BUG-03](../bug-reports/BUG-03.md) ([Issue #1](https://github.com/DanMurs/pc-parts-store/issues/1)) |

## Результаты регрессионной проверки (Regression Testing)

| TC / прогон | Ожидалось | Получено (фактическое поведение) | Статус |
| :--- | :--- | :--- | :---: |
| `TC-CART-01` / 02 | `ADDED_TO_CART`, `cookie`, `header_counter=2`, `subtotal_rub=31980` | `success=True`, `code=ADDED_TO_CART`, `storage=cookie`, `header_counter=2`, `subtotal_rub=31980` | **Passed** |
| `TC-CART-02` / 02 | `ADDED_TO_CART`, `database`, `header_counter=2`, `subtotal_rub=19780` | `success=True`, `code=ADDED_TO_CART`, `storage=database`, `header_counter=2`, `subtotal_rub=19780` | **Passed** |
| `TC-CART-03a` / 02 | `qty=0` → отказ `INVALID_QUANTITY`, `counter=0` | `success=False`, `code=INVALID_QUANTITY`, `header_counter=0` | **Passed** |
| `TC-CART-03b` / 02 | `qty=1` → успех `ADDED_TO_CART`, `counter=1` | `success=True`, `code=ADDED_TO_CART`, `header_counter=1` | **Passed** |
| `TC-CART-03c` / 02 | `qty=2` → успех `ADDED_TO_CART`, `counter=2` | `success=True`, `code=ADDED_TO_CART`, `header_counter=2` | **Passed** |
| `TC-CART-04a` / 02 | `qty=9` → успех `ADDED_TO_CART`, `counter=9` | `success=True`, `code=ADDED_TO_CART`, `header_counter=9` | **Passed** |
| `TC-CART-04b` / 02 | `qty=10` → успех `ADDED_TO_CART`, `counter=10` | `success=True`, `code=ADDED_TO_CART`, `header_counter=10` | **Passed** |
| `TC-CART-04c` / 02 | `qty=11` → отказ `LIMIT_EXCEEDED`, `counter=0` | `success=False`, `code=LIMIT_EXCEEDED`, `header_counter=0` | **Passed** |
| `TC-CART-05` / 02 | Шаг 1 (`+6`) ОК; шаг 2 (`+5`) отказ `LIMIT_EXCEEDED`, `counter=6` | `step1=ADDED_TO_CART`, `step2=LIMIT_EXCEEDED`, `header_counter=6` | **Passed** |
| `TC-CART-07` / 02 | Отказ `EXCEEDS_STOCK`, `counter=0` | `success=False`, `code=EXCEEDS_STOCK`, `header_counter=0` | **Passed** |
| `TC-CART-08a` / 02 | `qty=-2` → отказ `INVALID_QUANTITY` | `success=False`, `code=INVALID_QUANTITY` | **Passed** |
| `TC-CART-08b` / 02 | `product_id=999` → отказ `PRODUCT_NOT_FOUND` | `success=False`, `code=PRODUCT_NOT_FOUND` | **Passed** |

---

## Итог прогона Run 02 (`cart-management`)
- **Всего проверок:** 13 (8 тест-кейсов) | **Passed:** 13 | **Failed:** 0 | **Blocked:** 0 | **Not Run:** 0.
