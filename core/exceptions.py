"""业务异常体系与 FastAPI 全局异常处理器。"""

from __future__ import annotations

import logging
from fastapi import FastAPI, HTTPException, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from sqlalchemy.exc import SQLAlchemyError

logger = logging.getLogger("sms.api")


class AppError(Exception):
    """业务异常基类，携带 HTTP 状态码与面向用户的中文提示。"""

    status_code: int = 400

    def __init__(self, message: str, status_code: int | None = None):
        super().__init__(message)
        self.message = message
        if status_code is not None:
            self.status_code = status_code


class BadRequestError(AppError):
    status_code = 400


class UnauthorizedError(AppError):
    status_code = 401


class NotFoundError(AppError):
    status_code = 404


class ConflictError(AppError):
    status_code = 409


class BusinessValidationError(AppError):
    status_code = 422


def _format_validation_errors(errors: list) -> str:
    parts: list[str] = []
    for err in errors:
        loc = err.get("loc", ())
        field = ".".join(str(x) for x in loc[1:]) if len(loc) > 1 else ""
        msg = err.get("msg", "参数不合法")
        if msg.startswith("Value error, "):
            msg = msg[len("Value error, ") :]
        parts.append(f"{field}: {msg}" if field else msg)
    return "；".join(parts) or "请求参数校验失败"


def register_exception_handlers(app: FastAPI) -> None:
    """将所有异常统一封装为 {code, message, detail} 响应格式。"""

    @app.exception_handler(AppError)
    async def handle_app_error(_request: Request, exc: AppError) -> JSONResponse:
        return JSONResponse(
            status_code=exc.status_code,
            content={"code": exc.status_code, "message": exc.message, "detail": exc.message},
        )

    @app.exception_handler(HTTPException)
    async def handle_http_exception(_request: Request, exc: HTTPException) -> JSONResponse:
        msg = exc.detail if isinstance(exc.detail, str) else str(exc.detail)
        headers = exc.headers or {}
        return JSONResponse(
            status_code=exc.status_code,
            content={"code": exc.status_code, "message": msg, "detail": msg},
            headers=headers,
        )

    @app.exception_handler(RequestValidationError)
    async def handle_validation_error(_request: Request, exc: RequestValidationError) -> JSONResponse:
        msg = _format_validation_errors(exc.errors())
        return JSONResponse(
            status_code=422,
            content={"code": 422, "message": msg, "detail": msg},
        )

    @app.exception_handler(SQLAlchemyError)
    async def handle_db_error(_request: Request, exc: SQLAlchemyError) -> JSONResponse:
        logger.exception("Database error: %s", exc)
        msg = "数据库操作失败，请稍后重试"
        return JSONResponse(
            status_code=500,
            content={"code": 500, "message": msg, "detail": msg},
        )

    @app.exception_handler(Exception)
    async def handle_unexpected_error(_request: Request, exc: Exception) -> JSONResponse:
        logger.exception("Unhandled error: %s", exc)
        msg = "服务内部错误，请查看后端日志"
        return JSONResponse(
            status_code=500,
            content={"code": 500, "message": msg, "detail": msg},
        )
