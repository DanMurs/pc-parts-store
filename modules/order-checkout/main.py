# -*- coding: utf-8 -*-
"""
Точка входа модуля order-checkout (оформление заказа и промокоды).
Поддерживает:
  - режим автоматической проверки сценариев: python main.py --check
  - интерактивный консольный ввод данных: python main.py
"""

from __future__ import annotations

import json
import sys
from datetime import date, timedelta

from checkout_module import OrderCheckoutService, PromoCode

sys.stdout.reconfigure(encoding="utf-8")


def build_sample_service() -> OrderCheckoutService:
    catalog = {
        1: {"name": "Процессор AMD Ryzen 5 7500F", "category": "CPU", "price_rub": 15990, "stock": 5},
        2: {"name": "Видеокарта RTX 4070 Super 12GB", "category": "GPU", "price_rub": 64990, "stock": 1},
        3: {"name": "ОЗУ DDR5 32GB (2x16) 6000MHz", "category": "RAM", "price_rub": 11500, "stock": 0},
    }
    today = date.today()
    promos = {
        "PCBUILD10": PromoCode("PCBUILD10", 10, today + timedelta(days=30), ("all",), min_order_rub=10000),
        "OLDCODE": PromoCode("OLDCODE", 15, today - timedelta(days=1), ("all",), min_order_rub=0),
    }
    return OrderCheckoutService(catalog, promos)


def run_self_checks() -> None:
    svc = build_sample_service()
    print("=== [ПЗ № 5] Проверка модуля order-checkout (Мурзаковский Д.Р.) ===\n")

    # 1. Корректные данные: заказ гостя с действующим промокодом (тест opt UC-07 + теневой профиль A7)
    res1 = svc.place_order(
        items=[{"product_id": 1, "quantity": 2}],
        customer={
            "full_name": "Иванов Алексей Петрович",
            "phone": "+7 (999) 123-45-67",
            "email": "ivanov@example.ru",
            "address": "г. Москва, ул. Тимирязевская, д. 49",
        },
        payment_method="card",
        promo_code="PCBUILD10",
        payment_token="OK9001",
        is_authenticated=False,
    )
    print("[Сценарий 1: Корректный заказ + промокод + теневой профиль гостя]")
    print("Результат:", res1["message"])
    print("Сумма:", res1["order"]["subtotal_rub"], "Скидка:", res1["order"]["discount_rub"], "Итого:", res1["order"]["total_rub"])
    print("Остаток CPU после списания:", svc.catalog[1]["stock"], "| Резерв:", svc.catalog[1]["reserved"])
    print("Предложить регистрацию (теневой профиль):", res1["order"]["offer_registration"], "\n")

    # 2. Граничное значение: покупка последней единицы на складе (stock == 1, qty == 1) + отказ банка (ветвь A2)
    res2 = svc.place_order(
        items=[{"product_id": 2, "quantity": 1}],
        customer={
            "full_name": "Петрова Мария Сергеевна",
            "phone": "+79990001122",
            "email": "petrova@example.ru",
            "address": "г. Москва, Дмитровское ш., д. 12",
        },
        payment_method="card",
        payment_token="NO_FUNDS",
        is_authenticated=True,
    )
    print("[Сценарий 2: Граничный остаток (1 шт.) + отказ банка (A2)]")
    print("Результат:", res2["message"])
    print("Остаток GPU не уменьшен:", svc.catalog[2]["stock"], "| Временный резерв снят:", svc.catalog[2]["reserved"], "\n")

    # 3. Некорректные данные: нулевой остаток на складе (ветвь A1) и невалидный email
    res3 = svc.place_order(
        items=[{"product_id": 3, "quantity": 1}],
        customer={
            "full_name": "Сидоров Д.А.",
            "phone": "+79995554433",
            "email": "sidorov@example.ru",
            "address": "г. Москва, Лиственничная аллея, д. 2",
        },
        payment_method="ewallet",
    )
    print("[Сценарий 3: Товар отсутствует на складе (A1)]")
    print("Результат:", res3["message"], "\n")

    res4 = svc.place_order(
        items=[{"product_id": 2, "quantity": 1}],
        customer={"full_name": "А", "phone": "123", "email": "bad_mail", "address": ""},
        payment_method="card",
    )
    print("[Сценарий 4: Некорректные контактные данные (A2/A3)]")
    print("Результат:", res4["message"], "\n")


def run_interactive() -> None:
    svc = build_sample_service()
    print("=== Модуль оформления заказа (order-checkout) ===")
    print("Доступные товары в каталоге:")
    for pid, p in svc.catalog.items():
        print(f"  ID={pid}: {p['name']} — {p['price_rub']} руб. (остаток: {p['stock']} шт.)")

    try:
        pid = int(input("\nВведите ID товара: ").strip())
        qty = int(input("Введите количество: ").strip())
        full_name = input("Введите ФИО: ")
        phone = input("Введите телефон (+7...): ")
        email = input("Введите email: ")
        address = input("Введите адрес доставки: ")
        method = input("Способ оплаты (card / ewallet / cash_on_delivery): ").strip() or "card"
        promo = input("Промокод (нажмите Enter, чтобы пропустить): ")
        token = "OK1001"
        if method in ("card", "ewallet"):
            token = input("Токен оплаты шлюза (OK1001 для успеха, NO_FUNDS для имитации отказа): ").strip() or "OK1001"
    except ValueError:
        print("Ошибка ввода: ID и количество должны быть целыми числами.")
        return

    res = svc.place_order(
        items=[{"product_id": pid, "quantity": qty}],
        customer={"full_name": full_name, "phone": phone, "email": email, "address": address},
        payment_method=method,
        promo_code=promo,
        payment_token=token,
        is_authenticated=False,
    )
    print("\n--- Результат оформления заказа ---")
    print(json.dumps(res, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    if "--check" in sys.argv:
        run_self_checks()
    else:
        run_interactive()
