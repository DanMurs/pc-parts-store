# BUG-01. Валидация телефона в `order-checkout` пропускает строку без цифр

| Поле | Значение |
| :--- | :--- |
| **ID / заголовок** | `BUG-01`. Валидация телефона в `order-checkout` пропускает строку без цифр |
| **GitHub Issue** | [Issue #2](https://github.com/DanMurs/pc-parts-store/issues/2) |
| **Версия / окружение** | Коммит [`da1e46df3da42ae9b397f210134501f1497d52b8`](../../../projects/src/app.py), `Windows-11-10.0.26300-SP0`, Python `3.14.5`, прогон `Run 01` |
| **Связанный тест** | `TC-ORD-03b`; `ФТ-06`, `UC-06` (поток `A3`) |
| **Шаги** | 1. Вызвать `OrderCheckoutService.place_order` с валидными `full_name`, `email`, `address`, `items=[{"product_id": 1, "quantity": 1}]` и `phone="----------"` (10 дефисов).<br>2. Передать `payment_method="card"`, `payment_token="OK4242"`. |
| **Ожидалось / получено** | **Ожидалось:** отказ `INVALID_CUSTOMER_DATA` (в номере 0 цифр).<br>**Получено:** `success=True`, `code="ORDER_CREATED"`, заказ `ORD-2026-1001` создан (регулярное выражение `PHONE_RE` проверяло лишь длину 10–18 допустимых символов без подсчёта цифр). |
| **Severity / Priority** | **Средняя / Высокий** — клиент может оформить заказ без реального номера для связи курьера при доставке. |
| **Статус / ответственный** | `Closed (Verified in Run 02 on 29ace8cb5a225a036b5e0a618e9555a1b7abff7e)` / разработчик Мурзаковский Д.Р. (`@DanMurs`), ветка `fix/bug-01-02-checkout` (`9e267e3`), прогоны [yusupov-run-01.md](../test-results/yusupov-run-01.md), [yusupov-run-02.md](../test-results/yusupov-run-02.md) |
