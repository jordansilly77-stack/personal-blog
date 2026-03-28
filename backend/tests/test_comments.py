"""Wave 4：评论功能测试。

覆盖：
- 发表评论（成功 / 文章不存在 / 未登录 / 内容为空 / 内容过长）
- 发表回复（成功 / 父评论不存在 / 超过两层嵌套）
- 获取文章评论列表（空列表 / 树形结构正确 / 只返回已通过评论）
- 删除评论（作者可删 / 他人不可删 / 管理员可删 / 不存在返回404）
- 审核评论（管理员可审核 / 普通用户不可审核 / 不存在返回404）
"""
import pytest
from fastapi.testclient import TestClient

from tests.conftest import login_user, register_user

# ── 测试数据 ─────────────────────────────────────────────────────────────────

ADMIN_USER = {
    "username": "adminuser",
    "email": "admin@example.com",
    "password": "adminpass123",
}

OTHER_USER = {
    "username": "otheruser",
    "email": "other@example.com",
    "password": "otherpass123",
}

VALID_POST = {
    "title": "测试文章",
    "slug": "test-post",
    "content": "文章正文内容，足够长的文本。",
    "summary": "摘要",
    "status": "published",
}


# ── 辅助函数 ─────────────────────────────────────────────────────────────────

def make_admin(db_session, email: str) -> None:
    """将指定用户设置为管理员。"""
    from app.models.user import User
    user = db_session.query(User).filter(User.email == email).first()
    assert user is not None, f"用户 {email!r} 不存在"
    user.is_admin = True
    db_session.commit()


def create_post(client: TestClient, token: str, data: dict | None = None) -> dict:
    """用指定 token 创建文章，返回文章数据。"""
    body = data or VALID_POST
    resp = client.post(
        "/api/posts",
        json=body,
        headers={"Authorization": f"Bearer {token}"},
    )
    assert resp.status_code == 201, resp.text
    return resp.json()["data"]


def create_comment(client: TestClient, token: str, post_id: int, content: str = "这是一条评论", parent_id: int | None = None) -> dict:
    """发表评论，返回评论数据。"""
    payload = {"post_id": post_id, "content": content}
    if parent_id is not None:
        payload["parent_id"] = parent_id
    resp = client.post(
        "/api/comments",
        json=payload,
        headers={"Authorization": f"Bearer {token}"},
    )
    return resp


# ── 发表评论 ──────────────────────────────────────────────────────────────────

class TestCreateComment:
    def test_create_comment_success(self, client):
        """登录用户可成功发表顶级评论。"""
        _, token = login_user(client)
        post = create_post(client, token)

        resp = create_comment(client, token, post["id"])
        assert resp.status_code == 201
        body = resp.json()
        assert body["code"] == 201
        assert body["data"]["content"] == "这是一条评论"
        assert body["data"]["parent_id"] is None
        assert body["data"]["post_id"] == post["id"]
        assert body["data"]["author"]["username"] == "testuser"

    def test_create_comment_post_not_found(self, client):
        """文章不存在时返回 404。"""
        _, token = login_user(client)
        resp = create_comment(client, token, post_id=99999)
        assert resp.status_code == 404

    def test_create_comment_unauthenticated(self, client):
        """未登录时返回 401。"""
        _, token = login_user(client)
        post = create_post(client, token)
        resp = client.post(
            "/api/comments",
            json={"post_id": post["id"], "content": "未登录评论"},
        )
        assert resp.status_code == 401

    def test_create_comment_empty_content(self, client):
        """内容为空时返回 422。"""
        _, token = login_user(client)
        post = create_post(client, token)
        resp = client.post(
            "/api/comments",
            json={"post_id": post["id"], "content": ""},
            headers={"Authorization": f"Bearer {token}"},
        )
        assert resp.status_code == 422

    def test_create_comment_content_too_long(self, client):
        """内容超长（>2000字符）时返回 422。"""
        _, token = login_user(client)
        post = create_post(client, token)
        resp = client.post(
            "/api/comments",
            json={"post_id": post["id"], "content": "x" * 2001},
            headers={"Authorization": f"Bearer {token}"},
        )
        assert resp.status_code == 422


# ── 发表回复 ──────────────────────────────────────────────────────────────────

