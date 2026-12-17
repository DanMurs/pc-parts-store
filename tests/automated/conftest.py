# -*- coding: utf-8 -*-
"""Общие фикстуры pytest для автоматизированных тестов pc-parts-store (ПЗ № 8)."""

import pytest
from projects.src.app import PCStoreApp


@pytest.fixture
def store_app() -> PCStoreApp:
    """Создаёт изолированный экземпляр интегрированного приложения с эталонным каталогом."""
    return PCStoreApp()


@pytest.fixture
def cart_manager(store_app: PCStoreApp):
    """Возвращает изолированный экземпляр CartManager."""
    return store_app.cart_manager


@pytest.fixture
def checkout_service(store_app: PCStoreApp):
    """Возвращает изолированный экземпляр OrderCheckoutService."""
    return store_app.checkout_service


@pytest.fixture
def valid_customer() -> dict[str, str]:
    """Эталонные корректные данные покупателя из тестового набора."""
    return {
        "full_name": "Иванов Алексей Петрович",
        "phone": "+7 (999) 123-45-67",
        "email": "ivanov@example.ru",
        "address": "г. Москва, ул. Тимирязевская, д. 49",
    }
