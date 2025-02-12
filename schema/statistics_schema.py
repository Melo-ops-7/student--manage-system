"""统计分析响应模型。"""

from __future__ import annotations

from datetime import date
from typing import List, Optional

from pydantic import BaseModel, Field


class OverviewStats(BaseModel):
    student_count: int = 0
    man_count: int = 0
    women_count: int = 0
    class_count: int = 0
    teacher_count: int = 0
    score_count: int = 0
    avg_score: float = 0.0
    pass_rate: float = 0.0
    good_rate: float = 0.0
    employed_count: int = 0
    unemployed_count: int = 0
    employment_rate: float = 0.0
    avg_salary: float = 0.0
    max_salary: float = 0.0
    min_salary: float = 0.0
    fastest_days: Optional[int] = None


class ClassHeadcountItem(BaseModel):
    class_id: int
    class_name: Optional[str] = None
    total: int
    man_num: int
    women_num: int


class ScorePoint(BaseModel):
    exam_seq: int
    score: float


class Above80StudentItem(BaseModel):
    stu_id: int
    stu_name: str
    class_name: Optional[str] = None
    scores: List[ScorePoint] = Field(default_factory=list)


class RepeatedFailItem(BaseModel):
    score_id: int
    stu_id: int
    stu_name: str
    class_name: str
    exam_seq: int
    score: float


class ClassExamAvgItem(BaseModel):
    exam_seq: int
    class_id: int
    class_name: str
    avg_score: float


class TopSalaryItem(BaseModel):
    stu_id: int
    stu_name: str
    class_name: str
    salary: Optional[float] = None
    employment_start_time: Optional[date] = None
    offer_time: Optional[date] = None
    company_name: Optional[str] = None


class StudentDurationItem(BaseModel):
    stu_id: int
    stu_name: str
    class_name: str
    employment_start_time: date
    offer_time: date
    duration_time: int


class ClassDurationAvgItem(BaseModel):
    class_id: int
    class_name: str
    employed_count: int
    duration_time_avg: float
