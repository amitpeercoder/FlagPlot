# 0249: Three battles set for a fleet that cruises

Status: a plan by the architect, written on Nov 29, 2026 on the designer's ruling of that day ("Keep 'cruise unless chasing'", and re-tune the battles to it). Class 3 (decision 0233): it changes three scenarios for play. Read by an independent review on Nov 29, 2026, which found it unsound against decision 0187 (see "The review", at the end). It is withdrawn as written and is being written again. Nothing is built.

Summary: Decision 0247's rule, built and not yet merged, takes the three scenarios for play outside or across the guard of decision 0187, because each was laid out for carrier forces that sprint to their hexes. Each is set again from fact rows and from nothing else: the Coral Sea opens a day earlier, at 1800 on 4 May, with every force where the rows put it that evening; at Midway the Japanese carriers fly the search they flew on 4 June; in the Eastern Solomons Shokaku's attack unit flies the search it flew on 23 August. Measured over 1,000 games on the rule's engine these give 512 to 488, 570 to 430 and 632 to 368. No rule changes.

Standing: A plan by the architect, Nov 29, 2026; found unsound on review the same day and withdrawn as written; being written again; nothing built

## Why

Decision 0247 has the staff steam at cruising speed on every passage that is not a chase. The designer chose it knowing the battles would move, and ruled on Nov 29, 2026 that the battles are set again to the rule and the rule is kept.

Measured over seeds 1 to 1,000, staff against staff, the winner by the sign of `allied_margin` (decision 0187: neither side may win more than 650):

| Scenario for play | Today's engine | With the rule (af21fcda), nothing else changed |
| --- | --- | --- |
| The Coral Sea (0188), file 01a | 677 to 323 | 187 to 813 |
| Midway (0198), file 01a | 429 to 571 | 582 to 418 |
| The Eastern Solomons over five days (0184), file 01a | 827 to 172 | 740 to 260 |

Two of the three are outside the guard on today's engine already; nobody had measured them since the rules of strikes last changed. That goes to `docs/open-work.md` whatever becomes of this plan.

An investigation on the rule's engine found one cause in each, and each cause is a place where the scenario leaned on something that did not happen.

- **The Coral Sea is laid out for a sprint.** It opens at 1800 on 5 May with every force 20 to 43 hours at cruise from its hex. At cruise the Allied carriers are still on passage on the first morning and strike nothing that day (846 games today, none with the rule), their search arc (260 to 000) looks away from the Japanese carriers, the Japanese strike first, and the support group reaches the Jomard waters after the convoy has passed. The convoy lands in 788 games, against 269 today. Twelve trials of a search arc, a station and a speed order for the support group, alone and together, reached 297 to 703 at best: a posture that wins the carrier fight leaves the convoy alone, and the landing is worth about 54 points to a carrier's 10.
- **At Midway the Japanese find the American carriers only by sprinting past them.** Their carrier force's search is flown by its floatplanes on an arc toward Midway. On today's engine the force arrives a day early at 28 knots and passes within that arc's reach of the American carriers; at cruise it arrives when it did in history (the rows give about 14.4 knots over the last day and a half) and never sights them. No American carrier is sunk in any of 1,000 games.
- **In the Eastern Solomons the Japanese carriers search with three to five floatplanes, and the American with fifteen to seventeen dive bombers.** The staff's carrier doctrine gives the search to a group that cannot attack where the force has one. The Japanese chance to sight runs 0.16 to 0.32 a roll, the American is 1 at 160 miles, and the Japanese carriers never strike in 393 games today and 500 with the rule. The rule did not make this; it is why the scenario stood at 827 before it.

## What was weighed

