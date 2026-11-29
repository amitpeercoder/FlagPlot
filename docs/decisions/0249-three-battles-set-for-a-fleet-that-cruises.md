# 0249: Three battles set for a fleet that cruises

Status: a plan by the architect, first written on Nov 29, 2026 and found unsound by an independent review that day ("The first draft and its review", at the end). Written again on Nov 30, 2026 on the designer's word of Nov 29 and on decision 0250. Class 3 (decision 0233): it changes two scenarios for play. The second draft is not yet reviewed. Nothing is built.

Summary: Decision 0247 has the staff cruise, and decision 0250 has a carrier force search for carriers. With both, the three scenarios for play are set so each is a contest fought by both sides. The Coral Sea opens an evening earlier, at 1800 on 4 May, over six days, with each force where the rows put it. The Eastern Solomons opens at 1800 on 23 August over four days, its Japanese carriers where a row puts them, and loses the two objectives on Lunga's airfield that no game ever moves. Midway is not changed. Measured on a prototype of both rules: 408 to 592, 442 to 558 and 569 to 431.

Standing: A plan by the architect, Nov 30, 2026; a first draft was found unsound on review and this is the second; not yet reviewed again; nothing built

## Why

Measured over seeds 1 to 1,000, staff against staff, the winner by the sign of `allied_margin` (decision 0187: neither side wins more than 650):

| Scenario for play | Today's engine | With decision 0247 | With 0247 and 0250 | With both, and this plan |
| --- | --- | --- | --- | --- |
| The Coral Sea (0188) | 677 to 323 | 187 to 813 | not run on the present file | 408 to 592 |
| Midway (0198) | 429 to 571 | 582 to 418 | 569 to 431 | unchanged |
| The Eastern Solomons over five days (0184) | 827 to 172 | 740 to 260 | 693 to 307 | 442 to 558 |

Two were outside the band on today's engine, unmeasured since the rules of strikes last changed.

- **The Coral Sea is laid out for a sprint.** It opens at 1800 on 5 May with every force 20 to 43 hours at cruise from its hex. At cruise the Allied carriers strike nothing on the first day and the support group reaches the Jomard waters after the convoy has passed; the convoy lands in 788 games against 269. Twelve trials of a search, a station and a speed order on the present opening reached 297 to 703 at best. The present starts are placeholders, not rows.
- **The Eastern Solomons rests on ten points nobody can move.** With both rules the Allied side takes 10 points for Lunga's airfield open in every one of 1,000 games and the Japanese side takes 0 for shutting it; the convoy lands in 993 to 998. What is left is the carrier and air exchange, which the Allied side wins 23.9 points to 11.5. Its first day, 23 August, has no carrier strike on any engine.

## The designer's word

Asked on Nov 29, 2026 whether the Coral Sea may open an evening earlier, the designer answered: "Make any change you deem reasonable so that a scenario is both fun and challenging to play." Decision 0187's rule 20 keeps a scenario's length out of the means of balancing, and its rule 4 allows the forces or their starts only on his word. This is that word, for scenarios for play, and this plan uses it for the length and the starts of two of them. Each change below has its reason from the mission or from a row; none is an order to a side.

Guard one (decision 0187): the architect had seen the runs before choosing, for every change here, and the trials not chosen are listed under "What was tried".

## The plan

### The Coral Sea

1. **The game opens at 1800 on 4 May 1942 (zone -11) and runs six days,** to the same last day, 10 May. Day 1 is 5 May. Reason: at cruise the forces need the evening and night of 4 May to be where the battle found them; the record has them steaming it.
2. **Starts.** Each is worked by the architect from the rows before the build, in scenario 105's doc comment. A start that is on a row is cited; one that is drawn between rows stays marked PLACEHOLDER (a position is never an estimate: data rules, decision 0207).

| Force | Start | From |
| --- | --- | --- |
| Task Force 17, both carriers | (-1,-1) | engagement position 565 (0700 on 4 May by a zone -10 clock, off Guadalcanal); it stayed there through the strikes on Tulagi, the last aircraft landing at 1702 by that clock (event 2477), which is 1802 |
| The support group, and the Allied fuelling group of files 02 and 03 | (-5,5), placeholder | drawn between position 17264 (Task Force 11 at 0800 on 4 May) and position 567 (the forces joined at 0816 on 5 May); ship facts 14380 and 3369 for Neosho |
| The Striking Force, and its fuelling group | (2,-9), placeholder | drawn between position 17280 (0820 on 3 May, some 630 to 650 miles north-west of Tulagi; not settled, and either figure gives this hex) and event 2480 (1900 on 5 May, off San Cristobal). Ship fact 3503 has it fuelling from 0500 on 4 May and event 2472 ferrying fighters that morning, so the track was not straight |
| The Main Force | (-2,-8), Shortland, placeholder | as the present file; ship fact 3496 has the tanker Iro there from 4 May and event 2479 has Shoho heading south on 5 May |
| The convoy | (-5,-13), Rabaul, stopped | event 2478: it sailed at 1600 on 4 May by a zone -9 clock, which is 1800 |

3. **Lexington is with Yorktown from the opening,** though she joined on the morning of 5 May: the game has one Task Force 17. Named below.
4. **No order, station, objective, point or level changes.** The day-numbered data moves with the opening: the horizon's reason, the submarines' `leave_day` and comments in the table's copies, each file's name and comments, the briefing, the directives and `table/scenarios.json`.

Measured (the rule's engine with decision 0250's prototype): **408 to 592.** Both sides strike on the first day in most games. With decision 0247 alone the same file gives 518 to 482; the both-oilers file reads the same.

