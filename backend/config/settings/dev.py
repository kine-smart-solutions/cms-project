from .base import *  # noqa

DEBUG = True
SECURE_SSL_REDIRECT = False
SESSION_COOKIE_SECURE = False
CSRF_COOKIE_SECURE = False
CELERY_TASK_ALWAYS_EAGER = True  # run contact-form emails synchronously in dev

# Django >= 4.1 wraps template loaders in the cached loader even when DEBUG is
# True, which caches both hits and misses -- so an edited template, or a newly
# added templates/<schema>/ override, would not show up until a restart. Per-
# client template design is the main dev loop here, so turn caching off.
TEMPLATES[0]["APP_DIRS"] = False  # noqa: F405
TEMPLATES[0]["OPTIONS"]["loaders"] = [  # noqa: F405
    "django.template.loaders.filesystem.Loader",
    "django.template.loaders.app_directories.Loader",
]
