"""浏览器工具 - 执行客服相关的浏览器操作"""
import asyncio
import base64
import logging
import re
from typing import Dict, List, Optional

logger = logging.getLogger("autochat.agent.tools")


class BrowserTools:
    """浏览器工具集

    提供客服常用的浏览器操作：
    - 查询快递状态
    - 查找订单信息
    - 查看商品详情
    - 截图发送
    """

    def __init__(self, mcp_client):
        """初始化浏览器工具

        Args:
            mcp_client: PlaywrightMCPClient实例
        """
        self.mcp = mcp_client

    async def search_express(self, tracking_number: str) -> Dict:
        """查询快递状态

        Args:
            tracking_number: 快递单号

        Returns:
            快递状态信息
        """
        try:
            # 导航到快递查询页面
            await self.mcp.navigate(f"https://www.kuaidi100.com/query?type=auto&postid={tracking_number}")

            # 等待页面加载
            await asyncio.sleep(2)

            # 获取页面快照
            snapshot = await self.mcp.snapshot()

            # 解析快递状态
            status = self._parse_express_status(snapshot)

            return {
                "success": True,
                "tracking_number": tracking_number,
                "status": status,
            }

        except Exception as e:
            logger.error(f"查询快递失败: {e}")
            return {
                "success": False,
                "error": str(e),
            }

    def _parse_express_status(self, snapshot: str) -> str:
        """解析快递状态

        Args:
            snapshot: 页面快照

        Returns:
            快递状态文本
        """
        # 查找状态信息
        patterns = [
            r'物流状态[：:]\s*(.+)',
            r'最新状态[：:]\s*(.+)',
            r'已签收',
            r'派送中',
            r'运输中',
            r'已发货',
        ]

        for pattern in patterns:
            match = re.search(pattern, snapshot)
            if match:
                return match.group(0).strip()

        return "未找到物流信息"

    async def search_order(self, order_id: str) -> Dict:
        """查找订单信息

        Args:
            order_id: 订单号

        Returns:
            订单信息
        """
        try:
            # 获取当前页面快照
            snapshot = await self.mcp.snapshot()

            # 在当前页面查找订单
            order_info = self._find_order_in_page(snapshot, order_id)

            if order_info:
                return {
                    "success": True,
                    "order_id": order_id,
                    "info": order_info,
                }

            # 如果当前页面没找到，尝试搜索
            return {
                "success": False,
                "error": "未找到订单信息",
            }

        except Exception as e:
            logger.error(f"查找订单失败: {e}")
            return {
                "success": False,
                "error": str(e),
            }

    def _find_order_in_page(self, snapshot: str, order_id: str) -> Optional[str]:
        """在页面中查找订单信息

        Args:
            snapshot: 页面快照
            order_id: 订单号

        Returns:
            订单信息
        """
        # 查找包含订单号的行
        lines = snapshot.split("\n")
        order_lines = []
        found = False

        for line in lines:
            if order_id in line:
                found = True
            if found:
                order_lines.append(line.strip())
                # 收集订单相关信息（状态、金额等）
                if any(keyword in line for keyword in ["状态", "金额", "收货地址", "商品"]):
                    continue
                # 如果遇到下一个订单或无关内容，停止
                if len(order_lines) > 10:
                    break

        return "\n".join(order_lines) if order_lines else None

    async def get_product_info(self, product_name: str = None) -> Dict:
        """获取商品信息

        Args:
            product_name: 商品名称（可选，用于搜索）

        Returns:
            商品信息
        """
        try:
            # 获取当前页面快照
            snapshot = await self.mcp.snapshot()

            # 提取商品信息
            product_info = self._extract_product_info(snapshot)

            return {
                "success": True,
                "info": product_info,
            }

        except Exception as e:
            logger.error(f"获取商品信息失败: {e}")
            return {
                "success": False,
                "error": str(e),
            }

    def _extract_product_info(self, snapshot: str) -> str:
        """提取商品信息

        Args:
            snapshot: 页面快照

        Returns:
            商品信息文本
        """
        # 查找商品相关信息
        patterns = [
            r'商品名称[：:]\s*(.+)',
            r'价格[：:]\s*(.+)',
            r'库存[：:]\s*(.+)',
            r'商品详情[：:]\s*(.+)',
        ]

        info_lines = []
        for pattern in patterns:
            match = re.search(pattern, snapshot)
            if match:
                info_lines.append(match.group(0).strip())

        return "\n".join(info_lines) if info_lines else "未找到商品信息"

    async def take_screenshot(self, selector: str = None) -> Dict:
        """截图

        Args:
            selector: CSS选择器（可选，截取特定元素）

        Returns:
            截图数据（base64）
        """
        try:
            if selector:
                # 截取特定元素
                result = await self.mcp.call_tool("browser_screenshot_element", {
                    "selector": selector,
                })
            else:
                # 截取整个页面
                result = await self.mcp.screenshot()

            return {
                "success": True,
                "screenshot": result,
            }

        except Exception as e:
            logger.error(f"截图失败: {e}")
            return {
                "success": False,
                "error": str(e),
            }

    async def navigate_and_extract(self, url: str, extract_pattern: str = None) -> Dict:
        """导航到页面并提取信息

        Args:
            url: 目标URL
            extract_pattern: 提取正则表达式（可选）

        Returns:
            提取的信息
        """
        try:
            # 导航到页面
            await self.mcp.navigate(url)

            # 等待页面加载
            await asyncio.sleep(2)

            # 获取页面快照
            snapshot = await self.mcp.snapshot()

            # 提取信息
            if extract_pattern:
                match = re.search(extract_pattern, snapshot)
                extracted = match.group(1) if match else "未找到匹配信息"
            else:
                extracted = snapshot[:500]  # 返回前500字符

            return {
                "success": True,
                "url": url,
                "content": extracted,
            }

        except Exception as e:
            logger.error(f"导航并提取失败: {e}")
            return {
                "success": False,
                "error": str(e),
            }

    async def fill_form_and_submit(self, form_data: Dict[str, str], submit_selector: str) -> Dict:
        """填写表单并提交

        Args:
            form_data: 表单数据 {字段名: 值}
            submit_selector: 提交按钮选择器

        Returns:
            操作结果
        """
        try:
            # 获取页面快照
            snapshot = await self.mcp.snapshot()

            # 填写每个字段
            for field_name, value in form_data.items():
                # 查找输入框
                input_ref = self._find_input_ref(snapshot, field_name)
                if input_ref:
                    await self.mcp.type_text(field_name, input_ref, value)
                    await asyncio.sleep(0.5)

            # 点击提交
            submit_ref = self._find_button_ref(snapshot, submit_selector)
            if submit_ref:
                await self.mcp.click("提交按钮", submit_ref)

            return {
                "success": True,
                "message": "表单已提交",
            }

        except Exception as e:
            logger.error(f"填写表单失败: {e}")
            return {
                "success": False,
                "error": str(e),
            }

    def _find_input_ref(self, snapshot: str, field_name: str) -> Optional[str]:
        """查找输入框引用

        Args:
            snapshot: 页面快照
            field_name: 字段名

        Returns:
            元素引用
        """
        # 查找包含字段名的输入框
        pattern = rf'\[ref=([^\]]+)\].*{re.escape(field_name)}.*input'
        match = re.search(pattern, snapshot, re.IGNORECASE)
        if match:
            return match.group(1)

        # 尝试其他模式
        pattern = rf'\[ref=([^\]]+)\].*{re.escape(field_name)}'
        match = re.search(pattern, snapshot, re.IGNORECASE)
        if match:
            return match.group(1)

        return None

    def _find_button_ref(self, snapshot: str, button_text: str) -> Optional[str]:
        """查找按钮引用

        Args:
            snapshot: 页面快照
            button_text: 按钮文本

        Returns:
            元素引用
        """
        pattern = rf'\[ref=([^\]]+)\].*{re.escape(button_text)}'
        match = re.search(pattern, snapshot, re.IGNORECASE)
        if match:
            return match.group(1)

        return None

    async def scroll_page(self, direction: str = "down", amount: int = 300) -> Dict:
        """滚动页面

        Args:
            direction: 滚动方向 (up/down)
            amount: 滚动量

        Returns:
            操作结果
        """
        try:
            if direction == "down":
                await self.mcp.press_key("PageDown")
            else:
                await self.mcp.press_key("PageUp")

            return {"success": True}

        except Exception as e:
            logger.error(f"滚动页面失败: {e}")
            return {"success": False, "error": str(e)}
