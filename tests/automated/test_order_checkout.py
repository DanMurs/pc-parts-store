# -*- coding: utf-8 -*-
"""
Автоматизированные модульные тесты для модуля оформления заказа order-checkout (ФТ-06, ФТ-07 / UC-06, UC-07).
Автор автотестов (перекрёстная проверка): Юсупов А.А. (@AidarYusupov).
"""

import pytest


@pytest.mark.smoke
def test_order_checkout_with_promo_smoke(checkout_service, valid_customer):
    """TC-ORD-01: Успешный гостевой заказ с промокодом PCBUILD10 и предложением регистрации."""
    res = checkout_service.place_order(
        items=[{"product_id": 1, "quantity": 2}],
        customer=valid_customer,
        payment_method="card",
        promo_code="PCBUILD10",
        payment_token="OK4242",
        is_authenticated=False,
    )
    assert res["success"] is True
    assert res["code"] == "ORDER_CREATED"
    order = res["order"]
    assert order["status"] == "Оплачен"
    assert order["discount_rub"] == 3198
    assert order["total_rub"] == 28782
    assert order["offer_registration"] is True
    assert checkout_service.catalog[1]["stock"] == 13


@pytest.mark.parametrize(
    "full_name,expected_ok,expected_code",
    [
        ("", False, "INVALID_CUSTOMER_DATA"),   # TC-ORD-02a
        ("А", False, "INVALID_CUSTOMER_DATA"),  # TC-ORD-02b
        ("Ян", True, "ORDER_CREATED"),          # TC-ORD-02c
    ],
)
def test_order_fullname_boundaries(checkout_service, valid_customer, full_name, expected_ok, expected_code):
    """TC-ORD-02a/b/c: Граничные значения длины ФИО (0, 1 и 2 символа)."""
    customer = dict(valid_customer, full_name=full_name)
    res = checkout_service.place_order(
        items=[{"product_id": 1, "quantity": 1}],
        customer=customer,
        payment_method="card",
        payment_token="OK4242",
        is_authenticated=False,
    )
    assert res["success"] is expected_ok
    assert res["code"] == expected_code


@pytest.mark.parametrize("phone", ["123", "----------"])
def test_order_phone_rejects_invalid_and_non_digits_bug01(checkout_service, valid_customer, phone):
    """TC-ORD-03a/b (BUG-01, Issue #2): Отклонение короткого номера и строки из 10 дефисов без цифр."""
    customer = dict(valid_customer, phone=phone)
    res = checkout_service.place_order(
        items=[{"product_id": 1, "quantity": 1}],
        customer=customer,
        payment_method="card",
        payment_token="OK4242",
        is_authenticated=False,
    )
    assert res["success"] is False
    assert res["code"] == "INVALID_CUSTOMER_DATA"


def test_order_payment_decline_releases_reserve(checkout_service, valid_customer):
    """TC-ORD-05 (A2): При отказе платёжного шлюза временный резерв последнего GPU снимается."""
    res = checkout_service.place_order(
        items=[{"product_id": 2, "quantity": 1}],
        customer=valid_customer,
        payment_method="card",
        payment_token="NO_FUNDS",
        is_authenticated=False,
    )
    assert res["success"] is False
    assert res["code"] == "PAYMENT_DECLINED"
    assert res["reserve_released"] is True
    assert checkout_service.catalog[2]["stock"] == 1
    assert checkout_service.catalog[2]["reserved"] == 0


@pytest.mark.parametrize(
    "product_id,promo_code",
    [
        (4, "PCBUILD10"),  # TC-ORD-06a: сумма 9890 < 10000
        (1, "OLDCODE"),    # TC-ORD-06b: истёк срок действия
        (1, "GPU5"),       # TC-ORD-06c: категория CPU не подходит для GPU5
    ],
)
def test_order_promo_rejection_reasons(checkout_service, valid_customer, product_id, promo_code):
    """TC-ORD-06a/b/c: Отклонение промокода по порогу суммы, сроку действия и категории."""
    res = checkout_service.place_order(
        items=[{"product_id": product_id, "quantity": 1}],
        customer=valid_customer,
        payment_method="card",
        promo_code=promo_code,
        payment_token="OK4242",
        is_authenticated=False,
    )
    assert res["success"] is True
    order = res["order"]
    assert order["discount_rub"] == 0
    assert order["promo_note"]


def test_order_promo_reuse_with_whitespace_email_bug02(checkout_service, valid_customer):
    """TC-ORD-07 (BUG-02, Issue #3): Одноразовый промокод нельзя применить повторно через email с пробелами."""
    first = checkout_service.place_order(
        items=[{"product_id": 1, "quantity": 2}],
        customer=valid_customer,
        payment_method="card",
        promo_code="PCBUILD10",
        payment_token="OK4242",
        is_authenticated=False,
    )
    spaced_customer = dict(valid_customer, email=" ivanov@example.ru ")
    second = checkout_service.place_order(
        items=[{"product_id": 1, "quantity": 2}],
        customer=spaced_customer,
        payment_method="card",
        promo_code="PCBUILD10",
        payment_token="OK4242",
        is_authenticated=False,
    )
    assert first["order"]["discount_rub"] == 3198
    assert second["order"]["discount_rub"] == 0


@pytest.mark.parametrize(
    "payment_method,expected_ok,expected_code",
    [
        ("cash_on_delivery", True, "ORDER_CREATED"),     # TC-ORD-08a
        ("crypto", False, "INVALID_PAYMENT_METHOD"),     # TC-ORD-08b
    ],
)
def test_order_payment_methods(checkout_service, valid_customer, payment_method, expected_ok, expected_code):
    """TC-ORD-08a/b: Проверка допустимого (cash_on_delivery) и недопустимого способа оплаты."""
    res = checkout_service.place_order(
        items=[{"product_id": 4, "quantity": 1}],
        customer=valid_customer,
        payment_method=payment_method,
        payment_token=None,
        is_authenticated=True,
    )
    assert res["success"] is expected_ok
    assert res["code"] == expected_code
