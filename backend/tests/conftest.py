"""测试基础设施：内存数据库、依赖覆盖、测试客户端。"""
import os

# 测试前设置必要的环境变量，避免 pydantic-settings 因缺少 SECRET_KEY 而报错
os.environ.setdefault("SECRET_KEY", "test-secret-key-for-pytest-only")

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.database import Base, get_db
from app.main import app
from app.models import user as _user_models  # noqa: F401 — 触发模型注册到 Base.metadata
from app.models import post as _post_models      # noqa: F401
from app.models import tag as _tag_models        # noqa: F401
from app.models import comment as _comment_models  # noqa: F401
from app.models.tag import Tag

# 测试专用内存 SQLite
# StaticPool 确保所有连接复用同一个底层 sqlite 连接
# 否则 sqlite:// 每次 connect() 都是全新的空数据库
TEST_DATABASE_URL = "sqlite://"

test_engine = create_engine(
    TEST_DATABASE_URL,
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)
TestSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=test_engine)


@pytest.fixture()
def db_session():
    """每个测试用例独享一个干净的内存数据库会话。"""
    Base.metadata.create_all(bind=test_engine)
    session = TestSessionLocal()
    try:
        yield session
    finally:
        session.close()
        Base.metadata.drop_all(bind=test_engine)


@pytest.fixture()
def client(db_session):
    """注入测试数据库的 FastAPI TestClient。"""
    def override_get_db():
        yield db_session

    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as c:
        yield c
    app.dependency_overrides.clear()


# ── 常用测试数据 ──────────────────────────────────────────────────────────────

VALID_USER = {
    "username": "testuser",
    "email": "test@example.com",
    "password": "password123",
}


def register_user(client: TestClient, user: dict | None = None) -> dict:
    """注册用户，返回响应 JSON。"""
    data = user or VALID_USER
    resp = client.post("/api/auth/register", json=data)
    return resp.json()


def create_tag_in_db(db_session, name: str, slug: str, color: str = "#6366f1") -> Tag:
    """直接在测试数据库中创建标签（绕过 API，用于测试文章标签过滤）。"""
    tag = Tag(name=name, slug=slug, color=color)
    db_session.add(tag)
    db_session.commit()
    db_session.refresh(tag)
    return tag


def login_user(client: TestClient, user: dict | None = None) -> tuple[dict, str]:
    """注册并登录，返回 (user_data, token)。"""
    data = user or VALID_USER
    register_user(client, data)
    resp = client.post(
        "/api/auth/login",
        json={"email": data["email"], "password": data["password"]},
    )
    body = resp.json()
    return body["data"]["user"], body["data"]["access_token"]
