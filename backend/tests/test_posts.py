"""文章接口测试：创建、查询、更新、删除、权限控制。"""
import pytest
from fastapi.testclient import TestClient

from tests.conftest import login_user

# ── 测试数据 ──────────────────────────────────────────────────────────────────

VALID_POST = {
    "title": "测试文章",
    "slug": "test-post",
    "summary": "这是一篇测试文章",
    "content": "# 测试\n\n这是正文内容。",
    "status": "published",
    "tag_ids": [],
}


def auth_headers(token: str) -> dict:
    """返回带 Bearer Token 的请求头。"""
    return {"Authorization": f"Bearer {token}"}


def create_post(client: TestClient, token: str, data: dict | None = None) -> dict:
    """创建文章，返回响应 JSON。"""
    resp = client.post(
        "/api/posts",
        json=data or VALID_POST,
        headers=auth_headers(token),
    )
    return resp.json()


# ── 创建文章 POST /api/posts ──────────────────────────────────────────────────

class TestCreatePost:
    """创建文章接口测试。"""

    def test_create_post_success(self, client: TestClient):
        """正常创建文章返回 201 和文章详情。"""
        _, token = login_user(client)
        resp = client.post("/api/posts", json=VALID_POST, headers=auth_headers(token))
        body = resp.json()
        assert resp.status_code == 201
        assert body["code"] == 201
        assert body["message"] == "文章创建成功"
        data = body["data"]
        assert data["title"] == VALID_POST["title"]
        assert data["slug"] == VALID_POST["slug"]
        assert data["status"] == "published"
        assert data["view_count"] == 0
        assert "id" in data

    def test_create_post_draft(self, client: TestClient):
        """创建草稿，published_at 应为 None。"""
        _, token = login_user(client)
        draft = {**VALID_POST, "slug": "draft-post", "status": "draft"}
        resp = client.post("/api/posts", json=draft, headers=auth_headers(token))
        body = resp.json()
        assert resp.status_code == 201
        assert body["data"]["published_at"] is None

    def test_create_post_duplicate_slug(self, client: TestClient):
        """相同 slug 重复创建返回 409。"""
        _, token = login_user(client)
        create_post(client, token)
        resp = client.post("/api/posts", json=VALID_POST, headers=auth_headers(token))
        assert resp.status_code == 409

    def test_create_post_no_auth(self, client: TestClient):
        """未登录创建文章返回 401。"""
        resp = client.post("/api/posts", json=VALID_POST)
        assert resp.status_code == 401

    def test_create_post_empty_title(self, client: TestClient):
        """标题为空返回 422。"""
        _, token = login_user(client)
        resp = client.post(
            "/api/posts",
            json={**VALID_POST, "title": "   "},
            headers=auth_headers(token),
        )
        assert resp.status_code == 422

    def test_create_post_empty_content(self, client: TestClient):
        """正文为空返回 422。"""
        _, token = login_user(client)
        resp = client.post(
            "/api/posts",
            json={**VALID_POST, "slug": "empty-content", "content": "   "},
            headers=auth_headers(token),
        )
        assert resp.status_code == 422

    def test_create_post_invalid_tag(self, client: TestClient):
        """引用不存在的标签 ID 返回 404。"""
        _, token = login_user(client)
        resp = client.post(
            "/api/posts",
            json={**VALID_POST, "slug": "with-tag", "tag_ids": [9999]},
            headers=auth_headers(token),
        )
        assert resp.status_code == 404


# ── 文章详情 GET /api/posts/{slug} ────────────────────────────────────────────

class TestGetPost:
    """文章详情接口测试。"""

    def test_get_post_success(self, client: TestClient):
        """通过 slug 获取文章详情。"""
        _, token = login_user(client)
        create_post(client, token)
        resp = client.get("/api/posts/test-post")
        body = resp.json()
        assert resp.status_code == 200
        assert body["code"] == 200
        assert body["data"]["slug"] == "test-post"
        assert body["data"]["content"] is not None

    def test_get_post_increments_view_count(self, client: TestClient):
        """每次访问详情页阅读数 +1。"""
        _, token = login_user(client)
        create_post(client, token)
        client.get("/api/posts/test-post")
        client.get("/api/posts/test-post")
        resp = client.get("/api/posts/test-post")
        assert resp.json()["data"]["view_count"] == 3

    def test_get_post_not_found(self, client: TestClient):
        """不存在的 slug 返回 404。"""
        resp = client.get("/api/posts/nonexistent-slug")
        assert resp.status_code == 404


# ── 文章列表 GET /api/posts ───────────────────────────────────────────────────

