"""覆盖全模块 RESTful API、认证、业务规则、边界与统计报表的集成测试。"""

from __future__ import annotations

from fastapi.testclient import TestClient


def _seed_core(client: TestClient, headers: dict[str, str]) -> dict[str, int]:
    """创建 3 类教师 + 1 个班级 + 2 名学生，返回主键字典。"""
    t1 = client.post(
        "/teachers",
        headers=headers,
        json={
            "teacher_name": "张班主任",
            "gender": "女",
            "phone": "13800000001",
            "email": "head@example.edu",
            "title": "班主任",
            "hire_date": "2023-03-01",
        },
    ).json()["data"]["id"]

    t2 = client.post(
        "/teachers",
        headers=headers,
        json={
            "teacher_name": "李讲师",
            "gender": "男",
            "phone": "13800000002",
            "email": "lecturer@example.edu",
            "title": "授课老师",
            "hire_date": "2022-09-01",
        },
    ).json()["data"]["id"]

    t3 = client.post(
        "/teachers",
        headers=headers,
        json={
            "teacher_name": "王助教",
            "gender": "男",
            "phone": "13800000003",
            "title": "助教",
            "hire_date": "2024-01-15",
        },
    ).json()["data"]["id"]

    cls_id = client.post(
        "/classes",
        headers=headers,
        json={
            "class_name": "AI开发01班",
            "start_date": "2026-03-01",
            "head_teacher_id": t1,
            "teacher_id": t2,
            "ass_teacher": t3,
        },
    ).json()["data"]["id"]

    s1 = client.post(
        "/students",
        headers=headers,
        json={
            "class_id": cls_id,
            "stu_name": "陈明",
            "stu_origin": "广东深圳",
            "stu_school": "深圳大学",
            "stu_major": "计算机科学",
            "start_time": "2026-03-01",
            "end_time": "2026-09-01",
            "degree": "本科",
            "consultant_id": 1,
            "stu_age": 31,
            "stu_gender": "男",
        },
    ).json()["data"]["stu_id"]

    s2 = client.post(
        "/students",
        headers=headers,
        json={
            "class_id": cls_id,
            "stu_name": "林雪",
            "stu_origin": "浙江杭州",
            "stu_school": "杭州电子科技大学",
            "stu_major": "软件工程",
            "start_time": "2026-03-01",
            "end_time": "2026-09-01",
            "degree": "硕士",
            "consultant_id": 2,
            "stu_age": 24,
            "stu_gender": "女",
        },
    ).json()["data"]["stu_id"]

    return {"t1": t1, "t2": t2, "t3": t3, "cls_id": cls_id, "s1": s1, "s2": s2}


def test_health_and_auth_guard(client: TestClient, auth_headers: dict[str, str]):
    # 健康检查无需登录
    h = client.get("/health")
    assert h.status_code == 200
    assert h.json()["code"] == 200

    # 未携带令牌访问受保护接口 -> 401
    r_unauth = client.get("/students")
    assert r_unauth.status_code == 401
    assert r_unauth.json()["code"] == 401

    # 错误密码 -> 401
    r_bad = client.post("/auth/login", json={"username": "root", "password": "wrong"})
    assert r_bad.status_code == 401

    # 正确令牌访问 /auth/me
    me = client.get("/auth/me", headers=auth_headers)
    assert me.status_code == 200
    assert me.json()["data"]["username"] == "root"


