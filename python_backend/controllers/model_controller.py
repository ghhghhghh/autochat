"""大模型配置控制器"""
import logging
from typing import List, Optional

import httpx
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from models.database import async_session
from models.llm_model import LLMModel
from schemas.model import ModelCreate, ModelUpdate, ModelTestRequest
from services.encryption import encryption_service

logger = logging.getLogger("autochat.model")


class ModelController:
    """大模型配置业务逻辑控制器"""

    async def get_all_models(self, include_key: bool = False) -> List[dict]:
        """获取所有模型配置"""
        async with async_session() as session:
            stmt = select(LLMModel).order_by(LLMModel.id)
            result = await session.execute(stmt)
            models = result.scalars().all()

            results = []
            for model in models:
                data = model.to_dict(include_key=include_key)
                # 如果需要包含密钥，解密
                if include_key and data.get("api_key"):
                    data["api_key"] = encryption_service.decrypt(data["api_key"])
                results.append(data)

            return results

    async def get_model_by_id(self, model_id: int, include_key: bool = False) -> Optional[dict]:
        """根据ID获取模型配置"""
        async with async_session() as session:
            stmt = select(LLMModel).where(LLMModel.id == model_id)
            result = await session.execute(stmt)
            model = result.scalar_one_or_none()

            if not model:
                return None

            data = model.to_dict(include_key=include_key)
            # 如果需要包含密钥，解密
            if include_key and data.get("api_key"):
                data["api_key"] = encryption_service.decrypt(data["api_key"])
            return data

    async def get_default_model(self) -> Optional[dict]:
        """获取默认模型配置（包含解密的密钥）"""
        async with async_session() as session:
            stmt = select(LLMModel).where(LLMModel.is_default == True)
            result = await session.execute(stmt)
            model = result.scalar_one_or_none()

            if not model:
                return None

            data = model.to_dict(include_key=True)
            data["api_key"] = encryption_service.decrypt(data["api_key"])
            return data

    async def create_model(self, data: ModelCreate) -> dict:
        """创建模型配置"""
        async with async_session() as session:
            # 如果设置为默认，取消其他默认
            if data.is_default:
                await self._clear_default(session)

            # 加密API密钥
            encrypted_key = encryption_service.encrypt(data.api_key)

            model = LLMModel(
                display_name=data.display_name,
                provider=data.provider,
                api_key=encrypted_key,
                base_url=data.base_url,
                model_name=data.model_name,
                temperature=data.temperature,
                max_tokens=data.max_tokens,
                is_default=data.is_default,
            )
            session.add(model)
            await session.commit()
            await session.refresh(model)

            logger.info(f"创建模型配置: {model.display_name} ({model.provider}/{model.model_name})")
            return model.to_dict()

    async def update_model(self, model_id: int, data: ModelUpdate) -> Optional[dict]:
        """更新模型配置"""
        async with async_session() as session:
            stmt = select(LLMModel).where(LLMModel.id == model_id)
            result = await session.execute(stmt)
            model = result.scalar_one_or_none()

            if not model:
                return None

            # 如果设置为默认，取消其他默认
            if data.is_default:
                await self._clear_default(session)

            # 更新字段
            if data.display_name is not None:
                model.display_name = data.display_name
            if data.provider is not None:
                model.provider = data.provider
            if data.api_key is not None:
                model.api_key = encryption_service.encrypt(data.api_key)
            if data.base_url is not None:
                model.base_url = data.base_url
            if data.model_name is not None:
                model.model_name = data.model_name
            if data.temperature is not None:
                model.temperature = data.temperature
            if data.max_tokens is not None:
                model.max_tokens = data.max_tokens
            if data.is_default is not None:
                model.is_default = data.is_default

            await session.commit()
            await session.refresh(model)

            logger.info(f"更新模型配置: {model.display_name}")
            return model.to_dict()

    async def delete_model(self, model_id: int) -> bool:
        """删除模型配置"""
        async with async_session() as session:
            stmt = select(LLMModel).where(LLMModel.id == model_id)
            result = await session.execute(stmt)
            model = result.scalar_one_or_none()

            if not model:
                return False

            await session.delete(model)
            await session.commit()

            logger.info(f"删除模型配置: {model.display_name}")
            return True

    async def set_default(self, model_id: int) -> Optional[dict]:
        """设置为默认模型"""
        async with async_session() as session:
            # 取消所有默认
            await self._clear_default(session)

            # 设置新的默认
            stmt = select(LLMModel).where(LLMModel.id == model_id)
            result = await session.execute(stmt)
            model = result.scalar_one_or_none()

            if not model:
                return None

            model.is_default = True
            await session.commit()
            await session.refresh(model)

            logger.info(f"设置默认模型: {model.display_name}")
            return model.to_dict()

    async def test_connection(self, data: ModelTestRequest) -> dict:
        """测试模型连接"""
        # 根据provider确定API地址
        base_url = data.base_url
        if not base_url:
            if data.provider == "openai":
                base_url = "https://api.openai.com/v1"
            elif data.provider == "claude":
                base_url = "https://api.anthropic.com/v1"
            else:
                return {"success": False, "message": "本地模型需要提供API地址"}

        # 构建测试请求
        url = f"{base_url}/chat/completions"
        headers = {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {data.api_key}",
        }
        payload = {
            "model": data.model_name,
            "messages": [{"role": "user", "content": "Hi"}],
            "max_tokens": 10,
        }

        try:
            async with httpx.AsyncClient(timeout=15.0) as client:
                response = await client.post(url, json=payload, headers=headers)

                if response.status_code == 200:
                    return {"success": True, "message": "连接成功"}
                else:
                    try:
                        error_data = response.json()
                        error_msg = error_data.get("error", {}).get("message", f"HTTP {response.status_code}")
                    except:
                        error_msg = f"HTTP {response.status_code}"
                    return {"success": False, "message": error_msg}

        except httpx.TimeoutException:
            return {"success": False, "message": "连接超时"}
        except httpx.ConnectError:
            return {"success": False, "message": "无法连接到服务器"}
        except Exception as e:
            return {"success": False, "message": str(e)}

    async def test_saved_connection(self, model_id: int) -> dict:
        """测试已保存的模型连接"""
        async with async_session() as session:
            stmt = select(LLMModel).where(LLMModel.id == model_id)
            result = await session.execute(stmt)
            model = result.scalar_one_or_none()

            if not model:
                return {"success": False, "message": "模型配置不存在"}

            # 解密API密钥
            api_key = encryption_service.decrypt(model.api_key)

            test_data = ModelTestRequest(
                provider=model.provider,
                api_key=api_key,
                base_url=model.base_url,
                model_name=model.model_name,
            )
            return await self.test_connection(test_data)

    async def _clear_default(self, session: AsyncSession):
        """清除所有默认模型标记"""
        stmt = select(LLMModel).where(LLMModel.is_default == True)
        result = await session.execute(stmt)
        models = result.scalars().all()
        for model in models:
            model.is_default = False