class TestListPosts:
    """文章列表接口测试。"""

    def test_list_posts_empty(self, client: TestClient):
        """无文章时返回空列表。"""
        resp = client.get("/api/posts")
        body = resp.json()
        assert resp.status_code == 200
        assert body["data"]["total"] == 0
        assert body["data"]["items"] == []

    def test_list_posts_returns_published_only(self, client: TestClient):
        """默认只返回已发布文章。"""
        _, token = login_user(client)
        create_post(client, token)
        create_post(client, token, {**VALID_POST, "slug": "draft-2", "status": "draft"})
        resp = client.get("/api/posts")
        assert resp.json()["data"]["total"] == 1

    def test_list_posts_pagination(self, client: TestClient):
        """分页参数正确工作。"""
        _, token = login_user(client)
        for i in range(5):
            create_post(client, token, {**VALID_POST, "slug": f"post-{i}"})
        resp = client.get("/api/posts?page=1&size=3")
        body = resp.json()["data"]
        assert body["total"] == 5
        assert len(body["items"]) == 3
        assert body["pages"] == 2

    def test_list_posts_keyword_search(self, client: TestClient):
        """关键词搜索过滤标题。"""
        _, token = login_user(client)
        create_post(client, token)
        create_post(client, token, {
            **VALID_POST,
            "slug": "other-post",
            "title": "完全不同的文章",
            "summary": "这篇文章没有匹配词",
        })
        resp = client.get("/api/posts?q=测试")
        assert resp.json()["data"]["total"] == 1


# ── 更新文章 PUT /api/posts/{id} ──────────────────────────────────────────────

class TestUpdatePost:
    """更新文章接口测试。"""

    def test_update_post_success(self, client: TestClient):
        """作者可以更新自己的文章。"""
        _, token = login_user(client)
        post_id = create_post(client, token)["data"]["id"]
        resp = client.put(
            f"/api/posts/{post_id}",
            json={"title": "更新后的标题"},
            headers=auth_headers(token),
        )
        body = resp.json()
        assert resp.status_code == 200
        assert body["data"]["title"] == "更新后的标题"

    def test_update_post_other_user_forbidden(self, client: TestClient):
        """非作者更新返回 403。"""
        _, token1 = login_user(client)
        other_user = {"username": "user2", "email": "user2@example.com", "password": "pass123"}
        _, token2 = login_user(client, other_user)
        post_id = create_post(client, token1)["data"]["id"]
        resp = client.put(
            f"/api/posts/{post_id}",
            json={"title": "尝试篡改"},
            headers=auth_headers(token2),
        )
        assert resp.status_code == 403

    def test_update_post_no_auth(self, client: TestClient):
        """未登录更新返回 401。"""
        _, token = login_user(client)
        post_id = create_post(client, token)["data"]["id"]
        resp = client.put(f"/api/posts/{post_id}", json={"title": "非法修改"})
        assert resp.status_code == 401

    def test_update_post_draft_to_published(self, client: TestClient):
        """草稿发布后 published_at 被设置。"""
        _, token = login_user(client)
        post_id = create_post(
            client, token, {**VALID_POST, "slug": "draft-pub", "status": "draft"}
        )["data"]["id"]
        resp = client.put(
            f"/api/posts/{post_id}",
            json={"status": "published"},
            headers=auth_headers(token),
        )
        assert resp.json()["data"]["published_at"] is not None


# ── 删除文章 DELETE /api/posts/{id} ──────────────────────────────────────────

class TestDeletePost:
    """删除文章接口测试。"""

    def test_delete_post_success(self, client: TestClient):
        """作者可以删除自己的文章。"""
        _, token = login_user(client)
        post_id = create_post(client, token)["data"]["id"]
        resp = client.delete(f"/api/posts/{post_id}", headers=auth_headers(token))
        assert resp.status_code == 200
        # 确认已删除
        assert client.get(f"/api/posts/test-post").status_code == 404

    def test_delete_post_other_user_forbidden(self, client: TestClient):
        """非作者删除返回 403。"""
        _, token1 = login_user(client)
        other_user = {"username": "user2", "email": "user2@example.com", "password": "pass123"}
        _, token2 = login_user(client, other_user)
        post_id = create_post(client, token1)["data"]["id"]
        resp = client.delete(f"/api/posts/{post_id}", headers=auth_headers(token2))
        assert resp.status_code == 403

    def test_delete_post_no_auth(self, client: TestClient):
        """未登录删除返回 401。"""
        _, token = login_user(client)
        post_id = create_post(client, token)["data"]["id"]
        resp = client.delete(f"/api/posts/{post_id}")
        assert resp.status_code == 401
