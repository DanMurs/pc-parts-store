# BUG-03. Дублирование записей в `waitlist` при повторной подписке на отсутствующий товар

| Поле | Значение |
| :--- | :--- |
| **ID / заголовок** | `BUG-03`. Дублирование записей в `waitlist` при повторной подписке на отсутствующий товар |
| **GitHub Issue** | [Issue #1](https://github.com/DanMurs/pc-parts-store/issues/1) |
| **Версия / окружение** | Коммит [`da1e46df3da42ae9b397f210134501f1497d52b8`](../../../projects/src/app.py), `Windows-11-10.0.26300-SP0`, Python `3.14.5`, прогон `Run 01` |
| **Связанный тест** | `TC-CART-06`; `ФТ-05`, `UC-05` (поток `A1` — остаток равен нулю) |
| **Шаги** | 1. Дважды вызвать `CartManager.add_item(product_id=3, quantity=1, is_authenticated=True, session_or_user_id=77, subscribe_if_empty=True)` при `stock=0`.<br>2. Подсчитать записи для `(owner=77, product_id=3)` в `waitlist`. |
| **Ожидалось / получено** | **Ожидалось:** ровно 1 запись подписки (без дублирования).<br>**Получено:** в `waitlist` добавлено 2 одинаковые записи `{"owner": 77, "product_id": 3}`. |
| **Severity / Priority** | **Низкая / Средний** — лишнее дублирование в списке рассылки уведомлений о поступлении. |
| **Статус / ответственный** | `Closed (Verified in Run 02 on 29ace8cb5a225a036b5e0a618e9555a1b7abff7e)` / разработчик Юсупов А.А. (`@AidarYusupov`), ветка `fix/bug-03-cart` (`cd98338`), прогоны [murzakovskiy-run-01.md](../test-results/murzakovskiy-run-01.md), [murzakovskiy-run-02.md](../test-results/murzakovskiy-run-02.md) |
