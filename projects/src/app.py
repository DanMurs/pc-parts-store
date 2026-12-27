# -*- coding: utf-8 -*-
"""
Общий управляющий компонент приложения «Интернет-магазин комплектующих для ПК» (pc-parts-store).
Объединяет изолированные модули ПЗ № 5:
  - modules/cart-management/cart_module.py (CartManager)
  - modules/order-checkout/checkout_module.py (OrderCheckoutService, PromoCode)
"""

from __future__ import annotations

import importlib.util
import json
import sys
from datetime import date, timedelta
from pathlib import Path
from typing import Any

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

REPO_ROOT = Path(__file__).resolve().parents[2]
DEFAULT_DATA_PATH = REPO_ROOT / "tests" / "manual" / "test-data" / "test_catalog.json"


def _load_module_from_path(module_alias: str, file_path: Path):
    spec = importlib.util.spec_from_file_location(module_alias, str(file_path))
    if spec is None or spec.loader is None:
        raise ImportError(f"Не удалось загрузить модуль по пути: {file_path}")
    mod = importlib.util.module_from_spec(spec)
    sys.modules[module_alias] = mod
    spec.loader.exec_module(mod)
    return mod


_cart_mod = _load_module_from_path(
    "pc_store_cart_module",
    REPO_ROOT / "modules" / "cart-management" / "cart_module.py",
)
_checkout_mod = _load_module_from_path(
    "pc_store_checkout_module",
    REPO_ROOT / "modules" / "order-checkout" / "checkout_module.py",
)

CartManager = _cart_mod.CartManager
OrderCheckoutService = _checkout_mod.OrderCheckoutService
PromoCode = _checkout_mod.PromoCode


class PCStoreApp:
    """Управляющий контроллер интегрированного приложения интернет-магазина."""

    def __init__(self, data_path: Path | str | None = None):
        self.data_path = Path(data_path) if data_path else DEFAULT_DATA_PATH
        self.cart_manager: CartManager
        self.checkout_service: OrderCheckoutService
        self.reset_state()

    def reset_state(self) -> None:
        """Сбрасывает каталог, корзины, заказы и список ожидания к эталонным тестовым данным."""
        with open(self.data_path, encoding="utf-8") as f:
            raw = json.load(f)

        catalog_for_checkout: dict[int, dict[str, Any]] = {}
        catalog_for_cart: dict[int, dict[str, Any]] = {}
        for item in raw["catalog"]:
            pid = int(item["product_id"])
            catalog_for_checkout[pid] = {
                "name": item["name"],
                "category": item["category"],
                "price_rub": int(item["price_rub"]),
                "stock": int(item["stock"]),
            }
            catalog_for_cart[pid] = {
                "name": item["name"],
                "category": item["category"],
                "price_rub": int(item["price_rub"]),
                "stock": int(item["stock"]),
            }

        today = date.today()
        promos: dict[str, PromoCode] = {}
        for p in raw["promo_codes"]:
            exp = today + timedelta(days=int(p["expires_offset_days"]))
            promos[p["code"]] = PromoCode(
                code=p["code"],
                discount_percent=int(p["discount_percent"]),
                expires_at=exp,
                applicable_categories=tuple(p["applicable_categories"]),
                min_order_rub=int(p.get("min_order_rub", 0)),
            )

        self.cart_manager = CartManager(catalog_for_cart)
        self.checkout_service = OrderCheckoutService(catalog_for_checkout, promos)

    def _sync_cart_stock(self) -> None:
        """Синхронизирует актуальные остатки из сервиса заказов в каталог корзины."""
        for pid, item in self.checkout_service.catalog.items():
            if pid in self.cart_manager.catalog:
                self.cart_manager.catalog[pid]["stock"] = item["stock"] - item["reserved"]

    def list_catalog(self) -> list[dict[str, Any]]:
        """Возвращает текущий перечень товаров с остатками и резервом."""
        self._sync_cart_stock()
        return [
            {
                "product_id": pid,
                "name": item["name"],
                "category": item["category"],
                "price_rub": item["price_rub"],
                "stock": item["stock"],
                "reserved": item["reserved"],
            }
            for pid, item in sorted(self.checkout_service.catalog.items())
        ]

    def find_product(self, product_id: int) -> dict[str, Any] | None:
        """Безопасный поиск товара по ID; возвращает None, если товар не найден."""
        for row in self.list_catalog():
            if row["product_id"] == product_id:
                return row
        return None

    def add_to_cart(
        self,
        product_id: int,
        quantity: int,
        is_authenticated: bool = False,
        owner_id: str | int = "guest_sid_42",
        subscribe_if_empty: bool = False,
    ) -> dict[str, Any]:
        """Добавление товара в корзину через модуль cart-management."""
        self._sync_cart_stock()
        return self.cart_manager.add_item(
            product_id=product_id,
            quantity=quantity,
            is_authenticated=is_authenticated,
            session_or_user_id=owner_id,
            subscribe_if_empty=subscribe_if_empty,
        )

    def get_cart(self, is_authenticated: bool = False, owner_id: str | int = "guest_sid_42") -> dict[str, Any]:
        """Возвращает текущее состояние корзины пользователя."""
        return self.cart_manager.get_summary(is_authenticated=is_authenticated, session_or_user_id=owner_id)

    def checkout_cart(
        self,
        is_authenticated: bool,
        owner_id: str | int,
        customer: dict[str, Any],
        payment_method: str,
        promo_code: str | None = None,
        payment_token: str | None = "OK4242",
    ) -> dict[str, Any]:
        """Оформление заказа из текущей корзины через модуль order-checkout."""
        cart_summary = self.get_cart(is_authenticated=is_authenticated, owner_id=owner_id)
        items = [
            {"product_id": it["product_id"], "quantity": it["quantity"]}
            for it in cart_summary["items"]
        ]
        res = self.checkout_service.place_order(
            items=items,
            customer=customer,
            payment_method=payment_method,
            promo_code=promo_code,
            payment_token=payment_token,
            is_authenticated=is_authenticated,
        )
        if res.get("success"):
            if is_authenticated:
                self.cart_manager.db_carts[int(owner_id)] = {}
            else:
                self.cart_manager.cookie_carts[str(owner_id)] = {}
            self._sync_cart_stock()
        return res

    def get_orders_summary(self) -> dict[str, Any]:
        """Возвращает сводку оформленных заказов и созданных теневых профилей."""
        return {
            "orders_count": len(self.checkout_service.orders),
            "shadow_profiles_count": len(self.checkout_service.shadow_profiles),
            "orders": list(self.checkout_service.orders),
        }


