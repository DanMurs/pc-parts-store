# Отчёт по практическому заданию № 8: «Автоматизированное тестирование и непрерывная интеграция (CI)»

**Дисциплина:** Программная инженерия  
**Проект:** Интернет-магазин комплектующих для ПК (`pc-parts-store`)  
**Группа:** ДЭ 25-24  
**Команда:** Мурзаковский Даниил Романович (`@DanMurs`), Юсупов Айдар Альбертович (`@AidarYusupov`)  
**Преподаватель:** Храмов Д.Э.  
**Word-версия отчёта:** [pz-08-report.docx](../doc/pz-08-report.docx)  
**Исходное задание:** [ПЗ № 8 (MD)](../../source-material/md/pz-08.md) | [ПИ_ПЗ8_Автоматизированное_тестирование_и_непрерывная_интеграция.docx](../../source-material/docx/ПИ_ПЗ8_Автоматизированное_тестирование_и_непрерывная_интеграция.docx)

---

## 1. Базовая версия, окружение и структура тестов

- **Базовый коммит `main` на старте ПЗ № 8:** `191124663d365cee7d91eded0c8b78d739e4ded6` (`1911246`).
- **Локальное окружение:** `Windows-11`, `Python 3.14.5`, `pytest 9.2.0` (зафиксировано в [`requirements-dev.txt`](../../requirements-dev.txt) поверх [`requirements.txt`](../../requirements.txt)).
- **Конфигурация [`pytest.ini`](../../pytest.ini):** `testpaths = tests/automated`, `addopts = --strict-markers`, маркеры `smoke` и `integration`.
- **Структура [`tests/automated/`](../../tests/automated/conftest.py):**
  - [`conftest.py`](../../tests/automated/conftest.py) — изолированные фикстуры `store_app`, `cart_manager`, `checkout_service`, `valid_customer`;
  - [`test_cart_management.py`](../../tests/automated/test_cart_management.py) (автор Мурзаковский Д.Р.) — 12 параметризованных/модульных проверок `cart-management`;
  - [`test_order_checkout.py`](../../tests/automated/test_order_checkout.py) (автор Юсупов А.А.) — 14 проверок `order-checkout`;
  - [`test_store_integration.py`](../../tests/automated/test_store_integration.py) (совместно) — 2 интеграционных теста `PCStoreApp`.

---

## 2. Связь ручных тест-кейсов ПЗ № 7 и автотестов

| Ручной TC / ФТ | Условие проверки | Автоматизированный тест (`tests/automated/`) | Маркеры |
| :--- | :--- | :--- | :--- |
| `TC-CART-01` / `ФТ-05` | Гость в `cookie`, 2 шт. CPU | `test_cart_add_guest_cookie_smoke` | `smoke` |
| `TC-CART-02` / `ФТ-05` | Покупатель в `database`, 2 шт. БП | `test_cart_add_authenticated_database` | — |
| `TC-CART-03a/b/c`, `04a/b/c`, `08a` | Границы `[-2, 0, 1, 2, 9, 10, 11]` | `test_cart_quantity_boundaries` | `parametrize` |
| `TC-CART-05`, `TC-CART-07` | Лимит `6 + 5` и нехватка `7 > 6` | `test_cart_cumulative_limit_exceeded`, `test_cart_exceeds_available_stock` | — |
| `TC-CART-06` (`BUG-03`) | Дедупликация `waitlist` при `stock=0` | `test_cart_waitlist_deduplicates_regression_bug03` | — |
| `TC-CART-08b` | Несуществующий `product_id=999` | `test_cart_unknown_product_rejected` | — |
| `TC-ORD-01` / `ФТ-06`, `ФТ-07` | Заказ с `PCBUILD10` и «теневым» профилем | `test_order_checkout_with_promo_smoke` | `smoke` |
| `TC-ORD-02a/b/c` / `ФТ-06` | Границы длины ФИО (`""`, `"А"`, `"Ян"`) | `test_order_fullname_boundaries` | `parametrize` |
| `TC-ORD-03a/b` (`BUG-01`) | Отклонение `"123"` и `"----------"` | `test_order_phone_rejects_invalid_and_non_digits_bug01` | `parametrize` |
| `TC-ORD-05` / `ФТ-06` | Отказ `NO_FUNDS` со снятием резерва | `test_order_payment_decline_releases_reserve` | — |
| `TC-ORD-06a/b/c`, `07` (`BUG-02`) | Ограничения и повтор промокода с пробелами | `test_order_promo_rejection_reasons`, `test_order_promo_reuse_with_whitespace_email_bug02` | `parametrize` |
| `TC-ORD-08a/b` / `ФТ-06` | Способы оплаты `cash_on_delivery` / `"crypto"` | `test_order_payment_methods` | `parametrize` |
| `TC-E2E-01`, `TC-E2E-02` | Сквозные сценарии `PCStoreApp` | `test_e2e_checkout_updates_stock_and_clears_cart`, `test_e2e_payment_decline_preserves_cart_then_cod_succeeds` | `integration` (`TC-E2E-01` также `smoke`) |

