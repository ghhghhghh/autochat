"""WebSocket路由与事件管理"""
import asyncio
import json
import logging
from typing import Dict, Set

from fastapi import APIRouter, WebSocket, WebSocketDisconnect

logger = logging.getLogger("autochat.websocket")

router = APIRouter(tags=["WebSocket"])


class WebSocketManager:
    """WebSocket连接管理器"""

    def __init__(self):
        self._connections: Set[WebSocket] = set()
        self._lock = asyncio.Lock()

    async def connect(self, websocket: WebSocket):
        """接受WebSocket连接"""
        await websocket.accept()
        async with self._lock:
            self._connections.add(websocket)
        logger.info(f"WebSocket连接建立，当前连接数: {len(self._connections)}")

    async def disconnect(self, websocket: WebSocket):
        """断开WebSocket连接"""
        async with self._lock:
            self._connections.discard(websocket)
        logger.info(f"WebSocket连接断开，当前连接数: {len(self._connections)}")

    async def broadcast(self, event: str, data: dict):
        """广播事件到所有连接"""
        message = json.dumps({"event": event, "data": data}, ensure_ascii=False)

        async with self._lock:
            disconnected = set()
            for websocket in self._connections:
                try:
                    await websocket.send_text(message)
                except Exception:
                    disconnected.add(websocket)

            # 清理断开的连接
            for ws in disconnected:
                self._connections.discard(ws)

    async def send_to_all(self, event: str, data: dict):
        """发送事件到所有连接（别名）"""
        await self.broadcast(event, data)


# 全局WebSocket管理器
ws_manager = WebSocketManager()


@router.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    """WebSocket连接端点"""
    await ws_manager.connect(websocket)
    try:
        while True:
            # 保持连接，接收客户端消息
            data = await websocket.receive_text()
            # 可以处理客户端发送的消息
            logger.debug(f"收到WebSocket消息: {data}")
    except WebSocketDisconnect:
        await ws_manager.disconnect(websocket)
    except Exception as e:
        logger.error(f"WebSocket错误: {e}")
        await ws_manager.disconnect(websocket)


# WebSocket事件类型常量
class WSEvent:
    """WebSocket事件类型"""

    # 平台相关
    PLATFORM_LOGIN_EXPIRED = "platform:login_expired"

    # 脚本相关
    SCRIPT_LOG = "script:log"
    SCRIPT_CAPTCHA_REQUIRED = "script:captcha_required"

    # Agent相关
    AGENT_REPLY_PREVIEW = "agent:reply_preview"
    AGENT_ERROR = "agent:error"
    AGENT_MESSAGE = "agent:message"

    # 模型相关
    MODEL_CHANGED = "model:changed"
