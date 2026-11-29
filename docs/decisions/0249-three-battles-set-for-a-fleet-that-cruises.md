# 0249: The Coral Sea set for a fleet that cruises

Status: a plan by the architect. A first draft (Nov 29, 2026) and a second (Nov 30) were each read by an independent review and found unsound in part; this is the third, amended from both ("The drafts and their reviews", at the end). Class 3 (decision 0233): it changes a scenario for play. Nothing is built.

Summary: Decision 0247 has the staff cruise, and decision 0250 has a carrier force search for carriers. With both, Midway is a contest fought by both sides and is not changed. The Coral Sea is not: it was laid out for forces that sprint. It opens an evening earlier, at 1800 on 4 May, over six days, with each force where the rows put it; measured on a prototype of both rules it gives 415 to 585. The Eastern Solomons over five days stays as it is, at 693 to 307, outside the band as it is today at 827, and is named open work. The three decisions are built and merged as one pull request.

Standing: A plan by the architect, Nov 30, 2026; the third draft, amended from two independent reviews; the designer's word given on Nov 29, 2026; nothing built

## Why

Measured over seeds 1 to 1,000, staff against staff, the winner by the sign of `allied_margin` (decision 0187: neither side wins more than 650):

| Scenario for play | Today's engine | With decision 0247 | With 0247 and 0250 | With both, and this plan |
| --- | --- | --- | --- | --- |
| The Coral Sea (0188) | 677 to 323 | 187 to 813 | not run on the present file | 415 to 585 |
| Midway (0198) | 429 to 571 | 582 to 418 | 569 to 431 | unchanged |
| The Eastern Solomons over five days (0184) | 827 to 172 | 740 to 260 | 693 to 307 | unchanged |

The Coral Sea opens at 1800 on 5 May with every force 20 to 43 hours at cruise from its hex. At cruise the Allied carriers strike nothing on the first day and the support group reaches the Jomard waters after the convoy has passed; the convoy lands in 788 games against 269. Twelve trials of a search, a station and a speed order on the present opening reached 297 to 703 at best. The present starts are placeholders, not rows.

## The designer's word

Asked on Nov 29, 2026 whether the Coral Sea may open an evening earlier, the designer answered: "Make any change you deem reasonable so that a scenario is both fun and challenging to play." Decision 0187's rule 20 keeps a scenario's length out of the means of balancing, and its rule 4 allows the forces or their starts only on his word. This is that word for the Coral Sea, which was the question put, and this plan uses it for nothing else.

Guard one (decision 0187): the architect had seen the runs before choosing; every trial is listed under "What was tried".

## The plan

1. **The game opens at 1800 on 4 May 1942 (zone -11) and runs six days,** to the same last day, 10 May. Day 1 is 5 May. Reason: at cruise the forces need the evening and night of 4 May to be where the battle found them, and the record has them steaming it.
2. **Starts.** Each is worked by the architect from the rows before the build, in scenario 105's doc comment. A start on a row is cited; one drawn between rows, or put with another force, stays marked PLACEHOLDER (a position is never an estimate: data rules, decision 0207).

| Force | Start | From |
| --- | --- | --- |
| Task Force 17, both carriers | (-1,-1) | engagement position 565 (0700 on 4 May by a zone -10 clock, off Guadalcanal); it stayed there through the strikes on Tulagi, the last aircraft landing at 1702 by that clock (event 2477), which is 1802 |
| The support group | (-1,-1), placeholder | no one hex fits its five ships. Perkins and Walke screened Yorktown on 4 May (ship facts 3350 and 3375); Chicago "covered the 4 May Tulagi strike" (ship fact 994); Australia and Hobart joined only on the morning of 5 May (position 567). It starts with Task Force 17 |
| The Allied fuelling group of files 02 and 03 | (-5,5), placeholder | Neosho was sent to the rendezvous of 4 May (ship facts 14380 and 3369); drawn between position 17264 (Task Force 11 at 0800 on 4 May) and position 567 |
| The Striking Force, and its fuelling group | (2,-9), placeholder | drawn between position 17280 (0820 on 3 May, some 630 to 650 miles north-west of Tulagi; not settled, and either figure gives this hex) and event 2480 (1900 on 5 May, off San Cristobal). Ship fact 3503 has it fuelling from 0500 on 4 May and event 2472 ferrying fighters that morning, so the track was not straight |
| The Main Force | (-2,-8), Shortland, placeholder | as the present file; ship fact 3496 has the tanker Iro there from 4 May and event 2479 has Shoho heading south on 5 May |
| The convoy | (-5,-13), Rabaul, stopped | event 2478: it sailed at 1600 on 4 May by a zone -9 clock, which is 1800 |

