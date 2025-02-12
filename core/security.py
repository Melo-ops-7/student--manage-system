"""基于标准库 HS256 JWT 的认证工具（零额外第三方加密依赖）。"""

from __future__ import annotations

import base64
import hashlib
import hmac
import json
import time
from typing import Any

from fastapi import Depends
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from core.config import settings
from core.exceptions import UnauthorizedError

_bearer = HTTPBearer(auto_error=False)


def _b64url_encode(data: bytes) -> str:
    return base64.urlsafe_b64encode(data).rstrip(b"=").decode("ascii")


def _b64url_decode(segment: str) -> bytes:
    padding = "=" * (-len(segment) % 4)
    return base64.urlsafe_b64decode(segment + padding)


def verify_admin_credentials(username: str, password: str) -> bool:
    """使用常量时间比较校验管理员凭据，避免时序侧信道。"""
    u_ok = hmac.compare_digest(username.strip(), settings.admin_username)
    p_ok = hmac.compare_digest(password, settings.admin_password)
    return u_ok and p_ok


def create_access_token(username: str, expire_minutes: int | None = None) -> tuple[str, int]:
    """签发标准 HS256 JWT，返回 (token, expires_in_seconds)。"""
    ttl = (expire_minutes or settings.jwt_expire_minutes) * 60
    now = int(time.time())
    header = {"alg": "HS256", "typ": "JWT"}
    payload = {
        "sub": username,
        "role": "admin",
        "iat": now,
        "exp": now + ttl,
    }
    header_b64 = _b64url_encode(json.dumps(header, separators=(",", ":")).encode("utf-8"))
    payload_b64 = _b64url_encode(json.dumps(payload, separators=(",", ":")).encode("utf-8"))
    signing_input = f"{header_b64}.{payload_b64}".encode("ascii")
    sig = hmac.new(settings.jwt_secret.encode("utf-8"), signing_input, hashlib.sha256).digest()
    token = f"{header_b64}.{payload_b64}.{_b64url_encode(sig)}"
    return token, ttl


def decode_access_token(token: str) -> dict[str, Any]:
    """校验签名与过期时间，返回 payload。"""
    parts = token.split(".")
    if len(parts) != 3:
        raise UnauthorizedError("登录凭证格式无效，请重新登录")

    header_b64, payload_b64, sig_b64 = parts
    signing_input = f"{header_b64}.{payload_b64}".encode("ascii")
    expected_sig = hmac.new(
        settings.jwt_secret.encode("utf-8"), signing_input, hashlib.sha256
    ).digest()

    try:
        actual_sig = _b64url_decode(sig_b64)
        payload = json.loads(_b64url_decode(payload_b64).decode("utf-8"))
    except Exception as exc:
        raise UnauthorizedError("登录凭证损坏，请重新登录") from exc

    if not hmac.compare_digest(actual_sig, expected_sig):
        raise UnauthorizedError("登录凭证签名无效，请重新登录")

    exp = payload.get("exp")
    if not isinstance(exp, int) or exp < int(time.time()):
        raise UnauthorizedError("登录已过期，请重新登录")

    if not payload.get("sub"):
        raise UnauthorizedError("登录凭证缺少用户信息")

    return payload


def get_current_user(
    credentials: HTTPAuthorizationCredentials | None = Depends(_bearer),
) -> dict[str, Any]:
    """FastAPI 路由鉴权依赖：解析 Bearer Token 并返回当前用户。"""
    if credentials is None or credentials.scheme.lower() != "bearer":
        raise UnauthorizedError("未登录或缺少认证令牌")
    payload = decode_access_token(credentials.credentials)
    return {"username": payload["sub"], "role": payload.get("role", "admin")}
