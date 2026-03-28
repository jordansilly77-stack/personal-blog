"""文章业务逻辑：创建、查询、更新、删除。"""
import logging
from datetime import datetime, timezone
from math import ceil

from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.models.post import Post
from app.models.tag import Tag
from app.models.user import User
from app.schemas.post import PostCreate, PostUpdate

logger = logging.getLogger(__name__)


def _get_tags_by_ids(db: Session, tag_ids: list[int]) -> list[Tag]:
    """根据 ID 列表查询标签，ID 不存在时抛出 404。"""
    if not tag_ids:
        return []
    tags = db.query(Tag).filter(Tag.id.in_(tag_ids)).all()
    found_ids = {t.id for t in tags}
    missing = set(tag_ids) - found_ids
    if missing:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"标签 ID {missing} 不存在",
        )
    return tags


def create_post(db: Session, post_data: PostCreate, author: User) -> Post:
    """创建新文章。

    Args:
        db: 数据库会话
        post_data: 文章创建数据
        author: 当前登录用户（即文章作者）

    Returns:
        新创建的 Post 对象

    Raises:
        HTTPException 409: slug 已存在
        HTTPException 404: tag_ids 中存在无效 ID
    """
    if db.query(Post).filter(Post.slug == post_data.slug).first():
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="该 slug 已被使用，请换一个",
        )

    tags = _get_tags_by_ids(db, post_data.tag_ids)

    published_at = datetime.now(timezone.utc) if post_data.status == "published" else None

    post = Post(
        title=post_data.title,
        slug=post_data.slug,
        summary=post_data.summary,
        content=post_data.content,
        cover_image=post_data.cover_image,
        author_id=author.id,
        status=post_data.status,
        published_at=published_at,
        tags=tags,
    )
    db.add(post)
    db.commit()
    db.refresh(post)
    logger.info("文章创建成功：id=%s, slug=%s, author=%s", post.id, post.slug, author.id)
    return post


def get_post_by_slug(db: Session, slug: str, increment_view: bool = False) -> Post:
    """通过 slug 查询文章。

    Args:
        db: 数据库会话
        slug: 文章 slug
        increment_view: 是否增加阅读数（详情页调用时传 True）

    Returns:
        Post 对象

    Raises:
        HTTPException 404: 文章不存在
    """
    post = db.query(Post).filter(Post.slug == slug).first()
    if not post:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="文章不存在",
        )
    if increment_view:
        post.view_count += 1
        db.commit()
        db.refresh(post)
    return post


def get_post_by_id(db: Session, post_id: int) -> Post:
    """通过 ID 查询文章，不存在时抛出 404。"""
    post = db.get(Post, post_id)
    if not post:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="文章不存在",
        )
    return post


def list_posts(
    db: Session,
    page: int = 1,
    size: int = 10,
    tag_slug: str | None = None,
    keyword: str | None = None,
    status_filter: str = "published",
    author_id: int | None = None,
) -> dict:
    """分页查询文章列表。

    Args:
        db: 数据库会话
        page: 页码（从 1 开始）
        size: 每页数量
        tag_slug: 按标签 slug 过滤
        keyword: 关键词搜索（标题 + 摘要）
        status_filter: 状态过滤，"all" 不过滤
        author_id: 按作者过滤（管理员查草稿时使用）

    Returns:
        包含 items/total/page/size/pages 的字典
    """
    query = db.query(Post)

    if status_filter != "all":
        query = query.filter(Post.status == status_filter)

    if tag_slug:
        query = query.join(Post.tags).filter(Tag.slug == tag_slug)

    if keyword:
        like = f"%{keyword}%"
        query = query.filter(
            Post.title.ilike(like) | Post.summary.ilike(like)
        )

    if author_id:
        query = query.filter(Post.author_id == author_id)

    total = query.count()
    pages = ceil(total / size) if size > 0 else 0
    items = (
        query.order_by(Post.published_at.desc(), Post.created_at.desc())
        .offset((page - 1) * size)
        .limit(size)
        .all()
    )

    return {"items": items, "total": total, "page": page, "size": size, "pages": pages}


def update_post(db: Session, post: Post, post_data: PostUpdate, current_user: User) -> Post:
    """更新文章，仅作者或管理员可操作。

    Raises:
        HTTPException 403: 无权限
        HTTPException 404: tag_ids 中存在无效 ID
    """
    if post.author_id != current_user.id and not current_user.is_admin:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="无权限修改此文章",
        )

    if post_data.title is not None:
        post.title = post_data.title
    if post_data.summary is not None:
        post.summary = post_data.summary
    if post_data.content is not None:
        post.content = post_data.content
    if post_data.cover_image is not None:
        post.cover_image = post_data.cover_image
    if post_data.tag_ids is not None:
        post.tags = _get_tags_by_ids(db, post_data.tag_ids)

    # 状态变更：草稿 → 发布时记录发布时间
    if post_data.status is not None and post_data.status != post.status:
        post.status = post_data.status
        if post_data.status == "published" and post.published_at is None:
            post.published_at = datetime.now(timezone.utc)

    post.updated_at = datetime.now(timezone.utc)
    db.commit()
    db.refresh(post)
    logger.info("文章更新成功：id=%s", post.id)
    return post


def delete_post(db: Session, post: Post, current_user: User) -> None:
    """删除文章，仅作者或管理员可操作。

    Raises:
        HTTPException 403: 无权限
    """
    if post.author_id != current_user.id and not current_user.is_admin:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="无权限删除此文章",
        )
    db.delete(post)
    db.commit()
    logger.info("文章删除成功：id=%s", post.id)
