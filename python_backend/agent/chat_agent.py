"""ChatAgent - 处理消息并生成回复"""
import asyncio
import logging
from datetime import datetime
from typing import Dict, List, Optional

from agent.browser_tools import BrowserTools

logger = logging.getLogger("autochat.agent.chat")


class ChatAgent:
    """聊天Agent

    负责处理客户消息，生成回复，并管理记忆。
    支持操作浏览器查询数据（快递、订单、商品等）。
    """

    def __init__(self, mcp_client, memory_service, model_controller):
        """初始化ChatAgent

        Args:
            mcp_client: PlaywrightMCPClient实例
            memory_service: 记忆服务实例
            model_controller: 模型控制器实例
        """
        self.mcp = mcp_client
        self.memory = memory_service
        self.model_controller = model_controller
        self.browser_tools = BrowserTools(mcp_client)
        self._conversations: Dict[str, List[Dict]] = {}

    async def process_message(
        self,
        platform_key: str,
        customer_name: str,
        message: str,
        conversation_id: Optional[str] = None,
    ) -> Dict:
        """处理客户消息

        Args:
            platform_key: 平台标识
            customer_name: 客户名称
            message: 消息内容
            conversation_id: 会话ID（可选）

        Returns:
            包含回复、置信度等信息的字典
        """
        # 生成会话ID
        if not conversation_id:
            conversation_id = f"{platform_key}_{customer_name}_{datetime.now().timestamp()}"

        # 获取或创建会话历史
        if conversation_id not in self._conversations:
            self._conversations[conversation_id] = []

        # 添加消息到会话历史
        self._conversations[conversation_id].append({
            "role": "user",
            "content": message,
            "timestamp": datetime.now().isoformat(),
        })

        # 检索客户记忆
        memories = await self.memory.search_memory(
            platform=platform_key,
            customer_name=customer_name,
            query=message,
            n_results=3,
        )

        # 获取默认模型配置
        model_config = await self.model_controller.get_default_model()
        if not model_config:
            return {
                "reply": "未配置大模型，请在设置中添加模型配置。",
                "confidence": 0.0,
                "auto_send": False,
                "conversation_id": conversation_id,
            }

        # 分析客户问题，判断是否需要操作浏览器
        action_result = await self._analyze_and_execute_action(message)

        # 构建提示词（包含操作结果）
        prompt = self._build_prompt(
            platform_key=platform_key,
            customer_name=customer_name,
            message=message,
            memories=memories,
            conversation_history=self._conversations[conversation_id],
            action_result=action_result,
        )

        # 调用大模型生成回复
        reply, confidence = await self._call_llm(model_config, prompt)

        # 添加回复到会话历史
        self._conversations[conversation_id].append({
            "role": "assistant",
            "content": reply,
            "timestamp": datetime.now().isoformat(),
        })

        # 保存对话摘要到记忆库
        await self._save_summary(platform_key, customer_name, message, reply)

        return {
            "reply": reply,
            "confidence": confidence,
            "conversation_id": conversation_id,
        }

    async def _analyze_and_execute_action(self, message: str) -> Optional[Dict]:
        """分析客户问题并执行相应操作

        Args:
            message: 客户消息

        Returns:
            操作结果（如果有）
        """
        import re

        # 检查是否包含快递单号
        express_pattern = r'[A-Za-z0-9]{10,20}'
        express_match = re.search(express_pattern, message)
        if express_match and any(keyword in message for keyword in ["快递", "物流", "发货", "到哪", "什么时候到"]):
            tracking_number = express_match.group()
            logger.info(f"检测到快递查询请求: {tracking_number}")
            return await self.browser_tools.search_express(tracking_number)

        # 检查是否包含订单号
        order_pattern = r'\d{10,20}'
        order_match = re.search(order_pattern, message)
        if order_match and any(keyword in message for keyword in ["订单", "订单号", "购买"]):
            order_id = order_match.group()
            logger.info(f"检测到订单查询请求: {order_id}")
            return await self.browser_tools.search_order(order_id)

        # 检查是否询问商品信息
        if any(keyword in message for keyword in ["商品", "产品", "价格", "库存", "有货"]):
            logger.info("检测到商品信息查询请求")
            return await self.browser_tools.get_product_info()

        # 检查是否需要截图
        if any(keyword in message for keyword in ["截图", "图片", "照片", "看看"]):
            logger.info("检测到截图请求")
            return await self.browser_tools.take_screenshot()

        return None

    def _build_prompt(
        self,
        platform_key: str,
        customer_name: str,
        message: str,
        memories: List[Dict],
        conversation_history: List[Dict],
        action_result: Optional[Dict] = None,
    ) -> str:
        """构建提示词

        Args:
            platform_key: 平台标识
            customer_name: 客户名称
            message: 当前消息
            memories: 客户记忆
            conversation_history: 会话历史
            action_result: 浏览器操作结果（可选）

        Returns:
            提示词
        """
        # 系统提示词
        system_prompt = """你是一个专业的电商客服助手。请根据客户的问题生成友好、专业的回复。

回复要求：
1. 简洁明了，直接回答客户问题
2. 语气友好，使用适当的称呼
3. 如果有查询到的数据，请准确告知客户
4. 如果需要截图，请说明会发送截图
5. 保持专业，不要过度承诺"""

        # 构建记忆上下文
        memory_context = ""
        if memories:
            memory_context = "\n\n客户历史记录：\n"
            for mem in memories:
                memory_context += f"- {mem.get('summary', '')}\n"

        # 构建会话历史
        history_context = ""
        if conversation_history:
            history_context = "\n\n当前对话：\n"
            for msg in conversation_history[-5:]:  # 只保留最近5条
                role = "客户" if msg["role"] == "user" else "客服"
                history_context += f"{role}: {msg['content']}\n"

        # 构建操作结果上下文
        action_context = ""
        if action_result:
            action_context = "\n\n查询到的信息：\n"
            if action_result.get("success"):
                if action_result.get("status"):
                    action_context += f"快递状态: {action_result['status']}\n"
                if action_result.get("info"):
                    action_context += f"订单/商品信息: {action_result['info']}\n"
                if action_result.get("content"):
                    action_context += f"页面内容: {action_result['content']}\n"
                if action_result.get("screenshot"):
                    action_context += "已截取页面截图，可告知客户会发送截图\n"
            else:
                action_context += f"查询失败: {action_result.get('error', '未知错误')}\n"

        # 完整提示词
        prompt = f"""{system_prompt}

平台: {platform_key}
客户: {customer_name}
{memory_context}
{history_context}
{action_context}

客户最新消息: {message}

请生成回复（直接返回回复内容，不要添加任何前缀）："""

        return prompt

    async def _call_llm(self, model_config: Dict, prompt: str) -> tuple:
        """调用大模型

        Args:
            model_config: 模型配置
            prompt: 提示词

        Returns:
            (回复内容, 置信度)
        """
        try:
            import httpx

            # 构建API请求
            base_url = model_config.get("base_url")
            if not base_url:
                if model_config["provider"] == "openai":
                    base_url = "https://api.openai.com/v1"
                elif model_config["provider"] == "claude":
                    base_url = "https://api.anthropic.com/v1"
                else:
                    base_url = "http://localhost:11434/v1"

            url = f"{base_url}/chat/completions"
            headers = {
                "Content-Type": "application/json",
                "Authorization": f"Bearer {model_config['api_key']}",
            }
            payload = {
                "model": model_config["model_name"],
                "messages": [{"role": "user", "content": prompt}],
                "temperature": model_config.get("temperature", 0.7),
                "max_tokens": model_config.get("max_tokens", 2000),
            }

            async with httpx.AsyncClient(timeout=30.0) as client:
                response = await client.post(url, json=payload, headers=headers)

                if response.status_code == 200:
                    data = response.json()
                    reply = data["choices"][0]["message"]["content"]
                    # 简单的置信度计算（可以根据需要改进）
                    confidence = 0.85
                    return reply, confidence
                else:
                    logger.error(f"调用大模型失败: {response.status_code}")
                    return "抱歉，AI服务暂时不可用，请稍后再试。", 0.0

        except Exception as e:
            logger.error(f"调用大模型异常: {e}")
            return "抱歉，处理消息时出现错误，请稍后再试。", 0.0

    async def _save_summary(
        self,
        platform_key: str,
        customer_name: str,
        message: str,
        reply: str,
    ):
        """保存对话摘要到记忆库

        Args:
            platform_key: 平台标识
            customer_name: 客户名称
            message: 客户消息
            reply: 客服回复
        """
        try:
            # 生成摘要
            summary = f"客户询问: {message[:50]}... 客服回复: {reply[:50]}..."

            # 保存到记忆库
            await self.memory.add_memory(
                platform=platform_key,
                customer_name=customer_name,
                customer_id=None,
                summary=summary,
                sentiment="neutral",
            )
        except Exception as e:
            logger.error(f"保存对话摘要失败: {e}")

    async def send_reply(self, text: str) -> bool:
        """通过MCP发送回复

        Args:
            text: 回复内容

        Returns:
            是否发送成功
        """
        try:
            # 获取页面快照
            snapshot = await self.mcp.snapshot()

            # 查找输入框
            input_ref = self._find_input_element(snapshot)
            if not input_ref:
                logger.warning("未找到输入框")
                return False

            # 输入文本
            await self.mcp.type_text("消息输入框", input_ref, text)

            # 查找发送按钮
            send_ref = self._find_send_button(snapshot)
            if send_ref:
                await self.mcp.click("发送按钮", send_ref)
            else:
                # 如果没找到发送按钮，尝试按回车
                await self.mcp.press_key("Enter")

            return True

        except Exception as e:
            logger.error(f"发送回复失败: {e}")
            return False

    def _find_input_element(self, snapshot: str) -> Optional[str]:
        """查找输入框元素引用

        Args:
            snapshot: 页面快照

        Returns:
            元素引用
        """
        import re

        # 查找输入框的常见模式
        patterns = [
            r'\[ref=([^\]]+)\].*输入框',
            r'\[ref=([^\]]+)\].*[输入|编辑|消息]',
            r'\[ref=([^\]]+)\].*textarea',
            r'\[ref=([^\]]+)\].*input',
        ]

        for pattern in patterns:
            match = re.search(pattern, snapshot, re.IGNORECASE)
            if match:
                return match.group(1)

        return None

    def _find_send_button(self, snapshot: str) -> Optional[str]:
        """查找发送按钮元素引用

        Args:
            snapshot: 页面快照

        Returns:
            元素引用
        """
        import re

        # 查找发送按钮的常见模式
        patterns = [
            r'\[ref=([^\]]+)\].*发送',
            r'\[ref=([^\]]+)\].*[send|发送]',
            r'\[ref=([^\]]+)\].*button.*发送',
        ]

        for pattern in patterns:
            match = re.search(pattern, snapshot, re.IGNORECASE)
            if match:
                return match.group(1)

        return None
