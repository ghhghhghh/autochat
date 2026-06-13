"""平台控制器"""
import logging
from typing import List, Optional

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from models.database import async_session
from models.platform import Platform
from schemas.platform import PlatformCreate, PlatformUpdate

logger = logging.getLogger("autochat.platform")


class PlatformController:
    """平台业务逻辑控制器"""

    # 默认平台列表
    DEFAULT_PLATFORMS = [
        {
            "name": "淘宝",
            "key": "taobao",
            "url": "https://myseller.taobao.com",
        },
        {
            "name": "京东",
            "key": "jd",
            "url": "https://mc.jd.com",
        },
        {
            "name": "拼多多",
            "key": "pdd",
            "url": "https://mms.pinduoduo.com",
        },
    ]

    async def init_default_platforms(self):
        """初始化默认平台"""
        async with async_session() as session:
            for platform_data in self.DEFAULT_PLATFORMS:
                # 检查是否已存在
                stmt = select(Platform).where(Platform.key == platform_data["key"])
                result = await session.execute(stmt)
                if not result.scalar_one_or_none():
                    platform = Platform(**platform_data)
                    session.add(platform)
                    logger.info(f"创建默认平台: {platform_data['name']}")
            await session.commit()

    async def get_all_platforms(self) -> List[dict]:
        """获取所有平台"""
        async with async_session() as session:
            stmt = select(Platform).order_by(Platform.id)
            result = await session.execute(stmt)
            platforms = result.scalars().all()
            return [p.to_dict() for p in platforms]

    async def get_platform_by_key(self, key: str) -> Optional[dict]:
        """根据key获取平台"""
        async with async_session() as session:
            stmt = select(Platform).where(Platform.key == key)
            result = await session.execute(stmt)
            platform = result.scalar_one_or_none()
            return platform.to_dict() if platform else None

    async def create_platform(self, data: PlatformCreate) -> dict:
        """创建平台"""
        async with async_session() as session:
            # 检查key是否已存在
            stmt = select(Platform).where(Platform.key == data.key)
            result = await session.execute(stmt)
            if result.scalar_one_or_none():
                raise ValueError(f"平台标识 '{data.key}' 已存在")

            platform = Platform(
                name=data.name,
                key=data.key,
                url=data.url,
                icon=data.icon,
                is_active=data.is_active,
            )
            session.add(platform)
            await session.commit()
            await session.refresh(platform)

            logger.info(f"创建平台: {platform.name} ({platform.key})")
            return platform.to_dict()

    async def update_platform(self, key: str, data: PlatformUpdate) -> Optional[dict]:
        """更新平台"""
        async with async_session() as session:
            stmt = select(Platform).where(Platform.key == key)
            result = await session.execute(stmt)
            platform = result.scalar_one_or_none()

            if not platform:
                return None

            # 更新字段
            if data.name is not None:
                platform.name = data.name
            if data.url is not None:
                platform.url = data.url
            if data.icon is not None:
                platform.icon = data.icon
            if data.is_active is not None:
                platform.is_active = data.is_active

            await session.commit()
            await session.refresh(platform)

            logger.info(f"更新平台: {platform.name} ({platform.key})")
            return platform.to_dict()

    async def delete_platform(self, key: str) -> bool:
        """删除平台"""
        async with async_session() as session:
            stmt = select(Platform).where(Platform.key == key)
            result = await session.execute(stmt)
            platform = result.scalar_one_or_none()

            if not platform:
                return False

            await session.delete(platform)
            await session.commit()

            logger.info(f"删除平台: {platform.name} ({platform.key})")
            return True
