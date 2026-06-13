"""Agent服务 - 整合所有组件"""
import asyncio
import logging
from typing import Dict, Optional

from mcp.playwright_client import PlaywrightMCPClient
from agent.message_detector import MessageDetector
from agent.chat_agent import ChatAgent
from services.memory_service import MemoryService
from controllers.model_controller import ModelController

logger = logging.getLogger("autochat.agent.service")


class AgentService:
    """Agent服务

    整合Playwright客户端、消息检测器、聊天Agent和记忆服务。
    """

    def __init__(self, headless: bool = False):
        """初始化Agent服务

        Args:
            headless: 是否无头模式
        """
        self.headless = headless
        self.mcp_client: Optional[PlaywrightMCPClient] = None
        self.message_detector: Optional[MessageDetector] = None
        self.chat_agent: Optional[ChatAgent] = None
        self.memory_service: Optional[MemoryService] = None
        self.model_controller: Optional[ModelController] = None
        # 每个平台独立的轮询状态
        self._poll_tasks: Dict[str, asyncio.Task] = {}
        self._running_platforms: Dict[str, bool] = {}

    async def initialize(self):
        """初始化所有组件"""
        try:
            logger.info("正在初始化Agent服务...")

            # 创建Playwright客户端
            self.mcp_client = PlaywrightMCPClient(headless=self.headless)
            await self.mcp_client.start()

            # 创建记忆服务
            self.memory_service = MemoryService()
            await self.memory_service.initialize()

            # 创建模型控制器
            self.model_controller = ModelController()

            # 创建消息检测器
            self.message_detector = MessageDetector(self.mcp_client)

            # 创建聊天Agent
            self.chat_agent = ChatAgent(
                self.mcp_client,
                self.memory_service,
                self.model_controller,
            )

            logger.info("Agent服务初始化完成")

        except Exception as e:
            logger.error(f"Agent服务初始化失败: {e}")
            raise

    async def start_polling(self, platform_key: str, interval: int = 5):
        """开始轮询检测消息

        Args:
            platform_key: 平台标识
            interval: 轮询间隔（秒）
        """
        # 检查该平台是否已在运行
        if platform_key in self._running_platforms and self._running_platforms[platform_key]:
            logger.warning(f"平台 {platform_key} 轮询已在运行中")
            return

        # 标记该平台为运行状态
        self._running_platforms[platform_key] = True

        # 创建该平台的轮询任务
        self._poll_tasks[platform_key] = asyncio.create_task(
            self._poll_messages(platform_key, interval)
        )
        logger.info(f"开始轮询消息: {platform_key}, 间隔: {interval}秒")

    async def stop_polling(self, platform_key: str = None):
        """停止轮询

        Args:
            platform_key: 平台标识，如果为None则停止所有平台
        """
        if platform_key:
            # 停止指定平台
            self._running_platforms[platform_key] = False
            if platform_key in self._poll_tasks:
                self._poll_tasks[platform_key].cancel()
                try:
                    await self._poll_tasks[platform_key]
                except asyncio.CancelledError:
                    pass
                del self._poll_tasks[platform_key]
            logger.info(f"停止平台 {platform_key} 轮询")
        else:
            # 停止所有平台
            for key in list(self._running_platforms.keys()):
                self._running_platforms[key] = False
            for key, task in list(self._poll_tasks.items()):
                task.cancel()
                try:
                    await task
                except asyncio.CancelledError:
                    pass
            self._poll_tasks.clear()
            logger.info("停止所有平台轮询")

    def get_status(self, platform_key: str = None) -> dict:
        """获取Agent服务状态

        Args:
            platform_key: 平台标识，如果为None则返回所有平台状态

        Returns:
            状态信息
        """
        if platform_key:
            # 返回指定平台状态
            running = self._running_platforms.get(platform_key, False)
            return {
                "running": running,
                "platform_key": platform_key if running else None,
            }
        else:
            # 返回所有平台状态
            running_platforms = {k: v for k, v in self._running_platforms.items() if v}
            return {
                "running": len(running_platforms) > 0,
                "platforms": running_platforms,
            }

    async def _poll_messages(self, platform_key: str, interval: int):
        """轮询检测消息

        Args:
            platform_key: 平台标识
            interval: 轮询间隔（秒）
        """
        logger.info(f"开始轮询消息: {platform_key}")
        while self._running_platforms.get(platform_key, False):
            try:
                # 检测未读消息
                logger.debug(f"检测未读消息: {platform_key}")
                messages = await self.message_detector.get_unread_messages(platform_key)

                if messages:
                    logger.info(f"检测到 {len(messages)} 条未读消息")

                for msg in messages:
                    customer_name = msg.get("customer_name")
                    if not customer_name:
                        continue

                    # 点击对话
                    success = await self.message_detector.click_conversation(customer_name)
                    if not success:
                        continue

                    # 等待页面加载
                    await asyncio.sleep(1)

                    # 获取消息内容
                    snapshot = await self.mcp_client.snapshot()
                    content = self._extract_message_content(snapshot)

                    if content:
                        # 处理消息
                        result = await self.chat_agent.process_message(
                            platform_key=platform_key,
                            customer_name=customer_name,
                            message=content,
                        )

                        # 发送回复
                        if result.get("reply"):
                            await self.chat_agent.send_reply(result["reply"])
                            logger.info(f"已回复客户 {customer_name}: {result['reply'][:50]}...")

                # 等待下次轮询
                await asyncio.sleep(interval)

            except asyncio.CancelledError:
                logger.info("轮询任务被取消")
                break
            except Exception as e:
                logger.error(f"轮询消息异常: {e}")
                import traceback
                traceback.print_exc()
                await asyncio.sleep(interval)

    def _extract_message_content(self, snapshot: str) -> str:
        """从快照中提取消息内容

        Args:
            snapshot: 页面快照

        Returns:
            消息内容
        """
        import re

        # 查找消息内容的常见模式
        patterns = [
            r'消息内容[：:]\s*(.+)',
            r'客户消息[：:]\s*(.+)',
            r'最新消息[：:]\s*(.+)',
        ]

        for pattern in patterns:
            match = re.search(pattern, snapshot)
            if match:
                return match.group(1).strip()

        return ""

    async def navigate_to_platform(self, platform_key: str, url: str):
        """导航到指定平台

        Args:
            platform_key: 平台标识
            url: 平台URL
        """
        if self.mcp_client:
            await self.mcp_client.navigate(url)
            logger.info(f"已导航到平台 {platform_key}: {url}")

    async def shutdown(self):
        """关闭Agent服务"""
        await self.stop_polling()
        if self.mcp_client:
            await self.mcp_client.stop()
        logger.info("Agent服务已关闭")
