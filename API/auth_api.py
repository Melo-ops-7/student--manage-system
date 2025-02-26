"""认证接口路由：登录签发 JWT、查询当前用户、退出登录。"""

from __future__ import annotations

from fastapi import APIRouter, Depends

from core.config import settings
from core.exceptions import UnauthorizedError
from core.security import create_access_token, get_current_user, verify_admin_credentials
from schema.auth_schema import LoginRequest, TokenData, UserInfo
from schema.common_schema import ApiResp, ok

auth_router = APIRouter()


@auth_router.post("/login", response_model=ApiResp[TokenData], summary="管理员登录")
def login(payload: LoginRequest):
    if not verify_admin_credentials(payload.username, payload.password):
        raise UnauthorizedError("用户名或密码错误")

    expire_minutes = settings.jwt_expire_minutes if payload.remember else min(120, settings.jwt_expire_minutes)
    token, expires_in = create_access_token(payload.username.strip(), expire_minutes=expire_minutes)
    return ok(
        data={
            "access_token": token,
            "token_type": "bearer",
            "expires_in": expires_in,
            "user": {"username": payload.username.strip(), "role": "admin"},
        },
        message="登录成功",
    )


@auth_router.get("/me", response_model=ApiResp[UserInfo], summary="获取当前登录用户")
def me(user: dict = Depends(get_current_user)):
    return ok(data=user, message="查询成功")


@auth_router.post("/logout", response_model=ApiResp[None], summary="退出登录")
def logout(_user: dict = Depends(get_current_user)):
    return ok(data=None, message="已退出登录")
