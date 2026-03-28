"""评论路由：发表、删除、审核。"""
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.user import User
from app.schemas.comment import CommentCreate, CommentResponse
from app.services import comment_service
from app.utils.dependencies import get_current_user
from app.utils.response import success

router = APIRouter(tags=["评论"])


@router.post("", summary="发表评论", status_code=201)
def create_comment(
    comment_data: CommentCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """发表评论或回复（需要登录）。parent_id 不填为顶级评论，填写则为回复。"""
    comment = comment_service.create_comment(db, comment_data, current_user)
    return success(
        data=CommentResponse.model_validate(comment).model_dump(mode="json"),
        message="评论发表成功",
        code=201,
    )


@router.delete("/{comment_id}", summary="删除评论")
def delete_comment(
    comment_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """删除评论，仅评论作者或管理员可操作。"""
    comment_service.delete_comment(db, comment_id, current_user)
    return success(data=None, message="评论删除成功")


@router.put("/{comment_id}/approve", summary="审核通过评论")
def approve_comment(
    comment_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """将评论标记为审核通过（仅管理员）。"""
    comment = comment_service.approve_comment(db, comment_id, current_user)
    return success(
        data=CommentResponse.model_validate(comment).model_dump(mode="json"),
        message="评论审核通过",
    )
