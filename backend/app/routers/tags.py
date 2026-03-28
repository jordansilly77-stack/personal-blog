"""标签路由：列表、创建、删除、标签下的文章列表。"""
from fastapi import APIRouter, Depends, Query
from fastapi import status as http_status
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.user import User
from app.schemas.post import PostListResponse, PostSummary
from app.schemas.tag import TagCreate, TagResponse
from app.services import post_service, tag_service
from app.utils.dependencies import get_current_user
from app.utils.response import success

router = APIRouter(tags=["标签"])


@router.get("", summary="所有标签")
def list_tags(db: Session = Depends(get_db)):
    """返回全部标签，附带每个标签下已发布文章数量。"""
    tags = tag_service.list_tags(db)
    return success(data=[TagResponse(**t).model_dump() for t in tags])


@router.post("", summary="新建标签", status_code=201)
def create_tag(
    tag_data: TagCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """创建标签（仅管理员）。"""
    tag = tag_service.create_tag(db, tag_data, current_user)
    return success(
        data=TagResponse(**tag).model_dump(),
        message="标签创建成功",
        code=201,
    )


@router.delete("/{tag_id}", summary="删除标签")
def delete_tag(
    tag_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """删除标签（仅管理员）。关联文章不受影响，仅解除绑定关系。"""
    tag_service.delete_tag(db, tag_id, current_user)
    return success(data=None, message="标签删除成功")


@router.get("/{slug}/posts", summary="标签下的文章列表")
def list_posts_by_tag(
    slug: str,
    page: int = Query(1, ge=1, description="页码"),
    size: int = Query(10, ge=1, le=100, description="每页数量"),
    db: Session = Depends(get_db),
):
    """获取指定标签下的已发布文章列表，支持分页。标签不存在时返回 404。"""
    # 验证标签存在
    tag_service.get_tag_by_slug(db, slug)

    result = post_service.list_posts(
        db, page=page, size=size, tag_slug=slug, status_filter="published"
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
