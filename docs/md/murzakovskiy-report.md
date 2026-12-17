# Индивидуальный отчёт участника команды

**Студент:** Мурзаковский Даниил Романович (`@DanMurs`)  
**Группа:** ДЭ 25-24  
**Роль в проекте:** Ведущий системный архитектор, Scrum-мастер, разработчик  
**Проект:** Интернет-магазин комплектующих для ПК (`pc-parts-store`)  
**Репозиторий:** https://github.com/DanMurs/pc-parts-store  
**Статус Word-версии:** Сверена с Markdown перед сдачей ([murzakovskiy-report.docx](../doc/murzakovskiy-report.docx))

---

## 1. Общая характеристика поставленной задачи и зона ответственности

В рамках сквозной командной работы по ПЗ № 1–9 мной выполнялись архитектурное руководство проектом, проектирование пользовательской регистрации, авторизации, оформления онлайн-заказов и применения промокодов, построение диаграммы последовательностей `SD-02`, развёртывание и администрирование репозитория Git, программная реализация модуля `order-checkout` и объединяющего контроллера `PCStoreApp`, перекрёстное ручное тестирование `cart-management`, разработка автотестов `pytest` и настройка GitHub Actions CI/CD, а также контейнеризация приложения (`Dockerfile`, `Dockerfile.test`, `docker-delivery.yml`).

### Сквозная матрица личного участия по ПЗ № 1–9

| Этап | Личный вклад и созданные артефакты | Связанные ФТ / UC | Ссылки на материалы |
| :--- | :--- | :--- | :--- |
| **ПЗ № 1** | Подготовка опросника (блоки 1, 2, 4, 6), формализация требований по оформлению заказов, промокодам, безопасности (`НФТ-02`), снятие противоречия регистрации через гибридный «теневой» профиль | `ФТ-01`, `ФТ-02`, `ФТ-03`, `ФТ-06`, `ФТ-07`, `ФТ-09`, `НФТ-02` | [pz-01-report.md](pz-01-report.md) |
| **ПЗ № 2** | Детальная текстовая спецификация сценариев `UC-01`, `UC-02`, `UC-03`, `UC-06`, `UC-07`, `UC-09` с основными и альтернативными потоками | `UC-01..03`, `UC-06..07`, `UC-09` | [pz-02-report.md](pz-02-report.md) |
| **ПЗ № 3** | Построение командной Use Case диаграммы, разработка PlantUML диаграммы `SD-02: Оформление заказа`, разбор 5 ошибок черновика и рецензирование `SD-01` Юсупова А. | `UC-06`, `UC-07` (`SD-02`) | [sd_order_murzakovskiy.puml](../draw/sd_order_murzakovskiy.puml), [pz-03-report.md](pz-03-report.md) |
| **ПЗ № 4** | Инициализация репозитория на GitHub, настройка `.gitignore`, `CONTRIBUTING.md`, перевод `source-material` в MD/DOCX, ведение общего отчёта `docs/README.md` и сборка DOCX-версий | Весь проект | [README.md](../../README.md), [CONTRIBUTING.md](../../CONTRIBUTING.md), [pz-04-report.md](pz-04-report.md) |
| **ПЗ № 5** | Согласование техстека Python, разработка модуля `modules/order-checkout/` в отдельной ветке `feature/order-checkout`, тестирование корректных, некорректных и граничных данных | `ФТ-06`, `ФТ-07` → `UC-06`, `UC-07` → `SD-02` | Ветка `feature/order-checkout`, [pz-05-report.md](pz-05-report.md) |
| **ПЗ № 6–7 (подготовка + тестирование)** | Слияние модулей в `main`, реализация контроллера [`projects/src/app.py`](../../projects/src/app.py); составление 8 тест-кейсов (13 запусков) для чужого модуля `cart-management`, сквозных тестов `TC-E2E-01..02`, выявление `BUG-03`; исправление `BUG-01` и `BUG-02` в `order-checkout` (`fix/bug-01-02-checkout`); проведение повторной и регрессионной проверки `Run 02` | `ФТ-05`, `ФТ-06`, `ФТ-07` → `UC-05`, `UC-06`, `UC-07` | [murzakovskiy.md](../../tests/manual/test-cases/murzakovskiy.md), [Run 01](../../tests/manual/test-results/murzakovskiy-run-01.md), [Run 02](../../tests/manual/test-results/murzakovskiy-run-02.md), [pz-07-report.md](pz-07-report.md) |
| **ПЗ № 8 (Автотесты и CI)** | Автоматизация `TC-CART-01..08b` (`test_cart_management.py`, `conftest.py`), настройка `pytest.ini`, `requirements-dev.txt`, трёх workflow (`features.yml`, `pr.yml`, `smoke.yml`), защита `main` (`quality`) и демонстрация отказа/восстановления (`PR #5`) | `ФТ-05..07` → `UC-05..07` | [`test_cart_management.py`](../../tests/automated/test_cart_management.py), [pz-08-report.md](pz-08-report.md) |
| **ПЗ № 9 (Docker и CD)** | Разработка `Dockerfile`, `Dockerfile.test`, `.dockerignore`, конвейера `docker-delivery.yml` (`verify-image` + `publish`), добавление `verify-image` в защиту `main`, документация `docker-architecture.md` | Весь проект (`PCStoreApp`) | [`Dockerfile`](../../Dockerfile), [`docker-delivery.yml`](../../.github/workflows/docker-delivery.yml), [pz-09-report.md](pz-09-report.md) |

