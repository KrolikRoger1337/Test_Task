Стек технологий:

Django 5.x — веб-фреймворк
Django REST Framework — создание API
JWT (PyJWT) — токены аутентификации
bcrypt — хеширование паролей
SQLite (разработка) / PostgreSQL (продакшен)

Модули системы:

1. Модуль users — управление пользователями
Назначение: Регистрация, аутентификация, управление профилем.

Что содержит:

Файл	           Что делает
models.py	       Модели User (кастомный пользователь с email) и RefreshToken
views.py	       API для регистрации, логина, логаута, профиля
serializers.py	   Преобразование данных пользователя в JSON и обратно
middleware.py	   JWT-аутентификация для каждого запроса
urls.py	           Маршруты для аутентификации

Ключевые функции:
- Хеширование паролей через bcrypt
- Генерация JWT access (1 час) и refresh (30 дней) токенов
- Мягкое удаление аккаунта (is_active=False)
- Автоматическая привязка пользователя к запросу через middleware

2. Модуль permissions — разграничение прав, управление ролями и правилами доступа к ресурсам.

Что содержит:

Файл	                                    Что делает
models.py	                                Роли (Role), правила доступа (AccessRolesRule)
permissions.py	                            Кастомный permission класс для проверки прав
management/commands/seed_permissions.py	    Заполнение БД тестовыми ролями

Схема прав:
admin — полный доступ ко всем ресурсам
manager — управление товарами и заказами
user — работа только со своими данными
guest — только чтение публичных данных

3. Модуль business — бизнес-логика.

Что содержит:

Файл	        Что делает
models.py	    Товары (Product) и заказы (Order)
views.py	    API для работы с товарами и заказами
urls.py	    Маршруты бизнес-эндпоинтов

Бизнес-правила:
- Товары могут создавать только администраторы
- Заказы создают авторизованные пользователи
- При заказе автоматически уменьшается количество на складе
- Пользователь видит только свои заказы

База данных:

Пользователи

users (
    id SERIAL PRIMARY KEY,
    email VARCHAR(254) UNIQUE,
    password_hash VARCHAR(128),
    first_name, last_name, patronymic,
    is_active BOOLEAN,
    created_at, updated_at
)

Refresh токены

refresh_tokens (
    id SERIAL PRIMARY KEY,
    user_id FK → users.id,
    token VARCHAR(500) UNIQUE,
    expires_at TIMESTAMP
)

Роли

roles (
    id SERIAL PRIMARY KEY,
    name VARCHAR(50) UNIQUE,  -- admin, manager, user, guest
    description TEXT
)

Назначение ролей пользователям

user_roles (
    user_id FK → users.id,
    role_id FK → roles.id
)

Бизнес-элементы (ресурсы)

business_elements (
    id SERIAL PRIMARY KEY,
    name VARCHAR(100) UNIQUE,  -- users, products, orders
    description TEXT
)

Правила доступа

access_roles_rules (
    role_id FK → roles.id,
    element_id FK → business_elements.id,
    read_own, read_all,
    create_own,
    update_own, update_all,
    delete_own, delete_all
)

Товары

products (
    id SERIAL PRIMARY KEY,
    name, price, stock,
    created_by FK → users.id,
    created_at, updated_at
)

Заказы

orders (
    id SERIAL PRIMARY KEY,
    user_id FK → users.id,
    product_id FK → products.id,
    quantity, total,
    status (pending/completed/cancelled),
    created_at
)

Связи таблиц:

users:   - refresh_tokens (один ко многим)
         - user_roles (один ко многим)
         - products (как created_by)
         - orders (как user)

roles:   - user_roles (один ко многим)
         - access_roles_rules (один ко многим)

business_elements & roles: - access_roles_rules (многие ко многим)


products:  - orders (один ко многим)
           - users (связь с created_by)

API Эндпоинты:

Метод	    URL	Описание	                Доступ
POST	    /api/auth/register/         	Регистрация	Все
POST	    /api/auth/login/	            Вход в систему	Все
POST	    /api/auth/logout/	            Выход	Авторизованные
GET	        /api/auth/profile/	            Получить профиль	Авторизованные
PUT	        /api/auth/profile/	            Обновить профиль	Авторизованные
DELETE	    /api/auth/profile/	            Удалить аккаунт	Авторизованные
GET	        /api/business/products/	        Список товаров	Авторизованные
POST	    /api/business/products/create/	Создать товар	Только администратор
GET	        /api/business/orders/	        Мои заказы	Авторизованные
POST	    /api/business/orders/create/	Создать заказ	Авторизованные
GET	        /api/business/admin-only/	    Статистика	Только администратор

Проверка работоспособности:

(не забудьте о вводимых данных, все тесты условные, при создании администриатора, гостя и любого другого польтзователя 
подставляйте в тестовые варианты свои исходные данные, чтобы не было ошибок по неправильному email или  password)
- Оформление заказа покупателем

# 1. Регистрация
curl -X POST http://127.0.0.1:8000/api/auth/register/ \
  -H "Content-Type: application/json" \
  -d '{"email":"john@example.com","password":"123456","password2":"123456"}'

# 2. Вход (сохраняем токен)
TOKEN=$(curl -s -X POST http://127.0.0.1:8000/api/auth/login/ \
  -H "Content-Type: application/json" \
  -d '{"email":"john@example.com","password":"123456"}' \
  | grep -o '"access_token":"[^"]*"' | cut -d'"' -f4)

# 3. Просмотр товаров
curl -X GET http://127.0.0.1:8000/api/business/products/ \
  -H "Authorization: Bearer $TOKEN"

# 4. Создание заказа
curl -X POST http://127.0.0.1:8000/api/business/orders/create/ \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"product_id":1,"quantity":2}'

# 5. Проверка заказов
curl -X GET http://127.0.0.1:8000/api/business/orders/ \
  -H "Authorization: Bearer $TOKEN"

- Добавление администратором товара в базу данных

# 1. Вход администратора
TOKEN_ADMIN=$(curl -s -X POST http://127.0.0.1:8000/api/auth/login/ \
  -H "Content-Type: application/json" \
  -d '{"email":"admin@example.com","password":"admin123"}' \
  | grep -o '"access_token":"[^"]*"' | cut -d'"' -f4)

# 2. Создание товара
curl -X POST http://127.0.0.1:8000/api/business/products/create/ \
  -H "Authorization: Bearer $TOKEN_ADMIN" \
  -H "Content-Type: application/json" \
  -d '{"name":"Новый товар","price":1500,"stock":10}'

# 3. Просмотр статистики
curl -X GET http://127.0.0.1:8000/api/business/admin-only/ \
  -H "Authorization: Bearer $TOKEN_ADMIN"

- Проверка защиты и ответа на ошибки

# 1. Доступ без токена (должен вернуть 401)
curl -X GET http://127.0.0.1:8000/api/business/products/

# 2. Доступ с неверным токеном (401)
curl -X GET http://127.0.0.1:8000/api/business/products/ \
  -H "Authorization: Bearer invalid_token"

# 3. Обычный пользователь пытается создать товар (403)
curl -X POST http://127.0.0.1:8000/api/business/products/create/ \
  -H "Authorization: Bearer $TOKEN_USER" \
  -H "Content-Type: application/json" \
  -d '{"name":"Тест","price":100}'

# 4. Администратор создаёт товар (201)
curl -X POST http://127.0.0.1:8000/api/business/products/create/ \
  -H "Authorization: Bearer $TOKEN_ADMIN" \
  -H "Content-Type: application/json" \
  -d '{"name":"Товар","price":100}'
