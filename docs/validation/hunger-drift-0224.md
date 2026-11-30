# The Japanese hunger of decision 0224's measurement: which merge moved it

Report only. Nothing here rules, tunes, or changes a record, a data file, a test or a baseline. The architect reads it and rules. Written on Nov 30, 2026, from `docs/open-work.md`, Now 1, second bullet.

## The question

On the build of Nov 23 (`d966a7ac`), in decision 0224's "The measurement after decision 0228", arrangement (4), the Japanese men of the 39 days were unfed every day from day 12 in 100 of 100 seeds, 1,011 men a seed were lost to hunger and 858 t a seed were loaded at Rabaul. On main (`rerun-after-with-seed-mend.md`): 7 seeds, 4 men and 1,112 t. Which merge moved the three figures?

## What was run

- **Arrangement (4)**: `data/scenarios/stage-3-proof/07a_slice.toml` with its `ground` line changed to `../../reference/ground_hunger.toml`, ruling 1 (task forces 30 and 32 to 39: `at_base = 2`, `home_port = 2`, `available_from` one less), ruling 2 (base 3 `supply_t = 2120` for 960), and `[side.allied]` and `[side.japanese]` each with `staff_chooses_supply_sources = true` at the end. The file was made again for each commit from that commit's own `07a_slice.toml` (the file is the same text at `d966a7ac` and at main) and kept in a temporary folder outside the repository; nothing of it is committed. It is made by the same edits as the re-run report's (4).
- **Build and run, for each commit tried**: the commit's tree by `git archive`, `cargo build --release -p sim-cli`, then for each seed N `sim-cli export arr4.toml --seed N --out X.json`, read, and the export removed. The tree and the binary were deleted when the commit was read. At most two builds at a time. `--seed` of builds before pull request 837 drops the `[side.*]` tables; the re-run report showed that for (4) the key changes nothing before or after the mend (100 of 100 seeds equal), so the figures are read the same way on every build.
- **The reader** (written again, not committed; the record's own is not on file). Each figure, per seed, from the export's events:
  - *Unfed every day to the end*: a Japanese `men_fed` event with unfed men on every day from some day D to day 39; D is the day it starts. The count is the seeds where day 39 has one, with the median D.
  - *Men lost to hunger*: the sum of `lost` in every `men_lost_unfed` event, mean over the seeds.
  - *Tons loaded at Rabaul*: the sum of `loaded_t` of `cargo_loaded` events at base 2, mean over the seeds.
- **The check of the reader**: on `d966a7ac` and on main (`268f464b`), seeds 1 to 10, it gives the figures of the record's and of the re-run report's tables for seeds 1 to 10 (every seed unfed from day 12, 1,009 a seed, 902 t on `d966a7ac`; none unfed to the end, 0, 1,139 t on main). On seeds 1 to 100 at the two commits that bracket the merge it gives 100 seeds from day 12, 1,011 and 858 (the record's and the report's figures for `d966a7ac`) and 7 seeds from day 39, 4 and 1,112 (the report's figures for main), exactly.
- **The list**: `git log --first-parent --merges d966a7ac..HEAD` lists 122 first-parent commits (120 merges and two squashed pull requests, 748 and 768; the oldest `21db828a` of Nov 23, the newest `268f464b` of Nov 30). The search was not a blind halving of that list: the architect's lead, `2e5a9efb` (pull request 726, decision 0231, Nov 24), was tried with its first parent `e5b4c0c1`, and the merges before the first parent were sampled (`21db828a`, `783fcbc1`) to see that nothing earlier had moved the figures. Merges after `2e5a9efb` were not built one by one, since `2e5a9efb` already has main's three figures (below).

## The commits tried

"Unfed" is the seeds in which the Japanese men are unfed every day to day 39, with the day from which (median).

| Commit | Merge | Date | Seeds | Japanese men unfed every day to the end | Men lost to hunger a seed | t loaded at Rabaul a seed |
|---|---|---|---|---|---|---|
| `d966a7ac` | decision 0228 (the build of decision 0224's measurement) | Nov 23 | 1 to 10 | 10 seeds, from day 12 | 1,009 | 902 |
| `21db828a` | #719 rear-measure | Nov 23 | 1 to 10 | 10 seeds, from day 12 | 1,009 | 902 |
| `783fcbc1` | #724 destroy-shadow | Nov 24 | 1 to 10 | 10 seeds, from day 12 | 1,009 | 902 |
| `e5b4c0c1` | #727 web-rules, the first parent of #726 | Nov 24 | 1 to 10 | 10 seeds, from day 12 | 1,009 | 902 |
| `e5b4c0c1` | same | Nov 24 | 1 to 100 | 100 seeds, from day 12 | 1,011 | 858 |
| **`2e5a9efb`** | **#726 unfed-measure, decision 0231** | Nov 24 | 1 to 10 | 0 seeds | 0 | 1,139 |
| **`2e5a9efb`** | same | Nov 24 | 1 to 100 | 7 seeds, from day 39 | 4 | 1,112 |
| `268f464b` (main) | #842 | Nov 30 | 1 to 10 | 0 seeds | 0 | 1,139 |

The 7 seeds, 4 men and 1,112 t of main are the figures of `2e5a9efb` on seeds 1 to 100, to the unit. The first parent of the merge `2e5a9efb` is `e5b4c0c1` (`git log -1 --format=%P 2e5a9efb`), and the figures there are `d966a7ac`'s (100 seeds, 1,011, 858). So the three figures move at that one merge, all three at once, and are not moved again by any later merge up to main on these seeds. The builds between `2e5a9efb` and main were not tried one by one: the figures of `2e5a9efb` at 100 seeds equal main's in all three, so no later merge changes them.

## The merge found

Pull request 726, merge commit `2e5a9efb`, "Decision 0231: men ashore beside a place are fed; decision 0161's condition 13". It adds `crates/sim-staff/src/beside.rs` and changes `island.rs`, `lib.rs`, `crates/sim-agent/src/staffing.rs`, `crates/sim-core/src/command.rs` and `command/intake.rs`.

## What the record says it should do

Decision 0231 (`docs/decisions/0231-men-ashore-beside-a-place-are-fed.md`), summary: "On the 39 days the Japanese garrison of Lunga is beaten on the first day, falls back one hex to its own side's dump, eats the 71 t there and starves, in every game, with ships and a source to hand: about 1,000 to 1,300 men a game, more than every other loss to hunger together. This makes the men of a side who stand at a base of their side on the island's land the island's to feed."

"Why" of the record: Japanese units 11, 12 and 13 "begin ashore at Lunga (2,-4), 2,040 men. On day 1 they are beaten and fall back ... to the first hex joined by a land link that holds a base of their side: (2,-5), base 6, 71 t", and "about 1,010 [lost unfed at (2,-5)] on the table's" ground figures.

"What it changes": "The 39 days, the Japanese side, in every arrangement with 'control an island': a supply of base 6 is formed on the first morning the garrison stands there, and runs go to (2,-5)."

Its standing line: "both questions answered by the designer (the garrison's hunger is judged, and counted where a base of the side stands: decision 0161, condition 13)" and "Built and merged before stage 4's proof (pull request 726)".

So the rule was built on purpose to feed those men, and the figures of the record's own "Why" (about 1,010 lost on the table's figures) are the figures of `d966a7ac` and `e5b4c0c1`. The record gives no figure for what the measurement should read after the build; its "How it is judged", 3, says the measurement is to be made again by the same reader on seeds 1 to 100.

## Commands

```
git log --first-parent --merges --format='%h %ad %s' --date=short d966a7ac..HEAD
git log -1 --format='%H %P' 2e5a9efb
git archive -o X.tar COMMIT ; tar -xf X.tar -C TREE        # for each commit tried
cd TREE && python3 -I make_arr4.py data/scenarios/stage-3-proof/07a_slice.toml data/scenarios/tmp-inside/arr4.toml
cd TREE && cargo build --release -p sim-cli
cd TREE && target/release/sim-cli export data/scenarios/tmp-inside/arr4.toml --seed N --out X.json   # N = 1..10 or 1..100
```