### The Eastern Solomons

5. **The game opens at 1800 on 23 August and runs four days,** 24 to 27 August. Reason: 23 August has no carrier strike in any game on any engine; the battle is the 24th.
6. **Both Japanese carrier forces start at (9,-13).** Engagement position 414 has the carrier force there at 1625 on 23 August, and position 448 has its vanguard at (10,-12) at 1800 by the Japanese clock; Ryujo was with the main body until 0200 on the 24th (events 435 and 374). The present starts were worked back from noon of the 24th at 17 and 20 knots (decision 0031, rule 5).
7. **The two objectives on Lunga's airfield are taken out:** the Allied side's for the airfield open and the Japanese side's for it shut. Reason, written before the run that uses it is read: neither staff moves it in any of 1,000 games, so it is ten points given and not a thing to fight for. Every other objective stands at its points.
8. **Wasp stays out,** as the file has her: she left to fuel at 1830 on 23 August (events 141 and 142).

Measured: **442 to 558.** Enterprise is sunk in 306 games, Saratoga in 60, Ryujo in 782, Shokaku in 194, Zuikaku in 204. The Allied side strikes at ships in every game and the Japanese in 726.

### Midway

9. **Nothing changes.** With decision 0247 alone it is inside the band, and guard two says nothing more is adjusted. Decision 0250 gives its carrier fight back to both sides (the Japanese strike in 374 games against 1) and leaves it at 569 to 431.

### For all three

10. **The band is read again on the built files,** on the commit that carries both rules: file a of each, each oilers file, and the files the table plays (the table-hunger and table-boats copies). The counts go in the as-built note with every trial's. A file outside 650 is not merged.
11. **Every statement this moves is restated by the architect before the build,** in scenarios 103, 105 and 114 and wherever else a test states a figure of these files. The pins and digests that read them are remade in the pull request the architect reads. The tests known to read these files, beyond those three: scenarios 104, 106, 119, 120, 121, 123 and 130 part f; the three games files of the boats; `estimates_never_evidence`, `scenarios_built_on_another`, `five_days_first_run`, `store_of_distances`; `sim-agent`'s `aircraft_fire`; `sim-cli`'s `door` and `pack_from_source`. The developer lists any other before changing a file.
12. **Order of work.** Decision 0247's build, then decision 0250 on it, then this plan on that, each a pull request stacked on the one before with its own as-built note; they are merged back to back so that `main` never has the rules without the battles.
13. **Guard three,** four games between agents on each, is owed again for all three before any is called balanced. `docs/open-work.md` keeps it.

## The rule card

No rule is added, changed or removed, and the rulebook does not change. Two scenarios' base files, the copies built on them, the table's lists and directives, and the tests' statements.

## What was tried

On decision 0247's engine, 1,000 games each, Allied to Japanese:

- **The Coral Sea on its present opening:** unchanged 187; the support group at 20 knots 280; Task Force 17's station at (-9,3) 120; both 175; a search all round at 200 miles 146; the same at 397 miles 138; the north half 194; the north half and the support group at 20 knots 297; all round with the carriers kept at their start 68, or at (-7,4) 112; two further mixes 140 and 252.
- **The Coral Sea opened on 4 May:** Task Force 17 and the support group at (-2,2) 512 (the first draft's start, wrong by a clock); both at (-5,5) 545; with searches added 481 and 505; the starts of this plan 518, and 408 with decision 0250.
- **The Eastern Solomons, with decision 0250:** unchanged 693; the airfield objectives out 393; a bombardment force from Taivu 666; opened on 23 August over four days 781; that and the objectives out 442 (this plan); the bombardment and the objectives out 388; three days and the objectives out 309.
- **Search orders in the file** (the first draft): Midway 570, the Eastern Solomons 632 with one side's and 699 with both sides'. Withdrawn; see decision 0250.

## Named weaknesses

- **The Coral Sea's carrier fight leans Japanese.** Lexington is sunk in about 300 games and the Japanese fleet carriers in under 10: Task Force 17's half circle, centred on Rabaul and the convoy's waters, seldom holds the Striking Force. The Allied side wins by stopping the landing.
- **Lexington starts with Yorktown,** and three of the Coral Sea's five starts are drawn between rows.
- **The Eastern Solomons' convoy lands in 997 games of 1,000 under every trial.** The Allied mission says to stop it and the staff cannot. Not mended here.
- **Its last day is quiet:** under half the games have a strike on 27 August.
- **Lunga's airfield no longer scores,** though holding it is the campaign's point. It returns when a side can move it.

## The first draft and its review

The first draft (Nov 29, 2026) set each battle by one change from a fact row: the Coral Sea's earlier opening, and a search order in the file for the Japanese side at Midway and in the Eastern Solomons. An independent review found, and the architect checked against decision 0187 and accepted:

- an order to a side the engine plays, chosen after a run, is not a means of balancing (rule 20), and neither is a scenario's length;
- Midway was inside the band with the rule alone, where nothing more is adjusted (guard two);
- the searches were a fault of the staff's doctrine that an order would hide, and with both sides given their recorded searches the Eastern Solomons read 699 to 301;
- the Coral Sea's starts misread a clock by an hour and put four of the support group's ships on the wrong track;
- the list of what a sixth day touches, and of the tests that read these files, was far from complete;
- a standing order in a pairing file breaks what those files say of themselves (decisions 0184, 0185, 0198 and 0245).

The second draft answers them by decision 0250 for the search, the designer's word for the length and the starts, and the lists of rules 4 and 11.
