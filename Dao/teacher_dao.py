"""教师数据访问层（DAO）。"""

from __future__ import annotations

import logging
from typing import Any

from sqlalchemy import asc, desc, or_
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from core.exceptions import ConflictError, NotFoundError
from model.class_model import Class
from model.teacher import Teacher
from schema.teacher_schema import TeacherCreate, TeacherUpdate

logger = logging.getLogger("sms.dao.teacher")

TEACHER_SORT_COLUMNS = {
    "id": Teacher.id,
    "teacher_name": Teacher.teacher_name,
    "title": Teacher.title,
    "hire_date": Teacher.hire_date,
}

# 班级表中的教师外键列与对应职称要求
_CLASS_ROLE_COLUMNS = (
    (Class.head_teacher_id, "班主任"),
    (Class.teacher_id, "授课老师"),
    (Class.ass_teacher, "助教"),
)


def to_dict(teacher: Teacher) -> dict[str, Any]:
    return {
        "id": teacher.id,
        "teacher_name": teacher.teacher_name,
        "gender": teacher.gender,
        "phone": teacher.phone,
        "email": teacher.email,
        "title": teacher.title,
        "hire_date": teacher.hire_date,
    }


def find_teacher(db: Session, teacher_id: int) -> Teacher | None:
    return (
        db.query(Teacher)
        .filter(Teacher.id == teacher_id, Teacher.is_deleted.is_(False))
        .first()
    )


def get_teacher_or_404(db: Session, teacher_id: int) -> dict[str, Any]:
    teacher = find_teacher(db, teacher_id)
    if teacher is None:
        raise NotFoundError(f"教师不存在或已删除（工号={teacher_id}）")
    return to_dict(teacher)


def list_teachers(
    db: Session,
    teacher_id: int | None = None,
    teacher_name: str | None = None,
    title: str | None = None,
    gender: str | None = None,
    page: int = 1,
    size: int = 10,
    order_by: str = "id",
    order: str = "asc",
) -> tuple[int, list[dict[str, Any]]]:
    stmt = db.query(Teacher).filter(Teacher.is_deleted.is_(False))

    if teacher_id is not None:
        stmt = stmt.filter(Teacher.id == teacher_id)
    if teacher_name:
        stmt = stmt.filter(Teacher.teacher_name.like(f"%{teacher_name.strip()}%"))
    if title:
        stmt = stmt.filter(Teacher.title == title)
    if gender:
        stmt = stmt.filter(Teacher.gender == gender)

    total = stmt.count()
    sort_col = TEACHER_SORT_COLUMNS.get(order_by, Teacher.id)
    stmt = stmt.order_by(desc(sort_col) if order == "desc" else asc(sort_col), asc(Teacher.id))

    rows = stmt.offset((page - 1) * size).limit(size).all()
    return total, [to_dict(t) for t in rows]


def add_teacher(db: Session, data: TeacherCreate) -> dict[str, Any]:
    teacher = Teacher(
        teacher_name=data.teacher_name,
        gender=data.gender,
        phone=data.phone,
        email=data.email,
        title=data.title,
        hire_date=data.hire_date,
        is_deleted=False,
    )
    if data.id is not None:
        teacher.id = data.id

    db.add(teacher)
    try:
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        logger.warning("Failed to add teacher id=%s: %s", data.id, exc)
        raise ConflictError(f"工号 {data.id} 已被占用，请更换其他工号") from exc

    db.refresh(teacher)
    return to_dict(teacher)


def update_teacher(db: Session, teacher_id: int, data: TeacherUpdate) -> dict[str, Any]:
    teacher = find_teacher(db, teacher_id)
    if teacher is None:
        raise NotFoundError(f"教师不存在或已删除（工号={teacher_id}）")

    updates = data.model_dump(exclude_unset=True)

    # 如果要变更职称，检查该教师当前是否在未删除班级中担任旧职称岗位
    new_title = updates.get("title")
    if new_title is not None and new_title != teacher.title:
        for col, role_title in _CLASS_ROLE_COLUMNS:
            if role_title != new_title:
                assigned = (
                    db.query(Class.class_name)
                    .filter(Class.is_deleted == 0, col == teacher_id)
                    .first()
                )
                if assigned is not None:
                    raise ConflictError(
                        f"该教师当前担任「{assigned.class_name}」的{role_title}，请先调整班级师资后再修改职称"
                    )

    for field, value in updates.items():
        if field == "email":
            teacher.email = None if value == "" else value
        elif value is not None:
            setattr(teacher, field, value)

    db.commit()
    db.refresh(teacher)
    return to_dict(teacher)


def delete_teacher(db: Session, teacher_id: int) -> None:
    teacher = find_teacher(db, teacher_id)
    if teacher is None:
        raise NotFoundError(f"教师不存在或已删除（工号={teacher_id}）")

    # 防止删除仍绑定在有效班级上的教师
    active_class = (
        db.query(Class.class_name)
        .filter(
            Class.is_deleted == 0,
            or_(
                Class.head_teacher_id == teacher_id,
                Class.teacher_id == teacher_id,
                Class.ass_teacher == teacher_id,
            ),
        )
        .first()
    )
    if active_class is not None:
        raise ConflictError(
            f"该教师已关联到班级「{active_class.class_name}」，请先在班级管理中更换师资后再删除"
        )

    teacher.is_deleted = True
    db.commit()
