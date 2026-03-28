"""标签业务逻辑：查询、创建、删除。"""
import logging

from fastapi import HTTPException, status
from sqlalchemy import func, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.models.post import Post
from app.models.tag import Tag, post_tags
from app.models.user import User
from app.schemas.tag import TagCreate

logger = logging.getLogger(__name__)


def list_tags(db: Session) -> list[dict]:
    """查询所有标签，附带已发布文章数量。

    使用 LEFT JOIN + COUNT 一次查出，避免 N+1 查询。

    Returns:
        每个标签的 dict，含 id/name/slug/color/post_count
    """
    # 子查询：统计每个 tag_id 下 published 文章数
    published_count = (
        select(post_tags.c.tag_id, func.count(post_tags.c.post_id).label("post_count"))
        .join(Post, Post.id == post_tags.c.post_id)
        .filter(Post.status == "published")
        .group_by(post_tags.c.tag_id)
        .subquery()
    )

    rows = (
        db.query(Tag, func.coalesce(published_count.c.post_count, 0).label("post_count"))
        .outerjoin(published_count, Tag.id == published_count.c.tag_id)
        .order_by(Tag.name.asc())
        .all()
    )

    return [
        {
            "id": tag.id,
            "name": tag.name,
            "slug": tag.slug,
            "color": tag.color,
            "post_count": count,
        }
        for tag, count in rows
    ]


def get_tag_by_slug(db: Session, slug: str) -> Tag:
    """通过 slug 查询标签，不存在时抛出 404。"""
    tag = db.query(Tag).filter(Tag.slug == slug).first()
    if not tag:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="标签不存在",
        )
    return tag


def create_tag(db: Session, tag_data: TagCreate, current_user: User) -> dict:
    """创建标签（仅管理员）。

    Raises:
        HTTPException 403: 非管理员
        HTTPException 409: name 或 slug 已存在
    """
    if not current_user.is_admin:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="需要管理员权限",
        )

    if db.query(Tag).filter(Tag.name == tag_data.name).first():
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="标签名称已存在",
        )
    if db.query(Tag).filter(Tag.slug == tag_data.slug).first():
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="标签 slug 已存在",
        )

    tag = Tag(name=tag_data.name, slug=tag_data.slug, color=tag_data.color)
    db.add(tag)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="标签名称或 slug 已存在",
        )
    db.refresh(tag)
    logger.info("标签创建成功：id=%s, slug=%s", tag.id, tag.slug)
    return {"id": tag.id, "name": tag.name, "slug": tag.slug, "color": tag.color, "post_count": 0}


def delete_tag(db: Session, tag_id: int, current_user: User) -> None:
    """删除标签（仅管理员）。

    关联的 post_tags 行由数据库 CASCADE 自动清理，文章本身不受影响。

    Raises:
        HTTPException 403: 非管理员
        HTTPException 404: 标签不存在
    """
    if not current_user.is_admin:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="需要管理员权限",
        )

    tag = db.get(Tag, tag_id)
    if not tag:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="标签不存在",
        )

    slug = tag.slug  # commit 后 session 过期，提前缓存
    db.delete(tag)
    db.commit()
    logger.info("标签删除成功：id=%s, slug=%s", tag_id, slug)
