# Django + Stripe test task

Реализация тестового задания на Django с интеграцией Stripe Checkout и дополнительными бонусными пунктами.

## Что реализовано

- Django-модель `Item` с полями `name`, `description`, `price`, `currency`
- `GET /item/{id}`: HTML-страница товара с кнопкой Buy
- `GET /buy/{id}`: создание `Stripe Checkout Session` и возврат `session.id`
- Django Admin для всех моделей
- `Order` с несколькими `Item` и оплатой корзины через Stripe
- `Discount` и `Tax` для `Order` с передачей в Stripe Checkout
- Поддержка двух валют (`usd`, `eur`) и двух Stripe keypair
- Бонус: endpoint с `Payment Intent` — `GET /buy-intent/{id}`
- Docker + docker-compose
- Настройки через environment variables
- Конфиг для бесплатного деплоя на Render

## Стек

- Python 3.11
- Django 5
- stripe-python
- gunicorn
- whitenoise

## Локальный запуск

1. Клонировать репозиторий.
2. Создать `.env` на основе `.env.example`.
3. Заполнить Stripe ключи:
   - `STRIPE_SECRET_KEY_USD`, `STRIPE_PUBLISHABLE_KEY_USD`
   - `STRIPE_SECRET_KEY_EUR`, `STRIPE_PUBLISHABLE_KEY_EUR`
4. Установить зависимости:

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

5. Выполнить миграции и загрузить демо-данные:

```bash
python manage.py migrate
python manage.py seed_demo
```

6. Запустить сервер:

```bash
python manage.py runserver
```

## Docker запуск

```bash
docker compose up --build
```

## Эндпоинты

- `GET /item/1` — страница товара с кнопкой оплаты
- `GET /buy/1` — получить Stripe Session ID
- `GET /order/1` — страница заказа
- `GET /buy-order/1` — получить Stripe Session ID для заказа
- `GET /buy-intent/1` — получить `client_secret` Payment Intent
- `GET /admin` — Django admin

## Демо-доступ в админку

- Логин: `admin`
- Пароль: `admin12345`

## Деплой на Render (free)

1. Создать новый Web Service из GitHub-репозитория.
2. Build Command:

```bash
pip install -r requirements.txt && python manage.py collectstatic --noinput && python manage.py migrate && python manage.py seed_demo
```

3. Start Command:

```bash
gunicorn config.wsgi:application --bind 0.0.0.0:$PORT
```

4. Добавить переменные окружения из `.env.example` и поставить production Stripe test keys.
5. После деплоя проверить:
   - `/item/1`
   - `/admin`
