"""统一导出全部 ORM 模型，确保 metadata.create_all 能一次性注册全部表。"""

from model.teacher import Teacher
from model.class_model import Class
from model.student import Student
from model.scores import Scores
from model.employments import Employment

__all__ = ["Teacher", "Class", "Student", "Scores", "Employment"]
