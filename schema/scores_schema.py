"""成绩管理请求与响应模型。"""

from __future__ import annotations

from pydantic import BaseModel, Field, field_validator


class ScoreCreate(BaseModel):
    stu_id: int = Field(..., gt=0, description="学生编号")
    exam_seq: int = Field(..., ge=1, le=99, description="考核序次（1-99）")
    score: float = Field(..., ge=0, le=100, description="成绩（0-100）")

    @field_validator("score")
    @classmethod
    def round_score(cls, value: float) -> float:
        return round(float(value), 1)


class ScoreUpdate(BaseModel):
    score: float = Field(..., ge=0, le=100, description="成绩（0-100）")

    @field_validator("score")
    @classmethod
    def round_score(cls, value: float) -> float:
        return round(float(value), 1)


class ScoreResponse(BaseModel):
    id: int
    stu_id: int
    stu_name: str
    class_id: int
    class_name: str
    exam_seq: int
    score: float
