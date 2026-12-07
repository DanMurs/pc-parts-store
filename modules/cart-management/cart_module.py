# -*- coding: utf-8 -*-
"""
Модуль управления корзиной покупателя (cart-management).
Разработчик: Юсупов Айдар Альбертович (@AidarYusupov), группа ДЭ 25-24.
Связь: ФТ-05 -> UC-05 -> SD-01.
"""

from __future__ import annotations

from typing import Any


MAX_ITEM_QUANTITY = 10  # Бизнес-ограничение розничного заказа (ветвь A2 в UC-05 / SD-01)


class CartManager:
    """Управление корзиной неавторизованного (cookie) и авторизованного (БД) пользователя."""

    def __init__(self, catalog: dict[int, dict[str, Any]]):
        self.catalog = catalog
        # Имитация хранилищ согласно шагам 4–5 UC-05
        self.cookie_carts: dict[str, dict[int, int]] = {}
        self.db_carts: dict[int, dict[int, int]] = {}
        self.waitlist: list[dict[str, Any]] = []

    def _get_storage(self, is_authenticated: bool, session_or_user_id: str | int) -> tuple[dict[int, int], str]:
        if is_authenticated:
            uid = int(session_or_user_id)
            if uid not in self.db_carts:
                self.db_carts[uid] = {}
            return self.db_carts[uid], "database"
        sid = str(session_or_user_id)
        if sid not in self.cookie_carts:
            self.cookie_carts[sid] = {}
        return self.cookie_carts[sid], "cookie"

    def get_summary(self, is_authenticated: bool, session_or_user_id: str | int) -> dict[str, Any]:
        """Возвращает текущее состояние корзины и счётчик для шапки сайта."""
        cart, storage_type = self._get_storage(is_authenticated, session_or_user_id)
        lines = []
        total_items = 0
        subtotal_rub = 0
        for pid, qty in cart.items():
            product = self.catalog[pid]
            line_sum = product["price_rub"] * qty
            lines.append(
                {
                    "product_id": pid,
                    "name": product["name"],
                    "quantity": qty,
                    "price_rub": product["price_rub"],
                    "line_sum_rub": line_sum,
                }
            )
            total_items += qty
            subtotal_rub += line_sum

        return {
            "storage": storage_type,
            "header_counter": total_items,
            "subtotal_rub": subtotal_rub,
            "items": lines,
        }

    def add_item(
        self,
        product_id: int,
        quantity: int,
        is_authenticated: bool = False,
        session_or_user_id: str | int = "guest_cookie_1",
        subscribe_if_empty: bool = False,
    ) -> dict[str, Any]:
        """Добавление товара в корзину с проверками остатков (A1) и розничного лимита (A2)."""
        if not isinstance(quantity, int) or isinstance(quantity, bool) or quantity <= 0:
            return {
                "success": False,
                "code": "INVALID_QUANTITY",
                "message": "Количество товара должно быть положительным целым числом (>= 1).",
            }

        product = self.catalog.get(product_id)
        if product is None:
            return {
                "success": False,
                "code": "PRODUCT_NOT_FOUND",
                "message": f"Товар с ID={product_id} не найден в каталоге.",
            }

        # Ветвь A1 (SD-01): остаток на складе равен нулю
        if product["stock"] == 0:
            waitlist_added = False
            msg = "Товар временно отсутствует. Добавьте его в список ожидания."
            if subscribe_if_empty:
                already_exists = any(
                    entry["owner"] == session_or_user_id and entry["product_id"] == product_id
                    for entry in self.waitlist
                )
                if not already_exists:
                    self.waitlist.append({"owner": session_or_user_id, "product_id": product_id})
                    waitlist_added = True
                else:
                    msg = "Товар временно отсутствует. Вы уже подписаны на уведомление в списке ожидания."
            return {
                "success": False,
                "code": "OUT_OF_STOCK",
                "message": msg,
                "waitlist_added": waitlist_added,
                "cart": self.get_summary(is_authenticated, session_or_user_id),
            }

        cart, storage_type = self._get_storage(is_authenticated, session_or_user_id)
        current_qty = cart.get(product_id, 0)
        new_qty = current_qty + quantity

        # Ветвь A2 (SD-01): превышен розничный лимит 10 шт. одной позиции
        if new_qty > MAX_ITEM_QUANTITY:
            return {
                "success": False,
                "code": "LIMIT_EXCEEDED",
                "message": (
                    f"Достигнуто максимальное количество товара в корзине (не более {MAX_ITEM_QUANTITY} шт. на позицию; "
                    f"в корзине уже {current_qty} шт.)."
                ),
                "cart": self.get_summary(is_authenticated, session_or_user_id),
            }

        # Проверка превышения доступного складского остатка
        if new_qty > product["stock"]:
            return {
                "success": False,
                "code": "EXCEEDS_STOCK",
                "message": f"Недостаточно товара на складе: запрошено {new_qty} шт., доступно {product['stock']} шт.",
                "cart": self.get_summary(is_authenticated, session_or_user_id),
            }

        # Основной поток (SD-01 4в)
        cart[product_id] = new_qty
        summary = self.get_summary(is_authenticated, session_or_user_id)
        return {
            "success": True,
            "code": "ADDED_TO_CART",
            "message": f"Товар «{product['name']}» добавлен в корзину ({new_qty} шт.). Сохранено в {storage_type}.",
            "cart": summary,
        }
