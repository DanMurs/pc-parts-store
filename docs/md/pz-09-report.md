# Отчёт по практическому заданию № 9: «Контейнеризация, автоматизированная доставка и развёртывание программного продукта (Docker, CD)»

**Дисциплина:** Программная инженерия  
**Проект:** Интернет-магазин комплектующих для ПК (`pc-parts-store`)  
**Группа:** ДЭ 25-24  
**Команда:** Мурзаковский Даниил Романович (`@DanMurs`), Юсупов Айдар Альбертович (`@AidarYusupov`)  
**Преподаватель:** Храмов Д.Э.  
**Word-версия отчёта:** [pz-09-report.docx](../doc/pz-09-report.docx)  
**Исходное задание:** [ПЗ № 9 (MD)](../../source-material/md/pz-09.md) | [ПИ_ПЗ9_Контейнеризация_и_доставка_Docker_CD.docx](../../source-material/docx/ПИ_ПЗ9_Контейнеризация_и_доставка_Docker_CD.docx)

---

## 1. Базовая версия, среда исполнения и ограничения окружения

- **Базовый коммит `main` (результат ПЗ № 8):** `395e51f` (после слияния `PR #4`, статус `Smoke main` — `Success`).
- **Целевой компонент:** консольное интегрированное приложение `PCStoreApp` (`python projects/src/app.py --demo`, выход с кодом `0` и оформлением заказа `ORD-2026-1001`).
- **Ограничение локального окружения:** на локальной рабочей станции Windows не установлен `Docker Desktop` (`docker` отсутствует в `PATH`), поэтому сборка образов, запуск контейнерных тестов и smoke-проверка рабочего контейнера выполнялись и верифицировались на облачном Linux-раннере GitHub Actions (`ubuntu-latest`, Docker Engine/CLI).
- **Постоянные данные и Compose:** приложение работает с эталонным справочником [`test_catalog.json`](../../tests/manual/test-data/test_catalog.json) в оперативной памяти без внешней СУБД, поэтому Docker volume и `compose.yaml` в текущей версии не требуются (архитектура описана в [`projects/docs/docker-architecture.md`](../../projects/docs/docker-architecture.md)).

---

## 2. Контейнерные конфигурации (`Dockerfile`, `Dockerfile.test`, `.dockerignore`)

- **[`Dockerfile`](../../Dockerfile):** базовый образ `python:3.12-slim`, `WORKDIR /app`, `ENV PYTHONUNBUFFERED=1 PYTHONDONTWRITEBYTECODE=1`, установка `requirements.txt` до копирования кода (сохранение кэша слоёв), создание непривилегированного пользователя `appuser` (`UID 10001`), копирование `projects/src/`, `modules/`, `tests/manual/test-data/`, `CMD ["python", "projects/src/app.py", "--demo"]`. Поскольку приложение является CLI-сценарием с завершением работы, `HEALTHCHECK` не требуется.
- **[`Dockerfile.test`](../../Dockerfile.test):** базовый образ `python:3.12-slim`, установка `requirements-dev.txt` (`pytest==9.2.0`), копирование кода, `pytest.ini`, тестовых данных и `tests/automated/`, команда `CMD ["python", "-m", "pytest", "-q"]`.
- **[`.dockerignore`](../../.dockerignore):** исключает `.git`, `.github`, `.venv`, кэш, `.env*`, `docs/`, `source-material/`, `teams/`, а также `tests/manual/test-cases/`, `test-results/`, `bug-reports/`, оставляя `tests/manual/test-data/` и `tests/automated/` для работы приложения и автотестов.

---

## 3. Конвейер сборки и доставки (`.github/workflows/docker-delivery.yml`)

Настроен workflow [`docker-delivery.yml`](../../.github/workflows/docker-delivery.yml) с двумя зависимыми заданиями:
1. **`verify-image`** (запускается на `pull_request` и `push` в `main`):
   - собирает тестовый образ `pz9-tests:ci` и запускает `pytest` в контейнере (`28 passed in 0.05s`);
   - собирает рабочий образ `pz9-app:ci` с OCI-меткой источника репозитория;
   - выполняет smoke-проверку `docker run --rm pz9-app:ci` с контролем кода `0` и вывода `ORD-2026-1001`;
   - при `push` в `main` сохраняет `pz9-image.tar` и загружает артефакт `verified-image`.
