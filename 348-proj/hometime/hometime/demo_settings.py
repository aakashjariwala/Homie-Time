# Demo mode: the same app on its own SQLite file, filled with made-up people by `seed_demo`.
#   python manage.py migrate --settings=hometime.demo_settings
#   python manage.py seed_demo --settings=hometime.demo_settings
#   python manage.py runserver --settings=hometime.demo_settings
from .settings import *  # noqa: F401,F403

DATABASES = {"default": {"ENGINE": "django.db.backends.sqlite3", "NAME": BASE_DIR / "demo.sqlite3"}}
MEDIA_ROOT = BASE_DIR / "demo-media"

# No live-reload script in demo mode (it keeps a connection open forever).
MIDDLEWARE = [m for m in MIDDLEWARE if "browser_reload" not in m]