---

## 2. Аналитика требований и спецификация сценариев (ПЗ № 1–2)

1. **Решение противоречия при интервью (ПЗ № 1, задание 9*):** заказчик требовал одновременно «заказ без регистрации» и «историю покупок клиента». Предложена и задокументирована гибридная модель: при гостевом заказе система создаёт «теневой» профиль по `email`, а после оплаты предлагает установить пароль (связь с `UC-01`).
2. **Спецификация сценариев `UC-06` и `UC-07` (ПЗ № 2):** проработаны шаги проверки остатков и временного резервирования перед вызовом оплаты, валидация полей доставки (`ФИО`, `телефон`, `email`, `адрес`), опциональный ввод промокода (`UC-07`) и альтернативные ветви отказа оплаты или нехватки товара.

---

## 3. Проектирование диаграммы последовательностей `SD-02: UC-06 Оформление заказа` (ПЗ № 3)

Диаграмма построена на системном уровне в нотации PlantUML ([исходник](../draw/sd_order_murzakovskiy.puml)):

![Диаграмма последовательностей UC-06 «Оформление заказа»](../img/sd_order_murzakovskiy.png)

### Ключевые проектные решения в `SD-02`:
- **Взаимодействие со складом:** временный резерв устанавливается до обращения к внешнему платёжному шлюзу. При отказе авторизации платежа (`A2`) система немедленно освобождает резерв, чтобы комплектующие не оставались заблокированными.
- **Интеграция промокодов (`[opt]`):** применение купона оформлено в виде опционального фрагмента, соответствующего связи `<<extend>>` от `UC-07` к `UC-06`.
- **Внешние акторы:** `Платёжная система` и `Система email-уведомлений` выделены за границу системы со стереотипом `«External»`.

### Листинг PlantUML (`docs/draw/sd_order_murzakovskiy.puml`):
```plantuml
@startuml
skinparam style strictuml
skinparam sequenceMessageAlign center
skinparam roundcorner 5

title sd Оформление заказа (UC-06)

autonumber
actor "Покупатель" as Customer
participant ":Система" as System
participant "«External»\nПлатёжная система" as PaymentGateway
participant "«External»\nСистема email-уведомлений" as EmailService

Customer -> System: Перейти к оформлению заказа
activate Customer
activate System
System -->> Customer: Отобразить форму оформления заказа\n(контакты, адрес доставки, способ оплаты)
deactivate System

opt [применение промокода (UC-07)]
    Customer -> System: Ввести промокод
    activate System
    System -->> Customer: Промокод применён (перерасчёт итоговой суммы со скидкой)
    deactivate System
end

Customer -> System: Подтвердить заказ и оплатить (данные доставки и платежа)
activate System
System -> System: Проверка наличия и резервирование комплектующих

alt [A1: товара нет в наличии на складе при резервировании]
    System -->> Customer: Отказ: "Один из товаров закончился на складе. Пожалуйста, скорректируйте заказ"
else [комплектующие успешно зарезервированы]
    System -> PaymentGateway: Запрос на проведение онлайн-платежа (номер заказа, сумма, реквизиты)
    activate PaymentGateway

    alt [A2: ошибка авторизации платежа / недостаточно средств]
        PaymentGateway -->> System: Платёж отклонён (код ошибки)
        System -> System: Снятие временного резерва с комплектующих
        System -->> Customer: Сообщение: "Ошибка оплаты. Проверьте баланс карты или выберите другой способ"
    else [платёж успешно проведён (Основной поток)]
        PaymentGateway -->> System: Подтверждение оплаты (идентификатор транзакции)
        deactivate PaymentGateway
        System -> System: Создание заказа со статусом "Оплачен", списание товара со склада

        System -> EmailService: Запрос на отправку электронного чека и состава заказа
        activate EmailService
        EmailService -->> Customer: Email-уведомление с кассовым чеком и трек-номером заказа
        deactivate EmailService

        System -->> Customer: Сообщение: "Заказ успешно оформлен и оплачен!", трек-номер
    end
end
deactivate System
deactivate Customer
@enduml
```

