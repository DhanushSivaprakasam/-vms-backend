import os
from pathlib import Path
from dotenv import load_dotenv
from decouple import config
from datetime import timedelta

# Build paths inside the project like this: BASE_DIR / 'subdir'.
BASE_DIR = Path(__file__).resolve().parent.parent

# Load environment variables from .env file
load_dotenv(BASE_DIR / '.env')

# SECURITY WARNING: keep the secret key used in production secret!
SECRET_KEY = os.getenv('SECRET_KEY', 'django-insecure-prod-ready-vms-key-2026-06-06')

# SECURITY WARNING: don't run with debug turned on in production!
DEBUG = os.getenv('DEBUG', 'True').lower() in ('true', '1', 't')

ALLOWED_HOSTS = os.getenv('ALLOWED_HOSTS', '*').split(',')

# Application definition
INSTALLED_APPS = [
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
    'django_extensions',
    'rest_framework',
    'django_filters',
    'rest_framework_simplejwt.token_blacklist',
    "corsheaders",
    'drf_spectacular',
    
    # Enterprise Modules
    'core.apps.CoreConfig',
    'organization.apps.OrganizationConfig',
    'accounts.apps.AccountsConfig',
    'visitors.apps.VisitorsConfig',
    'visits.apps.VisitsConfig',
    'passes.apps.PassesConfig',
    'notifications.apps.NotificationsConfig',
    'audit.apps.AuditConfig',
]

REST_FRAMEWORK = {
   
    "DEFAULT_AUTHENTICATION_CLASSES": (
        "rest_framework_simplejwt.authentication.JWTAuthentication",
    ),
    'DEFAULT_FILTER_BACKENDS': [
        'django_filters.rest_framework.DjangoFilterBackend',
    ],

    'DEFAULT_PAGINATION_CLASS':
        'rest_framework.pagination.PageNumberPagination',

    'PAGE_SIZE': 10,
    'DEFAULT_SCHEMA_CLASS': 'drf_spectacular.openapi.AutoSchema',
}

SIMPLE_JWT = {
    'ACCESS_TOKEN_LIFETIME': timedelta(minutes=60),
    'REFRESH_TOKEN_LIFETIME': timedelta(days=1),
    "USER_ID_FIELD": "user_id",
    "USER_ID_CLAIM": "user_id",
}

MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
    "corsheaders.middleware.CorsMiddleware",
    "django.middleware.common.CommonMiddleware"
]

ROOT_URLCONF = 'visitor_management_system.urls'

TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [],
        'APP_DIRS': True,
        'OPTIONS': {
            'context_processors': [
                'django.template.context_processors.debug',
                'django.template.context_processors.request',
                'django.contrib.auth.context_processors.auth',
                'django.contrib.messages.context_processors.messages',
            ],
        },
    },
]

WSGI_APPLICATION = 'visitor_management_system.wsgi.application'
ASGI_APPLICATION = 'visitor_management_system.asgi.application'

# Database
# https://docs.djangoproject.com/en/5.0/ref/settings/#databases
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.postgresql',
        'NAME': config('DB_NAME'),
        'USER': config('DB_USER'),
        'PASSWORD': config('DB_PASSWORD'),
        'HOST': config('DB_HOST', default='localhost'),
        'PORT': config('DB_PORT', default='5432'),
    }
}

# Custom User Model
AUTH_USER_MODEL = 'accounts.User'

from datetime import timedelta





# Password validation
# https://docs.djangoproject.com/en/5.0/ref/settings/#auth-password-validators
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

# Internationalization
# https://docs.djangoproject.com/en/5.0/topics/i18n/
LANGUAGE_CODE = 'en-us'
TIME_ZONE = 'UTC'
USE_I18N = True
USE_TZ = True

# Static files (CSS, JavaScript, Images)
# https://docs.djangoproject.com/en/5.0/howto/static-files/
STATIC_URL = 'static/'
STATIC_ROOT = BASE_DIR / 'staticfiles'

# Default primary key field type
# https://docs.djangoproject.com/en/5.0/ref/settings/#default-auto-field
DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'

ALLOWED_HOSTS = [
    "localhost",
    "127.0.0.1",
    "192.168.1.55",
    "192.168.1.57",
    "192.168.29.173",
    "192.168.1.33",
    "192.168.1.42",
    "192.168.1.84"


]

CORS_ALLOWED_ORIGINS = [
    "http://localhost:3000",
    "http://127.0.0.1:3000",
    "https://your-frontend-domain.com",
    "http://localhost:5173",
    "http://localhost:5176",
    "http://localhost:5175",
    "http://localhost:5177",
    "http://localhost:5174",


]


SPECTACULAR_SETTINGS = {
    'TITLE': 'Visitor Management System API',
    'DESCRIPTION': 'API Documentation for VMS',
    'VERSION': '1.0.0',
}



SPECTACULAR_SETTINGS = {
    'TITLE': 'Visitor Management System API',
    'DESCRIPTION': 'API Documentation for VMS',
    'VERSION': '1.0.0',
}



# Redis Cache (for OTP storage)
#Email settings for notification

EMAIL_BACKEND = "django.core.mail.backends.smtp.EmailBackend"

EMAIL_HOST = "smtp.gmail.com"
EMAIL_PORT = 587
EMAIL_USE_TLS = True

EMAIL_HOST_USER = "vigneshsiva9168@gmail.com"
EMAIL_HOST_PASSWORD = "nbxzrmzkypoczohd"

DEFAULT_FROM_EMAIL = EMAIL_HOST_USER



CACHES = {
    "default": {
        "BACKEND": "django_redis.cache.RedisCache",
        "LOCATION": "redis://127.0.0.1:6379/1",
        "OPTIONS": {
            "CLIENT_CLASS": "django_redis.client.DefaultClient",
            "CONNECTION_POOL_KWARGS": {
                "health_check_interval": 0
            },
            "REDIS_CLIENT_KWARGS": {
                "health_check_interval": 0
            }
        }
    }
}
# CACHES = {
#     "default": {
#         "BACKEND": "django.core.cache.backends.locmem.LocMemCache",
#     }
# }

# # Email SMTP (Gmail)
# EMAIL_BACKEND = 'django.core.mail.backends.smtp.EmailBackend'
# EMAIL_HOST = 'smtp.gmail.com'
# EMAIL_PORT = 587
# EMAIL_USE_TLS = True
# EMAIL_HOST_USER = 'sathyavinayagam3077@gmail.com'        # ← put your Gmail here
# EMAIL_HOST_PASSWORD = 'qgrd sxfi ijrt dqpj'                      # ← put your Gmail App Password here
# DEFAULT_FROM_EMAIL = 'sathyavinayagam3077@gmail.com'     # ← same Gmail
# # EMAIL_BACKEND = 'django.core.mail.backends.console.EmailBackend'


# Email SMTP (Gmail)
EMAIL_BACKEND = 'django.core.mail.backends.smtp.EmailBackend'
EMAIL_HOST = 'smtp.gmail.com'
EMAIL_PORT = 587
EMAIL_USE_TLS = True
EMAIL_HOST_USER = 'sathyavinayagam3077@gmail.com'        # ← put your Gmail here
EMAIL_HOST_PASSWORD = 'qgrd sxfi ijrt dqpj'              # ← put your Gmail App Password here
DEFAULT_FROM_EMAIL = 'sathyavinayagam3077@gmail.com'     # ← same Gmail
# EMAIL_BACKEND = 'django.core.mail.backends.console.EmailBackend'

# OTP Expiry
OTP_EXPIRY_SECONDS = 300  # 5 minutes

