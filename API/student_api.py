"""学生管理 RESTful 路由。"""

from __future__ import annotations

from typing import Optional

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from Dao import student_dao
from core.security import get_current_user
from database import get_db
from schema.common_schema import ApiResp, PageData, make_page, ok
from schema.student_schema import StudentPayload, StudentResponse

student_router = APIRouter(dependencies=[Depends(get_current_user)])


@student_router.get(
    "",
    response_model=ApiResp[PageData[StudentResponse]],
    summary="分页查询学生列表",
)
def list_students(
    stu_id: Optional[int] = Query(None, gt=0, description="学号（精确匹配）"),
    stu_name: Optional[str] = Query(None, max_length=30, description="姓名（模糊匹配）"),
    class_id: Optional[int] = Query(None, gt=0, description="班级编号"),
    gender: Optional[str] = Query(None, pattern="^(男|女)$", description="性别"),
    degree: Optional[str] = Query(None, description="学历"),
    min_age: Optional[int] = Query(None, ge=0, le=120, description="年龄下限"),
    max_age: Optional[int] = Query(None, ge=0, le=120, description="年龄上限"),
    page: int = Query(1, ge=1, description="页码"),
    size: int = Query(10, ge=1, le=200, description="每页条数"),
    order_by: str = Query("stu_id", description="排序字段"),
    order: str = Query("desc", pattern="^(asc|desc)$", description="排序方向"),
    db: Session = Depends(get_db),
):
    total, items = student_dao.list_students(
        db,
        stu_id=stu_id,
        stu_name=stu_name,
        class_id=class_id,
        gender=gender,
        degree=degree,
        min_age=min_age,
        max_age=max_age,
        page=page,
        size=size,
        order_by=order_by,
        order=order,
    )
    return ok(make_page(total, page, size, items), message="查询成功")


@student_router.get(
    "/{stu_id}",
    response_model=ApiResp[StudentResponse],
    summary="查询学生详情",
)
def get_student(stu_id: int, db: Session = Depends(get_db)):
    return ok(student_dao.get_student(db, stu_id), message="查询成功")


@student_router.post(
    "",
    status_code=201,
    response_model=ApiResp[StudentResponse],
    summary="新增学生档案",
)
def create_student(payload: StudentPayload, db: Session = Depends(get_db)):
    created = student_dao.add_student(db, payload.model_dump())
    return ok(created, message="新增学生成功", code=201)


@student_router.put(
    "/{stu_id}",
    response_model=ApiResp[StudentResponse],
    summary="更新学生档案",
)
def update_student(stu_id: int, payload: StudentPayload, db: Session = Depends(get_db)):
    updated = student_dao.update_student(db, stu_id, payload.model_dump())
    return ok(updated, message="更新学生信息成功")


@student_router.delete(
    "/{stu_id}",
    response_model=ApiResp[None],
    summary="软删除学生档案",
)
def delete_student(stu_id: int, db: Session = Depends(get_db)):
    student_dao.delete_student(db, stu_id)
    return ok(None, message="删除学生成功")
