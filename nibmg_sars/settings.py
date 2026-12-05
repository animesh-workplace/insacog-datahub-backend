import os
from pathlib import Path
from dotenv import load_dotenv

# Build paths inside the project like this: os.path.join(BASE_DIR, ...)
BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / '.env')


def _env_bool(name, default=False):
	val = os.getenv(name)
	if val is None or val == '':
		return default
	return val.strip().lower() in ('1', 'true', 'yes', 'on')


def _normalize_base_url(raw):
	cleaned = (raw or '').strip().lstrip('/')
	if cleaned and not cleaned.endswith('/'):
		cleaned += '/'
	return cleaned


BASE_URL = _normalize_base_url(os.getenv('BASE_URL', 'insacog/'))

# SECURITY WARNING: keep the secret key used in production secret!
SECRET_KEY = os.getenv('SECRET_KEY')

# SECURITY WARNING: don't run with debug turned on in production!
DEBUG = _env_bool('DEBUG', default=False)

ALLOWED_HOSTS = [
	h.strip()
	for h in os.getenv('ALLOWED_HOSTS', 'research.nibmg.ac.in,localhost,127.0.0.1,host.docker.internal,backend,nginx').split(',')
	if h.strip()
]

# Application definition
DEFAULT_APPS = [
	'django.contrib.admin',
	'django.contrib.auth',
	'django.contrib.contenttypes',
	'django.contrib.sessions',
	'django.contrib.messages',
	'django.contrib.staticfiles',
]

THIRD_PARTY_APPS = [
	'corsheaders',
	'django_extensions',
	'rest_framework',
	'rest_framework_swagger',
	'rest_framework.authtoken',
	'django_celery_beat',
	'django_celery_results',
	'celery_progress',
	'channels',
]

LOCAL_APPS = [
	'accounts',
	'sequences',
]

INSTALLED_APPS = DEFAULT_APPS + THIRD_PARTY_APPS + LOCAL_APPS

MIDDLEWARE = [
	'django.middleware.security.SecurityMiddleware',
	'django.contrib.sessions.middleware.SessionMiddleware',
	'corsheaders.middleware.CorsMiddleware',
	'django.middleware.common.CommonMiddleware',
	'django.middleware.csrf.CsrfViewMiddleware',
	'django.contrib.auth.middleware.AuthenticationMiddleware',
	'django.contrib.messages.middleware.MessageMiddleware',
	'django.middleware.clickjacking.XFrameOptionsMiddleware',
]

ROOT_URLCONF = 'nibmg_sars.urls'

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

ASGI_APPLICATION = 'nibmg_sars.asgi.application'

# Channel Layers
CHANNEL_LAYERS = {
	"default": {
		"BACKEND": "channels_redis.core.RedisChannelLayer",
		"CONFIG": {
			"hosts": [(os.getenv('CELERY_BROKER_NAME', 'redis'), int(os.getenv('CELERY_BROKER_PORT', '6379')))],
		},
	},
}

# Database
DATABASES = {
	'default': {
		'ENGINE': 'django.db.backends.sqlite3',
		'NAME': Path(os.getenv('DJANGO_DB_PATH', str(BASE_DIR / 'media' / 'database' / 'db.sqlite3'))),
	}
}

# Password validation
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
LANGUAGE_CODE   = os.getenv('LANGUAGE_CODE', 'en-us')
TIME_ZONE       = os.getenv('TIME_ZONE', 'Asia/Kolkata')
USE_I18N        = _env_bool('USE_I18N', default=True)
USE_L10N        = _env_bool('USE_L10N', default=True)
USE_TZ          = _env_bool('USE_TZ', default=True)

# Static files (CSS, JavaScript, Images)
STATIC_ROOT     = os.path.join(BASE_DIR, 'static')
STATIC_URL      = f"/{BASE_URL}static/"

# Media files (CSS, JavaScript, Images)
MEDIA_ROOT      = os.path.join(BASE_DIR, 'media')
MEDIA_URL       = f"/{BASE_URL}media/"

# Reverse proxy & sub-route cookie scoping
COOKIE_PATH = os.getenv('COOKIE_PATH', f"/{BASE_URL}" if BASE_URL else '/')
COOKIE_SECURE = _env_bool('COOKIE_SECURE', default=not DEBUG)
SESSION_COOKIE_PATH = COOKIE_PATH
CSRF_COOKIE_PATH = COOKIE_PATH
SESSION_COOKIE_SECURE = COOKIE_SECURE
CSRF_COOKIE_SECURE = COOKIE_SECURE
SESSION_COOKIE_HTTPONLY = True
SESSION_COOKIE_SAMESITE = 'Lax'
CSRF_COOKIE_SAMESITE = 'Lax'
SECURE_PROXY_SSL_HEADER = ('HTTP_X_FORWARDED_PROTO', 'https')
USE_X_FORWARDED_HOST = True
CSRF_TRUSTED_ORIGINS = [
	h.strip()
	for h in os.getenv('CSRF_TRUSTED_ORIGINS', 'research.nibmg.ac.in,localhost,127.0.0.1,host.docker.internal').split(',')
	if h.strip()
]

#Test Zone
REMOTE_ROOT     = os.getenv('REMOTE_ROOT')
HOST_ROOT       = os.path.join(BASE_DIR, 'media')

# Authentication user model
AUTH_USER_MODEL = 'accounts.Accounts'

# Default primary key field type
DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'

# Cross Origin Resource Sharing
CORS_ORIGIN_ALLOW_ALL = _env_bool('CORS_ORIGIN_ALLOW_ALL', default=DEBUG)
CORS_ALLOW_CREDENTIALS = True
CORS_ALLOWED_ORIGINS = [
	o.strip()
	for o in os.getenv('CORS_ALLOWED_ORIGINS', 'https://research.nibmg.ac.in').split(',')
	if o.strip()
]

# Celery Settings
CELERY_BROKER_URL           = f"redis://{os.getenv('CELERY_BROKER_NAME', 'redis')}:{os.getenv('CELERY_BROKER_PORT', '6379')}"
CELERY_RESULT_BACKEND       = os.getenv('CELERY_RESULT_BACKEND', 'django-db')
CELERY_ACCEPT_CONTENT       = ['application/json']
CELERY_TASK_SERIALIZER      = 'json'
CELERY_RESULT_SERIALIZER    = 'json'
CELERY_TIMEZONE             = TIME_ZONE

# REST API Settings
from nibmg_sars.rest_configuration.main import *
