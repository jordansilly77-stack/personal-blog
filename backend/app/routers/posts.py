"""文章路由：CRUD 操作。"""
from fastapi import APIRouter, Depends, HTTPException, Query
from fastapi import status as http_status
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.post import Post
from app.models.user import User
from app.schemas.post import PostCreate, PostDetail, PostListResponse, PostSummary, PostUpdate
from app.services import comment_service, post_service
from app.utils.dependencies import get_current_user, get_optional_current_user
from app.utils.response import success

router = APIRouter(tags=["文章"])


@router.get("", summary="文章列表")
def list_posts(
    page: int = Query(1, ge=1, description="页码"),
    size: int = Query(10, ge=1, le=100, description="每页数量"),
    tag: str | None = Query(None, description="按标签 slug 过滤"),
    q: str | None = Query(None, description="关键词搜索"),
    status: str = Query("published", description="状态过滤：draft/published", pattern="^(draft|published)$"),
    db: Session = Depends(get_db),
    current_user: User | None = Depends(get_optional_current_user),
):
    """获取文章列表，支持分页、标签过滤和关键词搜索。

    权限规则：
    - 未登录：只能查 published 文章（忽略 status 参数）
    - 已登录普通用户：?status=draft 只返回自己的草稿
    - 管理员：?status=draft 返回所有草稿
    """
    if status == "draft":
        if current_user is None:
            raise HTTPException(
                status_code=http_status.HTTP_401_UNAUTHORIZED,
                detail="查看草稿需要登录",
            )
        # 普通用户只能查自己的草稿
        author_id = None if current_user.is_admin else current_user.id
        result = post_service.list_posts(
            db, page=page, size=size, tag_slug=tag, keyword=q,
            status_filter="draft", author_id=author_id,
        )
    else:
        result = post_service.list_posts(
            db, page=page, size=size, tag_slug=tag, keyword=q,
            status_filter="published",
        )

    items = [PostSummary.model_validate(p).model_dump(mode="json") for p in result["items"]]
    return success(
        data=PostListResponse(
            items=items,
            total=result["total"],
            page=result["page"],
            size=result["size"],
            pages=result["pages"],
        ).model_dump(mode="json")
    )


@router.get("/{slug}", summary="文章详情")
def get_post(
    slug: str,
    db: Session = Depends(get_db),
    current_user: User | None = Depends(get_optional_current_user),
):
    """通过 slug 获取文章详情，自动增加阅读数。

    草稿文章仅对作者本人和管理员可见，其他人返回 404。
    """
    post = post_service.get_post_by_slug(db, slug)

    # 草稿权限检查
    if post.status == "draft":
        if current_user is None or (
            post.author_id != current_user.id and not current_user.is_admin
        ):
            raise HTTPException(
                status_code=http_status.HTTP_404_NOT_FOUND,
                detail="文章不存在",
            )

    post_service.increment_view_count(db, post)
    return success(data=PostDetail.model_validate(post).model_dump(mode="json"))


@router.post("", summary="创建文章", status_code=201)
def create_post(
    post_data: PostCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """创建新文章，需要登录。"""
    post = post_service.create_post(db, post_data, current_user)
    return success(
        data=PostDetail.model_validate(post).model_dump(mode="json"),
        message="文章创建成功",
        code=201,
    )


@router.put("/{post_id}", summary="更新文章")
def update_post(
    post_id: int,
    post_data: PostUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """更新文章，仅作者或管理员可操作。"""
    post = post_service.get_post_by_id(db, post_id)
    updated = post_service.update_post(db, post, post_data, current_user)
    return success(
        data=PostDetail.model_validate(updated).model_dump(mode="json"),
        message="文章更新成功",
    )


@router.get("/{post_id}/comments", summary="文章评论列表")
def get_post_comments(post_id: int, db: Session = Depends(get_db)):
    """获取指定文章的所有已通过评论，返回树形结构（顶级评论包含 replies）。

    草稿文章不对外暴露评论，返回 404。
    """
    post = db.get(Post, post_id)
    if not post or post.status != "published":
        raise HTTPException(
            status_code=http_status.HTTP_404_NOT_FOUND,
            detail="文章不存在",
        )
    tree = comment_service.get_comments_by_post(db, post_id)
    return success(data=tree)


@router.delete("/{post_id}", summary="删除文章")
def delete_post(
    post_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """删除文章，仅作者或管理员可操作。"""
    post = post_service.get_post_by_id(db, post_id)
    post_service.delete_post(db, post, current_user)
    return success(data=None, message="文章删除成功")
