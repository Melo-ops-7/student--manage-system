"""公共响应与分页模型。"""

from __future__ import annotations

from typing import Generic, List, Optional, TypeVar

from pydantic import BaseModel, Field

T = TypeVar("T")
ItemT = TypeVar("ItemT")


class ApiResp(BaseModel, Generic[T]):
    """全站统一响应外壳：{code, message, data}。"""

    code: int = Field(200, description="状态码，200/201 表示成功")
    message: str = Field("操作成功", description="提示信息")
    data: Optional[T] = None


class PageData(BaseModel, Generic[ItemT]):
    """统一分页结构。"""

    total: int = Field(..., ge=0, description="符合筛选条件的总条数")
    page: int = Field(..., ge=1, description="当前页码（从 1 开始）")
    size: int = Field(..., ge=1, description="每页条数")
    total_pages: int = Field(..., ge=0, description="总页数")
    items: List[ItemT] = Field(default_factory=list, description="当前页数据")


def make_page(total: int, page: int, size: int, items: list) -> dict:
    """组装标准分页字典。"""
    return {
        "total": total,
        "page": page,
        "size": size,
        "total_pages": (total + size - 1) // size if total > 0 else 0,
        "items": items,
    }


def ok(data: object = None, message: str = "操作成功", code: int = 200) -> dict:
    """构造统一成功响应字典。"""
    return {"code": code, "message": message, "data": data}
