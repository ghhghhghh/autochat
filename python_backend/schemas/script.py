"""脚本相关Schema"""
from typing import Optional

from pydantic import BaseModel, Field


class ScriptUpload(BaseModel):
    """脚本上传请求"""

    platform_key: str = Field(..., description="关联平台标识")
    description: Optional[str] = Field(None, description="脚本描述")


class ScriptResponse(BaseModel):
    """脚本响应"""

    id: int
    platform_key: str
    filename: str
    original_name: str
    description: Optional[str] = None
    is_active: bool
    created_at: Optional[str] = None

    class Config:
        from_attributes = True


class ScriptRunRequest(BaseModel):
    """运行脚本请求"""

    script_id: int = Field(..., description="脚本ID")
    platform_key: str = Field(..., description="平台标识")


class CaptchaInput(BaseModel):
    """验证码输入"""

    captcha_text: str = Field(..., description="用户输入的验证码")
