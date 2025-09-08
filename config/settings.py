from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent.parent


SECRET_KEY = 'django-insecure-_zw-67c&i_1toyy1p$a@4o*z=db2#fk@h1*h-@*t6_0q!k%+f0'

DEBUG = True

if DEBUG:
    ALLOWED_HOSTS = []
else:
    ALLOWED_HOSTS = ['https://domain.com']
    CSRF_TRUSTED_ORIGINS = ['https://domain.com']

INSTALLED_APPS = [
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
    'django.contrib.humanize',
    'django.contrib.sitemaps',
    # apps
    'accounts',
    'shop',
    'cart',
    'shipping',
    'order',
    'coupon',
    'payment',
    'services',
    'blog',
    # external apps
    'django_celery_beat',
    'django_celery_results',
    'ckeditor',
    'ckeditor_uploader',
    'widget_tweaks',
    'smart_selects',
    'django_filters',
    'jalali_date',
    'django_hide',
    'rest_framework',
    'compressor',
    'django_minify_html',
    'pwa',
]

MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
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
        'DIRS': [BASE_DIR / 'templates'],
        'APP_DIRS': True,
        'OPTIONS': {
            'context_processors': [
                'django.template.context_processors.debug',
                'django.template.context_processors.request',
                'django.contrib.auth.context_processors.auth',
                'django.contrib.messages.context_processors.messages',
                # custom context processors
                'shop.context_processors.categories',
                'cart.context_processors.cart',
                'blog.context_processors.categories',
            ],
        },
    },
]

WSGI_APPLICATION = 'config.wsgi.application'

if DEBUG:
    DATABASES = {
        "default": {
            'ENGINE': 'django.db.backends.postgresql',
            'NAME': 'postgres',
            'USER': 'postgres',
            'PASSWORD': 'postgres',
            "HOST": 'db',
            "PORT": "5432"
        }
    }
else:
    DATABASES = {
        'default': {
            'ENGINE': 'django.db.backends.postgresql',
        }
    }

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

LANGUAGE_CODE = 'fa'

TIME_ZONE = 'Asia/Tehran'

USE_I18N = True

USE_TZ = True

# static files configs
STATIC_URL = '/static/'

STATIC_ROOT = BASE_DIR / 'staticfiles'

STATICFILES_DIRS = [BASE_DIR / 'static']

# media files config
MEDIA_URL = '/media/'
MEDIA_ROOT = BASE_DIR / 'media/'

DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'

# authentication config
AUTH_USER_MODEL = 'accounts.User'
# end authentication config


# ckeditor configs


CKEDITOR_CONFIGS = {
    'default': {
        'toolbar': 'full',
        'skin': 'moono',
        'height': 400,
        'width': '100%',
        'scrollbar': True,
        'allowedContent': True,
        'extraPlugins': ','.join([
            'embed',
            'iframe',
            'codesnippet',
            'div',
            'autolink',
            'autoembed',
            'embedsemantic',
            # 'autogrow',
            'widget',
            'lineutils',
            'clipboard',
            'dialog',
            'dialogui',
            'elementspath',
            'mathjax',
        ]),
    },
}
CKEDITOR_UPLOAD_PATH = 'uploads/'
CKEDITOR_ALLOW_NONIMAGE_FILES = False
CKEDITOR_IMAGE_BACKEND = 'pillow'
CKEDITOR_RESTRICT_BY_USER = True
CKEDITOR_IMAGE_ALLOWED_EXTENSIONS = ['jpg', 'jpeg', 'png', 'gif', 'webp']
# end

# smart select
USE_DJANGO_JQUERY = True

# celery

if DEBUG:
    CELERY_BROKER_URL = 'redis://redis:6379/0'
    CELERY_RESULT_BACKEND = 'django_celery_results.backends.database:DatabaseBackend'

    CELERY_ACCEPT_CONTENT = ['application/json']
    CELERY_TASK_SERIALIZER = 'json'
    CELERY_RESULT_SERIALIZER = 'json'
    CELERY_TIMEZONE = 'Asia/Tehran'

    CELERY_BEAT_SCHEDULER = 'django_celery_beat.schedulers:DatabaseScheduler'

    # caching configs
    CACHES = {
        'default': {
            'BACKEND': 'django.core.cache.backends.redis.RedisCache',
            'LOCATION': 'redis://redis:6379/1'
        }
    }
else:
    CELERY_BROKER_URL = 'redis broker url'
    CELERY_RESULT_BACKEND = 'django_celery_results.backends.database:DatabaseBackend'

    CELERY_ACCEPT_CONTENT = ['application/json']
    CELERY_TASK_SERIALIZER = 'json'
    CELERY_RESULT_SERIALIZER = 'json'
    CELERY_TIMEZONE = 'Asia/Tehran'

    CELERY_BEAT_SCHEDULER = 'django_celery_beat.schedulers:DatabaseScheduler'

    # caching configs
    CACHES = {
        'default': {
            'BACKEND': 'django.core.cache.backends.redis.RedisCache',
            'LOCATION': 'redis location'
        }
    }

ZARINPAL_MERCHANT = 'merchant code'

if DEBUG:
    # debug toolbar
    INSTALLED_APPS += ['debug_toolbar']
    INTERNAL_IPS = [
        "127.0.0.1",
    ]
    DEBUG_TOOLBAR_CONFIG = {
        'SHOW_TOOLBAR_CALLBACK': lambda _request: True
    }
    MIDDLEWARE += ['debug_toolbar.middleware.DebugToolbarMiddleware']
    # end

# ippanel
IPPANEL_API_KEY = 'api key'

SESSION_COOKIE_AGE = 86400  # 24 hour session

# compressor
STATICFILES_FINDERS = (
    'django.contrib.staticfiles.finders.FileSystemFinder',
    'django.contrib.staticfiles.finders.AppDirectoriesFinder',
    'compressor.finders.CompressorFinder',
)

COMPRESS_ENABLED = True
if DEBUG:
    COMPRESS_OFFLINE = True  # development mode / python manage.py compress --force
else:
    COMPRESS_OFFLINE = False  # production mode / python manage.py compress --force

# end compressor


# pwa
PWA_APP_NAME = "App name"
PWA_APP_DESCRIPTION = "Description"
PWA_APP_THEME_COLOR = "#000000"
PWA_APP_BACKGROUND_COLOR = "#ffffff"
PWA_APP_DISPLAY = "standalone"
PWA_APP_SCOPE = "/"
PWA_APP_ORIENTATION = "any"
PWA_APP_START_URL = "/"
PWA_APP_ICONS = [
    {
        "src": "/static/shop/image/logo.png",
        "sizes": "192x192"
    },
    {
        "src": "/static/shop/image/logo.png",
        "sizes": "512x512"
    }
]
PWA_APP_ICONS_APPLE = [
    {
        "src": "/static/shop/image/logo.png",
        "sizes": "192x192"
    },
    {
        "src": "/static/shop/image/logo.png",
        "sizes": "512x512"
    }
]
PWA_SERVICE_WORKER_PATH = BASE_DIR / "static/js/serviceworker.js"
# end pwa
