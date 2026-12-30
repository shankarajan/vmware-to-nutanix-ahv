import json
import re
from datetime import date
from pathlib import Path

import pytest

from preflight import core
from preflight.__main__ import main

ROOT = Path(__file__).parent.parent
EXAMPLE = ROOT / "examples" / "inventory.csv"
CLEAN = ROOT / "examples" / "clean.csv"


def edit(tmp_path, column, value):
    lines = CLEAN.read_text().splitlines()
    index = lines[0].split(",").index(column)
    cells = lines[1].split(",")
    cells[index] = value
    path = tmp_path / "x.csv"
    path.write_text("\n".join([lines[0], ",".join(cells)]))
    return path


def test_example_has_findings_and_clean_does_not(capsys):
    assert main(["check", str(EXAMPLE)]) == 1
    assert main(["check", str(CLEAN)]) == 0
    assert "0 cannot move" in capsys.readouterr().out


def test_every_rule_fires_on_the_example():
    fired = {f["id"] for f in core.check(core.read_inventory(EXAMPLE))}
    assert fired == {r["id"] for r in core.load("rules.json")}


def test_most_serious_first():
    levels = [core.ORDER[f["level"]] for f in core.check(core.read_inventory(EXAMPLE))]
    assert levels == sorted(levels)


@pytest.mark.parametrize("column,value", [("memory_gb", "lots"), ("disks", "-1"), ("total_gb", "nan"), ("rdm", "maybe"), ("name", ""), ("os", "")])
def test_bad_values_are_rejected(tmp_path, column, value):
    with pytest.raises(core.InputError):
        core.read_inventory(edit(tmp_path, column, value))


def test_missing_column_duplicate_and_empty(tmp_path):
    lines = CLEAN.read_text().splitlines()
    path = tmp_path / "x.csv"
    path.write_text(lines[0].replace("rdm", "other") + "\n" + lines[1])
    assert main(["check", str(path)]) == 2
    path.write_text("\n".join([lines[0], lines[1], lines[1]]))
    assert main(["check", str(path)]) == 2
    path.write_text(lines[0])
    assert main(["check", str(path)]) == 2
    path.write_text(lines[0] + "\n" + lines[1] + ",extra")
    assert main(["check", str(path)]) == 2
    assert main(["check", str(tmp_path / "none.csv")]) == 2


def test_json_output(capsys):
    main(["check", str(EXAMPLE), "--json"])
    assert {"vm", "level", "why", "fix", "id", "app"} == set(json.loads(capsys.readouterr().out)[0])


def test_each_issue_is_found_by_its_codes_and_its_own_symptom():
    issues = core.load("issues.json")
    for issue in issues:
        for text in issue["match"] + [issue["symptom"]]:
            assert issue["id"] in [i["id"] for i in core.explain(text)], (issue["id"], text)


def test_unknown_symptom_says_so(capsys):
    assert main(["explain", "purple", "elephant"]) == 1
    assert "No match" in capsys.readouterr().out


def test_data_is_complete():
    rules, issues = core.load("rules.json"), core.load("issues.json")
    for group in (rules, issues):
        ids = [x["id"] for x in group]
        assert len(ids) == len(set(ids))
    for r in rules:
        assert r["level"] in core.ORDER and r["why"] and r["fix"]
    for i in issues:
        assert all(i[k] for k in ("symptom", "cause", "check", "fix", "source"))


def test_every_issue_is_in_the_guide():
    guide = (ROOT / "docs" / "troubleshooting.md").read_text()
    for issue in core.load("issues.json"):
        assert re.search(rf"\b{issue['id']}\b", guide)


def test_timeline_marks_late_steps():
    steps = core.timeline(date(2027, 10, 11), date(2026, 12, 30))
    assert steps[-1]["date"] == "2027-10-11"
    assert [s["late"] for s in steps][:2] == [True, False]
    assert main(["timeline", "2027-10-11"], today=date(2026, 12, 1)) == 0
    assert main(["timeline", "2027-10-11"], today=date(2027, 6, 1)) == 1
    assert main(["timeline", "soon"]) == 2


def test_transfer():
    r = core.transfer(75600, 1000, 0)
    assert round(r["gb_per_day"]) == 7560 and round(r["days"]) == 10
    assert not core.transfer(1000, 10, 500)["keeps_up"]
    assert main(["transfer", "--gb", "0", "--mbps", "1", "--daily-change-gb", "0"]) == 2
    assert main(["transfer", "--gb", "10", "--mbps", "10", "--daily-change-gb", "500"]) == 1
