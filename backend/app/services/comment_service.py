"""评论业务逻辑：发表、查询（树形）、删除、审核。"""
import logging

from fastapi import HTTPException, status
from sqlalchemy.orm import Session, joinedload

from app.models.comment import Comment
from app.models.post import Post
from app.models.user import User
from app.schemas.comment import CommentCreate

logger = logging.getLogger(__name__)


def create_comment(db: Session, comment_data: CommentCreate, author: User) -> Comment:
    """发表评论或回复。

    Args:
        db: 数据库会话
        comment_data: 评论内容（post_id, content, parent_id）
        author: 当前登录用户

    Returns:
        新创建的 Comment 对象

    Raises:
        HTTPException 404: 文章不存在
        HTTPException 404: 父评论不存在或不属于该文章
        HTTPException 400: 不允许超过两层嵌套（回复的回复）
    """
    # 验证文章存在
    post = db.get(Post, comment_data.post_id)
    if not post:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="文章不存在",
        )

    # 验证父评论
    if comment_data.parent_id is not None:
        parent = db.get(Comment, comment_data.parent_id)
        if not parent or parent.post_id != comment_data.post_id:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="父评论不存在或不属于该文章",
            )
        # 只允许两层嵌套：顶级评论 → 回复。不允许回复的回复
        if parent.parent_id is not None:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="最多支持两层评论嵌套",
            )

    comment = Comment(
        post_id=comment_data.post_id,
        author_id=author.id,
        parent_id=comment_data.parent_id,
        content=comment_data.content,
    )
    db.add(comment)
    db.commit()
    db.refresh(comment)
    # 显式访问 author，触发 SQLAlchemy lazy-load，避免序列化时再额外查询
    _ = comment.author
    logger.info("评论发表成功：id=%s, post_id=%s, author=%s", comment.id, post.id, author.id)
    return comment


def get_comments_by_post(db: Session, post_id: int) -> list[dict]:
    """查询文章的全部评论，组装为树形结构返回。

    只返回 is_approved=True 的评论。
    一次查询所有评论，在 Python 中组装树，避免 N+1 查询。

    Args:
        db: 数据库会话
        post_id: 文章 ID

    Returns:
        树形评论列表，每条顶级评论包含 replies 子列表
    """
    comments = (
        db.query(Comment)
        .options(joinedload(Comment.author))
        .filter(
            Comment.post_id == post_id,
            Comment.is_approved.is_(True),
        )
        .order_by(Comment.created_at.asc())
        .all()
    )

    # 按 parent_id 分组；只挂载到已审核的父评论下，防止孤儿回复被丢弃
    approved_ids = {c.id for c in comments}
    top_level: list[Comment] = []
    replies_map: dict[int, list[Comment]] = {}

    for c in comments:
        if c.parent_id is None:
            top_level.append(c)
        elif c.parent_id in approved_ids:
            replies_map.setdefault(c.parent_id, []).append(c)
        # else: 父评论未通过审核，跳过该回复（不对外暴露）

    def to_dict(comment: Comment, include_replies: bool = True) -> dict:
        """将 Comment ORM 对象转为字典，可选包含 replies。"""
        data = {
            "id": comment.id,
            "post_id": comment.post_id,
            "parent_id": comment.parent_id,
            "content": comment.content,
            "is_approved": comment.is_approved,
            "created_at": comment.created_at.isoformat(),
            "author": {
                "id": comment.author.id,
                "username": comment.author.username,
                "is_admin": comment.author.is_admin,
            },
        }
        if include_replies:
            data["replies"] = [
                to_dict(r, include_replies=False)
                for r in replies_map.get(comment.id, [])
            ]
        return data

    return [to_dict(c) for c in top_level]


def delete_comment(db: Session, comment_id: int, current_user: User) -> None:
    """删除评论，仅评论作者或管理员可操作。

    Raises:
        HTTPException 404: 评论不存在
        HTTPException 403: 无权限删除
    """
    comment = db.get(Comment, comment_id)
    if not comment:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="评论不存在",
        )
    if comment.author_id != current_user.id and not current_user.is_admin:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="无权限删除此评论",
        )
    db.delete(comment)
    db.commit()
    logger.info("评论删除成功：id=%s, operator=%s", comment_id, current_user.id)


def approve_comment(db: Session, comment_id: int, current_user: User) -> Comment:
    """审核通过评论（仅管理员）。

    Raises:
        HTTPException 404: 评论不存在
        HTTPException 403: 无管理员权限
    """
    if not current_user.is_admin:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="需要管理员权限",
        )
    comment = db.get(Comment, comment_id)
    if not comment:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="评论不存在",
        )
    comment.is_approved = True
    db.commit()
    db.refresh(comment)
    logger.info("评论审核通过：id=%s, admin=%s", comment_id, current_user.id)
    return comment