---

## 3. Конфигурация GitHub Actions и защита ветки `main`

Реализованы три режима непрерывной интеграции (`actions/checkout@v4`, `actions/setup-python@v5`, Python `3.12`):
1. [`.github/workflows/features.yml`](../../.github/workflows/features.yml) (`Feature tests`): событие `push` в `feature/**`, запуск `python -m pytest -m "not smoke" -q`.
2. [`.github/workflows/pr.yml`](../../.github/workflows/pr.yml) (`PR quality`): событие `pull_request` в `main`, job `quality`, полный запуск `python -m pytest -q`.
3. [`.github/workflows/smoke.yml`](../../.github/workflows/smoke.yml) (`Smoke main`): событие `push` в `main`, job `smoke`, быстрая проверка `python -m pytest -m smoke -q`.

**Защита ветки `main`:** настроена через GitHub Branch Protection (`strict: true`, обязательная проверка `quality`, `enforce_admins: true`, `allow_force_pushes: false`, `allow_deletions: false`). Обязательное внешнее ревью отключено (`required_pull_request_reviews: null`), так как публикация и слияние выполняются командой под одной учётной записью репозитория.

---

## 4. Журнал проверок автоматизации и демонстрации отказа CI

| Событие / набор | Коммит / PR / ссылка | Статус и причина |
| :--- | :--- | :--- |
| Локальный полный запуск | `python -m pytest -q`, `-m smoke`, `-m "not smoke"`, `-m integration` | `28 passed` (полный), `3 passed` (`smoke`), `25 passed` (`not smoke`), `2 passed` (`integration`) |
| `push` в `feature/ci-setup` | `7d23895` / [Run 50184999407](https://github.com/DanMurs/pc-parts-store/actions/runs/50184999407) | `Success` (`feature-tests`, 6s) |
| PR в `main` (первичная настройка) | [PR #4](https://github.com/DanMurs/pc-parts-store/pull/4) / [Run 50185001851](https://github.com/DanMurs/pc-parts-store/actions/runs/50185001851) | `Success` (`quality`, 10s; PR принят в `main` `395e51f`) |
| `push` в `main`: `smoke` | `395e51f` / [Run 50185102336](https://github.com/DanMurs/pc-parts-store/actions/runs/50185102336) | `Success` (`smoke`) |
| PR в `main`: намеренный отказ | `843ef7f` / [PR #5](https://github.com/DanMurs/pc-parts-store/pull/5) / [Run 50185212679](https://github.com/DanMurs/pc-parts-store/actions/runs/50185212679) | `Failure` (`subtotal_rub == 99999` вместо `19780`); слияние заблокировано (`mergeStateStatus: BLOCKED`); также упал `feature-tests` ([Run 50185201428](https://github.com/DanMurs/pc-parts-store/actions/runs/50185201428)) |
| PR в `main`: повторный запуск | `59cc7e2` / [PR #5](https://github.com/DanMurs/pc-parts-store/pull/5) / [Run 50185306857](https://github.com/DanMurs/pc-parts-store/actions/runs/50185306857) | `Success` (`quality`, 9s; `mergeStateStatus: CLEAN`; PR #5 закрыт без слияния) |

![Локальный запуск pytest (28 passed и 3 smoke)](../img/pz8_pytest_cli.png)

![Запуски GitHub Actions (Feature tests, PR quality, Smoke main, Docker delivery)](../img/pz8_github_actions.png)

---

## 5. Индивидуальный вклад участников (ПЗ № 8)

| ФИО | TC и автоматизированные тесты | Коммит / PR; результат проверки |
| :--- | :--- | :--- |
| **Мурзаковский Д.Р.** (`@DanMurs`) | `TC-CART-01..08b` (`test_cart_management.py`, 12 запусков), `conftest.py`, настройка CI и защиты `main`, демонстрация отказа в `PR #5` | `7d23895`, `PR #4` (`quality` pass), `PR #5` (`843ef7f` fail → `59cc7e2` pass); локально `28/28 passed` |
| **Юсупов А.А.** (`@AidarYusupov`) | `TC-ORD-01..08b` (`test_order_checkout.py`, 14 запусков), совместный `test_store_integration.py` (`TC-E2E-01..02`), рецензирование `PR #4` | Участие в `PR #4` (`395e51f`), интеграционные тесты `2/2 passed` (`-m integration`) |

---

## 6. Ответы на контрольные вопросы для защиты ПЗ № 8

1. **Чем ручной тест-кейс отличается от автоматизированного теста?**  
   Ручной тест-кейс исполняется человеком по шагам; автотест выполняется программой многократно и детерминированно без участия оператора.
2. **Что означают Arrange, Act и Assert? Почему ожидаемый результат определяется до запуска?**  
   *Arrange* — подготовка исходных данных и окружения; *Act* — вызов проверяемой функциональности; *Assert* — сравнение результата с эталоном. Ожидание задаётся заранее из требований (`ФТ`/`UC`), чтобы не подгонять проверку под ошибку кода.
3. **Чем unit-тест отличается от интеграционного и сквозного?**  
   Unit проверяет один компонент изолированно (`CartManager` или `OrderCheckoutService`), интеграционный — реальное взаимодействие нескольких компонентов (`PCStoreApp`), E2E — полный пользовательский сценарий через внешний интерфейс.
4. **Что такое фикстура и параметризация? Как они связаны с граничными значениями?**  
   Фикстура (`@pytest.fixture`) создаёт чистое повторяемое состояние для теста, параметризация (`@pytest.mark.parametrize`) запускает одну проверку на наборе граничных и эквивалентных значений (`0, 1, 2, 9, 10, 11`).
5. **Чем smoke-тесты отличаются от регрессионных?**  
   *Smoke* — минимальный быстрый набор критичных проверок работоспособности (`3` теста); *регрессионный* набор проверяет сохранение всей ранее работавшей функциональности после изменений.
6. **Что такое workflow, event, job, step и runner?**  
   `workflow` — YAML-сценарий в `.github/workflows/`; `event` — триггер (`push`, `pull_request`); `job` — задание на выделенном `runner` (`ubuntu-latest`); `step` — отдельный шаг (`uses` или `run`).
7. **Что означает `branches: [main]` для `push` и `pull_request`?** Чем `feature/*` отличается от `feature/**`?  
   Для `push` фильтр относится к ветке, куда отправлены коммиты; для `pull_request` — к целевой ветке слияния (`main`). `feature/*` матчит один сегмент пути, `feature/**` — также вложенные ветки.
8. **Почему `smoke` на `main` не блокирует слияние PR? Как настроить обязательный check?**  
   `smoke.yml` срабатывает уже после `push` в `main`. Для блокировки PR настраивается Branch Protection на `main` с обязательным статусом `quality` из `pull_request`-workflow `PR quality`.
9. **Покажите причину неуспешного прогона и его исправление. Как отличить дефект программы от ошибки тестовой среды?**  
   В `PR #5` (`843ef7f`) тест упал из-за несоответствия `subtotal_rub == 99999` при фактическом `19780` (`Run 50185212679`); после возврата `19780` (`59cc7e2`) проверка прошла (`Run 50185306857`). Дефект программы даёт неверный результат при корректно поднятом окружении, тогда как ошибка среды проявляется сбоем импорта, зависимостей или недоступностью сервиса до проверки логики.
10. **Чем CI отличается от Continuous Delivery и Continuous Deployment?**  
    CI автоматизирует сборку и тестирование изменений; Continuous Delivery дополнительно готовит проверенный артефакт/образ к выпуску (ПЗ № 9); Continuous Deployment автоматически разворачивает проверенную версию в целевую среду.
