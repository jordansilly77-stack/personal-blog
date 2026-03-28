"""Wave 5：标签功能测试。

覆盖：
- 获取标签列表（空列表 / 含 post_count / 只计 published 文章）
- 创建标签（成功 / 名称重复 / slug 重复 / 颜色格式错误 / 非管理员 / 未登录）
- 删除标签（成功 / 不存在 / 非管理员 / 未登录）
- 标签下的文章列表（成功 / 标签不存在 / 分页 / 只返回 published）
"""
import pytest

from tests.conftest import login_user, register_user

# ── 测试数据 ─────────────────────────────────────────────────────────────────

ADMIN_USER = {
    "username": "adminuser",
    "email": "admin@example.com",
    "password": "adminpass123",
}

VALID_TAG = {
    "name": "Python",
    "slug": "python",
    "color": "#3b82f6",
}

VALID_POST = {
    "title": "测试文章",
    "slug": "test-post",
    "content": "文章正文内容足够长。",
    "summary": "摘要",
    "status": "published",
}


# ── 辅助函数 ─────────────────────────────────────────────────────────────────

def make_admin(db_session, email: str) -> None:
    """将指定用户设置为管理员。"""
    from app.models.user import User
    user = db_session.query(User).filter(User.email == email).first()
    assert user is not None
    user.is_admin = True
    db_session.commit()


def admin_token(client, db_session) -> str:
    """注册管理员并返回 token。"""
    register_user(client, ADMIN_USER)
    make_admin(db_session, ADMIN_USER["email"])
    resp = client.post(
        "/api/auth/login",
        json={"email": ADMIN_USER["email"], "password": ADMIN_USER["password"]},
    )
    return resp.json()["data"]["access_token"]


def create_tag(client, token: str, data: dict | None = None) -> dict:
    """以管理员身份创建标签，返回响应。"""
    resp = client.post(
        "/api/tags",
        json=data or VALID_TAG,
        headers={"Authorization": f"Bearer {token}"},
    )
    return resp


def create_post_with_tag(client, token: str, post_data: dict, tag_id: int) -> dict:
    """创建绑定了标签的文章，返回文章数据。"""
    body = {**post_data, "tag_ids": [tag_id]}
    resp = client.post(
        "/api/posts",
        json=body,
        headers={"Authorization": f"Bearer {token}"},
    )
    assert resp.status_code == 201, resp.text
    return resp.json()["data"]


# ── 获取标签列表 ───────────────────────────────────────────────────────────────

class TestListTags:
    def test_list_tags_empty(self, client):
        """无标签时返回空列表。"""
        resp = client.get("/api/tags")
        assert resp.status_code == 200
        assert resp.json()["data"] == []

    def test_list_tags_returns_all(self, client, db_session):
        """返回所有标签，包含 post_count 字段。"""
        tok = admin_token(client, db_session)
        create_tag(client, tok)
        create_tag(client, tok, {"name": "FastAPI", "slug": "fastapi", "color": "#22c55e"})

        resp = client.get("/api/tags")
        assert resp.status_code == 200
        data = resp.json()["data"]
        assert len(data) == 2
        assert all("post_count" in t for t in data)

    def test_list_tags_post_count_only_published(self, client, db_session):
        """post_count 只计算已发布文章，草稿不计入。"""
        # 准备：管理员创建标签
        tok = admin_token(client, db_session)
        tag = create_tag(client, tok).json()["data"]

        # 普通用户创建文章（published 绑定标签）
        _, user_token = login_user(client)
        create_post_with_tag(client, user_token, VALID_POST, tag["id"])

        # 草稿文章（不计入）
        create_post_with_tag(
            client, user_token,
            {**VALID_POST, "title": "草稿", "slug": "draft-post", "status": "draft"},
            tag["id"],
        )

        resp = client.get("/api/tags")
        assert resp.status_code == 200
        tag_data = resp.json()["data"][0]
        assert tag_data["post_count"] == 1


# ── 创建标签 ──────────────────────────────────────────────────────────────────

class TestCreateTag:
    def test_create_tag_success(self, client, db_session):
        """管理员成功创建标签。"""
        tok = admin_token(client, db_session)
        resp = create_tag(client, tok)
        assert resp.status_code == 201
        body = resp.json()
        assert body["code"] == 201
        assert body["data"]["slug"] == "python"
        assert body["data"]["post_count"] == 0

    def test_create_tag_duplicate_name(self, client, db_session):
        """标签名重复时返回 409。"""
        tok = admin_token(client, db_session)
        create_tag(client, tok)
        resp = create_tag(client, tok, {**VALID_TAG, "slug": "python2"})
        assert resp.status_code == 409

    def test_create_tag_duplicate_slug(self, client, db_session):
        """标签 slug 重复时返回 409。"""
        tok = admin_token(client, db_session)
        create_tag(client, tok)
        resp = create_tag(client, tok, {**VALID_TAG, "name": "Python 新版"})
        assert resp.status_code == 409

    def test_create_tag_invalid_color(self, client, db_session):
        """颜色格式错误时返回 422。"""
        tok = admin_token(client, db_session)
        resp = create_tag(client, tok, {**VALID_TAG, "color": "not-a-color"})
        assert resp.status_code == 422

    def test_create_tag_invalid_slug(self, client, db_session):
        """slug 含非法字符时返回 422。"""
        tok = admin_token(client, db_session)
        resp = create_tag(client, tok, {**VALID_TAG, "slug": "My Slug!"})
        assert resp.status_code == 422

    def test_create_tag_non_admin(self, client):
        """普通用户创建标签返回 403。"""
        _, tok = login_user(client)
        resp = create_tag(client, tok)
        assert resp.status_code == 403

    def test_create_tag_unauthenticated(self, client):
        """未登录时返回 401。"""
        resp = client.post("/api/tags", json=VALID_TAG)
        assert resp.status_code == 401


