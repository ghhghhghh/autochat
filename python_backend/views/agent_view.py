"""Agent对话API路由"""
import logging
from fastapi import APIRouter, HTTPException

from schemas.agent import AgentChatRequest, AgentChatResponse
from schemas.common import ErrorCode, ResponseModel

logger = logging.getLogger("autochat.agent_view")

router = APIRouter(tags=["Agent对话"])

# Agent服务实例（在main.py中初始化）
agent_service = None


def set_agent_service(service):
    """设置Agent服务实例"""
    global agent_service
    agent_service = service
    logger.info(f"Agent服务已设置: {service is not None}")


def _check_agent_service():
    """检查Agent服务是否可用"""
    global agent_service
    logger.info(f"检查Agent服务: {agent_service is not None}")
    if not agent_service:
        return False
    return True


@router.get("/agent/status", summary="获取Agent服务状态")
async def get_agent_status(platform_key: str = None):
    """获取Agent服务状态

    - **platform_key**: 平台标识（可选），如果提供则返回该平台的状态
    """
    if not agent_service:
        return {
            "initialized": False,
            "running": False,
            "platform_key": None,
            "message": "Agent服务未初始化"
        }

    status = agent_service.get_status(platform_key)
    return {
        "initialized": True,
        "running": status["running"],
        "platform_key": status.get("platform_key"),
        "platforms": status.get("platforms", {}),
        "message": "自动回复运行中" if status["running"] else "自动回复已停止"
    }


@router.post("/agent/{platform_key}/stop", response_model=ResponseModel, summary="停止自动回复")
async def stop_auto_reply(platform_key: str):
    """停止指定平台的自动回复功能

    - **platform_key**: 平台标识
    """
    if not _check_agent_service():
        return ResponseModel.error(ErrorCode.MODEL_CALL_FAILED, "Agent服务未初始化")

    try:
        await agent_service.stop_polling(platform_key)
        return ResponseModel.success(message=f"已停止 {platform_key} 自动回复")
    except Exception as e:
        logger.error(f"停止自动回复失败: {e}")
        return ResponseModel.error(ErrorCode.MODEL_CALL_FAILED, str(e))


@router.post("/agent/{platform_key}/chat", response_model=ResponseModel, summary="向Agent发送消息")
async def agent_chat(platform_key: str, data: AgentChatRequest):
    """向指定平台的Agent发送消息并获取回复

    - **message**: 客户消息内容
    - **customer_name**: 客户昵称
    - **conversation_id**: 可选，用于恢复短时会话
    """
    if not _check_agent_service():
        return ResponseModel.error(ErrorCode.MODEL_CALL_FAILED, "Agent服务未初始化，请先配置大模型并重启应用")

    try:
        result = await agent_service.chat_agent.process_message(
            platform_key=platform_key,
            customer_name=data.customer_name,
            message=data.message,
            conversation_id=data.conversation_id,
        )

        response = AgentChatResponse(
            reply=result["reply"],
            confidence=result["confidence"],
            auto_send=False,
            conversation_id=result.get("conversation_id"),
        )

        return ResponseModel.success(data=response.model_dump())

    except Exception as e:
        logger.error(f"Agent对话失败: {e}")
        return ResponseModel.error(ErrorCode.MODEL_CALL_FAILED, str(e))


@router.post("/agent/{platform_key}/start", response_model=ResponseModel, summary="启动自动回复")
async def start_auto_reply(platform_key: str, interval: int = 5):
    """启动指定平台的自动回复功能

    - **platform_key**: 平台标识
    - **interval**: 检测间隔（秒）
    """
    if not _check_agent_service():
        return ResponseModel.error(ErrorCode.MODEL_CALL_FAILED, "Agent服务未初始化，请先配置大模型并重启应用")

    try:
        await agent_service.start_polling(platform_key, interval)
        return ResponseModel.success(message=f"已启动 {platform_key} 自动回复")
    except Exception as e:
        logger.error(f"启动自动回复失败: {e}")
        return ResponseModel.error(ErrorCode.MODEL_CALL_FAILED, str(e))


@router.post("/agent/{platform_key}/stop", response_model=ResponseModel, summary="停止自动回复")
async def stop_auto_reply(platform_key: str):
    """停止指定平台的自动回复功能

    - **platform_key**: 平台标识
    """
    if not _check_agent_service():
        return ResponseModel.error(ErrorCode.MODEL_CALL_FAILED, "Agent服务未初始化")

    try:
        await agent_service.stop_polling()
        return ResponseModel.success(message=f"已停止 {platform_key} 自动回复")
    except Exception as e:
        logger.error(f"停止自动回复失败: {e}")
        return ResponseModel.error(ErrorCode.MODEL_CALL_FAILED, str(e))


@router.get("/agent/{platform_key}/memory/{customer_name}", response_model=ResponseModel, summary="获取客户记忆")
async def get_customer_memory(platform_key: str, customer_name: str):
    """获取指定客户的历史交互记忆"""
    if not _check_agent_service():
        return ResponseModel.error(ErrorCode.DB_ERROR, "Agent服务未初始化")

    try:
        memories = await agent_service.memory_service.get_customer_history(
            platform=platform_key,
            customer_name=customer_name,
            limit=10,
        )
        return ResponseModel.success(data={"memories": memories})
    except Exception as e:
        logger.error(f"获取客户记忆失败: {e}")
        return ResponseModel.error(ErrorCode.DB_ERROR, str(e))
