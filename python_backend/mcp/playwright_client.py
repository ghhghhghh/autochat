"""Playwright客户端 - 操作浏览器"""
import asyncio
import logging
from typing import Any, Dict, List, Optional

logger = logging.getLogger("autochat.mcp.playwright")


class PlaywrightMCPClient:
    """Playwright客户端

    使用Playwright直接操作浏览器，支持自动化客服操作。
    """

    def __init__(self, headless: bool = False):
        """初始化Playwright客户端

        Args:
            headless: 是否无头模式
        """
        self.headless = headless
        self._playwright = None
        self._browser = None
        self._context = None
        self._page = None
        self._connected = False

    async def start(self):
        """启动Playwright浏览器"""
        try:
            from playwright.async_api import async_playwright

            self._playwright = await async_playwright().start()
            self._browser = await self._playwright.chromium.launch(
                headless=self.headless,
                args=['--disable-blink-features=AutomationControlled']
            )
            self._context = await self._browser.new_context(
                viewport={'width': 1280, 'height': 800},
                user_agent='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
            )
            self._page = await self._context.new_page()
            self._connected = True
            logger.info("Playwright浏览器已启动")
        except Exception as e:
            logger.error(f"启动Playwright浏览器失败: {e}")
            raise

    async def stop(self):
        """停止Playwright浏览器"""
        if self._browser:
            await self._browser.close()
        if self._playwright:
            await self._playwright.stop()
        self._connected = False
        logger.info("Playwright浏览器已停止")

    @property
    def page(self):
        """获取当前页面"""
        return self._page

    async def navigate(self, url: str):
        """导航到指定URL"""
        if not self._page:
            raise RuntimeError("浏览器未启动")
        await self._page.goto(url, wait_until='domcontentloaded')
        logger.info(f"已导航到: {url}")

    async def snapshot(self) -> str:
        """获取页面可访问性快照"""
        if not self._page:
            raise RuntimeError("浏览器未启动")

        # 获取页面文本内容
        content = await self._page.content()

        # 提取主要文本
        text = await self._page.evaluate('''() => {
            const body = document.body;
            if (!body) return '';

            // 获取所有文本节点
            const walker = document.createTreeWalker(
                body,
                NodeFilter.SHOW_TEXT,
                null,
                false
            );

            const texts = [];
            let node;
            while (node = walker.nextNode()) {
                const text = node.textContent.trim();
                if (text && text.length > 0) {
                    texts.push(text);
                }
            }

            return texts.join('\\n');
        }''')

        return text

    async def click(self, selector: str):
        """点击元素"""
        if not self._page:
            raise RuntimeError("浏览器未启动")
        await self._page.click(selector)
        logger.info(f"已点击: {selector}")

    async def type_text(self, selector: str, text: str):
        """输入文本"""
        if not self._page:
            raise RuntimeError("浏览器未启动")
        await self._page.fill(selector, text)
        logger.info(f"已输入文本到: {selector}")

    async def press_key(self, key: str):
        """按下键盘按键"""
        if not self._page:
            raise RuntimeError("浏览器未启动")
        await self._page.keyboard.press(key)

    async def screenshot(self, path: str = None) -> bytes:
        """截图"""
        if not self._page:
            raise RuntimeError("浏览器未启动")
        return await self._page.screenshot(path=path)

    async def wait_for_selector(self, selector: str, timeout: int = 10000):
        """等待元素出现"""
        if not self._page:
            raise RuntimeError("浏览器未启动")
        await self._page.wait_for_selector(selector, timeout=timeout)

    async def wait_for_load(self, timeout: int = 10000):
        """等待页面加载"""
        if not self._page:
            raise RuntimeError("浏览器未启动")
        await self._page.wait_for_load_state('domcontentloaded', timeout=timeout)

    async def get_text(self, selector: str) -> str:
        """获取元素文本"""
        if not self._page:
            raise RuntimeError("浏览器未启动")
        return await self._page.text_content(selector) or ''

    async def get_attribute(self, selector: str, attribute: str) -> str:
        """获取元素属性"""
        if not self._page:
            raise RuntimeError("浏览器未启动")
        return await self._page.get_attribute(selector, attribute) or ''

    async def query_selector_all(self, selector: str) -> list:
        """查询所有匹配元素"""
        if not self._page:
            raise RuntimeError("浏览器未启动")
        return await self._page.query_selector_all(selector)

    async def evaluate(self, expression: str) -> Any:
        """执行JavaScript表达式"""
        if not self._page:
            raise RuntimeError("浏览器未启动")
        return await self._page.evaluate(expression)

    async def scroll_down(self, amount: int = 300):
        """向下滚动"""
        if not self._page:
            raise RuntimeError("浏览器未启动")
        await self._page.mouse.wheel(0, amount)

    async def scroll_up(self, amount: int = 300):
        """向上滚动"""
        if not self._page:
            raise RuntimeError("浏览器未启动")
        await self._page.mouse.wheel(0, -amount)
