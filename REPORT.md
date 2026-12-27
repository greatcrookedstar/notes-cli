### Итоговый проект: notes-cli

> Разработка профессиональной консольной утилиты
> Курс «Программирование на Python»
> ## 1. Титульная часть

| Поле | Значение |
|---|---|
| Название проекта | `notes-cli` — Система управления заметками|
| Предметная область| Система управления заметками|
| Автор | Катаева Ксения |
| Группа | ИТ-3-2026|
| Репозиторий | https://github.com/greatcrookedstar/notes-cli |
| Дата сдачи | 28.12.2026 |
| Версия | 1.0.0 |
## 2. Описание предметной области

### 2.1. Что делает проект

Консольная утилита для хранения, поиска и фильтрации заметок.
Заметки хранятся в JSON-файле и содержат заголовок, текст, теги и дату создания.
Пользователь может фильтровать заметки по тегу, дате и ключевому слову,
сортировать по дате, искать дубликаты по названию, группировать по тегам
и получать статистику по датам.

### 2.2. Какие данные обрабатываются

| Поле | Тип | Описание |
|---|---|---|
| title | `str` | заголовок заметки |
| content | `str` | текст заметки |
| tags | `list[str]` | список тегов |
| created_at | `str` | дата создания `YYYY-MM-DD` |

Формат входного файла: [`.json`]

Обоснование выбора формата: каждая заметка содержит несколько разнотипных полей и список тегов, поэтому JSON удобнее `.txt`

### 2.3. Пример входных данных

