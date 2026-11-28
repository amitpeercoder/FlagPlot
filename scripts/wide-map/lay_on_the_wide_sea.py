#!/usr/bin/env python3
"""Lays the table's 39 days on the map from Papua to Midway, for timing alone
(decision 0242, step 5, rule 22).

The source game is data/scenarios/table-rear-bases/07b_slice_submarines.toml.
It is built on other files (decision 0234), so it is read whole through
`sim-cli resolve`, and every hex of the whole text is moved:

  * each hex (q, r) of the south-west Pacific map (data/map/south_pacific.csv)
    is turned into the latitude and longitude of its centre, as that file
    gives them, and then into a hex of the wide map
    (data/map/papua_to_midway.csv) by `map-tool locate --map ...`. The map
    tool is the one thing that works a position into a hex on that map: this
    script holds no projection;
  * where the hex so found cannot hold what the source put there, ONE rule:
    the nearest hex of the wide map of the kind it needs, by plane distance
    between hex centres, ties to the smaller q and then the smaller r. The
    kinds are: a base needs a coast hex; a unit of men (land unit) or an
    estimate of men ashore needs a land or coast hex; a task force or a
    submarine needs a hex ships can enter (coast, shallow sea or deep sea);
  * the two land links of data/map/south_pacific_land_links.csv are moved the
    same way. A link whose two moved hexes are not neighbours, or are one
    hex, is reported and left out of the new links file;
  * nothing else is changed but the name, the map and land links file the
    game names. Ships, classes, air groups, stocks, staffs, intents, islands,
    objectives, the trial's figures and what each side believed are copied.

Plain Python 3.9 standard library. Run from the top of the repository, after
`cargo build --release -p sim-cli -p map-tool`:

    python3 scripts/wide-map/lay_on_the_wide_sea.py            # writes the files
    python3 scripts/wide-map/lay_on_the_wide_sea.py --check    # says whether they are what it gives
    python3 scripts/wide-map/lay_on_the_wide_sea.py --report   # lists every hex moved

It prints the FNV-1a 64-bit checksum of each file it writes; the checksums are
kept in data/scenarios/wide-map/placeholder_the_39_days_on_the_wide_sea.fnv64,
which the test in tests/scenario_the_39_days_on_the_wide_sea.rs reads.
"""
import argparse
import csv
import io
import os
import re
import subprocess
import sys

SOURCE = "data/scenarios/table-rear-bases/07b_slice_submarines.toml"
SOURCE_MAP = "data/map/south_pacific.csv"
SOURCE_LINKS = "data/map/south_pacific_land_links.csv"
WIDE_MAP = "data/map/papua_to_midway.csv"
OUT_DIR = "data/scenarios/wide-map"
STEM = "placeholder_the_39_days_on_the_wide_sea"
NAME = "Placeholder: the 39 days laid on the wide sea, for timing"

# Tables of the resolved text that hold a hex as `q` and `r`, and the kinds of
# hex each needs on the wide map.
SEA = ("coast", "shallow_sea", "deep_sea")
NEEDS = {
    "[[base]]": ("coast",),
    "[[land_unit]]": ("land", "coast"),
    "[[estimate]]": ("land", "coast"),
    "[[task_force]]": SEA,
    "[[submarine]]": SEA,
}

HEADER = """\
# PLACEHOLDER: THE TABLE'S 39 DAYS LAID ON THE WIDE SEA, FOR TIMING ALONE.
#
# This is the table's 39 days (data/scenarios/table-rear-bases/
# 07b_slice_submarines.toml, resolved whole through `sim-cli resolve`, decision
# 0234) with every hex moved to the map from Papua to Midway
# (data/map/papua_to_midway.csv) by scripts/wide-map/lay_on_the_wide_sea.py
# (decision 0242, step 5, rule 22). Never edited by hand: `--check` of that
# script says whether this file is what it gives.
#
# It is for timing alone. It is offered to nobody, judges nothing and is no
# validation of anything: its hexes and its distances are not the source game's,
# so it does not play as the source does, and nothing in it is tuned. Every
# figure, ship, aircraft, unit, stock, staff and intent is the source's,
# unchanged; only each hex and the names of the map and of the land links file
# are the script's. Where a moved hex could not hold what the source put there
# the script moved it to the nearest hex that could (its report lists each).
#
# In a folder of its own, so that no loop over data/scenarios/*.toml reads it
# (decision 0072).
#
"""


