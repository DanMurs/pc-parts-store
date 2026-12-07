# -*- coding: utf-8 -*-
"""
Модуль оформления заказа и применения промокодов (order-checkout).
Разработчик: Мурзаковский Даниил Романович (@DanMurs), группа ДЭ 25-24.
Связь: ФТ-06, ФТ-07 -> UC-06, UC-07 -> SD-02.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from datetime import date
from typing import Any


EMAIL_RE = re.compile(r"^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$")
PHONE_RE = re.compile(r"^\+?[0-9\s\-()]{10,18}$")

VALID_PAYMENT_METHODS = ("card", "ewallet", "cash_on_delivery")


@dataclass
class PromoCode:
    code: str
    discount_percent: int
    expires_at: date
    applicable_categories: tuple[str, ...]
    min_order_rub: int = 0
    used_emails: set[str] = field(default_factory=set)


class OrderCheckoutService:
    """Сервис оформления заказа с поддержкой промокодов, резервирования и оплаты."""

    def __init__(self, stock_catalog: dict[int, dict[str, Any]], promo_codes: dict[str, PromoCode]):
        # Каталог с доступным количеством и временным резервом по product_id
        self.catalog: dict[int, dict[str, Any]] = {
            pid: {
                "product_id": pid,
                "name": item["name"],
                "category": item["category"],
                "price_rub": int(item["price_rub"]),
                "stock": int(item["stock"]),
                "reserved": 0,
            }
            for pid, item in stock_catalog.items()
        }
        self.promo_codes = promo_codes
        self.orders: list[dict[str, Any]] = []
        self.shadow_profiles: dict[str, dict[str, str]] = {}
        self._order_seq = 1000

    def validate_promo(self, code: str, items: list[dict[str, Any]], email: str) -> tuple[bool, int, str]:
        """Проверка промокода (UC-07): существование, срок действия, категория, повторное использование."""
        norm = code.strip().upper()
        if not norm:
            return False, 0, "Промокод не задан."

        promo = self.promo_codes.get(norm)
        if promo is None:
            return False, 0, f"Промокод «{norm}» недействителен."

        if date.today() > promo.expires_at:
            return False, 0, f"Срок действия промокода «{norm}» истёк ({promo.expires_at})."

        email_norm = str(email).strip().lower()
        if email_norm in promo.used_emails:
            return False, 0, f"Промокод «{norm}» уже был использован ранее."

        eligible_sum = 0
        for it in items:
            product = self.catalog.get(it["product_id"])
            if product and (
                "all" in promo.applicable_categories or product["category"] in promo.applicable_categories
            ):
                eligible_sum += product["price_rub"] * it["quantity"]

        if eligible_sum == 0:
            return False, 0, f"Промокод «{norm}» не применим к выбранным комплектующим."

        total_raw = sum(
            self.catalog[it["product_id"]]["price_rub"] * it["quantity"]
            for it in items
            if it["product_id"] in self.catalog
        )
        if total_raw < promo.min_order_rub:
            return (
                False,
                0,
                f"Минимальная сумма заказа для промокода «{norm}» — {promo.min_order_rub} руб.",
            )

        discount = int(round(eligible_sum * promo.discount_percent / 100))
        return True, discount, f"Промокод «{norm}» применён: скидка {promo.discount_percent}% (-{discount} руб.)."

    def _validate_customer_data(self, customer: dict[str, Any]) -> list[str]:
        errors: list[str] = []
        full_name = str(customer.get("full_name", "")).strip()
        phone = str(customer.get("phone", "")).strip()
        email = str(customer.get("email", "")).strip()
        address = str(customer.get("address", "")).strip()

        if len(full_name) < 2:
            errors.append("Не заполнено обязательное поле «ФИО» (минимум 2 символа).")
        if not address:
            errors.append("Не заполнено обязательное поле «Адрес доставки».")
        digits = re.sub(r"\D", "", phone)
        if not phone or not PHONE_RE.match(phone) or not (10 <= len(digits) <= 15):
            errors.append("Введите корректный номер телефона (10–18 символов, 10–15 цифр).")
        if not email or not EMAIL_RE.match(email):
            errors.append("Введите корректный email в формате user@domain.ru.")
        return errors

    def _reserve_items(self, items: list[dict[str, Any]]) -> tuple[bool, list[dict[str, Any]], str]:
        """Проверка наличия и постановка временного складского резерва (SD-02 шаг 6)."""
        reserved_now: list[dict[str, Any]] = []
        for it in items:
            pid = it.get("product_id")
            qty = it.get("quantity", 0)
            if not isinstance(qty, int) or isinstance(qty, bool) or qty <= 0:
                return False, [], f"Некорректное количество товара (product_id={pid}): {qty}."
            product = self.catalog.get(pid)
            if product is None:
                return False, [], f"Товар с ID={pid} не найден в каталоге."
            available = product["stock"] - product["reserved"]
            if available < qty:
                return (
                    False,
                    [],
                    f"Один из товаров закончился на складе: «{product['name']}» "
                    f"(запрошено {qty} шт., доступно {available} шт.). Пожалуйста, скорректируйте заказ.",
                )

        # Все позиции доступны — фиксируем временный резерв
        for it in items:
            product = self.catalog[it["product_id"]]
            product["reserved"] += it["quantity"]
            reserved_now.append(
                {
                    "product_id": product["product_id"],
                    "name": product["name"],
                    "quantity": it["quantity"],
                    "price_rub": product["price_rub"],
                    "line_total_rub": product["price_rub"] * it["quantity"],
                }
            )
        return True, reserved_now, "Комплектующие успешно зарезервированы."

    def _release_reserve(self, items: list[dict[str, Any]]) -> None:
        """Снятие временного резерва при отказе платежного шлюза (SD-02 ветвь A2)."""
        for it in items:
            product = self.catalog[it["product_id"]]
            product["reserved"] = max(0, product["reserved"] - it["quantity"])

    def _commit_reserve(self, items: list[dict[str, Any]]) -> None:
        """Окончательное списание зарезервированных остатков после оплаты (SD-02 шаг 13)."""
        for it in items:
            product = self.catalog[it["product_id"]]
            product["reserved"] -= it["quantity"]
            product["stock"] -= it["quantity"]

    def _process_payment(self, method: str, amount_rub: int, payment_token: str | None) -> tuple[bool, str, str | None]:
        """Имитация взаимодействия с внешним шлюзом оплаты (PaymentGateway)."""
        if method == "cash_on_delivery":
            return True, "Оплата при получении выбрана успешно.", None
        token = (payment_token or "").strip().upper()
        if token in ("DECLINE", "NO_FUNDS", "FAIL", ""):
            return (
                False,
                "Ошибка оплаты: платёж отклонён банком (недостаточно средств или отмена). Временный резерв снят.",
                None,
            )
        tx_id = f"TX-{self._order_seq + 1}-{token[:6]}"
        return True, f"Платёж подтверждён банком (транзакция {tx_id}).", tx_id

    def place_order(
        self,
        items: list[dict[str, Any]],
        customer: dict[str, Any],
        payment_method: str,
        promo_code: str | None = None,
        payment_token: str | None = "OK4242",
        is_authenticated: bool = False,
    ) -> dict[str, Any]:
        """Основной метод оформления заказа (UC-06 + [opt] UC-07)."""
        if not items:
            return {"success": False, "code": "EMPTY_CART", "message": "Корзина пуста. Невозможно оформить заказ."}

        if payment_method not in VALID_PAYMENT_METHODS:
            return {
                "success": False,
                "code": "INVALID_PAYMENT_METHOD",
                "message": f"Недопустимый способ оплаты «{payment_method}». Доступно: {', '.join(VALID_PAYMENT_METHODS)}.",
            }

        # Проверка контактных данных доставки (UC-06 A2/A3)
        contact_errors = self._validate_customer_data(customer)
        if contact_errors:
            return {"success": False, "code": "INVALID_CUSTOMER_DATA", "errors": contact_errors, "message": " ".join(contact_errors)}

        # Проверка остатков и временное резервирование (SD-02 A1)
        ok_res, reserved_lines, res_msg = self._reserve_items(items)
        if not ok_res:
            return {"success": False, "code": "OUT_OF_STOCK", "message": res_msg}

        subtotal_rub = sum(line["line_total_rub"] for line in reserved_lines)
        discount_rub = 0
        promo_note = "Промокод не применялся."

        if promo_code and promo_code.strip():
            ok_p, disc, p_msg = self.validate_promo(promo_code, items, str(customer["email"]))
            promo_note = p_msg
            if ok_p:
                discount_rub = min(disc, subtotal_rub)

        total_rub = max(0, subtotal_rub - discount_rub)

        # Проведение платежа через внешний шлюз (SD-02 шаги 8–12 / A2)
        paid_ok, pay_msg, tx_id = self._process_payment(payment_method, total_rub, payment_token)
        if not paid_ok:
            self._release_reserve(items)
            return {
                "success": False,
                "code": "PAYMENT_DECLINED",
                "message": pay_msg,
                "reserve_released": True,
                "subtotal_rub": subtotal_rub,
                "discount_rub": discount_rub,
                "total_rub": total_rub,
            }

        # Успешное списание остатков и создание заказа (SD-02 шаги 13–16)
        self._commit_reserve(items)
        self._order_seq += 1
        order_id = self._order_seq
        order_number = f"ORD-2026-{order_id}"
        tracking_number = f"TRK-{order_id * 17}"
        status = "Новый" if payment_method == "cash_on_delivery" else "Оплачен"

        if promo_code and discount_rub > 0:
            self.promo_codes[promo_code.strip().upper()].used_emails.add(str(customer["email"]).strip().lower())

        offer_registration = False
        if not is_authenticated:
            email_key = str(customer["email"]).strip().lower()
            self.shadow_profiles[email_key] = {
                "full_name": customer["full_name"].strip(),
                "phone": customer["phone"].strip(),
                "email": email_key,
            }
            offer_registration = True

        order_record = {
            "order_id": order_id,
            "order_number": order_number,
            "tracking_number": tracking_number,
            "status": status,
            "payment_method": payment_method,
            "transaction_id": tx_id,
            "customer": {
                "full_name": customer["full_name"].strip(),
                "phone": customer["phone"].strip(),
                "email": customer["email"].strip(),
                "address": customer["address"].strip(),
                "is_authenticated": is_authenticated,
            },
            "items": reserved_lines,
            "subtotal_rub": subtotal_rub,
            "discount_rub": discount_rub,
            "total_rub": total_rub,
            "promo_note": promo_note,
            "email_receipt_sent": True,
            "offer_registration": offer_registration,
        }
        self.orders.append(order_record)
        return {
            "success": True,
            "code": "ORDER_CREATED",
            "message": f"Заказ {order_number} успешно оформлен (статус: {status}). Чек отправлен на {customer['email']}.",
            "order": order_record,
        }
