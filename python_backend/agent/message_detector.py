"""消息检测器 - 检测未读消息"""
import asyncio
import logging
import re
from typing import Dict, List, Optional

logger = logging.getLogger("autochat.agent.detector")


class MessageDetector:
    """消息检测器

    通过Playwright MCP检测电商平台的未读消息。
    """

    def __init__(self, mcp_client):
        """初始化消息检测器

        Args:
            mcp_client: PlaywrightMCPClient实例
        """
        self.mcp = mcp_client
        self._last_check_time = None

    async def get_unread_messages(self, platform_key: str) -> List[Dict]:
        """获取未读消息列表

        Args:
            platform_key: 平台标识

        Returns:
            未读消息列表
        """
        try:
            # 获取页面快照
            snapshot = await self.mcp.snapshot()

            # 解析快照，提取消息列表
            messages = self._parse_messages(snapshot, platform_key)

            return messages

        except Exception as e:
            logger.error(f"获取未读消息失败: {e}")
            return []

    def _parse_messages(self, snapshot: str, platform_key: str) -> List[Dict]:
        """解析页面快照，提取消息列表

        Args:
            snapshot: 页面可访问性快照
            platform_key: 平台标识

        Returns:
            消息列表
        """
        messages = []

        # 根据不同平台解析消息
        # 这里需要根据实际页面结构来解析
        # 以下是一个示例实现

        # 解析快照文本，查找未读消息标记
        lines = snapshot.split("\n")
        current_customer = None

        for line in lines:
            line = line.strip()

            # 查找客户名称（根据平台不同，格式可能不同）
            if platform_key == "pdd":
                # 拼多多消息格式
                if "未读" in line or "新消息" in line:
                    # 提取客户名称
                    customer_name = self._extract_customer_name(line)
                    if customer_name:
                        messages.append({
                            "customer_name": customer_name,
                            "platform_key": platform_key,
                            "content": "",
                            "timestamp": "",
                        })

        return messages

    def _extract_customer_name(self, text: str) -> Optional[str]:
        """从文本中提取客户名称

        Args:
            text: 包含客户名称的文本

        Returns:
            客户名称
        """
        # 这里需要根据实际页面格式来提取
        # 示例实现
        import re

        # 尝试匹配常见的客户名称格式
        patterns = [
            r"用户[：:]\s*(\S+)",
            r"客户[：:]\s*(\S+)",
            r"昵称[：:]\s*(\S+)",
        ]

        for pattern in patterns:
            match = re.search(pattern, text)
            if match:
                return match.group(1)

        return None

    async def click_conversation(self, customer_name: str) -> bool:
        """点击指定客户的对话

        Args:
            customer_name: 客户名称

        Returns:
            是否成功
        """
        try:
            # 获取页面快照
            snapshot = await self.mcp.snapshot()

            # 查找客户名称对应的元素引用
            ref = self._find_element_ref(snapshot, customer_name)
            if not ref:
                logger.warning(f"未找到客户: {customer_name}")
                return False

            # 点击该元素
            await self.mcp.click(f"客户: {customer_name}", ref)
            return True

        except Exception as e:
            logger.error(f"点击对话失败: {e}")
            return False

    def _find_element_ref(self, snapshot: str, text: str) -> Optional[str]:
        """在快照中查找包含指定文本的元素引用

        Args:
            snapshot: 页面快照
            text: 要查找的文本

        Returns:
            元素引用
        """
        # 解析快照，查找包含文本的元素
        # 这里需要根据快照格式来解析
        # 示例实现
        import re

        # 查找类似 [ref=xxx] 的格式
        pattern = r'\[ref=([^\]]+)\].*' + re.escape(text)
        match = re.search(pattern, snapshot)
        if match:
            return match.group(1)

        return None


# 导入typing模块
from typing import Optional
import logging

logger = logging.getLogger("autochat.agent.message_detector")
