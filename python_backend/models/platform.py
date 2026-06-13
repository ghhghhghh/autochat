"""平台数据模型"""
from datetime import datetime
from typing import Optional

from sqlalchemy import Boolean, DateTime, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from .database import Base


class Platform(Base):
    """电商平台模型"""

    __tablename__ = "platforms"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(100), nullable=False, comment="显示名称")
    key: Mapped[str] = mapped_column(String(50), unique=True, nullable=False, comment="内部标识")
    url: Mapped[str] = mapped_column(String(500), nullable=False, comment="登录后首页URL")
    icon: Mapped[Optional[str]] = mapped_column(Text, nullable=True, comment="图标base64或路径")
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, comment="是否启用")
    created_at: Mapped[datetime] = mapped_column(
        DateTime, default=datetime.utcnow, comment="创建时间"
    )

    def to_dict(self) -> dict:
        """转换为字典"""
        return {
            "id": self.id,
            "name": self.name,
            "key": self.key,
            "url": self.url,
            "icon": self.icon,
            "is_active": self.is_active,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }
