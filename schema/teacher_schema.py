"""教师管理请求与响应模型。"""

from __future__ import annotations

import re
from datetime import date, datetime
from typing import Literal, Optional

from pydantic import BaseModel, Field, field_validator

TeacherGender = Literal["男", "女"]
TeacherTitle = Literal["班主任", "助教", "授课老师"]

_EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
_PHONE_RE = re.compile(r"^[0-9+\-\s]{5,20}$")


def _coerce_date(value: date | datetime | str | None) -> date | None:
    if value is None:
        return None
    if isinstance(value, datetime):
        return value.date()
    if isinstance(value, date):
        return value
    s = str(value).strip()
    if not s:
        return None
    # 支持 YYYY-MM-DD 或 ISO datetime 字符串
    try:
        return date.fromisoformat(s[:10])
    except ValueError as exc:
        raise ValueError("日期格式无效，应为 YYYY-MM-DD") from exc


def _validate_email(value: Optional[str]) -> Optional[str]:
    if value is None:
        return None
    cleaned = value.strip()
    if cleaned == "":
        return ""
    if len(cleaned) > 30:
        raise ValueError("邮箱长度不能超过 30 个字符")
    if not _EMAIL_RE.match(cleaned):
        raise ValueError("邮箱格式不正确")
    return cleaned


def _validate_phone(value: Optional[str]) -> Optional[str]:
    if value is None:
        return None
    cleaned = value.strip()
    if not _PHONE_RE.match(cleaned):
        raise ValueError("电话号码格式不正确（5-20 位数字或短横线）")
    return cleaned


class TeacherCreate(BaseModel):
    id: Optional[int] = Field(None, ge=1, description="教师工号（不传则自增）")
    teacher_name: str = Field(..., min_length=1, max_length=20, description="教师姓名")
    gender: TeacherGender = Field(..., description="性别：男/女")
    phone: str = Field(..., min_length=5, max_length=20, description="电话号码")
    email: Optional[str] = Field(None, max_length=30, description="邮箱（选填）")
    title: TeacherTitle = Field(..., description="职称：班主任/助教/授课老师")
    hire_date: date = Field(..., description="入职日期（YYYY-MM-DD）")

    @field_validator("teacher_name")
    @classmethod
    def strip_name(cls, v: str) -> str:
        s = v.strip()
        if not s:
            raise ValueError("教师姓名不能为空")
        return s

    @field_validator("phone")
    @classmethod
    def check_phone(cls, v: str) -> str:
        return _validate_phone(v) or ""

    @field_validator("email")
    @classmethod
    def check_email(cls, v: Optional[str]) -> Optional[str]:
        res = _validate_email(v)
        return None if res == "" else res

    @field_validator("hire_date", mode="before")
    @classmethod
    def parse_hire_date(cls, v):
        res = _coerce_date(v)
        if res is None:
            raise ValueError("入职日期不能为空")
        return res


class TeacherUpdate(BaseModel):
    teacher_name: Optional[str] = Field(None, min_length=1, max_length=20, description="教师姓名")
    gender: Optional[TeacherGender] = Field(None, description="性别：男/女")
    phone: Optional[str] = Field(None, min_length=5, max_length=20, description="电话号码")
    email: Optional[str] = Field(None, max_length=30, description="邮箱（传空字符串表示清空）")
    title: Optional[TeacherTitle] = Field(None, description="职称：班主任/助教/授课老师")
    hire_date: Optional[date] = Field(None, description="入职日期（YYYY-MM-DD）")

    @field_validator("teacher_name")
    @classmethod
    def strip_name(cls, v: Optional[str]) -> Optional[str]:
        if v is None:
            return None
        s = v.strip()
        if not s:
            raise ValueError("教师姓名不能为空")
        return s

    @field_validator("phone")
    @classmethod
    def check_phone(cls, v: Optional[str]) -> Optional[str]:
        return _validate_phone(v)

    @field_validator("email")
    @classmethod
    def check_email(cls, v: Optional[str]) -> Optional[str]:
        return _validate_email(v)

    @field_validator("hire_date", mode="before")
    @classmethod
    def parse_hire_date(cls, v):
        return _coerce_date(v)


class TeacherResponse(BaseModel):
    id: int
    teacher_name: str
    gender: str
    phone: str
    email: Optional[str] = None
    title: str
    hire_date: Optional[date] = None