class TestCreateReply:
    def test_create_reply_success(self, client):
        """成功回复顶级评论。"""
        _, token = login_user(client)
        post = create_post(client, token)
        parent_resp = create_comment(client, token, post["id"], "顶级评论")
        parent_id = parent_resp.json()["data"]["id"]

        resp = create_comment(client, token, post["id"], "回复评论", parent_id=parent_id)
        assert resp.status_code == 201
        assert resp.json()["data"]["parent_id"] == parent_id

    def test_create_reply_parent_not_found(self, client):
        """父评论不存在时返回 404。"""
        _, token = login_user(client)
        post = create_post(client, token)
        resp = create_comment(client, token, post["id"], "回复", parent_id=99999)
        assert resp.status_code == 404

    def test_create_reply_parent_wrong_post(self, client):
        """父评论属于其他文章时返回 404。"""
        _, token = login_user(client)
        post1 = create_post(client, token, {**VALID_POST, "title": "文章1", "slug": "post-1", "summary": "摘要1"})
        post2 = create_post(client, token, {**VALID_POST, "title": "文章2", "slug": "post-2", "summary": "摘要2"})
        parent_resp = create_comment(client, token, post1["id"], "文章1的评论")
        parent_id = parent_resp.json()["data"]["id"]

        resp = create_comment(client, token, post2["id"], "跨文章回复", parent_id=parent_id)
        assert resp.status_code == 404

    def test_create_reply_exceeds_two_levels(self, client):
        """超过两层嵌套时返回 400。"""
        _, token = login_user(client)
        post = create_post(client, token)

        level1 = create_comment(client, token, post["id"], "第一层").json()["data"]
        level2 = create_comment(client, token, post["id"], "第二层", parent_id=level1["id"]).json()["data"]

        # 尝试回复第二层（本身已是回复），应被拒绝
        resp = create_comment(client, token, post["id"], "第三层", parent_id=level2["id"])
        assert resp.status_code == 400
        assert "两层" in resp.json()["message"]


# ── 获取评论列表 ───────────────────────────────────────────────────────────────

class TestGetPostComments:
    def test_get_comments_empty(self, client):
        """没有评论时返回空列表。"""
        _, token = login_user(client)
        post = create_post(client, token)
        resp = client.get(f"/api/posts/{post['id']}/comments")
        assert resp.status_code == 200
        assert resp.json()["data"] == []

    def test_get_comments_post_not_found(self, client):
        """文章不存在时返回 404。"""
        resp = client.get("/api/posts/99999/comments")
        assert resp.status_code == 404

    def test_get_comments_draft_post_returns_404(self, client):
        """草稿文章的评论列表不对外暴露，返回 404。"""
        _, token = login_user(client)
        draft_post = create_post(client, token, {**VALID_POST, "status": "draft", "slug": "draft-post"})
        resp = client.get(f"/api/posts/{draft_post['id']}/comments")
        assert resp.status_code == 404

    def test_get_comments_tree_structure(self, client, db_session):
        """评论列表按树形结构返回，顶级评论包含 replies。"""
        _, token = login_user(client)
        post = create_post(client, token)

        top = create_comment(client, token, post["id"], "顶级评论").json()["data"]
        child = create_comment(client, token, post["id"], "回复", parent_id=top["id"]).json()["data"]

        # 审核通过（默认 is_approved=True，可直接查询）
        resp = client.get(f"/api/posts/{post['id']}/comments")
        assert resp.status_code == 200
        data = resp.json()["data"]
        assert len(data) == 1
        assert data[0]["id"] == top["id"]
        assert len(data[0]["replies"]) == 1
        assert data[0]["replies"][0]["id"] == child["id"]

    def test_get_comments_orphan_reply_hidden(self, client, db_session):
        """父评论未审核时，其子回复不出现在列表中（不成孤儿）。"""
        _, token = login_user(client)
        post = create_post(client, token)

        top = create_comment(client, token, post["id"], "顶级评论").json()["data"]
        create_comment(client, token, post["id"], "回复", parent_id=top["id"])

        # 将顶级评论设为未审核
        from app.models.comment import Comment
        parent = db_session.get(Comment, top["id"])
        parent.is_approved = False
        db_session.commit()

        resp = client.get(f"/api/posts/{post['id']}/comments")
        assert resp.status_code == 200
        # 父未审核，连同子回复都不应出现
        assert resp.json()["data"] == []

    def test_get_comments_only_approved(self, client, db_session):
        """只返回 is_approved=True 的评论。"""
        _, token = login_user(client)
        post = create_post(client, token)

        # 发表一条评论后手动设为未审核
        comment_data = create_comment(client, token, post["id"], "待审核评论").json()["data"]
        from app.models.comment import Comment
        comment = db_session.get(Comment, comment_data["id"])
        comment.is_approved = False
        db_session.commit()

        resp = client.get(f"/api/posts/{post['id']}/comments")
        assert resp.status_code == 200
        assert resp.json()["data"] == []


