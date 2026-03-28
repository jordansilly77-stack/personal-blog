"""FastAPI 公共依赖注入。"""
import logging

from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.user import User
from app.utils.security import decode_access_token

logger = logging.getLogger(__name__)

# tokenUrl 指向登录端点，供 Swagger UI 的 Authorize 按钮使用
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/auth/login")
# auto_error=False：没有 Token 时不自动报错，用于可选认证场景
oauth2_scheme_optional = OAuth2PasswordBearer(tokenUrl="/api/auth/login", auto_error=False)


def get_current_user(
    token: str = Depends(oauth2_scheme),
    db: Session = Depends(get_db),
) -> User:
    """从 JWT Token 中解析当前登录用户。

    Raises:
        HTTPException 401: Token 无效、过期或用户不存在
    """
    payload = decode_access_token(token)
    if payload is None:
        logger.warning("Token 解码失败或已过期")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token 无效或已过期",
        )

    user_id: str | None = payload.get("sub")
    if user_id is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token 无效：缺少用户标识",
        )

    try:
        user_id_int = int(user_id)
    except (ValueError, TypeError):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token 无效：用户标识格式错误",
        )

    user = db.get(User, user_id_int)
    if user is None:
        logger.warning("Token 中的用户 ID %s 不存在", user_id)
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="用户不存在",
        )

    return user


def get_optional_current_user(
    token: str | None = Depends(oauth2_scheme_optional),
    db: Session = Depends(get_db),
) -> User | None:
    """可选认证：有 Token 则解析用户，无 Token 则返回 None。

    适用于公开接口中需要识别身份但不强制登录的场景（如文章列表）。
    Token 格式错误仍会返回 None（不报错）。
    """
    if token is None:
        return None
    payload = decode_access_token(token)
    if payload is None:
        return None
    user_id = payload.get("sub")
    if user_id is None:
        return None
    try:
        return db.get(User, int(user_id))
    except (ValueError, TypeError):
        return None


def get_current_admin(current_user: User = Depends(get_current_user)) -> User:
    """确保当前用户为管理员。

    Raises:
        HTTPException 403: 当前用户无管理员权限
    """
    if not current_user.is_admin:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="需要管理员权限",
        )
    return current_user
