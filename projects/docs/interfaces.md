# Интерфейсы и совместимость интегрированных модулей (`PCStoreApp`)

Документ фиксирует согласованные интерфейсы взаимодействия между индивидуальными модулями ПЗ № 5 и общим контроллером [`projects/src/app.py`](../src/app.py) (`PCStoreApp`), подготовленными в рамках ПЗ № 6.

## 1. Подключаемые компоненты
- **`CartManager`** ([`modules/cart-management/cart_module.py`](../../modules/cart-management/cart_module.py)): управление корзиной (`cookie` для гостя, `database` для авторизованного покупателя), контроль лимита `10` шт. и листа ожидания (`waitlist`).
- **`OrderCheckoutService`, `PromoCode`** ([`modules/order-checkout/checkout_module.py`](../../modules/order-checkout/checkout_module.py)): валидация контактов, расчёт промокодов, временный складской резерв, имитация оплаты и списание остатков.

## 2. Таблица согласования интерфейсов и адаптации
| Проблема несовместимости | Модуль A (`CartManager`) | Модуль B (`OrderCheckoutService`) | Решение в `PCStoreApp` |
| :--- | :--- | :--- | :--- |
| Разные копии словаря `catalog` | Читает `catalog[pid]["stock"]` | Уменьшает `stock` и держит `reserved` | Метод `_sync_cart_stock()` синхронизирует `stock - reserved` перед показом каталога, добавлением в корзину и после заказа |
| Формат списка позиций заказа | Возвращает `get_summary()["items"]` с дополнительными полями | Ожидает `[{"product_id": int, "quantity": int}]` | `checkout_cart()` извлекает только `product_id` и `quantity` |
| Очистка корзины после покупки | Хранит `cookie_carts[str]` / `db_carts[int]` | Не имеет доступа к хранилищу корзины | При `res["success"] is True` `checkout_cart()` очищает корзину пользователя и обновляет остатки |
| Поиск позиции и сводка заказов | Отсутствовал безопасный поиск по `ID` в контроллере | Списки `orders` и `shadow_profiles` внутри сервиса | Добавлены `find_product(product_id)` (Юсупов А.А.) и `get_orders_summary()` (Мурзаковский Д.Р.) |
