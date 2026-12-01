# 0249, as built: The Coral Sea set for a fleet that cruises

Built on Nov 30, 2026 from the plan of `docs/decisions/0249-three-battles-set-for-a-fleet-that-cruises.md` (third draft), on the designer's word of Nov 29, 2026. This page says what was built, the starts, every place a day number moved and every place found and left, what moved, and the bands. Midway and the Eastern Solomons over five days are not changed by the plan.

## What was built

The Coral Sea opens at 1800 on 4 May 1942 and runs six days, to the same last day, 10 May: day 1 is 5 May and day 6 is 10 May. Each start is as the plan's table has it; a start on a row cites it, and one drawn between rows or put with another force stays marked PLACEHOLDER (a position is never an estimate).

| Force | Before | Now | From |
| --- | --- | --- | --- |
| Task Force 17, both carriers | (-3,5) | (-1,-1) | engagement position 565 (0700 on 4 May by a zone -10 clock, off Guadalcanal); it stayed there through the strikes on Tulagi, the last aircraft landing at 1702 by that clock (event 2477), 1802 here |
| The support group | (-3,5) | (-1,-1), placeholder | no one hex fits its five ships (ship facts 3350, 3375 and 994; position 567) |
| The Allied fuelling group (files 02 and 03) | (-3,5) | (-5,5), placeholder | Neosho was sent to the rendezvous of 4 May (ship facts 14380 and 3369), between position 17264 and position 567 |
| The Striking Force and its fuelling group (file 03) | (4,-2) | (2,-9), placeholder | between position 17280 and event 2480; ship fact 3503 and event 2472 put it at work on 4 May |
| The Main Force | (-2,-8) | (-2,-8), placeholder | as before (Shortland; ship fact 3496, event 2479) |
| The convoy | (-8,-9) | (-5,-13), Rabaul, stopped | event 2478: it sailed at 1600 on 4 May by a zone -9 clock, 1800 here, which is the opening |

Lexington is with Yorktown from the opening, though she joined on the morning of 5 May: the game has one Task Force 17. No order, station, objective, point or level changes.

## Every place a day number moved

- `data/scenarios/coral-sea/base_coral_sea.toml`: `days = 6`; the name and header ("5 to 10 May", "begins at 1800 on 4 May ... day 1 is 5 May and day 6 is 10 May"); the starts above, each with its rows; `horizon_days` 30 to 31, with its comment ("Midway was fought 31 days after the game begins", 1800 on 4 May to 4 June); "inside five days" to "six days". `base_coral_sea_oilers.toml` and `base_coral_sea_both_oilers.toml`: the same header and name, and their fuelling groups' starts. The twelve files `01a` to `03d`: their names ("5 to 10 May 1942").
- `data/scenarios/table-boats/03a` to `03d` (coral sea with submarines): the title; RO-33's `leave_day` 5 to 6 (10 May is day 6) and her comment; the comments on S-42's rows ("the day before the game" is now "the game's first day").
- `table/scenarios.json` (dates "5 to 10 May 1942", days 6, start 1942-05-05) and `table/directives/coral_sea_allied.json` and `coral_sea_japanese.json` (the notes).
- `docs/decisions/0227-boats-in-every-game-for-play.md`: the table's cell for RO-33, "6 (10 May: day 6 since decision 0249 opened the game on 4 May)".
- **Found and left:** `table/check_screen.py` (no Coral Sea day number); `scripts/0220-count/run.sh` (names files only); the table-hunger copies `03b` to `03d` (they inherit the bases and say nothing of days); the Japanese directive's "RO-33 leaves her area on 10 May" (a date, still right); the stations' row dates in file a's comments ("a row gives it at 2400 on 6 May", "Deboyne on 6 May"): the rows are unchanged and only the game's days moved, so TF3 reaches its station (-4,1) in the afternoon of day 1 and TF4 its (-10,-2) about 31 hours before the row's moment.

## What moved

Scenario 105: the statements on the days, the starts, the convoy's passage (652 nm from Rabaul, 100.31 hours, 2218 on 8 May, the night pulse of day 5) and the horizon (31), and the distances from the new Allied start (280, 485 and 708 nm; (-12,1) is 406 nm). Scenario 120's statement 7 (the fuelling group at (-5,5), 212 nm from Task Force 17) and 8 (the test puts Neosho's force in Task Force 17's hex, (-1,-1), so that every number stands), 121's statement 14 (the Japanese group with the Striking Force at (2,-9)), the boats' RO-33 leave day, and the run baselines, pins and saves of the Coral Sea. The Japanese staff's reasons still name the row stations and the force now reaches them early.

## The bands, as measured

Staff against staff, 1,000 seeds (1 to 1000), the winner by the sign of the Allied margin (decision 0187: neither side wins more than 650), on the final commit of this branch (the merge of `origin/main` at d4c99ad9, release build). Allied to Japanese:

| File | Allied | Japanese | Levels: decisive defeat, major, minor, stalemate, minor victory, major, decisive |
| --- | --- | --- | --- |
| The Coral Sea, `coral-sea/01a` | 427 | 573 | 365, 67, 67, 183, 187, 110, 21 |
| The Coral Sea with her oiler, `02a` | 427 | 573 | the same |
| The Coral Sea with both oilers, `03a` | 430 | 570 | 364, 63, 72, 186, 179, 114, 22 |
| The Coral Sea with submarines, `table-boats/03a` | 430 | 570 | as `03a` |
| Midway, `midway/01a` | 580 | 420 | 81, 115, 146, 198, 174, 48, 238 |
| Midway with submarines, `table-boats/01a` | 580 | 420 | as `01a` |
| The Eastern Solomons over five days, `five-days/01a` | 693 | 307 | 34, 82, 103, 170, 151, 219, 241 |
| The second proof's Eastern Solomons, `second-proof/05a` | 661 | 201 (138 stalemates) | 0, 25, 146, 290, 121, 403, 15; the Allied strike on in 823 games and the Japanese in 760 |

Measured again on Dec 1, 2026 on the merge commit with decision 0248's build merged between the two measurements (release build, seeds 1 to 1000, the same files): every count is the one in the table above, to the game. The Coral Sea `01a` read 427 to 573 (365, 67, 67, 183, 187, 110, 21), `03a` 430 to 570 (364, 63, 72, 186, 179, 114, 22), Midway `01a` 580 to 420 (81, 115, 146, 198, 174, 48, 238), the five days `01a` 693 to 307 (34, 82, 103, 170, 151, 219, 241), and the second proof `05a` 661 to 201 with 138 stalemates (0, 25, 146, 290, 121, 403, 15), the Allied strike on in 823 games and the Japanese in 760 (games with any launch for a strike by a group of the side). Decision 0248's build moved no game of these files, as its own note said it would not.

At 3106a566, before the wording mends and the chase's fuel rule for a force with no home port, the Coral Sea read 415 to 585 and 418 to 582 and Midway 569 to 431; the five days read 693 to 307 then as now. **Every Coral Sea and Midway file is inside 650.** The table's copies in `table-hunger` have no staff-against-staff file (b, c, d only), so they are not measured; the table-boats files a are.

**The five days at 693 to 307 is outside the band,** as it is today at 827 (the plan, rule 6): it gets a plan of its own and is named in `docs/open-work.md`.

## What the plan owed and this build did not do

Guard three (four games between agents, owed again for the Coral Sea and Midway) is in `docs/open-work.md`. Pins and digests of the Coral Sea files were remade in this pull request (decisions 0247 and 0250's notes list them).
