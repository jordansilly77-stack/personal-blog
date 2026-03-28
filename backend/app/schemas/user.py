"""用户相关的 Pydantic 请求/响应模型。"""
from datetime import datetime

from pydantic import BaseModel, ConfigDict, EmailStr, field_validator


class UserCreate(BaseModel):
    """用户注册请求体。"""

    username: str
    email: EmailStr
    password: str

    @field_validator("username")
    @classmethod
    def validate_username(cls, v: str) -> str:
        """用户名长度 2-50 字符。"""
        v = v.strip()
        if len(v) < 2:
            raise ValueError("用户名至少 2 个字符")
        if len(v) > 50:
            raise ValueError("用户名不能超过 50 个字符")
        return v

    @field_validator("password")
    @classmethod
    def validate_password(cls, v: str) -> str:
        """密码至少 6 个字符。"""
        if len(v) < 6:
            raise ValueError("密码至少 6 个字符")
        return v


class UserLogin(BaseModel):
    """用户登录请求体。"""

    email: EmailStr
    password: str


class UserResponse(BaseModel):
    """用户信息响应，包含完整资料（不含密码）。"""

    model_config = ConfigDict(from_attributes=True)

    id: int
    username: str
    email: str
    avatar_url: str | None
    bio: str | None
    is_admin: bool
    created_at: datetime


class UserBrief(BaseModel):
    """用户简要信息，用于登录响应中的 user 字段。"""

    model_config = ConfigDict(from_attributes=True)

    id: int
    username: str
    is_admin: bool


class TokenResponse(BaseModel):
    """登录成功响应中的 token 信息。"""

    access_token: str
    token_type: str = "bearer"
    user: UserBrief


class UserUpdate(BaseModel):
    """修改个人资料请求体，所有字段可选。"""

    username: str | None = None
    avatar_url: str | None = None
    bio: str | None = None


class PasswordChange(BaseModel):
    """修改密码请求体。"""

    old_password: str
    new_password: str

    @field_validator("new_password")
    @classmethod
    def validate_new_password(cls, v: str) -> str:
        """新密码至少 6 个字符。"""
        if len(v) < 6:
            raise ValueError("新密码至少 6 个字符")
        return v
