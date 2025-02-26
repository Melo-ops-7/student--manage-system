"""教师管理 RESTful 路由。"""

from __future__ import annotations

from typing import Optional

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from Dao import teacher_dao
from core.security import get_current_user
from database import get_db
from schema.common_schema import ApiResp, PageData, make_page, ok
from schema.teacher_schema import TeacherCreate, TeacherResponse, TeacherUpdate

teacher_router = APIRouter(dependencies=[Depends(get_current_user)])


@teacher_router.get(
    "",
    response_model=ApiResp[PageData[TeacherResponse]],
    summary="分页查询教师列表",
)
def list_teachers(
    id: Optional[int] = Query(None, ge=1, description="工号（精确匹配）"),
    teacher_name: Optional[str] = Query(None, max_length=20, description="教师姓名（模糊匹配）"),
    title: Optional[str] = Query(None, description="职称：班主任/助教/授课老师"),
    gender: Optional[str] = Query(None, pattern="^(男|女)$", description="性别：男/女"),
    page: int = Query(1, ge=1, description="页码"),
    size: int = Query(10, ge=1, le=200, description="每页条数"),
    order_by: str = Query("id", description="排序字段：id/teacher_name/title/hire_date"),
    order: str = Query("asc", pattern="^(asc|desc)$", description="排序方向"),
    db: Session = Depends(get_db),
):
    total, items = teacher_dao.list_teachers(
        db,
        teacher_id=id,
        teacher_name=teacher_name,
        title=title,
        gender=gender,
        page=page,
        size=size,
        order_by=order_by,
        order=order,
    )
    return ok(make_page(total, page, size, items), message="查询成功")


@teacher_router.get(
    "/{teacher_id}",
    response_model=ApiResp[TeacherResponse],
    summary="查询教师详情",
)
def get_teacher(teacher_id: int, db: Session = Depends(get_db)):
    return ok(teacher_dao.get_teacher_or_404(db, teacher_id), message="查询成功")


@teacher_router.post(
    "",
    status_code=201,
    response_model=ApiResp[TeacherResponse],
    summary="新增教师",
)
def create_teacher(payload: TeacherCreate, db: Session = Depends(get_db)):
    created = teacher_dao.add_teacher(db, payload)
    return ok(created, message="新增教师成功", code=201)


@teacher_router.put(
    "/{teacher_id}",
    response_model=ApiResp[TeacherResponse],
    summary="修改教师信息",
)
def update_teacher(teacher_id: int, payload: TeacherUpdate, db: Session = Depends(get_db)):
    updated = teacher_dao.update_teacher(db, teacher_id, payload)
    return ok(updated, message="修改教师信息成功")


@teacher_router.delete(
    "/{teacher_id}",
    response_model=ApiResp[None],
    summary="软删除教师",
)
def delete_teacher(teacher_id: int, db: Session = Depends(get_db)):
    teacher_dao.delete_teacher(db, teacher_id)
    return ok(None, message="删除教师成功")
