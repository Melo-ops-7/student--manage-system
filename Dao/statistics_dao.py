"""统计分析数据访问层（DAO）。"""

from __future__ import annotations

from typing import Any

from sqlalchemy import Integer, asc, case, desc, func
from sqlalchemy.orm import Session

from model.class_model import Class
from model.employments import Employment
from model.scores import Scores
from model.student import Student
from model.teacher import Teacher


def _count_all(query) -> int:
    return int(query.order_by(None).count())


def _date_diff_days(db: Session, end_col, start_col):
    """兼容 MySQL 与 SQLite 的日期相减（天）表达式。"""
    dialect = db.bind.dialect.name if db.bind is not None else "mysql"
    if dialect == "sqlite":
        return func.cast(func.julianday(end_col) - func.julianday(start_col), Integer)
    return func.datediff(end_col, start_col)


def get_overview_stats(db: Session) -> dict[str, Any]:
    """全系统聚合 KPI，避免前端全量拉表计算。"""
    stu_row = (
        db.query(
            func.count(Student.stu_id),
            func.sum(case((Student.stu_gender == "男", 1), else_=0)),
            func.sum(case((Student.stu_gender == "女", 1), else_=0)),
        )
        .filter(Student.is_deleted == 0)
        .one()
    )
    student_count = int(stu_row[0] or 0)
    man_count = int(stu_row[1] or 0)
    women_count = int(stu_row[2] or 0)

    class_count = db.query(func.count(Class.id)).filter(Class.is_deleted == 0).scalar() or 0
    teacher_count = (
        db.query(func.count(Teacher.id)).filter(Teacher.is_deleted.is_(False)).scalar() or 0
    )

    score_row = (
        db.query(
            func.count(Scores.id),
            func.avg(Scores.score),
            func.sum(case((Scores.score >= 60, 1), else_=0)),
            func.sum(case((Scores.score >= 80, 1), else_=0)),
        )
        .join(Student, Student.stu_id == Scores.stu_id)
        .filter(Student.is_deleted == 0)
        .one()
    )
    score_count = int(score_row[0] or 0)
    avg_score = round(float(score_row[1]), 1) if score_row[1] is not None else 0.0
    pass_rate = round(int(score_row[2] or 0) / score_count * 100, 1) if score_count else 0.0
    good_rate = round(int(score_row[3] or 0) / score_count * 100, 1) if score_count else 0.0

    diff_expr = _date_diff_days(db, Employment.offer_time, Employment.employment_start_time)
    emp_row = (
        db.query(
            func.count(Employment.id),
            func.avg(Employment.salary),
            func.max(Employment.salary),
            func.min(Employment.salary),
            func.min(diff_expr),
        )
        .join(Student, Student.stu_id == Employment.stu_id)
        .filter(
            Student.is_deleted == 0,
            Employment.is_deleted == 0,
            Employment.offer_time.isnot(None),
        )
        .one()
    )
    employed_count = int(emp_row[0] or 0)
    unemployed_count = max(0, student_count - employed_count)
    employment_rate = (
        round(employed_count / student_count * 100, 1) if student_count else 0.0
    )
    avg_salary = round(float(emp_row[1]), 2) if emp_row[1] is not None else 0.0
    max_salary = round(float(emp_row[2]), 2) if emp_row[2] is not None else 0.0
    min_salary = round(float(emp_row[3]), 2) if emp_row[3] is not None else 0.0
    fastest_days = int(emp_row[4]) if emp_row[4] is not None else None

    return {
        "student_count": student_count,
        "man_count": man_count,
        "women_count": women_count,
        "class_count": int(class_count),
        "teacher_count": int(teacher_count),
        "score_count": score_count,
        "avg_score": avg_score,
        "pass_rate": pass_rate,
        "good_rate": good_rate,
        "employed_count": employed_count,
        "unemployed_count": unemployed_count,
        "employment_rate": employment_rate,
        "avg_salary": avg_salary,
        "max_salary": max_salary,
        "min_salary": min_salary,
        "fastest_days": fastest_days,
    }


