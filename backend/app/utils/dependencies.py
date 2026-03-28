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

    user = db.get(User, int(user_id))
    if user is None:
        logger.warning("Token 中的用户 ID %s 不存在", user_id)
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="用户不存在",
        )

    return user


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