def test_teacher_and_class_constraints(client: TestClient, auth_headers: dict[str, str]):
    ids = _seed_core(client, auth_headers)

    # 职称不匹配建班 -> 422
    bad_cls = client.post(
        "/classes",
        headers=auth_headers,
        json={
            "class_name": "错误师资班",
            "start_date": "2026-04-01",
            "head_teacher_id": ids["t2"],  # 授课老师不能当班主任
            "teacher_id": ids["t2"],
            "ass_teacher": ids["t3"],
        },
    )
    assert bad_cls.status_code == 422

    # 非法日期 -> 422
    bad_date = client.post(
        "/classes",
        headers=auth_headers,
        json={
            "class_name": "非法日期班",
            "start_date": "2026-99-99",
            "head_teacher_id": ids["t1"],
            "teacher_id": ids["t2"],
            "ass_teacher": ids["t3"],
        },
    )
    assert bad_date.status_code == 422

    # 已被班级引用的教师不能删除，也不能改为冲突职称 -> 409
    del_t = client.delete(f"/teachers/{ids['t1']}", headers=auth_headers)
    assert del_t.status_code == 409

    chg_title = client.put(
        f"/teachers/{ids['t1']}",
        headers=auth_headers,
        json={"title": "助教"},
    )
    assert chg_title.status_code == 409

    # 班级下还有在读学生不能删除 -> 409
    del_cls = client.delete(f"/classes/{ids['cls_id']}", headers=auth_headers)
    assert del_cls.status_code == 409

    # 班级列表自带师资姓名与男女人数
    cls_list = client.get("/classes", headers=auth_headers).json()["data"]["items"]
    assert len(cls_list) == 1
    assert cls_list[0]["head_teacher_name"] == "张班主任"
    assert cls_list[0]["student_count"] == 2
    assert cls_list[0]["man_num"] == 1
    assert cls_list[0]["women_num"] == 1


def test_student_crud_and_fuzzy_search(client: TestClient, auth_headers: dict[str, str]):
    ids = _seed_core(client, auth_headers)

    # 姓名支持模糊搜索
    res = client.get("/students", params={"stu_name": "明"}, headers=auth_headers)
    assert res.status_code == 200
    data = res.json()["data"]
    assert data["total"] == 1
    assert data["items"][0]["stu_name"] == "陈明"
    assert data["items"][0]["class_name"] == "AI开发01班"

    # 年龄区间反向 -> 422
    bad_age = client.get("/students", params={"min_age": 35, "max_age": 20}, headers=auth_headers)
    assert bad_age.status_code == 422

    # 软删除后列表不可见
    del_resp = client.delete(f"/students/{ids['s2']}", headers=auth_headers)
    assert del_resp.status_code == 200
    after = client.get("/students", headers=auth_headers).json()["data"]
    assert after["total"] == 1


def test_scores_crud_and_conflict(client: TestClient, auth_headers: dict[str, str]):
    ids = _seed_core(client, auth_headers)

    # 录入成绩
    r1 = client.post(
        "/scores",
        headers=headers if False else auth_headers,
        json={"stu_id": ids["s1"], "exam_seq": 1, "score": 88.56},
    )
    assert r1.status_code == 201
    score_id = r1.json()["data"]["id"]
    assert r1.json()["data"]["score"] == 88.6

    # 同一学生同一序次重复录入 -> 409
    r_dup = client.post(
        "/scores",
        headers=auth_headers,
        json={"stu_id": ids["s1"], "exam_seq": 1, "score": 90},
    )
    assert r_dup.status_code == 409

    # 更新成绩
    r_upd = client.put(f"/scores/{score_id}", headers=auth_headers, json={"score": 95.0})
    assert r_upd.status_code == 200
    assert r_upd.json()["data"]["score"] == 95.0

    # 删除成绩
    r_del = client.delete(f"/scores/{score_id}", headers=auth_headers)
    assert r_del.status_code == 200


def test_employment_rules_and_soft_delete_reactivation(
    client: TestClient, auth_headers: dict[str, str]
):
    ids = _seed_core(client, auth_headers)

    # 规则校验：offer 早于开放时间 -> 422
    bad = client.post(
        "/employments",
        headers=auth_headers,
        json={
            "stu_id": ids["s1"],
            "employment_start_time": "2026-09-10",
            "offer_time": "2026-09-01",
            "company_name": "腾讯",
            "salary": 18000,
        },
    )
    assert bad.status_code == 422

    # 正常创建
    created = client.post(
        "/employments",
        headers=auth_headers,
        json={
            "stu_id": ids["s1"],
            "employment_start_time": "2026-09-01",
            "offer_time": "2026-09-15",
            "company_name": "腾讯科技",
            "salary": 22000,
        },
    )
    assert created.status_code == 201
    assert created.json()["data"]["duration_days"] == 14

    # 重复创建 -> 409
    dup = client.post(
        "/employments",
        headers=auth_headers,
        json={
            "stu_id": ids["s1"],
            "employment_start_time": "2026-09-01",
            "offer_time": "2026-09-15",
            "company_name": "字节跳动",
            "salary": 25000,
        },
    )
    assert dup.status_code == 409

    # 软删除后，再次为该学生创建就业记录应成功复用，而非 UNIQUE 冲突崩溃！
    assert client.delete(f"/employments/{ids['s1']}", headers=auth_headers).status_code == 200
    recreated = client.post(
        "/employments",
        headers=auth_headers,
        json={
            "stu_id": ids["s1"],
            "employment_start_time": "2026-09-05",
            "offer_time": "2026-09-20",
            "company_name": "华为技术",
            "salary": 24000,
        },
    )
    assert recreated.status_code == 201
    assert recreated.json()["data"]["company_name"] == "华为技术"
    assert recreated.json()["data"]["duration_days"] == 15

    # 按班级查询（包含未就业的 s2）
    by_cls = client.get(
        "/employments/by-class",
        params={"class_id": ids["cls_id"]},
        headers=auth_headers,
    ).json()["data"]
    assert by_cls["total"] == 2
    assert by_cls["employed_count"] == 1
    assert by_cls["unemployed_count"] == 1


