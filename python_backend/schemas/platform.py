"""平台相关Schema"""
from typing import Optional

from pydantic import BaseModel, Field


class PlatformCreate(BaseModel):
    """创建/更新平台请求"""

    name: str = Field(..., min_length=1, max_length=100, description="显示名称")
    key: str = Field(..., min_length=1, max_length=50, description="内部标识")
    url: str = Field(..., min_length=1, max_length=500, description="登录后首页URL")
    icon: Optional[str] = Field(None, description="图标base64或路径")
    is_active: bool = Field(True, description="是否启用")


class PlatformUpdate(BaseModel):
    """更新平台请求"""

    name: Optional[str] = Field(None, min_length=1, max_length=100, description="显示名称")
    url: Optional[str] = Field(None, min_length=1, max_length=500, description="登录后首页URL")
    icon: Optional[str] = Field(None, description="图标base64或路径")
    is_active: Optional[bool] = Field(None, description="是否启用")


class PlatformResponse(BaseModel):
    """平台响应"""

    id: int
    name: str
    key: str
    url: str
    icon: Optional[str] = None
    is_active: bool
    created_at: Optional[str] = None

    class Config:
        from_attributes = True
