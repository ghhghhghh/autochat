"""大模型配置数据模型"""
from datetime import datetime
from typing import Optional

from sqlalchemy import Boolean, DateTime, Float, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from .database import Base


class LLMModel(Base):
    """大模型配置模型"""

    __tablename__ = "llm_models"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    display_name: Mapped[str] = mapped_column(String(100), nullable=False, comment="用户自定义名称")
    provider: Mapped[str] = mapped_column(
        String(20), nullable=False, comment="提供商: openai/claude/local"
    )
    api_key: Mapped[str] = mapped_column(Text, nullable=False, comment="加密后的API密钥")
    base_url: Mapped[Optional[str]] = mapped_column(
        String(500), nullable=True, comment="API基础地址"
    )
    model_name: Mapped[str] = mapped_column(String(100), nullable=False, comment="模型名称")
    temperature: Mapped[float] = mapped_column(Float, default=0.7, comment="温度参数")
    max_tokens: Mapped[int] = mapped_column(Integer, default=2000, comment="最大token数")
    is_default: Mapped[bool] = mapped_column(Boolean, default=False, comment="是否默认模型")
    created_at: Mapped[datetime] = mapped_column(
        DateTime, default=datetime.utcnow, comment="创建时间"
    )

    def to_dict(self, include_key: bool = False) -> dict:
        """转换为字典"""
        data = {
            "id": self.id,
            "display_name": self.display_name,
            "provider": self.provider,
            "base_url": self.base_url,
            "model_name": self.model_name,
            "temperature": self.temperature,
            "max_tokens": self.max_tokens,
            "is_default": self.is_default,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }
        if include_key:
            data["api_key"] = self.api_key
        return data
