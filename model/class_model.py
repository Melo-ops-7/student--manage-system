"""班级表 ORM 模型（表名：class）。"""

from sqlalchemy import Column, ForeignKey, Integer, String
from sqlalchemy.orm import relationship

from database import Base


class Class(Base):
    __tablename__ = "class"

    id = Column(Integer, primary_key=True, autoincrement=True)
    class_name = Column(String(20), nullable=False)
    start_date = Column(String(30), nullable=False)

    head_teacher_id = Column(Integer, ForeignKey("teacher.id"), nullable=True)
    teacher_id = Column(Integer, ForeignKey("teacher.id"), nullable=True)
    ass_teacher = Column(Integer, ForeignKey("teacher.id"), nullable=True)

    is_deleted = Column(Integer, default=0, nullable=False)

    students = relationship("Student", back_populates="classes")
    head_teacher = relationship(
        "Teacher",
        foreign_keys=[head_teacher_id],
        viewonly=True,
    )
    teacher = relationship(
        "Teacher",
        foreign_keys=[teacher_id],
        viewonly=True,
    )
    assistant = relationship(
        "Teacher",
        foreign_keys=[ass_teacher],
        viewonly=True,
    )

    def __repr__(self) -> str:
        return f"<Class id={self.id} name={self.class_name!r}>"
