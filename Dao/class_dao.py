"""班级数据访问层（DAO）。"""

from __future__ import annotations

import logging
from typing import Any

from sqlalchemy import asc, case, desc, func
from sqlalchemy.orm import Session

from core.exceptions import BusinessValidationError, ConflictError, NotFoundError
from model.class_model import Class
from model.employments import Employment
from model.student import Student
from model.teacher import Teacher

logger = logging.getLogger("sms.dao.class")

CLASS_TEACHER_TITLES = {
    "head_teacher_id": "班主任",
    "teacher_id": "授课老师",
    "ass_teacher": "助教",
}

CLASS_SORT_COLUMNS = {
    "id": Class.id,
    "class_name": Class.class_name,
    "start_date": Class.start_date,
    "head_teacher_id": Class.head_teacher_id,
    "teacher_id": Class.teacher_id,
    "ass_teacher": Class.ass_teacher,
}


def validate_class_teachers(db: Session, payload: dict[str, Any]) -> None:
    """校验班级所选的三类教师是否存在且职称匹配。"""
    for field, required_title in CLASS_TEACHER_TITLES.items():
        teacher_id = payload.get(field)
        if teacher_id is None:
            continue
        teacher = (
            db.query(Teacher)
            .filter(Teacher.id == teacher_id, Teacher.is_deleted.is_(False))
            .first()
        )
        if teacher is None:
            raise NotFoundError(f"教师不存在或已删除（{field}={teacher_id}）")
        if teacher.title != required_title:
            raise BusinessValidationError(
                f"「{required_title}」岗位不能分配给「{teacher.teacher_name}」（当前职称：{teacher.title}）"
            )


def _enrich_classes(db: Session, classes: list[Class]) -> list[dict[str, Any]]:
    """批量补齐教师姓名与在读人数/性别统计，避免 N+1 查询。"""
    if not classes:
        return []

    class_ids = [c.id for c in classes]
    teacher_ids = {
        tid
        for c in classes
        for tid in (c.head_teacher_id, c.teacher_id, c.ass_teacher)
        if tid is not None
    }

    teacher_map: dict[int, str] = {}
    if teacher_ids:
        t_rows = (
            db.query(Teacher.id, Teacher.teacher_name)
            .filter(Teacher.id.in_(teacher_ids))
            .all()
        )
        teacher_map = {r.id: r.teacher_name for r in t_rows}

    stat_rows = (
        db.query(
            Student.class_id,
            func.count(Student.stu_id).label("total"),
            func.sum(case((Student.stu_gender == "男", 1), else_=0)).label("man_num"),
            func.sum(case((Student.stu_gender == "女", 1), else_=0)).label("women_num"),
        )
        .filter(Student.class_id.in_(class_ids), Student.is_deleted == 0)
        .group_by(Student.class_id)
        .all()
    )
    stat_map = {
        r.class_id: (int(r.total or 0), int(r.man_num or 0), int(r.women_num or 0))
        for r in stat_rows
    }

    result: list[dict[str, Any]] = []
    for c in classes:
        total, man_num, women_num = stat_map.get(c.id, (0, 0, 0))
        result.append(
            {
                "id": c.id,
                "class_name": c.class_name,
                "start_date": c.start_date,
                "head_teacher_id": c.head_teacher_id,
                "teacher_id": c.teacher_id,
                "ass_teacher": c.ass_teacher,
                "head_teacher_name": teacher_map.get(c.head_teacher_id),
                "teacher_name": teacher_map.get(c.teacher_id),
                "ass_teacher_name": teacher_map.get(c.ass_teacher),
                "student_count": total,
                "man_num": man_num,
                "women_num": women_num,
            }
        )
    return result


def list_classes(
    db: Session,
    class_name: str | None = None,
    head_teacher_id: int | None = None,
    teacher_id: int | None = None,
    ass_teacher: int | None = None,
    page: int = 1,
    size: int = 10,
    order_by: str = "id",
    order: str = "asc",
) -> tuple[int, list[dict[str, Any]]]:
    stmt = db.query(Class).filter(Class.is_deleted == 0)

    if class_name:
        stmt = stmt.filter(Class.class_name.like(f"%{class_name.strip()}%"))
    if head_teacher_id is not None:
        stmt = stmt.filter(Class.head_teacher_id == head_teacher_id)
    if teacher_id is not None:
        stmt = stmt.filter(Class.teacher_id == teacher_id)
    if ass_teacher is not None:
        stmt = stmt.filter(Class.ass_teacher == ass_teacher)

    total = stmt.count()
    sort_col = CLASS_SORT_COLUMNS.get(order_by, Class.id)
    stmt = stmt.order_by(desc(sort_col) if order == "desc" else asc(sort_col), asc(Class.id))

    rows = stmt.offset((page - 1) * size).limit(size).all()
    return total, _enrich_classes(db, rows)


def get_class_detail(db: Session, class_id: int) -> dict[str, Any]:
    cls = db.query(Class).filter(Class.id == class_id, Class.is_deleted == 0).first()
    if cls is None:
        raise NotFoundError(f"班级不存在或已删除（class_id={class_id}）")

    summary = _enrich_classes(db, [cls])[0]
    students = (
        db.query(Student)
        .filter(Student.class_id == class_id, Student.is_deleted == 0)
        .order_by(asc(Student.stu_id))
        .all()
    )
    return {
        "class_info": summary,
        "students": [
            {
                "id": s.stu_id,
                "name": s.stu_name,
                "gender": s.stu_gender,
                "age": s.stu_age,
                "degree": s.degree,
            }
            for s in students
        ],
        "student_count": len(students),
    }


def add_class(db: Session, payload: dict[str, Any]) -> dict[str, Any]:
    validate_class_teachers(db, payload)

    new_cls = Class(**payload, is_deleted=0)
    db.add(new_cls)
    db.commit()
    db.refresh(new_cls)
    return _enrich_classes(db, [new_cls])[0]


def update_class(db: Session, class_id: int, updates: dict[str, Any]) -> dict[str, Any]:
    cls = db.query(Class).filter(Class.id == class_id, Class.is_deleted == 0).first()
    if cls is None:
        raise NotFoundError(f"班级不存在或已删除（class_id={class_id}）")

    validate_class_teachers(db, updates)

    old_name = cls.class_name
    for field in ("class_name", "start_date", "head_teacher_id", "teacher_id", "ass_teacher"):
        if field in updates and updates[field] is not None:
            setattr(cls, field, updates[field])

    # 班级改名时同步冗余的 employments.class_name
    if cls.class_name != old_name:
        stu_ids_subq = db.query(Student.stu_id).filter(Student.class_id == class_id)
        db.query(Employment).filter(Employment.stu_id.in_(stu_ids_subq)).update(
            {Employment.class_name: cls.class_name}, synchronize_session=False
        )

    db.commit()
    db.refresh(cls)
    return _enrich_classes(db, [cls])[0]


def delete_class(db: Session, class_id: int) -> None:
    cls = db.query(Class).filter(Class.id == class_id, Class.is_deleted == 0).first()
    if cls is None:
        raise NotFoundError(f"班级不存在或已删除（class_id={class_id}）")

    active_students = (
        db.query(Student)
        .filter(Student.class_id == class_id, Student.is_deleted == 0)
        .count()
    )
    if active_students > 0:
        raise ConflictError(f"该班级下还有 {active_students} 名在读学生，不能删除")

    cls.is_deleted = 1
    db.commit()
