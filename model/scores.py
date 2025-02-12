"""成绩表 ORM 模型（表名：scores）。"""

from sqlalchemy import CheckConstraint, Column, Float, ForeignKey, Integer, UniqueConstraint
from sqlalchemy.orm import relationship

from database import Base


class Scores(Base):
    __tablename__ = "scores"
    __table_args__ = (
        UniqueConstraint("stu_id", "exam_seq", name="uk_stu_exam"),
        CheckConstraint("score >= 0 AND score <= 100", name="ck_score_range"),
    )

    id = Column(Integer, primary_key=True, autoincrement=True)
    stu_id = Column(Integer, ForeignKey("students.stu_id"), nullable=False)
    exam_seq = Column(Integer, nullable=False)
    score = Column(Float, nullable=False)

    students = relationship("Student", back_populates="scores")

    def __repr__(self) -> str:
        return f"<Scores id={self.id} stu_id={self.stu_id} exam_seq={self.exam_seq} score={self.score}>"
