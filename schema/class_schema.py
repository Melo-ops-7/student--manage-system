"""班级管理请求与响应模型。"""

from __future__ import annotations

from datetime import date
from typing import List, Optional

from pydantic import BaseModel, Field, field_validator


def _validate_start_date(v: Optional[str]) -> Optional[str]:
    if v is None:
        return None
    s = v.strip()
    try:
        parsed = date.fromisoformat(s)
    except ValueError as exc:
        raise ValueError("开班日期必须为合法日期（YYYY-MM-DD）") from exc
    return parsed.isoformat()


class ClassCreate(BaseModel):
    class_name: str = Field(..., min_length=1, max_length=20, description="班级名称（最多 20 字）")
    start_date: str = Field(..., description="开班时间（YYYY-MM-DD）")
    head_teacher_id: int = Field(..., ge=1, description="班主任编号（需职称=班主任）")
    teacher_id: int = Field(..., ge=1, description="授课老师编号（需职称=授课老师）")
    ass_teacher: int = Field(..., ge=1, description="助教编号（需职称=助教）")

    @field_validator("class_name")
    @classmethod
    def strip_class_name(cls, v: str) -> str:
        s = v.strip()
        if not s:
            raise ValueError("班级名称不能为空")
        return s

    @field_validator("start_date")
    @classmethod
    def check_start_date(cls, v: str) -> str:
        return _validate_start_date(v) or ""


class ClassUpdate(BaseModel):
    class_name: Optional[str] = Field(None, min_length=1, max_length=20, description="班级名称")
    start_date: Optional[str] = Field(None, description="开班时间（YYYY-MM-DD）")
    head_teacher_id: Optional[int] = Field(None, ge=1, description="班主任编号")
    teacher_id: Optional[int] = Field(None, ge=1, description="授课老师编号")
    ass_teacher: Optional[int] = Field(None, ge=1, description="助教编号")

    @field_validator("class_name")
    @classmethod
    def strip_class_name(cls, v: Optional[str]) -> Optional[str]:
        if v is None:
            return None
        s = v.strip()
        if not s:
            raise ValueError("班级名称不能为空")
        return s

    @field_validator("start_date")
    @classmethod
    def check_start_date(cls, v: Optional[str]) -> Optional[str]:
        return _validate_start_date(v)


class ClassSummary(BaseModel):
    id: int
    class_name: str
    start_date: str
    head_teacher_id: Optional[int] = None
    teacher_id: Optional[int] = None
    ass_teacher: Optional[int] = None
    head_teacher_name: Optional[str] = None
    teacher_name: Optional[str] = None
    ass_teacher_name: Optional[str] = None
    student_count: int = 0
    man_num: int = 0
    women_num: int = 0


class ClassStudentItem(BaseModel):
    id: int
    name: str
    gender: Optional[str] = None
    age: Optional[int] = None
    degree: Optional[str] = None


class ClassDetail(BaseModel):
    class_info: ClassSummary
    students: List[ClassStudentItem] = Field(default_factory=list)
    student_count: int = 0