---

## 4. Организация проектного репозитория и документации (ПЗ № 4)

- Развёрнута согласованная структура репозитория `https://github.com/DanMurs/pc-parts-store`.
- Настроен `.gitignore` (исключение временных файлов `~$*.docx`, системных файлов и кэша Python) и регламент `CONTRIBUTING.md`.
- Исходные задания кафедры переведены из `.docx` в `.md` в каталоге `source-material/md/` и структурированы в `source-material/docx/`.
- Налажена генерация согласованных Word-документов (`docs/report.docx`, `docs/doc/*.docx`) непосредственно из Markdown-источников.

---

## 5. Разработка индивидуального программного модуля `order-checkout` (ПЗ № 5)

Для программной реализации выбран фрагмент цепочки `ФТ-06, ФТ-07 → UC-06, UC-07 → SD-02`. Работа выполнена в отдельной тематической ветке **`feature/order-checkout`** (ветка не сливалась с `main` по условию ПЗ № 5) в каталоге `modules/order-checkout/`.

### Описание интерфейса модуля:
- **Файлы:** `modules/order-checkout/checkout_module.py` (класс `OrderCheckoutService`, модель `PromoCode`), `modules/order-checkout/main.py` (CLI и сценарии самопроверки), `modules/order-checkout/README.md`.
- **Принимаемые данные:** позиции корзины, контакты покупателя (`full_name`, `phone`, `email`, `address`), способ оплаты (`card`, `ewallet`, `cash_on_delivery`), необязательный `promo_code`, платёжный токен и статус авторизации.
- **Выходной результат:** JSON-совместимый словарь с номером заказа (`ORD-2026-...`), расчётом стоимости, трек-номером и флагом `offer_registration` (при гостевом заказе) либо кодом ошибки и флагом `reserve_released: True`.

### Результаты проверки модуля (`python main.py --check`):
```
[Сценарий 1: Корректный заказ + промокод + теневой профиль гостя]
Результат: Заказ ORD-2026-1001 успешно оформлен (статус: Оплачен). Чек отправлен на ivanov@example.ru.
Сумма: 31980 Скидка: 3198 Итого: 28782
Остаток CPU после списания: 3 | Резерв: 0
Предложить регистрацию (теневой профиль): True

[Сценарий 2: Граничный остаток (1 шт.) + отказ банка (A2)]
Результат: Ошибка оплаты: платёж отклонён банком (недостаточно средств или отмена). Временный резерв снят.
Остаток GPU не уменьшен: 1 | Временный резерв снят: 0

[Сценарий 3: Товар отсутствует на складе (A1)]
Результат: Один из товаров закончился на складе: «ОЗУ DDR5 32GB (2x16) 6000MHz» (запрошено 1 шт., доступно 0 шт.).

[Сценарий 4: Некорректные контактные данные (A2/A3)]
Результат: Не заполнено обязательное поле «ФИО» (минимум 2 символа). Не заполнено обязательное поле «Адрес доставки». Введите корректный номер телефона. Введите корректный email.
```

---

## 6. Разработка тест-кейсов, ручное тестирование и исправление дефектов (ПЗ № 7)

### 6.1. Перекрёстное тестирование чужого модуля `cart-management`
Мной разработаны и выполнены вручную 8 тест-кейсов (13 отдельных параметрических запусков) для проверки модуля корзины Юсупова А.А. ([murzakovskiy.md](../../tests/manual/test-cases/murzakovskiy.md)):
- **Основной поток и хранилища:** `TC-CART-01` (гость → `cookie`, 2 шт. CPU) и `TC-CART-02` (покупатель `77` → `database`, 2 шт. БП).
- **Граничные значения диапазона `[1; 10]`:** нижняя граница `TC-CART-03a/b/c` (`0` → отказ, `1` и `2` → успех) и верхняя розничная граница `TC-CART-04a/b/c` (`9` и `10` → успех, `11` → отказ `LIMIT_EXCEEDED`), а также накопительное добавление `6 + 5` (`TC-CART-05`).
- **Альтернативные и ошибочные сценарии:** `TC-CART-06` (нулевой остаток `ID=3` и повторная подписка в `waitlist`), `TC-CART-07` (`7 > 6` остатка), `TC-CART-08a/b` (`qty=-2`, несуществующий `ID=999`).
- **Сквозное тестирование `PCStoreApp`:** совместно проверены сценарии `TC-E2E-01` и `TC-E2E-02` ([e2e.md](../../tests/manual/test-cases/e2e.md)).

