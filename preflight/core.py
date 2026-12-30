"""Checks, troubleshooting lookup and planning arithmetic. Standard library only."""
import csv
import json
import re
from datetime import date, timedelta
from pathlib import Path

DATA = Path(__file__).parent
ORDER = {"block": 0, "fix": 1, "note": 2}
YES = {"yes", "true", "1", "y"}
NO = {"no", "false", "0", "n", ""}
NUMBERS = {"vcpus", "memory_gb", "disks", "largest_disk_gb", "os_disk_gb", "total_gb", "snapshots"}
FLAGS = {"secure_boot", "vtpm", "rdm", "independent_disk", "shared_disk", "encrypted", "passthrough", "tools_running", "ipv6"}
TEXT = {"name", "app", "os", "firmware", "esxi"}
MILESTONES = [  # days before the renewal date
    (300, "Inventory finished, target chosen, renewal terms confirmed in writing"),
    (270, "Hardware or cloud capacity, licences and backup support confirmed"),
    (210, "Target platform built, connected and monitored"),
    (180, "Pilot moved and rolled back once on purpose"),
    (150, "First production wave"),
    (60, "Last production wave"),
    (30, "Exceptions decided: extend, retire or rebuild"),
    (0, "VMware renewal or end-of-support date"),
]


class InputError(ValueError):
    """The input cannot be used. Never treated as a clean result."""


def load(name):
    return json.loads((DATA / name).read_text(encoding="utf-8"))


def read_inventory(path):
    try:
        with open(path, newline="", encoding="utf-8-sig") as handle:
            rows = list(csv.DictReader(handle))
    except (OSError, UnicodeDecodeError, csv.Error) as error:
        raise InputError(f"cannot read {path}: {error}") from error
    if not rows:
        raise InputError("the inventory has no virtual machines")
    missing = (NUMBERS | FLAGS | TEXT) - set(rows[0])
    if missing:
        raise InputError("missing columns: " + ", ".join(sorted(missing)))
    result, seen = [], set()
    for number, row in enumerate(rows, 2):
        if None in row or None in row.values():
            raise InputError(f"line {number}: wrong number of columns")
        vm = {key: value.strip() for key, value in row.items()}
        if not vm["name"]:
            raise InputError(f"line {number}: a VM has no name")
        if vm["name"].lower() in seen:
            raise InputError(f"line {number}: {vm['name']} is listed twice")
        seen.add(vm["name"].lower())
        for key in NUMBERS:
            try:
                vm[key] = float(vm[key])
            except ValueError:
                raise InputError(f"line {number}: {key} must be a number") from None
            if not 0 <= vm[key] < float("inf"):
                raise InputError(f"line {number}: {key} is out of range")
        for key in FLAGS:
            if vm[key].lower() not in YES | NO:
                raise InputError(f"line {number}: {key} must be yes or no")
            vm[key] = vm[key].lower() in YES
        for key in ("os", "firmware", "esxi"):
            if not vm[key]:
                raise InputError(f"line {number}: {key} is empty")
        result.append(vm)
    return result


def _matches(rule, vm):
    value, wanted = vm[rule["field"]], rule["value"]
    if rule["op"] == "is":
        return value == wanted
    if rule["op"] == "over":
        return value > wanted
    if rule["op"] == "like":
        return re.search(wanted, value, re.IGNORECASE) is not None
    if rule["op"] == "unlike":
        return re.search(wanted, value, re.IGNORECASE) is None
    raise InputError(f"unknown rule operator {rule['op']}")


def check(vms, rules=None):
    """Return findings, most serious first."""
    found = []
    for vm in vms:
        for rule in rules or load("rules.json"):
            if all(_matches(part, vm) for part in rule["when"]):
                found.append({"vm": vm["name"], "app": vm["app"], **{k: rule[k] for k in ("id", "level", "why", "fix")}})
    return sorted(found, key=lambda f: (ORDER[f["level"]], f["vm"], f["id"]))


def _words(text):
    return set(re.findall(r"[a-z0-9]{3,}", text.lower()))


def explain(text, issues=None, limit=3):
    """Find known issues for an error code or a description of what you see."""
    query, scored = text.lower(), []
    words = _words(text)
    for issue in issues or load("issues.json"):
        score = sum(20 for code in issue["match"] if re.search(r"(?<!\w)" + re.escape(code.lower()) + r"(?!\w)", query))
        score += 2 * len(words & _words(issue["symptom"])) + len(words & _words(issue["cause"]))
        if score >= 5:
            scored.append((score, issue))
    scored.sort(key=lambda pair: (-pair[0], pair[1]["id"]))
    return [issue for _, issue in scored[:limit]]


def timeline(renewal, today):
    """Work back from the renewal date. Late steps are marked, not hidden."""
    return [{"date": (renewal - timedelta(days=days)).isoformat(), "step": step, "late": renewal - timedelta(days=days) < today}
            for days, step in MILESTONES]


def transfer(total_gb, mbps, daily_change_gb, share=0.7):
    """Days to copy the data, and whether the link can keep up with changes."""
    if total_gb <= 0 or mbps <= 0 or daily_change_gb < 0 or not 0 < share <= 1:
        raise InputError("sizes and speed must be above zero, and share between 0 and 1")
    per_day = mbps * share * 86400 / 8 / 1000
    spare = per_day - daily_change_gb
    return {"gb_per_day": per_day, "keeps_up": spare > 0, "days": total_gb / spare if spare > 0 else None}


def parse_date(text):
    try:
        return date.fromisoformat(text)
    except ValueError:
        raise InputError(f"{text} is not a date in the form 2027-10-11") from None
