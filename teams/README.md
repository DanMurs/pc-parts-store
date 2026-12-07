# Состав команды проекта (`teams`)

**Дисциплина:** Программная инженерия  
**Группа:** ДЭ 25-24  
**Преподаватель:** Храмов Д.Э.  
**Проект:** Интернет-магазин комплектующих для ПК (`pc-parts-store`)  

---

## Участники, роли и вклад (ПЗ № 1–7)

### 1. Мурзаковский Даниил Романович
- **Учётная запись GitHub:** `@DanMurs`
- **Роль в команде:** Ведущий системный архитектор, Scrum-мастер, разработчик, тестировщик (перекрёстная проверка `cart-management`)
- **Индивидуальный отчёт:** [Markdown](../docs/md/murzakovskiy-report.md) | [Word](../docs/doc/murzakovskiy-report.docx)
- **Зона ответственности:**
  - Архитектурная координация и ведение репозитория на GitHub (`README.md`, `.gitignore`, `CONTRIBUTING.md`, `source-material/`);
  - Анализ требований (`ФТ-01–03`, `ФТ-06`, `ФТ-07`, `ФТ-09`, `НФТ-02`), проектирование гибридной модели «теневого» профиля;
  - Спецификация сценариев `UC-01`, `UC-02`, `UC-03`, `UC-06`, `UC-07`, `UC-09`;
  - Разработка PlantUML-диаграммы `SD-02: Оформление заказа` ([sd_order_murzakovskiy.puml](../docs/draw/sd_order_murzakovskiy.puml));
  - Реализация модуля `order-checkout` в ветке **`feature/order-checkout`** и устранение дефектов `BUG-01`, `BUG-02` (`fix/bug-01-02-checkout`, GitHub Issues `#2`, `#3`);
  - Интеграция модулей в [`projects/src/app.py`](../projects/src/app.py), подготовка тестового набора [`tests/manual/test-data/`](../tests/manual/test-data/README.md) и ручное перекрёстное тестирование `cart-management` (`8 TC / 13 запусков` — [Run 01](../tests/manual/test-results/murzakovskiy-run-01.md) / [Run 02](../tests/manual/test-results/murzakovskiy-run-02.md));
  - Ведение общего отчёта [docs/README.md](../docs/README.md), отчёта ПЗ № 7 ([pz-07-report.md](../docs/md/pz-07-report.md)) и генерация синхронизированных Word-документов.

### 2. Юсупов Айдар Альбертович
- **Учётная запись GitHub:** `@AidarYusupov`
- **Роль в команде:** Бизнес-аналитик, UX/UI-проектировщик, Backend-разработчик, тестировщик (перекрёстная проверка `order-checkout`)
- **Индивидуальный отчёт:** [Markdown](../docs/md/yusupov-report.md) | [Word](../docs/doc/yusupov-report.docx)
- **Зона ответственности:**
  - Анализ требований к каталогу, поиску, корзине, личному кабинету, управлению заказами и пакетному импорту (`ФТ-04`, `ФТ-05`, `ФТ-08`, `ФТ-10`, `ФТ-11`);
  - Спецификация сценариев `UC-04`, `UC-05`, `UC-08`, `UC-10`, `UC-11`;
  - Разработка PlantUML-диаграммы `SD-01: Добавление товара в корзину` ([sd_cart_yusupov.puml](../docs/draw/sd_cart_yusupov.puml));
  - Реализация модуля `cart-management` в ветке **`feature/cart-management`** и устранение дефекта `BUG-03` (`fix/bug-03-cart`, GitHub Issue `#1`);
  - Взаимное рецензирование диаграмм, модулей и тест-кейсов, ручное перекрёстное тестирование `order-checkout` (`8 TC / 14 запусков` — [Run 01](../tests/manual/test-results/yusupov-run-01.md) / [Run 02](../tests/manual/test-results/yusupov-run-02.md)), совместные `E2E`-прогоны и наполнение разделов `teams/README.md`, `modules/README.md`, `tests/README.md`.
