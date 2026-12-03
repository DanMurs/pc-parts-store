# -*- coding: utf-8 -*-
"""
Точка входа модуля cart-management (добавление товаров в корзину).
Поддерживает:
  - режим автоматической проверки сценариев: python main.py --check
  - интерактивный консольный ввод данных: python main.py
"""

from __future__ import annotations

import json
import sys

from cart_module import CartManager

sys.stdout.reconfigure(encoding="utf-8")


def build_sample_manager() -> CartManager:
    catalog = {
        1: {"name": "SSD NVMe Samsung 990 PRO 1TB", "price_rub": 12490, "stock": 15},
        2: {"name": "Материнская плата B650M", "price_rub": 16990, "stock": 0},
        3: {"name": "Блок питания 750W Gold", "price_rub": 9890, "stock": 6},
    }
    return CartManager(catalog)


def run_self_checks() -> None:
    mgr = build_sample_manager()
    print("=== [ПЗ № 5] Проверка модуля cart-management (Юсупов А.А.) ===\n")

    # 1. Корректные данные: добавление товара гостем (cookie) и граничный лимит == 10 шт.
    r1 = mgr.add_item(product_id=1, quantity=10, is_authenticated=False, session_or_user_id="guest_sid_42")
    print("[Сценарий 1: Корректные + граничные данные (ровно 10 шт., Гость -> cookie)]")
    print("Результат:", r1["message"])
    print("Счётчик в шапке:", r1["cart"]["header_counter"], "| Итого:", r1["cart"]["subtotal_rub"], "руб.\n")

    # 2. Превышение розничного лимита (10 + 1 = 11 шт. -> A2)
    r2 = mgr.add_item(product_id=1, quantity=1, is_authenticated=False, session_or_user_id="guest_sid_42")
    print("[Сценарий 2: Превышение лимита > 10 шт. (A2)]")
    print("Результат:", r2["message"])
    print("Счётчик не изменился:", r2["cart"]["header_counter"], "\n")

    # 3. Нулевой остаток на складе (stock == 0 -> A1 + список ожидания)
    r3 = mgr.add_item(product_id=2, quantity=1, is_authenticated=True, session_or_user_id=77, subscribe_if_empty=True)
    print("[Сценарий 3: Отсутствие на складе (A1) + подписка в список ожидания]")
    print("Результат:", r3["message"], "| В листе ожидания:", r3["waitlist_added"], "\n")

    # 4. Некорректные данные: количество <= 0 и добавление авторизованным пользователем (БД)
    r4 = mgr.add_item(product_id=3, quantity=-2, is_authenticated=True, session_or_user_id=77)
    print("[Сценарий 4: Некорректное количество (-2)]")
    print("Результат:", r4["message"], "\n")

    r5 = mgr.add_item(product_id=3, quantity=2, is_authenticated=True, session_or_user_id=77)
    print("[Сценарий 5: Успешное добавление авторизованным покупателем (-> database)]")
    print("Результат:", r5["message"])
    print("Счётчик в шапке:", r5["cart"]["header_counter"], "| Итого:", r5["cart"]["subtotal_rub"], "руб.\n")


def run_interactive() -> None:
    mgr = build_sample_manager()
    print("=== Модуль управления корзиной (cart-management) ===")
    for pid, p in mgr.catalog.items():
        print(f"  ID={pid}: {p['name']} — {p['price_rub']} руб. (остаток: {p['stock']} шт.)")

    try:
        role = input("\nВы авторизованы? (y/n): ").strip().lower() == "y"
        owner = int(input("Введите ID пользователя: ")) if role else (input("Введите ID сессии гостя [guest1]: ").strip() or "guest1")
        pid = int(input("Введите ID товара: ").strip())
        qty = int(input("Введите количество: ").strip())
    except ValueError:
        print("Ошибка ввода: числовые поля должны содержать целые числа.")
        return

    res = mgr.add_item(product_id=pid, quantity=qty, is_authenticated=role, session_or_user_id=owner, subscribe_if_empty=True)
    print("\n--- Состояние корзины ---")
    print(json.dumps(res, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    if "--check" in sys.argv:
        run_self_checks()
    else:
        run_interactive()
