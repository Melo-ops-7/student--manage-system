"""学生表 ORM 模型（表名：students）。"""

from sqlalchemy import Column, Date, ForeignKey, Integer, String
from sqlalchemy.orm import relationship

from database import Base


class Student(Base):
    __tablename__ = "students"

    stu_id = Column(Integer, primary_key=True, autoincrement=True)
    class_id = Column(Integer, ForeignKey("class.id"), nullable=False)
    stu_name = Column(String(30), nullable=False)
    stu_origin = Column(String(50), nullable=False)
    stu_school = Column(String(50), nullable=False)
    stu_major = Column(String(50), nullable=False)
    start_time = Column(Date, nullable=False)
    end_time = Column(Date, nullable=False)
    degree = Column(String(50), nullable=False)
    consultant_id = Column(Integer, nullable=False)
    stu_age = Column(Integer, nullable=False)
    stu_gender = Column(String(1), nullable=False)
    is_deleted = Column(Integer, nullable=False, default=0)

    scores = relationship("Scores", back_populates="students")
    classes = relationship("Class", back_populates="students")
    employments = relationship("Employment", back_populates="student")

    def __repr__(self) -> str:
        return f"<Student stu_id={self.stu_id} name={self.stu_name!r} class_id={self.class_id}>"
