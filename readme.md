# TeamFinder

**TeamFinder** — это веб-платформа, на которой разработчики, дизайнеры и другие специалисты могут находить единомышленников для совместной работы над Pet-проектами. Зарегистрированные пользователи публикуют идеи проектов, ищут команду и откликаются на опубликованные предложения.

Реализован **Вариант 2**: навыки пользователей и фильтрация списка участников по навыкам.

## Возможности

- **Регистрация и аутентификация** — вход по email и паролю, кастомная модель пользователя.
- **Управление проектами** — создание, редактирование, завершение (статусы: открыт / закрыт).
- **Профиль пользователя** — аватар (автогенерация с инициалами через Pillow), описание, телефон, GitHub, навыки.
- **Система навыков (скиллов)** — добавление и удаление навыков без перезагрузки страницы (AJAX), автодополнение при вводе.
- **Фильтрация участников по навыкам** — на странице списка пользователей доступен фильтр по навыкам-тегам (`?skill=<Название>`).
- **Навыки проектов** — к проектам тоже можно привязывать навыки-теги с управлением через AJAX.
- **Участие в проектах** — присоединение/выход из проекта одним кликом.
- **Избранное** — добавление проектов в список избранного.
- **Пагинация** — по 12 элементов на странице (проекты и пользователи).
- **«Поделиться ссылкой»** — копирование ссылки на профиль или проект в буфер обмена.
- **Панель администратора** — Django Admin с расширенными классами администрирования.
- **Демо-данные** — management-команда `seed_demo_data` для наполнения базы тестовыми данными.

## Стек технологий

| Категория | Технология |
|---|---|
| Язык | Python 3.12 |
| Фреймворк | Django 5.2 |
| База данных | PostgreSQL 16 (через `psycopg2-binary`), опционально SQLite |
| Обработка изображений | Pillow 11.3 |
| Конфигурация | python-decouple (`.env`) |
| Контейнеризация | Docker, Docker Compose |
| CI/CD | GitHub Actions |
| Фронтенд | HTML, CSS, JavaScript (без фреймворков), Django Templates |
| Линтер | isort |

## Быстрый запуск через Docker Compose

```bash
# 1. Клонировать репозиторий
git clone <url-репозитория>
cd team-finder-ad-main

# 2. Скопировать файл переменных окружения
cp .env_example .env

# 3. Запустить контейнеры
docker compose up --build
```

После запуска приложение доступно по адресу: **http://localhost:8000/**

> Команда запуска автоматически выполняет миграции и добавляет демонстрационные данные.
> PostgreSQL хранит данные в Docker-volume `postgres_data`, загруженные медиафайлы — в `media_data`.

## Локальный запуск (без web-контейнера)

Можно поднять только PostgreSQL через Docker и запустить Django локально:

```bash
# 1. Скопировать файл переменных окружения
cp .env_example .env

# 2. Поднять БД
docker compose up -d db

# 3. Создать виртуальное окружение и установить зависимости
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt

# 4. Применить миграции и загрузить демо-данные
python manage.py migrate
python manage.py seed_demo_data

# 5. Запустить dev-сервер
python manage.py runserver
```

> **Примечание:** в `.env_example` порт PostgreSQL для локальной машины указан как `5436`, чтобы не конфликтовать с локально установленным PostgreSQL. Внутри Docker Compose web-контейнер подключается к БД по имени сервиса `db` и внутреннему порту `5432`.

## Переменные окружения

Создайте файл `.env` на основе `.env_example`. Описание переменных:

| Переменная | Значение по умолчанию | Описание |
|---|---|---|
| `DJANGO_SECRET_KEY` | `change_for_safety` | Секретный ключ Django. **Обязательно сменить** в продакшене. |
| `DJANGO_DEBUG` | `True` | Режим отладки. В продакшене выставить `False`. |
| `DJANGO_ALLOWED_HOSTS` | `localhost,127.0.0.1,0.0.0.0` | Разрешённые хосты через запятую. |
| `POSTGRES_DB` | `team_finder` | Имя базы данных PostgreSQL. |
| `POSTGRES_USER` | `team_finder` | Пользователь PostgreSQL. |
| `POSTGRES_PASSWORD` | `team_finder` | Пароль PostgreSQL. |
| `POSTGRES_HOST` | `localhost` | Хост БД (внутри Docker: `db`). |
| `POSTGRES_PORT` | `5436` | Порт БД (внутренний: `5432`). |
| `USE_SQLITE` | `False` | Если `True`, использует SQLite вместо PostgreSQL. |

## Демо-аккаунты

Пароль для всех демо-пользователей: **`teamfinder123`**

| Аккаунт | Роль |
|---|---|
| `anna@example.com` | Backend-разработчик (Python, Django, PostgreSQL) |
| `ivan@example.com` | Frontend-разработчик (React, UX) |
| `maria@example.com` | DevOps-инженер (Docker, PostgreSQL) |
| `admin@example.com` | Администратор (доступ к `/admin/`) |

## Структура проекта

