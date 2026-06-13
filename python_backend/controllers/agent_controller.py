"""Agent控制器 - LangChain Agent集成"""
import logging
from typing import Optional

from config import settings
from controllers.model_controller import ModelController
from mcp_server.tools import mcp_tool_manager

logger = logging.getLogger("autochat.agent")


class AgentController:
    """Agent业务逻辑控制器

    管理每个平台的LangChain Agent实例，负责：
    1. 接收消息并调用大模型生成回复
    2. 检索客户记忆
    3. 管理会话状态
    4. 通过MCP工具操控浏览器
    """

    def __init__(self):
        self._model_controller = ModelController()
        self._agents: dict = {}  # platform_key -> agent实例
        self._conversations: dict = {}  # conversation_id -> 会话状态

    async def chat(
        self,
        platform_key: str,
        message: str,
        customer_name: str,
        conversation_id: Optional[str] = None,
    ) -> dict:
        """与Agent对话

        Args:
            platform_key: 平台标识
            message: 客户消息
            customer_name: 客户昵称
            conversation_id: 会话ID（可选）

        Returns:
            包含回复、置信度、是否自动发送的字典
        """
        logger.info(f"收到消息 [{platform_key}] {customer_name}: {message}")

        # 获取默认模型配置
        model_config = await self._model_controller.get_default_model()
        if not model_config:
            return {
                "reply": "未配置大模型，请在设置中添加模型配置。",
                "confidence": 0.0,
                "auto_send": False,
                "conversation_id": conversation_id,
            }

        # TODO: 集成LangChain Agent
        # 1. 检索Chroma向量库中的客户记忆
        # 2. 构造提示词（记忆 + 当前消息 + 人设）
        # 3. 调用大模型生成回复
        # 4. 判断置信度，决定自动发送或人工审核
        # 5. 保存对话摘要到记忆库

        # 临时返回模拟响应
        reply = self._generate_mock_reply(message, customer_name)
        confidence = 0.85

        # 根据设置和置信度决定是否自动发送
        auto_send = settings.DEFAULT_AUTO_SEND and confidence >= settings.DEFAULT_CONFIDENCE_THRESHOLD

        # 如果不自动发送，通过WebSocket推送预览
        if not auto_send:
            await self._send_reply_preview(platform_key, reply, conversation_id)

        return {
            "reply": reply,
            "confidence": confidence,
            "auto_send": auto_send,
            "conversation_id": conversation_id or f"{platform_key}_conv_new",
        }

    async def send_reply(
        self,
        platform_key: str,
        conversation_id: str,
        text: str,
    ) -> dict:
        """通过MCP工具发送回复

        Args:
            platform_key: 平台标识
            conversation_id: 会话ID
            text: 回复内容

        Returns:
            发送结果
        """
        logger.info(f"发送回复 [{platform_key}] {conversation_id}: {text}")

        # 通过MCP工具发送
        result = await mcp_tool_manager.execute_tool(
            "send_message",
            platform_key=platform_key,
            conversation_id=conversation_id,
            text=text,
        )

        # 保存对话摘要到记忆库
        await self._save_conversation_summary(
            platform_key=platform_key,
            customer_name="",  # 需要从会话中获取
            message=text,
            is_reply=True,
        )

        return result

    async def get_customer_memory(
        self,
        platform_key: str,
        customer_name: str,
    ) -> list:
        """获取客户记忆

        Args:
            platform_key: 平台标识
            customer_name: 客户昵称

        Returns:
            客户历史交互记录
        """
        # TODO: 从Chroma向量库检索
        # 1. 使用客户昵称 + 语义匹配
        # 2. 过滤相同平台
        # 3. 返回最近5条记录

        return [
            {
                "summary": f"{customer_name}之前咨询过商品发货问题",
                "timestamp": "2026-06-10 14:30:00",
                "sentiment": "neutral",
            }
        ]

    async def _save_conversation_summary(
        self,
        platform_key: str,
        customer_name: str,
        message: str,
        is_reply: bool = False,
    ):
        """保存对话摘要到记忆库

        Args:
            platform_key: 平台标识
            customer_name: 客户昵称
            message: 消息内容
            is_reply: 是否是回复
        """
        # TODO: 使用LLM生成摘要并存入Chroma
        # 1. 调用LLM生成一句话摘要
        # 2. 存入Chroma向量库，包含元数据
        logger.info(f"保存对话摘要: [{platform_key}] {customer_name}")

    async def _send_reply_preview(
        self,
        platform_key: str,
        reply: str,
        conversation_id: Optional[str],
    ):
        """通过WebSocket发送回复预览"""
        from views.websocket_view import ws_manager, WSEvent

        await ws_manager.broadcast(
            WSEvent.AGENT_REPLY_PREVIEW,
            {
                "platform_key": platform_key,
                "reply": reply,
                "conversation_id": conversation_id,
            },
        )

    def _generate_mock_reply(self, message: str, customer_name: str) -> str:
        """生成模拟回复（开发用）"""
        # 简单的关键词匹配回复
        if "发货" in message or "物流" in message:
            return f"您好{customer_name}，您的订单预计明天下午5点前发出，发货后会短信通知您物流单号。"
        elif "退款" in message or "退货" in message:
            return f"您好{customer_name}，关于退款/退货问题，请您提供订单号，我们会尽快为您处理。"
        elif "价格" in message or "优惠" in message:
            return f"您好{customer_name}，目前这款商品正在参加满减活动，详情可以查看商品页面。"
        else:
            return f"您好{customer_name}，感谢您的咨询。关于您的问题，我们会认真处理，请稍等。"


# 全局Agent控制器实例
agent_controller = AgentController()
