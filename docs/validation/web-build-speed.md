# The browser's build: speed

Decision 0229, stage 6, rulings 38 and 39. Measured on Nov 30, 2026 at commit `3221c5e3` (main after pull request 851), the build of `scripts/web/build.sh` as it stands, engine `913f08bb9a758f06`. Figures against the record's marks, and the figures that have no mark, with the native program's beside them. Nothing is judged here beyond whether each mark is met as measured; the marks are the designer's to accept (ruling 39, question 4).

## What was measured, on what

- **Machine:** Apple M3 Pro, 11 cores, 36 GB, macOS 27.2. It is shared and was loaded: the load average read 85 to 350 on the 11 cores during the runs (the `uptime` of the start and the end of each section is at the end of this page). Every figure is the median of 3 runs unless it says otherwise, with the lowest and the highest beside it as `low to high`. A loaded machine makes a time longer, not shorter; the spreads are wide for it.
- **Browser:** headless Chrome 158.0.8127.38, driven over the DevTools protocol by `scripts/web/speed/speed.mjs`. **Safari and Firefox were not measured**, and statement 16 (the folder played by hand in Chrome, Safari and Firefox with the network off) is still owed by the designer.
- **How:** the site `target/web/site/` is served from the machine itself by the harness's own server, each file gzipped (level 6) with a validator, as a host would send it. The clock is `performance.now()`, outside the game as decision 0100 requires, round a call of the page's own door (`flagplotDoor.reach`, the path of a click: the worker, then the game file asked for and written to IndexedDB after every call, ruling 33). For opening, beginning and taking up a game it is read in the page. For a day, a quiet week and a dry run through the page it is read in the harness's own process, round the call that asks the page over the DevTools protocol, so each "page" figure of those sections holds that trip as well: it is an upper bound on the page's own time, and where it stalls it cannot say on which side of the trip the time went (the architect's correction, Nov 30, 2026). The module alone is also timed in the site's own worker, and the native `door` program the build makes (profile `web`, the same code) is timed with the same calls, one after the other in the same loop, so a ratio is of two runs close in time.
- **The workload of the 39 days:** the Allied seat of `07b_slice_submarines.toml`, two orders to the staff (hold Lunga, control Guadalcanal), each previewed and signed, leave to prepare and to launch given so that the staff's plans are played and do not wait for it, then `end_day` 39 times, which ends the game. Day 1 and day 12 are the first and the twelfth `end_day`, `sim-cli time`'s "day 2 from day 1" and "day 13 from day 12". It is a script of calls and not a person's game: the page's reads at every stop (the briefing, the lists) are not in it.
- **The build:** the module is 15,501,235 bytes (3,580,791 gzipped), the pack 1,304,162 (266,472), the page `index.html` 730,997 (202,611), the vendored three.js 603,445 (149,215): about 4.2 MB over the wire for a cold open, 18.5 MB on disk. (The 14.6 MB and 0.3 MB of the record are of an earlier build; the pack carries more games now.)
- **`time.html`** (ruling 38) was not written: the workloads run from a harness outside the site (`scripts/web/speed/`), over the site's own worker, so that nothing is added to what is published. `check.mjs` prints no timings; nothing here fails CI.
- **A dry run on Midway** (ruling 38) **was not measured, and is owed.** The page offers a dry run in every game whose file names a trial's figures, which Midway, the Coral Sea and the five days do through the file each is built on (`data/scenarios/midway/base_midway.toml` and its like), and an entry of `table/scenarios.json` with no `dry_run` is offered all three sizes. The key `dry_run` is only on the 39 days, which this page first read as the only game with a dry run (corrected by the architect, Nov 30, 2026). The 39 days at `small`, `standard` and `full` are measured.
- **A dry run here is the plain one,** the tool `trial` with an intent and a size: the staff's plan alone. A commander's written plan played beside the staff's (decision 0232) plays a second trial to compare and takes one and a half to two and a half times as long (`sim-cli time`, below: 550 ms against 1,323 ms at standard, 4,098 against 6,596 at full). It was not measured in the page.
- **An earlier run of the same harness is not used:** its server sent no validators, so the browser's cache was never used and every load fetched and compiled everything again; its begin and reload figures were slower. Its figures are not in this report.

## The marks (ruling 39), as measured

| Mark | Measured | Met |
| --- | --- | --- |
| A day of the 39 days resolved in 2 s or less at the middle of the spread, late in the campaign | Days 30 to 39, the median of each run's median: **16 ms** (14 to 18). The slowest single day of a run: 33 ms (20 to 45). In the module alone, 12.5 ms; natively, 14.3 ms | Met, by about 120 times at the middle and by about 45 times on the worst day of any run |
| A game at day 39 taken up in 60 s or less | **0.51 s** (0.46 to 0.53) for the calls that take it up; 0.78 s (0.69 to 0.86) from the navigation, the page loaded. With one dry run of the standard size kept in it: 0.86 s (0.81 to 0.91); 1.08 s (0.98 to 1.26) from the navigation | Met, by more than 45 times at the worst run |
| A game opened from a cold page in 10 s or less on a home connection | A browser with nothing in its cache, from the navigation to the game begun: **0.63 s** (the 39 days; 0.47 to 0.75) and 0.70 s (Midway; 0.55 to 3.01), the files served from the machine itself. Held to 50 Mbit/s: 1.50 s (1.23 to 1.68) and 1.69 s (1.22 to 1.93). Held to 20 Mbit/s, one run each: 2.86 s and 2.95 s | Met at each rate tried. No home connection is named in the record; 50 and 20 Mbit/s are the harness's choices, set by holding the server to that rate, with no latency added |
| A dry run: no mark proposed until the figures are seen beside the native ones | Below | Not applicable |

## Opening: the page and the module

From the navigation to the load event of `index.html`, and from the navigation to the game begun and its configuration read (the module fetched and compiled, the pack fetched, the game begun and kept). Cold is a browser started with nothing in its cache; warm is the same files fetched once before in that browser and the page opened again. Median of 3 (low to high), except the 20 Mbit/s rows, one run.

| Connection | Game | Cache | Page loaded (ms) | Game open from navigation (ms) |
| --- | --- | --- | --- | --- |
| machine itself | Midway | cold | 400 (309 to 1,871) | 699 (548 to 3,014) |
| machine itself | Midway | warm | 73 (62 to 84) | 208 (193 to 305) |
| machine itself | the 39 days | cold | 257 (212 to 365) | 628 (473 to 747) |
| machine itself | the 39 days | warm | 182 (121 to 190) | 482 (271 to 567) |
| 50 Mbit/s | Midway | cold | 305 (298 to 990) | 1,694 (1,220 to 1,925) |
| 50 Mbit/s | Midway | warm | 65 (47 to 110) | 249 (150 to 485) |
| 50 Mbit/s | the 39 days | cold | 432 (173 to 493) | 1,502 (1,230 to 1,680) |
| 50 Mbit/s | the 39 days | warm | 42 (38 to 54) | 264 (250 to 378) |
| 20 Mbit/s | Midway | cold | 601 | 2,953 |
| 20 Mbit/s | Midway | warm | 95 | 439 |
| 20 Mbit/s | the 39 days | cold | 506 | 2,864 |
| 20 Mbit/s | the 39 days | warm | 55 | 240 |

The cold times at a held rate are what the 4.2 MB takes at that rate plus a few hundred milliseconds of compile and begin.

## Beginning each game on the list

From a loaded page (files in the cache), the time of the page's `/begin` and `/config`: a new worker, the module compiled again, the pack read, the game begun and its file written. Median of 3 (low to high), ms.

| File | Seat | Begin (ms) |
| --- | --- | --- |
| `138_one_ship` (rung 1) | Allied | 752 (697 to 999) |
| `139_two_mouths` (rung 2) | Allied | 322 (316 to 691) |
| `140_men_then_food` (rung 3) | Allied | 524 (241 to 624) |
| `05c_eastern_solomons` | Allied | 312 (259 to 462) |
| `05e_eastern_solomons` | Japanese | 319 (263 to 330) |
| `03b_coral_sea_both_oilers_submarines` | Allied | 242 (233 to 271) |
| `03c_coral_sea_both_oilers_submarines` | Japanese | 210 (209 to 260) |
| `01b_midway_submarines` | Allied | 191 (155 to 235) |
| `01c_midway_submarines` | Japanese | 310 (188 to 434) |
| `02b_eastern_solomons_oilers_submarines` | Allied | 185 (166 to 232) |
| `02c_eastern_solomons_oilers_submarines` | Japanese | 253 (231 to 278) |
| `07b_slice_submarines` | Allied | 277 (155 to 363) |
| `07c_slice_submarines` | Japanese | 431 (199 to 505) |

All 13 begin in one second or less on every run. The order of the times is not the order of the games' sizes (the three rungs, the smallest games, are the slowest here): each begin pays the module's compile again and the machine's load moved between the runs, so the figures cannot say which is which.

## The 39 days: a day

Median of 3 runs of the workload above, ms. "Page" is the page's door with the game kept after every call; "module" is the same calls to the module in the site's own worker; "native" is the `door` program.

| | Page | Module alone | Native `door` |
| --- | --- | --- | --- |
| Day 1 resolved (early) | 5.2 (5.0 to 28.6) | 3.6 (3.4 to 4.2) | 4.2 (3.8 to 4.8) |
| Day 12 resolved | 5.4 (5.0 to 8.8) | 3.6 (3.0 to 7.8) | 2.9 (2.8 to 3.3) |
| Days 30 to 39, each run's median | 16.0 (14.2 to 17.7) | 12.5 (12.3 to 13.1) | 14.3 (13.2 to 17.5) |
| The slowest day of a run | 33 (20 to 45) | 17 (17 to 20) | 22 (19 to 59) |
| The 39 days, all of them | 433 (374 to 591) | 286 (282 to 361) | 382 (331 to 463) |
| A quiet week by `run` (7 days in 2 calls: the first stops after one day, a plan waiting for something) | 47 (44 to 50) | 43 (42 to 49) | 33 (31 to 35) |

The module is not slower than the native program on a day; the page adds the keeping of the game after each call (about 4 ms a day). No day of any run took more than 45 ms in the page.

`sim-cli time` (the `web` profile; `--repeats 3 --games 2 --days 5`) on `data/scenarios/07_full_slice.toml`, which holds no orders of the commander's, beside: one day 168 us early (day 2) and 223 us late (day 13); a day's staff decisions 3 us (Allied) and 2 us (Japanese), longest 11 us; a quiet week 895 us from the start, 832 us from day 1 and 3.39 ms from day 12. That is another workload (no commander's intents to play, no JSON, no door), so it is not the native column above; the door columns are the ones that compare the module with the native program on the same calls.

## A kept game taken up after a reload (stage 5)

The game played to the day named, the page closed and opened again (files in the cache), then the page's `/kept`, `/take` and `/config`, and a read of the briefing that the clock stands at the day it was cut (it did, in every run). "Take" is the time of those calls; "from navigation" adds the page's load. Median of 3 (low to high), ms.

| Cut at | Take | From navigation | With one dry run of the standard size kept: take | From navigation |
| --- | --- | --- | --- | --- |
| day 10 | 256 (189 to 394) | 427 (370 to 574) | 558 (550 to 595) | 758 (748 to 928) |
| day 20 | 373 (345 to 441) | 555 (509 to 650) | 609 (565 to 801) | 821 (767 to 958) |
| day 39 | 506 (456 to 534) | 776 (692 to 863) | 860 (813 to 910) | 1,083 (976 to 1,265) |

A kept game plays every call again (ruling 33), and a dry run is not a read, so a dry run kept is played again: here the standard size adds 0.3 to 0.4 s, which is its own time (next section). The as-built's remark that a standard dry run takes about 44 s natively and so a reload could take that long is not what this build does: that figure was the designer's timing of Nov 27, 2026, before decision 0244's store of fields (see the end of the next section).

What a game with more dry runs kept takes to be taken up was not measured; it is the take above and each kept dry run's own time, since each is played again. By the next section's figures a dry run of the full size is 2 to 5.5 s, so about a dozen of them kept in one game bring a reload to a minute, the mark.

## A dry run on the 39 days

The tool `trial` of intent 1, from the evening before day 1 with the two orders given and no leave, and from day 20 (19 days played, leave given). Median of 3 (low to high), ms; the page and the native `door`, one after the other in each run.

| From | Size | Page | Native `door` | Page / native |
| --- | --- | --- | --- | --- |
| evening before day 1 | small | 249 (180 to 364) | 173 (166 to 183) | 1.4 |
| evening before day 1 | standard | 929 (911 to 949) | 1,006 (964 to 1,022) | 0.9 |
| evening before day 1 | full | 5,453 (5,416 to 5,485) | 7,732 (7,194 to 7,963) | 0.7 |
| day 20 | small | 97 (90 to 101) | 96 (94 to 131) | 1.0 |
| day 20 | standard | 323 (306 to **506,835**) | 346 (320 to 370) | 0.9 |
| day 20 | full | 2,072 (2,039 to 2,406) | 2,468 (2,020 to 2,662) | 0.8 |

**One run in the table is a stall.** One of the three page runs of the standard size from day 20 took 506,835 ms (8.4 minutes) where the other two took 306 and 323 ms. The cause was not found: the same case run again 10 times gave 317 ms in the middle (301 to 352) in the page and 302 ms (253 to 598) natively, and no other run of any section stalled. The machine's load was 85 to 350 throughout. It is reported and not dropped; the median does not show it. Whether it came from the machine or from the browser's worker was not settled. The clock of this figure is the harness's, round its call to the page (above), so the 8.4 minutes lie somewhere among the harness, the DevTools socket, the page, the write of the game file and the worker; the call did answer, and the answer was a dry run's. The architect's ruling on it, and the one look it is given, are in `docs/decisions/as-built/0229-a-build-for-the-browser.md`, "Stage 6 read".

`sim-cli time` on `data/scenarios/stage-3-proof/07a_slice.toml` (one run each) beside: a trial of the Allied side from the evening before day 1 at 95 ms, 508 ms and 3,390 ms, and from the evening of day 20 at 85, 441 and 3,046 ms (small, standard, full); a seat's trial (the path of the tool `trial`, decision 0178) 122, 550 and 4,098 ms, and 240, 1,323 and 6,596 ms with the second trial compared; a window of three dates 109 ms (small), 1,103 ms (standard), 10,494 ms (full).

The browser's build runs a dry run at the speed of the native program (0.7 to 1.4 times its time on the same calls). The "about 44 seconds natively" of the as-built (a standard dry run on the 39 days) is not what this build gives: the standard size is 0.9 s from the evening before day 1 and 0.3 s from day 20, in the page and natively, with decision 0244 merged. Where the 44 s came from (the architect, Nov 30, 2026): it is the designer's own timing on Nov 27, 2026, on this kind of machine, of `scripts/time-table-dry-run.py`, a written plan played beside the staff's, before decision 0244 kept the fields of distances; the same script took 228 s in a container before the store and 1.8 s after it (`docs/decisions/as-built/0232-a-plan-the-commander-writes.md`, "The line of time, set again"). The figure was already two days stale when the amendment of Nov 29 quoted it. No mark is proposed for a dry run in ruling 39; these are the figures to set one from.

## Memory at the end of the 39 days (decision 0244, ruling 38)

The module's linear memory is read in the site's own worker through its `memory` export (it only grows, so it is a high-water mark), and the browser's resident memory with `ps` over every process the harness's browser started, summed and the largest one, half a second after the call. Median of 3 (low to high); the module's figures were the same in all three runs. The worker's JavaScript heap is not reported: `performance.memory` gives nothing in a worker in this browser.

| At | Module's memory | Browser, all processes | Browser, largest process |
| --- | --- | --- | --- |
| a blank page of the harness | | 793 MB (773 to 959) | 198 MB |
| the module loaded, no game | 9.2 MB (8.75 MiB) | | |
| a game begun (the 39 days) | 13.0 MB (12.4 MiB) | | |
| **the end of the 39 days** (the two orders, leave given, 39 `end_day`) | **29.2 MB (27.8 MiB)** | **1,268 MB** (1,206 to 1,292) | 328 MB (328 to 348) |
| after a dry run, small, in a game of its own | 39.1 MB | 1,270 MB | 331 MB |
| after a dry run, standard | 93.1 MB | 1,349 MB | 388 MB |
| after a dry run, full | 410.1 MB (391 MiB) | 1,652 MB (1,357 to 1,658) | 690 MB (543 to 705) |

The target's memory stops at 4 GB (decision 0229, ruling 7 and "The stack and memory"); the most a game of the 39 days takes here is the full dry run's 410 MB, a tenth of it. The record asks for the browser's memory before and after decision 0244's store of fields; **the "before" was not measured** (it needs a build of the commit before that decision's step 1, whose module and pack differ from this one's), so only the figure with the store is here. The 29.2 MB at the end of the 39 days holds the store of fields; it is not separately seen.

## The machine's load

`uptime` at the start and the end of each section (load averages over 1, 5 and 15 minutes). The sections ran one after another in one command, `sim-cli time` apart. The run of the opening section is the last one made (the cold rows were taken again with a browser for each, after a fault in the first way of making them was found); the other sections are of one run.

| Section | Start | End |
| --- | --- | --- |
| opening | 349 / 206 / 166 | 249 / 208 / 172 |
| beginning each game | 216 / 177 / 140 | 245 / 188 / 145 |
| the 39 days | 245 / 188 / 145 | 218 / 184 / 144 |
| kept games | 218 / 184 / 144 | 158 / 173 / 142 |
| dry runs (with the stall of 8.4 minutes in it) | 158 / 173 / 142 | 85 / 133 / 139 |
| memory | 85 / 133 / 139 | 157 / 144 / 143 |
| `sim-cli time` | 140 / 180 / 132 | 131 / 173 / 131 |

## What is not here

- Safari and Firefox, and Chrome with a window on screen (these runs were headless). Statement 16, by hand, is the designer's.
- Memory before decision 0244's store of fields.
- A game played by a person: the reads of a page at every stop, the drawing of the map and the screen are not in these figures; the time of a click is the time of a call of the door.
- A host's own caching, compression and latency: the connection rows are the harness's server held to a rate, with no latency.
- The cause of the one stall.
- A dry run on Midway, the Coral Sea or the five days, and a written plan played beside the staff's.
- A game with many dry runs kept, taken up.
- The game on the map from Papua to Midway (decision 0242), which is not on the list yet: these figures are the present map's.
- `time.html` and timings in `check.mjs`: not built. The harness is `scripts/web/speed/speed.mjs` (`node scripts/web/speed/speed.mjs all 3` after `sh scripts/web/build.sh`, from the top of the repository; it needs Chrome, set by `CHROME` where it is not in `/Applications`, and Node 22 or later, and installs nothing).
