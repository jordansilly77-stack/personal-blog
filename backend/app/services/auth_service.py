"""认证业务逻辑：注册、登录、Token 刷新。"""
import logging

from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.models.user import User
from app.schemas.user import UserCreate
from app.utils.security import create_access_token, hash_password, verify_password

logger = logging.getLogger(__name__)


def register(db: Session, user_data: UserCreate) -> User:
    """注册新用户。

    Args:
        db: 数据库会话
        user_data: 注册信息（用户名、邮箱、密码）

    Returns:
        新创建的 User 对象

    Raises:
        HTTPException 409: 邮箱或用户名已存在
    """
    # 检查邮箱是否已注册
    if db.query(User).filter(User.email == user_data.email).first():
        logger.info("注册失败：邮箱 %s 已存在", user_data.email)
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="该邮箱已注册",
        )

    # 检查用户名是否已占用
    if db.query(User).filter(User.username == user_data.username).first():
        logger.info("注册失败：用户名 %s 已存在", user_data.username)
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="该用户名已被占用",
        )

    user = User(
        username=user_data.username,
        email=user_data.email,
        hashed_password=hash_password(user_data.password),
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    logger.info("新用户注册成功：id=%s, username=%s", user.id, user.username)
    return user


def authenticate(db: Session, email: str, password: str) -> User:
    """验证邮箱和密码，返回用户对象。

    Args:
        db: 数据库会话
        email: 用户邮箱
        password: 明文密码

    Returns:
        通过验证的 User 对象

    Raises:
        HTTPException 401: 邮箱不存在或密码错误
    """
    user = db.query(User).filter(User.email == email).first()
    if not user or not verify_password(password, user.hashed_password):
        logger.warning("登录失败：邮箱 %s 验证未通过", email)
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="邮箱或密码错误",
        )
    logger.info("用户登录成功：id=%s", user.id)
    return user


def create_token_for_user(user: User) -> str:
    """为指定用户创建 JWT 访问令牌。

    Args:
        user: 用户对象

    Returns:
        JWT Token 字符串
    """
    return create_access_token({"sub": str(user.id)})
