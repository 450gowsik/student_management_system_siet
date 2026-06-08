"""Tests for app.py – Flask routes and decorators.

All database access is mocked so no MySQL server is required.
"""

from unittest import mock

import pytest

# Patch database_v2 before importing app so the pool is never created.
_mock_conn = mock.MagicMock()
_mock_cursor = mock.MagicMock()
_mock_conn.cursor.return_value = _mock_cursor


@pytest.fixture(autouse=True)
def _patch_db(monkeypatch):
    """Prevent any real MySQL connection attempts."""
    import database_v2
    monkeypatch.setattr(database_v2, "get_db_connection", lambda: _mock_conn)
    monkeypatch.setattr(database_v2, "_get_pool", lambda: None)


@pytest.fixture()
def client():
    from app import app
    app.config["TESTING"] = True
    app.config["SECRET_KEY"] = "test-secret"
    # Disable WTF-CSRF if present
    app.config["WTF_CSRF_ENABLED"] = False
    with app.test_client() as c:
        yield c


# ---------------------------------------------------------------------------
# Helper – log in by setting session directly
# ---------------------------------------------------------------------------

def _login_session(client, role="TEACHER", user_id=1, username="teacher", full_name="Test Teacher"):
    with client.session_transaction() as sess:
        sess["user_id"] = user_id
        sess["username"] = username
        sess["full_name"] = full_name
        sess["role"] = role


# ---------------------------------------------------------------------------
# Unauthenticated access
# ---------------------------------------------------------------------------

class TestUnauthenticatedAccess:
    def test_index_redirects_to_login(self, client):
        resp = client.get("/", follow_redirects=False)
        assert resp.status_code in (302, 303)
        assert "/login" in resp.headers["Location"]

    def test_login_page_renders(self, client):
        _mock_cursor.fetchone.return_value = None
        resp = client.get("/login")
        assert resp.status_code == 200

    def test_signup_page_renders(self, client):
        resp = client.get("/signup")
        assert resp.status_code == 200

    def test_admin_signup_page_renders(self, client):
        resp = client.get("/admin-signup")
        assert resp.status_code == 200


# ---------------------------------------------------------------------------
# Logout
# ---------------------------------------------------------------------------

class TestLogout:
    def test_logout_clears_session(self, client):
        _login_session(client, role="TEACHER")
        resp = client.get("/logout", follow_redirects=False)
        assert resp.status_code in (302, 303)
        assert "/login" in resp.headers["Location"]


# ---------------------------------------------------------------------------
# Role-based access guards
# ---------------------------------------------------------------------------

class TestRoleGuards:
    def test_teacher_cannot_access_admin_page(self, client):
        _login_session(client, role="TEACHER")
        resp = client.get("/admin/user-management", follow_redirects=False)
        assert resp.status_code in (302, 303)

    def test_student_cannot_access_teacher_page(self, client):
        _login_session(client, role="STUDENT")
        resp = client.get("/", follow_redirects=False)
        assert resp.status_code in (302, 303)

    def test_admin_can_access_admin_page(self, client):
        _login_session(client, role="ADMIN")
        _mock_cursor.fetchall.return_value = []
        resp = client.get("/admin/user-management")
        assert resp.status_code == 200


# ---------------------------------------------------------------------------
# Login POST
# ---------------------------------------------------------------------------

class TestLoginPost:
    def test_login_invalid_credentials(self, client):
        _mock_cursor.fetchone.return_value = None
        resp = client.post(
            "/login",
            data={"username": "bad", "password": "bad", "role": "teacher"},
            follow_redirects=True,
        )
        assert resp.status_code == 200

    def test_already_logged_in_redirects(self, client):
        _login_session(client, role="TEACHER")
        resp = client.get("/login", follow_redirects=False)
        assert resp.status_code in (302, 303)


# ---------------------------------------------------------------------------
# Analytics page
# ---------------------------------------------------------------------------

class TestAnalytics:
    def test_analytics_requires_login(self, client):
        resp = client.get("/analytics", follow_redirects=False)
        assert resp.status_code in (302, 303)
        assert "/login" in resp.headers["Location"]


# ---------------------------------------------------------------------------
# Decorators (unit-level)
# ---------------------------------------------------------------------------

class TestDecorators:
    def test_login_required_no_session(self, client):
        resp = client.get("/", follow_redirects=False)
        assert resp.status_code in (302, 303)

    def test_admin_required_wrong_role(self, client):
        _login_session(client, role="STUDENT")
        resp = client.get("/admin/user-management", follow_redirects=False)
        assert resp.status_code in (302, 303)

    def test_teacher_required_wrong_role(self, client):
        _login_session(client, role="STUDENT")
        resp = client.get("/", follow_redirects=False)
        assert resp.status_code in (302, 303)

    def test_student_required_wrong_role(self, client):
        _login_session(client, role="TEACHER")
        resp = client.get("/student/profile", follow_redirects=False)
        assert resp.status_code in (302, 303)
