# -*- coding: utf-8 -*-
"""
Командные интеграционные тесты взаимодействия CartManager и OrderCheckoutService через PCStoreApp.
Покрывают сквозные сценарии TC-E2E-01 и TC-E2E-02 (ФТ-05, ФТ-06, ФТ-07 / UC-05, UC-06, UC-07).
"""

import pytest


@pytest.mark.integration
@pytest.mark.smoke
def test_e2e_checkout_updates_stock_and_clears_cart(store_app, valid_customer):
    """TC-E2E-01: Добавление в корзину -> оформление с промокодом -> списание остатка и очистка корзины."""
    cart_res = store_app.add_to_cart(
        product_id=1,
        quantity=2,
        is_authenticated=False,
        owner_id="e2e_guest_1",
    )
    assert cart_res["success"] is True
    assert store_app.get_cart(is_authenticated=False, owner_id="e2e_guest_1")["header_counter"] == 2

    order_res = store_app.checkout_cart(
        is_authenticated=False,
        owner_id="e2e_guest_1",
        customer=valid_customer,
        payment_method="card",
        promo_code="PCBUILD10",
        payment_token="OK4242",
    )
    assert order_res["success"] is True
    order = order_res["order"]
    assert order["status"] == "Оплачен"
    assert order["total_rub"] == 28782
    assert store_app.checkout_service.catalog[1]["stock"] == 13
    assert store_app.cart_manager.catalog[1]["stock"] == 13
    assert store_app.get_cart(is_authenticated=False, owner_id="e2e_guest_1")["header_counter"] == 0


@pytest.mark.integration
def test_e2e_payment_decline_preserves_cart_then_cod_succeeds(store_app, valid_customer):
    """TC-E2E-02: Отказ оплаты сохраняет корзину и снимает резерв; повторный заказ наличными проходит."""
    cart_res = store_app.add_to_cart(
        product_id=2,
        quantity=1,
        is_authenticated=True,
        owner_id=77,
    )
    assert cart_res["success"] is True

    declined = store_app.checkout_cart(
        is_authenticated=True,
        owner_id=77,
        customer=valid_customer,
        payment_method="card",
        payment_token="NO_FUNDS",
    )
    assert declined["success"] is False
    assert declined["code"] == "PAYMENT_DECLINED"
    assert store_app.checkout_service.catalog[2]["stock"] == 1
    assert store_app.checkout_service.catalog[2]["reserved"] == 0
    assert store_app.get_cart(is_authenticated=True, owner_id=77)["header_counter"] == 1

    retried = store_app.checkout_cart(
        is_authenticated=True,
        owner_id=77,
        customer=valid_customer,
        payment_method="cash_on_delivery",
        payment_token=None,
    )
    assert retried["success"] is True
    assert retried["order"]["status"] == "Новый"
    assert store_app.checkout_service.catalog[2]["stock"] == 0
    assert store_app.get_cart(is_authenticated=True, owner_id=77)["header_counter"] == 0
