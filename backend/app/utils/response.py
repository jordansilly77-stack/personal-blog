"""统一响应格式工具。

所有接口响应格式：{"code": 200, "data": ..., "message": ""}
"""
from typing import Any

from fastapi.responses import JSONResponse


def success(data: Any = None, message: str = "ok", code: int = 200) -> dict:
    """构建成功响应，由 FastAPI 序列化为 JSON 并返回 HTTP 200。"""
    return {"code": code, "data": data, "message": message}


def error(message: str, code: int = 400, data: Any = None) -> JSONResponse:
    """构建错误响应，直接返回指定 HTTP 状态码的 JSONResponse。"""
    return JSONResponse(
        status_code=code,
        content={"code": code, "data": data, "message": message},
    )