3. **Lexington is with Yorktown from the opening,** though she joined on the morning of 5 May: the game has one Task Force 17. Named below.
4. **No order, station, objective, point or level changes.** The day-numbered data moves with the opening and the developer lists every place before changing one: the horizon's reason (30 days to Midway becomes 31), the submarines' `leave_day` and the comments on their days in the table's copies, each file's name and comments, the briefing, the two directives and `table/scenarios.json` (dates, days, start).
5. **Midway is not changed.** With decision 0247 alone it is inside the band, and guard two says nothing more is adjusted.
6. **The Eastern Solomons over five days is not changed.** It is outside the band on today's engine and stays outside with both rules, by less. `docs/open-work.md` names it, with what was found: ten points for Lunga's airfield that no game moves, a convoy that lands in 997 games of 1,000, a first day with no carrier strike, and Japanese carriers that search with three to five floatplanes. It gets a plan of its own.
7. **The band is read again on the built files,** on the commit that carries both rules: for the Coral Sea and for Midway, file a, each oilers file, and the files the table plays (the table-hunger and table-boats copies). The counts go in the as-built note. A Coral Sea file outside 650 is not merged.
8. **Every statement this moves is restated by the architect before the build,** in scenario 105 and wherever else a test states a figure of the Coral Sea's files; pins and digests are remade in the pull request the architect reads. Known to read them: scenarios 104, 106, 119, 120, 121, 123 and 130 part f; the boats' games file for the Coral Sea and `tests/common/boats_in_a_game.rs`; `estimates_never_evidence`, `scenarios_built_on_another`, `store_of_distances`; `sim-agent`'s `aircraft_fire`; `sim-cli`'s `door` and `pack_from_source`; `table/check_screen.py`; `scripts/0220-count/run.sh`.
9. **One pull request carries decisions 0247, 0250 and this one,** each with its own as-built note, so that no commit on `main` has the rules without the Coral Sea set for them.
10. **Guard three,** four games between agents, is owed again for the Coral Sea and Midway. `docs/open-work.md` keeps it.

Measured (decision 0247's build at 70707c6f with decision 0250's rule as written, 1,000 games): **415 to 585.** Yorktown is sunk in 231 games, Lexington in 297, Shoho in 790, Shokaku and Zuikaku in 20 each; the convoy lands in 438; the Allied side strikes at ships in 943 games and the Japanese in 1,000, both from the first day. With decision 0247 alone the same file gives 417 to 583, and the both-oilers file 418 to 582.

## The rule card

No rule is added, changed or removed, and the rulebook does not change. One scenario's base files, the copies built on them, the table's list and directives, and the tests' statements.

## What was tried

On decision 0247's engine, 1,000 games each, Allied to Japanese:

- **The Coral Sea on its present opening:** unchanged 187; the support group at 20 knots 280; Task Force 17's station at (-9,3) 120; both 175; a search all round at 200 miles 146; the same at 397 miles 138; the north half 194; the north half and the support group at 20 knots 297; all round with the carriers kept at their start 68, or at (-7,4) 112; two further mixes 140 and 252.
- **The Coral Sea opened on 4 May:** Task Force 17 and the support group at (-2,2) 512 (the first draft's start, wrong by a clock); both at (-5,5) 545; with searches added 481 and 505; the support group at (-5,5) 518, and 409 with decision 0250; the starts of this plan 417, and 415 with decision 0250.
- **The Eastern Solomons, with decision 0250** (none taken up): unchanged 693; the airfield objectives out 393; a bombardment force from Taivu 666; opened on 23 August over four days 781; that and the objectives out 442; the bombardment and the objectives out 388; three days and the objectives out 309.
- **Search orders in the file** (the first draft): Midway 570, the Eastern Solomons 632 with one side's and 699 with both sides'. Withdrawn; see decision 0250.

## Named weaknesses

- **The carrier fight leans Japanese.** Lexington is sunk in about 300 games and each Japanese fleet carrier in 20: Task Force 17's half circle, centred on Rabaul and the convoy's waters, seldom holds the Striking Force. The Allied side wins by stopping the landing.
- **Lexington starts with Yorktown, and Australia and Hobart with them.** Four of the six starts are placeholders.
- **The result is sensitive to the support group's start:** 518 with decision 0247 alone from (-5,5), 417 from (-1,-1).

## The drafts and their reviews

The first draft (Nov 29, 2026) set each battle by one change from a fact row: the Coral Sea's earlier opening, and a search order in the file for the Japanese side at Midway and in the Eastern Solomons. An independent review found, and the architect checked against decision 0187 and accepted:

- an order to a side the engine plays, chosen after a run, is not a means of balancing (rule 20), and neither is a scenario's length;
- Midway was inside the band with the rule alone, where nothing more is adjusted (guard two);
- the searches were a fault of the staff's doctrine that an order would hide, and with both sides given their recorded searches the Eastern Solomons read 699 to 301;
- the Coral Sea's starts misread a clock by an hour and put four of the support group's ships on the wrong track;
- the list of what a sixth day touches, and of the tests that read these files, was far from complete;
- a standing order in a pairing file breaks what those files say of themselves (decisions 0184, 0185, 0198 and 0245).

The second draft answers them by decision 0250 for the search, the designer's word for the length and the starts, and the lists of rules 4 and 11.

The second draft (Nov 30, 2026) answered those by decision 0250 and the designer's word, and went on to re-set the Eastern Solomons: four days from 23 August, its Japanese carriers moved, and the two objectives on Lunga's airfield taken out. A second review found, and the architect accepted:

- taking out the airfield objectives goes against decision 0187's rule 13, which keeps "Lunga shut" as an aim of the mission, was one-sided beside the landing's points, which are as fixed, and was chosen from runs already inside the band;
- the designer's word answered a question on the Coral Sea, and was stretched to another scenario's length and objectives;
- the support group was drawn on Task Force 11's track, where none of its ships was;
- the lists of what the changes touch were still short, and three pull requests merged in turn leave `main` out of balance between them.

This draft takes the Eastern Solomons out, starts the support group with Task Force 17, and puts the three decisions in one pull request.
