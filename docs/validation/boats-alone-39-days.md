# The 39 days with the boats alone

Report only. Nothing here rules, tunes, or changes a record, a data file, a test or a baseline. Written on Nov 30, 2026.

## What was asked

Decision 0227's game without boats drops the `[side]` tables, and with them `staff_chooses_supply_sources`, so the runs of 100 that differ between its two games are the boats and the key together (`docs/open-work.md`, Now 1). This measure takes the key out of the difference: the 39 days of `data/scenarios/table-boats/07a_slice_submarines.toml` on seeds 1 to 100, against the same file with its boats taken out and the key kept on both sides.

## What was run

- **Commit:** `aecf9605` (main, merge of pull request 845). Release build of `sim-cli` from it: `cargo build --release -p sim-cli`. Seeds 1 to 100. Two jobs at a time (one per arm).
- **Arm "boats and key":** the committed file, as it stands (13 boats, both `[side.*]` tables with all their keys).
- **Arm "key alone":** `sim-cli resolve data/scenarios/table-boats/07a_slice_submarines.toml` (the file is built on `../stage-3-proof/07a_slice.toml`), with these removed and nothing else changed: the three keys `submarine_classes`, `submarine_torpedoes`, `submarines`; the 13 `[[submarine]]` blocks; and in each `[side.*]` table the two keys `submarine_pattern` and `expects_boats_off_own_bases`, which are the boats' doctrine and have nothing to act on without boats. Each `[side.*]` table keeps `staff_chooses_supply_sources = true`. The variant was written to a scratch folder (not into `data/`), with `data/reference` and `data/map` linked beside it so the resolved file's relative paths (`../../reference/...`) are the same. It loads and runs.
- **The variant against the real file** (`diff` of the resolved text of the real file, `<`, against the variant; 139 lines out, none in. The 13 boats' blocks are alike in form, so the blocks of boats 3 to 12 are cut here for the page):

```
17,19d16
< submarine_classes = "../../reference/submarine_classes_1942.csv"
< submarine_torpedoes = "../../reference/submarine_torpedoes_1942.csv"
< submarines = "../../reference/submarines.toml"
2148d2144
< expects_boats_off_own_bases = true
2150d2145
< submarine_pattern = "off_bases"
2153d2147
< expects_boats_off_own_bases = false
2155,2174d2148
< submarine_pattern = "lines"
< 
< [[submarine]]
< class = 6009
< home = 3
< id = 1
< name = "USS S-38"
< q = -5
< r = -12
< side = "allied"
< 
< [[submarine]]
< class = 6010
< enters = 4
< home = 3
< id = 2
< name = "USS S-44"
< q = -3
< r = -17
< side = "allied"
< 
< ... the blocks of boats 3 to 12 (USS S-37, S-42, S-45, I-122, I-123, RO-34, I-19, I-17, I-33, I-26)
< 
< [[submarine]]
< ... id = 13, name = "I-11", q = 4, r = -2, side = "japanese"
```

The resulting `[side]` tables read:

```
[side.allied]
staff_chooses_supply_sources = true

[side.japanese]
staff_chooses_supply_sources = true
```

- **Commands.** For each seed N of 1 to 100 and each of the two files F: `target/release/sim-cli run F --seed N` (the Result block: the "Allied:" and "Japanese:" lines after the last "Result (") and `target/release/sim-cli export F --seed N --out X.json` (the events), read, and the export removed. The reader is in the appendix; it is not committed as a script.
- **The reader** follows the one of `docs/validation/rerun-after-with-seed-mend.md` for its measure 3 (that reader is not on file; this one is written again from its definitions). "Same" is the same Result block and the same set of ships sunk. A ship sunk is walked back through its causes to the first `air_attack` or `submarine_salvo` (else "other"). "Damaged afloat by a submarine" is a ship with a `ship_damaged` event whose causes reach a `submarine_salvo` and which has no `ship_sunk` event in that run. The Allied margin is the margin in the Allied line of the Result block.

## Figures

| Figure | Boats and key (the file) | Key alone (boats out) |
|---|---|---|
| Runs the same in Result block and ships sunk (of 100) | 97 | 97 |
| Runs that differ in Result block | 3 (seeds 9, 25, 33) | |
| Runs that differ in the set of ships sunk | 2 (seeds 25, 33) | |
| Runs that differ in either | 3 | |
| Allied margin mean | 51.30 | 51.10 |
| Ships sunk over 100 runs, by air | 421 | 420 |
| Ships sunk over 100 runs, other | 52 | 52 |
| Ships sunk by a submarine over 100 runs | 0 | 0 |
| Ships damaged afloat by a submarine | 10 ship-runs in 10 runs (seeds 9, 25, 31, 33, 39, 45, 60, 61, 70, 97) | 0 |
| Ships damaged by a submarine, counting those later sunk | 13 | 0 |
| `submarine_salvo` events over 100 runs | 15 | 0 |

For comparison, the figures of `docs/validation/rerun-after-with-seed-mend.md` for the same file with its boats against the game without boats and without the key (its "main after the mend" row, commit `6c773c5c`): 75 same, 25 differ in result and 18 in ships sunk, Allied margin mean 51.30 against 50.94, 10 ship-runs damaged afloat by a submarine in 10 runs, ships sunk air 421, other 52.

## Cleaning

The scratch variant is outside the repository and `target/` is deleted. This pull request adds this file alone.

## Appendix: the reader

```python
# Reader for the boats-alone measure. Usage: measure.py FILE OUTJSON  (run from the repository root)
import json, subprocess, sys, re, os
sim = "target/release/sim-cli"
f, out = sys.argv[1:3]
tmp = out + ".tmp.json"
res = {}
for seed in range(1, 101):
    r = subprocess.run([sim, "run", f, "--seed", str(seed)], capture_output=True, text=True, check=True).stdout
    lines = r.split("\n")
    i = max(k for k, l in enumerate(lines) if l.startswith("Result ("))
    block = [l for l in lines[i:] if l.startswith(("Allied:", "Japanese:"))]
    margin = float(re.search(r"margin (-?[0-9.]+)", block[0]).group(1))
    subprocess.run([sim, "export", f, "--seed", str(seed), "--out", tmp], capture_output=True, text=True, check=True)
    ev = json.load(open(tmp))["events"]
    os.remove(tmp)
    by = {e["id"]: e for e in ev}

    def first_cause(e):
        seen = set()
        q = [e["id"]]
        while q:
            n = q.pop(0)
            if n in seen:
                continue
            seen.add(n)
            k = by[n]["kind"]
            if n != e["id"] and k in ("air_attack", "submarine_salvo"):
                return k
            q += [c["event"] for c in by[n]["causes"] if "event" in c]
        return "other"

    sunk = {}
    for e in ev:
        if e["kind"] == "ship_sunk":
            sunk[e["data"]["ship"]] = first_cause(e)
    subdam = set()
    for e in ev:
        if e["kind"] == "ship_damaged" and first_cause(e) == "submarine_salvo":
            subdam.add(e["data"]["ship"])
    res[seed] = dict(block=block, margin=margin, sunk=sunk,
                     subdam_afloat=sorted(s for s in subdam if s not in sunk),
                     subdam_all=sorted(subdam),
                     salvoes=sum(1 for e in ev if e["kind"] == "submarine_salvo"))
json.dump(res, open(out, "w"))
```

and the comparison of the two outputs:

```python
# Usage: join.py BOATS_JSON KEYALONE_JSON
import json, sys
from collections import Counter
a = json.load(open(sys.argv[1]))
b = json.load(open(sys.argv[2]))
n = len(a)
dr = sum(1 for s in a if a[s]["block"] != b[s]["block"])
ds = sum(1 for s in a if set(a[s]["sunk"]) != set(b[s]["sunk"]))
dd = sum(1 for s in a if a[s]["block"] != b[s]["block"] or set(a[s]["sunk"]) != set(b[s]["sunk"]))
same = n - dd
for name, x in (("boats and key", a), ("key alone", b)):
    c = Counter(v for s in x for v in x[s]["sunk"].values())
    sd = sum(len(x[s]["subdam_afloat"]) for s in x)
    sdr = sum(1 for s in x if x[s]["subdam_afloat"])
    sa = sum(len(x[s]["subdam_all"]) for s in x)
    mm = sum(x[s]["margin"] for s in x) / len(x)
    sal = sum(x[s]["salvoes"] for s in x)
    print(name, "| margin mean %.2f" % mm, "| sunk", dict(c), "| damaged afloat by sub: %d ship-runs in %d runs" % (sd, sdr), "| ships damaged by sub incl. later sunk", sa, "| salvoes", sal)
print("runs", n, "same", same, "differ in result", dr, "differ in ships sunk", ds, "differ in either", dd)
```
