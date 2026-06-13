"""脚本控制器"""
import logging
import os
from typing import List, Optional

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from models.database import async_session
from models.script import Script
from services.script_runner import script_runner

logger = logging.getLogger("autochat.script")


class ScriptController:
    """脚本业务逻辑控制器"""

    async def get_scripts(self, platform_key: Optional[str] = None) -> List[dict]:
        """获取脚本列表"""
        async with async_session() as session:
            stmt = select(Script).order_by(Script.created_at.desc())
            if platform_key:
                stmt = stmt.where(Script.platform_key == platform_key)

            result = await session.execute(stmt)
            scripts = result.scalars().all()
            return [s.to_dict() for s in scripts]

    async def get_script_by_id(self, script_id: int) -> Optional[dict]:
        """根据ID获取脚本"""
        async with async_session() as session:
            stmt = select(Script).where(Script.id == script_id)
            result = await session.execute(stmt)
            script = result.scalar_one_or_none()
            return script.to_dict() if script else None

    async def upload_script(
        self,
        platform_key: str,
        original_name: str,
        content: bytes,
        description: Optional[str] = None,
    ) -> dict:
        """上传脚本"""
        # 保存文件
        filename = script_runner.save_script(platform_key, original_name, content)

        # 保存数据库记录
        async with async_session() as session:
            script = Script(
                platform_key=platform_key,
                filename=filename,
                original_name=original_name,
                description=description,
                is_active=True,
            )
            session.add(script)
            await session.commit()
            await session.refresh(script)

            logger.info(f"上传脚本: {original_name} -> {filename}")
            return script.to_dict()

    async def delete_script(self, script_id: int) -> bool:
        """删除脚本"""
        async with async_session() as session:
            stmt = select(Script).where(Script.id == script_id)
            result = await session.execute(stmt)
            script = result.scalar_one_or_none()

            if not script:
                return False

            # 删除文件
            script_runner.delete_script(script.platform_key, script.filename)

            # 删除数据库记录
            await session.delete(script)
            await session.commit()

            logger.info(f"删除脚本: {script.original_name}")
            return True

    async def run_script(
        self, script_id: int, platform_key: str, page=None, context=None
    ) -> dict:
        """运行脚本"""
        async with async_session() as session:
            stmt = select(Script).where(
                Script.id == script_id,
                Script.platform_key == platform_key,
            )
            result = await session.execute(stmt)
            script = result.scalar_one_or_none()

            if not script:
                return {"success": False, "error": "脚本不存在"}

            if not script.is_active:
                return {"success": False, "error": "脚本已禁用"}

            # 执行脚本
            return await script_runner.run_script(
                script_id=script_id,
                platform_key=platform_key,
                filename=script.filename,
                page=page,
                context=context,
            )

    async def get_active_script(self, platform_key: str) -> Optional[dict]:
        """获取平台的活动脚本"""
        async with async_session() as session:
            stmt = (
                select(Script)
                .where(
                    Script.platform_key == platform_key,
                    Script.is_active == True,
                )
                .order_by(Script.created_at.desc())
                .limit(1)
            )
            result = await session.execute(stmt)
            script = result.scalar_one_or_none()
            return script.to_dict() if script else None
