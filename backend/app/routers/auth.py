"""认证路由：注册、登录、刷新 Token、获取当前用户。"""
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.user import User
from app.schemas.user import TokenResponse, UserBrief, UserCreate, UserLogin, UserResponse
from app.services import auth_service
from app.utils.dependencies import get_current_user
from app.utils.response import success

router = APIRouter(tags=["认证"])


@router.post("/register", summary="用户注册")
def register(user_data: UserCreate, db: Session = Depends(get_db)):
    """注册新账号，返回用户基本信息。"""
    user = auth_service.register(db, user_data)
    return success(
        data=UserResponse.model_validate(user).model_dump(mode="json"),
        message="注册成功",
    )


@router.post("/login", summary="用户登录")
def login(credentials: UserLogin, db: Session = Depends(get_db)):
    """邮箱 + 密码登录，返回 JWT Token 和用户简要信息。"""
    user = auth_service.authenticate(db, credentials.email, credentials.password)
    token = auth_service.create_token_for_user(user)
    return success(
        data=TokenResponse(
            access_token=token,
            user=UserBrief.model_validate(user),
        ).model_dump(mode="json"),
        message="登录成功",
    )


@router.post("/refresh", summary="刷新 Token")
def refresh_token(current_user: User = Depends(get_current_user)):
    """使用有效 Token 换取新 Token，延长登录有效期。"""
    new_token = auth_service.create_token_for_user(current_user)
    return success(data={"access_token": new_token}, message="ok")


@router.get("/me", summary="获取当前用户信息")
def get_me(current_user: User = Depends(get_current_user)):
    """返回当前登录用户的完整资料。"""
    return success(
        data=UserResponse.model_validate(current_user).model_dump(mode="json"),
        message="ok",
    )
