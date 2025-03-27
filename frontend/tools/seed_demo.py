# -*- coding: utf-8 -*-
"""
生成一个「演示数据库」，让前端在有数据的状态下跑起来。

这个脚本只做三件事：建库 → 按 model 结构建表 → 灌演示数据。
它不修改任何后端代码，也不动你原来的库。

用法：
    python frontend/tools/seed_demo.py
    # 然后用演示库启动后端（仅本次进程生效）：
    DB_NAME=student_manage_demo python -m uvicorn main:app --port 8000
"""

import os
import random
import datetime as dt

import pymysql

DB_NAME = os.getenv("DEMO_DB_NAME", "student_manage_demo")
HOST = os.getenv("DB_HOST", "localhost")
PORT = int(os.getenv("DB_PORT", "3306"))
USER = os.getenv("DB_USER", "root")
PASSWORD = os.getenv("DB_PASSWORD", "123456")

DDL = [
    """
    CREATE TABLE IF NOT EXISTS teacher (
        id INT PRIMARY KEY AUTO_INCREMENT,
        teacher_name VARCHAR(20) NOT NULL,
        gender VARCHAR(4) NOT NULL,
        phone VARCHAR(20) NOT NULL,
        email VARCHAR(50) NULL,
        title VARCHAR(20) NOT NULL,
        hire_date DATETIME NULL,
        is_deleted INT NOT NULL DEFAULT 0
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4
    """,
    """
    CREATE TABLE IF NOT EXISTS class (
        class_id INT PRIMARY KEY AUTO_INCREMENT,
        class_name VARCHAR(20) NOT NULL,
        start_date VARCHAR(30) NOT NULL,
        head_teacher_id INT NULL,
        teacher_id INT NULL,
        ass_teacher INT NULL,
        is_deleted INT NOT NULL DEFAULT 0,
        CONSTRAINT fk_class_head FOREIGN KEY (head_teacher_id) REFERENCES teacher(id),
        CONSTRAINT fk_class_teacher FOREIGN KEY (teacher_id) REFERENCES teacher(id),
        CONSTRAINT fk_class_ass FOREIGN KEY (ass_teacher) REFERENCES teacher(id)
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4
    """,
    """
    CREATE TABLE IF NOT EXISTS students (
        stu_id INT PRIMARY KEY AUTO_INCREMENT,
        class_id INT NOT NULL,
        stu_name VARCHAR(30) NOT NULL,
        stu_origin VARCHAR(50) NOT NULL,
        stu_school VARCHAR(50) NOT NULL,
        stu_major VARCHAR(50) NOT NULL,
        start_time DATE NOT NULL,
        end_time DATE NOT NULL,
        degree VARCHAR(50) NOT NULL,
        consultant_id INT NOT NULL,
        stu_age INT NOT NULL,
        stu_gender VARCHAR(1) NOT NULL,
        is_deleted INT NOT NULL DEFAULT 0,
        CONSTRAINT fk_stu_class FOREIGN KEY (class_id) REFERENCES class(class_id)
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4
    """,
    """
    CREATE TABLE IF NOT EXISTS scores (
        id INT PRIMARY KEY AUTO_INCREMENT,
        stu_id INT NOT NULL,
        exam_seq INT NOT NULL,
        score FLOAT NOT NULL,
        CONSTRAINT uk_demo_stu_exam UNIQUE (stu_id, exam_seq),
        CONSTRAINT ck_demo_score CHECK (score >= 0 AND score <= 100),
        CONSTRAINT fk_score_stu FOREIGN KEY (stu_id) REFERENCES students(stu_id)
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4
    """,
    """
    CREATE TABLE IF NOT EXISTS employments (
        id INT PRIMARY KEY AUTO_INCREMENT,
        stu_id INT NOT NULL,
        employment_start_time DATE NULL,
        offer_time DATE NULL,
        company_name VARCHAR(50) NULL,
        salary FLOAT NULL,
        is_deleted INT NOT NULL DEFAULT 0,
        stu_name VARCHAR(30) NULL,
        class_name VARCHAR(30) NULL,
        CONSTRAINT uk_demo_emp_stu UNIQUE (stu_id),
        CONSTRAINT fk_emp_stu FOREIGN KEY (stu_id) REFERENCES students(stu_id)
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4
    """,
]

