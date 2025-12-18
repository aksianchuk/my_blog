# My blog

**My blog** - это современный блог на фреймворке Django с интерфейсом, созданным с нуля с помощью Bootstrap.

![Главная страница блога My blog](screenshot.png)

Основные возможности:
- Регистрация с подтверждением по Email
- Смена пароля
- Смена Email с подтверждением
- Создание, редактирование, удаление, скрытие и отложенная публикация постов (только для суперпользователя)
- Комментирование постов
- Скрытие и удаление чужих комментариев (только для суперпользователя)
- Управление категориями постов (только для суперпользователя)
- Фильтрация постов по категориям
- Профили пользователей
- Поиск по постам
- Кэширование категорий
- Административная панель Django для управления пользователями и контентом

Проект состоит из трех Docker-контейнеров:
- nginx - прокси-сервер;
- backend - Django-приложение;
- db - база данных.

Проект покрыт тестами с использованием pytest и pytest-django, покрытие около 98%.

## Оглавление

- [Технологии](#технологии)
- [Установка и запуск](#установка-и-запуск)
- [Тестирование](#тестирование)
- [Автор](#автор)


## Технологии

- Python 3.13
- Django 5.2.8
- PostgreSQL 18
- Bootstrap 5.3.8
- django-bootstrap5
- Pillow
- pytest
- pytest-django
- coverage
- python-dotenv
- gunicorn
- Docker
- Nginx

## Установка и запуск
### Локальная разработка
```
git clone https://github.com/aksianchuk/my_blog.git
cd my_blog
cp .env.example .env # Создайте и укажите настройки
docker-compose up -d
docker compose exec backend python manage.py migrate
docker-compose exec backend python manage.py createsuperuser
```
Проект будет доступен по адресу:  
http://localhost:8000

**Примечание:** создайте хотя бы одну категорию через [административную панель](http://localhost:8000/admin/) для публикации постов.

### Продакшн
```
git clone https://github.com/aksianchuk/my_blog.git
cd my_blog
cp .env.example .env # Создайте и укажите настройки
docker-compose -f docker-compose.production.yml up -d
docker compose -f docker-compose.production.yml exec backend python manage.py migrate
docker compose -f docker-compose.production.yml exec backend python manage.py collectstatic
docker compose -f docker-compose.production.yml exec backend python manage.py createsuperuser
```
Проект будет доступен по адресу вашего сервера.  

**Примечание:** рекомендуется использовать nginx как обратный прокси перед Gunicorn.

## Тестирование
### Локальная разработка
```
docker compose exec backend coverage run -m pytest
docker compose exec backend coverage report
```

### Продакшн
```
docker compose -f docker-compose.production.yml exec backend coverage run -m pytest
docker compose -f docker-compose.production.yml exec backend coverage report
```

## Автор
https://github.com/aksianchuk (Никита Оксенчук)