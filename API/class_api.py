"""班级管理 RESTful 路由。"""

from __future__ import annotations

from typing import Optional

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from Dao import class_dao
from core.security import get_current_user
from database import get_db
from schema.class_schema import ClassCreate, ClassDetail, ClassSummary, ClassUpdate
from schema.common_schema import ApiResp, PageData, make_page, ok

class_router = APIRouter(dependencies=[Depends(get_current_user)])


@class_router.get(
    "",
    response_model=ApiResp[PageData[ClassSummary]],
    summary="分页查询班级列表",
)
def list_classes(
    class_name: Optional[str] = Query(None, max_length=20, description="班级名称（模糊）"),
    head_teacher_id: Optional[int] = Query(None, ge=1, description="按班主任筛选"),
    teacher_id: Optional[int] = Query(None, ge=1, description="按授课老师筛选"),
    ass_teacher: Optional[int] = Query(None, ge=1, description="按助教筛选"),
    page: int = Query(1, ge=1, description="页码"),
    size: int = Query(10, ge=1, le=200, description="每页条数"),
    order_by: str = Query("id", description="排序字段：id/class_name/start_date/head_teacher_id/teacher_id/ass_teacher"),
    order: str = Query("asc", pattern="^(asc|desc)$", description="排序方向"),
    db: Session = Depends(get_db),
):
    total, items = class_dao.list_classes(
        db,
        class_name=class_name,
        head_teacher_id=head_teacher_id,
        teacher_id=teacher_id,
        ass_teacher=ass_teacher,
        page=page,
        size=size,
        order_by=order_by,
        order=order,
    )
    return ok(make_page(total, page, size, items), message="查询成功")


@class_router.get(
    "/{class_id}",
    response_model=ApiResp[ClassDetail],
    summary="查询班级详情（含班级学员名单）",
)
def get_class(class_id: int, db: Session = Depends(get_db)):
    return ok(class_dao.get_class_detail(db, class_id), message="查询成功")


@class_router.post(
    "",
    status_code=201,
    response_model=ApiResp[ClassSummary],
    summary="新增班级",
)
def create_class(payload: ClassCreate, db: Session = Depends(get_db)):
    created = class_dao.add_class(db, payload.model_dump())
    return ok(created, message="新增班级成功", code=201)


@class_router.put(
    "/{class_id}",
    response_model=ApiResp[ClassSummary],
    summary="修改班级信息",
)
def update_class(class_id: int, payload: ClassUpdate, db: Session = Depends(get_db)):
    updated = class_dao.update_class(db, class_id, payload.model_dump(exclude_unset=True))
    return ok(updated, message="修改班级信息成功")


@class_router.delete(
    "/{class_id}",
    response_model=ApiResp[None],
    summary="软删除班级",
)
def delete_class(class_id: int, db: Session = Depends(get_db)):
    class_dao.delete_class(db, class_id)
    return ok(None, message="删除班级成功")