SURNAME = list("王李张刘陈杨黄赵吴周徐孙马朱胡郭何高林罗郑梁谢宋唐许韩冯邓曹彭曾肖田董袁潘蒋蔡余杜叶程苏魏吕丁任沈姚卢姜崔钟谭陆汪范金石廖贾夏韦付方白邹孟熊秦邱江尹薛闫段雷侯龙史陶黎贺顾毛郝龚邵万钱严覃武戴莫孔向汤")
GIVEN = ["浩然", "子轩", "雨桐", "思远", "明轩", "佳宁", "宇航", "欣然", "嘉豪", "文博", "晓东", "诗涵", "俊杰", "若曦", "天佑", "雅雯", "泽宇", "梦洁", "志强", "晨曦", "鸿飞", "静怡", "书豪", "语嫣", "国栋", "碧瑶", "锦程", "清扬", "昊宇", "淑芬", "子墨", "灵萱", "维哲", "心怡", "建辉", "婉清", "奕辰", "紫萱", "烨磊", "冰洁"]

MAJORS = ["计算机科学与技术", "软件工程", "电气工程及其自动化", "机械设计制造及其自动化", "土木工程", "数学与应用数学", "材料成型及控制工程", "物联网工程", "环境工程", "经济学", "统计学", "人工智能"]
SCHOOLS = ["深圳大学", "广东工业大学", "华南理工大学", "中山大学", "暨南大学", "南方科技大学", "东莞理工学院", "广州大学", "湖南大学", "南昌大学", "桂林电子科技大学"]
ORIGINS = ["广东深圳", "广东广州", "湖南长沙", "江西南昌", "广西南宁", "湖北武汉", "福建厦门", "河南郑州", "四川成都", "安徽合肥", "山东济南"]
DEGREES = ["大专", "本科", "本科", "本科", "硕士"]
COMPANIES = ["腾讯科技（深圳）", "华为技术", "字节跳动", "大疆创新", "比亚迪", "平安科技", "招商银行", "微众银行", "顺丰科技", "金蝶软件", "商汤科技", "中兴通讯", "迈瑞医疗", "货拉拉", "深圳农商银行", "TCL 实业", "oppo 广东", "深信服", "汇川技术", "吉利汽车研究院"]
TITLES = ["AI 应用开发工程师", "AI 智能体开发", "算法工程师", "全栈开发工程师", "数据开发工程师", "软件工程师"]

TEACHER_SEED = [
    ("李美琳", "女", "班主任", "2019-03-06"),
    ("何静", "女", "班主任", "2020-04-08"),
    ("吴海峰", "男", "班主任", "2018-09-12"),
    ("王强", "男", "授课老师", "2019-08-12"),
    ("赵梦洁", "女", "授课老师", "2020-06-15"),
    ("陈立国", "男", "授课老师", "2021-03-01"),
    ("冯磊", "男", "授课老师", "2022-02-21"),
    ("孙晓宇", "女", "助教", "2021-09-13"),
    ("郑雪", "女", "助教", "2022-07-04"),
    ("许文涛", "男", "助教", "2023-03-06"),
    ("邓秋月", "女", "助教", "2023-08-28"),
]

CLASS_SEED = [
    ("AI 应用开发 2603 班", "2026-03-02"),
    ("AI 应用开发 2602 班", "2025-12-08"),
    ("智能体开发 2601 班", "2025-10-13"),
    ("全栈开发 2602 班", "2026-01-05"),
    ("数据分析 2601 班", "2025-11-03"),
    ("Java 后端 2601 班", "2025-09-01"),
]