2. **`publish`** (`if: github.event_name == 'push' && github.ref == 'refs/heads/main'`, `needs: verify-image`, права `packages: write`):
   - скачивает проверенный артефакт `verified-image` без повторной сборки, загружает образ через `docker load` и выполняет отправку в `ghcr.io/danmurs/pc-parts-store:sha-<commit>`.

К обязательным проверкам защиты ветки `main` добавлена `verify-image` (наряду с `quality`).

---

## 4. Журнал прогонов `Docker delivery`, отказ и статус доставки

| Прогон | Событие / коммит | Проверка | Фактический результат и ссылка |
| :--- | :--- | :--- | :--- |
| `01` | PR `#6` (`1cd0511`) | `verify-image` (PR), `publish` | `verify-image` — **Success** (12s, [Run 50185499558](https://github.com/DanMurs/pc-parts-store/actions/runs/50185499558)); `publish` — **Skipped** (политика запрета публикации из PR) |
| `02` | `push` в `main` (`823200a`) | `verify-image` + `publish` | `verify-image` — **Success** (22s: `28 passed`, `ORD-2026-1001`, артефакт `verified-image` ID `17175948684`, `43002266` байт, `sha256:7e06a34f4df95592dbe24c220383c3cf53912022636977c6b365ecb381ee2d43`); `publish` — **Failure** (`error from registry: denied` при записи манифеста в GHCR, [Run 50185612045](https://github.com/DanMurs/pc-parts-store/actions/runs/50185612045)) |
| `03` | PR `#7` (`3205824`, `feature/docker-failure-demo`) | Намеренная ошибка `CMD` в `Dockerfile` | `verify-image` — **Failure** (17s, [Run 50185859397](https://github.com/DanMurs/pc-parts-store/actions/runs/50185859397)); `publish` — **Skipped** |
| `04` | PR `#7` (`c7d2cee`, `feature/docker-failure-demo`) | Восстановление `CMD` в `Dockerfile` | `verify-image` — **Success** (17s, [Run 50185974716](https://github.com/DanMurs/pc-parts-store/actions/runs/50185974716)); `publish` — **Skipped**; PR `#7` закрыт без слияния |

**Ограничение публикации в GHCR и подтверждённая альтернатива доставки:** на прогоне `50185612045` слои образа успешно загрузились в `ghcr.io/danmurs/pc-parts-store`, однако фиксация манифеста была отклонена реестром (`error from registry: denied`). По регламенту ПЗ № 9 (задание 14) переносимым подтверждённым артефактом является выгруженный из `verify-image` образ **`verified-image`** (артефакт `pz9-image.tar`, ID `17175948684`, SHA-256 `7e06a34f4df95592dbe24c220383c3cf53912022636977c6b365ecb381ee2d43`), воспроизводимый на любом хосте с Docker командами `docker load -i pz9-image.tar` и `docker run --rm pz9-app:ci`.

![Прогон Docker delivery (Run 50185612045): verify-image пройден, publish отклонён реестром](../img/pz9_docker_delivery_run.png)

---

## 5. Индивидуальный вклад участников (ПЗ № 9)

| ФИО | Задача | Коммит / PR | Проверка и результат |
| :--- | :--- | :--- | :--- |
| **Мурзаковский Д.Р.** (`@DanMurs`) | Разработка `Dockerfile`, `Dockerfile.test`, `.dockerignore`, `docker-delivery.yml`, защита `main` (`verify-image`), документация `docker-architecture.md` | `1cd0511`, `PR #6` (`823200a`) | `verify-image` pass ([Run 50185499558](https://github.com/DanMurs/pc-parts-store/actions/runs/50185499558)); в `main` собран `verified-image` ID `17175948684` |
| **Юсупов А.А.** (`@AidarYusupov`) | Рецензирование контейнерной конфигурации, проверка сценария контролируемого отказа и восстановления (`PR #7`), обновление `tests/README.md` и `projects/README.md` | `3205824` → `c7d2cee` (`PR #7`) | Подтверждён отказ ([Run 50185859397](https://github.com/DanMurs/pc-parts-store/actions/runs/50185859397)) и восстановление ([Run 50185974716](https://github.com/DanMurs/pc-parts-store/actions/runs/50185974716)) |

---

## 6. Ответы на контрольные вопросы для защиты ПЗ № 9

1. **Чем Dockerfile, образ, контейнер и реестр отличаются друг от друга?**  
   `Dockerfile` — сценарий сборки; образ — неизменяемые слои и метаданные запуска; контейнер — запущенный экземпляр образа со своим записываемым слоем; реестр (`GHCR`) — хранилище для обмена образами.
2. **Чем контейнер отличается от виртуальной машины?**  
   Контейнер использует общее ядро хостовой/управляемой среды и изолирует процессы и файловое пространство, тогда как ВМ виртуализирует оборудование и запускает отдельную гостевую ОС.
3. **Как порядок `COPY` влияет на кэш и почему `.dockerignore` не заменяет `.gitignore`?**  
   Копирование `requirements.txt` до исходников позволяет переиспользовать слой с установленными библиотеками при правках кода. `.gitignore` управляет составом Git, а `.dockerignore` ограничивает контекст сборки Docker (исключая `docs/`, `.git`, `.venv`).
4. **Почему `EXPOSE` не публикует порт? Что означают адрес и два порта в `-p`?**  
   `EXPOSE` лишь документирует порт внутри образа; публикацию на хост задаёт `-p 127.0.0.1:8000:8000` (адрес хоста : порт хоста : порт контейнера).
5. **Что происходит с данными после остановки и удаления контейнера? Чем `volume` отличается от `bind mount`?**  
   При остановке данные в слое сохраняются, при удалении контейнера теряются. `volume` управляется Docker, а `bind mount` монтирует конкретный каталог хоста.
6. **Как Compose связывает сервисы и зачем нужен `healthcheck`?**  
   Compose создаёт общую сеть, где сервисы доступны по имени сервиса (`db:5432`), а `healthcheck` + `condition: service_healthy` откладывают старт зависимого сервиса до готовности БД принимать подключения.
7. **Почему рабочий и тестовый образы могут отличаться? Как CI узнаёт, что тесты не прошли?**  
   Рабочий образ минимален и не содержит `pytest` и тестов; тестовый (`Dockerfile.test`) включает `requirements-dev.txt` и `tests/automated/`. CI определяет провал по ненулевому коду возврата (`exit code != 0`).
8. **Чем CI отличается от Continuous Delivery и Continuous Deployment?**  
   CI проверяет код тестами и сборкой; Continuous Delivery подготавливает проверенный образ/артефакт к выпуску; Continuous Deployment автоматически разворачивает его в целевой среде.
9. **Почему публикация запрещена для PR и как `needs` связывает проверку с доставкой?**  
   PR содержит непроверенный код, которому не выдаётся `packages: write`. Параметр `needs: verify-image` в `publish` гарантирует запуск доставки только после успешного завершения тестовой и smoke-проверки образа.
10. **Чем тег отличается от `digest` и как другой участник повторил запуск?**  
    Тег (`sha-...`) — изменяемая ссылка, `digest` (`sha256:...`) однозначно фиксирует содержимое. При недоступности GHCR образ переносится артефактом `verified-image` (`pz9-image.tar`) через `docker load` и `docker run`.
11. **Какова ваша индивидуальная задача и какой коммит подтверждает её выполнение?**  
    Мурзаковский Д.Р. — создание `Dockerfile`, `Dockerfile.test`, `.dockerignore` и `docker-delivery.yml` (`1cd0511`, `823200a`); Юсупов А.А. — верификация отказа/восстановления (`PR #7`, `3205824`, `c7d2cee`) и документация запуска.
12. **Какие ограничения остались у проекта и что потребовалось бы для реального развёртывания?**  
    На рабочей станции отсутствует локальный Docker Engine, а публикация в GHCR требует настройки прав пакета в аккаунте (`error from registry: denied`). Для реального развёртывания потребуются веб-интерфейс/HTTP-API, внешняя БД (`PostgreSQL`) с `compose.yaml` и томами, менеджер секретов и выделенный сервер/среда `deployment`.
