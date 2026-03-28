"""标签 ORM 模型。"""
from sqlalchemy import Column, Integer, String, Table, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base

# 文章-标签多对多关联表（不需要独立模型类）
post_tags = Table(
    "post_tags",
    Base.metadata,
    Column("post_id", Integer, ForeignKey("posts.id", ondelete="CASCADE"), primary_key=True),
    Column("tag_id", Integer, ForeignKey("tags.id", ondelete="CASCADE"), primary_key=True),
)


class Tag(Base):
    """标签表，用于文章分类。"""

    __tablename__ = "tags"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True, index=True)
    name: Mapped[str] = mapped_column(String(50), unique=True, nullable=False)
    slug: Mapped[str] = mapped_column(String(50), unique=True, nullable=False, index=True)
    color: Mapped[str] = mapped_column(String(7), default="#6366f1")

    # 反向关联：通过 post_tags 访问关联的文章
    posts: Mapped[list["Post"]] = relationship(  # type: ignore[name-defined]
        "Post", secondary=post_tags, back_populates="tags"
    )
