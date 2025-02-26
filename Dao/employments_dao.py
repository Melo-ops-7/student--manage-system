"""就业信息数据访问层（DAO）。"""

from __future__ import annotations

from datetime import date
from typing import Any

from sqlalchemy import and_, asc, desc, func
from sqlalchemy.orm import Session

from core.exceptions import BusinessValidationError, ConflictError, NotFoundError
from model.class_model import Class
from model.employments import Employment
from model.student import Student

EMPLOYMENT_SORT_COLUMNS = {
    "id": Employment.id,
    "stu_id": Employment.stu_id,
    "salary": Employment.salary,
    "employment_start_time": Employment.employment_start_time,
    "offer_time": Employment.offer_time,
}


def _calc_duration(start: date | None, offer: date | None) -> int | None:
    if start is None or offer is None:
        return None
    return (offer - start).days


def _serialize_employment(
    emp: Employment | None,
    stu_id: int,
    stu_name: str | None,
    class_id: int | None,
    class_name: str | None,
) -> dict[str, Any]:
    if emp is None:
        return {
            "id": None,
            "stu_id": stu_id,
            "stu_name": stu_name,
            "class_id": class_id,
            "class_name": class_name,
            "employment_start_time": None,
            "offer_time": None,
            "company_name": None,
            "salary": None,
            "duration_days": None,
        }
    return {
        "id": emp.id,
        "stu_id": stu_id,
        "stu_name": stu_name or emp.stu_name,
        "class_id": class_id,
        "class_name": class_name or emp.class_name,
        "employment_start_time": emp.employment_start_time,
        "offer_time": emp.offer_time,
        "company_name": emp.company_name,
        "salary": round(float(emp.salary), 2) if emp.salary is not None else None,
        "duration_days": _calc_duration(emp.employment_start_time, emp.offer_time),
    }


def list_employments(
    db: Session,
    stu_id: int | None = None,
    stu_name: str | None = None,
    class_id: int | None = None,
    company_name: str | None = None,
    status: str | None = None,
    min_salary: float | None = None,
    max_salary: float | None = None,
    page: int = 1,
    size: int = 10,
    order_by: str = "id",
    order: str = "desc",
) -> tuple[int, list[dict[str, Any]]]:
    if min_salary is not None and max_salary is not None and min_salary > max_salary:
        raise BusinessValidationError("最小薪资不能大于最大薪资")

    stmt = (
        db.query(Employment, Student.stu_name, Student.class_id, Class.class_name)
        .join(Student, Student.stu_id == Employment.stu_id)
        .outerjoin(Class, Class.id == Student.class_id)
        .filter(Employment.is_deleted == 0, Student.is_deleted == 0)
    )

    if stu_id is not None:
        stmt = stmt.filter(Employment.stu_id == stu_id)
    if stu_name:
        stmt = stmt.filter(Student.stu_name.like(f"%{stu_name.strip()}%"))
    if class_id is not None:
        stmt = stmt.filter(Student.class_id == class_id)
    if company_name:
        stmt = stmt.filter(Employment.company_name.like(f"%{company_name.strip()}%"))
    if status == "employed":
        stmt = stmt.filter(Employment.offer_time.isnot(None))
    elif status == "unemployed":
        stmt = stmt.filter(Employment.offer_time.is_(None))
    if min_salary is not None:
        stmt = stmt.filter(Employment.salary >= min_salary)
    if max_salary is not None:
        stmt = stmt.filter(Employment.salary <= max_salary)

    total = stmt.count()
    sort_col = EMPLOYMENT_SORT_COLUMNS.get(order_by, Employment.id)
    stmt = stmt.order_by(desc(sort_col) if order == "desc" else asc(sort_col), desc(Employment.id))

    rows = stmt.offset((page - 1) * size).limit(size).all()
    items = [
        _serialize_employment(emp, emp.stu_id, s_name, c_id, c_name)
        for emp, s_name, c_id, c_name in rows
    ]
    return total, items


