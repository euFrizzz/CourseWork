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
