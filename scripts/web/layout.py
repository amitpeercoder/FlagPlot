#!/usr/bin/env python3
"""Names the browser build's engine and lays the site out (decision 0229, stage
7, rulings 34, 43 and 49).

The site keeps one folder to an engine, `e/<engine>/`, and at its top a page
that opens the newest and `builds.json`, the list of the engines kept. Two
things are done here, with no network and no clock: the names are worked out
from files, and the new layout is worked out from the list on the site, the
build just made, its commit's date and the days.

    layout.py info SITE --commit SHA --date UTC_DATE
        Writes SITE/build.json: the engine's name (ruling 34: the SHA-256 of
        the SHA-256 lines of module/sim_web_bg.wasm, module/sim_web.js and
        pack.json, in that order, one to a line; the first sixteen digits name
        the folder), the commit and its date. `web/check.mjs` works the name out
        again from the shipped files.

    layout.py plan SITE STAGE --list FILE|--no-list [--days N] [--plan FILE]
        Reads the list that is on the site (--list), or says the host answered
        that there is none (--no-list), and writes into the folder STAGE what
        the top of the site is to be: index.html (the page that opens the
        newest), builds.json (the new list), and e/<name>/index.html, a page
        that goes to the top, for each folder that has gone. It writes to FILE
        what the deploy needs: the folder to put the build in, the names kept
        and the names that go. It changes nothing else.

Exit codes: 0 done; 2 the list could not be read or is not a list (nothing is
written); 3 the commit is not later than the page in the newest folder, so an
older build is never put over a newer one (nothing is written).

A folder that goes is not named by this script's output alone: what is removed
from the server is everything under e/ that the new list does not hold, which
the deploy does by copying STAGE over the top with --delete (see
`scripts/web/publish.sh`).
"""

import argparse
import datetime
import hashlib
import json
import os
import re
import shutil
import sys

NAME_DIGITS = 16
DAYS = 7  # the designer's answer to question 8 of the record (Nov 29, 2026)
ENGINE_FILES = ["module/sim_web_bg.wasm", "module/sim_web.js", "pack.json"]
HERE = os.path.dirname(os.path.abspath(__file__))
TOP_PAGE = os.path.join(HERE, "top.html")

# The page left where a folder was removed: a window or a bookmark at that
# address goes to the top. `../../` is the top of the site from e/<name>/.
STUB = (
    '<!doctype html>\n<meta charset="utf-8">\n<title>Flag Plot</title>\n'
    '<meta http-equiv="refresh" content="0;url=../../">\n'
    '<script>location.replace("../../" + location.search + location.hash);</script>\n'
    '<p><a href="../../">Flag Plot</a></p>\n'
)


class Stop(Exception):
    """The layout stops; `code` is the exit code."""

    def __init__(self, code, words):
        super().__init__(words)
        self.code = code


def engine(site):
    """(the name, the whole SHA-256) of the engine in a built site."""
    lines = []
    for name in ENGINE_FILES:
        with open(os.path.join(site, name), "rb") as handle:
            lines.append(hashlib.sha256(handle.read()).hexdigest() + "\n")
    whole = hashlib.sha256("".join(lines).encode()).hexdigest()
    return whole[:NAME_DIGITS], whole


def utc_date(stamp):
    return datetime.date.fromisoformat(stamp[:10])


def check_stamp(stamp):
    """A commit's time as written here: UTC to the second, `YYYY-MM-DDTHH:MM:SSZ`."""
    try:
        datetime.datetime.strptime(stamp, "%Y-%m-%dT%H:%M:%SZ")
    except (TypeError, ValueError):
        raise Stop(2, f"not a UTC time to the second: {stamp!r}")
    return stamp


def read_list(text):
    """The list as a dict, or Stop(2). Its shape is the page's too: a field is
    added and none is changed or taken away."""
    try:
        listed = json.loads(text)
        builds = listed["builds"]
        newest = listed["newest"]
        gone = listed.get("gone", [])
        for b in builds:
            for key in ("engine", "engine_sha256", "first_date", "first_commit", "page_date", "page_commit"):
                if not isinstance(b[key], str):
                    raise ValueError(key)
        assert isinstance(gone, list) and all(isinstance(g, str) for g in gone)
        names = [b["engine"] for b in builds]
        # Names go into a filter rule, a regex and a path: exactly 16 lowercase hex digits.
        assert all(re.fullmatch(r"[0-9a-f]{16}", n) for n in names + gone)
        assert newest in names and len(set(names)) == len(names) and newest in names
        open_ones = [b["engine"] for b in builds if "replaced" not in b]
        assert open_ones == [newest]
    except (ValueError, KeyError, TypeError, AssertionError):
        raise Stop(2, "builds.json is not a list of engines")
    return listed


