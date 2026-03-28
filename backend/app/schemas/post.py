"""文章和标签相关的 Pydantic 请求/响应模型。"""
from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, field_validator

from app.schemas.user import UserBrief


class TagResponse(BaseModel):
    """标签响应模型。"""

    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    slug: str
    color: str


class TagWithCount(TagResponse):
    """带文章数的标签响应（用于标签列表接口）。"""

    post_count: int = 0


class PostCreate(BaseModel):
    """创建文章请求体。"""

    title: str
    slug: str
    summary: str | None = None
    content: str
    cover_image: str | None = None
    status: Literal["draft", "published"] = "draft"
    tag_ids: list[int] = []

    @field_validator("title")
    @classmethod
    def validate_title(cls, v: str) -> str:
        """标题不能为空。"""
        v = v.strip()
        if not v:
            raise ValueError("文章标题不能为空")
        if len(v) > 200:
            raise ValueError("标题不能超过 200 个字符")
        return v

    @field_validator("slug")
    @classmethod
    def validate_slug(cls, v: str) -> str:
        """slug 只允许字母、数字、连字符。"""
        v = v.strip()
        if not v:
            raise ValueError("slug 不能为空")
        if len(v) > 200:
            raise ValueError("slug 不能超过 200 个字符")
        return v

    @field_validator("content")
    @classmethod
    def validate_content(cls, v: str) -> str:
        """正文不能为空。"""
        if not v.strip():
            raise ValueError("文章内容不能为空")
        return v


class PostUpdate(BaseModel):
    """更新文章请求体，所有字段可选。"""

    title: str | None = None
    summary: str | None = None
    content: str | None = None
    cover_image: str | None = None
    status: Literal["draft", "published"] | None = None
    tag_ids: list[int] | None = None


class PostSummary(BaseModel):
    """文章列表卡片响应（不含正文）。"""

    model_config = ConfigDict(from_attributes=True)

    id: int
    title: str
    slug: str
    summary: str | None
    cover_image: str | None
    author: UserBrief
    tags: list[TagResponse]
    status: str
    view_count: int
    published_at: datetime | None
    created_at: datetime


class PostDetail(PostSummary):
    """文章详情响应（含 Markdown 正文）。"""

    content: str
    updated_at: datetime


class PostListResponse(BaseModel):
    """文章列表分页响应。"""

    items: list[PostSummary]
    total: int
    page: int
    size: int
    pages: int