```json
[
  {
    "title": "Идеи для проекта",
    "content": "Сделать CLI-утилиту для анализа данных",
    "tags": ["работа", "python"],
    "created_at": "2026-10-15"
  },
  {
    "title": "Список книг",
    "content": "Прочитать Чистый код и Рефакторинг",
    "tags": ["учёба", "книги"],
    "created_at": "2026-11-01"
  },
  {
    "title": "Рецепт",
    "content": "Паста карбонара: спагетти, бекон, яйца, сыр",
    "tags": ["дом", "кулинария"],
    "created_at": "2026-11-20"
  }
]

## 3. Архитектура проекта

### 3.1. Структура каталогов

notes-cli/
├── README.md
├── REPORT.md
├── LICENSE
├── requirements.txt
├── .gitignore
├── main.py
├── conftest.py
├── data/
│   └── notes.json
├── src/
│   └── notescli/
│       ├── __init__.py
│       ├── logger.py
│       ├── factories/
│       │   ├── __init__.py
│       │   └── transforms.py
│       ├── decorators/
│       │   ├── __init__.py
│       │   └── tools.py
│       ├── analyzers/
│       │   ├── __init__.py
│       │   └── notebook.py
│       └── pipeline/
│           ├── __init__.py
│           └── processor.py
├── tests/
│   ├── __init__.py
│   ├── test_factories.py
│   ├── test_decorators.py
│   ├── test_analyzers.py
│   ├── test_pipeline.py
│   └── test_edge_cases.py
└── examples/
    └── profile_timeit.py

### 3.2. Описание модулей

| Модуль | Назначение | Связь с ЛР |
|---|---|:---:|
| `factories/transforms.py` | Фабрики-замыкания для фильтрации данных(create_tag_filter,create_date_filter,create_keyword_search, create_pipeline)| ЛР 8 |
| `decorators/tools.py` | Декораторы логирования и подсчёта вызовов(@log_calls, @count_calls, @retry  новый @measure_time) | ЛР 8 |
| `analyzers/notebook.py` | Класс-анализатор с магическими методами(Класс NoteBook: __len__, __getitem__, __iter__, __str__, __call__, history(), find_duplicates, group_by_tags, date_stats, from_json, from_notes_list) | ЛР 7, 9 |
| `pipeline/processor.py` | Класс-конвейер последовательной обработки(Класс NotesPipeline: process(), __len__, __iter__) | ЛР 8 |
| `logger.py` | Настройка логирования(Настройка logging: консоль + data/app.log) | ЛР 11 |
| `main.py` | CLI-интерфейс(	CLI через argparse, pathlib, коды выхода 0/1/2/3) | ЛР 10 |
| `tests/` | Юнит-тесты(Юнит-тесты pytest, фикстуры, параметризация, граничные случаи) | ЛР 12 |

### 3.3. Реализованные компоненты

Фабрики-замыкания:
create_tag_filter(tag: str) -> NoteFilter
Возвращает функцию фильтрации заметок по тегу. Сравнение нечувствительно к регистру, тег ищется в списке tags каждой заметки. Если тега нет - заметка отбрасывается.
Имя операции: tag_filter('...').

Декораторы:
@log_calls - оборачивает функцию, сохраняет метаданные через @functools.wraps(func), после вызова пишет в logger.debug строку с именем функции, аргументами и результатом.

@count_calls - считает количество вызовов в атрибуте wrapper.call_count. Счётчик инициализируется вне wrapper, поэтому не сбрасывается при каждом вызове и независим для разных функций.

@retry(times: int = 3) - декоратор с параметром (тройная вложенность). При исключении повторяет вызов до times раз, логирует каждую неудачную попытку через logger.warning, после исчерпания попыток пробрасывает последнее исключение.

@measure_time - новый декоратор, замеряет время выполнения через time.perf_counter() и пишет результат в logger.debug. Сохраняет метаданные через functools.wraps.

**Класс-методы:**
В классе NoteBook (src/notescli/analyzers/notebook.py) реализованы два альтернативных конструктора через @classmethod и cls(...):

    NoteBook.from_json(filepath) — читает JSON-файл, проверяет, что это список словарей, и возвращает новый экземпляр NoteBook с именем File:<имя>.

    NoteBook.from_notes_list(notes, name="FromList") — создаёт NoteBook из готового списка заметок.

Оба метода используют cls(...), а не жёсткое имя NoteBook, что обеспечивает корректную работу при наследовании.

Магические методы:
Класс NoteBook:

    __init__(notes, name="NoteBook") — сохраняет копию списка заметок в защищённый атрибут _notes, инициализирует _history.

    __len__ — возвращает количество заметок.

    __getitem__(index) — доступ к заметке по индексу.

    __iter__ — итерация по заметкам.

    __str__ — красивое представление: первые 3 заголовка и общее количество (без адреса объекта в памяти).

    __call__(filter_func) — применяет фильтр к текущим заметкам, мутирует _notes и добавляет имя операции в _history.

    history() — возвращает копию списка применённых фильтров.

    @property notes — возвращает копии заметок.
Класс-конвейер:

NotesPipeline (src/notescli/pipeline/processor.py):

    __init__(filters) — сохраняет список фильтров;

    process(notes) — применяет фильтры последовательно, на каждом шаге пишет в logger.debug имя фильтра и сколько заметок осталось;

    __len__ — количество фильтров;

    __iter__ — итерация по фильтрам.
Логирование:
Модуль src/notescli/logger.py, функция setup_logging(log_file, verbose):

    логгер notescli, уровень DEBUG для файла;

    консольный StreamHandler с уровнем DEBUG при --verbose и INFO без него;

    файловый FileHandler в режиме a, кодировка UTF-8, путь data/app.log;

    формат [YYYY-MM-DD HH:MM:SS] [LEVEL] сообщение;

    очистка старых обработчиков при повторной настройке.
CLI:
main.py:

    обязательный -i/--input, опциональные -o/--output, -m/--mode с choices=["process", "analyze", "stats"], -v/--verbose;

    специфичные аргументы: --tag, --after-date, --keyword, --sort-date;

    работа с файлами через pathlib, коды выхода: 0 — успех, 1 — файл/папка/права чтения, 2 — ошибка записи, 3 — некорректный JSON/данные;

    вся обработка делегируется в пакет notescli, в main.py только сборка фильтров и вызов классов.
### 3.4. Аргументы CLI

| Аргумент | Короткий | Тип | Назначение |
|---|:---:|---|---|
| `--input` | `-i` | `str` | путь к входному файлу |
| `--output` | `-o` | `str` |путь к выходному JSON (по умолчанию data/output.json) |
| `--mode` | `-m` | `str` | режим работы (`process`/`analyze`/`stats`) |
| `--verbose` | `-v` | флаг |DEBUG-вывод в консоль |
| --tag | — | str | фильтр по тегу|
| --after-date| — | str | дата создания >= YYYY-MM-DD |
| --keyword | — | str | поиск по заголовку/содержимому|
| --sort-date | — | флаг |сортировка по дате создания |
---

## 4. Результаты тестирования

### 4.1. Сводка тестов

| Показатель | Значение |
|---|:---:|
| Всего тестов | 39 |
| Пройдено | 39 |
| Провалено | 0 |
| Покрытие кода | ≥ 98%] |

### 4.2. Вывод запуска тестов

```
python -m pytest tests/ -v
============================== 39 passed in 0.19s ==============================

```

### 4.3. Отчёт о покрытии кода

```
coverage report -m