# ── 删除评论 ──────────────────────────────────────────────────────────────────

class TestDeleteComment:
    def test_delete_by_author(self, client):
        """评论作者可以删除自己的评论。"""
        _, token = login_user(client)
        post = create_post(client, token)
        comment_id = create_comment(client, token, post["id"]).json()["data"]["id"]

        resp = client.delete(
            f"/api/comments/{comment_id}",
            headers={"Authorization": f"Bearer {token}"},
        )
        assert resp.status_code == 200

    def test_delete_by_other_user(self, client):
        """其他用户不能删除别人的评论，返回 403。"""
        _, token = login_user(client)
        post = create_post(client, token)
        comment_id = create_comment(client, token, post["id"]).json()["data"]["id"]

        register_user(client, OTHER_USER)
        other_resp = client.post(
            "/api/auth/login",
            json={"email": OTHER_USER["email"], "password": OTHER_USER["password"]},
        )
        other_token = other_resp.json()["data"]["access_token"]

        resp = client.delete(
            f"/api/comments/{comment_id}",
            headers={"Authorization": f"Bearer {other_token}"},
        )
        assert resp.status_code == 403

    def test_delete_by_admin(self, client, db_session):
        """管理员可以删除任意评论。"""
        _, token = login_user(client)
        post = create_post(client, token)
        comment_id = create_comment(client, token, post["id"]).json()["data"]["id"]

        register_user(client, ADMIN_USER)
        make_admin(db_session, ADMIN_USER["email"])
        admin_resp = client.post(
            "/api/auth/login",
            json={"email": ADMIN_USER["email"], "password": ADMIN_USER["password"]},
        )
        admin_token = admin_resp.json()["data"]["access_token"]

        resp = client.delete(
            f"/api/comments/{comment_id}",
            headers={"Authorization": f"Bearer {admin_token}"},
        )
        assert resp.status_code == 200

    def test_delete_not_found(self, client):
        """评论不存在时返回 404。"""
        _, token = login_user(client)
        resp = client.delete(
            "/api/comments/99999",
            headers={"Authorization": f"Bearer {token}"},
        )
        assert resp.status_code == 404

    def test_delete_unauthenticated(self, client):
        """未登录时返回 401。"""
        _, token = login_user(client)
        post = create_post(client, token)
        comment_id = create_comment(client, token, post["id"]).json()["data"]["id"]

        resp = client.delete(f"/api/comments/{comment_id}")
        assert resp.status_code == 401


# ── 审核评论 ──────────────────────────────────────────────────────────────────

class TestApproveComment:
    def test_approve_by_admin(self, client, db_session):
        """管理员可以审核通过评论。"""
        _, token = login_user(client)
        post = create_post(client, token)
        comment_data = create_comment(client, token, post["id"]).json()["data"]

        # 手动设为未审核
        from app.models.comment import Comment
        comment = db_session.get(Comment, comment_data["id"])
        comment.is_approved = False
        db_session.commit()

        register_user(client, ADMIN_USER)
        make_admin(db_session, ADMIN_USER["email"])
        admin_resp = client.post(
            "/api/auth/login",
            json={"email": ADMIN_USER["email"], "password": ADMIN_USER["password"]},
        )
        admin_token = admin_resp.json()["data"]["access_token"]

        resp = client.put(
            f"/api/comments/{comment_data['id']}/approve",
            headers={"Authorization": f"Bearer {admin_token}"},
        )
        assert resp.status_code == 200
        assert resp.json()["data"]["is_approved"] is True

    def test_approve_by_normal_user(self, client):
        """普通用户无法审核评论，返回 403。"""
        _, token = login_user(client)
        post = create_post(client, token)
        comment_id = create_comment(client, token, post["id"]).json()["data"]["id"]

        resp = client.put(
            f"/api/comments/{comment_id}/approve",
            headers={"Authorization": f"Bearer {token}"},
        )
        assert resp.status_code == 403

    def test_approve_not_found(self, client, db_session):
        """评论不存在时返回 404。"""
        register_user(client, ADMIN_USER)
        make_admin(db_session, ADMIN_USER["email"])
        admin_resp = client.post(
            "/api/auth/login",
            json={"email": ADMIN_USER["email"], "password": ADMIN_USER["password"]},
        )
        admin_token = admin_resp.json()["data"]["access_token"]

        resp = client.put(
            "/api/comments/99999/approve",
            headers={"Authorization": f"Bearer {admin_token}"},
        )
        assert resp.status_code == 404

    def test_approve_unauthenticated(self, client):
        """未登录时返回 401。"""
        resp = client.put("/api/comments/1/approve")
        assert resp.status_code == 401
