"""加密服务"""
from cryptography.fernet import Fernet

from config import settings


class EncryptionService:
    """Fernet对称加密服务"""

    def __init__(self):
        """初始化加密服务"""
        # 使用配置中的密钥，确保是32字节base64编码
        key = settings.ENCRYPTION_KEY
        if len(key) < 32:
            key = key.ljust(32, "=")
        elif len(key) > 32:
            key = key[:32]

        # Fernet需要base64编码的32字节密钥
        import base64
        self._key = base64.urlsafe_b64encode(key.encode("utf-8"))
        self._fernet = Fernet(self._key)

    def encrypt(self, plaintext: str) -> str:
        """加密字符串

        Args:
            plaintext: 明文字符串

        Returns:
            加密后的base64字符串
        """
        if not plaintext:
            return ""
        return self._fernet.encrypt(plaintext.encode("utf-8")).decode("utf-8")

    def decrypt(self, ciphertext: str) -> str:
        """解密字符串

        Args:
            ciphertext: 加密的base64字符串

        Returns:
            解密后的明文字符串
        """
        if not ciphertext:
            return ""
        try:
            return self._fernet.decrypt(ciphertext.encode("utf-8")).decode("utf-8")
        except Exception:
            # 解密失败返回空字符串
            return ""


# 全局加密服务实例
encryption_service = EncryptionService()
