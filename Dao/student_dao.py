"""学生数据访问层（DAO）。"""

from __future__ import annotations

from typing import Any

from sqlalchemy import asc, desc
from sqlalchemy.orm import Session

from core.exceptions import BusinessValidationError, NotFoundError
from model.class_model import Class
from model.employments import Employment
from model.student import Student

STUDENT_SORT_COLUMNS = {
    "stu_id": Student.stu_id,
    "id": Student.stu_id,
    "class_id": Student.class_id,
    "stu_name": Student.stu_name,
    "name": Student.stu_name,
    "stu_age": Student.stu_age,
    "age": Student.stu_age,
    "stu_gender": Student.stu_gender,
    "gender": Student.stu_gender,
    "start_time": Student.start_time,
    "end_time": Student.end_time,
}


def _ensure_active_class(db: Session, class_id: int) -> Class:
    cls = db.query(Class).filter(Class.id == class_id, Class.is_deleted == 0).first()
    if cls is None:
        raise NotFoundError(f"班级不存在或已删除（class_id={class_id}）")
    return cls


def _serialize_student(stu: Student, class_name: str | None) -> dict[str, Any]:
    return {
        "stu_id": stu.stu_id,
        "class_id": stu.class_id,
        "class_name": class_name,
        "stu_name": stu.stu_name,
        "stu_origin": stu.stu_origin,
        "stu_school": stu.stu_school,
        "stu_major": stu.stu_major,
        "start_time": stu.start_time,
        "end_time": stu.end_time,
        "degree": stu.degree,
        "consultant_id": stu.consultant_id,
        "stu_age": stu.stu_age,
        "stu_gender": stu.stu_gender,
    }


def get_student(db: Session, stu_id: int) -> dict[str, Any]:
    row = (
        db.query(Student, Class.class_name)
        .outerjoin(Class, Class.id == Student.class_id)
        .filter(Student.stu_id == stu_id, Student.is_deleted == 0)
        .first()
    )
    if row is None:
        raise NotFoundError(f"学生不存在或已删除（stu_id={stu_id}）")
    return _serialize_student(row[0], row[1])


def list_students(
    db: Session,
    stu_id: int | None = None,
    stu_name: str | None = None,
    class_id: int | None = None,
    gender: str | None = None,
    degree: str | None = None,
    min_age: int | None = None,
    max_age: int | None = None,
    page: int = 1,
    size: int = 10,
    order_by: str = "stu_id",
    order: str = "desc",
) -> tuple[int, list[dict[str, Any]]]:
    if min_age is not None and max_age is not None and min_age > max_age:
        raise BusinessValidationError("最小年龄不能大于最大年龄")

    stmt = (
        db.query(Student, Class.class_name)
        .outerjoin(Class, Class.id == Student.class_id)
        .filter(Student.is_deleted == 0)
    )

    if stu_id is not None:
        stmt = stmt.filter(Student.stu_id == stu_id)
    if stu_name:
        stmt = stmt.filter(Student.stu_name.like(f"%{stu_name.strip()}%"))
    if class_id is not None:
        stmt = stmt.filter(Student.class_id == class_id)
    if gender:
        stmt = stmt.filter(Student.stu_gender == gender)
    if degree:
        stmt = stmt.filter(Student.degree == degree)
    if min_age is not None:
        stmt = stmt.filter(Student.stu_age >= min_age)
    if max_age is not None:
        stmt = stmt.filter(Student.stu_age <= max_age)

    total = stmt.count()
    sort_col = STUDENT_SORT_COLUMNS.get(order_by, Student.stu_id)
    stmt = stmt.order_by(desc(sort_col) if order == "desc" else asc(sort_col), desc(Student.stu_id))

    rows = stmt.offset((page - 1) * size).limit(size).all()
    return total, [_serialize_student(stu, cname) for stu, cname in rows]


def add_student(db: Session, payload: dict[str, Any]) -> dict[str, Any]:
    cls = _ensure_active_class(db, payload["class_id"])

    student = Student(**payload, is_deleted=0)
    db.add(student)
    db.commit()
    db.refresh(student)
    return _serialize_student(student, cls.class_name)


def update_student(db: Session, stu_id: int, payload: dict[str, Any]) -> dict[str, Any]:
    student = (
        db.query(Student)
        .filter(Student.stu_id == stu_id, Student.is_deleted == 0)
        .first()
    )
    if student is None:
        raise NotFoundError(f"学生不存在或已删除（stu_id={stu_id}）")

    cls = _ensure_active_class(db, payload["class_id"])

    for field, value in payload.items():
        setattr(student, field, value)

    # 同步冗余就业表中的学生姓名与班级名
    db.query(Employment).filter(Employment.stu_id == stu_id).update(
        {Employment.stu_name: student.stu_name, Employment.class_name: cls.class_name},
        synchronize_session=False,
    )

    db.commit()
    db.refresh(student)
    return _serialize_student(student, cls.class_name)


def delete_student(db: Session, stu_id: int) -> None:
    """软删除学生，保留成绩与历史记录以保证可追溯性。"""
    student = (
        db.query(Student)
        .filter(Student.stu_id == stu_id, Student.is_deleted == 0)
        .first()
    )
    if student is None:
        raise NotFoundError(f"学生不存在或已删除（stu_id={stu_id}）")

    student.is_deleted = 1
    db.commit()
