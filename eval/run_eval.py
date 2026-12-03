"""Evaluate the rule-based parser and red-flag check on a small hand-labelled test set.

Standard library only. Run from the project folder:

    python eval/run_eval.py                    # held-out set v3 (the newest; first-run numbers are the headline)
    python eval/run_eval.py --set heldout_v2   # held-out set v2
    python eval/run_eval.py --set heldout      # first held-out set
    python eval/run_eval.py --set dev          # development set
    python eval/run_eval.py --set dev --json   # the same numbers as JSON

The sets are made up (no real patients) and were labelled by hand by the author from what
each line says, not from the app's output. See the Evaluation section of README.md.
"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))

from parser import parse_discharge  # noqa: E402
from redflags import find_red_flags, tr_lower  # noqa: E402

FIELDS = ["name", "dose", "frequency", "duration", "food"]
FOOD_GROUP = {"Tok karnına": "after", "Yemekten sonra": "after", "Yemekle birlikte": "with",
              "Yemekten önce": "before", "Aç karnına": "before"}


def _norm(value):
    return " ".join(tr_lower(value).split()) if value else None


def predicted_fields(med):
    """What the app would show for each field, in the same form as the labels."""
    if med.as_needed:
        freq = "prn"
    elif med.interval_hours:
        freq = f"q{med.interval_hours}h"
    elif med.frequency:
        freq = f"{med.frequency}/day"
    elif med.explicit_times:
        freq = f"{len(med.explicit_times)}/day"
    else:
        freq = None
    return {"name": med.name, "dose": med.dose, "frequency": freq,
            "duration": med.duration_text, "food": FOOD_GROUP.get(med.food)}


def matches(field, expected, predicted):
    e, p = _norm(expected), _norm(predicted)
    if field == "name":
        return p == e or p in e.split()          # "glarjin" for "İnsülin glarjin"
    if field == "dose":
        return p == e or p.startswith(e + ",")    # extra amount written in the line, e.g. "5 mg, 1 tablet"
    return p == e


def judge(field, expected, predicted):
    """correct / missed (left empty although the text says it: shown as unclear, safe)
    / wrong (a different value than the text) / invented (a value the text does not give)."""
    if expected is None:
        return "correct" if predicted is None else "invented"
    if predicted is None:
        return "missed"
    return "correct" if matches(field, expected, predicted) else "wrong"


def outcome_of(result):
    if result.medications:
        return "medication", result.medications[0]
    if result.unreadable_lines:
        return "unreadable", None
    return "other", None


def eval_lines(cases):
    rows, counts = [], {f: {"correct": 0, "missed": 0, "wrong": 0, "invented": 0} for f in FIELDS}
    outcome_ok = hidden = 0
    for c in cases:
        outcome, med = outcome_of(parse_discharge(c["text"]))
        outcome_ok += outcome == c["expected_outcome"]
        row = {"id": c["id"], "category": c["category"], "outcome": outcome,
               "expected_outcome": c["expected_outcome"], "fields": {}}
        if c["expected_outcome"] == "medication":
            pred = predicted_fields(med) if med else {f: None for f in FIELDS}
            hidden += outcome == "other"
            for f in FIELDS:
                verdict = judge(f, c[f], pred[f])
                counts[f][verdict] += 1
                row["fields"][f] = {"expected": c[f], "predicted": pred[f], "verdict": verdict}
        rows.append(row)
    return rows, counts, outcome_ok, hidden


def eval_redflags(cases):
    tp = fn = tn = fp = 0
    rows = []
    for c in cases:
        found = find_red_flags(c["text"])
        flagged = bool(found)
        if c["red_flag"]:
            tp += flagged; fn += not flagged
        else:
            fp += flagged; tn += not flagged
        rows.append({"id": c["id"], "expected": c["red_flag"], "flagged": flagged, "found": found})
    return rows, tp, fn, tn, fp


def pct(a, b):
    return round(100 * a / b, 1) if b else None


SETS = ("heldout_v3", "heldout_v2", "heldout", "dev")


def run(set_name="heldout_v3"):
    folder = HERE / set_name
    lines = json.loads((folder / "lines.json").read_text(encoding="utf-8"))["cases"]
    flags = json.loads((folder / "redflags.json").read_text(encoding="utf-8"))["cases"]
    rows, counts, outcome_ok, hidden = eval_lines(lines)
    med_rows = [r for r in rows if r["expected_outcome"] == "medication"]
    n_med = len(med_rows)
    total = {k: sum(c[k] for c in counts.values()) for k in ("correct", "missed", "wrong", "invented")}
    n_fields = sum(total.values())
    not_stated = sum(1 for r in med_rows for v in r["fields"].values() if v["expected"] is None)
    unsafe_lines = [r["id"] for r in med_rows
                    if any(v["verdict"] in ("wrong", "invented") for v in r["fields"].values())]
    missed_lines = [r["id"] for r in med_rows
                    if any(v["verdict"] == "missed" for v in r["fields"].values())]
    multi = [r for r in rows if r["expected_outcome"] == "unreadable"]
    fl_rows, tp, fn, tn, fp = eval_redflags(flags)
    return {
        "set": set_name,
        "test_set": {"lines": len(lines), "medicine_lines": n_med, "fields": n_fields,
                     "fields_not_stated_in_text": not_stated, "red_flag_sentences": len(flags),
                     "with_red_flag": tp + fn, "without_red_flag": tn + fp},
        "line_outcome_accuracy_pct": pct(outcome_ok, len(lines)),
        "field_accuracy_pct": pct(total["correct"], n_fields),
        "field_accuracy_by_field_pct": {f: pct(c["correct"], sum(c.values())) for f, c in counts.items()},
        "field_verdicts": total,
        "unsafe_medicine_lines_per_100": pct(len(unsafe_lines), n_med),
        "unsafe_medicine_lines": unsafe_lines,
        "medicine_lines_with_a_field_left_unclear_per_100": pct(len(missed_lines), n_med),
        "invented_value_rate_pct": pct(total["invented"], not_stated),
        "unclear_field_detection_recall_pct": pct(not_stated - total["invented"], not_stated),
        "medicine_lines_hidden_as_other_text": hidden,
        "multi_drug_lines_kept_out_of_plan": f"{sum(r['outcome'] == 'unreadable' for r in multi)}/{len(multi)}",
        "red_flag_sensitivity_pct": pct(tp, tp + fn),
        "red_flag_specificity_pct": pct(tn, tn + fp),
        "missed_red_flags_per_100_summaries_with_one": pct(fn, tp + fn),
        "false_alarms_per_100_summaries_without_one": pct(fp, tn + fp),
        "missed_red_flag_cases": [r["id"] for r in fl_rows if r["expected"] and not r["flagged"]],
        "false_alarm_cases": [r["id"] for r in fl_rows if not r["expected"] and r["flagged"]],
        "line_details": rows,
    }


def report(res):
    ts = res["test_set"]
    out = [
        f"Discharge Assistant: evaluation on the made-up, hand-labelled {res['set']} set (not clinical validation)",
        "",
        f"Medicine instructions: {ts['lines']} lines ({ts['medicine_lines']} medicine lines, {ts['fields']} fields)",
        f"  Line handled correctly (plan / not plan / other text): {res['line_outcome_accuracy_pct']}%",
        f"  Field accuracy (name, dose, frequency, duration, food): {res['field_accuracy_pct']}%",
        "    " + ", ".join(f"{k} {v}%" for k, v in res["field_accuracy_by_field_pct"].items()),
        f"  Unsafe errors (wrong or invented value): {res['unsafe_medicine_lines_per_100']} per 100 medicine lines "
        f"({', '.join(res['unsafe_medicine_lines']) or 'none'})",
        f"  Lines with a field left as 'unclear' although the text states it: "
        f"{res['medicine_lines_with_a_field_left_unclear_per_100']} per 100 medicine lines",
        f"  Invented-value rate: {res['invented_value_rate_pct']}% of {ts['fields_not_stated_in_text']} fields "
        "the text does not state",
        f"  Unclear-field detection recall: {res['unclear_field_detection_recall_pct']}%",
        f"  Multi-drug lines kept out of the plan: {res['multi_drug_lines_kept_out_of_plan']}",
        f"  Medicine lines hidden as other text: {res['medicine_lines_hidden_as_other_text']}",
        "",
        f"Red flags: {ts['red_flag_sentences']} sentences ({ts['with_red_flag']} with, {ts['without_red_flag']} without)",
        f"  Sensitivity {res['red_flag_sensitivity_pct']}%, specificity {res['red_flag_specificity_pct']}%",
        f"  Missed red flags: {res['missed_red_flags_per_100_summaries_with_one']} per 100 texts that contain one "
        f"({', '.join(res['missed_red_flag_cases']) or 'none'})",
        f"  False alarms: {res['false_alarms_per_100_summaries_without_one']} per 100 texts without one "
        f"({', '.join(res['false_alarm_cases']) or 'none'})",
        "",
        "Field errors:",
    ]
    for r in res["line_details"]:
        for f, v in r["fields"].items():
            if v["verdict"] != "correct":
                out.append(f"  {r['id']} {f}: expected {v['expected']!r}, app {v['predicted']!r} -> {v['verdict']}")
        if r["outcome"] != r["expected_outcome"]:
            out.append(f"  {r['id']} line: expected {r['expected_outcome']}, app {r['outcome']}")
    return "\n".join(out)


if __name__ == "__main__":
    name = sys.argv[sys.argv.index("--set") + 1] if "--set" in sys.argv else "heldout_v3"
    if name not in SETS:
        sys.exit(f"--set must be one of {SETS}")
    result = run(name)
    if "--json" in sys.argv:
        print(json.dumps({k: v for k, v in result.items() if k != "line_details"}, ensure_ascii=False, indent=1))
    else:
        print(report(result))
