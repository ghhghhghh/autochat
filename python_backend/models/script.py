"""脚本数据模型"""
from datetime import datetime
from typing import Optional

from sqlalchemy import Boolean, DateTime, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from .database import Base


class Script(Base):
    """自动化脚本模型"""

    __tablename__ = "scripts"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    platform_key: Mapped[str] = mapped_column(
        String(50), nullable=False, comment="关联平台标识"
    )
    filename: Mapped[str] = mapped_column(
        String(255), nullable=False, comment="实际文件名(UUID存储)"
    )
    original_name: Mapped[str] = mapped_column(
        String(255), nullable=False, comment="用户上传时原始文件名"
    )
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True, comment="脚本描述")
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, comment="是否启用")
    created_at: Mapped[datetime] = mapped_column(
        DateTime, default=datetime.utcnow, comment="上传时间"
    )

    def to_dict(self) -> dict:
        """转换为字典"""
        return {
            "id": self.id,
            "platform_key": self.platform_key,
            "filename": self.filename,
            "original_name": self.original_name,
            "description": self.description,
            "is_active": self.is_active,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }
