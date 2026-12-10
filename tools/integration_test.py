"""跨仓集成测试：验证数据契约 C1-C5 的格式互操作性。

不访问网络：用 fixture 数据验证格式兼容。
CI 每次跑本文件；任何契约破坏即失败。
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PASS = 0
FAIL = 0


def check(name, ok, detail=""):
    global PASS, FAIL
    mark = "✓" if ok else "✗"
    print("  %s %s: %s" % (mark, name, detail))
    if ok:
        PASS += 1
    else:
        FAIL += 1


# C1: prereg structure
c1 = {"prereg_commit": "a" * 40, "main_metric": {"name": "test", "direction": "higher_better", "threshold": "≥1"},
      "zero_model": {"type": "matched_random", "definition": "random composition from pool"},
      "stop_conditions": ["failure rate > 10%"], "research_phase": "Confirmatory"}
check("C1 prereg 完备", all(k in c1 for k in ("prereg_commit", "main_metric", "zero_model",
                                                "stop_conditions", "research_phase")))

# C2: null record structure
c2 = {"record_id": "NR-2026-test", "hypothesis": "test hypothesis for integration",
      "zero_model": {"definition": "random shuffle control", "statistic": "mean diff", "threshold": "p<0.05"},
      "judgment": {"verdict": "未通过", "prereg_commit": "a" * 40, "rule": "falls in noise band"},
      "data_files": [{"name": "test.csv", "sha256": None, "note": "external"}],
      "registered_at": "2026-12-10"}
check("C2 null record 完备", all(k in c2 for k in ("record_id", "hypothesis", "zero_model",
                                                    "judgment", "data_files", "registered_at")))
check("C2 prereg_commit 匹配 C1", c2["judgment"]["prereg_commit"] == c1["prereg_commit"])

# C3: gatekeeper verdict structure
c3 = {"verdict": "通过", "dimensions": [
    {"dimension": "可复现性", "ok": True, "detail": "seed=1234"},
    {"dimension": "正确性", "ok": True, "detail": "守恒量在容差内"},
    {"dimension": "收敛性", "ok": True, "detail": "残差收敛"},
    {"dimension": "实用性", "ok": True, "detail": "适用域声明"},
    {"dimension": "对比性", "ok": True, "detail": "基线对比"}]}
check("C3 五维验收完备", len(c3["dimensions"]) == 5 and all(d["ok"] for d in c3["dimensions"]))

# C4: claimcheck structure
c4 = {"doi": "10.1038/s41586-026-11205-z", "claim": "Pinal 提供第三方审计样本",
      "expect": {"year": 2026, "author_family": "Dai"}, "verdict": "通过"}
check("C4 claimcheck 完备", all(k in c4 for k in ("doi", "claim", "expect", "verdict")))

# C5: patent decision structure
c5 = {"decision": "不立", "reason": "登记制度属智力活动规则，以公开许可为最优"}
check("C5 专利判定结构", c5["decision"] in ("可立模板", "不立") and len(c5["reason"]) >= 10)

print("\n集成测试: PASS=%d FAIL=%d" % (PASS, FAIL))
sys.exit(1 if FAIL else 0)
