"""Runs the evaluation (eval/run_eval.py) on both sets and checks it reproduces the numbers in
eval/<set>/baseline.json, which are the numbers quoted in README.md. If the parser changes, rerun
`python eval/run_eval.py --set <set> --json > eval/<set>/baseline.json` and update the README."""
import json
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "eval"))

import run_eval  # noqa: E402


@pytest.mark.parametrize("set_name", run_eval.SETS)
def test_eval_matches_baseline(set_name):
    result = run_eval.run(set_name)
    baseline = json.loads((ROOT / "eval" / set_name / "baseline.json").read_text(encoding="utf-8"))
    for key, value in baseline.items():
        assert result[key] == value, key


# The sets the rules were developed on have no invented values. The frozen held-out set v2 does
# (3 lines, see README): that is reported, not hidden, and checked by the baseline test above.
@pytest.mark.parametrize("set_name", ["dev", "heldout"])
def test_no_invented_values(set_name):
    result = run_eval.run(set_name)
    assert result["invented_value_rate_pct"] == 0.0
    assert result["medicine_lines_hidden_as_other_text"] == 0


def test_report_prints():
    assert "not clinical validation" in run_eval.report(run_eval.run())
