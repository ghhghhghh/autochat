"""大模型配置相关Schema"""
from typing import Optional

from pydantic import BaseModel, Field


class ModelCreate(BaseModel):
    """创建模型请求"""

    display_name: str = Field(..., min_length=1, max_length=100, description="用户自定义名称")
    provider: str = Field(..., description="提供商: openai/claude/local")
    api_key: str = Field(..., description="API密钥")
    base_url: Optional[str] = Field(None, description="API基础地址")
    model_name: str = Field(..., min_length=1, max_length=100, description="模型名称")
    temperature: float = Field(0.7, ge=0, le=2, description="温度参数")
    max_tokens: int = Field(2000, ge=1, le=128000, description="最大token数")
    is_default: bool = Field(False, description="是否默认模型")


class ModelUpdate(BaseModel):
    """更新模型请求"""

    display_name: Optional[str] = Field(None, min_length=1, max_length=100)
    provider: Optional[str] = None
    api_key: Optional[str] = None
    base_url: Optional[str] = None
    model_name: Optional[str] = Field(None, min_length=1, max_length=100)
    temperature: Optional[float] = Field(None, ge=0, le=2)
    max_tokens: Optional[int] = Field(None, ge=1, le=128000)
    is_default: Optional[bool] = None


class ModelResponse(BaseModel):
    """模型响应"""

    id: int
    display_name: str
    provider: str
    base_url: Optional[str] = None
    model_name: str
    temperature: float
    max_tokens: int
    is_default: bool
    created_at: Optional[str] = None

    class Config:
        from_attributes = True


class ModelTestRequest(BaseModel):
    """测试模型连接请求"""

    provider: str = Field(..., description="提供商: openai/claude/local")
    api_key: str = Field(..., description="API密钥")
    base_url: Optional[str] = Field(None, description="API基础地址")
    model_name: str = Field(..., description="模型名称")
