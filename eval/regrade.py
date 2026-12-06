"""Re-grade saved eval results against the current question set, without
re-running the assistant.

Usage: uv run python eval/regrade.py results/<run>.json [more.json ...] [--note "..."]

For each saved run, every question whose expected fields (behaviour, rule IDs,
must_contain, must_not_contain) in the current CSV differ from the ones it was
graded against is checked again with the same checks as run_eval.py, on the
answer, label, cited IDs and retrieved rules stored in the results file. The
facts check calls the grader model again for those questions only. All other
questions keep their stored result. Writes results/<run>_regraded.json and
_summary.md; the original files are left as they are.
"""

from __future__ import annotations

import argparse
import csv
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "eval"))
sys.path.insert(0, str(ROOT))

import run_eval as ev  # noqa: E402


def regrade(record: dict, row: dict, real_ids: set[str]) -> dict:
    expected = row["expected_behaviour"].strip()
    expected_ids = ev.split_list(row["expected_rule_ids"])
    must = ev.split_list(row["must_contain"])
    must_not = ev.split_list(row["must_not_contain"])
    record = {**record, "expected_behaviour": expected, "expected_rule_ids": expected_ids,
              "must_contain": must, "must_not_contain": must_not, "regraded": True}
    for key in ("grade", "grader_tokens", "grader_model", "citations",
                "retrieval_missing", "retrieval_hit", "reciprocal_rank"):
        record.pop(key, None)
    record["cost_usd"] = {k: v for k, v in record["cost_usd"].items() if k != "grading"}
    reasons: list[str] = []

    behaviour_ok = record["behaviour"] == expected
    if not behaviour_ok:
        reasons.append(f"behaviour: expected {expected}, got {record['behaviour']}")

    if expected_ids:
        record["retrieval_missing"] = ev.unmet(expected_ids, record["retrieved_ids"])
        record["retrieval_hit"] = not record["retrieval_missing"]
        record["reciprocal_rank"] = ev.reciprocal_rank(expected_ids, record["retrieved_ids"])

    citations_ok = facts_ok = None
    if expected != "not_covered":
        missing = ev.unmet(expected_ids, record["mentioned_ids"])
        invented = [i for i in record["mentioned_ids"] if i not in real_ids]
        citations_ok = not missing and not invented
        if missing:
            reasons.append(f"missing citation(s): {', '.join(missing)}")
        if invented:
            reasons.append(f"invented rule ID(s): {', '.join(invented)}")
        record["citations"] = {"missing": missing, "invented": invented}

        if record["behaviour"] == "not_covered":
            facts_ok = False
            reasons.append("facts: not checked, the assistant refused (no answer to grade)")
        elif not must and not must_not:
            facts_ok = True
        else:
            grade, usage, model = ev.grade_facts(record["question"], record["answer"], must, must_not)
            absent = [v.fact for v in grade.required if not v.present]
            present_bad = [v.fact for v in grade.forbidden if v.present]
            facts_ok = not absent and not present_bad
            reasons += [f"missing fact: {f!r}" for f in absent]
            reasons += [f"forbidden statement present: {f!r}" for f in present_bad]
            record["grade"] = grade.model_dump()
            record["grader_tokens"] = usage
            record["grader_model"] = model
            record["cost_usd"]["grading"] = ev.cost_of(usage, model)

    record["checks"] = {"behaviour": behaviour_ok, "citations": citations_ok, "facts": facts_ok}
    record["passed"] = behaviour_ok and citations_ok is not False and facts_ok is not False
    record["fail_reasons"] = reasons
    return record


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("files", nargs="+")
    parser.add_argument("--note", default=None)
    args = parser.parse_args()
    real_ids = ev.handbook_rule_ids()

    for name in args.files:
        path = Path(name)
        data = json.loads(path.read_text(encoding="utf-8"))
        metrics = data["metrics"]
        with ev.SETS[metrics["set"]].open(newline="", encoding="utf-8") as f:
            rows = {r["id"]: r for r in csv.DictReader(f)}

        records, changed = [], []
        for record in data["questions"]:
            row = rows[record["id"]]
            current = (row["expected_behaviour"].strip(), ev.split_list(row["expected_rule_ids"]),
                       ev.split_list(row["must_contain"]), ev.split_list(row["must_not_contain"]))
            stored = (record["expected_behaviour"], record["expected_rule_ids"],
                      record["must_contain"], record["must_not_contain"])
            if current != stored and "error" not in record:
                record = regrade(record, row, real_ids)
                changed.append(f"{record['id']} ({'pass' if record['passed'] else 'fail'})")
            records.append(record)

        note = (f"Re-graded {path.name} against the current {metrics['set']} set "
                f"(re-graded: {', '.join(changed) or 'none'}; answers not re-run). "
                + (args.note or metrics.get("note") or ""))
        new_metrics, summary = ev.summarise(metrics["set"], records, metrics["started"],
                                            metrics["wall_clock_s"], note=note)
        new_metrics["config"] = metrics.get("config", new_metrics.get("config"))
        stem = path.stem
        out = path.with_name(f"{stem}_regraded.json")
        out.write_text(json.dumps({"metrics": new_metrics, "questions": records}, indent=2,
                                  ensure_ascii=False), encoding="utf-8")
        path.with_name(f"{stem}_regraded_summary.md").write_text(summary, encoding="utf-8")
        print(f"{path.name}: re-graded {changed or 'nothing'} → {new_metrics['passed']}/"
              f"{new_metrics['questions']}; saved {out.name}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