- **Withdraw the rule, or soften it.** Ruled out by the designer, twice.
- **A speed order in the scenario** (the support group at 20 knots, or at its full speed as decision 0192's stand sent it). Tried: 280 to 720 alone and 297 to 703 with a wider search. It also puts back by hand what the rule took away.
- **A wider search for the Allied carriers of the Coral Sea.** The only arc a row gives is the all-round search of 8 May at 200 miles (rows 1157 and 2305). With the day-earlier opening it gives 481 to 519, inside the guard, and it would put Shokaku and Zuikaku at risk as they were. It is left out of this plan because the opening alone is enough and one change is easier to read than two; it is the first thing to try if the built game measures otherwise.
- **Part of a group searching.** The rows have 7 or 8 of Shokaku's attack planes searching, not all 18. The game holds a whole group on one mission. A rule for a part of a group is a rule, and is not made here; the cost is named under "Named weaknesses".

## The plan

### The Coral Sea: one evening earlier

1. **The game opens at 1800 on 4 May 1942 and runs six days,** to the same last day, 10 May. It ran five. Day 1 is 5 May. No order, station, objective, level of victory or history line changes.
2. **Every force starts where the rows put it that evening.** Each start is an estimate by a written rule from the rows named, and is marked so in the file:

| Force | Start | From |
| --- | --- | --- |
| Task Force 17 and the support group | (-2,2) | a straight line between row 565 (0700 on 4 May, off Guadalcanal) and row 567 (0816 on 5 May, 15 S 160 E), at 1800 |
| The Striking Force | (2,-9) | a straight line between row 17280 (0820 on 3 May, about 650 miles north-west of Tulagi) and row 2480 (1900 on 5 May, off San Cristobal), at 1800; about 13.4 knots |
| The Main Force | (-2,-8), Shortland | ship fact 3496: the tanker Iro there as station tanker from 4 May, fuelling Cruiser Division 6 and Shoho on 5 May |
| The convoy | (-5,-13), Rabaul, stopped | row 2478: it sailed on 4 May (its clock is zone -9; two hours are added) |
| The fuelling groups of files 02 and 03 | with their carriers | no row; placed with the force each serves |

   The architect works each start by hand from the rows before the build and writes the working in scenario 105's doc comment. The figures above are the investigation's and are a lead until then.
3. **Lexington is with Yorktown from the opening.** On the evening of 4 May she was not: Task Force 11 joined on the morning of 5 May (row 567). The game has one Task Force 17, and it starts on Yorktown's track. A start on Lexington's side, (-5,5), was measured too and is also inside the guard (545 to 455).
4. **The Tulagi strike of 4 May stays out,** as decision 0188's rule 1 left it. The game opens after it, on its evening.

Measured (1,000 games, the rule's engine): **512 to 488.** The convoy lands in 396 games, at a median of day 5; the support group fights it in 693; Lexington is sunk in 279, Yorktown in 269, Shoho in 763, Shokaku in 67, Zuikaku in 55. The both-oilers file gives the same counts.

### Midway: the search of 4 June

5. **The Japanese side holds the carrier force's two floatplane groups (air groups 31 and 32) on search over bearings 020 to 190, at 398 miles,** in each file where the game plays the Japanese side and in the Japanese pairing files. Row 1146 gives the search of the morning of 4 June as 025 to 185; it is widened to the 10-degree lines the game's arcs are set on. The radius is the staff's own for those aircraft, unchanged.

Measured: **570 to 430.** Enterprise is sunk in 106 games, Hornet in 120, Yorktown in 2; Akagi, Kaga, Soryu and Hiryu in 692 to 730 each; the landing succeeds in 723. On today's engine the same order gives 479 to 521.

### The Eastern Solomons: the search of 23 August

6. **The Japanese side holds Shokaku's attack unit (air group 13) on search over bearings 140 to 210, at 250 miles,** on all five days, in each file where the game plays the Japanese side and in the pairing files. Rows 427 and 1200 give the search of 23 August as eight attack planes on a base line of 140 degrees, 10 degrees between lines, to 250 miles; row 366 has seven of them out to 250 miles on 24 August.

Measured: **632 to 368.** The Japanese carriers strike in 837 games, against 500; Enterprise is sunk in 447, Saratoga in 111, Ryujo in 529, Shokaku in 171, Zuikaku in 169. The oilers file gives the same counts.

### For all three

7. **The guard is measured again on the built files,** 1,000 games each, on the engine that carries decision 0247, and the figures are written in the as-built note. A scenario outside 650 is not merged; it comes back to the architect.
8. **Every statement of scenarios 103, 105 and 114 that this moves is restated by the architect,** with its hand calculation, before the build. The investigation names scenario 105's statements 1, 4, 8, 13, 14, 15 and 16, scenario 114's 17 and 19, and scenario 103's statements on the orders.
9. **The table's copies and `table/scenarios.json` follow,** and the Coral Sea's briefing gives the new opening hour and length.
10. **This is built on decision 0247's branch and merged with it,** so that no commit on `main` has the rule with the battles out of balance.

## The rule card

No rule is added, changed or removed. Reads and writes nothing new: three scenarios' files, their pairing and table copies, and the tests' statements. The rulebook does not change.

## Named weaknesses

- **The Eastern Solomons is inside the guard by 18 games in 1,000.** A change of figures elsewhere may take it out again.
- **Shokaku gives up all 18 attack planes to the search where the rows have 7 or 8.** The order overstates both the search and its cost to her strikes. A part of a group flying one mission would mend it and is a rule not yet planned.
- **The Japanese hold at Midway and in the Eastern Solomons is a commander's order in the file,** not something the staff works out. A commander on the Japanese seat at the table starts without it unless the table's copy gives it to him as an order already standing; the plan gives it so.
- **The Striking Force's start is the weakest figure:** its track between 3 and 5 May is not on file, and "north-west" was read as 315 degrees.
- **The convoy of the Eastern Solomons lands in 993 games of 1,000 and Lunga is never shut,** on every engine and under every trial. The result rests on the carrier exchange alone. Not mended here.

## Not in this plan

- The second proof's Eastern Solomons (decision 0130), which under the rule ends 0 to 0 on five seeds. It is a finished proof, not a scenario for play; its cause is being found and it gets a ruling of its own.
- The first game of decision 0246, which takes its starts from its own stage A.

## Questions for the designer

1. **The Coral Sea gains the evening of 4 May and a sixth day.** Recommended: yes.
2. **The Eastern Solomons with Shokaku's whole attack unit on search, inside the guard by a little.** Recommended: yes, with the weakness named, until a part of a group can search.

## The review

An independent review read this plan on Nov 29, 2026. The architect checked its chief findings against decision 0187 and accepts them. The plan above is withdrawn as written.

- **Decision 0187's rule 20 forbids two of the plan's three means.** An order given to a side the engine plays is not a means of balancing, and "an order moved because of what a run showed is a figure set under another name"; nor is a scenario's length. The searches of rules 5 and 6 are such orders, chosen after runs. The Coral Sea's sixth day is a change of length. The means left are an objective from the mission, the points, and, on the designer's word alone, the forces or where they start.
- **Midway is inside the band with the rule alone,** at 582 to 418, and guard two says that inside the band nothing more is adjusted. That no American carrier is ever sunk is a fault of the game's quality and of the staff's search, not of balance.
- **The searches are a fault of the staff's doctrine, which a scenario's order would hide.** The Eastern Solomons stood outside the band before the rule. With each side given the search its rows record the count is 699 to 301, outside the band; only the one-sided order brought it inside. The mend belongs to the staff's doctrine, in a record of its own.
- **The Coral Sea's starts were wrong.** Row 565 is on zone -10 and Task Force 17 stayed off Guadalcanal through the strikes of 4 May, so at 1800 it was near hex (-1,-1). Task Force 11, the support group's ships and Neosho were on Lexington's side, near (-5,5) (rows 560 and 567; ship facts 14380 and 3369). A position is never an estimate (data rules, decision 0207): a start not on a row stays a placeholder.
- **The list of what a sixth day touches was not complete:** the day-numbered data of the table's copies, the horizon's reason, the briefing and directives, and some fifteen tests beyond scenarios 103, 105 and 114. The band must also be read on the files the table plays.
- **A standing order in a pairing file breaks what those files say of themselves** (decision 0184's rule 1, decision 0198's rule 9, decision 0185) and decision 0245.

What follows: the Coral Sea is tried again with the corrected starts; the staff's choice of who searches and over what arc is examined as a rule; and the designer is asked outright whether the Coral Sea may open an evening earlier, which sets rule 20 aside for its length. The plan is then written again.
