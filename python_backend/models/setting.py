"""通用设置数据模型"""
from typing import Optional

from sqlalchemy import String, Text
from sqlalchemy.orm import Mapped, mapped_column

from .database import Base


class Setting(Base):
    """通用设置模型"""

    __tablename__ = "settings"

    key: Mapped[str] = mapped_column(String(100), primary_key=True, comment="设置键")
    value: Mapped[Optional[str]] = mapped_column(Text, nullable=True, comment="设置值")

    def to_dict(self) -> dict:
        """转换为字典"""
        return {
            "key": self.key,
            "value": self.value,
        }
