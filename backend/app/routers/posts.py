"""文章路由：CRUD 操作。"""
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.user import User
from app.schemas.post import PostCreate, PostDetail, PostListResponse, PostSummary, PostUpdate
from app.services import post_service
from app.utils.dependencies import get_current_user
from app.utils.response import success

router = APIRouter(tags=["文章"])


@router.get("", summary="文章列表")
def list_posts(
    page: int = Query(1, ge=1, description="页码"),
    size: int = Query(10, ge=1, le=100, description="每页数量"),
    tag: str | None = Query(None, description="按标签 slug 过滤"),
    q: str | None = Query(None, description="关键词搜索"),
    status: str = Query("published", description="状态过滤：draft/published"),
    db: Session = Depends(get_db),
):
    """获取文章列表，支持分页、标签过滤和关键词搜索。"""
    result = post_service.list_posts(
        db, page=page, size=size, tag_slug=tag, keyword=q, status_filter=status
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
def get_post(slug: str, db: Session = Depends(get_db)):
    """通过 slug 获取文章详情，自动增加阅读数。"""
    post = post_service.get_post_by_slug(db, slug, increment_view=True)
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
