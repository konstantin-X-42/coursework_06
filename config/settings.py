import os
from pathlib import Path
from dotenv import load_dotenv
from datetime import timedelta

BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / '.env')

SECRET_KEY = os.getenv('SECRET_KEY')

DEBUG = os.getenv('DEBUG', 'False') == 'True'

# 06-К Разрешаем хосты из переменной окружения для безопасного деплоя на сервер
ALLOWED_HOSTS = os.getenv('ALLOWED_HOSTS', '127.0.0.1,localhost').split(',')

INSTALLED_APPS = [
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',

    # Сторонние библиотеки
    'rest_framework',
    'rest_framework_simplejwt',
    'corsheaders',
    'drf_yasg',
    'django_celery_beat',

    # Мои приложения
    'users',
    'habits',
]

MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    'corsheaders.middleware.CorsMiddleware',  # <-- Добавил для работы CORS
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
]

ROOT_URLCONF = 'config.urls'

TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [],
        'APP_DIRS': True,
        'OPTIONS': {
            'context_processors': [
                'django.template.context_processors.request',
                'django.contrib.auth.context_processors.auth',
                'django.contrib.messages.context_processors.messages',
            ],
        },
    },
]

WSGI_APPLICATION = 'config.wsgi.application'


# 06-К Определяем, запущено ли приложение внутри Docker-контейнера (по наличию системного файла /.dockerenv)
IS_DOCKER = os.path.exists('/.dockerenv')

# 06-К Подключаем PostgreSQL: в Docker используем хост 'db' и порт 5432, а локально на ПК — '127.0.0.1' и порт 5433
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.postgresql',  # БЗ PostgresSQL
        'NAME': os.getenv('DATABASE_NAME') or os.getenv('NAME'),  # импорт из .env
        'USER': os.getenv('DATABASE_USER') or os.getenv('USER'),  # импорт из .env
        'PASSWORD': os.getenv('DATABASE_PASSWORD') or os.getenv('PASSWORD'),  # импорт из .env
        'HOST': (os.getenv('DATABASE_HOST') or os.getenv('HOST')) if IS_DOCKER else '127.0.0.1',  # импорт из .env
        'PORT': os.getenv('DATABASE_PORT') or os.getenv('PORT') or '5432',  # импорт из .env
        # 'HOST': (os.getenv('DATABASE_HOST') or os.getenv('HOST')) if IS_DOCKER else '127.0.0.1',  # импорт из .env
        # 'PORT': (os.getenv('DATABASE_PORT') or os.getenv('PORT')) if IS_DOCKER else '5433',  # импорт из .env
    }
}

# DATABASES = {
#     'default': {
#         'ENGINE': 'django.db.backends.postgresql',  # БЗ PostgresSQL
#         'NAME': os.getenv('DATABASE_NAME') or os.getenv('NAME'),  # импорт из .env
#         'USER': os.getenv('DATABASE_USER') or os.getenv('USER'),  # импорт из .env
#         'PASSWORD': os.getenv('DATABASE_PASSWORD') or os.getenv('PASSWORD'),  # импорт из .env
#         'HOST': os.getenv('DATABASE_HOST') or os.getenv('HOST'),  # импорт из .env
#         'PORT': os.getenv('DATABASE_PORT') or os.getenv('PORT'),  # импорт из .env
#     }
# }

AUTH_PASSWORD_VALIDATORS = [
    {
        'NAME': 'django.contrib.auth.password_validation.UserAttributeSimilarityValidator',
    },
    {
        'NAME': 'django.contrib.auth.password_validation.MinimumLengthValidator',
    },
    {
        'NAME': 'django.contrib.auth.password_validation.CommonPasswordValidator',
    },
    {
        'NAME': 'django.contrib.auth.password_validation.NumericPasswordValidator',
    },
]

LANGUAGE_CODE = 'en-us'

# часовой пояс
TIME_ZONE = 'Europe/Moscow'

USE_I18N = True

USE_TZ = True

# 06-К Указываем директорию для сбора всех статических файлов (для отдачи через Nginx)
STATIC_URL = '/static/'
STATIC_ROOT = BASE_DIR / 'staticfiles'

MAILERS = {
    'default': {
        'BACKEND': 'django.core.mail.backends.console.EmailBackend',
    },
}

# Указываем кастомную модель пользователя
AUTH_USER_MODEL = 'users.User'

# Настройки Django REST Framework
REST_FRAMEWORK = {
    'DEFAULT_AUTHENTICATION_CLASSES': (
        'rest_framework_simplejwt.authentication.JWTAuthentication',
    ),
    'DEFAULT_PERMISSION_CLASSES': [
        'rest_framework.permissions.IsAuthenticated',  # По умолчанию закрываем все эндпоинты
    ]
}

# Настройки CORS
CORS_ALLOWED_ORIGINS = os.getenv(
    'CORS_ALLOWED_ORIGINS',
    'http://127.0.0.1:8000,http://localhost:8000'
).split(',')


# # Настройки Celery и Redis
# 06-К Настраиваем брокер Redis для Celery: внутри Docker используем сервис 'redis', а локально на ПК — '127.0.0.1'
CELERY_BROKER_URL = os.getenv('CELERY_BROKER_URL') if IS_DOCKER else 'redis://127.0.0.1:6379/0'
CELERY_RESULT_BACKEND = os.getenv('CELERY_RESULT_BACKEND') if IS_DOCKER else 'redis://127.0.0.1:6379/0'
# CELERY_BROKER_URL = os.getenv('CELERY_BROKER_URL', 'redis://127.0.0.1:6379/0')
# CELERY_RESULT_BACKEND = os.getenv('CELERY_RESULT_BACKEND', 'redis://127.0.0.1:6379/0')
CELERY_TIMEZONE = TIME_ZONE
CELERY_TASK_TRACK_STARTED = True
CELERY_TASK_TIME_LIMIT = 30 * 60

# Периодическая задача: проверка привычек каждую минуту
CELERY_BEAT_SCHEDULE = {
    'send-habit-reminders-every-minute': {
        'task': 'habits.tasks.send_habit_reminders',
        'schedule': timedelta(minutes=1),
    },
}

SIMPLE_JWT = {
    'ACCESS_TOKEN_LIFETIME': timedelta(days=1),
    'REFRESH_TOKEN_LIFETIME': timedelta(days=7),
}


# Настройки Telegram
TELEGRAM_BOT_TOKEN = os.getenv('TELEGRAM_BOT_TOKEN')

SWAGGER_SETTINGS = {
    'SECURITY_DEFINITIONS': {
        'Bearer': {
            'type': 'apiKey',
            'name': 'Authorization',
            'in': 'header',
            'description': 'Введите токен в формате: Bearer <ваш_access_токен>'
        }
    },
    'USE_SESSION_AUTH': False,
}
