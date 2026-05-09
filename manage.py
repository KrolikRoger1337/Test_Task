#!/usr/bin/env python
"""Django's command-line utility for administrative tasks."""
import os
import sys

# создаем функцию для запуска проекта
def main():
    """Run administrative tasks."""
    os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'myproject.settings')
    # описываем блок try в котором контролируем ошибку при запуске приложения
    try:
        from django.core.management import execute_from_command_line
    except ImportError as exc:
        raise ImportError(
            "Couldn't import Django. Are you sure it's installed and "
            "available on your PYTHONPATH environment variable? Did you "
            "forget to activate a virtual environment?"
        ) from exc
    execute_from_command_line(sys.argv)

# описываем стандартный вызов функции через свойство файла __name__ для запуска основного файла, 
# который запускает все приложение
if __name__ == '__main__':
    main()