### 6.2. Результаты прогонов `Run 01` и `Run 02`, исправление `BUG-01` и `BUG-02`
1. **Прогон `Run 01` (коммит `da1e46df3da42ae9b397f210134501f1497d52b8`):**
   - По модулю `cart-management` получено **12 Passed, 1 Failed** ([murzakovskiy-run-01.md](../../tests/manual/test-results/murzakovskiy-run-01.md)). В тесте `TC-CART-06` выявлен реальный дефект **[BUG-03](../../tests/manual/bug-reports/BUG-03.md)** ([Issue #1](https://github.com/DanMurs/pc-parts-store/issues/1)): при повторной подписке на отсутствующий товар в `waitlist` добавлялись 2 дублирующиеся записи.
   - По E2E-прогону: **2 Passed, 0 Failed** ([e2e-run-01.md](../../tests/manual/test-results/e2e-run-01.md)).
2. **Устранение дефектов в собственном модуле `order-checkout` (ветка `fix/bug-01-02-checkout`, коммит `9e267e3`):**
   - Получив от Юсупова А. баг-репорты **[BUG-01](../../tests/manual/bug-reports/BUG-01.md)** ([Issue #2](https://github.com/DanMurs/pc-parts-store/issues/2)) и **[BUG-02](../../tests/manual/bug-reports/BUG-02.md)** ([Issue #3](https://github.com/DanMurs/pc-parts-store/issues/3)), я добавил в `_validate_customer_data` проверку наличия от 10 до 15 цифр (`re.sub(r"\D", "", phone)`) и унифицировал нормализацию `email` через `.strip().lower()` в методах `validate_promo` и `place_order`.
3. **Повторный и регрессионный прогон `Run 02` (коммит `29ace8cb5a225a036b5e0a618e9555a1b7abff7e`):**
   - Повторно проверен `TC-CART-06` (в `waitlist` ровно 1 запись → `Passed`) и все 12 регрессионных проверок `cart-management` (**13/13 Passed**, [murzakovskiy-run-02.md](../../tests/manual/test-results/murzakovskiy-run-02.md)) + оба сквозных теста ([e2e-run-02.md](../../tests/manual/test-results/e2e-run-02.md)).

---

## 7. Автоматизированное тестирование, CI и контейнеризация (ПЗ № 8–9)

1. **Автоматизация и CI (ПЗ № 8):** разработаны [`conftest.py`](../../tests/automated/conftest.py) и [`test_cart_management.py`](../../tests/automated/test_cart_management.py) (`12` проверок, включая `TC-CART-01` `smoke`, границы `[-2, 0, 1, 2, 9, 10, 11]` и регрессию `BUG-03`). Настроены три workflow (`.github/workflows/features.yml`, `pr.yml`, `smoke.yml`) и защита `main` с обязательным статусом `quality`. В [`PR #4`](https://github.com/DanMurs/pc-parts-store/pull/4) проверки `feature-tests` ([50184999407](https://github.com/DanMurs/pc-parts-store/actions/runs/50184999407)) и `quality` ([50185001851](https://github.com/DanMurs/pc-parts-store/actions/runs/50185001851)) завершились успешно; в [`PR #5`](https://github.com/DanMurs/pc-parts-store/pull/5) подтверждены блокировка при красном статусе ([50185212679](https://github.com/DanMurs/pc-parts-store/actions/runs/50185212679)) и восстановление после исправления ([50185306857](https://github.com/DanMurs/pc-parts-store/actions/runs/50185306857)).
2. **Контейнеризация и доставка (ПЗ № 9):** подготовлены [`Dockerfile`](../../Dockerfile), [`Dockerfile.test`](../../Dockerfile.test), [`.dockerignore`](../../.dockerignore) и [`docker-delivery.yml`](../../.github/workflows/docker-delivery.yml) (`PR #6`, коммит `1cd0511` → `823200a`). На раннере `ubuntu-latest` (`Run 50185612045`) в контейнере прошли все `28` тестов (`28 passed`), выполнена smoke-проверка `pz9-app:ci` (`ORD-2026-1001`) и сохранён артефакт `verified-image` (ID `17175948684`, `sha256:7e06a34f4df95592dbe24c220383c3cf53912022636977c6b365ecb381ee2d43`), так как запись манифеста в GHCR отклонена реестром (`error from registry: denied`).

---

## 8. Взаимное рецензирование и выводы

- Проведено перекрёстное рецензирование диаграммы `SD-01` (`UC-05`), модуля `cart-management` и тест-кейсов [yusupov.md](../../tests/manual/test-cases/yusupov.md) участника Юсупова А.: подтверждена воспроизводимость проверок и объективность критериев `INVALID_CUSTOMER_DATA` и повторного использования промокодов.
- Все запланированные артефакты по ПЗ № 1–9 доведены до согласованного состояния, проверены на финальном коммите и синхронизированы между Markdown и Word.