Name                                   Stmts   Miss  Cover   Missing
--------------------------------------------------------------------
main.py                                  121      2    98%   44, 163
src\notescli\__init__.py                   5      0   100%
src\notescli\analyzers\__init__.py         2      0   100%
src\notescli\analyzers\notebook.py        74      4    95%   26, 53, 57, 84
src\notescli\decorators\__init__.py        2      0   100%
src\notescli\decorators\tools.py          41      0   100%
src\notescli\factories\__init__.py         2      0   100%
src\notescli\factories\transforms.py      28      0   100%
src\notescli\logger.py                    18      0   100%
src\notescli\pipeline\__init__.py          2      0   100%
src\notescli\pipeline\processor.py        18      0   100%
--------------------------------------------------------------------
TOTAL                                    313      6    98%
```

### 4.4. Что покрывают тесты

| Модуль | Количество тестов | Что проверяется |
|---|:---:|---|
| test_factories.py | 10+ |create_tag_filter (совпадение, регистронезависимость, пустой вход), create_date_filter (граница >=, пустой вход), create_keyword_search (поиск в title/content, отсутствие совпадений), create_pipeline (порядок применения, пустой конвейер), параметризованный тест по тегам (@pytest.mark.parametrize) |
| test_decorators.py | 6 | @log_calls (возврат результата + запись в лог через caplog), сохранение __name__/__doc__ (functools.wraps), @count_calls (увеличение счётчика и независимость для двух функций), @retry (успех после падений и проброс исключения после всех попыток), @measure_time (возврат результата, сохранение метаданных, запись в лог)|
| test_analyzers.py| 9 | NoteBook.from_json, from_notes_list, __len__, __getitem__, __iter__, __call__ + обновление _history, __str__ (без object at), find_duplicates, group_by_tags, date_stats, sort_by_date |
|  test_pipeline.py| 3|  NotesPipeline.process (последовательная фильтрация), __len__ и __iter__, пустой конвейер возвращает копию исходного списка|
| test_edge_cases.py | 9 | пустой список заметок, одна заметка, отсутствующий файл (SystemExit(1)), путь к папке (SystemExit(1)), битый JSON (SystemExit(3)), пустой файл ([]), сохранение в output.json, неверный --mode (SystemExit(2) через argparse)|

---
## 5. Результаты профилирования

### 5.1. Профилирование через cProfile

Команда запуска:
```bash
python -m cProfile -s cumulative main.py -i data/values.txt -m process --min-value 10 --max-value 20 --normalize minmax
топ-функций по cumulative time
1.tag_filter('работа')  - 0.0241
2. date_filter('2026-11-01')  - 0.0095
3. keyword_search('код')      -    0.0208
4. NotesPipeline.process      -    0.0403
5. NoteBook.find_duplicates    -   0.0065

### 5.2. Профилирование через timeit

Команда:
```bash
python examples/profile_timeit.py

функция                 время 10000 вызовов     на 1 вызов
range_filter(10, 20)    0.0203                  0.002026
outlier_filter(20)      0.0144                  0.001438
normalizer(minmax)      0.0117                  0.001166
compute_statistics      0.0185                  0.001850
StatsPipeline.process   0.0304                  0.003043
### 5.3. Сравнение режимов работы

| Режим | Время выполнения (сек) |
|---|:---:|
| `process` | 0.169 с. |
| `analyze` | 0.171 с. |
| `stats` | 0.170 с. |

### 5.4. Узкое место и рекомендация по оптимизации
Узкое место: на малом объёме данных основное время тратится на запуск интерпретатора, импорт модулей и argparse, а не на обработку заметок.

Рекомендация:

    1.Для больших файлов читать JSON потоково / по частям.

   2.Кэшировать повторные фильтры через functools.lru_cache.

    3.Для больших списков заранее индексировать заметки по тегам (словарь tag -> list[note]), чтобы фильтр по тегу работал за O(1) по числу заметок

---

## 6. Выводы

### 6.1. Что удалось

Реализована модульная архитектура src/notescli с реэкспортом в __init__.py.

4 фабрики-замыкания, 4 декоратора (включая новый @measure_time), 2 @classmethod, магические методы.

CLI с 3 режимами, фильтрами, --verbose и кодами выхода 0/1/2/3.

Логирование в консоль и data/app.log с уровнями.

39 pytest-тестов, покрытие ≥ 70%.

Проведено профилирование cProfile + timeit, даны рекомендации.

### 6.2. Что не удалось / возникшие трудности

Настройка импортов из src/ при запуске тестов (решено через conftest.py).

Кодировка логов в PowerShell (UTF-8).

### 6.3. Что можно улучшить в будущем
Добавить экспорт в .csv.

CI через GitHub Actions.

Упаковка через pyproject.toml / pip install -e ..

## Приложение А. Примеры запуска

python main.py --help
python main.py -i data/notes.json -m process --tag работа -o data/output.json -v
python main.py -i data/notes.json -m analyze --keyword проект
python main.py -i data/notes.json -m stats
python main.py -i data/notes.json -m process --sort-date -o data/output.json

## Приложение Б. Пример содержимого `data/app.log`

[2026-12-27 ...] [INFO] Запуск notes-cli v1.0.0
[2026-12-27 ...] [INFO] Загружен файл: data\notes.json (4 заметок)
[2026-12-27 ...] [INFO] process: 4 -> 2 заметок
[2026-12-27 ...] [INFO] Результат сохранён: data\output.json (2 заметок)
[2026-12-27 ...] [INFO] Работа завершена

## Приложение В. История коммитов

[вставь вывод git log --oneline --graph --all]


---

*Отчёт подготовлен в рамках итогового проекта курса «Программирование на Python».*

