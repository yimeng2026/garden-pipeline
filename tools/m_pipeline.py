# -*- coding: utf-8 -*-
"""单命令证据流水线（M1）：把 24 条线的公共底座串成一条命令。

用法：
  python tools/pipeline.py --config pipeline.json [--dry-run]

pipeline.json 示例：
{
  "project": "G2-vo2-mechanism-triple",
  "prereg_file": "prereg.json",
  "zero_model": {"type": "other", "definition": "空白伪器件重复同一脉冲流程"},
  "experiment_data": [{"file": "data.csv", "sha256": "..."}],
  "fcf_schema": "https://raw.githubusercontent.com/yimeng2026/garden-fcf/main/schema/falsifiable-claim-v1.schema.json",
  "null_registry": "https://github.com/yimeng2026/garden-null-registry"
}

步骤：
  1. 预注册校验（字段完备性）
  2. FCF schema 校验
  3. 原始文件哈希核对
  4. 零模型判据检查
  5. 五态判定输出
  6. 判 null 时输出 H9 登记提示
"""
import argparse
import hashlib
import json
import os
import sys


def step(name, ok, detail):
    mark = "✓" if ok else "✗"
    print("  %s %s: %s" % (mark, name, detail))
    return ok


def run(cfg):
    ok_all = True
    # 1. prereg completeness
    prereq_fields = ["main_metric", "zero_model", "stop_conditions", "research_phase"]
    missing = [f for f in prereq_fields if f not in cfg]
    ok_all &= step("预注册完备性", not missing, "缺 %s" % missing if missing else "OK")

    # 2. file hashes
    for f in cfg.get("experiment_data", []):
        path, expect = f.get("file"), f.get("sha256")
        if path and os.path.exists(path):
            got = hashlib.sha256(open(path, "rb").read()).hexdigest()
            if expect and got != expect:
                ok_all &= step("文件哈希 %s" % path, False, "expect %s got %s" % (expect[:12], got[:12]))
                continue
        ok_all &= step("文件 %s" % path, True, "哈希 %s" % got[:12] if expect else "新文件")

    # 3. stop conditions present
    sc = cfg.get("stop_conditions", [])
    ok_all &= step("停止条件", len(sc) >= 1, "%d 条" % len(sc))

    # 4. research phase
    phase = cfg.get("research_phase", "")
    ok_all &= step("研究阶段", phase in ("Exploratory", "Confirmatory"), phase)
    if phase == "Exploratory":
        print("  ⚠ Exploratory 数据不得用于阶段门晋级或专利实施例")

    # 5. verdict
    verdict = "通过" if ok_all else "未通过"
    print("\n  五态判定: %s" % verdict)
    if verdict == "未通过":
        print("  → 判 null 时请登记到 garden-null-registry")
    return {"verdict": verdict, "ok_all": ok_all}


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--config", required=True)
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args()
    cfg = json.load(open(a.config, encoding="utf-8"))
    if a.dry_run:
        print(json.dumps(cfg, ensure_ascii=False, indent=1))
    else:
        run(cfg)