def list_class_employments(
    db: Session,
    class_id: int | None = None,
    status: str | None = None,
    page: int = 1,
    size: int = 10,
) -> dict[str, Any]:
    """按班级查看全部在读学生（含尚未录入就业记录的学生）。"""
    join_cond = and_(Employment.stu_id == Student.stu_id, Employment.is_deleted == 0)

    # 先统计总览（不带 status 筛选，方便前端展示全班就业率）
    count_q = (
        db.query(
            func.count(Student.stu_id),
            func.count(Employment.offer_time),
        )
        .select_from(Student)
        .join(Class, Class.id == Student.class_id)
        .outerjoin(Employment, join_cond)
        .filter(Student.is_deleted == 0)
    )
    if class_id is not None:
        count_q = count_q.filter(Student.class_id == class_id)
    all_total, employed_count = count_q.one()
    all_total = int(all_total or 0)
    employed_count = int(employed_count or 0)

    data_q = (
        db.query(Employment, Student.stu_id, Student.stu_name, Student.class_id, Class.class_name)
        .select_from(Student)
        .join(Class, Class.id == Student.class_id)
        .outerjoin(Employment, join_cond)
        .filter(Student.is_deleted == 0)
    )
    if class_id is not None:
        data_q = data_q.filter(Student.class_id == class_id)
    if status == "employed":
        data_q = data_q.filter(Employment.offer_time.isnot(None))
    elif status == "unemployed":
        data_q = data_q.filter(Employment.offer_time.is_(None))

    filtered_total = data_q.count()
    rows = (
        data_q.order_by(asc(Student.class_id), asc(Student.stu_id))
        .offset((page - 1) * size)
        .limit(size)
        .all()
    )

    items = [
        _serialize_employment(emp, s_id, s_name, c_id, c_name)
        for emp, s_id, s_name, c_id, c_name in rows
    ]
    return {
        "total": filtered_total,
        "employed_count": employed_count,
        "unemployed_count": max(0, all_total - employed_count),
        "page": page,
        "size": size,
        "total_pages": (filtered_total + size - 1) // size if filtered_total > 0 else 0,
        "items": items,
    }


def add_employment(db: Session, payload: dict[str, Any]) -> dict[str, Any]:
    stu_id = payload["stu_id"]
    stu_row = (
        db.query(Student.stu_id, Student.stu_name, Student.class_id, Class.class_name)
        .outerjoin(Class, Class.id == Student.class_id)
        .filter(Student.stu_id == stu_id, Student.is_deleted == 0)
        .first()
    )
    if stu_row is None:
        raise NotFoundError(f"学生不存在或已删除（stu_id={stu_id}）")

    # 检查是否存在同 stu_id 记录（含软删除记录，防止触发 UNIQUE(stu_id) 冲突）
    existing = db.query(Employment).filter(Employment.stu_id == stu_id).first()
    if existing is not None:
        if existing.is_deleted == 0:
            raise ConflictError("该学生已有就业记录，请直接编辑修改")
        # 复用已软删除记录并重新激活
        existing.employment_start_time = payload["employment_start_time"]
        existing.offer_time = payload["offer_time"]
        existing.company_name = payload["company_name"]
        existing.salary = payload["salary"]
        existing.stu_name = stu_row.stu_name
        existing.class_name = stu_row.class_name
        existing.is_deleted = 0
        db.commit()
        db.refresh(existing)
        return _serialize_employment(
            existing, stu_id, stu_row.stu_name, stu_row.class_id, stu_row.class_name
        )

    record = Employment(
        stu_id=stu_id,
        employment_start_time=payload["employment_start_time"],
        offer_time=payload["offer_time"],
        company_name=payload["company_name"],
        salary=payload["salary"],
        stu_name=stu_row.stu_name,
        class_name=stu_row.class_name,
        is_deleted=0,
    )
    db.add(record)
    db.commit()
    db.refresh(record)
    return _serialize_employment(
        record, stu_id, stu_row.stu_name, stu_row.class_id, stu_row.class_name
    )


def update_employment(db: Session, stu_id: int, payload: dict[str, Any]) -> dict[str, Any]:
    row = (
        db.query(Employment, Student.stu_name, Student.class_id, Class.class_name)
        .join(Student, Student.stu_id == Employment.stu_id)
        .outerjoin(Class, Class.id == Student.class_id)
        .filter(
            Employment.stu_id == stu_id,
            Employment.is_deleted == 0,
            Student.is_deleted == 0,
        )
        .first()
    )
    if row is None:
        raise NotFoundError(f"就业记录不存在或对应学生已删除（stu_id={stu_id}）")

    emp, stu_name, class_id, class_name = row
    emp.employment_start_time = payload["employment_start_time"]
    emp.offer_time = payload["offer_time"]
    emp.company_name = payload["company_name"]
    emp.salary = payload["salary"]
    emp.stu_name = stu_name
    emp.class_name = class_name

    db.commit()
    db.refresh(emp)
    return _serialize_employment(emp, stu_id, stu_name, class_id, class_name)


def delete_employment(db: Session, stu_id: int) -> None:
    emp = (
        db.query(Employment)
        .filter(Employment.stu_id == stu_id, Employment.is_deleted == 0)
        .first()
    )
    if emp is None:
        raise NotFoundError(f"就业记录不存在或已删除（stu_id={stu_id}）")
    emp.is_deleted = 1
    db.commit()
