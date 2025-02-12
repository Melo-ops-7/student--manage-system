"""就业管理请求与响应模型。"""

from __future__ import annotations

from datetime import date
from typing import List, Optional

from pydantic import BaseModel, Field, field_validator, model_validator


def _validate_employment_rules(
    employment_start_time: date | None,
    offer_time: date | None,
    company_name: str | None,
    salary: float | None,
) -> None:
    if offer_time is not None and employment_start_time is None:
        raise ValueError("已有 offer 下发时间，就业开放时间不能为空")

    if offer_time is None and (
        employment_start_time is not None
        or company_name is not None
        or salary is not None
    ):
        raise ValueError("offer 未下发时，就业开放时间、公司名称与薪资必须为空")

    if (
        offer_time is not None
        and employment_start_time is not None
        and offer_time < employment_start_time
    ):
        raise ValueError("offer 下发时间不能早于就业开放时间")


class EmploymentBase(BaseModel):
    employment_start_time: Optional[date] = Field(None, description="就业开放时间")
    offer_time: Optional[date] = Field(None, description="offer 下发时间")
    company_name: Optional[str] = Field(None, max_length=50, description="就业公司名称（最多 50 字）")
    salary: Optional[float] = Field(None, ge=0, le=100000, description="就业薪资（元/月）")

    @field_validator("company_name")
    @classmethod
    def normalize_company(cls, v: Optional[str]) -> Optional[str]:
        if v is None:
            return None
        s = v.strip()
        return s if s else None

    @model_validator(mode="after")
    def validate_rules(self):
        _validate_employment_rules(
            self.employment_start_time,
            self.offer_time,
            self.company_name,
            self.salary,
        )
        return self


class EmploymentCreate(EmploymentBase):
    stu_id: int = Field(..., gt=0, description="学生编号")


class EmploymentUpdate(EmploymentBase):
    pass


class EmploymentResponse(BaseModel):
    id: Optional[int] = None
    stu_id: int
    stu_name: Optional[str] = None
    class_id: Optional[int] = None
    class_name: Optional[str] = None
    employment_start_time: Optional[date] = None
    offer_time: Optional[date] = None
    company_name: Optional[str] = None
    salary: Optional[float] = None
    duration_days: Optional[int] = None


class EmploymentClassPage(BaseModel):
    total: int = Field(..., ge=0, description="学生总数（含未就业）")
    employed_count: int = Field(..., ge=0, description="已就业人数")
    unemployed_count: int = Field(..., ge=0, description="待就业人数")
    page: int = Field(..., ge=1)
    size: int = Field(..., ge=1)
    total_pages: int = Field(..., ge=0)
    items: List[EmploymentResponse] = Field(default_factory=list)
