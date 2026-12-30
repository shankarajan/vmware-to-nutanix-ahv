"""Command line. Exit codes: 0 clean, 1 something to act on, 2 unusable input."""
import argparse
import json
import sys
from datetime import date

from . import core


def main(argv=None, today=None):
    parser = argparse.ArgumentParser(prog="preflight", description="Plan and troubleshoot a move away from VMware.")
    sub = parser.add_subparsers(dest="command", required=True)
    one = sub.add_parser("check", help="check an inventory against the target's limits")
    one.add_argument("inventory")
    one.add_argument("--json", action="store_true")
    two = sub.add_parser("explain", help="look up an error code or a symptom")
    two.add_argument("text", nargs="+")
    three = sub.add_parser("timeline", help="work back from your renewal date")
    three.add_argument("renewal", help="for example 2027-10-11")
    four = sub.add_parser("transfer", help="estimate the first copy")
    four.add_argument("--gb", type=float, required=True)
    four.add_argument("--mbps", type=float, required=True, help="link speed in megabits per second")
    four.add_argument("--daily-change-gb", type=float, required=True)
    four.add_argument("--share", type=float, default=0.7, help="part of the link you may use")
    args = parser.parse_args(argv)
    try:
        return globals()["_" + args.command](args, today or date.today())
    except core.InputError as error:
        print(f"error: {error}", file=sys.stderr)
        return 2


def _check(args, today):
    vms = core.read_inventory(args.inventory)
    found = core.check(vms)
    if args.json:
        print(json.dumps(found, indent=2))
    else:
        for f in found:
            print(f"{f['level'].upper():5} {f['vm']}: {f['why']}\n      {f['fix']}  [{f['id']}]")
        held = {f["vm"] for f in found if f["level"] == "block"}
        work = {f["vm"] for f in found if f["level"] == "fix"} - held
        print(f"\n{len(vms)} VMs: {len(held)} cannot move as they are, {len(work)} need a fix first, {len(vms) - len(held) - len(work)} have no blocker found")
    return 1 if any(f["level"] != "note" for f in found) else 0


def _explain(args, today):
    issues = core.explain(" ".join(args.text))
    if not issues:
        print("No match. Try the exact error code, or see docs/troubleshooting.md for the full list.")
        return 1
    for i in issues:
        print(f"{i['id']}  {i['symptom']}\n  Cause: {i['cause']}\n  Check: {i['check']}\n  Fix:   {i['fix']}\n  Source: {i['source']}\n")
    return 0


def _timeline(args, today):
    steps = core.timeline(core.parse_date(args.renewal), today)
    for s in steps:
        print(f"{s['date']}  {'LATE ' if s['late'] else '     '}{s['step']}")
    late = sum(s["late"] for s in steps)
    if late:
        print(f"\n{late} step(s) are already past. Cut scope, add people, or arrange cover for the gap now.")
    return 1 if late else 0


def _transfer(args, today):
    r = core.transfer(args.gb, args.mbps, args.daily_change_gb, args.share)
    print(f"Usable: about {r['gb_per_day']:,.0f} GB a day")
    if not r["keeps_up"]:
        print("The link cannot keep up with daily change. Use a faster link, smaller waves or an offline copy.")
        return 1
    print(f"First copy: about {r['days']:.1f} days, while changes keep arriving")
    return 0


if __name__ == "__main__":
    sys.exit(main())