def lay_out(listed, build, days=DAYS):
    """The new list from the old one (or None) and the build made: `build` is
    build.json's content. Returns (new list, what happened, the names that go).
    A function of its arguments; it reads no file and no clock."""
    date = check_stamp(build["date"])
    entry = {
        "engine": build["engine"],
        "engine_sha256": build["engine_sha256"],
        "first_date": date,
        "first_commit": build["commit"],
        "page_date": date,
        "page_commit": build["commit"],
    }
    if listed is None:
        new = {"version": 1, "days": days, "newest": entry["engine"], "builds": [entry], "gone": []}
        return new, "first", []
    builds = [dict(b) for b in listed["builds"]]
    newest = next(b for b in builds if b["engine"] == listed["newest"])
    if date <= newest["page_date"]:
        raise Stop(3, f"the commit's time {date} is not after that of the newest folder's page, {newest['page_date']}")
    held = next((b for b in builds if b["engine"] == build["engine"]), None)
    if held is newest:
        happened = "same"
        held["page_date"], held["page_commit"] = date, build["commit"]
    else:
        happened = "new" if held is None else "returning"
        newest["replaced"] = date
        if held is None:
            builds.append(entry)
        else:
            held.pop("replaced", None)
            held["page_date"], held["page_commit"] = date, build["commit"]
    # A replaced engine is kept `days` days after its date, by UTC dates; the
    # newest has no replaced date and is never removed.
    kept, gone = [], list(listed.get("gone", []))
    removed = []
    for b in builds:
        if "replaced" in b and (utc_date(date) - utc_date(b["replaced"])).days > days:
            removed.append(b["engine"])
        else:
            kept.append(b)
    for name in removed:
        if name not in gone:
            gone.append(name)
    # An engine that came back is no longer gone: its folder must not meet a stub.
    live = {b["engine"] for b in kept}
    gone = sorted(g for g in gone if g not in live)
    new = {"version": 1, "days": days, "newest": build["engine"], "builds": kept, "gone": gone}
    return new, happened, removed


def write_stage(stage, new):
    """The top of the site as it is to be: the page, the list, a stub for each
    folder that has gone (every one ever, so that a bookmark never meets the
    host's bare page; a few hundred bytes each)."""
    if os.path.lexists(stage):
        shutil.rmtree(stage)
    os.makedirs(stage)
    shutil.copyfile(TOP_PAGE, os.path.join(stage, "index.html"))
    with open(os.path.join(stage, "builds.json"), "w") as handle:
        json.dump(new, handle, indent=1, sort_keys=True)
        handle.write("\n")
    for name in new["gone"]:
        folder = os.path.join(stage, "e", name)
        os.makedirs(folder)
        with open(os.path.join(folder, "index.html"), "w") as handle:
            handle.write(STUB)


def cmd_info(args):
    name, whole = engine(args.site)
    build = {
        "engine": name,
        "engine_sha256": whole,
        "commit": args.commit,
        "date": check_stamp(args.date),
    }
    with open(os.path.join(args.site, "build.json"), "w") as handle:
        json.dump(build, handle, indent=1, sort_keys=True)
        handle.write("\n")
    print(f"engine {name}, commit {args.commit[:12]}, {args.date}")


def cmd_plan(args):
    with open(os.path.join(args.site, "build.json")) as handle:
        build = json.load(handle)
    if build["engine"] != engine(args.site)[0]:
        raise Stop(2, "build.json does not name the engine the site holds")
    listed = None
    if not args.no_list:
        with open(args.list) as handle:
            listed = read_list(handle.read())
    new, happened, removed = lay_out(listed, build, args.days)
    write_stage(args.stage, new)
    plan = {
        "folder": build["engine"],
        "happened": happened,
        "kept": [b["engine"] for b in new["builds"]],
        "removed": removed,
    }
    if args.plan:
        with open(args.plan, "w") as handle:
            json.dump(plan, handle, indent=1, sort_keys=True)
            handle.write("\n")
    print(f"{happened}: folder e/{plan['folder']}/, {len(plan['kept'])} kept, {len(removed)} to go")


def main(argv):
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    sub = parser.add_subparsers(dest="command", required=True)
    info = sub.add_parser("info")
    info.add_argument("site")
    info.add_argument("--commit", required=True)
    info.add_argument("--date", required=True)
    plan = sub.add_parser("plan")
    plan.add_argument("site")
    plan.add_argument("stage")
    group = plan.add_mutually_exclusive_group(required=True)
    group.add_argument("--list")
    group.add_argument("--no-list", action="store_true")
    plan.add_argument("--days", type=int, default=DAYS)
    plan.add_argument("--plan")
    args = parser.parse_args(argv)
    try:
        {"info": cmd_info, "plan": cmd_plan}[args.command](args)
    except Stop as stop:
        print(f"layout: {stop}", file=sys.stderr)
        return stop.code
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
