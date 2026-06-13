"""脚本执行服务"""
import importlib.util
import logging
import os
import uuid
from typing import Optional

from config import settings

logger = logging.getLogger("autochat.script_runner")


class ScriptRunner:
    """脚本动态加载与执行"""

    def __init__(self):
        """初始化脚本执行器"""
        self._running_scripts: dict[int, bool] = {}
        self._captcha_callbacks: dict[int, any] = {}

    def get_script_path(self, platform_key: str, filename: str) -> str:
        """获取脚本文件完整路径"""
        return os.path.join(settings.SCRIPTS_DIR, platform_key, filename)

    def save_script(
        self, platform_key: str, original_name: str, content: bytes
    ) -> str:
        """保存脚本文件

        Args:
            platform_key: 平台标识
            original_name: 原始文件名
            content: 文件内容

        Returns:
            保存后的文件名(UUID)
        """
        # 生成UUID文件名
        ext = os.path.splitext(original_name)[1]
        filename = f"{uuid.uuid4().hex}{ext}"

        # 创建平台目录
        platform_dir = os.path.join(settings.SCRIPTS_DIR, platform_key)
        os.makedirs(platform_dir, exist_ok=True)

        # 保存文件
        filepath = os.path.join(platform_dir, filename)
        with open(filepath, "wb") as f:
            f.write(content)

        logger.info(f"脚本已保存: {filepath}")
        return filename

    def delete_script(self, platform_key: str, filename: str) -> bool:
        """删除脚本文件

        Args:
            platform_key: 平台标识
            filename: 文件名

        Returns:
            是否删除成功
        """
        filepath = self.get_script_path(platform_key, filename)
        try:
            if os.path.exists(filepath):
                os.remove(filepath)
                logger.info(f"脚本已删除: {filepath}")
                return True
            return False
        except Exception as e:
            logger.error(f"删除脚本失败: {e}")
            return False

    async def run_script(
        self,
        script_id: int,
        platform_key: str,
        filename: str,
        page=None,
        context=None,
    ) -> dict:
        """运行脚本

        Args:
            script_id: 脚本ID
            platform_key: 平台标识
            filename: 文件名
            page: Playwright Page对象
            context: BrowserContext对象

        Returns:
            执行结果
        """
        filepath = self.get_script_path(platform_key, filename)

        if not os.path.exists(filepath):
            return {"success": False, "error": "脚本文件不存在"}

        self._running_scripts[script_id] = True

        try:
            # 动态加载脚本模块
            spec = importlib.util.spec_from_file_location(
                f"script_{script_id}", filepath
            )
            module = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(module)

            # 检查是否有run函数
            if not hasattr(module, "run") or not callable(module.run):
                return {"success": False, "error": "脚本必须包含async run函数"}

            # 创建验证码回调
            async def captcha_callback(image_base64: str) -> str:
                """验证码回调，等待用户输入"""
                logger.info(f"脚本 {script_id} 请求验证码输入")
                # 这里通过WebSocket通知前端，并等待输入
                # 实际实现需要与WebSocket配合
                return ""

            # 创建日志记录器
            script_logger = logging.getLogger(f"autochat.script.{script_id}")

            # 执行脚本
            result = await module.run(
                page=page,
                context=context,
                logger=script_logger,
                captcha_callback=captcha_callback,
            )

            return {"success": bool(result), "result": result}

        except Exception as e:
            logger.error(f"脚本执行失败: {e}")
            return {"success": False, "error": str(e)}

        finally:
            self._running_scripts.pop(script_id, None)

    def is_running(self, script_id: int) -> bool:
        """检查脚本是否正在运行"""
        return self._running_scripts.get(script_id, False)

    def stop_script(self, script_id: int):
        """停止脚本执行"""
        self._running_scripts[script_id] = False


# 全局脚本执行器实例
script_runner = ScriptRunner()
