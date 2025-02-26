"""就业管理 RESTful 路由。"""

from __future__ import annotations

from typing import Optional

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from Dao import employments_dao
from core.security import get_current_user
from database import get_db
from schema.common_schema import ApiResp, PageData, make_page, ok
from schema.employments_schema import (
    EmploymentClassPage,
    EmploymentCreate,
    EmploymentResponse,
    EmploymentUpdate,
)

employment_router = APIRouter(dependencies=[Depends(get_current_user)])


@employment_router.get(
    "",
    response_model=ApiResp[PageData[EmploymentResponse]],
    summary="分页查询就业台账",
)
def list_employments(
    stu_id: Optional[int] = Query(None, gt=0, description="学号"),
    stu_name: Optional[str] = Query(None, max_length=30, description="学生姓名（模糊）"),
    class_id: Optional[int] = Query(None, gt=0, description="班级编号"),
    company_name: Optional[str] = Query(None, max_length=50, description="公司名称（模糊）"),
    status: Optional[str] = Query(None, pattern="^(all|employed|unemployed)$", description="就业状态"),
    min_salary: Optional[float] = Query(None, ge=0, description="薪资下限"),
    max_salary: Optional[float] = Query(None, ge=0, description="薪资上限"),
    page: int = Query(1, ge=1, description="页码"),
    size: int = Query(10, ge=1, le=200, description="每页条数"),
    order_by: str = Query("id", description="排序字段：id/stu_id/salary/employment_start_time/offer_time"),
    order: str = Query("desc", pattern="^(asc|desc)$", description="排序方向"),
    db: Session = Depends(get_db),
):
    total, items = employments_dao.list_employments(
        db,
        stu_id=stu_id,
        stu_name=stu_name,
        class_id=class_id,
        company_name=company_name,
        status=status,
        min_salary=min_salary,
        max_salary=max_salary,
        page=page,
        size=size,
        order_by=order_by,
        order=order,
    )
    return ok(make_page(total, page, size, items), message="查询成功")


@employment_router.get(
    "/by-class",
    response_model=ApiResp[EmploymentClassPage],
    summary="按班级查询全部学生就业状态（含未建就业记录学生）",
)
def list_class_employments(
    class_id: Optional[int] = Query(None, gt=0, description="班级编号（不传查全部）"),
    status: Optional[str] = Query(None, pattern="^(all|employed|unemployed)$", description="状态筛选"),
    page: int = Query(1, ge=1, description="页码"),
    size: int = Query(10, ge=1, le=200, description="每页条数"),
    db: Session = Depends(get_db),
):
    data = employments_dao.list_class_employments(
        db, class_id=class_id, status=status, page=page, size=size
    )
    return ok(data, message="查询成功")


@employment_router.post(
    "",
    status_code=201,
    response_model=ApiResp[EmploymentResponse],
    summary="新增学生就业记录",
)
def create_employment(payload: EmploymentCreate, db: Session = Depends(get_db)):
    created = employments_dao.add_employment(db, payload.model_dump())
    return ok(created, message="新增就业信息成功", code=201)


@employment_router.put(
    "/{stu_id}",
    response_model=ApiResp[EmploymentResponse],
    summary="更新学生就业记录",
)
def update_employment(stu_id: int, payload: EmploymentUpdate, db: Session = Depends(get_db)):
    updated = employments_dao.update_employment(db, stu_id, payload.model_dump())
    return ok(updated, message="更新就业信息成功")


@employment_router.delete(
    "/{stu_id}",
    response_model=ApiResp[None],
    summary="软删除学生就业记录",
)
def delete_employment(stu_id: int, db: Session = Depends(get_db)):
    employments_dao.delete_employment(db, stu_id)
    return ok(None, message="删除就业信息成功")
