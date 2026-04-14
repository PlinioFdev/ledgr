from .base import *

DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.postgresql",
        "NAME": "ledgr_test",
        "USER": env("POSTGRES_USER", default="ledgr"),
        "PASSWORD": env("POSTGRES_PASSWORD", default="ledgr"),
        "HOST": env("DB_HOST", default="localhost"),
        "PORT": "5432",
    }
}

CELERY_TASK_ALWAYS_EAGER = True
CELERY_TASK_EAGER_PROPAGATES = True

CHANNEL_LAYERS = {
    "default": {"BACKEND": "channels.layers.InMemoryChannelLayer"}
}

PASSWORD_HASHERS = ["django.contrib.auth.hashers.MD5PasswordHasher"]
DEFAULT_FILE_STORAGE = "django.core.files.storage.FileSystemStorage"
