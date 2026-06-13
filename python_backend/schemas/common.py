"""通用Schema定义"""
from typing import Any, Generic, Optional, TypeVar

from pydantic import BaseModel, Field

T = TypeVar("T")


class ResponseModel(BaseModel):
    """统一响应格式"""

    code: int = Field(default=0, description="状态码，0表示成功")
    message: str = Field(default="success", description="响应消息")
    data: Optional[Any] = Field(default=None, description="响应数据")

    @classmethod
    def success(cls, data: Any = None, message: str = "success") -> "ResponseModel":
        """成功响应"""
        return cls(code=0, message=message, data=data)

    @classmethod
    def error(cls, code: int, message: str) -> "ResponseModel":
        """错误响应"""
        return cls(code=code, message=message, data=None)


class ErrorResponse(BaseModel):
    """错误响应"""

    code: int
    message: str
    detail: Optional[str] = None


# 错误码常量
class ErrorCode:
    """错误码定义"""

    SUCCESS = 0
    PARAM_ERROR = 1001
    NOT_FOUND = 1002
    MODEL_CALL_FAILED = 1003
    SCRIPT_EXEC_FAILED = 1004
    DB_ERROR = 2001
    PLAYWRIGHT_ERROR = 3001
    LOGIN_ERROR = 3002
