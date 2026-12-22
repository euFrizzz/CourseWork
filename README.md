## Проверка качества кода (Pylint)

Для статического анализа кода используется `pylint` с плагином `pylint-django`. Конфигурация находится в файле `.pylintrc`.

### Команда запуска
```bash
pylint catalog
```

### Что проверяется и какие сделаны исключения
* **Проверяемые файлы:** весь исходный код приложения `catalog` (`models.py`, `admin.py`, `serializers.py`, `views.py`, `filters.py`, `urls.py`, `queries.py`, `tests.py`).
* **Исключённые пути (`ignore`):** папка `migrations/` (автоматически генерируемые миграции Django), служебный файл `manage.py` и виртуальное окружение `.venv/`.
* **Точечные исключения правил (`disable`):**
  * `missing-module-docstring`, `missing-class-docstring`, `missing-function-docstring` — стандартные классы моделей, сериализаторов, вьюсетов и тестов Django/DRF имеют самодокументируемую структуру.
  * `too-many-ancestors` — наследование `ViewSet` от стандартных миксинов DRF (`GenericViewSet` + `ListModelMixin` и др.) превышает стандартный порог в 7 базовых классов.
  * `too-few-public-methods` — внутренние декларативные классы `class Meta:` в моделях, сериализаторах и фильтрах Django не содержат публичных методов.


## Запуск проекта

Проект можно запустить двумя способами: локально в виртуальном окружении Python или в Docker-контейнере.

---

### Способ 1. Локальный запуск (без Docker)

1. **Клонируйте репозиторий и перейдите в папку проекта:**
   ```bash
   git clone https://github.com
   cd AppleCatalog
   ```

2. **Создайте и активируйте виртуальное окружение:**
   * **macOS / Linux:**
     ```bash
     python3 -m venv .venv
     source .venv/bin/activate
     ```
   * **Windows (PowerShell):**
     ```powershell
     python -m venv .venv
     .venv\Scripts\Activate.ps1
     ```

3. **Установите зависимости:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Выполните миграции базы данных:**
   ```bash
   python manage.py migrate
   ```

5. **Создайте суперпользователя для доступа в админ-панель (по желанию):**
   ```bash
   python manage.py createsuperuser
   ```

6. **Запустите сервер разработки:**
   ```bash
   python manage.py runserver
   ```

После запуска проект доступен по адресам:
* Корневой эндпоинт API: `http://127.0.0`
* Каталог устройств: `http://127.0.0`
* Админ-панель Django: `http://127.0.0`

---

### Способ 2. Запуск в Docker

Предварительно убедитесь, что на компьютере установлен и запущен **Docker Desktop** (или Docker Engine + Docker Compose).

1. **Соберите образ и запустите контейнер (миграции применятся автоматически при старте):**
   ```bash
   docker compose up --build
   ```

2. **Создание суперпользователя внутри работающего контейнера (во второй вкладке терминала):**
   ```bash
   docker compose exec web python manage.py createsuperuser
   ```

3. **Ручной запуск миграций или тестов внутри контейнера (при необходимости):**
   ```bash
   docker compose exec web python manage.py migrate
   docker compose exec web python manage.py test
   ```

4. **Остановка контейнера:**
   ```bash
   docker compose down
   ```

После запуска в Docker проект доступен по тем же адресам:
* API: `http://localhost:8000/api/`
* Админ-панель: `http://localhost:8000/admin/`
