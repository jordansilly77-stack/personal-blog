"""标签相关的 Pydantic 请求/响应模型。"""
import re

from pydantic import BaseModel, ConfigDict, Field, field_validator


class TagCreate(BaseModel):
    """创建标签请求体。"""

    name: str = Field(..., min_length=1, max_length=50, description="标签名称")
    slug: str = Field(..., min_length=1, max_length=50, description="URL 友好标识")
    color: str = Field("#6366f1", description="标签颜色，格式 #RRGGBB")

    @field_validator("color")
    @classmethod
    def validate_color(cls, v: str) -> str:
        """颜色必须为 #RRGGBB 格式。"""
        if not re.match(r"^#[0-9a-fA-F]{6}$", v):
            raise ValueError("颜色格式错误，需为 #RRGGBB（如 #3b82f6）")
        return v.lower()

    @field_validator("slug")
    @classmethod
    def validate_slug(cls, v: str) -> str:
        """slug 只允许小写字母、数字和连字符。"""
        if not re.match(r"^[a-z0-9-]+$", v):
            raise ValueError("slug 只允许小写字母、数字和连字符")
        return v


class TagResponse(BaseModel):
    """标签响应模型，包含关联文章数量。"""

    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    slug: str
    color: str
    post_count: int = 0
