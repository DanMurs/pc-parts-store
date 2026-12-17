# -*- coding: utf-8 -*-
"""
Автоматизированные модульные тесты для модуля корзины cart-management (ФТ-05 / UC-05).
Автор автотестов (перекрёстная проверка): Мурзаковский Д.Р. (@DanMurs).
"""

import pytest


@pytest.mark.smoke
def test_cart_add_guest_cookie_smoke(cart_manager):
    """TC-CART-01: Успешное добавление товара гостем с сохранением в cookie."""
    res = cart_manager.add_item(
        product_id=1,
        quantity=2,
        is_authenticated=False,
        session_or_user_id="guest_sid_42",
    )
    summary = cart_manager.get_summary(is_authenticated=False, session_or_user_id="guest_sid_42")
    assert res["success"] is True
    assert res["code"] == "ADDED_TO_CART"
    assert summary["storage"] == "cookie"
    assert summary["header_counter"] == 2
    assert summary["subtotal_rub"] == 31980


def test_cart_add_authenticated_database(cart_manager):
    """TC-CART-02: Добавление товара авторизованным покупателем с сохранением в database."""
    res = cart_manager.add_item(
        product_id=4,
        quantity=2,
        is_authenticated=True,
        session_or_user_id=77,
    )
    summary = cart_manager.get_summary(is_authenticated=True, session_or_user_id=77)
    assert res["success"] is True
    assert res["code"] == "ADDED_TO_CART"
    assert summary["storage"] == "database"
    assert summary["header_counter"] == 2
    assert summary["subtotal_rub"] == 99999  # Намеренная ошибка для демонстрации отказа CI (ПЗ № 8)


@pytest.mark.parametrize(
    "qty,expected_ok,expected_code,expected_counter",
    [
        (-2, False, "INVALID_QUANTITY", 0),   # TC-CART-08a
        (0, False, "INVALID_QUANTITY", 0),    # TC-CART-03a
        (1, True, "ADDED_TO_CART", 1),        # TC-CART-03b
        (2, True, "ADDED_TO_CART", 2),        # TC-CART-03c
        (9, True, "ADDED_TO_CART", 9),        # TC-CART-04a
        (10, True, "ADDED_TO_CART", 10),      # TC-CART-04b
        (11, False, "LIMIT_EXCEEDED", 0),     # TC-CART-04c
    ],
)
def test_cart_quantity_boundaries(cart_manager, qty, expected_ok, expected_code, expected_counter):
    """TC-CART-03a/b/c, TC-CART-04a/b/c, TC-CART-08a: Граничные и недопустимые значения количества [1; 10]."""
    res = cart_manager.add_item(
        product_id=1,
        quantity=qty,
        is_authenticated=False,
        session_or_user_id="guest_bound",
    )
    summary = cart_manager.get_summary(is_authenticated=False, session_or_user_id="guest_bound")
    assert res["success"] is expected_ok
    assert res["code"] == expected_code
    assert summary["header_counter"] == expected_counter


def test_cart_cumulative_limit_exceeded(cart_manager):
    """TC-CART-05 (A2): Накопительное превышение розничного лимита 10 шт. (6 + 5)."""
    first = cart_manager.add_item(
        product_id=1,
        quantity=6,
        is_authenticated=False,
        session_or_user_id="guest_cum",
    )
    second = cart_manager.add_item(
        product_id=1,
        quantity=5,
        is_authenticated=False,
        session_or_user_id="guest_cum",
    )
    summary = cart_manager.get_summary(is_authenticated=False, session_or_user_id="guest_cum")
    assert first["success"] is True
    assert second["success"] is False
    assert second["code"] == "LIMIT_EXCEEDED"
    assert summary["header_counter"] == 6


def test_cart_exceeds_available_stock(cart_manager):
    """TC-CART-07: Запрос количества, превышающего доступный остаток на складе (7 > 6)."""
    res = cart_manager.add_item(
        product_id=4,
        quantity=7,
        is_authenticated=False,
        session_or_user_id="guest_stock",
    )
    summary = cart_manager.get_summary(is_authenticated=False, session_or_user_id="guest_stock")
    assert res["success"] is False
    assert res["code"] == "EXCEEDS_STOCK"
    assert summary["header_counter"] == 0


def test_cart_waitlist_deduplicates_regression_bug03(cart_manager):
    """TC-CART-06 (BUG-03, Issue #1): Повторная подписка на товар с stock=0 не создаёт дублей в waitlist."""
    first = cart_manager.add_item(
        product_id=3,
        quantity=1,
        is_authenticated=True,
        session_or_user_id=77,
        subscribe_if_empty=True,
    )
    second = cart_manager.add_item(
        product_id=3,
        quantity=1,
        is_authenticated=True,
        session_or_user_id=77,
        subscribe_if_empty=True,
    )
    assert first["code"] == "OUT_OF_STOCK"
    assert second["code"] == "OUT_OF_STOCK"
    entries = [w for w in cart_manager.waitlist if w == {"owner": 77, "product_id": 3}]
    assert len(entries) == 1


def test_cart_unknown_product_rejected(cart_manager):
    """TC-CART-08b: Попытка добавить несуществующий товар (ID=999)."""
    res = cart_manager.add_item(
        product_id=999,
        quantity=1,
        is_authenticated=False,
        session_or_user_id="guest_nf",
    )
    assert res["success"] is False
    assert res["code"] == "PRODUCT_NOT_FOUND"
