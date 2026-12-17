# Архитектура контейнеризации и доставки (`Docker`, `CD`)

Документ описывает контейнерную упаковку и конвейер проверки/доставки интегрированного приложения `PCStoreApp` (`pc-parts-store`) в рамках ПЗ № 9.

## 1. Состав контейнерных файлов
- [`Dockerfile`](../../Dockerfile) — рабочий образ на базе `python:3.12-slim`:
  - устанавливает зависимости из `requirements.txt` (приложение использует только стандартную библиотеку Python);
  - создаёт непривилегированного пользователя `appuser` (`UID 10001`);
  - копирует `projects/src/`, `modules/` и `tests/manual/test-data/`;
  - запускает CLI-демонстрацию `CMD ["python", "projects/src/app.py", "--demo"]`.
- [`Dockerfile.test`](../../Dockerfile.test) — изолированный тестовый образ на базе `python:3.12-slim`:
  - устанавливает `requirements-dev.txt` (`pytest==9.2.0`);
  - копирует исходный код, тестовые данные, `pytest.ini` и `tests/automated/`;
  - выполняет `CMD ["python", "-m", "pytest", "-q"]`.
- [`.dockerignore`](../../.dockerignore) — исключает `.git`, `.github`, `.venv`, кэш Python/pytest, локальные `.env`, документацию (`docs/`, `source-material/`, `teams/`) и ручные журналы/кейсы (`tests/manual/test-cases/`, `test-results/`, `bug-reports/`), сохраняя `tests/manual/test-data/` и `tests/automated/`.

## 2. Постоянное хранилище и многосервисная конфигурация
В текущей версии `PCStoreApp` хранит каталог и состояние в памяти процесса поверх эталонного JSON-справочника [`tests/manual/test-data/test_catalog.json`](../../tests/manual/test-data/test_catalog.json), поэтому отдельный Docker volume и `compose.yaml` для БД не требуются. При подключении внешней СУБД (`PostgreSQL`) потребуется вынесение строки подключения в `.env` (исключён из Git и образа) и описание тома `pgdata` в `compose.yaml`.

## 3. Конвейер доставки (`.github/workflows/docker-delivery.yml`)
1. **`verify-image` (PR в `main` и `push` в `main`):**
   - собирает `pz9-tests:ci` (`Dockerfile.test`) и запускает `pytest` внутри контейнера (`28 passed`);
   - собирает рабочий образ `pz9-app:ci` (`Dockerfile`) и проверяет вывод `docker run --rm pz9-app:ci` (наличие созданного заказа `ORD-2026-1001`);
   - при `push` в `main` сохраняет `pz9-image.tar` и публикует артефакт `verified-image`.
2. **`publish` (только `push` в `main`, `needs: verify-image`):**
   - загружает артефакт `verified-image` без повторной сборки и выполняет попытку отправки в `ghcr.io/danmurs/pc-parts-store:sha-<commit>`.
   - *Примечание по фактическому ограничению:* при прогоне `50185612045` на `main` загрузка слоёв прошла, но публикация манифеста отклонена реестром (`error from registry: denied`), поэтому подтверждённым переносимым артефактом является `verified-image` (`ID 17175948684`, `sha256:7e06a34f4df95592dbe24c220383c3cf53912022636977c6b365ecb381ee2d43`).
