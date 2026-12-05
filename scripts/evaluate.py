"""Offline evaluation: intent accuracy / macro-F1, retrieval Hit@k / MRR, scenario task success and latency.

Usage:  python scripts/evaluate.py [--repeats 5]
Writes docs/evaluation_results.json and prints a Markdown summary.
"""
from __future__ import annotations

import argparse
import json
import platform
import statistics
import sys
import time
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from telehealth_assistant.config import DATA_DIR  # noqa: E402
from telehealth_assistant.evaluation.scenarios import EDGE_SCENARIOS, SCENARIOS, make_manager, run_scenario  # noqa: E402
from telehealth_assistant.knowledge import GuideRetriever  # noqa: E402
from telehealth_assistant.nlu import HybridIntentClassifier  # noqa: E402


def eval_intents() -> dict:
    clf = HybridIntentClassifier.from_file(DATA_DIR / "intents.json")
    data = json.loads((DATA_DIR / "eval" / "intent_test.json").read_text())["examples"]
    tp, fp, fn = Counter(), Counter(), Counter()
    errors = []
    for text, gold in data:
        pred = clf.predict(text).intent
        if pred == gold:
            tp[gold] += 1
        else:
            fp[pred] += 1
            fn[gold] += 1
            errors.append({"text": text, "gold": gold, "pred": pred})
    labels = sorted({g for _, g in data})
    f1s = []
    for lab in labels:
        p = tp[lab] / (tp[lab] + fp[lab]) if tp[lab] + fp[lab] else 0.0
        r = tp[lab] / (tp[lab] + fn[lab]) if tp[lab] + fn[lab] else 0.0
        f1s.append(2 * p * r / (p + r) if p + r else 0.0)
    return {"n": len(data), "accuracy": round(sum(tp.values()) / len(data), 3),
            "macro_f1": round(sum(f1s) / len(f1s), 3), "errors": errors}


def eval_retrieval() -> dict:
    ret = GuideRetriever.from_file(DATA_DIR / "troubleshooting_guide.json")
    data = json.loads((DATA_DIR / "eval" / "retrieval_test.json").read_text())["examples"]
    hit1 = hit3 = 0
    rr = []
    misses = []
    for ex in data:
        ids = [h.entry.id for h in ret.search(ex["query"], ex["device"], top_k=3, prefer_steps=ex["prefer"])]
        rank = ids.index(ex["expected"]) + 1 if ex["expected"] in ids else None
        hit1 += rank == 1
        hit3 += rank is not None
        rr.append(1 / rank if rank else 0.0)
        if rank != 1:
            misses.append({"query": ex["query"], "expected": ex["expected"], "got": ids})
    n = len(data)
    return {"n": n, "hit@1": round(hit1 / n, 3), "hit@3": round(hit3 / n, 3), "mrr": round(sum(rr) / n, 3),
            "misses": misses}


def eval_scenarios(repeats: int) -> dict:
    results, latencies = [], []
    for sc in SCENARIOS + EDGE_SCENARIOS:
        ok_runs = 0
        for _ in range(repeats):
            manager = make_manager()
            state = manager.new_state(sc.id)
            state.pending = "visit_code"
            for text in sc.turns:
                t0 = time.perf_counter()
                manager.handle(state, text)
                latencies.append((time.perf_counter() - t0) * 1000)
            ok_runs += sc.success(state)
        results.append({"id": sc.id, "title": sc.title, "turns": len(sc.turns), "success": ok_runs == repeats})
    latencies.sort()
    core = [r for r in results if r["id"].startswith("UC")]
    return {
        "repeats": repeats,
        "task_success_rate": round(sum(r["success"] for r in core) / len(core), 3),
        "edge_pass_rate": round(sum(r["success"] for r in results if r["id"].startswith("EC")) / len(EDGE_SCENARIOS), 3),
        "avg_turns_core": round(statistics.mean(r["turns"] for r in core), 2),
        "latency_ms": {"n": len(latencies), "p50": round(statistics.median(latencies), 3),
                       "p95": round(latencies[int(0.95 * (len(latencies) - 1))], 3), "max": round(latencies[-1], 3)},
        "scenarios": results,
    }


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--repeats", type=int, default=5)
    args = ap.parse_args()
    out = {
        "environment": {"python": platform.python_version(), "platform": platform.platform(), "processor": platform.processor()},
        "intent": eval_intents(),
        "retrieval": eval_retrieval(),
        "scenarios": eval_scenarios(args.repeats),
    }
    path = ROOT / "docs" / "evaluation_results.json"
    path.write_text(json.dumps(out, indent=2))
    i, r, s = out["intent"], out["retrieval"], out["scenarios"]
    print("| Metric | Value |\n|---|---|")
    print(f"| Intent accuracy (n={i['n']}) | {i['accuracy']} |\n| Intent macro-F1 | {i['macro_f1']} |")
    print(f"| Retrieval Hit@1 (n={r['n']}) | {r['hit@1']} |\n| Retrieval Hit@3 | {r['hit@3']} |\n| Retrieval MRR | {r['mrr']} |")
    print(f"| Task success (5 use cases x {s['repeats']}) | {s['task_success_rate']} |\n| Edge-case pass rate | {s['edge_pass_rate']} |")
    print(f"| Avg user turns per use case | {s['avg_turns_core']} |")
    print(f"| Turn latency p50 / p95 (ms, n={s['latency_ms']['n']}) | {s['latency_ms']['p50']} / {s['latency_ms']['p95']} |")
    if i["errors"]:
        print("\nIntent errors:", json.dumps(i["errors"], indent=1))
    if r["misses"]:
        print("Retrieval misses:", json.dumps(r["misses"], indent=1))
    print(f"\nSaved {path.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
