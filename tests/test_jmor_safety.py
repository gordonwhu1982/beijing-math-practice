# -*- coding: utf-8 -*-
"""初中道法数据安全回归（数据层版本）。

上游作者侧的 jmor_* 建库脚本按本仓规则不入库，因此这里只核对已发布数据本身：
每点 4 题、题号唯一、verify 与正确选项一致、目录状态与课标置信度合法、九年级仍只建九上。
"""
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def _data(name):
    with open(os.path.join(ROOT, "data", name), encoding="utf-8") as f:
        return json.load(f)


def test_real_junior_points_shape():
    topics = [t for t in _data("topics.json") if str(t.get("id", "")).startswith("cnd_j")]
    assert topics, "没有真实初中道法点"
    questions = [q for q in _data("questions.json") if str(q.get("topicId", "")).startswith("cnd_j")]
    ids = [q["id"] for q in questions]
    assert len(ids) == len(set(ids)), "题号重复"
    by_topic = {}
    for q in questions:
        by_topic.setdefault(q["topicId"], []).append(q)
    for topic in topics:
        group = by_topic.get(topic["id"], [])
        assert len(group) == 4, (topic["id"], len(group))
        chapter = topic.get("chapter") or ""
        if chapter.endswith(" 待核"):
            assert topic.get("catalog_status") == "pending", topic["id"]
        else:
            assert topic.get("catalog_status") == "official_toc", topic["id"]
        assert topic["standards"][0]["confidence"] == "inferred", topic["id"]
        numbers = []
        for q in group:
            tail = q["id"].split("_q", 1)[1]
            assert tail.isdigit(), q["id"]
            numbers.append(int(tail))
            chosen = next(c["text"] for c in q["choices"] if c["key"] == q["answer"])
            assert json.loads(q["verify"]) == chosen, q["id"]
        assert len(set(numbers)) == 4, topic["id"]


def test_grade9_only_first_volume_and_official_lessons():
    rows = [
        t for t in _data("topics.json")
        if str(t.get("id", "")).startswith("cnd_j") and t.get("grade") == 9
    ]
    assert rows, "没有九年级道法点"
    assert all(t.get("semester") == "上" for t in rows)
    lessons = {t.get("lesson") for t in rows}
    expected = {
        "百年大党风华正茂", "坚持以人民为中心", "党是领导一切的", "新的历史方位", "新时代的思想旗帜",
        "中国腾飞谱新篇", "擘画宏伟蓝图", "实现高质量发展", "凝聚团结伟力", "实现伟大梦想",
    }
    assert lessons == expected, sorted(lessons ^ expected)
    assert all(t.get("catalog_status") == "official_toc" for t in rows)


def test_grade4_standards_not_verbatim():
    items = [it for it in _data("cn-curriculum-standards.json").get("items", []) if str(it.get("id", "")).startswith("cds-2022:4.")]
    assert items, "没有第四学段课标"
    assert all(it.get("verbatim") is False for it in items)


if __name__ == "__main__":
    test_real_junior_points_shape()
    test_grade9_only_first_volume_and_official_lessons()
    test_grade4_standards_not_verbatim()
    print("test_jmor_safety ok")
