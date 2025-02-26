"""成绩数据访问层（DAO）。"""

from __future__ import annotations

from typing import Any

from sqlalchemy import asc, desc
from sqlalchemy.orm import Session

from core.exceptions import BusinessValidationError, ConflictError, NotFoundError
from model.class_model import Class
from model.scores import Scores
from model.student import Student

SCORE_SORT_COLUMNS = {
    "id": Scores.id,
    "stu_id": Scores.stu_id,
    "stu_name": Student.stu_name,
    "class_name": Class.class_name,
    "exam_seq": Scores.exam_seq,
    "score": Scores.score,
}


def _score_row_to_dict(row) -> dict[str, Any]:
    return {
        "id": row.id,
        "stu_id": row.stu_id,
        "stu_name": row.stu_name,
        "class_id": row.class_id,
        "class_name": row.class_name,
        "exam_seq": row.exam_seq,
        "score": round(float(row.score), 1),
    }


def list_scores(
    db: Session,
    stu_id: int | None = None,
    stu_name: str | None = None,
    class_id: int | None = None,
    class_name: str | None = None,
    exam_seq: int | None = None,
    min_score: float | None = None,
    max_score: float | None = None,
    page: int = 1,
    size: int = 10,
    order_by: str = "id",
    order: str = "desc",
) -> tuple[int, list[dict[str, Any]]]:
    if min_score is not None and max_score is not None and min_score > max_score:
        raise BusinessValidationError("分数下限不能大于分数上限")

    stmt = (
        db.query(
            Scores.id,
            Scores.stu_id,
            Student.stu_name,
            Student.class_id,
            Class.class_name,
            Scores.exam_seq,
            Scores.score,
        )
        .join(Student, Scores.stu_id == Student.stu_id)
        .join(Class, Student.class_id == Class.id)
        .filter(Student.is_deleted == 0)
    )

    if stu_id is not None:
        stmt = stmt.filter(Scores.stu_id == stu_id)
    if stu_name:
        stmt = stmt.filter(Student.stu_name.like(f"%{stu_name.strip()}%"))
    if class_id is not None:
        stmt = stmt.filter(Student.class_id == class_id)
    if class_name:
        stmt = stmt.filter(Class.class_name.like(f"%{class_name.strip()}%"))
    if exam_seq is not None:
        stmt = stmt.filter(Scores.exam_seq == exam_seq)
    if min_score is not None:
        stmt = stmt.filter(Scores.score >= min_score)
    if max_score is not None:
        stmt = stmt.filter(Scores.score <= max_score)

    total = stmt.count()
    sort_col = SCORE_SORT_COLUMNS.get(order_by, Scores.id)
    stmt = stmt.order_by(desc(sort_col) if order == "desc" else asc(sort_col), desc(Scores.id))

    rows = stmt.offset((page - 1) * size).limit(size).all()
    return total, [_score_row_to_dict(r) for r in rows]


def add_score(db: Session, payload: dict[str, Any]) -> dict[str, Any]:
    stu_row = (
        db.query(Student.stu_id, Student.stu_name, Student.class_id, Class.class_name)
        .join(Class, Class.id == Student.class_id)
        .filter(Student.stu_id == payload["stu_id"], Student.is_deleted == 0)
        .first()
    )
    if stu_row is None:
        raise NotFoundError(f"学生不存在或已删除（stu_id={payload['stu_id']}）")

    dup = (
        db.query(Scores.id)
        .filter(Scores.stu_id == payload["stu_id"], Scores.exam_seq == payload["exam_seq"])
        .first()
    )
    if dup is not None:
        raise ConflictError(f"该学生第 {payload['exam_seq']} 次考核成绩已存在，不能重复录入")

    record = Scores(**payload)
    db.add(record)
    db.commit()
    db.refresh(record)
    return {
        "id": record.id,
        "stu_id": record.stu_id,
        "stu_name": stu_row.stu_name,
        "class_id": stu_row.class_id,
        "class_name": stu_row.class_name,
        "exam_seq": record.exam_seq,
        "score": round(float(record.score), 1),
    }


def update_score(db: Session, score_id: int, new_score: float) -> dict[str, Any]:
    row = (
        db.query(Scores, Student.stu_name, Student.class_id, Class.class_name)
        .join(Student, Scores.stu_id == Student.stu_id)
        .join(Class, Student.class_id == Class.id)
        .filter(Scores.id == score_id, Student.is_deleted == 0)
        .first()
    )
    if row is None:
        raise NotFoundError(f"成绩记录不存在或对应学生已删除（id={score_id}）")

    record, stu_name, class_id, class_name = row
    record.score = new_score
    db.commit()
    db.refresh(record)
    return {
        "id": record.id,
        "stu_id": record.stu_id,
        "stu_name": stu_name,
        "class_id": class_id,
        "class_name": class_name,
        "exam_seq": record.exam_seq,
        "score": round(float(record.score), 1),
    }


def delete_score(db: Session, score_id: int) -> None:
    record = db.query(Scores).filter(Scores.id == score_id).first()
    if record is None:
        raise NotFoundError(f"成绩记录不存在（id={score_id}）")
    db.delete(record)
    db.commit()