def fnv64(data):
    h = 0xCBF29CE484222325
    for b in data:
        h ^= b
        h = (h * 0x100000001B3) & 0xFFFFFFFFFFFFFFFF
    return "%016x" % h


def read_map(path):
    hexes = {}
    with open(path) as f:
        for line in f:
            if line.startswith("#") or line.startswith("q,r,"):
                continue
            fields = line.rstrip("\n").split(",")
            hexes[(int(fields[0]), int(fields[1]))] = (fields[2], fields[4], fields[5])
    return hexes


def d2(a, b):
    """Squared plane distance between two hex centres, in units of 400 sq nm:
    east = 40 (q + r/2) and south = 34.641016 r, so d2 = (2q + r)^2 + 3 r^2."""
    dq, dr = a[0] - b[0], a[1] - b[1]
    return (2 * dq + dr) ** 2 + 3 * dr * dr


def locate(map_tool, lat, lon):
    out = subprocess.run(
        [map_tool, "locate", "--lat", lat, "--lon", lon, "--map", WIDE_MAP],
        check=True, capture_output=True, text=True).stdout
    m = re.match(r"lat \S+, lon \S+ is hex \((-?\d+),(-?\d+)\)", out)
    if not m:
        sys.exit("map-tool locate said: " + out)
    return int(m.group(1)), int(m.group(2))


def nearest(wide, target, kinds):
    best = None
    for hexq, (kind, _, _) in wide.items():
        if kind not in kinds:
            continue
        key = (d2(hexq, target), hexq[0], hexq[1])
        if best is None or key < best[0]:
            best = (key, hexq)
    return best[1]


