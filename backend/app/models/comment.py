"""评论 ORM 模型，支持自引用的树形嵌套结构。"""
from datetime import datetime, timezone

from sqlalchemy import Boolean, DateTime, ForeignKey, Integer, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class Comment(Base):
    """评论表：顶级评论 parent_id 为 None，回复评论 parent_id 指向父评论。

    树形结构不通过 ORM relationship 加载子评论，
    而是在 service 层一次性查出所有评论后用 Python 组装，避免 N+1 查询。
    """

    __tablename__ = "comments"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True, index=True)
    post_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("posts.id", ondelete="CASCADE"), nullable=False, index=True
    )
    author_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False
    )
    # parent_id 为 None = 顶级评论，否则 = 回复的父评论 ID
    parent_id: Mapped[int | None] = mapped_column(
        Integer, ForeignKey("comments.id", ondelete="CASCADE"), nullable=True
    )
    content: Mapped[str] = mapped_column(Text, nullable=False)
    # is_approved 默认 True（直接通过），管理员可手动撤销
    is_approved: Mapped[bool] = mapped_column(Boolean, default=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime, default=lambda: datetime.now(timezone.utc)
    )

    # 关联：评论作者（只需要正向关联，用于序列化）
    author: Mapped["User"] = relationship("User")  # type: ignore[name-defined]
