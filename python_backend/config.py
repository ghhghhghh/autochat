"""应用配置管理"""
import os
from pathlib import Path
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """应用设置"""

    # 服务配置
    HOST: str = "127.0.0.1"
    PORT: int = 5000
    CDP_PORT: int = 9222

    # 数据目录
    DATA_DIR: str = ""
    DB_PATH: str = ""
    SCRIPTS_DIR: str = ""
    CHROMA_DIR: str = ""

    # 加密配置
    ENCRYPTION_KEY: str = "autochat-dev-encryption-key-32b!"  # 32字节开发密钥

    # 默认设置
    DEFAULT_AUTO_SEND: bool = False
    DEFAULT_CONFIDENCE_THRESHOLD: float = 0.8

    class Config:
        env_prefix = "AUTOCHAT_"

    def model_post_init(self, __context) -> None:
        """初始化后设置默认路径"""
        if not self.DATA_DIR:
            self.DATA_DIR = os.path.join(os.path.expanduser("~"), ".autochat", "data")
        if not self.DB_PATH:
            self.DB_PATH = os.path.join(self.DATA_DIR, "config.db")
        if not self.SCRIPTS_DIR:
            self.SCRIPTS_DIR = os.path.join(self.DATA_DIR, "scripts")
        if not self.CHROMA_DIR:
            self.CHROMA_DIR = os.path.join(self.DATA_DIR, "chroma_db")

        # 确保目录存在
        os.makedirs(self.DATA_DIR, exist_ok=True)
        os.makedirs(self.SCRIPTS_DIR, exist_ok=True)
        os.makedirs(self.CHROMA_DIR, exist_ok=True)


# 全局设置实例
settings = Settings()
