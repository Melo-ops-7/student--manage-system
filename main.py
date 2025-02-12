"""学生管理信息系统 —— FastAPI 后端入口。"""

from __future__ import annotations

import logging
import time
from contextlib import asynccontextmanager

import uvicorn
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware

import model  # noqa: F401 - 确保所有 ORM 模型注册到 Base.metadata
from API.auth_api import auth_router
from API.class_api import class_router
from API.employments_api import employment_router
from API.scores_api import scores_router
from API.statistics_api import statistics_router
from API.student_api import student_router
from API.teacher_api import teacher_router
from core.config import settings
from core.exceptions import register_exception_handlers
from database import Base, check_db_connection, engine
from schema.common_schema import ok

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)
logger = logging.getLogger("sms.app")


@asynccontextmanager
async def lifespan(_app: FastAPI):
    try:
        Base.metadata.create_all(bind=engine)
        logger.info("Database schema verified successfully.")
    except Exception as exc:
        logger.warning("Database initialization skipped/failed at startup: %s", exc)
    yield


def create_app() -> FastAPI:
    application = FastAPI(
        title=settings.app_name,
        version=settings.app_version,
        description="学生档案、班级师资、考核成绩、就业去向与统计分析一体化 RESTful API。",
        lifespan=lifespan,
    )

    application.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    @application.middleware("http")
    async def log_requests(request: Request, call_next):
        start = time.perf_counter()
        response = await call_next(request)
        elapsed_ms = (time.perf_counter() - start) * 1000
        logger.info(
            "%s %s -> %d (%.1f ms)",
            request.method,
            request.url.path,
            response.status_code,
            elapsed_ms,
        )
        return response

    register_exception_handlers(application)

    @application.get("/health", tags=["系统状态"], summary="健康检查")
    def health_check():
        db_ok = check_db_connection()
        return ok(
            data={
                "status": "ok" if db_ok else "degraded",
                "database": "connected" if db_ok else "disconnected",
                "version": settings.app_version,
            },
            message="服务运行正常" if db_ok else "数据库连接异常",
        )

    application.include_router(auth_router, prefix="/auth", tags=["认证鉴权"])
    application.include_router(student_router, prefix="/students", tags=["学生管理"])
    application.include_router(class_router, prefix="/classes", tags=["班级管理"])
    application.include_router(scores_router, prefix="/scores", tags=["成绩管理"])
    application.include_router(employment_router, prefix="/employments", tags=["就业管理"])
    application.include_router(teacher_router, prefix="/teachers", tags=["教师管理"])
    application.include_router(statistics_router, prefix="/statistics", tags=["统计分析"])

    return application


app = create_app()


if __name__ == "__main__":
    uvicorn.run("main:app", host="127.0.0.1", port=8000, reload=True)