def build(sim_cli, map_tool):
    source = read_map(SOURCE_MAP)
    wide = read_map(WIDE_MAP)
    resolved = subprocess.run([sim_cli, "resolve", SOURCE], check=True,
                              capture_output=True, text=True).stdout
    lines = resolved.split("\n")
    cache = {}

    def moved(src_hex):
        if src_hex not in cache:
            kind, lat, lon = source[src_hex]
            cache[src_hex] = locate(map_tool, lat, lon)
        return cache[src_hex]

    # Pass 1: find the rows that hold a hex.
    rows = []  # dicts: table, key, line index of q and r
    table = None
    row = None
    for i, line in enumerate(lines):
        if line.startswith("[["):
            table = line.strip()
            row = {"table": table, "id": None, "name": None, "on_map": None}
            rows.append(row)
        elif line.startswith("["):
            row = None
        elif row is not None:
            m = re.match(r"(\w+) = (.*)$", line)
            if m:
                k, v = m.groups()
                if k == "id":
                    row["id"] = v
                elif k == "name":
                    row["name"] = v.strip('"')
                elif k == "on_map":
                    row["on_map"] = v
                elif k in ("q", "r"):
                    row[k] = (i, int(v))
    report = []
    for row in rows:
        if "q" not in row:
            continue
        if row["table"] not in NEEDS:
            sys.exit("a hex in a table the script does not know: " + row["table"])
        src_hex = (row["q"][1], row["r"][1])
        found = moved(src_hex)
        needs = NEEDS[row["table"]]
        kind = wide[found][0] if found in wide else "off the map"
        if kind in needs:
            final, how = found, "as the map tool gave it"
        else:
            final = nearest(wide, found, needs)
            how = "moved by the rule from %s (%s)" % (found, kind)
        lines[row["q"][0]] = "q = %d" % final[0]
        lines[row["r"][0]] = "r = %d" % final[1]
        report.append((row["table"], row["id"], row["name"], src_hex,
                       source[src_hex][0], found, kind, final, wide[final][0], how))

    # The keys that name the map, its links and the game.
    links_name = STEM + "_land_links.csv"
    out = []
    head = True  # the keys before the first table are the game's own
    for line in lines:
        if line.startswith("["):
            head = False
        if not head:
            out.append(line)
            continue
        if line.startswith("map = "):
            line = 'map = "../../map/papua_to_midway.csv"'
        elif line.startswith("land_links = "):
            line = 'land_links = "%s"' % links_name
        elif line.startswith("name = "):
            line = 'name = "%s"' % NAME
        out.append(line)
    text = "\n".join(out)
    if text.count('\nname = "%s"\n' % NAME) != 1:
        sys.exit("the game's name is not the one line the script expected")
    if "\nplaceholder = true\n" not in text:
        sys.exit("the source does not say it is a placeholder")
    scenario = HEADER + text

    # The land links.
    link_rows = []
    with open(SOURCE_LINKS) as f:
        body = "".join(l for l in f if not l.startswith("#"))
    reader = csv.reader(io.StringIO(body))
    next(reader)
    link_report = []
    for q1, r1, q2, r2, landmass, reason in reader:
        a = moved((int(q1), int(r1)))
        b = moved((int(q2), int(r2)))
        # The links are of land or coast hexes: the same rule as men ashore.
        fa = a if (a in wide and wide[a][0] in ("land", "coast")) else nearest(wide, a, ("land", "coast"))
        fb = b if (b in wide and wide[b][0] in ("land", "coast")) else nearest(wide, b, ("land", "coast"))
        # Neighbours on a hex grid: the cube distance is 1, d2 == 4.
        neighbours = d2(fa, fb) == 4
        link_report.append(((q1, r1), (q2, r2), fa, fb, neighbours))
        if neighbours:
            link_rows.append((fa, fb, landmass, reason))
    buf = io.StringIO()
    buf.write("# Land links of the 39 days laid on the wide sea, for timing alone (decision 0242,\n"
              "# step 5). Made by scripts/wide-map/lay_on_the_wide_sea.py from\n"
              "# data/map/south_pacific_land_links.csv: each end moved as a hex of a game is, and a\n"
              "# link whose ends are not two neighbouring hexes of the wide map left out.\n"
              "# The reasons are the source's, about the source's hexes.\n")
    w = csv.writer(buf, lineterminator="\n")
    w.writerow(["q1", "r1", "q2", "r2", "landmass", "reason"])
    for fa, fb, landmass, reason in link_rows:
        w.writerow([fa[0], fa[1], fb[0], fb[1], landmass, reason])
    return scenario, buf.getvalue(), report, link_report, links_name


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--sim-cli", default="target/release/sim-cli")
    ap.add_argument("--map-tool", default="target/release/map-tool")
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--report", action="store_true")
    args = ap.parse_args()
    scenario, links, report, link_report, links_name = build(args.sim_cli, args.map_tool)
    files = {
        STEM + ".toml": scenario,
        links_name: links,
    }
    sums = "".join("%s  %s\n" % (fnv64(files[n].encode()), n) for n in sorted(files))
    files[STEM + ".fnv64"] = sums
    if args.report:
        for r in report:
            print("%-14s id %-5s %-44s src %-9s %-9s located %-9s %-11s final %-9s %-11s %s" % (
                r[0], r[1], (r[2] or "")[:44], r[3], r[4], r[5], r[6], r[7], r[8], r[9]))
        for r in link_report:
            print("link %s-%s -> %s-%s neighbours: %s" % r)
    if args.check:
        bad = 0
        for name, text in sorted(files.items()):
            path = os.path.join(OUT_DIR, name)
            have = open(path).read() if os.path.exists(path) else None
            if have != text:
                print("DIFFERS: " + path)
                bad += 1
        print("every file is what the script gives" if not bad else "%d file(s) differ" % bad)
        sys.exit(1 if bad else 0)
    if not args.report:
        os.makedirs(OUT_DIR, exist_ok=True)
        for name, text in sorted(files.items()):
            with open(os.path.join(OUT_DIR, name), "w") as f:
                f.write(text)
        print(sums, end="")


if __name__ == "__main__":
    main()
