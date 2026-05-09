настраиваем виртуальное окружение для защиты от конфрактации версий python изолируя проект
python3 -m venv .venv
source .venv/bin/activate

устанавливаем django в наш проект и инициализируем его
pip install django
django-admin startproject name_project .

для проверки установки запускаем тестовый прогон сервера
python manage.py runserver

создаем примерную архитектуру нашего будущего приложения
my_project/                      # корень проекта (создаётся через django-admin startproject)
|--- manage.py                   # создастся при инициализации проекта
|--- conf_project/               # конфигурация проекта в которой будем работать со сторонними со всеми файлами проекта
|   |--- __init__.py
|   |---settings.py              # содержит в себе настройки проекта
|   |--- urls.py                 
|   |--- wsgi.py
|   |--- asgi.py
|                               
|--- apps/                      # все самописные приложения
|   |--- __init__.py
|   |--- users/                  # приложение для пользователей и аутентификации
|   |--- permissions/            # приложение для системы прав доступа
|   |--- business/               # приложение для мок-объектов (товары, заказы)
|--- db.sqlite3
|--- .venv


создаем  endpoints для нашего проекта 
python manage.py startapp users apps/users
python manage.py startapp permissions apps/permissions
python manage.py startapp business apps/business