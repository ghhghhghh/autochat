"""FastAPI应用入口"""
import argparse
import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from config import settings
from models.database import init_db
from views import platform_view, model_view, script_view, agent_view, websocket_view

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format="[%(asctime)s] [%(levelname)s] [%(name)s] %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S"
)
logger = logging.getLogger("autochat")

# Agent服务实例
agent_service = None


@asynccontextmanager
async def lifespan(app: FastAPI):
    """应用生命周期管理"""
    global agent_service

    logger.info("正在初始化数据库...")
    await init_db()
    logger.info("数据库初始化完成")

    # 创建默认平台（如果不存在）
    from controllers.platform_controller import PlatformController
    controller = PlatformController()
    await controller.init_default_platforms()

    # 初始化Agent服务
    logger.info("开始初始化Agent服务...")
    try:
        from agent.agent_service import AgentService
        logger.info("AgentService导入成功")
        # 使用headless模式，避免打开浏览器窗口
        agent_service = AgentService(headless=True)
        logger.info("AgentService实例创建成功")
        await agent_service.initialize()
        logger.info("AgentService初始化成功")
        agent_view.set_agent_service(agent_service)
        logger.info("Agent服务已设置到agent_view")
    except ImportError as e:
        logger.error(f"导入AgentService失败: {e}")
        import traceback
        traceback.print_exc()
        agent_service = None
    except Exception as e:
        logger.error(f"Agent服务初始化失败: {e}")
        import traceback
        traceback.print_exc()
        agent_service = None

    logger.info(f"服务启动于 http://{settings.HOST}:{settings.PORT}")
    yield

    # 关闭Agent服务
    if agent_service:
        await agent_service.shutdown()
    logger.info("服务正在关闭...")


# 创建FastAPI应用
app = FastAPI(
    title="电商客服自动化API",
    version="1.0.0",
    lifespan=lifespan
)

# CORS配置
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 注册路由
app.include_router(platform_view.router, prefix="/api/v1")
app.include_router(model_view.router, prefix="/api/v1")
app.include_router(script_view.router, prefix="/api/v1")
app.include_router(agent_view.router, prefix="/api/v1")
app.include_router(websocket_view.router)


@app.get("/health")
async def health_check():
    """健康检查接口"""
    return {"status": "ok", "version": "1.0.0"}


def parse_args():
    """解析命令行参数"""
    parser = argparse.ArgumentParser(description="电商客服自动化后端服务")
    parser.add_argument("--port", type=int, default=5000, help="服务端口")
    parser.add_argument("--cdp-port", type=int, default=9222, help="CDP调试端口")
    parser.add_argument("--data-dir", type=str, default="", help="数据目录")
    parser.add_argument("--host", type=str, default="127.0.0.1", help="监听地址")
    return parser.parse_args()


if __name__ == "__main__":
    import uvicorn

    args = parse_args()

    # 更新配置
    settings.HOST = args.host
    settings.PORT = args.port
    settings.CDP_PORT = args.cdp_port
    if args.data_dir:
        settings.DATA_DIR = args.data_dir
        settings.DB_PATH = f"{args.data_dir}/config.db"
        settings.SCRIPTS_DIR = f"{args.data_dir}/scripts"
        settings.CHROMA_DIR = f"{args.data_dir}/chroma_db"

    uvicorn.run(
        "main:app",
        host=settings.HOST,
        port=settings.PORT,
        reload=False,
        log_level="info"
    )
