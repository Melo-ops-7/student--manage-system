"""教师表 ORM 模型（表名：teacher）。"""

from sqlalchemy import Boolean, Column, Date, Integer, String

from database import Base


class Teacher(Base):
    __tablename__ = "teacher"

    id = Column(Integer, primary_key=True, autoincrement=True)
    teacher_name = Column(String(20), nullable=False)
    gender = Column(String(1), nullable=False)
    phone = Column(String(20), nullable=False)
    email = Column(String(30), nullable=True)
    title = Column(String(20), nullable=False)
    hire_date = Column(Date, nullable=False)
    is_deleted = Column(Boolean, default=False, nullable=False)

    def __repr__(self) -> str:
        return f"<Teacher id={self.id} name={self.teacher_name!r} title={self.title!r}>"