def test_all_statistics_endpoints(client: TestClient, auth_headers: dict[str, str]):
    ids = _seed_core(client, auth_headers)

    # s1 全科 80+，s2 两次不及格
    client.post("/scores", headers=auth_headers, json={"stu_id": ids["s1"], "exam_seq": 1, "score": 88})
    client.post("/scores", headers=auth_headers, json={"stu_id": ids["s1"], "exam_seq": 2, "score": 92})
    client.post("/scores", headers=auth_headers, json={"stu_id": ids["s2"], "exam_seq": 1, "score": 45})
    client.post("/scores", headers=auth_headers, json={"stu_id": ids["s2"], "exam_seq": 2, "score": 52})

    # s1 已就业，s2 待就业（所有就业字段空）
    client.post(
        "/employments",
        headers=auth_headers,
        json={
            "stu_id": ids["s1"],
            "employment_start_time": "2026-09-01",
            "offer_time": "2026-09-11",
            "company_name": "阿里巴巴",
            "salary": 26000,
        },
    )
    client.post(
        "/employments",
        headers=auth_headers,
        json={
            "stu_id": ids["s2"],
            "employment_start_time": None,
            "offer_time": None,
            "company_name": None,
            "salary": None,
        },
    )

    # 总览 KPI
    ov = client.get("/statistics/overview", headers=auth_headers)
    assert ov.status_code == 200
    ov_data = ov.json()["data"]
    assert ov_data["student_count"] == 2
    assert ov_data["class_count"] == 1
    assert ov_data["teacher_count"] == 3
    assert ov_data["employed_count"] == 1
    assert ov_data["employment_rate"] == 50.0
    assert ov_data["fastest_days"] == 10

    # 8 张报表逐一验证
    r1 = client.get("/statistics/students/over-30", headers=auth_headers).json()["data"]
    assert r1["total"] == 1 and r1["items"][0]["stu_name"] == "陈明"

    r2 = client.get("/statistics/classes/headcount", headers=auth_headers).json()["data"]
    assert r2["total"] == 1 and r2["items"][0]["total"] == 2

    r3 = client.get("/statistics/scores/above-80", headers=auth_headers).json()["data"]
    assert r3["total"] == 1 and r3["items"][0]["stu_name"] == "陈明"
    assert len(r3["items"][0]["scores"]) == 2

    r4 = client.get("/statistics/scores/repeated-fails", headers=auth_headers).json()["data"]
    assert r4["total"] == 2
    assert all(item["stu_name"] == "林雪" and item["score_id"] > 0 for item in r4["items"])

    r5 = client.get("/statistics/scores/class-avg", headers=auth_headers).json()["data"]
    assert r5["total"] == 2

    r6 = client.get("/statistics/employments/top-salary", headers=auth_headers).json()["data"]
    assert r6["total"] == 1 and r6["items"][0]["salary"] == 26000.0

    r7 = client.get("/statistics/employments/duration", headers=auth_headers).json()["data"]
    assert r7["total"] == 1 and r7["items"][0]["duration_time"] == 10

    r8 = client.get("/statistics/employments/class-duration-avg", headers=auth_headers).json()["data"]
    assert r8["total"] == 1 and r8["items"][0]["duration_time_avg"] == 10.0
