"""Django settings for ieee_cep project."""

import os
import tempfile
from pathlib import Path

import dj_database_url

BASE_DIR = Path(__file__).resolve().parent.parent

# Load local .env file when present (stdlib-only, does not override existing env vars)
_dotenv_path = BASE_DIR / '.env'
if _dotenv_path.is_file():
    for _raw_line in _dotenv_path.read_text(encoding='utf-8').splitlines():
        _line = _raw_line.strip()
        if not _line or _line.startswith('#') or '=' not in _line:
            continue
        _key, _val = _line.split('=', 1)
        _key = _key.strip()
        _val = _val.strip().strip('"').strip("'")
        if _key and _key not in os.environ:
            os.environ[_key] = _val

SECRET_KEY = os.environ.get('DJANGO_SECRET_KEY', 'django-insecure-u)2mz(it+@feq%nzl_ajnw&2y(d1alqw@2v(ny^tw3r1$#e=!i')
DEBUG = os.environ.get('DJANGO_DEBUG', 'False').lower() == 'true'
IS_VERCEL = os.environ.get('VERCEL') == '1'
TMP_DIR = Path(tempfile.gettempdir())


def _split_env_list(var_name, default=''):
    return [item.strip() for item in os.environ.get(var_name, default).split(',') if item.strip()]


ALLOWED_HOSTS = _split_env_list('DJANGO_ALLOWED_HOSTS', '*')
if not ALLOWED_HOSTS:
    ALLOWED_HOSTS = ['*']

if IS_VERCEL:
    vercel_hosts = [
        '.vercel.app',
        os.environ.get('VERCEL_URL', '').strip(),
        os.environ.get('VERCEL_BRANCH_URL', '').strip(),
        os.environ.get('VERCEL_PROJECT_PRODUCTION_URL', '').strip(),
    ]
    for host in vercel_hosts:
        if host and host not in ALLOWED_HOSTS and '*' not in ALLOWED_HOSTS:
            ALLOWED_HOSTS.append(host)

CSRF_TRUSTED_ORIGINS = _split_env_list('DJANGO_CSRF_TRUSTED_ORIGINS')
if IS_VERCEL:
    vercel_origins = ['https://*.vercel.app']
    for env_key in ('VERCEL_URL', 'VERCEL_BRANCH_URL', 'VERCEL_PROJECT_PRODUCTION_URL'):
        raw_host = os.environ.get(env_key, '').strip().removeprefix('https://').removeprefix('http://').rstrip('/')
        if raw_host:
            vercel_origins.append(f'https://{raw_host}')
    for host in ALLOWED_HOSTS:
        if host in ('*', 'localhost', '127.0.0.1', '.vercel.app'):
            continue
        origin_host = f'*{host}' if host.startswith('.') else host
        vercel_origins.append(f'https://{origin_host}')
    for origin in vercel_origins:
        if origin not in CSRF_TRUSTED_ORIGINS:
            CSRF_TRUSTED_ORIGINS.append(origin)

if IS_VERCEL or os.environ.get('DJANGO_BEHIND_PROXY', 'false').lower() == 'true':
    SECURE_PROXY_SSL_HEADER = ('HTTP_X_FORWARDED_PROTO', 'https')
    USE_X_FORWARDED_HOST = True

INSTALLED_APPS = [
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
    'django_cleanup.apps.CleanupConfig',
    'web',
]

MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    'whitenoise.middleware.WhiteNoiseMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
]

ROOT_URLCONF = 'ieee_cep.urls'

TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [BASE_DIR / 'templates'],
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

WSGI_APPLICATION = 'ieee_cep.wsgi.application'

# Prefer DATABASE_URL / POSTGRES_URL (e.g. Neon, Supabase, Vercel Postgres) when provided.
# Otherwise fall back to DB_ENGINE/DB_NAME or ephemeral SQLite in temp dir on Vercel.
_database_url = (os.environ.get('DATABASE_URL') or os.environ.get('POSTGRES_URL') or '').strip()
if _database_url:
    DATABASES = {
        'default': dj_database_url.parse(
            _database_url,
            conn_max_age=0 if IS_VERCEL else 600,
            ssl_require=IS_VERCEL and _database_url.startswith(('postgres://', 'postgresql://')),
        )
    }
else:
    _default_db_name = str(TMP_DIR / 'ieeesite.sqlite3') if IS_VERCEL else str(BASE_DIR / 'db.sqlite3')
    DATABASES = {
        'default': {
            'ENGINE': os.environ.get('DB_ENGINE', 'django.db.backends.sqlite3'),
            'NAME': os.environ.get('DB_NAME', _default_db_name),
        }
    }

AUTH_PASSWORD_VALIDATORS = [
    {'NAME': 'django.contrib.auth.password_validation.UserAttributeSimilarityValidator'},
    {'NAME': 'django.contrib.auth.password_validation.MinimumLengthValidator'},
    {'NAME': 'django.contrib.auth.password_validation.CommonPasswordValidator'},
    {'NAME': 'django.contrib.auth.password_validation.NumericPasswordValidator'},
]

LANGUAGE_CODE = 'en-us'
TIME_ZONE = os.environ.get('DJANGO_TIME_ZONE', 'Asia/Kolkata')
USE_I18N = True
USE_TZ = True

STATIC_URL = '/static/'
# App static files live in web/static (picked up by AppDirectoriesFinder).
STATICFILES_DIRS = []
STATIC_ROOT = Path(os.environ.get('DJANGO_STATIC_ROOT', BASE_DIR / 'staticfiles'))

MEDIA_ROOT = Path(os.environ.get('DJANGO_MEDIA_ROOT', TMP_DIR / 'ieeesite-media' if IS_VERCEL else BASE_DIR / 'media'))
MEDIA_URL = '/media/'
DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'

STORAGES = {
    'default': {
        'BACKEND': 'django.core.files.storage.FileSystemStorage',
    },
    'staticfiles': {
        'BACKEND': 'whitenoise.storage.CompressedStaticFilesStorage',
    },
}

SERVE_MEDIA = os.environ.get('DJANGO_SERVE_MEDIA', 'true' if IS_VERCEL else 'False').lower() == 'true'

# Joint Sanity CMS configuration (shared with IHRD CE Poonjar website)
SANITY_PROJECT_ID = os.environ.get('SANITY_PROJECT_ID', '').strip()
SANITY_DATASET = os.environ.get('SANITY_DATASET', 'production').strip() or 'production'
SANITY_API_VERSION = os.environ.get('SANITY_API_VERSION', '2025-02-19').strip() or '2025-02-19'
SANITY_API_TOKEN = os.environ.get('SANITY_API_TOKEN', '').strip()
SANITY_USE_CDN = os.environ.get('SANITY_USE_CDN', 'false').lower() == 'true'
SANITY_CACHE_TTL = int(os.environ.get('SANITY_CACHE_TTL', '0' if DEBUG else '5'))

if IS_VERCEL:
    MEDIA_ROOT.mkdir(parents=True, exist_ok=True)