def main():
    random.seed(20261102)
    conn = pymysql.connect(host=HOST, port=PORT, user=USER, password=PASSWORD, charset="utf8mb4", autocommit=True)
    cur = conn.cursor()
    cur.execute(f"DROP DATABASE IF EXISTS `{DB_NAME}`")
    cur.execute(f"CREATE DATABASE `{DB_NAME}` DEFAULT CHARSET utf8mb4")
    cur.execute(f"USE `{DB_NAME}`")
    for stmt in DDL:
        cur.execute(stmt)

    # 教师
    for name, gender, title, hire in TEACHER_SEED:
        phone = "1" + random.choice("3589") + "".join(random.choice("0123456789") for _ in range(9))
        email = f"{random.choice(['t', 'teacher'])}{random.randint(10, 99)}@example.edu"
        cur.execute(
            "INSERT INTO teacher (teacher_name, gender, phone, email, title, hire_date, is_deleted) VALUES (%s,%s,%s,%s,%s,%s,0)",
            (name, gender, phone, email, title, hire),
        )
    heads = [i for i, t in enumerate(TEACHER_SEED, start=1) if t[2] == "班主任"]
    mains = [i for i, t in enumerate(TEACHER_SEED, start=1) if t[2] == "授课老师"]
    asses = [i for i, t in enumerate(TEACHER_SEED, start=1) if t[2] == "助教"]

    # 班级
    for idx, (cname, start) in enumerate(CLASS_SEED):
        cur.execute(
            "INSERT INTO class (class_name, start_date, head_teacher_id, teacher_id, ass_teacher, is_deleted) VALUES (%s,%s,%s,%s,%s,0)",
            (cname, start, heads[idx % len(heads)], mains[idx % len(mains)], asses[idx % len(asses)]),
        )

    # 学员
    students = []
    used = set()
    for i in range(96):
        name = random.choice(SURNAME) + random.choice(GIVEN)
        while name in used:
            name = random.choice(SURNAME) + random.choice(GIVEN)
        used.add(name)
        class_id = (i % len(CLASS_SEED)) + 1
        start = dt.date(2025, 9, 1) + dt.timedelta(days=random.randint(0, 420))
        end = start + dt.timedelta(days=random.choice([120, 150, 180, 210]))
        student = (
            class_id,
            name,
            random.choice(ORIGINS),
            random.choice(SCHOOLS),
            random.choice(MAJORS),
            start.isoformat(),
            end.isoformat(),
            random.choice(DEGREES),
            random.randint(1, 5),
            random.randint(21, 34),
            random.choice(["男", "男", "女", "女", "女"]),
        )
        cur.execute(
            """INSERT INTO students (class_id, stu_name, stu_origin, stu_school, stu_major,
               start_time, end_time, degree, consultant_id, stu_age, stu_gender, is_deleted)
               VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,0)""",
            student,
        )
        students.append((cur.lastrowid, name, class_id, student[6]))

    # 成绩：每人 3-4 场，特殊样本保证统计报表有内容
    for idx, (sid, name, class_id, end) in enumerate(students):
        rounds = 4 if idx % 3 else 3
        if idx % 17 == 0:  # 全科 80+ 的样本
            base, sigma = 88, 3
        elif idx % 19 == 0:  # 两次不及格的样本
            base, sigma = 52, 6
        else:
            base, sigma = 76, 9
        for seq in range(1, rounds + 1):
            score = max(0, min(100, round(random.gauss(base, sigma), 1)))
            cur.execute("INSERT INTO scores (stu_id, exam_seq, score) VALUES (%s,%s,%s)", (sid, seq, score))

    # 就业：约 72% 已拿 offer
    for idx, (sid, name, class_id, end) in enumerate(students):
        if idx % 100 in (3, 7, 11, 19, 23):
            continue  # 完全没记录的学员
        open_day = dt.date.fromisoformat(end) + dt.timedelta(days=random.randint(3, 20))
        has_offer = idx % 100 > 27
        cname = CLASS_SEED[class_id - 1][0]
        if has_offer:
            offer_day = open_day + dt.timedelta(days=random.choice([5, 7, 8, 11, 14, 18, 21, 26, 32]))
            salary = random.choice([9000, 10000, 11000, 12000, 13000, 14000, 15000, 16000, 18000, 20000, 22000, 25000, 28000, 30000])
            cur.execute(
                """INSERT INTO employments (stu_id, employment_start_time, offer_time, company_name, salary,
                   is_deleted, stu_name, class_name) VALUES (%s,%s,%s,%s,%s,0,%s,%s)""",
                (sid, open_day.isoformat(), offer_day.isoformat(), random.choice(COMPANIES), salary, name, cname),
            )
        else:
            cur.execute(
                """INSERT INTO employments (stu_id, employment_start_time, offer_time, company_name, salary,
                   is_deleted, stu_name, class_name) VALUES (%s,%s,NULL,NULL,NULL,0,%s,%s)""",
                (sid, open_day.isoformat(), name, cname),
            )

    cur.execute("SELECT COUNT(*) FROM students")
    n_stu = cur.fetchone()[0]
    cur.execute("SELECT COUNT(*) FROM scores")
    n_sc = cur.fetchone()[0]
    cur.execute("SELECT COUNT(*) FROM employments WHERE offer_time IS NOT NULL")
    n_emp = cur.fetchone()[0]
    print(f"[OK] 演示库 {DB_NAME} 已生成：学员 {n_stu} / 成绩 {n_sc} / 已就业 {n_emp}")
    print(f"     启动后端： DB_NAME={DB_NAME} python -m uvicorn main:app --port 8000")
    cur.close()
    conn.close()


if __name__ == "__main__":
    main()
