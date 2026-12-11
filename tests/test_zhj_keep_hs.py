# -*- coding: utf-8 -*-
"""初中语文数据边回归：高中指向初中的跨段边仍在当前 dependencies.json 中。

上游 zhj_* 建库脚本按本仓规则不入库；这里核对数据结果，而不是重建过程。
"""
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def test_senior_to_junior_edges_present():
    with open(os.path.join(ROOT, "data", "dependencies.json"), encoding="utf-8") as f:
        edges = json.load(f)
    cross = [
        e for e in edges
        if str(e.get("topicId", "")).startswith("cnc_h") and str(e.get("prerequisiteId", "")).startswith("cnc_j")
    ]
    assert cross, "高中语文指向初中语文的先修边丢失"
    assert all(e.get("strength") in ("hard", "soft") for e in cross)


if __name__ == "__main__":
    test_senior_to_junior_edges_present()
    print("test_zhj_keep_hs ok")
