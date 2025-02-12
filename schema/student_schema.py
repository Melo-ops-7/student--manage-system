"""学生管理请求与响应模型。"""

from __future__ import annotations

from datetime import date
from typing import Literal, Optional

from pydantic import BaseModel, Field, field_validator

DegreeType = Literal["高中", "中专", "大专", "本科", "硕士", "博士"]
GenderType = Literal["男", "女"]


class StudentPayload(BaseModel):
    class_id: int = Field(..., gt=0, description="所属班级 ID")
    stu_name: str = Field(..., min_length=2, max_length=30, description="学生姓名")
    stu_origin: str = Field(..., min_length=2, max_length=50, description="籍贯")
    stu_school: str = Field(..., min_length=2, max_length=50, description="毕业院校")
    stu_major: str = Field(..., min_length=2, max_length=50, description="专业")
    start_time: date = Field(..., description="入学时间（YYYY-MM-DD）")
    end_time: date = Field(..., description="毕业时间（YYYY-MM-DD）")
    degree: DegreeType = Field(..., description="学历")
    consultant_id: int = Field(..., ge=1, description="顾问编号")
    stu_age: int = Field(..., ge=15, le=80, description="年龄（15-80）")
    stu_gender: GenderType = Field(..., description="性别（男/女）")

    @field_validator("stu_name")
    @classmethod
    def validate_name(cls, v: str) -> str:
        s = v.strip()
        if len(s) < 2:
            raise ValueError("姓名至少 2 个字")
        if not all(ch.isalpha() or ch in " ·" for ch in s):
            raise ValueError("姓名只能包含中文、字母、空格或间隔号")
        return s

    @field_validator("stu_origin", "stu_school", "stu_major")
    @classmethod
    def strip_text(cls, v: str) -> str:
        s = v.strip()
        if len(s) < 2:
            raise ValueError("长度至少 2 个字")
        return s

    @field_validator("end_time")
    @classmethod
    def validate_date_order(cls, value: date, info) -> date:
        start_time = info.data.get("start_time")
        if start_time is not None and value <= start_time:
            raise ValueError("毕业时间必须晚于入学时间")
        return value


class StudentResponse(BaseModel):
    stu_id: int
    class_id: int
    class_name: Optional[str] = None
    stu_name: str
    stu_origin: str
    stu_school: str
    stu_major: str
    start_time: date
    end_time: date
    degree: str
    consultant_id: int
    stu_age: int
    stu_gender: str
