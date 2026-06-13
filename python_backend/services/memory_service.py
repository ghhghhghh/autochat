"""记忆管理服务 - Chroma向量库集成"""
import logging
from datetime import datetime
from typing import List, Optional

logger = logging.getLogger("autochat.memory")


class MemoryService:
    """客户记忆管理服务

    基于Chroma向量库存储和检索客户交互记忆。
    """

    def __init__(self):
        self._client = None
        self._collection = None
        self._initialized = False

    async def initialize(self):
        """初始化Chroma客户端"""
        if self._initialized:
            return

        try:
            import chromadb
            from config import settings

            # 创建持久化客户端
            self._client = chromadb.PersistentClient(path=settings.CHROMA_DIR)

            # 获取或创建集合
            self._collection = self._client.get_or_create_collection(
                name="customer_memory",
                metadata={"description": "客户交互记忆"}
            )

            self._initialized = True
            logger.info("Chroma向量库初始化成功")

        except ImportError:
            logger.warning("chromadb未安装，记忆功能不可用")
        except Exception as e:
            logger.error(f"Chroma初始化失败: {e}")

    async def add_memory(
        self,
        platform: str,
        customer_name: str,
        customer_id: Optional[str],
        summary: str,
        sentiment: Optional[str] = None,
    ) -> bool:
        """添加记忆

        Args:
            platform: 平台标识
            customer_name: 客户昵称
            customer_id: 客户ID（可选）
            summary: 交互摘要
            sentiment: 情感标签（可选）

        Returns:
            是否添加成功
        """
        if not self._initialized:
            await self.initialize()

        if not self._collection:
            return False

        try:
            # 生成唯一ID
            memory_id = f"{platform}_{customer_name}_{datetime.now().timestamp()}"

            # 构建元数据
            metadata = {
                "platform": platform,
                "customer_name": customer_name,
                "timestamp": datetime.now().isoformat(),
            }
            if customer_id:
                metadata["customer_id"] = customer_id
            if sentiment:
                metadata["sentiment"] = sentiment

            # 添加到集合
            self._collection.add(
                ids=[memory_id],
                documents=[summary],
                metadatas=[metadata],
            )

            logger.info(f"添加记忆: {customer_name} - {summary[:50]}...")
            return True

        except Exception as e:
            logger.error(f"添加记忆失败: {e}")
            return False

    async def search_memory(
        self,
        platform: str,
        customer_name: str,
        query: str,
        n_results: int = 5,
    ) -> List[dict]:
        """搜索记忆

        Args:
            platform: 平台标识
            customer_name: 客户昵称
            query: 查询文本
            n_results: 返回结果数量

        Returns:
            记忆列表
        """
        if not self._initialized:
            await self.initialize()

        if not self._collection:
            return []

        try:
            # 构建查询过滤条件
            where = {
                "$and": [
                    {"platform": platform},
                    {"customer_name": customer_name},
                ]
            }

            # 执行查询
            results = self._collection.query(
                query_texts=[query],
                n_results=n_results,
                where=where,
            )

            # 整理结果
            memories = []
            if results and results["documents"]:
                for i, doc in enumerate(results["documents"][0]):
                    memory = {
                        "summary": doc,
                        "metadata": results["metadatas"][0][i] if results["metadatas"] else {},
                        "distance": results["distances"][0][i] if results["distances"] else None,
                    }
                    memories.append(memory)

            return memories

        except Exception as e:
            logger.error(f"搜索记忆失败: {e}")
            return []

    async def get_customer_history(
        self,
        platform: str,
        customer_name: str,
        limit: int = 5,
    ) -> List[dict]:
        """获取客户历史记录

        Args:
            platform: 平台标识
            customer_name: 客户昵称
            limit: 返回数量限制

        Returns:
            历史记录列表
        """
        return await self.search_memory(
            platform=platform,
            customer_name=customer_name,
            query="",  # 空查询获取所有
            n_results=limit,
        )


# 全局记忆服务实例
memory_service = MemoryService()
