"""成绩管理 RESTful 路由。"""

from __future__ import annotations

from typing import Optional

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from Dao import scores_dao
from core.security import get_current_user
from database import get_db
from schema.common_schema import ApiResp, PageData, make_page, ok
from schema.scores_schema import ScoreCreate, ScoreResponse, ScoreUpdate

scores_router = APIRouter(dependencies=[Depends(get_current_user)])


@scores_router.get(
    "",
    response_model=ApiResp[PageData[ScoreResponse]],
    summary="分页查询考核成绩",
)
def list_scores(
    stu_id: Optional[int] = Query(None, gt=0, description="学生编号（精确）"),
    stu_name: Optional[str] = Query(None, max_length=30, description="学生姓名（模糊）"),
    class_id: Optional[int] = Query(None, gt=0, description="班级编号（精确）"),
    class_name: Optional[str] = Query(None, max_length=30, description="班级名称（模糊）"),
    exam_seq: Optional[int] = Query(None, ge=1, le=99, description="考核序次"),
    min_score: Optional[float] = Query(None, ge=0, le=100, description="分数下限"),
    max_score: Optional[float] = Query(None, ge=0, le=100, description="分数上限"),
    page: int = Query(1, ge=1, description="页码"),
    size: int = Query(10, ge=1, le=200, description="每页条数"),
    order_by: str = Query("id", description="排序字段：id/stu_id/stu_name/class_name/exam_seq/score"),
    order: str = Query("desc", pattern="^(asc|desc)$", description="排序方向"),
    db: Session = Depends(get_db),
):
    total, items = scores_dao.list_scores(
        db,
        stu_id=stu_id,
        stu_name=stu_name,
        class_id=class_id,
        class_name=class_name,
        exam_seq=exam_seq,
        min_score=min_score,
        max_score=max_score,
        page=page,
        size=size,
        order_by=order_by,
        order=order,
    )
    return ok(make_page(total, page, size, items), message="查询成功")


@scores_router.post(
    "",
    status_code=201,
    response_model=ApiResp[ScoreResponse],
    summary="录入考核成绩",
)
def create_score(payload: ScoreCreate, db: Session = Depends(get_db)):
    created = scores_dao.add_score(db, payload.model_dump())
    return ok(created, message="录入成绩成功", code=201)


@scores_router.put(
    "/{score_id}",
    response_model=ApiResp[ScoreResponse],
    summary="修改考核成绩",
)
def update_score(score_id: int, payload: ScoreUpdate, db: Session = Depends(get_db)):
    updated = scores_dao.update_score(db, score_id, payload.score)
    return ok(updated, message="修改成绩成功")


@scores_router.delete(
    "/{score_id}",
    response_model=ApiResp[None],
    summary="删除考核成绩",
)
def delete_score(score_id: int, db: Session = Depends(get_db)):
    scores_dao.delete_score(db, score_id)
    return ok(None, message="删除成绩成功")
