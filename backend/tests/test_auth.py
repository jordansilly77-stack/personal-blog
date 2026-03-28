"""认证接口测试（15个用例）：注册、登录、刷新 Token、获取当前用户。"""
import pytest
from fastapi.testclient import TestClient
from jose import jwt

from app.config import settings
from tests.conftest import VALID_USER, login_user, register_user


# ── 注册 POST /api/auth/register ─────────────────────────────────────────────

class TestRegister:
    """注册接口测试。"""

    def test_register_success(self, client: TestClient):
        """正常注册返回用户信息。"""
        resp = client.post("/api/auth/register", json=VALID_USER)
        body = resp.json()
        assert resp.status_code == 200
        assert body["code"] == 200
        assert body["message"] == "注册成功"
        data = body["data"]
        assert data["username"] == VALID_USER["username"]
        assert data["email"] == VALID_USER["email"]
        assert "id" in data
        assert "hashed_password" not in data

    def test_register_duplicate_email(self, client: TestClient):
        """相同邮箱重复注册返回 409。"""
        register_user(client)
        resp = client.post(
            "/api/auth/register",
            json={**VALID_USER, "username": "other"},
        )
        body = resp.json()
        assert resp.status_code == 409
        assert body["code"] == 409
        assert "邮箱" in body["message"]

    def test_register_duplicate_username(self, client: TestClient):
        """相同用户名重复注册返回 409。"""
        register_user(client)
        resp = client.post(
            "/api/auth/register",
            json={**VALID_USER, "email": "other@example.com"},
        )
        body = resp.json()
        assert resp.status_code == 409
        assert body["code"] == 409
        assert "用户名" in body["message"]

    def test_register_invalid_email(self, client: TestClient):
        """邮箱格式错误返回 422。"""
        resp = client.post(
            "/api/auth/register",
            json={**VALID_USER, "email": "not-an-email"},
        )
        assert resp.status_code == 422

    def test_register_password_too_short(self, client: TestClient):
        """密码不足 6 位返回 422。"""
        resp = client.post(
            "/api/auth/register",
            json={**VALID_USER, "password": "123"},
        )
        assert resp.status_code == 422


# ── 登录 POST /api/auth/login ─────────────────────────────────────────────────

class TestLogin:
    """登录接口测试。"""

    def test_login_success(self, client: TestClient):
        """正确凭证登录返回 Token 和用户信息。"""
        register_user(client)
        resp = client.post(
            "/api/auth/login",
            json={"email": VALID_USER["email"], "password": VALID_USER["password"]},
        )
        body = resp.json()
        assert resp.status_code == 200
        assert body["code"] == 200
        assert body["message"] == "登录成功"
        data = body["data"]
        assert "access_token" in data
        assert data["token_type"] == "bearer"
        assert data["user"]["username"] == VALID_USER["username"]

    def test_login_wrong_password(self, client: TestClient):
        """密码错误返回 401。"""
        register_user(client)
        resp = client.post(
            "/api/auth/login",
            json={"email": VALID_USER["email"], "password": "wrongpass"},
        )
        body = resp.json()
        assert resp.status_code == 401
        assert body["code"] == 401

    def test_login_nonexistent_email(self, client: TestClient):
        """不存在的邮箱返回 401。"""
        resp = client.post(
            "/api/auth/login",
            json={"email": "nobody@example.com", "password": "password123"},
        )
        body = resp.json()
        assert resp.status_code == 401
        assert body["code"] == 401

    def test_login_token_is_valid_jwt(self, client: TestClient):
        """返回的 Token 可以被正确解码，sub 字段为用户 ID。"""
        register_user(client)
        resp = client.post(
            "/api/auth/login",
            json={"email": VALID_USER["email"], "password": VALID_USER["password"]},
        )
        token = resp.json()["data"]["access_token"]
        payload = jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])
        user_id = resp.json()["data"]["user"]["id"]
        assert payload["sub"] == str(user_id)


# ── 刷新 Token POST /api/auth/refresh ────────────────────────────────────────

class TestRefresh:
    """刷新 Token 接口测试。"""

    def test_refresh_success(self, client: TestClient):
        """使用有效 Token 刷新，返回新 Token。"""
        _, token = login_user(client)
        resp = client.post(
            "/api/auth/refresh",
            headers={"Authorization": f"Bearer {token}"},
        )
        body = resp.json()
        assert resp.status_code == 200
        assert body["code"] == 200
        assert "access_token" in body["data"]

    def test_refresh_no_token(self, client: TestClient):
        """未携带 Token 返回 401。"""
        resp = client.post("/api/auth/refresh")
        assert resp.status_code == 401

    def test_refresh_invalid_token(self, client: TestClient):
        """无效 Token 返回 401。"""
        resp = client.post(
            "/api/auth/refresh",
            headers={"Authorization": "Bearer this.is.invalid"},
        )
        assert resp.status_code == 401


# ── 获取当前用户 GET /api/auth/me ─────────────────────────────────────────────

class TestGetMe:
    """获取当前用户接口测试。"""

    def test_get_me_success(self, client: TestClient):
        """使用有效 Token 获取用户完整信息。"""
        user_data, token = login_user(client)
        resp = client.get(
            "/api/auth/me",
            headers={"Authorization": f"Bearer {token}"},
        )
        body = resp.json()
        assert resp.status_code == 200
        assert body["code"] == 200
        data = body["data"]
        assert data["id"] == user_data["id"]
        assert data["username"] == VALID_USER["username"]
        assert data["email"] == VALID_USER["email"]
        assert "hashed_password" not in data

    def test_get_me_no_token(self, client: TestClient):
        """未携带 Token 返回 401。"""
        resp = client.get("/api/auth/me")
        assert resp.status_code == 401

    def test_get_me_invalid_token(self, client: TestClient):
        """无效 Token 返回 401。"""
        resp = client.get(
            "/api/auth/me",
            headers={"Authorization": "Bearer invalid.token.here"},
        )
        assert resp.status_code == 401
