"""Auth/CSRF tests: fail-closed login, CSRF on mutating routes.

Runs against a throwaway empty database (also proving startup works
with no committed .db and no seed data).
Run: python3 -m unittest discover -s tests -v   (requires Flask)
"""
import os
import re
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

_tmp = tempfile.mkdtemp(prefix="dispatch-test-")
os.environ["DATABASE_PATH"] = os.path.join(_tmp, "test.db")
os.environ["DISPATCH_ADMIN_USERNAME"] = "admin"
os.environ["DISPATCH_ADMIN_PASSWORD"] = "test-password-not-real"
os.environ["SECRET_KEY"] = "test-secret-not-real"
os.environ.pop("TURSO_DATABASE_URL", None)
os.environ.pop("TURSO_AUTH_TOKEN", None)
os.environ["DISPATCH_SEED_FILE"] = os.path.join(_tmp, "no-seed.json")

import app as dispatch_app  # noqa: E402
import config  # noqa: E402


def csrf_from(html):
    match = re.search(r'name="csrf_token" value="([^"]+)"', html)
    assert match, "no csrf token in page"
    return match.group(1)


class AuthTests(unittest.TestCase):
    def setUp(self):
        dispatch_app.app.config["TESTING"] = True
        self.client = dispatch_app.app.test_client()

    def login(self):
        page = self.client.get("/login")
        self.assertEqual(page.status_code, 200)
        token = csrf_from(page.get_data(as_text=True))
        return self.client.post(
            "/login",
            data={
                "username": "admin",
                "password": "test-password-not-real",
                "csrf_token": token,
            },
        )

    def test_health_is_public(self):
        self.assertEqual(self.client.get("/healthz").status_code, 200)

    def test_unauthenticated_page_redirects_to_login(self):
        resp = self.client.get("/")
        self.assertEqual(resp.status_code, 302)
        self.assertIn("/login", resp.headers["Location"])

    def test_unauthenticated_api_is_401(self):
        self.assertEqual(self.client.get("/api/ai/settings").status_code, 401)
        self.assertEqual(
            self.client.post("/api/ai/chat", json={"message": "hi"}).status_code,
            401,
        )

    def test_unauthenticated_destructive_post_is_denied(self):
        resp = self.client.post("/loads/clear-all")
        self.assertIn(resp.status_code, (302, 401, 403))

    def test_wrong_password_rejected(self):
        page = self.client.get("/login")
        token = csrf_from(page.get_data(as_text=True))
        resp = self.client.post(
            "/login",
            data={"username": "admin", "password": "wrong",
                  "csrf_token": token},
        )
        self.assertEqual(resp.status_code, 401)
        self.assertEqual(self.client.get("/").status_code, 302)

    def test_login_then_dashboard_on_empty_db(self):
        resp = self.login()
        self.assertEqual(resp.status_code, 302)
        self.assertEqual(self.client.get("/").status_code, 200)
        self.assertEqual(self.client.get("/drivers").status_code, 200)

    def test_mutating_post_requires_csrf(self):
        self.login()
        self.assertEqual(self.client.post("/loads/clear-all").status_code, 403)
        page = self.client.get("/")
        token = re.search(
            r'name="csrf-token" content="([^"]+)"', page.get_data(as_text=True)
        ).group(1)
        resp = self.client.post(
            "/loads/clear-all", headers={"X-CSRF-Token": token}
        )
        self.assertEqual(resp.status_code, 200)

    def test_bulk_create_without_seed_file_is_400_not_hardcoded(self):
        self.login()
        page = self.client.get("/")
        token = re.search(
            r'name="csrf-token" content="([^"]+)"', page.get_data(as_text=True)
        ).group(1)
        resp = self.client.post(
            "/driver-defaults/bulk-create", headers={"X-CSRF-Token": token}
        )
        self.assertEqual(resp.status_code, 400)

    def test_fail_closed_when_password_unset(self):
        original = config.DISPATCH_ADMIN_PASSWORD
        config.DISPATCH_ADMIN_PASSWORD = None
        try:
            self.assertEqual(self.client.get("/login").status_code, 503)
            self.assertEqual(
                self.client.get("/api/ai/settings").status_code, 503
            )
            resp = self.client.get("/")
            self.assertIn(resp.status_code, (302, 503))
        finally:
            config.DISPATCH_ADMIN_PASSWORD = original


if __name__ == "__main__":
    unittest.main()
