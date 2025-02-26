"""统计分析 RESTful 路由（总览 KPI + 8 张决策报表）。"""

from __future__ import annotations

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from Dao import statistics_dao
from core.security import get_current_user
from database import get_db
from schema.common_schema import ApiResp, PageData, make_page, ok
from schema.statistics_schema import (
    Above80StudentItem,
    ClassDurationAvgItem,
    ClassExamAvgItem,
    ClassHeadcountItem,
    OverviewStats,
    RepeatedFailItem,
    StudentDurationItem,
    TopSalaryItem,
)
from schema.student_schema import StudentResponse

statistics_router = APIRouter(dependencies=[Depends(get_current_user)])


@statistics_router.get(
    "/overview",
    response_model=ApiResp[OverviewStats],
    summary="全局聚合 KPI 总览",
)
def overview(db: Session = Depends(get_db)):
    return ok(statistics_dao.get_overview_stats(db), message="查询成功")


@statistics_router.get(
    "/students/over-30",
    response_model=ApiResp[PageData[StudentResponse]],
    summary="报表 1：达到指定年龄（默认 30 岁及以上）的学员列表",
)
def students_over_30(
    min_age: int = Query(30, ge=0, le=120, description="年龄下限（默认 30）"),
    page: int = Query(1, ge=1),
    size: int = Query(10, ge=1, le=200),
    order_by: str = Query("stu_id", description="排序字段：stu_id/stu_name/stu_age/start_time/end_time"),
    order: str = Query("asc", pattern="^(asc|desc)$"),
    db: Session = Depends(get_db),
):
    total, items = statistics_dao.list_students_over_age(
        db, min_age=min_age, page=page, size=size, order_by=order_by, order=order
    )
    return ok(make_page(total, page, size, items), message="查询成功")


@statistics_router.get(
    "/classes/headcount",
    response_model=ApiResp[PageData[ClassHeadcountItem]],
    summary="报表 2：各班级在读人数与性别分布",
)
def class_headcount(
    page: int = Query(1, ge=1),
    size: int = Query(10, ge=1, le=200),
    order_by: str = Query("class_id", description="排序字段：class_id/class_name/total/man_num/women_num"),
    order: str = Query("asc", pattern="^(asc|desc)$"),
    db: Session = Depends(get_db),
):
    total, items = statistics_dao.list_class_headcount(
        db, page=page, size=size, order_by=order_by, order=order
    )
    return ok(make_page(total, page, size, items), message="查询成功")


@statistics_router.get(
    "/scores/above-80",
    response_model=ApiResp[PageData[Above80StudentItem]],
    summary="报表 3：每场考核均 >= 80 分的优秀学员",
)
def scores_above_80(
    page: int = Query(1, ge=1),
    size: int = Query(10, ge=1, le=200),
    order_by: str = Query("stu_id", description="排序字段：stu_id/stu_name"),
    order: str = Query("asc", pattern="^(asc|desc)$"),
    db: Session = Depends(get_db),
):
    total, items = statistics_dao.list_students_above_80(
        db, page=page, size=size, order_by=order_by, order=order
    )
    return ok(make_page(total, page, size, items), message="查询成功")


@statistics_router.get(
    "/scores/repeated-fails",
    response_model=ApiResp[PageData[RepeatedFailItem]],
    summary="报表 4：两次及以上不及格学员的不及格明细",
)
def scores_repeated_fails(
    page: int = Query(1, ge=1),
    size: int = Query(10, ge=1, le=200),
    order_by: str = Query("stu_id", description="排序字段：stu_id/stu_name/class_name/exam_seq/score"),
    order: str = Query("asc", pattern="^(asc|desc)$"),
    db: Session = Depends(get_db),
):
    total, items = statistics_dao.list_repeated_fails(
        db, page=page, size=size, order_by=order_by, order=order
    )
    return ok(make_page(total, page, size, items), message="查询成功")


@statistics_router.get(
    "/scores/class-avg",
    response_model=ApiResp[PageData[ClassExamAvgItem]],
    summary="报表 5：各场次各班级平均分排名",
)
def scores_class_avg(
    page: int = Query(1, ge=1),
    size: int = Query(10, ge=1, le=200),
    order_by: str = Query("avg_score", description="排序字段：exam_seq/class_id/class_name/avg_score"),
    order: str = Query("desc", pattern="^(asc|desc)$"),
    db: Session = Depends(get_db),
):
    total, items = statistics_dao.list_class_exam_avg(
        db, page=page, size=size, order_by=order_by, order=order
    )
    return ok(make_page(total, page, size, items), message="查询成功")


@statistics_router.get(
    "/employments/top-salary",
    response_model=ApiResp[PageData[TopSalaryItem]],
    summary="报表 6：就业薪资最高的前 N 名学员（默认 TOP 5）",
)
def employments_top_salary(
    limit: int = Query(5, ge=1, le=50, description="返回前 N 名"),
    db: Session = Depends(get_db),
):
    total, items = statistics_dao.list_top_salary(db, limit=limit)
    return ok(make_page(total, 1, limit, items), message="查询成功")


@statistics_router.get(
    "/employments/duration",
    response_model=ApiResp[PageData[StudentDurationItem]],
    summary="报表 7：学员就业时长明细（offer 时间 - 开放时间）",
)
def employments_duration(
    page: int = Query(1, ge=1),
    size: int = Query(10, ge=1, le=200),
    order_by: str = Query("duration_time", description="排序字段：stu_id/stu_name/duration_time"),
    order: str = Query("asc", pattern="^(asc|desc)$"),
    db: Session = Depends(get_db),
):
    total, items = statistics_dao.list_employment_duration(
        db, page=page, size=size, order_by=order_by, order=order
    )
    return ok(make_page(total, page, size, items), message="查询成功")


@statistics_router.get(
    "/employments/class-duration-avg",
    response_model=ApiResp[PageData[ClassDurationAvgItem]],
    summary="报表 8：各班级平均就业时长",
)
def employments_class_duration_avg(
    page: int = Query(1, ge=1),
    size: int = Query(10, ge=1, le=200),
    order_by: str = Query("class_id", description="排序字段：class_id/class_name/duration_time_avg/employed_count"),
    order: str = Query("asc", pattern="^(asc|desc)$"),
    db: Session = Depends(get_db),
):
    total, items = statistics_dao.list_class_duration_avg(
        db, page=page, size=size, order_by=order_by, order=order
    )
    return ok(make_page(total, page, size, items), message="查询成功")
