"""评论相关的 Pydantic 请求/响应模型。"""
from datetime import datetime

from pydantic import BaseModel, ConfigDict, field_validator

from app.schemas.user import UserBrief


class CommentCreate(BaseModel):
    """发表评论请求体。"""

    post_id: int
    content: str
    parent_id: int | None = None

    @field_validator("content")
    @classmethod
    def validate_content(cls, v: str) -> str:
        """评论内容不能为空，且不超过 2000 字符。"""
        v = v.strip()
        if not v:
            raise ValueError("评论内容不能为空")
        if len(v) > 2000:
            raise ValueError("评论内容不能超过 2000 个字符")
        return v


class CommentResponse(BaseModel):
    """单条评论响应模型（不含子评论）。"""

    model_config = ConfigDict(from_attributes=True)

    id: int
    post_id: int
    parent_id: int | None
    content: str
    is_approved: bool
    created_at: datetime
    author: UserBrief


class CommentTree(CommentResponse):
    """树形评论响应：顶级评论包含 replies 列表。"""

    replies: list["CommentResponse"] = []
