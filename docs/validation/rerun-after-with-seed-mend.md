# Three measures re-run after the `with_seed` mend

Report only. Nothing here rules, tunes, or changes a record, a data file, a test or a baseline. The architect reads it and rules. Written on Nov 30, 2026.

## Why these three

Pull request 837 (merged) mended `Scenario::with_seed`, which had dropped each side's submarine doctrine (`submarine_pattern`, `expects_boats_off_own_bases`) and `staff_chooses_supply_sources`, the keys of a scenario's `[side.*]` tables. Every `--seed`, `batch` or `replay` run of a scenario with a `[side.*]` table played a world without them until the mend. The architect named three measures that used `--seed` on such files:

1. Decision 0224, "The measurement after decision 0228": arrangements (4), (s0) and (s4). Arrangements (a0), (1), (2) and (3) have no `[side]` table and are not re-run.
2. Decision 0220's count: its nine `table-boats` files.
3. Decision 0227's measure of boats against no boats: the three battles and the 39 days.

## What was run

- **Commit:** `6c773c5c` (main, merge of pull request 837). Release build: `cargo build --release -p sim-cli`. Seeds 1 to 100 throughout. Never more than two heavy jobs at once.
- **The readers.** The record of 0224 says its reader and the record of 0227 says its script are "kept outside the repository", and neither is on file. Each was written again from the definitions the records give, and is not committed. They were checked against the records on the record's own code (next paragraph), and the results of that check are in the tables below as a column.
- **The check on the records' code.** The tree at `d966a7ac` (the commit 0224's measurement names) was built in release (`git archive d966a7ac`, then `cargo build --release -p sim-cli`) and the same files and readers were run on it. On it the readers reproduce every figure of 0224's table for (4) except the three rows of Japanese lift orders (see "What does not reproduce"), and every figure the record of 0227 gives for the 39 days and for the three battles (I-19: 16 salvoes, 96 torpedoes, 28 hits, 177 pulses, 976 force-hours; S-37 and S-42 each under a chance in 1 and 3 pulses; 9 ships damaged and afloat; 4 runs differ; Allied margin mean 61.58 against 61.80; looks, sightings and the boats' ends in the three battles).
- **"Before the mend", by emulation.** The pre-mend program is main with each `[side.*]` table taken out of the file: `--seed` dropped exactly those keys. This was checked against the real pre-mend program (`25326863`, built in release): on seeds 1 to 5 of four files (the (s0) and (4) files, the five days' boats file and the 39 days' boats file) the daily hashes of the pre-mend program on the file with its tables and of main on the file without them are equal on every one of 39 (or 5) days, 20 of 20 comparisons. So "main before the mend" in the tables below is main's code on the file with its `[side.*]` tables dropped, and "main after the mend" is main's code on the file as it stands.
- **Files made for the measure** (temporary, in `data/scenarios/tmp-inside/`, never committed, removed at the end):
  - (4) and its pre-mend emulation: `data/scenarios/stage-3-proof/07a_slice.toml` with its `ground` line changed to `../../reference/ground_hunger.toml` (the arrangement 0224 and its architect's reading name), ruling 1 (task forces 30 and 32 to 39: `at_base = 2`, `home_port = 2`, `available_from` one less) and ruling 2 (base 3 `supply_t = 2120` for 960), and, for (4), at the end `[side.allied]` and `[side.japanese]` each with `staff_chooses_supply_sources = true`.
  - (s0) and (s4): `sim-cli resolve data/scenarios/table-boats/07a_slice_submarines.toml` (the file is built on the proofs' 07a since decision 0234), and for (s4) the same two rulings. The pre-mend emulations are the same text without the two `[side.*]` tables.
  - 0227's games without boats: the resolved text of file a of each game (`01a_midway_submarines`, `03a_coral_sea_both_oilers_submarines`, `02a_eastern_solomons_oilers_submarines`, `07a_slice_submarines`) with its `[[submarine]]` blocks, its three keys (`submarine_classes`, `submarine_torpedoes`, `submarines`) and its two `[side.*]` tables taken out. Boats removed: 15, 4, 5 and 13. The boats arms are the committed files, run as they stand.
- **Commands.** For each seed N of 1 to 100 and each file F: `target/release/sim-cli export F --seed N --out X.json` (0224, 0227; 0227 also `target/release/sim-cli run F --seed N` for the Result block), read, and the export removed. 0220: `scripts/0220-count/run.sh` as it stands but with `xargs -P 2` in place of `-P 8` (the cap of two heavy jobs), over its 15 files (the nine `table-boats` rows and the six others, which have no `[side]` table and serve as a control of the code since the record), then `python3 scripts/0220-count/count.py sum OUT/*.jsonl`.
- **Measures of the 39 days** are those 0224 states: a base "at nothing" has under 0.5 t in its `base_at_day_end` event at a day's end; fuel at nothing is the first day a `ship_refuelled` event leaves the base under 0.5 t; "short" is a `base_supply_spent` event that paid less than it asked (reason `sorties` or `men` at base 1); "unfed" is a `men_fed` event with unfed men; men lost to hunger is the sum of `men_lost_unfed`; tons loaded and unloaded are the sums of `cargo_loaded` at bases 2 and 3 and `cargo_unloaded` at base 1; "cannot be met: the source's stock" and "cut to ... by the source's 0 t above its reserve" are counted in the `staff_reason` texts of the Allied and the Japanese staff; the day columns give the median first day with the range. A "run the same" in 0227 is the same Result block and the same ships sunk.

## What does not reproduce

- **The Japanese lift orders by day, night and other** (last of 0224's table rows). The record counted them "by the words of the staff's reasons" and gives no more. The reader here counts the Japanese reasons that end "This is the route order" and sorts them by "goes by day", "goes by night" or "lands in the night", else other. On `d966a7ac` it gives 1.9 / 6.9 / 1.3 for (4) where the record has 5.8 / 13.8 / 11.0, so that row is **not a reading of the record's**; it is a different count, given for the comparison of before and after the mend only.
- **0227's "runs that differ".** The record says two runs of 100 differ in result and ships sunk in the five days. The reader here, comparing the whole Result block, gives 4 that differ in result and 1 in ships sunk, on every build (the committed boats file, the pre-mend emulation and the no-boats file give the same figures). The difference is the reader's. For the 39 days the reader gives the record's 4 on `d966a7ac`.
- **0227's force-hours of Japanese forces in the hex of S-37 and S-42** ("6.3 force-hours of Japanese forces in the hex a run" and "6,402 force-hours a run" at Shortland) are not re-measured: the reader does not work the forces' places after each pulse.

## Measure 1: decision 0224

On main the key and the doctrine change nothing in (4) and (s4), and change (s0). Across the 100 seeds, with every per-seed figure the reader reads:

| Pair | Seeds with every figure equal |
|---|---|
| (4) before the mend against (4) after | 100 of 100 |
| (s4) before against (s4) after | 100 of 100 |
| (s0) before against (s0) after | 77 of 100 |

For (s0) the figures that differ in some seed are: Espiritu Santo's supply at nothing (23 seeds), the staff's "cannot be met" (22), Lunga's men short (13), tons loaded at Rabaul (15), Rabaul's stock at the end (21), tons unloaded at Lunga (6), Lunga's aircraft short (5), Allied men unfed (4), Japanese men unfed (4), Lunga's supply at nothing at the end of day 39 (2).

The tables give the record's figure, this reader on the record's own code (`d966a7ac`), main before the mend and main after it.

**The record and the code since.** The figures of the record's (4) are the reader's on `d966a7ac`, row for row, but main differs from `d966a7ac` in several rows whether the mend is in or not: the Japanese men's hunger (unfed every day to the end of the game in 7 seeds on main, in 100 from day 12 on `d966a7ac`; men lost to hunger 4 a seed on main, 1011 on `d966a7ac`), the tons loaded at Rabaul (1112 on main, 858), Espiritu Santo's supply and the staff's "cannot be met" (97 and 49 seeds against 95 and 50). These differences are in the column "main before the mend" as well as "main after the mend", so they come from changes between `d966a7ac` and `6c773c5c` and not from the mend. Which changes is not looked for here.

**Arrangement (4): both rulings, with the key**

| Measure | Record, (4) as stated | This reader at d966a7ac | main before the mend (emulated) | main after the mend |
|---|---|---|---|---|
| Espiritu Santo, supply at nothing at a day's end | 95 seeds, day 33 (26 to 39) | 95 seeds, day 33 (26 to 39) | 97 seeds, day 34 (26 to 39) | 97 seeds, day 34 (26 to 39) |
| Espiritu Santo, fuel at nothing | 100 seeds, day 6 (6 to 6) | 100 seeds, day 6 (6 to 6) | 100 seeds, day 6 (6 to 6) | 100 seeds, day 6 (6 to 6) |
| Espiritu Santo, supply at nothing at the end of day 39 (seeds) | 95 | 95 | 97 | 97 |
| Allied staff: "cannot be met: the source's stock" | 50 seeds, 0.6 a seed, first day 37 | 50 seeds, 0.6 a seed, first day 37 | 49 seeds, 0.6 a seed, first day 37 | 49 seeds, 0.6 a seed, first day 37 |
| Lunga (base 1), fuel at nothing | 100 seeds, day 4 (4 to 4) | 100 seeds, day 4 (4 to 4) | 100 seeds, day 4 (4 to 4) | 100 seeds, day 4 (4 to 4) |
| Lunga, supply at nothing at a day's end | 84 seeds, day 26 (20 to 32) | 84 seeds, day 26 (20 to 32) | 85 seeds, day 26 (20 to 31) | 85 seeds, day 26 (20 to 31) |
| Lunga, supply at nothing at the end of day 39 (seeds) | 0 | 0 | 1 | 1 |
| Lunga, aircraft short of supply for sorties | 59 seeds, day 25 | 59 seeds, day 25 (20 to 37) | 58 seeds, day 25.5 (20 to 32) | 58 seeds, day 25.5 (20 to 32) |
| Lunga, men short of supply (paid less than asked) | 27 seeds, day 27 | 27 seeds, day 27 (22 to 39) | 27 seeds, day 26 (21 to 39) | 27 seeds, day 26 (21 to 39) |
| Allied men unfed anywhere (first day) | 0 seeds | 0 seeds | 0 seeds | 0 seeds |
| Shortland (base 7), supply at nothing at a day's end | 100 seeds, day 1 (1 to 1) | 100 seeds, day 1 (1 to 1) | 100 seeds, day 1 (1 to 1) | 100 seeds, day 1 (1 to 1) |
| Rabaul (base 2), supply or fuel at nothing | 0 seeds / 0 seeds | 0 seeds / 0 seeds | 0 seeds / 0 seeds | 0 seeds / 0 seeds |
| Japanese lifts "cut to ... by the source's 0 t above its reserve" | 0 seeds | 0 seeds | 0 seeds | 0 seeds |
| Japanese men unfed anywhere (first day) | 100 seeds, day 2 | 100 seeds, day 2 (2 to 2) | 100 seeds, day 2 (2 to 2) | 100 seeds, day 2 (2 to 2) |
| Japanese men unfed every day to the end of the game | 100 seeds, from day 12 | 100 seeds, from day 12 (11 to 12) | 7 seeds, from day 39 (34 to 39) | 7 seeds, from day 39 (34 to 39) |
| Japanese men lost to hunger | 1011 a seed (median 1009) | 1011 a seed (median 1009) | 4 a seed (median 0) | 4 a seed (median 0) |
| Supply loaded at Rabaul (t a seed, mean) | 858 | 858 | 1112 | 1112 |
| Supply loaded at Espiritu Santo (t a seed, mean) | 2086 | 2086 | 2104 | 2104 |
| Supply unloaded at Lunga, base 1 (t a seed, mean) | 5033 | 5033 | 5056 | 5056 |
| Japanese lift orders, by day / by night / other (a seed, mean) | 5.8 / 13.8 / 11.0 | 1.9 / 6.9 / 1.3 | 1.9 / 6.9 / 1.2 | 1.9 / 6.9 / 1.2 |
| Rabaul supply at the end of day 39 (t a seed, mean) | 7988 (stated in the architect's item 7 as 7,988) | 7988 | 7716 | 7716 |
| Allied men lost to hunger (a seed, mean) | not stated | 0 | 0 | 0 |

**Arrangement (s0): the table's game with 13 boats, no rulings**

| Measure | Record, (s0) as stated | This reader at d966a7ac | main before the mend (emulated) | main after the mend |
|---|---|---|---|---|
| Espiritu Santo, supply at nothing at a day's end | 100 seeds, day 25 | 100 seeds, day 25 (20 to 33) | 100 seeds, day 25 (20 to 30) | 100 seeds, day 26 (20 to 37) |
| Espiritu Santo, fuel at nothing | not stated | 100 seeds, day 6 (6 to 6) | 100 seeds, day 6 (6 to 6) | 100 seeds, day 6 (6 to 6) |
| Espiritu Santo, supply at nothing at the end of day 39 (seeds) | not stated | 100 | 100 | 100 |
| Allied staff: "cannot be met: the source's stock" | 100 seeds, 7.2 a seed | 100 seeds, 7.2 a seed, first day 26 | 98 seeds, 7.2 a seed, first day 26 | 98 seeds, 6.8 a seed, first day 27 |
| Lunga (base 1), fuel at nothing | not stated | 100 seeds, day 4 (4 to 4) | 100 seeds, day 4 (4 to 4) | 100 seeds, day 4 (4 to 4) |
| Lunga, supply at nothing at a day's end | not stated | 87 seeds, day 25 (20 to 39) | 88 seeds, day 25 (20 to 39) | 88 seeds, day 25 (20 to 39) |
| Lunga, supply at nothing at the end of day 39 (seeds) | not stated | 82 | 78 | 76 |
| Lunga, aircraft short of supply for sorties | 75 seeds from day 27 | 75 seeds, day 27 (20 to 39) | 65 seeds, day 26 (20 to 39) | 65 seeds, day 26 (20 to 39) |
| Lunga, men short of supply (paid less than asked) | 54 seeds from day 30 | 54 seeds, day 30 (21 to 39) | 59 seeds, day 30 (21 to 39) | 58 seeds, day 30 (21 to 39) |
| Allied men unfed anywhere (first day) | 34 seeds | 34 seeds, day 38 (28 to 39) | 35 seeds, day 38 (31 to 39) | 35 seeds, day 38 (31 to 39) |
| Shortland (base 7), supply at nothing at a day's end | not stated | 100 seeds, day 1 (1 to 1) | 100 seeds, day 1 (1 to 1) | 100 seeds, day 1 (1 to 1) |
| Rabaul (base 2), supply or fuel at nothing | not stated | 0 seeds / 0 seeds | 0 seeds / 0 seeds | 0 seeds / 0 seeds |
| Japanese lifts "cut to ... by the source's 0 t above its reserve" | 100 seeds | 100 seeds, 4.0 a seed, first day 10 | 100 seeds, 4.0 a seed, first day 10 | 100 seeds, 4.0 a seed, first day 10 |
| Japanese men unfed anywhere (first day) | not stated | 100 seeds, day 2 (2 to 2) | 100 seeds, day 2 (2 to 2) | 100 seeds, day 2 (2 to 2) |
| Japanese men unfed every day to the end of the game | not stated | 100 seeds, from day 12 (11 to 12) | 3 seeds, from day 39 (38 to 39) | 3 seeds, from day 39 (38 to 39) |
| Japanese men lost to hunger | the same 1,011 a seed | 1011 a seed (median 1009) | 0 a seed (median 0) | 0 a seed (median 0) |
| Supply loaded at Rabaul (t a seed, mean) | not stated | 818 | 1093 | 1089 |
| Supply loaded at Espiritu Santo (t a seed, mean) | not stated | 960 | 960 | 960 |
| Supply unloaded at Lunga, base 1 (t a seed, mean) | not stated | 4122 | 4131 | 4131 |
| Japanese lift orders, by day / by night / other (a seed, mean) | not stated | 0.0 / 1.0 / 0.0 | 0.0 / 1.0 / 0.0 | 0.0 / 1.0 / 0.0 |
| Rabaul supply at the end of day 39 (t a seed, mean) | not stated | 8266 | 8025 | 7966 |
| Allied men lost to hunger (a seed, mean) | not stated | 0 | 0 | 0 |

**Arrangement (s4): the table's game with 13 boats, both rulings**

| Measure | Record, (s4) as stated | This reader at d966a7ac | main before the mend (emulated) | main after the mend |
|---|---|---|---|---|
| Espiritu Santo, supply at nothing at a day's end | as (4): 95 seeds, day 33 (26 to 39) | 95 seeds, day 33 (26 to 39) | 97 seeds, day 34 (26 to 39) | 97 seeds, day 34 (26 to 39) |
| Espiritu Santo, fuel at nothing | as (4): 100 seeds, day 6 (6 to 6) | 100 seeds, day 6 (6 to 6) | 100 seeds, day 6 (6 to 6) | 100 seeds, day 6 (6 to 6) |
| Espiritu Santo, supply at nothing at the end of day 39 (seeds) | as (4): 95 | 95 | 97 | 97 |
| Allied staff: "cannot be met: the source's stock" | as (4): 50 seeds, 0.6 a seed, first day 37 | 50 seeds, 0.6 a seed, first day 37 | 49 seeds, 0.6 a seed, first day 37 | 49 seeds, 0.6 a seed, first day 37 |
| Lunga (base 1), fuel at nothing | as (4): 100 seeds, day 4 (4 to 4) | 100 seeds, day 4 (4 to 4) | 100 seeds, day 4 (4 to 4) | 100 seeds, day 4 (4 to 4) |
| Lunga, supply at nothing at a day's end | as (4): 84 seeds, day 26 (20 to 32) | 84 seeds, day 26 (20 to 32) | 85 seeds, day 26 (20 to 31) | 85 seeds, day 26 (20 to 31) |
| Lunga, supply at nothing at the end of day 39 (seeds) | as (4): 0 | 0 | 1 | 1 |
| Lunga, aircraft short of supply for sorties | as (4): 59 seeds, day 25 | 59 seeds, day 25 (20 to 37) | 58 seeds, day 25.5 (20 to 32) | 58 seeds, day 25.5 (20 to 32) |
| Lunga, men short of supply (paid less than asked) | as (4): 27 seeds, day 27 | 27 seeds, day 27 (22 to 39) | 27 seeds, day 26 (21 to 39) | 27 seeds, day 26 (21 to 39) |
| Allied men unfed anywhere (first day) | as (4): 0 seeds | 0 seeds | 0 seeds | 0 seeds |
| Shortland (base 7), supply at nothing at a day's end | as (4): 100 seeds, day 1 (1 to 1) | 100 seeds, day 1 (1 to 1) | 100 seeds, day 1 (1 to 1) | 100 seeds, day 1 (1 to 1) |
| Rabaul (base 2), supply or fuel at nothing | as (4): 0 seeds / 0 seeds | 0 seeds / 0 seeds | 0 seeds / 0 seeds | 0 seeds / 0 seeds |
| Japanese lifts "cut to ... by the source's 0 t above its reserve" | as (4): 0 seeds | 0 seeds | 0 seeds | 0 seeds |
| Japanese men unfed anywhere (first day) | as (4): 100 seeds, day 2 | 100 seeds, day 2 (2 to 2) | 100 seeds, day 2 (2 to 2) | 100 seeds, day 2 (2 to 2) |
| Japanese men unfed every day to the end of the game | as (4): 100 seeds, from day 12 | 100 seeds, from day 12 (11 to 12) | 7 seeds, from day 39 (34 to 39) | 7 seeds, from day 39 (34 to 39) |
| Japanese men lost to hunger | as (4): 1011 a seed (median 1009) | 1011 a seed (median 1009) | 4 a seed (median 0) | 4 a seed (median 0) |
| Supply loaded at Rabaul (t a seed, mean) | as (4): 858 | 858 | 1113 | 1113 |
| Supply loaded at Espiritu Santo (t a seed, mean) | as (4): 2086 | 2086 | 2104 | 2104 |
| Supply unloaded at Lunga, base 1 (t a seed, mean) | as (4): 5033 | 5033 | 5056 | 5056 |
| Japanese lift orders, by day / by night / other (a seed, mean) | as (4): 5.8 / 13.8 / 11.0 | 1.9 / 6.9 / 1.3 | 1.9 / 6.9 / 1.2 | 1.9 / 6.9 / 1.2 |
| Rabaul supply at the end of day 39 (t a seed, mean) | as (4): 7988 (stated in the architect's item 7 as 7,988) | 7988 | 7718 | 7718 |
| Allied men lost to hunger (a seed, mean) | as (4): not stated | 0 | 0 | 0 |


## Measure 2: decision 0220's count

The nine `table-boats` files, seeds 1 to 100, live figures, by `scripts/0220-count/run.sh` with two processes in place of eight. Each cell is Later / Refreshed / New / New with the old contact held / Within the distance / Worst knots / Nine in ten at or below knots. The old figures are the record's table ("The count, as made"); the files `01b` and `03b` have no later sighting and have no line in the counter's output.

| File | Side | Old (the record) | New (main, `6c773c5c`) | |
|---|---|---|---|---|
| 01a_midway_submarines | allied | 684 / 416 / 268 / 40 of 268 / 684 of 684 / 15.00 / 9.44 | 684 / 416 / 268 / 40 of 268 / 684 of 684 / 15.00 / 9.44 | same |
| 01a_midway_submarines | japanese | 71 / 46 / 25 / 0 of 25 / 71 of 71 / 13.33 / 6.67 | 71 / 46 / 25 / 0 of 25 / 71 of 71 / 13.33 / 6.67 | same |
| 01b_midway_submarines | both | 0 / 0 / 0 / 0 of 0 / 0 of 0 / - / - | 0 / 0 / 0 / 0 of 0 / 0 of 0 / - / - | same |
| 01c_midway_submarines | allied | 54 / 40 / 14 / 5 of 14 / 54 of 54 / 13.33 / 6.67 | 54 / 40 / 14 / 5 of 14 / 54 of 54 / 13.33 / 6.67 | same |
| 02a_eastern_solomons_oilers_submarines | allied | 1054 / 748 / 306 / 120 of 306 / 1054 of 1054 / 33.33 / 13.33 | 1054 / 748 / 306 / 120 of 306 / 1054 of 1054 / 33.33 / 13.33 | same |
| 02a_eastern_solomons_oilers_submarines | japanese | 292 / 208 / 84 / 19 of 84 / 292 of 292 / 13.33 / 6.67 | 292 / 208 / 84 / 19 of 84 / 292 of 292 / 13.33 / 6.67 | same |
| 02b_eastern_solomons_oilers_submarines | japanese | 246 / 193 / 53 / 13 of 53 / 246 of 246 / 13.33 / 6.67 | 246 / 193 / 53 / 13 of 53 / 246 of 246 / 13.33 / 6.67 | same |
| 02c_eastern_solomons_oilers_submarines | allied | 509 / 461 / 48 / 11 of 48 / 509 of 509 / 13.33 / 6.67 | 509 / 461 / 48 / 11 of 48 / 509 of 509 / 13.33 / 6.67 | same |
| 03a_coral_sea_both_oilers_submarines | allied | 551 / 383 / 168 / 42 of 168 / 551 of 551 / 13.33 / 6.67 | 551 / 383 / 168 / 42 of 168 / 551 of 551 / 13.33 / 6.67 | same |
| 03a_coral_sea_both_oilers_submarines | japanese | 739 / 493 / 246 / 34 of 246 / 739 of 739 / 40.00 / 8.33 | 739 / 493 / 246 / 34 of 246 / 739 of 739 / 40.00 / 8.33 | same |
| 03b_coral_sea_both_oilers_submarines | both | 0 / 0 / 0 / 0 of 0 / 0 of 0 / - / - | 0 / 0 / 0 / 0 of 0 / 0 of 0 / - / - | same |
| 03c_coral_sea_both_oilers_submarines | allied | 220 / 153 / 67 / 16 of 67 / 220 of 220 / 13.33 / 6.67 | 220 / 153 / 67 / 16 of 67 / 220 of 220 / 13.33 / 6.67 | same |

All 12 side rows of the nine files are equal to the record's, figure for figure. The six files that have no `[side]` table (`01a_coral_sea`, `01a_eastern_solomons`, `01a_midway`, `02a_coral_sea_oilers`, `02a_eastern_solomons_oilers`, `03a_coral_sea_both_oilers`) are equal to the record's too, and so are the totals over the 15 files: allied 7519 later, 5264 refreshed, 2255 new, 640 of 2255 with the old contact held; Japanese 4236, 2887, 1349, 208; both 11755, 8151, 3604, 848, all 11755 within the distance, worst 40.00 knots, nine in ten at or below 6.67. The record's tables by the days between the pair (same day 4464, next day 5915, 2+ days 1376) are equal as well.

## Measure 3: decision 0227

File a of each game on seeds 1 to 100 against the same file with its boats, three keys and `[side]` tables taken out. "Same" is the same Result block and the same set of ships sunk. "Looked" is a `submarine_search_attempt`, "sighted/attacked from air" a `submarine_attacked_from_air` (each sighted boat was attacked in every run), "under a chance" a `submarine_attack_chance` event with its hours, and salvoes, torpedoes and hits are the `submarine_salvo` events. A ship sunk is walked to the first `air_attack` or `submarine_salvo` of its causes. The record's own figures for each boat are the prose of "The measure (stage 3)" (its tables are lost to a traceback in the file); every figure it states is met by the column of `d966a7ac` or, for the three battles, by both columns.

#### Midway

| Arm | runs the same with and without boats (of 100) | differ in result | differ in ships sunk | Allied margin mean, boats | Allied margin mean, no boats |
|---|---|---|---|---|---|
| main before the mend (emulated) | 100 | 0 | 0 | -6.41 | -6.41 |
| main after the mend | 100 | 0 | 0 | -6.41 | -6.41 |

| Boat | main before the mend (emulated) | main after the mend |
|---|---|---|
| 3 USS Nautilus | looked 380, sighted/attacked from air 14, sunk in 1 runs, home in 0 | looked 380, sighted/attacked from air 14, sunk in 1 runs, home in 0 |
| 5 I-168 | looked 1230, sighted/attacked from air 264, sunk in 13 runs, home in 11 | looked 1230, sighted/attacked from air 264, sunk in 13 runs, home in 11 |
| 6 USS Grayling | looked 201, sighted/attacked from air 3, sunk in 0 runs, home in 1 | looked 201, sighted/attacked from air 3, sunk in 0 runs, home in 1 |
| 7 USS Grouper | looked 814, sighted/attacked from air 54, sunk in 1 runs, home in 11 | looked 814, sighted/attacked from air 54, sunk in 1 runs, home in 11 |
| 8 USS Gudgeon | looked 855, sighted/attacked from air 40, sunk in 0 runs, home in 8 | looked 855, sighted/attacked from air 40, sunk in 0 runs, home in 8 |
| 9 USS Grenadier | looked 214, sighted/attacked from air 9, sunk in 0 runs, home in 3 | looked 214, sighted/attacked from air 9, sunk in 0 runs, home in 3 |
| 10 USS Flying Fish | looked 1464, sighted/attacked from air 87, sunk in 4 runs, home in 23 | looked 1464, sighted/attacked from air 87, sunk in 4 runs, home in 23 |
| 14 USS Cachalot | looked 1521, sighted/attacked from air 77, sunk in 3 runs, home in 12 | looked 1521, sighted/attacked from air 77, sunk in 3 runs, home in 12 |
| Ships sunk and damaged | ships sunk over 100 runs: air 330; damaged afloat by a submarine: 0 ship-runs in 0 runs | ships sunk over 100 runs: air 330; damaged afloat by a submarine: 0 ship-runs in 0 runs |

#### The Coral Sea

| Arm | runs the same with and without boats (of 100) | differ in result | differ in ships sunk | Allied margin mean, boats | Allied margin mean, no boats |
|---|---|---|---|---|---|
| main before the mend (emulated) | 100 | 0 | 0 | 1.65 | 1.65 |
| main after the mend | 100 | 0 | 0 | 1.65 | 1.65 |

| Boat | main before the mend (emulated) | main after the mend |
|---|---|---|
| 3 RO-33 | looked 626, sighted/attacked from air 60, sunk in 6 runs, home in 3 | looked 626, sighted/attacked from air 60, sunk in 6 runs, home in 3 |
| 4 RO-34 | looked 560, sighted/attacked from air 22, sunk in 1 runs, home in 2 | looked 560, sighted/attacked from air 22, sunk in 1 runs, home in 2 |
| Ships sunk and damaged | ships sunk over 100 runs: air 265, other 387; damaged afloat by a submarine: 0 ship-runs in 0 runs | ships sunk over 100 runs: air 265, other 387; damaged afloat by a submarine: 0 ship-runs in 0 runs |

#### The Eastern Solomons over five days

| Arm | runs the same with and without boats (of 100) | differ in result | differ in ships sunk | Allied margin mean, boats | Allied margin mean, no boats |
|---|---|---|---|---|---|
| main before the mend (emulated) | 96 | 4 | 1 | 11.00 | 11.13 |
| main after the mend | 96 | 4 | 1 | 11.00 | 11.13 |

| Boat | main before the mend (emulated) | main after the mend |
|---|---|---|
| 1 USS S-42 | looked 651, sighted/attacked from air 24, sunk in 1 runs, home in 3 | looked 651, sighted/attacked from air 24, sunk in 1 runs, home in 3 |
| 2 I-19 | looked 1157, sighted/attacked from air 203, sunk in 7 runs, home in 26 | looked 1157, sighted/attacked from air 203, sunk in 7 runs, home in 26 |
| 3 I-17 | looked 936, sighted/attacked from air 106, sunk in 7 runs, home in 16 | looked 936, sighted/attacked from air 106, sunk in 7 runs, home in 16 |
| 4 I-33 | looked 312, sighted/attacked from air 60, sunk in 5 runs, home in 6; under a chance in 56 pulses (317 force-hours), 5 salvoes, 30 torpedoes, 12 hits | looked 312, sighted/attacked from air 60, sunk in 5 runs, home in 6; under a chance in 56 pulses (317 force-hours), 5 salvoes, 30 torpedoes, 12 hits |
| 5 RO-34 | looked 1049, sighted/attacked from air 180, sunk in 5 runs, home in 33 | looked 1049, sighted/attacked from air 180, sunk in 5 runs, home in 33 |
| Ships sunk and damaged | ships sunk over 100 runs: air 255, submarine 1; damaged afloat by a submarine: 3 ship-runs in 3 runs | ships sunk over 100 runs: air 255, submarine 1; damaged afloat by a submarine: 3 ship-runs in 3 runs |

#### The 39 days

| Arm | runs the same with and without boats (of 100) | differ in result | differ in ships sunk | Allied margin mean, boats | Allied margin mean, no boats |
|---|---|---|---|---|---|
| d966a7ac, boats | 96 | 4 | 1 | 61.58 | 61.80 |
| main before the mend (emulated) | 97 | 3 | 2 | 51.10 | 50.94 |
| main after the mend | 75 | 25 | 18 | 51.30 | 50.94 |

| Boat | d966a7ac, boats | main before the mend (emulated) | main after the mend |
|---|---|---|---|
| 3 USS S-37 | looked 2339, sighted/attacked from air 28, sunk in 0 runs, home in 7; under a chance in 1 pulses (2 force-hours), 0 salvoes, 0 torpedoes, 0 hits | looked 2349, sighted/attacked from air 28, sunk in 0 runs, home in 8; under a chance in 1 pulses (2 force-hours), 0 salvoes, 0 torpedoes, 0 hits | looked 2349, sighted/attacked from air 28, sunk in 0 runs, home in 8; under a chance in 1 pulses (2 force-hours), 0 salvoes, 0 torpedoes, 0 hits |
| 4 USS S-42 | looked 4426, sighted/attacked from air 88, sunk in 4 runs, home in 13; under a chance in 3 pulses (5 force-hours), 0 salvoes, 0 torpedoes, 0 hits | looked 4440, sighted/attacked from air 87, sunk in 4 runs, home in 13; under a chance in 2 pulses (3 force-hours), 0 salvoes, 0 torpedoes, 0 hits | looked 4440, sighted/attacked from air 87, sunk in 4 runs, home in 13; under a chance in 2 pulses (3 force-hours), 0 salvoes, 0 torpedoes, 0 hits |
| 5 USS S-45 | looked 436, sighted/attacked from air 2, sunk in 1 runs, home in 0 | looked 426, sighted/attacked from air 2, sunk in 1 runs, home in 1 | looked 432, sighted/attacked from air 2, sunk in 1 runs, home in 1 |
| 6 I-122 | looked 5232, sighted/attacked from air 329, sunk in 17 runs, home in 56 | looked 5308, sighted/attacked from air 330, sunk in 16 runs, home in 54 | looked 5270, sighted/attacked from air 330, sunk in 17 runs, home in 55 |
| 7 I-123 | looked 5075, sighted/attacked from air 293, sunk in 14 runs, home in 57 | looked 5028, sighted/attacked from air 298, sunk in 16 runs, home in 57 | looked 5041, sighted/attacked from air 297, sunk in 16 runs, home in 57 |
| 8 RO-34 | looked 3269, sighted/attacked from air 137, sunk in 7 runs, home in 93 | looked 3243, sighted/attacked from air 137, sunk in 6 runs, home in 94 | looked 3242, sighted/attacked from air 131, sunk in 6 runs, home in 94 |
| 9 I-19 | looked 3083, sighted/attacked from air 259, sunk in 11 runs, home in 53; under a chance in 177 pulses (976 force-hours), 16 salvoes, 96 torpedoes, 28 hits | looked 3062, sighted/attacked from air 247, sunk in 13 runs, home in 51; under a chance in 149 pulses (804 force-hours), 15 salvoes, 90 torpedoes, 28 hits | looked 3061, sighted/attacked from air 246, sunk in 14 runs, home in 51; under a chance in 148 pulses (813 force-hours), 15 salvoes, 90 torpedoes, 28 hits |
| 10 I-17 | looked 324, sighted/attacked from air 7, sunk in 1 runs, home in 1 | looked 346, sighted/attacked from air 7, sunk in 1 runs, home in 2 | looked 338, sighted/attacked from air 8, sunk in 1 runs, home in 2 |
| 11 I-33 | looked 310, sighted/attacked from air 8, sunk in 0 runs, home in 0 | looked 325, sighted/attacked from air 9, sunk in 0 runs, home in 1 | looked 319, sighted/attacked from air 8, sunk in 0 runs, home in 0 |
| 12 I-26 | looked 382, sighted/attacked from air 7, sunk in 0 runs, home in 1 | looked 377, sighted/attacked from air 7, sunk in 0 runs, home in 1 | looked 369, sighted/attacked from air 6, sunk in 1 runs, home in 1 |
| 13 I-11 | looked 2283, sighted/attacked from air 132, sunk in 2 runs, home in 98 | looked 2478, sighted/attacked from air 131, sunk in 3 runs, home in 97 | looked 2489, sighted/attacked from air 127, sunk in 3 runs, home in 97 |
| Ships sunk and damaged | ships sunk over 100 runs: air 429, other 63; damaged afloat by a submarine: 9 ship-runs in 9 runs | ships sunk over 100 runs: air 395, other 52; damaged afloat by a submarine: 9 ship-runs in 9 runs | ships sunk over 100 runs: air 421, other 52; damaged afloat by a submarine: 10 ship-runs in 10 runs |


### What changes and what does not, in numbers

- **Midway, the Coral Sea and the five days:** every figure of every boat is the same before and after the mend, and the number of runs that differ from the no-boats runs is the same (0 of 100 in Midway and in the Coral Sea; 4 differ in result and 1 in ships sunk in the five days, by this reader). I-33 fires 5 salvoes, 30 torpedoes, 12 hits in 56 pulses (317 force-hours) in both.
- **The 39 days:** before the mend the reader finds 3 runs of 100 differing in result and 2 in ships sunk from the boats' absence (97 same); after it 25 differ in result and 18 in ships sunk (75 same). On `d966a7ac` it was 4 and 1 (96 same). The Allied margin mean with boats is 51.10 before and 51.30 after, against 50.94 with none; on `d966a7ac` it was 61.58 against 61.80. Ships sunk over 100 runs: air 395, other 52 before; air 421, other 52 after. Ships damaged and afloat by a submarine: 9 in 9 runs before, 10 in 10 runs after. I-19 is under a chance in 149 pulses (804 force-hours) before and 148 (813) after, with 15 salvoes, 90 torpedoes, 28 hits in both; S-37 is under a chance in 1 pulse in both and S-42 in 2 pulses in both (3 on `d966a7ac`).

## What was not run

(a0), (1), (2) and (3) of decision 0224, as asked. The pairings with a player in one seat. The 39 days' other three files of `table-boats` (`07b`, `07c`, `07_full_slice_submarines.toml`) and the files of `table-rear-bases`, which 0224 did not measure either.

## Cleaning

The temporary scenario files were removed from `data/scenarios/tmp-inside/` and the build folders and `target/` deleted. Nothing under `data/`, `crates/`, `tests/`, `docs/decisions/` or any baseline is changed by this pull request; it adds this file alone.
