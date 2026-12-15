#!/bin/sh
# Prepare the database, then start the command given (Gunicorn by default).
set -e

echo "Waiting for the database..."
python - <<'PY'
import os, sys, time
import psycopg
url = os.environ["DATABASE_URL"]
for attempt in range(30):
    try:
        psycopg.connect(url, connect_timeout=3).close()
        sys.exit(0)
    except psycopg.OperationalError:
        time.sleep(2)
sys.exit("Database not reachable after 60 seconds")
PY

python manage.py migrate --noinput
python manage.py seed_catalog

if [ -n "$DJANGO_SUPERUSER_USERNAME" ] && [ -n "$DJANGO_SUPERUSER_PASSWORD" ]; then
    python manage.py createsuperuser --noinput 2>/dev/null || echo "Admin user already exists."
fi
if [ -n "$DEMO_USER_EMAIL" ] && [ -n "$DEMO_USER_PASSWORD" ]; then
    python manage.py create_demo_user
fi

exec "$@"
