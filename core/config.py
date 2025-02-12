"""应用配置管理：统一从环境变量与 .env 加载。"""

from __future__ import annotations

import os
from dataclasses import dataclass, field
from pathlib import Path
from typing import List

from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / ".env")


def _env(key: str, default: str = "") -> str:
    val = os.getenv(key)
    return val.strip() if val is not None and val.strip() != "" else default


def _env_int(key: str, default: int) -> int:
    raw = _env(key)
    if not raw:
        return default
    try:
        return int(raw)
    except ValueError:
        return default


def _env_list(key: str, default: List[str]) -> List[str]:
    raw = _env(key)
    if not raw:
        return default
    return [item.strip() for item in raw.split(",") if item.strip()]


@dataclass(frozen=True)
class Settings:
    app_name: str = "学生管理信息系统"
    app_version: str = "2.0.0"

    # 数据库配置
    db_host: str = field(default_factory=lambda: _env("DB_HOST", "127.0.0.1"))
    db_port: int = field(default_factory=lambda: _env_int("DB_PORT", 3306))
    db_name: str = field(default_factory=lambda: _env("DB_NAME", "student_manage"))
    db_user: str = field(default_factory=lambda: _env("DB_USER", "root"))
    db_password: str = field(default_factory=lambda: _env("DB_PASSWORD", ""))
    database_url: str = field(default_factory=lambda: _env("DATABASE_URL", ""))

    # 认证配置（基于 .env，不新增数据库表）
    admin_username: str = field(default_factory=lambda: _env("ADMIN_USERNAME", "root"))
    admin_password: str = field(default_factory=lambda: _env("ADMIN_PASSWORD", "123456"))
    jwt_secret: str = field(
        default_factory=lambda: _env("JWT_SECRET", "student-manage-dev-secret-change-in-prod")
    )
    jwt_expire_minutes: int = field(default_factory=lambda: _env_int("JWT_EXPIRE_MINUTES", 720))

    # CORS 允许源
    cors_origins: List[str] = field(
        default_factory=lambda: _env_list(
            "CORS_ORIGINS",
            [
                "http://localhost:5173",
                "http://127.0.0.1:5173",
                "http://localhost:4173",
                "http://127.0.0.1:4173",
                "http://localhost:3000",
                "http://127.0.0.1:3000",
                "http://localhost:8080",
                "http://127.0.0.1:8080",
            ],
        )
    )


settings = Settings()
