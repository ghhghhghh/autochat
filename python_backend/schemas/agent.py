"""Agent对话相关Schema"""
from typing import Optional

from pydantic import BaseModel, Field


class AgentChatRequest(BaseModel):
    """Agent对话请求"""

    message: str = Field(..., min_length=1, description="客户消息")
    customer_name: str = Field(..., min_length=1, description="客户昵称")
    conversation_id: Optional[str] = Field(None, description="会话ID，用于恢复短时会话")


class AgentChatResponse(BaseModel):
    """Agent对话响应"""

    reply: str = Field(..., description="回复内容")
    confidence: float = Field(..., ge=0, le=1, description="置信度")
    auto_send: bool = Field(..., description="是否已自动发送")
    conversation_id: Optional[str] = Field(None, description="会话ID")