```
team-finder-ad-main/
├── core/                       # Общие утилиты (пагинация, валидаторы, хелперы)
│   ├── service.py              #   paginate(), json_payload(), get_or_create_skill()
│   └── validators.py           #   validate_github_url()
│
├── team_finder/                # Конфигурация Django-проекта
│   ├── settings.py             #   Настройки (БД, шаблоны, middleware)
│   ├── urls.py                 #   Корневой URL-конфиг
│   ├── constants.py            #   Все константы проекта
│   ├── wsgi.py / asgi.py       #   Точки входа WSGI/ASGI
│
├── users/                      # Приложение «Пользователи»
│   ├── models.py               #   Модели User и Skill
│   ├── views.py                #   Представления: регистрация, профиль, навыки
│   ├── forms.py                #   Формы: регистрация, вход, редактирование
│   ├── managers.py             #   Кастомный UserManager
│   ├── urls.py                 #   URL-маршруты (10 эндпоинтов)
│   ├── admin.py                #   UserAdmin, SkillAdmin
│   ├── tests.py                #   Тесты (4 метода)
│   └── management/commands/
│       └── seed_demo_data.py   #   Команда загрузки демо-данных
│
├── projects/                   # Приложение «Проекты»
│   ├── models.py               #   Модель Project
│   ├── views.py                #   Представления: CRUD, участие, избранное
│   ├── forms.py                #   Форма создания/редактирования проекта
│   ├── service.py              #   can_manage_project() и хелперы
│   ├── urls.py                 #   URL-маршруты (11 эндпоинтов)
│   ├── admin.py                #   ProjectAdmin
│   └── tests.py                #   Тесты (6 методов)
│
├── templates_var2/             # HTML-шаблоны (Django Templates)
│   ├── base.html               #   Базовый шаблон
│   ├── includes/               #   Переиспользуемые компоненты (header, карточки, SVG-иконки)
│   ├── projects/               #   Шаблоны проектов (список, детали, создание, избранное)
│   └── users/                  #   Шаблоны пользователей (профиль, регистрация, вход)
│
├── static/
│   ├── css/                    # 10 CSS-файлов (base, header, auth, profile, skills и др.)
│   ├── js/                     # JS-модули (header, projects, share, skills, utils)
│   ├── fonts/                  # Шрифт Neue Haas Grotesk Display Pro 75 Bold
│   └── images/                 # Статические изображения
│
├── media/                      # Загруженные файлы (аватары пользователей)
├── docs/                       # Документация проекта
│
├── Dockerfile                  # Docker-образ (python:3.12-slim)
├── docker-compose.yml          # PostgreSQL 16 + Django
├── requirements.txt            # Python-зависимости
├── setup.cfg                   # Конфигурация isort
├── manage.py                   # Точка входа Django
├── .env_example                # Пример переменных окружения
└── .github/workflows/
    └── django.yml              # CI: check + тесты с PostgreSQL
```

## Основные страницы и маршруты

### Проекты (`/projects/`)

| URL | Описание |
|---|---|
| `/projects/list/` | Главная — список проектов с пагинацией по 12 карточек |
| `/projects/create-project/` | Создание проекта (требуется авторизация) |
| `/projects/<id>/` | Детальная страница проекта |
| `/projects/<id>/edit/` | Редактирование проекта (владелец / админ) |
| `/projects/<id>/complete/` | Завершение проекта (POST, владелец / админ) |
| `/projects/<id>/toggle-participate/` | Присоединиться / покинуть проект (JSON API) |
| `/projects/<id>/toggle-favorite/` | Добавить / убрать из избранного (JSON API) |
| `/projects/favorites/` | Список избранных проектов (требуется авторизация) |
| `/projects/<id>/skills/add/` | Добавить навык к проекту (JSON API) |
| `/projects/<id>/skills/<skill_id>/remove/` | Удалить навык у проекта (JSON API) |
| `/projects/skills/?q=<запрос>` | Поиск навыков для автодополнения (JSON API) |

### Пользователи (`/users/`)

| URL | Описание |
|---|---|
| `/users/list/` | Список пользователей с фильтром по навыкам (`?skill=<Название>`) |
| `/users/register/` | Регистрация |
| `/users/login/` | Вход |
| `/users/logout/` | Выход |
| `/users/<id>/` | Публичный профиль пользователя |
| `/users/edit-profile/` | Редактирование своего профиля (требуется авторизация) |
| `/users/change-password/` | Смена пароля (требуется авторизация) |
| `/users/<id>/skills/add/` | Добавить навык пользователю (JSON API, только владелец) |
| `/users/<id>/skills/<skill_id>/remove/` | Удалить навык пользователя (JSON API, только владелец) |
| `/users/skills/?q=<запрос>` | Поиск навыков для автодополнения (JSON API) |

### Администрирование

| URL | Описание |
|---|---|
| `/admin/` | Панель администратора Django |

## Разграничение прав

| Роль | Возможности |
|---|---|
| **Гость** (аноним) | Просмотр проектов, просмотр профилей пользователей, регистрация |
| **Авторизованный пользователь** | Все права гостя + создание/редактирование/завершение своих проектов, участие в проектах, избранное, управление своими навыками |
| **Администратор** | Все права авторизованного + редактирование/удаление любых проектов, управление пользователями через `/admin/` |

## Проверки и тесты

```bash
# Системная проверка Django
python manage.py check

# Запуск тестов
python manage.py test
```

В репозитории настроен **GitHub Actions** (`.github/workflows/django.yml`), который автоматически запускает `check` и тесты с PostgreSQL при каждом push и pull request.

## Автор

[milnaarus](https://github.com/milnaarus)

- GitHub: [https://github.com/milnaarus](https://github.com/milnaarus)
- Email: milnaarus@example.com