# ── 删除标签 ──────────────────────────────────────────────────────────────────

class TestDeleteTag:
    def test_delete_tag_success(self, client, db_session):
        """管理员成功删除标签。"""
        tok = admin_token(client, db_session)
        tag = create_tag(client, tok).json()["data"]

        resp = client.delete(
            f"/api/tags/{tag['id']}",
            headers={"Authorization": f"Bearer {tok}"},
        )
        assert resp.status_code == 200
        # 确认已删除
        list_resp = client.get("/api/tags")
        assert list_resp.json()["data"] == []

    def test_delete_tag_not_found(self, client, db_session):
        """标签不存在时返回 404。"""
        tok = admin_token(client, db_session)
        resp = client.delete(
            "/api/tags/99999",
            headers={"Authorization": f"Bearer {tok}"},
        )
        assert resp.status_code == 404

    def test_delete_tag_non_admin(self, client, db_session):
        """普通用户删除标签返回 403。"""
        tok = admin_token(client, db_session)
        tag = create_tag(client, tok).json()["data"]

        _, user_tok = login_user(client)
        resp = client.delete(
            f"/api/tags/{tag['id']}",
            headers={"Authorization": f"Bearer {user_tok}"},
        )
        assert resp.status_code == 403

    def test_delete_tag_unauthenticated(self, client, db_session):
        """未登录时返回 401。"""
        tok = admin_token(client, db_session)
        tag = create_tag(client, tok).json()["data"]

        resp = client.delete(f"/api/tags/{tag['id']}")
        assert resp.status_code == 401

    def test_delete_tag_unlinks_from_posts(self, client, db_session):
        """删除标签后，已关联文章不受影响（文章仍存在，只是标签被解除绑定）。"""
        tok = admin_token(client, db_session)
        tag = create_tag(client, tok).json()["data"]

        _, user_tok = login_user(client)
        post = create_post_with_tag(client, user_tok, VALID_POST, tag["id"])

        client.delete(f"/api/tags/{tag['id']}", headers={"Authorization": f"Bearer {tok}"})

        # 文章仍然可访问，只是标签列表为空
        post_resp = client.get(f"/api/posts/{post['slug']}")
        assert post_resp.status_code == 200
        assert post_resp.json()["data"]["tags"] == []


# ── 标签下的文章列表 ───────────────────────────────────────────────────────────

class TestListPostsByTag:
    def test_list_posts_by_tag_success(self, client, db_session):
        """成功获取标签下的文章列表。"""
        tok = admin_token(client, db_session)
        tag = create_tag(client, tok).json()["data"]

        _, user_tok = login_user(client)
        create_post_with_tag(client, user_tok, VALID_POST, tag["id"])

        resp = client.get(f"/api/tags/{tag['slug']}/posts")
        assert resp.status_code == 200
        body = resp.json()["data"]
        assert body["total"] == 1
        assert body["items"][0]["slug"] == VALID_POST["slug"]

    def test_list_posts_by_tag_not_found(self, client):
        """标签不存在时返回 404。"""
        resp = client.get("/api/tags/nonexistent-tag/posts")
        assert resp.status_code == 404

    def test_list_posts_by_tag_only_published(self, client, db_session):
        """只返回已发布文章，草稿不出现。"""
        tok = admin_token(client, db_session)
        tag = create_tag(client, tok).json()["data"]

        _, user_tok = login_user(client)
        create_post_with_tag(client, user_tok, VALID_POST, tag["id"])
        create_post_with_tag(
            client, user_tok,
            {**VALID_POST, "title": "草稿", "slug": "draft", "status": "draft"},
            tag["id"],
        )

        resp = client.get(f"/api/tags/{tag['slug']}/posts")
        assert resp.status_code == 200
        assert resp.json()["data"]["total"] == 1

    def test_list_posts_by_tag_pagination(self, client, db_session):
        """分页参数生效。"""
        tok = admin_token(client, db_session)
        tag = create_tag(client, tok).json()["data"]

        _, user_tok = login_user(client)
        for i in range(3):
            create_post_with_tag(
                client, user_tok,
                {**VALID_POST, "title": f"文章{i}", "slug": f"post-{i}"},
                tag["id"],
            )

        resp = client.get(f"/api/tags/{tag['slug']}/posts?page=1&size=2")
        assert resp.status_code == 200
        body = resp.json()["data"]
        assert body["total"] == 3
        assert len(body["items"]) == 2
        assert body["pages"] == 2

    def test_list_posts_by_tag_empty(self, client, db_session):
        """标签存在但无文章时返回空列表。"""
        tok = admin_token(client, db_session)
        tag = create_tag(client, tok).json()["data"]

        resp = client.get(f"/api/tags/{tag['slug']}/posts")
        assert resp.status_code == 200
        assert resp.json()["data"]["total"] == 0
        assert resp.json()["data"]["items"] == []
