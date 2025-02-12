"""就业信息表 ORM 模型（表名：employments）。"""

from sqlalchemy import CheckConstraint, Column, Date, Float, ForeignKey, Integer, String, UniqueConstraint
from sqlalchemy.orm import relationship

from database import Base


class Employment(Base):
    __tablename__ = "employments"
    __table_args__ = (
        UniqueConstraint("stu_id", name="stu_id"),
        CheckConstraint(
            "offer_time IS NULL OR employment_start_time IS NULL "
            "OR employment_start_time <= offer_time",
            name="employments_chk_1",
        ),
    )

    id = Column(Integer, primary_key=True, autoincrement=True)
    stu_id = Column(Integer, ForeignKey("students.stu_id"), nullable=False)
    employment_start_time = Column(Date, nullable=True)
    offer_time = Column(Date, nullable=True)
    company_name = Column(String(50), nullable=True)
    salary = Column(Float, nullable=True)
    is_deleted = Column(Integer, default=0, nullable=False)

    # 冗余字段（保持与现有库结构兼容，并在学生/班级变更时同步）
    stu_name = Column(String(30), nullable=True)
    class_name = Column(String(30), nullable=True)

    student = relationship("Student", back_populates="employments")

    def __repr__(self) -> str:
        return f"<Employment id={self.id} stu_id={self.stu_id} company={self.company_name!r}>"
