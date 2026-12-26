"""Settings that depend on the hosting environment, loaded in a fresh process."""

import json
import os
import subprocess
import sys

import pytest

SCRIPT = """
import json
from config import settings as s
db = s.DATABASES["default"]
print(json.dumps({
    "hosts": s.ALLOWED_HOSTS,
    "origins": s.CSRF_TRUSTED_ORIGINS,
    "health_checks": db["CONN_HEALTH_CHECKS"],
    "no_cursors": db.get("DISABLE_SERVER_SIDE_CURSORS", False),
    "options": db.get("OPTIONS", {}),
}))
"""


def load_settings(**env):
    base = {k: v for k, v in os.environ.items() if not k.startswith(("DJANGO_", "RENDER", "DATABASE_"))}
    result = subprocess.run(
        [sys.executable, "-c", SCRIPT],
        env={**base, "DJANGO_SECRET_KEY": "test-only", **env},
        capture_output=True,
        text=True,
        check=True,
    )
    return json.loads(result.stdout)


def test_render_host_is_trusted():
    settings = load_settings(RENDER_EXTERNAL_HOSTNAME="ankommen.onrender.com")
    assert "ankommen.onrender.com" in settings["hosts"]
    assert settings["origins"] == ["https://ankommen.onrender.com"]


def test_no_extra_host_outside_render():
    settings = load_settings()
    assert settings["hosts"] == ["localhost", "127.0.0.1"]
    assert settings["origins"] == []


@pytest.mark.parametrize(("host", "no_cursors"), [("ep-a.neon.tech", False), ("ep-a-pooler.neon.tech", True)])
def test_neon_connection(host, no_cursors):
    settings = load_settings(DATABASE_URL=f"postgresql://u:p@{host}/neondb?sslmode=require")
    assert settings["options"] == {"sslmode": "require"}
    assert settings["health_checks"] is True
    assert settings["no_cursors"] is no_cursors