def run_demo_summary(app: PCStoreApp) -> None:
    """Краткая демонстрация запуска объединённого приложения."""
    print("=== Объединённое приложение pc-parts-store (PCStoreApp) ===")
    print("Каталог товаров (из test_catalog.json):")
    for row in app.list_catalog():
        print(f"  ID={row['product_id']}: {row['name']} [{row['category']}] — {row['price_rub']} руб. (остаток: {row['stock']})")
    r_cart = app.add_to_cart(product_id=1, quantity=2, is_authenticated=False, owner_id="demo_guest")
    print("\n1) Добавление в корзину:", r_cart["message"])
    r_order = app.checkout_cart(
        is_authenticated=False,
        owner_id="demo_guest",
        customer={
            "full_name": "Иванов Алексей Петрович",
            "phone": "+7 (999) 123-45-67",
            "email": "ivanov@example.ru",
            "address": "г. Москва, ул. Тимирязевская, д. 49",
        },
        payment_method="card",
        promo_code="PCBUILD10",
        payment_token="OK9001",
    )
    print("2) Оформление заказа:", r_order["message"])
    print("3) Счётчик корзины после заказа:", app.get_cart(False, "demo_guest")["header_counter"])
    app.reset_state()


def run_cli() -> None:
    """Интерактивный консольный интерфейс для ручного тестирования приложения."""
    app = PCStoreApp()
    is_auth = False
    owner_id: str | int = "guest_sid_42"

    print("=== Интернет-магазин ПК: каталог, корзина и заказы (PCStoreApp CLI) ===")
    while True:
        role_label = f"Покупатель ID={owner_id}" if is_auth else f"Гость ({owner_id})"
        print(f"\nТекущая сессия: {role_label}")
        print("1. Показать каталог и остатки")
        print("2. Сменить пользователя (Гость / Покупатель)")
        print("3. Добавить товар в корзину")
        print("4. Показать корзину")
        print("5. Оформить заказ из корзины")
        print("6. Проверить созданные заказы и waitlist")
        print("0. Сбросить тестовое состояние (Reset)")
        print("q. Выход")

        choice = input("Выберите действие: ").strip().lower()
        if choice == "q":
            break
        if choice == "0":
            app.reset_state()
            print("Состояние сброшено к исходным тестовым данным.")
        elif choice == "1":
            for item in app.list_catalog():
                print(
                    f"  ID={item['product_id']}: {item['name']} ({item['category']}) — "
                    f"{item['price_rub']} руб. | остаток={item['stock']}, резерв={item['reserved']}"
                )
        elif choice == "2":
            ans = input("Авторизоваться как покупатель? (y/n): ").strip().lower()
            if ans == "y":
                try:
                    owner_id = int(input("Введите ID покупателя [77]: ").strip() or "77")
                    is_auth = True
                except ValueError:
                    print("Некорректный ID.")
            else:
                owner_id = input("Введите ID cookie-сессии [guest_sid_42]: ").strip() or "guest_sid_42"
                is_auth = False
        elif choice == "3":
            try:
                pid = int(input("Введите ID товара: ").strip())
                qty = int(input("Введите количество: ").strip())
            except ValueError:
                print("ID и количество должны быть целыми числами.")
                continue
            sub = input("Подписаться в waitlist при нулевом остатке? (y/n): ").strip().lower() == "y"
            res = app.add_to_cart(pid, qty, is_auth, owner_id, subscribe_if_empty=sub)
            print(json.dumps(res, ensure_ascii=False, indent=2))
        elif choice == "4":
            print(json.dumps(app.get_cart(is_auth, owner_id), ensure_ascii=False, indent=2))
        elif choice == "5":
            customer = {
                "full_name": input("ФИО: "),
                "phone": input("Телефон: "),
                "email": input("Email: "),
                "address": input("Адрес доставки: "),
            }
            method = input("Способ оплаты (card / ewallet / cash_on_delivery): ").strip()
            promo = input("Промокод (Enter если нет): ").strip() or None
            token = "OK4242"
            if method in ("card", "ewallet"):
                token = input("Токен оплаты [OK4242 / NO_FUNDS]: ").strip() or "OK4242"
            res = app.checkout_cart(is_auth, owner_id, customer, method, promo, token)
            print(json.dumps(res, ensure_ascii=False, indent=2))
        elif choice == "6":
            print("Заказы:", json.dumps(app.checkout_service.orders, ensure_ascii=False, indent=2))
            print("Waitlist:", json.dumps(app.cart_manager.waitlist, ensure_ascii=False, indent=2))
        else:
            print("Неизвестная команда.")


if __name__ == "__main__":
    if "--demo" in sys.argv:
        run_demo_summary(PCStoreApp())
    else:
        run_cli()