def list_students_over_age(
    db: Session,
    min_age: int = 30,
    page: int = 1,
    size: int = 10,
    order_by: str = "stu_id",
    order: str = "asc",
) -> tuple[int, list[dict[str, Any]]]:
    sort_columns = {
        "stu_id": Student.stu_id,
        "id": Student.stu_id,
        "stu_name": Student.stu_name,
        "name": Student.stu_name,
        "stu_age": Student.stu_age,
        "age": Student.stu_age,
        "start_time": Student.start_time,
        "end_time": Student.end_time,
    }
    sort_col = sort_columns.get(order_by, Student.stu_id)

    stmt = (
        db.query(Student, Class.class_name)
        .outerjoin(Class, Class.id == Student.class_id)
        .filter(Student.stu_age >= min_age, Student.is_deleted == 0)
    )
    total = _count_all(stmt)
    rows = (
        stmt.order_by(desc(sort_col) if order == "desc" else asc(sort_col))
        .offset((page - 1) * size)
        .limit(size)
        .all()
    )
    items = [
        {
            "stu_id": stu.stu_id,
            "class_id": stu.class_id,
            "class_name": cname,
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
        for stu, cname in rows
    ]
    return total, items


def list_class_headcount(
    db: Session,
    page: int = 1,
    size: int = 10,
    order_by: str = "class_id",
    order: str = "asc",
) -> tuple[int, list[dict[str, Any]]]:
    total_col = func.count(Student.stu_id).label("total")
    man_col = func.sum(case((Student.stu_gender == "男", 1), else_=0)).label("man_num")
    women_col = func.sum(case((Student.stu_gender == "女", 1), else_=0)).label("women_num")

    sort_columns = {
        "class_id": Class.id,
        "class_name": Class.class_name,
        "total": total_col,
        "man_num": man_col,
        "women_num": women_col,
    }
    sort_col = sort_columns.get(order_by, Class.id)

    stmt = (
        db.query(
            Class.id.label("class_id"),
            Class.class_name,
            total_col,
            man_col,
            women_col,
        )
        .select_from(Class)
        .outerjoin(
            Student,
            (Student.class_id == Class.id) & (Student.is_deleted == 0),
        )
        .filter(Class.is_deleted == 0)
        .group_by(Class.id, Class.class_name)
    )
    total_rows = _count_all(stmt)
    rows = (
        stmt.order_by(desc(sort_col) if order == "desc" else asc(sort_col))
        .offset((page - 1) * size)
        .limit(size)
        .all()
    )
    items = [
        {
            "class_id": r.class_id,
            "class_name": r.class_name,
            "total": int(r.total or 0),
            "man_num": int(r.man_num or 0),
            "women_num": int(r.women_num or 0),
        }
        for r in rows
    ]
    return total_rows, items


def list_students_above_80(
    db: Session,
    page: int = 1,
    size: int = 10,
    order_by: str = "stu_id",
    order: str = "asc",
) -> tuple[int, list[dict[str, Any]]]:
    sort_columns = {
        "stu_id": Student.stu_id,
        "id": Student.stu_id,
        "stu_name": Student.stu_name,
        "name": Student.stu_name,
    }
    sort_col = sort_columns.get(order_by, Student.stu_id)

    stmt = (
        db.query(Student.stu_id, Student.stu_name, Class.class_name)
        .join(Scores, Scores.stu_id == Student.stu_id)
        .outerjoin(Class, Class.id == Student.class_id)
        .filter(Student.is_deleted == 0)
        .group_by(Student.stu_id, Student.stu_name, Class.class_name)
        .having(func.min(Scores.score) >= 80)
    )
    total = _count_all(stmt)
    students = (
        stmt.order_by(desc(sort_col) if order == "desc" else asc(sort_col))
        .offset((page - 1) * size)
        .limit(size)
        .all()
    )
    if not students:
        return total, []

    stu_ids = [r.stu_id for r in students]
    score_rows = (
        db.query(Scores.stu_id, Scores.exam_seq, Scores.score)
        .filter(Scores.stu_id.in_(stu_ids))
        .order_by(Scores.stu_id, Scores.exam_seq)
        .all()
    )
    score_map: dict[int, list[dict[str, Any]]] = {}
    for sid, seq, sc in score_rows:
        score_map.setdefault(sid, []).append(
            {"exam_seq": seq, "score": round(float(sc), 1)}
        )

    return total, [
        {
            "stu_id": r.stu_id,
            "stu_name": r.stu_name,
            "class_name": r.class_name,
            "scores": score_map.get(r.stu_id, []),
        }
        for r in students
    ]


def list_repeated_fails(
    db: Session,
    page: int = 1,
    size: int = 10,
    order_by: str = "stu_id",
    order: str = "asc",
) -> tuple[int, list[dict[str, Any]]]:
    sort_columns = {
        "stu_id": Student.stu_id,
        "id": Student.stu_id,
        "stu_name": Student.stu_name,
        "class_name": Class.class_name,
        "exam_seq": Scores.exam_seq,
        "score": Scores.score,
    }
    sort_col = sort_columns.get(order_by, Student.stu_id)

    fail_subq = (
        db.query(Scores.stu_id)
        .join(Student, Student.stu_id == Scores.stu_id)
        .filter(Student.is_deleted == 0, Scores.score < 60)
        .group_by(Scores.stu_id)
        .having(func.count(Scores.id) >= 2)
        .subquery()
    )

    stmt = (
        db.query(
            Scores.id.label("score_id"),
            Student.stu_id,
            Student.stu_name,
            Class.class_name,
            Scores.exam_seq,
            Scores.score,
        )
        .join(Student, Scores.stu_id == Student.stu_id)
        .join(Class, Class.id == Student.class_id)
        .filter(
            Scores.stu_id.in_(db.query(fail_subq.c.stu_id)),
            Scores.score < 60,
            Student.is_deleted == 0,
        )
    )
    total = _count_all(stmt)
    rows = (
        stmt.order_by(
            desc(sort_col) if order == "desc" else asc(sort_col),
            asc(Student.stu_id),
            asc(Scores.exam_seq),
        )
        .offset((page - 1) * size)
        .limit(size)
        .all()
    )
    return total, [
        {
            "score_id": r.score_id,
            "stu_id": r.stu_id,
            "stu_name": r.stu_name,
            "class_name": r.class_name,
            "exam_seq": r.exam_seq,
            "score": round(float(r.score), 1),
        }
        for r in rows
    ]


def list_class_exam_avg(
    db: Session,
    page: int = 1,
    size: int = 10,
    order_by: str = "avg_score",
    order: str = "desc",
) -> tuple[int, list[dict[str, Any]]]:
    avg_col = func.avg(Scores.score).label("avg_score")
    sort_columns = {
        "exam_seq": Scores.exam_seq,
        "class_id": Student.class_id,
        "class_name": Class.class_name,
        "avg_score": avg_col,
    }
    sort_col = sort_columns.get(order_by, avg_col)

    stmt = (
        db.query(
            Scores.exam_seq,
            Student.class_id,
            Class.class_name,
            avg_col,
        )
        .join(Student, Student.stu_id == Scores.stu_id)
        .join(Class, Class.id == Student.class_id)
        .filter(Student.is_deleted == 0)
        .group_by(Scores.exam_seq, Student.class_id, Class.class_name)
    )
    total = _count_all(stmt)
    rows = (
        stmt.order_by(
            desc(sort_col) if order == "desc" else asc(sort_col),
            asc(Scores.exam_seq),
            asc(Student.class_id),
        )
        .offset((page - 1) * size)
        .limit(size)
        .all()
    )
    return total, [
        {
            "exam_seq": r.exam_seq,
            "class_id": r.class_id,
            "class_name": r.class_name,
            "avg_score": round(float(r.avg_score), 2),
        }
        for r in rows
    ]


def list_top_salary(db: Session, limit: int = 5) -> tuple[int, list[dict[str, Any]]]:
    rows = (
        db.query(
            Student.stu_id,
            Student.stu_name,
            Class.class_name,
            Employment.salary,
            Employment.employment_start_time,
            Employment.offer_time,
            Employment.company_name,
        )
        .join(Student, Student.stu_id == Employment.stu_id)
        .join(Class, Student.class_id == Class.id)
        .filter(
            Student.is_deleted == 0,
            Employment.is_deleted == 0,
            Employment.salary.isnot(None),
        )
        .order_by(desc(Employment.salary), asc(Student.stu_id))
        .limit(limit)
        .all()
    )
    items = [
        {
            "stu_id": r.stu_id,
            "stu_name": r.stu_name,
            "class_name": r.class_name,
            "salary": round(float(r.salary), 2),
            "employment_start_time": r.employment_start_time,
            "offer_time": r.offer_time,
            "company_name": r.company_name,
        }
        for r in rows
    ]
    return len(items), items


def list_employment_duration(
    db: Session,
    page: int = 1,
    size: int = 10,
    order_by: str = "duration_time",
    order: str = "asc",
) -> tuple[int, list[dict[str, Any]]]:
    duration_col = _date_diff_days(
        db, Employment.offer_time, Employment.employment_start_time
    ).label("duration_time")

    sort_columns = {
        "stu_id": Student.stu_id,
        "id": Student.stu_id,
        "stu_name": Student.stu_name,
        "name": Student.stu_name,
        "duration_time": duration_col,
    }
    sort_col = sort_columns.get(order_by, duration_col)

    stmt = (
        db.query(
            Student.stu_id,
            Student.stu_name,
            Class.class_name,
            Employment.employment_start_time,
            Employment.offer_time,
            duration_col,
        )
        .join(Employment, Employment.stu_id == Student.stu_id)
        .join(Class, Class.id == Student.class_id)
        .filter(
            Employment.employment_start_time.isnot(None),
            Employment.offer_time.isnot(None),
            Student.is_deleted == 0,
            Employment.is_deleted == 0,
        )
    )
    total = _count_all(stmt)
    rows = (
        stmt.order_by(
            desc(sort_col) if order == "desc" else asc(sort_col),
            asc(Student.stu_id),
        )
        .offset((page - 1) * size)
        .limit(size)
        .all()
    )
    return total, [
        {
            "stu_id": r.stu_id,
            "stu_name": r.stu_name,
            "class_name": r.class_name,
            "employment_start_time": r.employment_start_time,
            "offer_time": r.offer_time,
            "duration_time": int(r.duration_time),
        }
        for r in rows
    ]


def list_class_duration_avg(
    db: Session,
    page: int = 1,
    size: int = 10,
    order_by: str = "class_id",
    order: str = "asc",
) -> tuple[int, list[dict[str, Any]]]:
    duration_avg_col = func.avg(
        _date_diff_days(db, Employment.offer_time, Employment.employment_start_time)
    ).label("duration_time_avg")
    employed_col = func.count(Employment.id).label("employed_count")

    sort_columns = {
        "class_id": Class.id,
        "class_name": Class.class_name,
        "duration_time_avg": duration_avg_col,
        "employed_count": employed_col,
    }
    sort_col = sort_columns.get(order_by, Class.id)

    stmt = (
        db.query(
            Class.id.label("class_id"),
            Class.class_name,
            employed_col,
            duration_avg_col,
        )
        .select_from(Student)
        .join(Employment, Employment.stu_id == Student.stu_id)
        .join(Class, Class.id == Student.class_id)
        .filter(
            Employment.employment_start_time.isnot(None),
            Employment.offer_time.isnot(None),
            Student.is_deleted == 0,
            Employment.is_deleted == 0,
        )
        .group_by(Class.id, Class.class_name)
    )
    total = _count_all(stmt)
    rows = (
        stmt.order_by(desc(sort_col) if order == "desc" else asc(sort_col))
        .offset((page - 1) * size)
        .limit(size)
        .all()
    )
    return total, [
        {
            "class_id": r.class_id,
            "class_name": r.class_name,
            "employed_count": int(r.employed_count or 0),
            "duration_time_avg": round(float(r.duration_time_avg or 0.0), 2),
        }
        for r in rows
    ]
