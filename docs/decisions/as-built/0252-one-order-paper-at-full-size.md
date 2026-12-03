# 0252, as built: One order paper at full size

## Stage 1: limits stand open (Nov 30, 2026)

What the pull request "order paper, stage 1" makes. It changes what the table gives and no rule; what any order sends is as it was. The statements it is held to are L1 to L12 in `limits_stand_open` in `table/check_screen.py`, with the amended notes in `the_face_and_the_fold` (B3, B4, B7, B8, B9, B13), `every_limit_is_the_commanders` (E9), `your_plan_on_the_order_paper` (P1) and `a_reason_leads_to_his_line` (R5), all written before the build. Only `table/index.html` changed among the page's files.

- **No fold on LIMITS or YOUR PLAN.** `p-limits` and `p-plan` are parts (`div.pp` with a label `span.pl` and the body). Nothing sets `.open` on either; where code opened a fold (`limitRefused`, `planFocus`, `planRefused`, `landingFocus`, `askLanding`, the jump to a draft's limit line) the row is brought into view and marked as before. `openLanding` simply stops opening.
- **LIMITS is on every new order to the staff.** `hasFold` is gone and `endChanged` shows the part for every kind. `faceKeys` is the forces lines the kind offers and its source, never the risk. The risk is the first row of LIMITS wherever the kind offers it, then the other lines in the order of `LINES`, then the row of rank. A patrol has the row of rank alone.
- **The row of rank** says "Rank", "Not ranked" and a quiet button THE ORDERS that calls `readOrders()`. It sends nothing and is drawn on a new order to the staff only. THE ORDERS is a paper for reading that lies over the order paper, as THE DRY RUN does; putting it away leaves the draft as it was.
- **A set narrowing row** has the class `isset`, with one style rule.
- **The foot's line.** The foot's first child is the button `p-limits-line`: "Limits · " and `foldLine`, shown on a new order to the staff, said again at every change, hidden on every other paper and when a paper is put away. A click brings LIMITS into view and focuses its first control. `foldLine` says "nothing set" where the kind offers no risk and nothing is set.
- **Consequence, as the plan said:** a risk set on a station order, a cover or an order against a force now draws the note "This reading is worked with the limits you set."
- **Docs.** `table/README.md` and `docs/manual.md` no longer describe LIMITS as folded.

### Found on the way

- **A name was taken.** L6 names the new function `rankLine()`. The page already has `rankLine(list)`, which SIGNED uses (and `the_signed_*` checks pin by name). Two function declarations of one name would have silently replaced the old one. The new function is `limRankLine()`; the check cuts it by that name. The architect should say whether that name stands or the statement's wording is changed.
- **L10 names `limitBodies` for the risk.** The page's `limitBodies` gives the forces and narrowing limits only; the risk's body is added by `sentLimits`. The check reads the risk from `sentLimits`, which gives exactly the lists L10 states. What is sent is unchanged.
- **The foot at 400 px** is covered by the chart's controls when the paper is scrolled to its end, as it was before this stage; stage 2 holds the foot in view.
- **Checks restated in their mechanics only:** B3, B4, B7, B8, B9, B13, P1 and R5 as their amended notes say. Nothing was removed, ignored or loosened.

### The architect's rulings on pull request 854

Read on Nov 30, 2026: the whole of `git diff origin/main...HEAD`, the page against L1 to L12 and the amended statements, each check's body against its statement, and the pictures at four widths.

1. **`limRankLine()` stands.** The statement named a function the page already has for SIGNED; the developer was right not to declare it twice. L6 is mended to the name built.
2. **L10 was the statement's fault.** `limitBodies` gives the forces and the narrowing limits; the risk is added by `sentLimits`, which is what the paper sends. L10 now names `sentLimits` for the risk and `limitBodies` for the two supply orders. No expected value moved.
3. **`openLanding` scrolls nothing, and need not.** It opened the fold of a paper just made; there is no row to bring into view. L9 says so now.
4. **The checks test what the statements say.** B4's old test of `hasFold` kind by kind is gone with the function, as B4's amended note has it; nothing else was removed, and none was loosened. One body is thinner than its words: L4's second check holds that "Nothing to set." is still in `drawLimits` and cannot see that it is not drawn on a new order, which follows from the row of rank being added whenever the paper is a new order to the staff (L6's second check). It stands.
5. **Sound to merge** once CI reports success on the pushed commit. The architect ran `python3.12 table/check_screen.py` on the branch at `b0429666` with the release `sim-cli` built there: "all held (1710 checks)".

Left for stage 2, which lays the parts out again: four comments in `table/index.html` still speak of a fold ("the face and the fold", "YOUR PLAN is opened at its line", "the LIMITS part is opened at its line", "a limit of the fold is set"), and the comment in the body of `limits_stand_open` that says the statement names `limitBodies`. At 400 px the paper is a short card under the stop paper's head and its foot runs under the chart's controls, as before this stage: stage 2 holds the foot and stage 3 gives the paper the window. Not tried by hand in this stage: a land unit's paper, and the give-back, change-of-limits and landing papers.

## Stage 2: the seven parts in one order, as planned (Nov 30, 2026)

Written by the architect with the statements, before any code. The statements are Q1 to Q14 in `one_paper_for_every_order` in `table/check_screen.py`, with the notes of that day in `the_paper_reads_as_the_order` (A2), `the_face_and_the_fold` (B1, B12, B13), `limits_stand_open` (L1, L8), `your_plan_on_the_order_paper` (P1) and `the_empty_floor` (C7, C8). Three things of the record's tables are settled for this stage and are not built in it:

1. **A landing written under an order keeps its nine lines together,** in the part YOUR PLAN has, headed "THE LANDING · " as now. The record's table divides them among THE ORDER, FORCES and LIMITS. They are drawn by `landingRows`, which the draft's YOUR PLAN and the plan's paper share, so they are divided in stage 7, when the plan's paper is laid out as the order's.
2. **A deny has no part THE ORDER.** Its distance is the card's choice and is said in its heading; the table's "the distance (the card's choice, said)" is met there, and saying it twice on one paper adds nothing.
3. **The force of a carrier's and of a station order stays in the heading** until stage 6 makes it a blank of THE ORDER.

One label is new and was not in the record: WHAT IT DOES, over what a direct order would do as drafted and its costs, which had no label. The label THE ORDER, which decision 0240's stage A took off the paper, is on it again, as rule 1 has it.

The row decision 0240 owed to `docs/rules/differences.md` for a deny's two wordings is written as row 88.

## Stage 2: the seven parts in one order, as built (Nov 30, 2026)

What the pull request "order paper, stage 2" makes, in `table/index.html` alone among the page's files; no rule and no tool changes, and what any order sends is as it was. It is held to Q1 to Q14 in `one_paper_for_every_order`, with the dated notes in `the_paper_reads_as_the_order` (A2), `the_face_and_the_fold` (B1, B12, B13), `limits_stand_open` (L1, L8), `your_plan_on_the_order_paper` (P1) and `the_empty_floor` (C7, C8).

- **The parts** stand in Q1's order for all eight kinds of paper. `p-the` has its label THE ORDER; `p-face` is the body of the new part `p-forces` (FORCES); `p-summary` and `p-costs` are in the new part `p-does` (WHAT IT DOES); YOUR PLAN and LIMITS stand above the reading. `showParts()` hides a part with nothing in it and is called by `paperShow`, at the end of `drawLimits`, by `showPatrol` and by `showSupply`. It asks of THE ORDER's staff blanks only while `p-staff` is itself shown, so a patrol's hexes left drawn by an earlier paper cannot show the part on a paper that has none.
- **The strip** is `stripWords(t)` (pure) and `drawStrip()`. A new order to the staff reads the draft's place: for a base of ours its men ashore (the sum the card's MEN ASHORE counts), `supply_t` and `days_of_supply` from the page's own copy of the base, for an enemy place the estimate in `M.estimates`. The miles are one `measure` `sea_route` from the source's handle (`base:N`) to the place's hex, made again when the source changes, dropped when the source has since changed and left out where no route is found; for waters the base is the nearest of ours by `hexDist`. The tool takes a base's handle as `from` and a hex as `to`, for an enemy base's hex too, as tried on the 39 days (538 miles from Espiritu Santo to Tulagi). On the other papers the strip is a link by `placeLink`: for a change of limits the order's place, for a give-back the order's place or, where the order has none (an island's), the landing's, for a written landing the landing's, for a direct order where the unit lies (a force's, a land unit's and a boat's `place`, an air group's `airPlace`, or its location's link where it has none, or "aboard ship" for a land unit). No other call is made. `holdsLine` and `o-holds` are gone.
- **The change-of-limits paper** draws a key of `FORCES_LINES` into `p-face` and any other into `p-limits-body`; `openLimitPaper` shows LIMITS where the line is not a forces line (`$('p-limits').hidden = group === 'forces'`); a limit refused is looked for where it is drawn; it has no row of rank and no foot line of limits.
- **The foot** holds `p-reading-line` (`sayReading`, `footReading`), `p-limits-line`, `p-needs` (`limNeeds`, `needsWords`, the last inside the limits model), `p-acts-t` and the buttons, and is held at the bottom of the paper at every width. `sayReading` is called wherever the reading's place is written or emptied: `readingView`, `limAsk`, `askPreview`, `askLimitPreview`, `askGiveBack`, `askLanding` and `endChanged`.
- **Comments:** the four of the page that spoke of a fold and the one in `limits_stand_open` that spoke of `limitBodies` are mended.

`python3.12 table/check_screen.py --port 8850` with the release `sim-cli` built on the branch: "all held (1753 checks)".

### Checks touched, and why

Mechanics (the statement stands as written; only the page's text the body quotes or the page's functions it cuts changed):

- `limits_stand_open`: L1's order of parts is Q1's (the check now holds YOUR PLAN before LIMITS and both above the reading); L3's second check quotes `$('p-limits').hidden = group === 'forces'` (the statement defers to B12, which is amended); L6's second check expects the change-of-limits paper's risk in `p-limits-body` (`[["risk"], []]` where it was `[0, ["risk"]]`: Q9 draws the risk there and the statement's "no rank" holds as it did); L8's order of the foot's children has `p-reading-line` first; the node code stubs `showParts`, which `drawLimits` now calls.
- `the_face_and_the_fold`: B1's check holds that `p-face` is in `p-forces` and `p-summary` and `p-costs` in `p-does`, none in `p-the`; B12 quotes `group === 'forces'`.
- `the_empty_floor`: C7 and C8 are ended, as their note says. C7's check holds that `holdsLine` and `o-holds` are gone and that the strip reads the same `days_of_supply` as the card's row; C8's that the first thing in `o-supply` is the floor's row.
- `your_plan_on_the_order_paper`: P1's order is `p-forces`, `p-plan`, `p-limits`, `p-acts-t`.
- `the_paper_reads_as_the_order`: A13's body (see the next section).

### Where the statements and the page disagreed

1. **A13 was not amended and cannot stand beside Q12.** A13 holds that the foot is sticky inside `@media (min-width: 760px)` and not outside it; Q12 holds the opposite, and the decision's stage 2 names "the foot below 760 px" among what is restated. The page follows Q12 and A13's body now holds Q12's rule (outside every `@media`). A13's doc comment has no dated note: the architect should add one.
2. **L3's and L6's bodies were stricter than their notes.** Neither statement was amended, and each had a body that quoted what B12 and Q9 change. The bodies were restated as above; the statements' words hold.
3. **A1 passes as it stands**, since its parts keep their relative order; B1's note says it holds nothing of the order and its body no longer does.

### Found on the way

- **A band of the paper shows through under the foot.** With Q12's rule as written (`bottom: 0`, `margin-bottom: -14px`) the foot sticks 14 px above the paper's bottom edge in Chrome, where the paper's padding is, and the reading shows through that band under the buttons at 1440, 1100 and 760 px (it did at 760 px and over before this stage). A `bottom: -14px` would close it. Not changed: Q12 gives the rule exactly.
- **At 400 px the chart's controls cover the foot** when the paper is at its end, as before this stage: the paper is a short card under the stop paper's head. The foot is held, and 265 to 275 px of the paper show above it in a window 400 by 800 (the foot is about 160 px: the reading's sentence, the limits' line, the sentence of what is not given, when it acts and the buttons). Stage 3 gives the paper the window.
- **A change-of-limits paper on an order with no place** (an island's) has no strip, as Q5 says; the give-back falls back to the landing's place, which the table's "the order's place" does not say.

### Not tried by hand in this stage

The strip's link on a change-of-limits paper for an order with a place (a hold or a supply order in force): held by the check in node and not drawn. The strip for waters where `measure` finds no route.

### The architect's rulings on pull request 857

Read on Nov 30, 2026: the whole of `git diff origin/main...HEAD`, the page against Q1 to Q14 and the notes of that day, each check's body against its statement, the documents, and the pictures.

1. **A13 is amended to Q12.** The architect wrote Q12 and left A13 saying the opposite; the developer was right to follow Q12 and to say so. A13 has its dated note now.
2. **L3 and L6 have their dated notes.** Their bodies were restated rightly: B12 and Q9 changed what each quoted, and the architect had not carried the change into the two statements.
3. **The band under the foot is closed, by the architect, in one line:** `bottom: -14px` in the foot's rule, where it was `bottom: 0`. Tried in the browser on a paper of the same build (a scrolling box with the paper's padding and the foot's rule): with `0` the foot stands 14 px above the edge, stuck and at the end; with `-14px` it stands at the edge in both. Q12 and the two check bodies that quote the rule (A13's and Q12's) say `-14px`. The fault was in the rule since decision 0240 and showed from 760 px; this stage made it show at every width.
4. **The give-back's strip stands as built:** where the order has no place of its own, an island's, it is the landing's place. A unit with no place has its card's own words in the strip ("aboard ship", the ship for an air group aboard, "Not yet on the map", "Gone home"); none is a new word. Q5 says both now.
5. **The checks test what the statements say, and none was bent.** The foot's sentence of the reading is hidden once a give-back's or a landing's reading has come and has no head line of its own; that is as Q10 has it.
6. **Sound to merge** once CI reports success on the pushed commit. The architect ran `python3.12 table/check_screen.py --port 8870` on the tip with the foot's rule mended and the release `sim-cli` built on the branch; the result is in the line below.

Left open, and not this stage's: the developer could not sign a cover order by hand on the 39 days while setting up a change-of-limits paper, and did not find why. Nothing in this stage touches signing, and the check signs through the bridge and not through the page's buttons, so it is tried again by hand in stage 3, on a cover order with its air groups named, before that stage is called sound.

`python3.12 table/check_screen.py --port 8870`, on the tip with the foot's rule mended: "all held (1753 checks)".

## Stage 3: two columns and the three sizes, as planned (Nov 30, 2026)

Written by the architect with the statements, before any code. The statements are T1 to T12 in `the_paper_at_three_sizes` in `table/check_screen.py`, with a note of that day in `the_paper_reads_as_the_order` (A14) and in `one_paper_for_every_order` (Q1). `the_words_and_what_the_papers_say` is not restated: the rule it pins for the prompt beside a paper stands as written, for the one-column paper.

What the record's rule 7 left to this stage, as settled:

1. **The breakpoints are the window's.** Two columns from 1128 px: the least window in which the paper has 720 px beside a stop column of 360 px and margins of 48 px. Under 1100 px the stop paper is a drawer and takes no room, but its head lies at the top left and a wide paper would lie over it, so from 760 px to 1127 px the paper is one column, as now. Under 760 px it takes the window.
2. **A paper with nothing in its left column is one column** (a station order, until stage 6 gives it its force to name): half a paper left empty reads as a fault.
3. **While a place is picked the paper is the 400 px card it was,** at every width, so that the five picks there are still work. This is by the style alone, and stands until stage 5 gives a pick its slip.
4. **A paper that is read, opened over the order paper, puts it by** at every width, and it is there again when that paper is closed. At 820 px the order paper would otherwise show in a strip beside the paper over it.
5. **The chart moves aside for a wide paper no further than for the card.** At full size the paper is for writing; a chart slid into the sliver beside it would be a second thing moving.

### What is judged by eye, at 1440, 1128, 1100, 760, 759 and 400 px wide

The check holds the rules as text. These it cannot see, and the developer shows each with a picture; where one reads badly he says so and changes no figure himself.

- **Two columns** (1440 and 1128): rung 2's supply order, and on the 39 days an order to seize an island with a landing written, a hold, a patrol, a direct order to a force and to an air group, a change of limits, a give-back and a written landing. That the left column and the right read as one paper; that neither column is far longer than the other on the island's order; that the head, the strip and the foot run the full width; that the foot is held and nothing shows under it.
- **One column** (1100 and 760): that the paper is as stage 2 left it, and a station order is one column at 1440 too.
- **The whole window** (759 and 400): that the paper covers the stop paper's head, the menus and the chart's controls; that the foot is at the window's bottom with the chart's controls nowhere over it; how much of the paper shows above the foot at 400 by 800; the way back and TEAR UP.
- **A pick, at each of the three sizes:** the source chosen on the chart, the middle of Keep within moved, a course set for a force, a boat's station. That the paper draws back to the card, the chart can be touched, the prompt is in sight, and the paper returns at its size with the choice made.
- **The stop column** at 1440 and 1128: that the paper does not touch it and the clock and YOUR ORDERS are in sight beside the paper.
- **A paper that is read over the order paper:** THE ORDERS from the row of rank, a dry run's estimate from a draft, and the plan's paper from a link in the reading, at 1440 and at 400: the order paper put by, and back with what was written. And the three papers opened from the plan's paper (a change of limits, a give-back, a written landing) lying over it.
- **The prompt** at 1440 and 1128 with a paper open: a refusal said in the prompt, in the band above the paper and not over its heading.
- **The chart** when a wide paper opens and closes: that it does not slide away.
- **Signing a cover order by hand on the 39 days,** with its air groups named: stage 2's developer could not, and did not find why (the architect's rulings on pull request 857).

## Stage 3: two columns and the three sizes, as built (Nov 30, 2026)

Built to T1 to T12 as written, in `table/index.html` only: the two wrappers (`p-col-a`, `p-col-b`), the two wrapper rules, the one block of five rules from 1128 px, the one block of two rules under 760 px, the rule that hides the paper under a reading sheet, `showParts` toggling `single`, `dropPaper` taking it off, and `coverRight` counting a paper as at most 400 px. No word a player reads was added or removed. The body of `the_paper_at_three_sizes` holds T1 to T12 by the page's text, by the page's own markup read as a tree, and by `showParts` and `coverRight` run in node. `python3.12 table/check_screen.py --port 8850` read "all held (1772 checks)" on the final files.

### Existing checks touched (mechanics only, no statement changed)

- `one_paper_for_every_order`, Q3: the node code gives the stand-in `paper` a `classList` with a `toggle` that does nothing, and `p-plan` joins the ids it hides, since `showParts` now reads it.
- `one_paper_for_every_order`, Q7 and Q9 (the node run of `drawLimits`): the `classList` stand-in gains a `toggle` that does nothing, since `showParts` is cut into that code.

### Where the page and a statement disagree: for the architect

1. **T6's second rule cannot win, so a paper opened from a reading paper lies under it below 760 px.** `body:not(:has(#scene.picking)) #paper` has the specificity (2,1,1) (the `:not(:has(...))` counts as its most specific argument, an id and a class); `#paper.abovesheet` has (1,1,0). The first sets `z-index: 30` and the second's 45 never applies. Measured at 400 by 800 with a change of limits opened from the plan's paper: `getComputedStyle(paper).zIndex` is "30" with `abovesheet` set, the sheet is 40, and the plan's paper lies over the change-of-limits paper, whose foot alone shows below it. This is the case T6 says "as now", and it worked before this stage (`.order.abovesheet`, 45). The same holds for a give-back and a written landing. From 760 px up nothing of T6 applies and the three papers lie over the plan's paper as they did. Nothing was changed: the statement gives both rules exactly. A rule that would hold the intent is `body:not(:has(#scene.picking)) #paper.abovesheet { z-index: 45; }` in the same block; it is the architect's to give.
2. **At 1128 px the paper touches the stop column.** `.order` is `content-box`, so its 720 px of width and its 32 px of padding make a paper of 752 px, which stands 16 px from the right: its left edge is at 360 px, the stop column's right edge. There is no gap. At 1440 px the gap is 172 px. T3's own reasoning ("720 px beside a stop column of 360 and margins of 48") leaves the paper's padding out. Measured with `getBoundingClientRect` (paper left 360, stop right 360). The paper's two columns are 348 px each at 1128 px.
3. **The columns are far from balanced on an island order with its reading.** At 1440 by 900 on the 39 days, "Seize and hold Guadalcanal" with the three forces lines left to the staff and the source named: the left column (FORCES, YOUR PLAN) is 334 px of content, the right (LIMITS 481 px, the staff's reading 1399 px) is 1880 px; below 334 px the left half of the paper is empty for the rest of the scroll (2191 px of paper in a box of 744). With a landing written the left grows (the landing's lines). On a hold at Espiritu Santo the other way: the left (the ships and air groups listed under FORCES) is the longer, about 400 px against the right's 130. On rung 2's supply order the two are within 40 px at 1440 by 900. T3 puts the reading in the right column as written, and no figure was changed. This is what the "neither column far longer than the other" test was for, and it fails on the island's order.

### Judged by eye

The built-in browser, a bridge on port 8860 (stopped), rung 2 and the 39 days at the first evening and the second day. Each by `getBoundingClientRect` and a picture.

- **Two columns, 1440 and 1128.** Rung 2's supply order: the left THE ORDER and FORCES, the right LIMITS and the reading; the head, the strip and the foot across both; the paper 852 px at 1440 and 752 px at 1128 (content-box); the columns the same height (a grid row). A direct order to a force: THE ORDER at the left, WHAT IT DOES and IN WHOSE HANDS at the right, the right shorter. A cover order with air groups named: FORCES (one line, the air groups) at the left, LIMITS at the right. A change of limits from the plan's paper at 1440: two columns, over the plan's paper, wider than it.
- **The foot's bottom edge.** The foot's bottom equals the paper's bottom at three scroll positions (top, middle, end) at 1440: no band, nothing shows under it.
- **One column.** At 1100 and 760 px rung 2's supply order is one column of 400 px as stage 2 left it (the foot held, the reading below it until scrolled to). A station order (Task Force 16's, "Station night force B") has the class `single` and is one column of 400 px at 1440.
- **The whole window, 759 and 400 px.** At 759 and 400 the paper covers the stop paper's head, the menus and the chart's controls, with the foot at the window's bottom and the chart's controls nowhere over it (`elementFromPoint` on the middle of SIGN AND SEND names `p-sign`). **At 400 by 800 the foot is 173 px, and 627 px of paper show above it** (stage 2: 265 to 275 px). The way back is at the top, TEAR UP in the foot. Below 760 px the paper is 16 px too wide for the window while a place is picked (see "Found on the way").
- **A pick, at three sizes.** The source at 1440 (the paper draws back to the 400 px card at the right, the prompt "Touch the base the supply comes from." is above the chart at its top centre, the base is touched, the paper returns two columns with "Saltmere" in the source line); the source at 400 (the card, the prompt in sight, the chart's lower part under the card; Escape returns the whole-window paper); the middle of Keep within at 1128 (the card 432 px, the prompt in sight, the touch on the chart is taken and the paper returns at its size with the circle's place written); a course for a force at 1440 (the card while the pick is on, the waypoint drawn on the chart, DONE ON THE CHART returns the paper). Not tried by hand: a boat's station; any pick at 760 and 1100 px.
- **The stop column.** At 1440 the paper (left 572) is 172 px clear of the stop column and the clock and YOUR ORDERS are in sight. At 1128 it touches (item 2 above).
- **A paper read over the order paper.** THE ORDERS from the row of rank at 400: the order paper is `visibility: hidden` while it is open and visible again after Escape. A dry run's estimate at 400: the same. Focus after Escape on the sheet: `BODY` both with and without the rule (tried by overriding it in the page), so hiding the paper strands nothing that the page did not already. The plan's paper from "OPEN THE ORDER" at 1440 and a change of limits over it: see item 1 for 400. Not tried: a give-back, a written landing paper and the plan's paper from a link in a reading, at 1440 and 400.
- **The prompt with a wide paper open.** A one-line prompt is 37 px tall and clear of the paper (which begins 60 px down). A prompt of two lines (the longest the page says) is 56 px and its bottom is 8 px below the paper's top, over the padding above the way back and not over its text. The prompt itself was set by hand with the paper open, since the pages's refusals that come while a place is picked are said when the paper is the card.
- **The chart.** At rest the chart stands 207 px left when a wide paper is open against none, and the card (432 px) and the paper (counted as 400) differ by 16 px: opening a wide paper does not slide the chart further than the card does (the same base was at 267 with the card and 278 with the paper, in the 800 px frame of the pictures).

### Signing a cover order by hand

On the 39 days at the second day, a cover order on Espiritu Santo with two air groups named (VB-3 and VF-6, ticked by hand), at 1440 by 900: **it signed.** SIGN AND SEND, with "Nothing can serve this order yet." in the warning ink in the reading and the foot, was enabled and clicked; SIGNED showed "Order: Cover Espiritu Santo from the air · Air groups: VF-6, VB-3 · JUST SIGNED · Acts at 1800, with tonight's orders" with TAKE BACK. So it is not a fault of the page at 1440. What the stage 2 developer met at 400 px was very probably the chart's controls over the foot (stage 2's "found on the way": at 400 the controls covered the foot when the paper was at its end, so a press on SIGN AND SEND went to a control): with this stage's paper at z-index 30 over the menus and the controls, `elementFromPoint` on SIGN AND SEND at 400 by 800 names `p-sign`. This is a reading and was not tried on stage 2's build.

### Found on the way, not this stage's

- At 400 px wide, while a place is picked, the card is `min(400px, 100% - 32px)` plus 32 px of padding: 400 px in a 400 px window with its right edge 16 px in, so its left 16 px lie outside the window and the first characters of each line are cut. It was so before this stage (`.order`'s own rule, which T11 holds).
- After Escape ends the source pick the button still reads "DONE ON THE CHART" until the line is drawn again (the label is set where the line is drawn, with `picking` then true); a touch on it starts the pick again. Before this stage too.
- A route pick draws no prompt at the chart's top (the paper says "Touch the chart for the first waypoint." in its own text); the other picks do.

### The architect's rulings on the build of stage 3

Read on Nov 30, 2026, before the pull request was opened: the developer's commit `079d7e38` against T1 to T12, each check's body against its statement, the documents, and the paper in a browser on the 39 days. Three of the architect's own rules were wrong and are mended by him, in the page, the statements and the check bodies that quote them; where this section and "Stage 3, as planned" or the developer's account above differ, this section is what stands.

1. **A paper opened from the plan's paper lay under it at a narrow width.** T6's second rule was out-ranked by its first. It is now `body:not(:has(#scene.picking)) #paper.abovesheet { z-index: 45; }`, as the developer proposed. Seen at 400 by 800 on a change of Keep within opened from the plan's paper: the paper has the window, over the plan.
2. **Two columns begin at 1160 px, and the paper stands clear of the stop column.** T3's sum left out the paper's own padding of 32 px. The width is `min(820px, calc(100% - var(--sp-w) - 80px))` and the block opens at 1160 px, the least window at which the two columns have 720 px between them. Seen at 1160: the paper's edge is 32 px from the stop column, the columns 348 px each; at 1159 it is the one column of 400 px. "1128" in the plan above and in the list of widths to judge reads 1160.
3. **The staff's reading runs across both columns, under them.** As planned and as the record's rule 1 has it, the reading was in the right column, under LIMITS. On an order to seize an island the right column was then 1,880 px against 334, and half the paper stood empty for most of its length. The reading is now a child of the paper after the two columns: THE ORDER, FORCES and YOUR PLAN at the left, LIMITS, WHAT IT DOES and IN WHOSE HANDS at the right, and under both the reading at the paper's full width. The order of the parts is rule 1's and is not changed; what is written stands side by side at the top, and the staff's answer has the width a tree wants. Seen at 1440 on the island's order: both columns 481 px, the reading under them. **This departs from the record's rule 1** ("the right LIMITS and THE STAFF'S READING") and from the sketch the designer was shown, in which the reading stood in the right column. It is the architect's to settle as the table's design, and the designer is told of it.
4. **A paper with nothing in one of its columns is one column.** With the reading out of the right column a give-back, a written landing and a change of the forces have nothing at the right; they are `single`, as a station order is for its empty left. T4 says so.
5. **A paper opens at its top.** It opened where the paper before it had been scrolled to (seen: a hold opened 337 px down, after the island's order). `openPaper` sets `$('paper').scrollTop = 0`. One line, older than this stage, mended here because a longer paper makes it plain; T12 holds it.
6. **Three older faults the developer found, and where each goes.** While a place is picked at 400 px the card is 400 px in a window of 400 and its left 16 px are cut off; after Escape ends the source's pick its button still reads "DONE ON THE CHART"; a course's pick shows no prompt at the chart's top. All three are of the pick and go to stage 5, which gives the pick its slip and rebuilds each of these; none is mended here.
7. **Still uneven, and left for stage 4:** a hold with its three forces lines unanswered has a left column of 910 px (three lists of 190 px) against LIMITS' 130. Stage 4 gives a line six rows and the list, which shortens it.
8. **The checks test what the statements say.** The bodies of T1, T3, T4, T5, T6, T7 and T8 are changed by the architect only where they quote what rulings 1 to 4 change; T4's stand-in now knows the right column's parts.
9. **Sound to merge** once CI reports success on the pushed commit. `python3.12 table/check_screen.py --port 8870` on the tip with rulings 1 to 4 in: "all held (1772 checks)"; run again with ruling 5, and that result is in the line below.

Not seen by the architect: a pick at any width, a boat's station, a give-back or a written landing over the plan's paper, the prompt beside a wide paper, rung 2's order. The developer's account above has those he tried.

`python3.12 table/check_screen.py --port 8870`, on the tip with every ruling in: "all held (1773 checks)".

## Stage 4: the form of a line and the list, as planned, in two parts (Nov 30, 2026)

Written by the architect with the statements, before any code. The record's stage 4 is cut in two, since it is too much to be read well as one pull request: it changes how every unit is named on every paper.

**Stage 4a, the forces lines and the source.** The statements are F1 to F15 in `choosing_from_a_list` in `table/check_screen.py`, with notes of that day in `every_limit_is_the_commanders` (E5, E7, E10), `the_face_and_the_fold` (B10) and `the_fold_and_the_keys` (Escape's order). The five lines a new order to the staff and a change of limits name units on (ships and forces, air groups, land units, boats, the source) take the one form: rows, the count, CHOOSE FROM THE LIST, and the list in the paper's body with its filter, its groups, "All here" and its keys. A row says the facts the page already holds. `the_limits_on_the_paper`, `your_plan_on_the_order_paper` and `a_ship_in_port_is_named` are not restated: nothing they say changes in this part. The helpers `rung_one_order`, `rung_two_order`, `rung_three_take` and `rung_three_supply` name a ship by her number in the command they send and tick nothing on the page, so they need nothing; the record named them wrongly.

What is settled for it, where the record left room or is departed from:

1. **Three rows, not six.** A line shows what is named, to six, and the likeliest not named until three rows show. Stage 3 showed a hold's left column at 910 px with three lists of 190 px; six rows of facts would be no shorter. With three, rung 2's two ships are both on the paper and the 39 days shows three and the count.
2. **The source is rows with a tick,** one of which may be ticked, and not a list that drops down: one form for every line that names something.
3. **CHOOSE FROM THE LIST is on every line, whatever the count,** so that the form does not change with the game. CHOOSE ON THE CHART stays on the source alone until stage 5 and the other lines have nothing in its place.
4. **Forces at sea are one group, "At sea",** when the list is by port. The record has them by the place each is nearest; the list's order within the group is nearness already.
5. **No new call for a fact.** The miles by sea of rule 4 need a call of `measure` for each place a unit lies at, and go to stage 4b with the count of what that costs; a ship's class needs her entity read, and waits with them.

**Stage 4b, the rest.** Protected ships (single ships, those of a transport force each with her own tick); Wait for (one, a force or a land unit); a landing's lines in YOUR PLAN and on its paper; a direct order's Detach, Join and Fuel from; the miles by sea on a row; one function for every change to a draft; and the page's hook for a trial at size, which opens the list on a made list of 400 ships in 60 forces and 60 ports, 120 air groups, 80 land units and 40 boats and sends nothing. Its statements are written when 4a is read.

### What is judged by eye in stage 4a, at 1440, 1160, 760 and 400 px wide

- **Rung 2's supply order:** both ships as rows with what each carries, "0 named of 2 offered", the source as rows; that the paper is no longer and no busier than before for a new player.
- **The 39 days:** a hold at Espiritu Santo unanswered (how long the left column is now, against LIMITS, said in pixels), an order to seize an island, a cover, a patrol, a change of the forces of an order in force.
- **The list** on ships and forces, on air groups and on the source: that it has the paper's body and the head and the foot stand; by force, by port and as one list; the filter on a ship's name, a port's and nothing; "All here"; a force ticked whole; the count as ticks change; DONE and Escape; that the paper comes back at the line with its rows as ticked; the keys.
- **At 400 px:** the list in the whole window, the filter and DONE in reach of a thumb, the rows tall enough to touch.
- **At size, in this part,** the check alone tries the list (F14). By eye it is tried in stage 4b, through the hook.

## Stage 4a: the form of a line, and the list, as built (Nov 30, 2026)

Built to F1 to F15 as written, in `table/index.html` only. New in the page: `lineItems(key, kind)` (the five list functions as they were, each item with `facts`, `at` and, for a force, `ships`); `itemFacts`, `lineRows`, `countWords`, `listFilter` and `listGroups` (pure, after "end of the written plan model"); `lineBody` (a line's rows, count and buttons), `itemCheck` (a row), `sourceLine` (the source as rows, in place of `needLine`'s select and `chooseLine`'s); `openList`, `closeList`, `listBody`, `listSync` and the keys of the list; the part `p-list` and its style. `limPortShips` and `limSupplyShips` give a single ship in port an `at`. Escape's one listener has the list after a paper for reading. What a line sends is unchanged: nothing of the limits model was touched.

### Choices the statements left open

- **`lineRows` takes handles** as `named` (an item is accepted too). It returns `{rows, more}`.
- **The id of "All here" is `p-list-all-N` with N the group's place in the array of groups, counted from 0.** A row in the list is `p-list-HANDLE` (colon made a hyphen), as a row on the paper is `lim-KEY-HANDLE`.
- **The list opens with the focus on the first row's tick**, not on "All here" (which a Space would tick for the whole place) and not on the filter (which brings up a keyboard on a phone). Down and Up go to the next and the last tick of the list, from wherever the focus is, and are not taken from a group's radios. Enter in the filter or on a tick is stopped: the paper is a form, and Enter there would sign.
- **A tick in the list changes the draft through `limSet`, and the list is then brought up to date in place** (`listSync`: ticks, "All here" ticks and the count), so that the focus and the scroll stay; the rows are drawn again only when what is offered has changed (a force read meanwhile).
- **A row is one `span` inside its label** (the name, then the facts in the dim ink), and a name with no space (VB-3, S-38) is not broken at its hyphen. In a flex label the name and the facts had been two boxes.
- **On a change of limits the source's "None named" is a radio in the head that is ticked while no base is named, and a base named has its way back (CLEAR IT) as before**; on the face of an order the radio is ticked by `sourceMode` 'none' and a base unticked leaves the source unanswered ('open'). Nothing sent differs.
- **The list's head is held by `position: sticky` in the paper's scroll** (`top: -14px`, the paper's own padding), the foot by the paper's own rule.

### Existing checks touched (mechanics or quotation only; each statement still holds as written)

- `the_face_and_the_fold`, B10: the sentence-once check reads `need-source` in `sourceLine`, where it now is; the render in node of `needLine` cuts the functions it now uses and stands in for `lineItems`' neighbours (`limShips`, `hexWords`, `listLine`, `M.forces` and the rest); the expected rows of the source are `Lunga, Saltmere` (by name: the bases in node have no place), and the select's options are gone; the statement's words (no "None" on a supply order) hold.
- `every_limit_is_the_commanders`, E5: the form (count, CHOOSE FROM THE LIST) is asserted as well; E7: the harness reads rows, ticks and the radio of the head and not a select; E10: the source's order is added and `limSupplyShips` is read in `lineItems`; the harness cuts the new functions and stands in for the list's state.
- `limits_stand_open` and its twin (the two node runs of `drawLimits`) stand in `sourceLine` and `lineItems` as they stand in `needLine` and `kindLine`.
- `the_paper_at_three_sizes`, T1: the paper's own children include `p-list`, after `o-dry-says` (F8).
- `choosing_from_a_list`: the body, written here from F1 to F15.

### Where the page and a statement disagree, or where the statement is short: for the architect

1. **Escape does not close the list while the plan's paper is under it.** A change of limits opened from the plan's paper lies over the plan's paper (a reading sheet). The one listener answers a paper for reading before the list, as the amended note has it, so Escape there closes the plan's paper and leaves the list open on a paper that is now over nothing. Seen on the 39 days with a cover order in force: CHANGE on its air groups, CHOOSE FROM THE LIST, Escape: the plan's paper went, the list stayed; a second Escape closed the list. Nothing was changed. The same order holds for a give-back or a written landing over the plan's paper. A rule that keeps the amended note's order for a paper for reading that lies alone and answers the list first where the order paper lies over the sheet (`#paper.abovesheet`) is the architect's to give.
2. **The left column is not much shorter.** The hold at Espiritu Santo (on the 39 days at the first evening, 1440 by 900, none of the four lines answered): the left column 908 px against 182 px for LIMITS' (stage 3: 910 against 130); FORCES alone 887 px. Rows with facts wrap to two lines in a column of 348 px and each line adds its two radios, its sentence, its count and its button. On the order to seize Guadalcanal and Tulagi the columns are 963 px each and FORCES 870 against LIMITS 481 (stage 3 had the left at 334 with its lines unnamed). F6 says three rows on each of the four lines, and that is built.

### Judged by eye

On the built-in browser, a bridge on port 8861 (stopped), rung 2 and the 39 days at the first evening. Pictures are under the session's scratchpad `tool-results`, named in the developer's report.

- **Rung 2's supply order, 1440 and 1160.** Both ships as rows with what each carries, "0 named of 2 offered", the source as two rows with a tick and its supply ("Saltmere · 500 t of supply"); a ship ticked, the list opened (head, Filter, "By force" and the rest, "At Saltmere" with "All here"), Down and Space, and Escape: the paper back with both rows ticked and the focus on CHOOSE FROM THE LIST. At 1160 each row wraps to two lines in the column of 348 px. For a new player it reads a little busier than the select it replaces (a count and a button more under each line) and plainer in what it shows: the bases and the ships are all in sight without opening anything.
- **The list at 1160, 760 and 400.** The source's list at each: the head (its name, "1 named of 2 offered", DONE), the Filter, the rows; one tick at a time, the second base unticking the first. At 400 the list has the whole window, DONE and the Filter at the top, the rows 38 px tall, the foot at the bottom.
- **The 39 days, a hold at Espiritu Santo unanswered, 1440.** Three rows on each of the four lines; the left column 908 px against LIMITS' 182 px. The list on ships by force (a force a row with her ships named under it, no tick on a ship), by port (one group "At Espiritu Santo" with "All here", one "At sea"), the Filter on a ship's name ("crossings 5" keeps the one force), on a port's name ("espiritu" keeps six) and on nothing; "Nothing offered matches."; "All here" naming the six, the count "6 named of 15 offered", DONE: the paper at its line with six rows ticked and the count. The air groups' list by place ("At Lunga", "Elsewhere" for those aboard ship), at 1440 and at 400.
- **The 39 days, an island order, a cover, a patrol, a change of the forces of an order in force.** The order to seize Guadalcanal and Tulagi (forces at sea say where, "9°07′S 160°20′E"; one force ticked in the list under "At sea", Escape closing it); a cover with its air groups; a patrol with its three boats ("USS S-38 · on station · 5°04′S 152°30′E"); and the change of the air groups of a cover order in force, with its list over it (see 1 above for Escape).
- **Not tried by eye:** the paper of an order at 760 and 1160 on the 39 days; 400 on rung 2's paper itself (only its list); 400 on the island order; the keys Up and Space at 400; a boat's list.

### The architect's rulings on the build of stage 4a

Read on Nov 30, 2026, before the pull request was opened: the developer's three commits against F1 to F15, each check's body against its statement, the documents, and the paper in a browser on the 39 days. Where this section and "Stage 4, as planned" or the developer's account above differ, this section is what stands.

1. **A line shows the likeliest only where the order cannot do without it.** As planned (point 1 of the plan above) every line showed three rows. Built so, an order to hold Espiritu Santo had 887 px of FORCES beside 182 px of LIMITS: twelve rows of two lines, none of them asked for, and the player scrolled past them to reach the next line. Now `lineRows` is called with least 3 on a supply order's Ships and From, the two lines decision 0240's rule N has as blanks the order needs, and with least 0 on every other line, which shows its head, what is not named yet, the count and CHOOSE FROM THE LIST, and the rows of what is named once something is. The form of a line is one at every count and on every paper; what differs is whether the order can go without the line, which the paper marks already. Seen at 1440 on the hold: FORCES 530 px, the three forces lines in sight at once; with two forces named from the list, 586 px. Rung 2's supply order is as the developer's picture has it, both ships and both bases as rows. F3 and F6 say so; the mend is four lines of the page, by the architect.
2. **Escape closes the list first where its paper lies over a paper for reading.** A change of limits, a give-back and a written landing are opened from the plan's paper and lie over it; Escape closed the plan's paper under the list. `listOver()` is answered before a paper for reading. The note in `the_fold_and_the_keys` has the order, and its check now holds the list's two places in it, which it did not hold at all.
3. **E7's dropped clause is held another way.** The clause held that the function drawing a draft's source never names `leftWords`. One function now draws the source on a draft and on a change of limits, where "As the order above" is right, so the clause could not stand as text. What it guarded is held by E7's own render: a draft's source says "None named" and never "Left to the staff", and the draft's branch gives `NONE_NAMED` to the choice. Nothing is lost.
4. **The developer's choices stand:** handles as `named`, `p-list-all-N` from 0, `p-list-HANDLE`, the focus on the first row's tick when the list opens, Enter stopped in the list so that it does not sign, a tick updating the list in place.
5. **The checks test what the statements say.** The architect changed the bodies of E5, E7, E11 and F3 to F5 where ruling 1 changes what a hold's line draws: an unanswered line of a hold has no row, a unit is named there as the list names it (`listLine[key].apply`) and then stands as a ticked row, and the source's three rows are read on a supply order. E11's change paper shows the force named and not the one that is not.
6. **Sound to merge** once CI reports success on the pushed commit. The result of `python3.12 table/check_screen.py --port 8870` on the tip with the rulings in is in the line below.

Seen by the architect at 1440 on the 39 days: the hold unanswered; its list by force, two forces ticked with the space bar and the Down key, the count "2 named of 15 offered"; Escape closing the list with the draft standing and the focus on CHOOSE FROM THE LIST; the two forces as rows on the paper. Not seen by him: rung 2's paper, any paper at 1160, 760 or 400, the list over the plan's paper (ruling 2 is held by the check alone), a boat's list, "and N more", "Nothing offered matches."

For stage 4b: a line's head is still five lines tall with nothing named (its name, the two choices, what is not named, the count, the button); the count and CHOOSE FROM THE LIST could share a line. The list's DONE is at the top of the window at 400 px, out of a thumb's reach; the foot is in reach and could carry it while the list is open.

`python3.12 table/check_screen.py --port 8870`, on the tip with the rulings in: "all held (1825 checks)".

## Stage 4b: every line that names a unit, as planned (Nov 30, 2026)

Written by the architect with the statements, before any code. The statements are G1 to G13 in `every_line_that_names_a_unit` in `table/check_screen.py`, with notes of that day in `every_limit_is_the_commanders` (E8) and `choosing_from_a_list` (F3, F8). A check that quotes a line of the page this stage rewrites is restated in its quotation only and listed here by the developer.

**In the stage:** Protected ships; Wait for, in LIMITS and on a landing; a written landing's Ships and forces, Land units and Supplied from, in YOUR PLAN and on its own paper; one registry of lines for the one list; `draftSet`, the one function that changes a draft; the count and the buttons of a line on one line; DONE in the paper's foot while the list is open; and the hook `window.flagplotTrial` with `trialModel`.

**Planned for it and not in it, with the reason:**

1. **A direct order's Detach, Join and Fuel from keep their ticks and choices.** Each names within one force or one hex: the ships of the force ordered, the forces lying with it, the forces that have an oiler. None of them grows with the side as the forces lines do, a list would add a touch and take none away, and the force's draft reads its choices from the page's controls, so the change would be a rewriting of how a force's order is drafted for nothing a player gains. The record's rule 3 names them; this is where the build parts from it. If the designer finds the force's paper unlike the rest it is taken up as a mend of its own.
2. **A row does not say the miles by sea.** A call of `measure` gives one distance, so a list costs a call for each place a unit lies: about a dozen on the 39 days and eighty on the trial's side of 60 ports and 20 forces at sea, each time a paper opens on a new place. The record that follows this one, "what can serve an order", gives every unit's miles in one answer; the rows take them from it. Until then the strip says the miles from the source, which is the distance the order turns on.
3. **A ship's class on her row** waits with the miles, for the same reason: it needs her entity read.

**The two things stage 4a showed, both in:** the count and CHOOSE FROM THE LIST share a line (G9); DONE is in the foot while the list is open, in a thumb's reach at 400 px, and an order cannot be signed from the list (G10).

**The hook is in the page that the public site ships.** It is three functions that send nothing and are called from nowhere; `web/check.mjs`'s statement 15 holds the shipped page as it did.

### What is judged by eye in stage 4b, at 1440, 1160, 760 and 400 px wide

- **First, before any code, what nobody has tried since the architect's mends to stage 4a,** each reported as seen and a fault reported at once and not mended inside this stage: rung 2's supply order at 1440 and 400; a paper at 1160 and 760 on the 39 days; Escape on a list over the plan's paper (`listOver()`); a boat's list; "and N more" with more than six named; "Nothing offered matches."; and rung 3's order to take a place, where a new player opens the list to name his one force and his one unit: what he sees, and whether rung 3's directive still reads true of the paper.
- **A supply order on the 39 days:** Protected ships not set, its list by force with a transport force's ships each with her tick and "All here", a ship named, CLEAR IT.
- **An order to seize an island with a landing written:** the landing's four lines in YOUR PLAN, each "As the order above" with its count and button on one line; a force and a unit named from the list; a source and a Wait for named, one at a time; AS THE ORDER ABOVE. The same on a landing written under an order in force, on its own paper.
- **The foot while a list is open:** the count and DONE alone, at each width; DONE under a thumb at 400.
- **The trial at size,** through `flagplotTrial()` in the browser's own tools, with a picture of each: the paper of the hold at 1440 and at 400; the list of ships and forces by force, by port and as one list, 160 offered; a port's name in the filter; "All here" on a port; forty forces named and "and 34 more" on the paper; the list of 120 air groups by place; of 80 land units; of 40 boats; of 60 bases for the source. How long each list takes to open and to answer a tick, as it feels and in milliseconds; that nothing is sent (the browser's network panel), and that a reload ends it.

## Stage 4b, as built (Nov 30, 2026)

Built by a developer against G1 to G13. `python3.12 table/check_screen.py --port 8850`, on the final files: "all held (2004 checks)". `cargo fmt --all -- --check` passes; `cargo test --workspace` was not run (it hangs on this machine), and `web/check.mjs` was not run (it needs the web build's module, which this worktree has not made); the hook is in the page the site ships, names neither the module nor the pack, and calls no tool of the door.

**What is in the page** (`table/index.html` only, with the check, `table/README.md` and `docs/manual.md`):

- `listLine[id]` is {name, items, has, apply, set, one, bys}. `lineBody(row, key, name, items, has, apply, least, how)` registers it (`items` is now a function, so the list sees a force read meanwhile; `how` is {set, one, bys}); `openList`, `listBody`, `listCount`, `listSync` and `closeList` read it and nothing of the limits model. A written landing's lines register under `pl-HEX-KEY` and keep their ids `pl-HEX-KEY-list`, `-count`, `-more`, `-back` and `pl-HEX-KEY-HANDLE` for a row; the limits' are `lim-KEY-...` as before. `drawLimits` forgets only the limits' lines and `drawPlan` and `drawLandingPaper` only the landing's (`forgetLines`), so a list of one is not shut by a redraw of the other.
- `lineItems` gains `protected`, `wait_for`, `landing_ships`, `landing_land_units` and `landing_source`; a transport force's ship has `of` (from `limTransportShips`) and, as a fact, her force's name.
- `protectedLine`, Wait for in LIMITS (`limLine`) and a landing's four lines (`planNamed`, in `landingRows`) take the form: nothing named, "Not set" or "As the order above", the count and CHOOSE FROM THE LIST; named, the rows, the count, the buttons and CLEAR IT or AS THE ORDER ABOVE. `planKind` and the drop-downs of those lines, "These ships" and "Use only these" are gone. `listGroups(items, 'of')` and `listBys('protected')` are new.
- `draftSet(scope, change, focusId)`; `limSet` and `planSet` are each one call of it.
- `limfoot` (the count, "and N more", CHOOSE FROM THE LIST on one line); `p-list-foot` in the foot, with `p-list-done` moved there; `#paper.listing .pfoot > :not(#p-list-foot)` hides the rest of the foot, so an order cannot be signed from the list.
- `trialModel`, `trialAnswer`, `window.flagplotTrial(counts)` and `TRIAL`, with `reach`'s one new first line.

**Where the build reads a statement, or parts from it, and the architect should see it:**

1. `draftSet`'s `change` may be null, which draws the line again and does nothing else: no touch of the limits, no asking of the staff. `closeList` reads only `listLine`, so it can only close through the line's `set`, and a `set` that marked the limits touched and asked the staff again at every DONE would be worse. G7's account of what `draftSet` does is of a change; a null one is the one addition.
2. G3 says Protected ships' list gives "a group for each force ... and then the ports' groups". `listGroups(items, 'of')` puts the forces' groups first and the ports' after, whatever the names' order; the other cases keep "a group comes where its first item comes".
3. A force's ship has her force's name as a fact (so a row on the paper and in "As one list" says whose she is). Under "By force" it says again what the group's head says: "Cargo ship 1 · Supply convoy" under "Supply convoy" (picture below). Remove the fact if the architect would rather the row say less.
4. Wait for in LIMITS and on a landing offers every task force (the yard's too, as the drop-down did), then the land units, each by name; a landing's Ships and forces offers the forces not at the yard, as it did.
5. The hook seats the model's hexes (its own: ports at (0..9, 0..5), sea forces and boats beyond) on hexes of the chart in hand, spread over it, because `placeOf` is null for a hex the map lacks and `layPieces` fails on it. `trialModel` is as G11 says and is pure; the seating is in `flagplotTrial` and touches nothing of how a real game is drawn.
6. The trial's refusal of `preview` is a refusal with the reason G12 gives; the page's `refusalWords` shows only "This is a trial at size." in the staff's reading (it cuts at the colon). The reason is as G12 has it; the reading shows less.
7. `.limlist.lnrows` in LIMITS and YOUR PLAN is not a box that scrolls (the new rows are up to six, two lines each, and the 190 px box the older lists have would have scrolled inside a scrolling paper). The targets line keeps its box.

**Existing checks touched, and why** (each restated in its quotation or in what its harness passes, its statement unchanged): `one_order_paper` counts `openPaper('staff'` twice (the hook's second); `every_limit_is_the_commanders` (E8: `planNamed` in place of `planKind`, "Use only these" absent; E9: Not set said by `limsaid` in `protectedLine` and `limLine`); `choosing_from_a_list` (the header of `lineBody`, its quoted text for the one-line foot, the list's count and DONE in the foot, `L.items()`, `L.set(` and `L.bys`, F13 through `draftSet`, F8's count of `#paper.listing` rules and `closeList`'s call); `your_plan_on_the_order_paper` (P6: `planNamed`); the harnesses of E, F, the face, the limits standing open and the paper at three sizes (the functions they cut gain `lineId`, `listBys` and `forgetLines`, and they pass a function for `items`, and a stub of `lineBody` where `limLine` now calls it). Nothing was removed, ignored or loosened. One clause went because the thing it tested went: F8's "DONE is in the page once, in the list's head" reads "in the paper's foot and not in the list's head", as the architect's note to F8 says.

**The first pass by hand, before any code:** no serious fault, none that left a player stuck. Seen and written down: (a) for a moment after a draft opens a line says "No ship named yet. 0 named of 0 offered" while the forces are read, and a list opened then grows as the reads land; it is so on the 4a page and is quick on a quiet machine; (b) "carries 3,000 t" wraps its "t" to a line of its own at 400 px on a supply order's ship row; (c) the list on a paper over the plan's paper closes on Escape and leaves both papers, as `listOver()` has it; (d) rung 3's order to take a place: the paper shows three lines each with "No ship named yet.", the count and CHOOSE FROM THE LIST, and he opens each list, ticks the one force, the one unit, the one base, and DONE: nine touches for three names, each list of one or two units; the directive's "name the Landing force, the Saltmere battalion, and Saltmere as its source, and set the risk under LIMITS" is true of the paper, which names the same three lines in the same order; (e) "and 9 more" and "Nothing offered matches." read as intended. Pictures are named below.

**By eye (widths 1440, 1160, 760 and 400), pictures in `/Users/amitpeer/.claude/projects/-Users-amitpeer-Documents-FlagPilot/da53f573-e6f3-44fc-becb-79cce211facf/tool-results/`:** a supply order's Protected ships not set, listed by force and named with CLEAR IT at 1440 (`mcp-Claude_Browser-blob-1796033594415-0enrbx.jpg`, `...1796033595545-6sh1ye.jpg`, `...1796033596451-vyl9jv.jpg`), at 1160 (`...1796032123712-l0j2na.jpg`, `...1796032130713-2eu75d.jpg`), at 760 (`...1796033602561-kcmrnf.jpg`) and at 400 (`...1796033605625-dysybh.jpg`); an island order's landing at 1440 (`...1796033630652-jrrb6u.jpg`, `...1796033641928-garaze.jpg`), 1160 (`...1796032733111-6m0w9c.jpg`, `...1796032744133-cp4rgl.jpg`), 760 (`...1796032748239-6lcbxt.jpg`) and 400 (`...1796032756593-meace3.jpg`); the same on its own paper at 1440 (`...1796033675005-ex86kd.jpg`, `...1796033685743-heddm6.jpg`), 1160 (`...1796033694644-94luhy.jpg`), 760 (`...1796033697738-l3ax09.jpg`) and 400 (`...1796032794185-9ceg9l.jpg`, `...1796032803135-e0xdp6.jpg`); the foot while a list is open at 1440 (`...1796033642761-84656z.jpg`, `...1796033686535-23wvgr.jpg`), 760 (`...1796033703841-mppp78.jpg`) and 400, DONE 96 by 40 px at the window's foot (`...1796032753109-l71uo5.jpg`). What looks wrong or crowded: at 760 a landing's own paper, lying over the plan's, is 448 px of a 800 px window, and between its head and its foot there is a line and a half of the landing (`...1796033697738-l3ax09.jpg`); the paper's size is stage 3's, the rows of the lines are this stage's.

**The trial at size** (`flagplotTrial()` on the 39 days' page, 1440 and 400 px; pictures: the hold's paper `...1796033226261-lq7ybn.jpg` (1440) and `...1796033340066-vt9igb.jpg` (400); ships by force `...1796033283139-t5s2po.jpg` (1440) and `...1796033343148-wio39d.jpg` (400); by port with "Trial port 7" in the filter `...1796033287613-33raf5.jpg`; forty forces named, "and 34 more" `...1796033269882-56bz9r.jpg`; air groups `...1796033293738-durtpj.jpg`; land units `...1796033295126-59sa2n.jpg`; bases `...1796033300069-g8u8l8.jpg`; boats `...1796033315345-ogneul.jpg`). Milliseconds in the page's own handler, from the click to the return, on a loaded machine: ships list open 6.3, by port 3.7, as one list 3.5, filter by a port's name 1.8, a tick 4.5, All here on a port 3.7, forty ticks 2.6 each (3.5 at most), DONE 2.5 to 3.3; air groups open 4.5 and a tick 3.4; land units 2.8 and 2.7; the 60 bases 3.0 and 3.8; the 40 boats 1.9 and 1.1. The next paint is not a figure this pane can give: an idle double `requestAnimationFrame` here took 17 ms or 1,500 to 2,000 ms from one try to the next. Nothing was sent: no `fetch` and no request of any kind were made over a run of opening a list, ticking and closing it, and the resource entries did not grow; a reload ends the trial. The one ordering the eye notes: the lists' "nearest first" is by the seated hexes, so Trial force 23 comes before Trial force 2.

### The architect's rulings on the build of stage 4b

Read on Nov 30, 2026, before the pull request was opened: the developer's three commits against G1 to G13, each check's body against its statement, the documents, the developer's pictures, and the paper in a browser on rung 3. Where this section and "Stage 4b, as planned", the rulings on stage 4a or the developer's account above differ, this section is what stands.

1. **A line that offers three units or fewer shows them all.** Stage 4a's ruling 1 left every line but a supply order's two with no row until a unit was named. On rung 3 an order to take a place then offered one force, one unit and one base, each behind a list opened to tick the one thing in it: nine touches for three names. Now `lineBody` asks for three rows where the order cannot do without the line, as before, and also wherever the line offers three or fewer, on every kind of line, a landing's and Wait for among them. It is one rule of how many rows a line shows, read from the line: what is named; then, where the line is needed or is short, the rest to three. Seen on rung 3 at 1440 and 400: the Landing force and Merrowdale, the Saltmere battalion and Saltmere each a row with its tick, three touches for three names; the hold on the 39 days is as stage 4a left it, since its lines offer more. F3 and G6 say so. One line of the page, by the architect.
2. **A read that fails is kept as empty for the life of a draft: a mend of its own.** `limGet` writes an empty answer where `get_entity` fails, so a list can come up short and say nothing, on the public site as under a bridge that drops a call. Not mended here: to ask again without asking for ever needs a count of tries and a word to the player when they are spent, which is a small design of its own. It goes to the manager as a mend, class 2, before stage 5.
3. **`draftSet` with no change stands.** DONE changes nothing and the paper is drawn again from the draft; it does not ask the staff. G7 describes a change; a call with none is a redraw and is the developer's to make.
4. **The forces' groups come before the ports' under Protected ships,** whatever the names' order. G3 says "and then the ports' groups"; the rule of where a group comes is for the other cases.
5. **A row does not repeat its group's head.** A ship under her own force said her force's name again. `listBody` leaves out of a row a fact that is its group's head. Three lines of the page, by the architect.
6. **The trial seats its hexes on the chart in hand,** so that the pieces can be drawn on whatever map is loaded; `trialModel` is pure and nearness is by the seated hexes. It stands.
7. **The trial's reading says "This is a trial at size."** The page's words for a refusal cut the reason at its colon. Enough for a hook nobody plays; G12's reason is what is sent.
8. **Wait for offers every task force, a force at the yard among them,** as its list did before this stage. It stands: this stage changes how a unit is named and not what is offered.
9. **The rows of a line are not in a box that scrolls, in LIMITS and YOUR PLAN as in FORCES;** the list of what to strike first keeps its box. It stands.
10. **The paper takes the window at 760 px and under.** The block of stage 3 opened at 759 px, a pixel short of the page's other narrow rules, so at 760 the paper was the short card of those rules, 448 px high in a window of 800, and a landing's paper over the plan's showed a line and a half. The block opens at 760 px now. T6 says so; its check finds the block by its first rule, since the page has an older block that opens the same.
11. **The checks test what the statements say.** F8's clause on DONE follows the note. The architect changed bodies only where rulings 1 and 10 change what is drawn: E5, E7, E11 and F5 hold again that a line of two or three shows its units, with one case added of a line of four that shows none; G4 and G5 hold the rows of a landing's short lines.
12. **Sound to merge** once CI reports success on the pushed commit. The check's result on the tip with every ruling in is in the line below.

Small things seen by the developer on stage 4a as merged and left: for a moment after a draft opens a line says "0 named of 0 offered" while the forces are read; at 400 px "carries 3,000 t" leaves its "t" on a line of its own. Both go with ruling 2's mend, which is about the same reads.

Not seen by the architect: rung 2's paper, the trial at size (the developer's pictures were read), Protected ships and a written landing in a browser, any paper at 1160.

`python3.12 table/check_screen.py --port 8870`, on the tip with every ruling in: "all held (2004 checks)".

## A read that fails: a mend, as planned (Nov 30, 2026)

Written by the architect with the statements, before any code: H1 to H6 in `a_read_that_fails` in `table/check_screen.py`. It is ruling 2 on the build of stage 4b, built as a branch of its own before stage 5; class 2, the table alone.

- **A read that fails is asked again, three tries in all,** and then kept as failed and said on the line: "1 named of 14 offered · 1 could not be read", with READ AGAIN. Three tries, half a second and a second and a half apart, ride out a call dropped by a loaded bridge without holding a player long where the fault stays.
- **A read that failed does not stop an order being signed.** The staff reads the order from the game and not from the page's lists; a short list is the page's fault to say, and the order is his to give.
- **While its units are read a line says "Reading what is offered."** and not "0 named of 0 offered".
- **"carries 3,000 t" keeps its "t"** with the figure.

It is held here and not in `docs/open-work.md`: it is one stage of this record's work, built before the next, and the manager has it.

To be tried by hand: a bridge stopped while a paper for a hold is opened on the 39 days (the three tries, the words, READ AGAIN after the bridge is back); the moment after a draft opens on a slow machine; rung 2's supply order at 400 px for the "t".

## A read that fails, as built (Nov 30, 2026)

Built by a developer against H1 to H6 (`a_read_that_fails`), in `table/index.html` alone, with the check, `table/README.md` and `docs/manual.md`.

- `limGet` asks `get_entity` up to `LIM_TRIES` (3) times, 500 ms after the first failure and 1500 ms after the second, and keeps `{ failed: true }` after the third. Every retry and every answer first looks whether `limEnt` is still the draft's own, so a draft put away is neither asked for nor written to.
- `limReading(ent)`, `limFailed(ent)`, `countSays(named, offered, reading, failed)`; `lineSays(key, named, offered)` (a small addition: it says `countSays` for the keys `ships` and `protected`, which are read through `limGet`, and `countWords` for every other key, a written landing's `pl-...` lines included). `lineBody` and `listCount` say their count through it.
- READ AGAIN (`lim-KEY-again`) is added in `lineBody`, after the count and before "and N more", on those two lines where `limFailed(limEnt) > 0`. It deletes the failed entries of `limEnt` and calls `drawLimits` and `listSync`; it sets nothing touched and asks the staff nothing. It cannot loop: a read that fails again is kept as failed after its three tries, and nothing draws again to ask it a fourth time.
- `limSupplyShips` writes `\u00a0t`.

**Existing checks touched (quotation or the helpers a harness cuts into node; each statement holds as written):** the four harnesses that cut `lineBody` and `listCount` into node (`render` in the stage 4a and 4b checks and the two later ones that list function names) gain `limReading`, `limFailed`, `countSays` and `lineSays` in their lists of functions; two text quotations, `countWords(named.length, list.length)` and `countWords(items.filter`, are now `lineSays(key, named.length, list.length)` and `lineSays(listKey, items.filter`.

**Where the page and a statement disagree:** none. Two small choices the statements left open: READ AGAIN draws the lines and puts the focus on CHOOSE FROM THE LIST of the line; the list's count (head and foot) says the same words as the paper's, and READ AGAIN is on the paper only, as H4 says.

### The architect's rulings on pull request 871

Read on Nov 30, 2026: the developer's two commits against H1 to H6, the body of `a_read_that_fails` against its statements, the documents and his account of the trial by hand.

1. **The line says "not all could be read", and no number.** As planned and built it said how many reads failed: "0 named of 15 offered · 16 could not be read". What fails is a read of a force, a base or a ship, and what is offered is units, so the two figures count different things and the second means nothing to a player. H3, the page's `countSays`, the check and the documents say "· not all could be read". Where this section and the plan or the account above have "1 could not be read", this is what stands.
2. **`lineSays` stands.** One place decides which lines say `countSays`; the statements had that decision in words and not as a function.
3. **The checks test what the statements say.** The four harnesses gained the new functions' names and two quotations follow `lineSays`; nothing else of an older check moved.
4. **Sound to merge** once CI reports success on the pushed commit. The check's result on the tip with ruling 1 in is in the line below.

Not tried by hand by anyone: Protected ships or a supply order's Ships with a read failing; an order signed while a read has failed; a real bridge stopped (the developer made the reads fail in the page).

`python3.12 table/check_screen.py --port 8870`, on the tip with ruling 1 in: "all held (2016 checks)".

## Stage 5: choosing on the chart, as planned, in two parts (Nov 30, 2026)

Written by the architect with the statements, before any code. The designer's words for it: "Need to also cater for large/huge scenario where there are hundreds of ships. Maybe the user can set ports and ships/task forces from the map?" The stage is cut in two, as stage 4 was: naming units on the chart is new, and moving the picks the page has is a change to what works.

**Stage 5a, naming units and bases on the chart.** The statements are K1 to K17 in `choosing_on_the_chart` in `table/check_screen.py`, with notes of that day in `the_face_and_the_fold` (B10), `every_limit_is_the_commanders` (E7) and `choosing_from_a_list` (F3). `the_submarines` quotes the line of `up` that hands a touch to a pick, which gains `units: pickUnits` and loses `source: pickSource`: it is restated in its quotation only. Class 2, the table alone.

What is settled for it:

1. **Every line that the list serves is answered on the chart too,** on every paper that has it: the five lines of an order to the staff and of a change of limits, Protected ships, Wait for, and a written landing's four. A unit with no place of its own (aboard, with no hex) is in the list and not on the chart. The source's own pick goes: the source is a line like the rest.
2. **The slip is along the top:** between the stop column and the menus from 1100 px, and the window's width under that, over the stop paper's head. The record had it "along the bottom" under 760 px in one place; the chart's own controls are at the bottom, and a player leaning in to find a force needs them.
3. **What is offered is ringed, in the side's blue, dashed; what is named is drawn whole,** as a march's places are drawn now: one way of saying "you may choose here" and "chosen" on the chart. The chart under the rings is washed with the paper's colour, and the pieces the line does not offer are faint.
4. **A place with several things names none at a touch:** it shows them in the slip, each with its tick. A port with a force and four ships is five things, and a touch must not guess.
5. **The staff is asked once, at DONE,** and not at each touch: a reading that changes under a paper nobody sees is work thrown away.
6. **Escape ends the pick and keeps what was named.** A pick is not a draft: what is named is on the paper to be taken off.

**Stage 5b, one way to pick.** The four picks of a place (a course's points, a march's place, a boat's station, the middle of Keep within) move to the slip: the paper draws back for them as for units, the slip says what is being picked and has DONE, and stage 3's rule that makes the paper a card during a pick goes. With them the three older faults stage 3 sent here, each of those picks: the card cut off by 16 px at 400 px while a place is picked; a button that still reads "DONE ON THE CHART" after Escape ends its pick; no prompt for a course's pick. Its statements are written when 5a is read.

### What is judged by eye in stage 5a, at 1440, 1160, 760 and 400 px wide

- **On the 39 days, a hold at Espiritu Santo:** CHOOSE ON THE CHART on ships and forces: where the slip lies and that it covers neither the stop column nor the menus; the chart eased down under it; the rings, dashed and whole, the counts ("3", "1/3"); the wash, and whether the chart can still be read under it; the faint pieces; a touch on a force alone at sea, on Espiritu Santo with its forces and ships (the rows in the slip), on empty sea; ALL IN VIEW after leaning in on one port, and TAKE BACK THE LAST; DONE, and the paper back at its line with the rows named and the staff's reading asked once. The same for air groups, land units and boats.
- **The source,** on rung 2 and on the 39 days: one touch names the base and brings the paper back.
- **Protected ships** on a supply order, and **a written landing's ships and its Wait for.**
- **Escape** in a pick; a pick begun from a change of limits over the plan's paper.
- **At 760 and 400:** the slip across the top with the names cut, the three buttons in reach, the chart's controls at the bottom still in reach, pinching to lean in with the slip up.
- **At size, through `flagplotTrial()`,** with a picture of each: 80 ringed places sat right back and leaned in; a port with a force and three ships, its count and its rows in the slip; twenty forces named and how the chart tells named from offered; ALL IN VIEW over a dozen ports; whether rings of neighbouring hexes run together sat right back, and at what lean they part; how long the chart takes to draw again after a touch, as it feels and in milliseconds.

## Stage 5a, as built (Dec 1, 2026)

Built by a developer against K1 to K17 (`choosing_on_the_chart`), in `table/index.html` alone, with the check, `table/README.md` and `docs/manual.md`.

- **Items** gain `hex` (`itemHex`): forces and single ships from their own place or their port's (set where the items are made, in `limPortShips`, `limShips`, `limSupplyShips`, `limTransportShips`), every other kind in `lineItems` by looking the handle up in `M` (air groups through `airPlace`). A unit with no place of its own has `null`.
- **CHOOSE ON THE CHART** is in `lineBody`, after CHOOSE FROM THE LIST (`P-chart`, click `startPick(key)`, `key` being the line's `listLine` key; K2 calls it `id`). `pickSource`, `stopSource`, `lim-source-pick` and the source's two prompts are gone.
- **The slip** (`#slip`, built by `slipBuild`, kept by `slipSync` and `hereDraw`), `startPick`, `endPick` (asks the staff once, by a `draftSet` of the line's scope with a change that changes nothing, as `draftSet` with no change asks nothing), `leavePick` (what `dropPaper` calls), `pickUnits`, `pickName`, `pickChange` (one entry of `pickDone` for each thing done), `pickUndo`, `pickAll` (`screenOf`, `pickBox`, `inView`), `litPlaces`, `slipNames`, `fadePieces` and `pieceFaint` (a piece's tile has its own materials; none is shared). `draftSet(scope, change, focusId, quiet)`; `limSet` and `planSet` pass `picking === 'units'`. `coverTop()`, `viewY` (the negative of half the slip's height, as `viewX` is the cover's own sign), `coverRight` counts a slipped paper as 0. Escape ends the pick before the generic branch. Drawn in `drawMarks`: the wash right after the base chart, the rings and counts last. `drawLimits` and the plan's `drawPlan` redraw the slip if a late read changes what is offered.
- **Own choices where the statements left room:** on a screen under 1100 px the slip's buttons come before the names and the place's rows (at 400 px a port of six rows pushed them out of the slip's 46 vh); the slip's rows are the list's rows without a force's ships under them (they filled the chart); ALL IN VIEW names what is not yet named of the places in view; naming on a line that takes one ends the pick only when something was named.

**Existing checks touched (quotation or the helpers a harness cuts into node; each statement holds as written, but see the three marked):** B10 (the source's CHOOSE ON THE CHART is `lim-source-chart`; a touch goes to `pickUnits`; **marked: the check quoted `lim-source-pick`, `pickSource` and the old prompt, which K3 removes**), F3 (**marked: it held that CHOOSE ON THE CHART is on the source alone; F3's own dated note says it is on every line**), G9 (**marked: the same, for the foot**), the two quotations of `draftSet`'s header and of `limSet` and `planSet` in F13 and G7, the quotation of `up` in `the_submarines`, the harness of T10, which gives a paper a class list for `coverRight`, E7 (`lim-source-pick` is `lim-source-chart`), G3 to G6 and G7 (the foot's words and ids now end with CHOOSE ON THE CHART and `-chart`; G7 also exempts the pick's `pickChange` and `pickUndo`, which change a draft only through the line's set), and the helper lists of the harnesses that cut `lineItems`, which gain `itemHex`.

`python3.12 table/check_screen.py --port 8850`, on the final files: "all held (2081 checks)" (it runs `check_watch.py`).

**Where the page and a statement disagree:** none. Two things found by eye that the statements do not say: the stop paper's foot (NEXT DAY and CARRY ON) hangs under the slip below 1100 px, as the slip covers only the head; and `drawPlan` is declared twice in the page's script (the chart's plan marks at the top, the paper's YOUR PLAN part below), so the later one wins and `drawMarks`' call `drawPlan(u, ring)` reaches the paper's. That is older than this stage and not touched; it wants the architect's eye.

### The architect's rulings on the first pass of stage 5a (Dec 1, 2026)

The build's first pass was tried by eye in part and showed faults of design. Ruled before the second pass; the statements K1, K4 to K9 and K12 carry each as a dated note, and the full reading follows the second pass.

1. **A touch finds what the player sees.** It looks first for the piece or the base's tile under it, then for the hex under it, then for the lit place within one hex. He asked to name ports and forces from the map, and a touch on the mark he sees must name it.
2. **Where nothing lit is in view when a pick begins, the table turns to the nearest lit place,** as ON CHART turns it.
3. **The chart is moved once, by the slip's height as the pick begins,** and does not follow the slip as it grows.
4. **Under 1100 px the stop paper and the menus are put by for the pick,** and the drawer is shut. A paper for reading under the order paper is put by too, at every width.
5. **A land unit aboard is at her ship's force or port,** where the page holds it.
6. **A ring keeps inside its hex.** At 400 px sat right back a hex is too small to touch whatever is drawn in it; the player leans in, or uses the list, and the rings must at least not run together.
7. **The slip's buttons come before its names under 1100 px,** by the style. It stands.
8. **The slip's rows for a place leave out a force's ships.** It stands.

The developer's choices stand: the change that does nothing at DONE; `startPick` taking the line's key; a line that takes one ending its pick only when something was named; the wash under the rings; what makes a piece offered.

### A function declared twice, found by the manager: a mend of its own, ahead of the rest

`drawPlan` is declared twice in `table/index.html`, in one scope: `drawPlan(u, ring)`, which draws an order's plan on the chart, and `drawPlan(focusId)`, which draws YOUR PLAN on the order paper, added with decision 0232's step 3 (commit 8a817ae5). The later declaration is the one the page has, so the call in `drawMarks`, `if (planMarks) drawPlan(u, ring)`, draws the paper's part and no plan on the chart. Read in the page's text on `origin/main` by the architect: both are at the top of the page's one function, and no other function of the page is declared twice. Not looked at in a browser by him. It is a fault on the live page: with PLANS on, no order's plan is drawn on the chart, and has not been since that commit.

The mend, class 2, a branch of its own cut from `origin/main`, before stage 5a's second pass is merged: the chart's function is named `drawPlanMarks(u, ring)`, in its declaration and its one call; and `table/check_screen.py` gains one check in `page_scripts_parse` or beside it, that no function is declared twice at the top of the page's script (every `  function NAME(` of two spaces' indent has a name of its own). The architect is shown PLANS on the chart, on the 39 days with an order in force, before and after.

## Stage 5a, the second pass, as built (Dec 1, 2026)

Built against the architect's dated notes on K1, K4 to K9 and K12, in `table/index.html`, with the check bodies following them.

- `pickHex(tile, hex, lit)` (pure) and `tileHex`; `pickUnits(p, at)` asks `tileAt` for the piece or base's tile under the finger (`up` now calls `(p, e)`), then the hex nearest, then a lit place one hex off. `tileAt` opens no card during a pick: it only reads.
- `slipBase` is the slip's height after its first draw and before `slip-here` fills; `coverTop()` is `slipBase` during a pick and 0 after. `turnToLit` turns the table (`turnTo`) to the lit place nearest the order's place when none is in view as the pick begins.
- `startPick` puts the class `slipping` on the body and calls `setDrawer(false)`; `leavePick` takes it off. Style: `body.slipping #sheet { visibility: hidden; }`; under 1100 px `body.slipping .stoppaper, body.slipping .menus { display: none; }` (after the `:root` line of that block, which T11 quotes). The drawer stays shut after DONE.
- `aboardHex(u)` gives a unit aboard the place of the force or port whose ships (read, in `limEnt`) hold her first ship; no new call.
- A ring is the lesser of its figure and 0.42 (dashed) or 0.48 (whole) of the hex's radius on the chart: `0.42 * HEXR * 100` units.
- `drawPlan(u, ring)` is `drawPlanMarks(u, ring)`, in its declaration and its one call; nothing else.

**Existing checks touched:** the `up` quotation in `the_submarines` and K9 (`(p, e)`); the harness lists of everything that cuts `lineItems` gain `aboardHex`; K1's land-unit lines (unit 4 is aboard ship:1 and has her force's hex); the K6 harness (`coverTop` reads `picking` and `slipBase`).

`python3.12 table/check_screen.py --port 8850`: "all held (2086 checks)".

**Tried by eye (1440 px unless said), pictures in `/Users/amitpeer/.claude/projects/-Users-amitpeer-Documents-FlagPilot/da53f573-e6f3-44fc-becb-79cce211facf/tool-results/`:** rings smaller, base mark (`mcp-Claude_Browser-blob-1796113219803-8b7oag.jpg`); a touch on Espiritu Santo's mark names the place, six rows (`...1796113225397-tq42zj.jpg`); a touch on a force's tile, two forces at one hex (`...1796113230487-4gq1og.jpg`); one hex off a lone force names it (`...1796113235236-lvotrm.jpg`); "Nothing offered lies there." and the chart does not move (`...1796113240237-vpowrt.jpg`); day 1 land units: a touch on the transports shows four units aboard (`...1796113254695-hy1u5d.jpg`); air groups, ALL IN VIEW (`...1796113266910-eubj00.jpg`); 760 px, no stop paper or menus (`...1796113272072-nfb0jd.jpg`) and both back after DONE (`...1796113278734-3v9bt5.jpg`); rung 2 source and Protected ships (`...1796113375943-3quugt.jpg`, `...1796113381108-9p74xk.jpg`, `...1796113389778-mtqbv8.jpg`); the trial sat back at 1440 (`...1796113410286-xyth6s.jpg`) and at 400 (`...1796113415463-u14hbq.jpg`) and leaned in (`...1796113431466-badjez.jpg`, `...1796113441341-eeq8ep.jpg`).

**Staff readings at DONE** on a hold with every line answered: calls 40 before the pick, 40 after three changes, 41 after DONE: one.

**Still looks wrong:** with the rings kept inside the hex, they are nearly hidden under the port names and the tiles sat back, and at sea a force's tile covers its ring; leaned in the named ports show as thick blue rings, the offered ones as small dashes, and a force at sea shows no ring at all. The rings do not touch. Time to redraw: ALL IN VIEW 1.9 ms, TAKE BACK 0.9 ms (synchronous). Not tried: 1160 px, a change of limits over the plan's paper, a written landing, the course, march and station picks, 80 rings leaned in beyond the picture above, twenty forces named.

### The architect's ruling on the second pass of stage 5a: the marks are over the pieces (Dec 1, 2026)

The second pass built every ruling of the first and each was seen by eye. What it showed, in two pictures the manager and the architect both read: a named port's whole ring reads well; a force offered and not named has no mark to be seen, because her ring is painted on the chart inside her hex and her tile stands on it; and so the chart does not say what a touch will name, which is what the stage is for.

Ruled, with the figures in K8's note of this day: a mark is a ring laid level over its hex, above the pieces and drawn over them, from 0.50 to 0.64 of the hex's radius where the place is offered and from 0.40 to 0.68 with a disc inside where it is named; what the line does not offer is drawn at a quarter strength and the chart under the pick is washed harder. The architect's own ruling 6 on the first pass, that a ring keep inside its hex, is what hid the rings; the marks still do not touch their neighbours, since they stand round the hex and the centres are 1.73 of a radius apart. The architect did not build it: it is the pieces' own drawing, which he has not read, and it is the developer's third pass.

**The third pass by eye, in this order, each with a picture saved as a file. The first six are needed before 5a is merged.**

1. The 39 days, a hold at Espiritu Santo, ships and forces, at 1440 sat right back: every offered place found at a glance; then one force named and one port with all its things named.
2. The same paper, air groups: the forces' tiles that hold no group offered are faint, and it shows.
3. The trial at 1440: sat right back with 80 places; leaned in with twenty forces named among offered.
4. The trial at 400 px sat right back: the marks do not run together.
5. A pick begun from a change of limits over the plan's paper: the chart clear, both papers back at DONE.
6. A course set for a force, a march chosen for a land unit and a boat's station chosen, each to its end: the three picks of a place this stage does not move still work.
7. A written landing's Ships and forces picked on the chart.
8. One paper and one pick at 1160.

**These may wait for stage 5b's developer, who works the same pick:** a landing's Wait for; boats picked on a patrol; ALL IN VIEW over a dozen ports by eye (its time is measured); the time of a touch through the pointer's own path.

## Stage 5a, the third pass, as built (Dec 1, 2026)

Built against K8's note on the marks over the pieces, in `table/index.html`, with the check bodies following it.

- One group `pickMarks`, made again by `drawPickMarks()` at every change of the pick (`pickSync`, `startPick`) and removed by `leavePick` (`dropPickMarks()`). Each lit place is a `THREE.RingGeometry` mesh turned level (inner and outer from `pickMarkOf`, in parts of `HEXR`), a `MeshBasicMaterial` of `0x1f4e8c` that is `transparent`, `depthTest: false`, `depthWrite: false`, `side: DoubleSide`, `renderOrder = 5` (every piece's is 0, the name slips' 10), at y 0.2. A named place has a `THREE.CircleGeometry` of 0.40 of the radius at 0.45 inside. `pickMarkOf(place)` is pure: (n 1, named 0) {0.50, 0.64, 0.9, 0}; some named {0.40, 0.68, 1, 0}; all {0.40, 0.68, 1, 0.45}.
- `drawMarks` no longer paints rings; it paints the count past the mark (left edge and baseline `0.75 * HEXR * PX` from the centre) and the wash at 0.6. A tile the line does not offer is at 0.25.
- Both geometries are in the vendored three.js; no mark showed through the stop column or the slip (they are meshes of the chart's scene, under the page's papers).

**Existing checks touched:** K8's old ring, radius and wash checks became the checks of `pickMarkOf`, of `drawMarks` (the wash, no ring, the count) and of `drawPickMarks` (the mesh, the material, the group, its life); the faint figure in the K8 harness is 0.25.

`python3.12 table/check_screen.py --port 8850`: "all held (2086 checks)". Pictures are in `/Users/amitpeer/.claude/projects/-Users-amitpeer-Documents-FlagPilot/da53f573-e6f3-44fc-becb-79cce211facf/tool-results/` and named `mcp-Claude_Browser-blob-<n>-<tail>.jpg`: 1: `1796113753273-b23cj0` (offered), `1796113760026-spddkl` (one named, one port partly), `1796113766140-pb9113` (a port all named); 2: `1796113776747-mul0mh` (air groups); 3: `1796113787852-zizjws` (trial, 80 places sat back), `1796113801805-g6uvpp` (leaned in, named); 4: `1796113813030-9605j7` (400 px); 8: `1796113928727-oa1zge` (1160 px).

**Not tried:** a pick from a change of limits over the plan's paper (5), the course, march and station picks (6), a written landing's Ships and forces (7).

### The architect's full reading of stage 5a (Dec 1, 2026)

Read after the third pass and the tester's list, at the manager's merge of `main` into the branch: the whole of the stage's change to the page against K1 to K17 and their notes, each check's body against its statement, the documents, the developer's and the tester's pictures, and the page in a browser on the 39 days and through `flagplotTrial()`. Where this section and anything above it on stage 5a differ, this section is what stands.

1. **The marks are mended again, by the architect, and seen.** As ruled on the second pass they were found only by looking: thin rings in a blue that drew pale, among an order's plan marks at full strength. Now a mark is navy at full strength with a light edge; an offered place is an open ring from 0.46 to 0.70 of the hex's radius, a named place a whole disc, a place partly named a thick ring; a mark is drawn up to 2.4 times larger the further back the player sits; and an order's plan is not drawn while units are chosen. K8 has the figures. Seen at 1440 sat right back: on the 39 days, the hold's ships, six ringed places found at once and a force named become a disc; in the trial, sixty ports in chains of rings and the boats' tiles, which the line does not offer, plainly faint. Sat back the marks of neighbouring hexes run together as a chain, which is accepted: they part as he leans in, and a real side is not sixty ports in rows.
2. **Three checks stood twice in `table/check_screen.py`.** The third pass's commit of the check left a second copy of `every_line_that_names_a_unit`, `a_read_that_fails` and `choosing_on_the_chart` above the true ones, the copy of the last cut short and ending in a piece of another check. Python runs the later definition, so every check ran, and nothing false passed; the stale copies are taken out. The count of checks is as it was.
3. **`pickChange` and `pickUndo` change a draft only through the line's `set`,** and G7's check that `apply` is called from nowhere else rightly leaves those two out and holds them by a check of their own.
4. **The developer's choices stand,** as ruled on the first pass, with `tileHex`, `turnToLit`, `aboardHex` and the place of the under-1100 rule in its block.
5. **What the tester saw is enough for the six things asked before a merge:** a pick from a change of limits over the plan's paper; a course, a march and a boat's station each to its end; a written landing's ships; 1160 px.
6. **Sound to merge** once CI reports success on the pushed commit. The check's result on the tip with every change in is in the line below.

Left for stage 5b's developer, who works the same pick: a landing's Wait for; boats picked on a patrol; ALL IN VIEW over a dozen ports by eye; the time of a touch through the pointer's own path; the marks at 400 px with the mend of ruling 1, which the architect saw at 1440 alone; and the chart's own ease after a card opens or closes, which made the tester's clicks drift.

The tester's other finds are in `docs/open-work.md`, "Small mends": what of an order's plan is still not drawn on the chart, a mark left with PLANS off, and the transports' day of arrival that slips a day each day, which is not the table's.

`python3.12 table/check_screen.py --port 8870`, on the tip with every change in: "all held (2087 checks)".

## Stage 5b: one way to pick, as planned (Dec 1, 2026)

Written by the architect with the statements, before any code: J1 to J13 in `one_way_to_pick` in `table/check_screen.py`, with notes of that day in `the_paper_at_three_sizes` (T7) and `choosing_on_the_chart` (K15). Class 2, the table alone. A check that quotes a line this stage rewrites (`the_submarines` for a station, `land_unit_orders` for a march, `the_limits_on_the_paper` for the area, the Escape order in `the_fold_and_the_keys`) is restated in its quotation only and listed here by the developer.

What is settled:

1. **Every pick of a place takes the slip,** and the paper is put by for it as for units. The slip says the paper's heading, what is picked and the sentence the pick has now; for a course it lists the waypoints, each with its way out, and has TAKE BACK THE LAST. A station, a march and the middle of Keep within end at the touch that chooses.
2. **A direct order's small card is gone.** Stage 3 made the paper a card of 400 px while a place was picked so that the chart could be touched beside it; with the paper put by, the rule that did it goes, and the card that was cut off at 400 px with it.
3. **A march's pick is begun by a button,** as every pick is, and not by choosing March. Today the pick is on for as long as March is chosen, so the paper would be put by for as long.
4. **DONE ON THE CHART goes, everywhere:** the slip's DONE ends every pick. So does the button that still said it after Escape.
5. **Escape ends any pick and keeps what was chosen;** in a march's pick it no longer puts the march away.
6. **The chart's view settles in a third of a second** after a card or a paper opens or closes, where it took about two: a touch made while it moved landed beside what was aimed at.

### What is judged by eye in stage 5b

**First, before any code, on stage 5a as merged, each with a picture saved as a file; a fault is reported at once and not mended inside this stage:** the marks at 400 px, sat back and leaned in, and in 2D; a pick with a hold in force (its plan put by, and back after DONE); a landing's Wait for on the chart; boats picked on a patrol; ALL IN VIEW over a dozen ports in the trial, and TAKE BACK THE LAST; the time of a touch through the pointer's own path, in milliseconds.

**Then, of this stage, at 1440, 1160, 760 and 400 px:** a course of three waypoints set, one taken out in the slip, TAKE BACK THE LAST, DONE, the ticks set on the paper, signed; a march chosen on the chart on the Eastern Solomons five days, and chosen on the paper with no pick; a boat's station chosen and chosen again; the middle of Keep within moved, with the staff asked once; Escape in each of the four; each of the four begun at 400 px (the chart whole, the slip's buttons in reach, the stop paper and the menus away and back); a card opened and closed and a touch made at once after (the view still); a pick begun from a direct order over nothing and from a change of Keep within over the plan's paper.

## Stage 5b, as built (Dec 1, 2026)

Built by a developer against J1 to J13 (`one_way_to_pick`) and the dated notes in T7 and K15, in `table/index.html` alone, with the check, `table/README.md` and `docs/manual.md`. Pictures are in `/Users/amitpeer/.claude/projects/-Users-amitpeer-Documents-FlagPilot/da53f573-e6f3-44fc-becb-79cce211facf/tool-results/` and named `mcp-Claude_Browser-blob-<n>-<tail>.jpg`.

### What was built

- **`startPlace(kind)`** does for a place what `startPick` does for units (`picking`, the canvas's class, the paper's `slipped`, the body's `slipping`, the drawer shut, the slip built, `slipBase`), and lays no wash, makes no piece faint, draws no mark. `startRoute`, `startStation`, MOVE ON THE CHART and a march's new `l-march-chart` call it and nothing else. A march turns to the nearest of its places (`turnToNearest`, which `turnToLit` now calls too) where none is in view.
- **`placeSlip(kind, n)`** is pure and gives `{line, says}` as J3 has it. `slipBuild` and `slipSync` serve both kinds; `placeSync` draws a place's slip: the sentence in `slip-count`, a course's waypoints in `slip-here` (`routeOut(n)` is the one button that takes a waypoint out, on the paper's list and in the slip), `slipSays(words)` for "Touch open water." and "Touch one of the marked places.". TAKE BACK THE LAST is in a course's slip only.
- **`endPick()`** serves all five. For a place: `leavePick()`, then `showRoute` (course), `drawLimits('lim-area-move')` (area) or `paperShow` (station, march), the control that began the pick scrolled into view and focused (`PLACE_CONTROL`), `drawMarks`. It asks the staff nothing; `pickArea` is `endPick()` and then its own `limSet`, so the staff is asked once where the middle was moved. `stopRoute` and `stopStation` are gone, and so is every `say('picking'` and every "DONE ON THE CHART". Escape's first answer is `if (picking) endPick();`. `dropPaper` calls `leavePick()` for any pick. `endMarch` calls `leavePick()` where a march's pick is on.
- **A march:** choosing March starts no pick; the places are ringed as before (`drawMarks` draws `marchDraft`'s hexes whenever the paper or the card is open, so they stay ringed with the pick off and while it is on); `l-march-chart` begins the pick; a touch on a ringed place chooses it and ends the pick (`pickMarch`).
- **The style:** the six rules of T3 and T6 begin `#paper`; no `:has(#scene.picking)` remains. `#paper.slipped { display: none; }` was moved after the media blocks: it has the specificity of `#paper:not(.single)`, and the grid rule of the 1160 px block, which came later, would have shown a slipped paper at 1160 px and over. `.wphint` is gone (unused); the slip has rows of its own for waypoints (`#slip-here .wp`, `#slip button.wpx`).
- **`coverTop()`** is `slipBase` while any pick is on. **`easeView`** moves 0.35 of what is left in each step, both ways.

### Choices the statements left open

1. **Ticking Course, and opening a boat's paper, no longer begin the pick.** Before, both did, and the paper was a 400 px card beside the chart. With the paper put by for a pick, either would have put the paper away the moment it opened or as the player ticked Course, before anything else on it could be set. Each now shows its button (ADD ON THE CHART; CHOOSE ON THE CHART) and waits, as every pick does by J4, J5 and J6. J12 does not speak of how a pick begins; it is one more press for a station and a course. The architect may rule otherwise.
2. A touch the pick does not take (open water for a station, a ringed place for a march) is said in `slip-here` and replaces what was there; a course's waypoints are redrawn in `slip-here` by `placeSync`, so a message of that kind is not kept beside the list (a course has none).
3. At the end of an area's pick `endPick` draws the limits once and `pickArea`'s `limSet` draws them again with the new middle: two draws, one ask.
4. The march's turn is to the ringed place nearest the unit's place (`marchDraft.from`).

### Existing checks touched (quotation or mechanics only; each statement holds as written, but see the two marked)

T3 (`pick` is `#paper:not(.single)`), T6 (`two_w`), T7 (its body: the six rules begin `#paper` and the style holds no `:has(#scene.picking)`; the statement is amended by its dated note), K4 (`dropPaper`'s line is `if (picking) leavePick();`), K6 (`coverTop` reads `picking ? slipBase : 0`; **marked:** K6 says "with a pick on the chart", and the harness still gives `picking = 'units'`), K14 (the Escape order: `if (picking) endPick();` first, which J8 has; the statement is K14's amended by J8), **K15 (marked: its body is rewritten, since its statement is ended by its dated note: it held that the rule of stage 3 stands; it now holds that the style has no `:has(#scene.picking)` and that `#paper.slipped` comes after the media blocks)**, K17 (the march's sentence "Touch a marked place on the chart." for "Touch a marked place on the chart, or choose it from the list."), the helper list of K's harness (`turnToNearest`), the Escape order in `the_fold_and_the_keys` (its first entry), `the_submarines` (the station's lines: `'CHOOSE AGAIN ON THE CHART'` and `slipSays('Touch open water.')` where it quoted `picking === 'station'` and `say('picking'`), `the_limits_on_the_paper` (the tear-up's line of `dropPaper`). `one_way_to_pick`'s body is the developer's.

`python3.12 table/check_screen.py --port 8850`, on the final files: "all held (2127 checks)" (it runs `check_watch.py`; 2087 before, 40 of them in `one_way_to_pick`).

### Found on the way

- **Stage 5a by eye, before any code (nothing stuck a player; nothing mended):**
  - The marks at 1440, 2D, the trial sat right back (60 ports in chains of rings, boats faint): `...1796116175464-2xukop.jpg`. The marks read.
  - The marks at 400 px sat right back (taken just after a resize from 1440: the table lies to the right of the middle and is cut at the right edge; not seen again in later pictures at 400 px, so most likely the eased view still catching up after the resize, but not confirmed): `...1796116181516-wxscp2.jpg`. Leaned in at 400 px (neighbouring ports' marks overlap, as the architect accepted at 1440): `...1796116185964-szmpxu.jpg`.
  - A change of limits over a plan's paper (Hold Lunga in force, PLANS on): the plan's dashed ring and HOLD tag on the chart before the pick `...1796116255989-n70epm.jpg`, absent during it `...1796116306661-8p1rhf.jpg` (PLANS turned on during the pick), the papers back at DONE `...1796116311536-01l8aq.jpg`, the plan's marks back once the papers are closed `...1796116317365-ajh8r7.jpg`.
  - A written order's own Wait for (the Seize and hold paper, line "Wait for", 11 offered): the slip and two ringed places `...1796116333895-e5zbjp.jpg`, a touch on Lunga shows its four land units with ticks `...1796116338688-xh04wg.jpg`, one ticked, DONE, the paper back with the row named `...1796116343049-rftq02.jpg`. A landing written in YOUR PLAN under a signed order was not reached.
  - ALL IN VIEW over the whole trial named 159 of 160 `...1796116137557-4ut6f6.jpg`; TAKE BACK THE LAST named none `...1796116144050-wtjpmg.jpg`; leaned in over about a dozen ports it named 14 of 160 (the ports in the box and their things) `...1796116148153-e1rl12.jpg`, and TAKE BACK THE LAST returned to 0 with the button off.
  - A touch's time through the real pointer path (two touches by the browser's own click, a listener before and after the page's): 6.8 ms and 4.5 ms in the handler; two frames later took 375 ms in an idle pane, which is the pane's frame rate (18 frames a second measured, with the check running), not the page.
  - Boats picked on a patrol: **not reached.** A boat's order is a station; a patrol's boats are a forces line (`submarines`) the trial's paper does not offer, and the game's boat arrives on 26 Aug.
- **At 400 px a march's slip cuts the title:** "Combat Group A (5th Marines less 2/5) · Mar…": the line's name is what is cut, and it is the part that says what is picked. `#slip-title` is `text-overflow: ellipsis`; the architect may want the line first at narrow widths. Not changed.
- **The pane's frame rate sets the ease's time:** each step is per frame, so 0.35 per step is about 0.2 s at 60 frames and about 0.7 s at the 18 frames measured here.

### Judged by eye

1440 px: a course of three waypoints, the slip `...1796116556666-akeov9.jpg` and `...1796116561492-2p29ue.jpg`; one taken out in the slip and TAKE BACK THE LAST, one waypoint left, `...1796116565956-li3vc7.jpg`; DONE, the paper with its list and the two ticks `...1796116570885-o16w4y.jpg`; ticked "act there" at the first and "stand the night" at the second and signed: "Steam for 11°25′S 161°42′E (act there), then 11°25′S 163°45′E (stand the night), then 10°51′S 165°27′E." A march chosen on the paper with no pick (the button beside the places, nothing begun) `...1796116589547-w2xl2e.jpg`; on the chart `...1796116596091-8vreoa.jpg`; a touch away says "Touch one of the marked places." `...1796116600781-4lcvwh.png`; a touch on the east place chooses it and ends the pick `...1796116603615-wpm6ea.jpg`. A boat's station: the paper `...1796116916787-zjpdju.jpg`, the slip `...1796116923029-violr7.jpg`, a touch on land says "Touch open water." `...1796116928627-3gtcv4.png`, open water chooses and the button reads CHOOSE AGAIN ON THE CHART `...1796116928704-voiwqb.jpg`; chosen again by a second pick. The middle of Keep within `...1796116957408-obp254.jpg`: moved; **two `preview` calls went to the bridge, the same as any other change of this order's limits** (the toggle of "Strike first" also sent two), none from `endPick`. Escape in each of the four: the slip away, the paper back, what was chosen kept, the focus on the button that began it, and in a march's pick the march and its place stay chosen.

400 px: each of the four begun, the chart whole, the slip's buttons in reach, the stop paper and the menus away and back: course `...1796117054860-rvcsth.jpg`, one waypoint `...1796117059469-tvcbaz.jpg`, DONE and the paper the window's whole `...1796117064365-0wzjsf.jpg`, the stop paper and menus back after tearing up `...1796117069229-teg2x0.jpg`; a station (the sentence just fits the line) `...1796117078962-xebdf1.jpg`, chosen with no cut-off card `...1796117207251-y7tbi1.jpg`; a march `...1796117091191-epsbnx.jpg`; Keep within `...1796117108851-iyaj61.jpg`.

1160 px: a course's slip between the stop column and the menus `...1796117154129-v6qqg5.jpg`, the paper in two columns after DONE `...1796117159560-elmxns.jpg`. 760 px: a course `...1796117166709-pcy199.jpg`.

The ease: a card opened and closed, two pictures 64 ms apart show the chart a few pixels apart while it settles and no jump `...1796117139304-h05zuf.jpg`, `...1796117139368-9eumtw.jpg`. A touch made at once after (inside the settling) was not tried: the browser's tool takes longer than the ease.

### Not done or not verified

- 1160, 760: only the course; the other three at 1440 and 400 px. A march and a station at 1160 and 760 were not drawn.
- A pick begun from a change of Keep within over the plan's paper: not reached (no order in force of the kind has the line; the plan's change papers seen offer the forces lines, the source, Strike first and Risk).
- A landing's Wait for under a signed order, and boats picked on a patrol: not reached.
- The pick of units was not touched; K1 to K17 hold as before.

### The architect's rulings on the build of stage 5b (Dec 1, 2026)

Read at the manager's merge of `main`: the developer's three commits against J1 to J13, T7 and K15, each check's body against its statement, the documents, his pictures, and the page in a browser at 400 px. Where this section and anything above it on stage 5b differ, this section is what stands.

1. **A course begins by its tick, as it did; a boat's station by its button.** As built both showed a button and waited, a press more than before. The tick's own words are "Set a course on the chart", so ticking it begins the pick, and ADD ON THE CHART begins it again for more; one line of the page, by the architect, and seen: the tick puts the paper by and the slip says "Course · Task Force 16". A boat's paper is left as built: before this stage it began its pick as it opened, beside a paper still on the screen; now that a pick puts the paper by, a paper that went as it opened would be a paper not seen. A boat's station takes one press more than it did.
2. **`#paper.slipped` after the media blocks stands,** and so does K15's body, which holds what the note that ends K15 says: no rule of the style waits for a pick, and the rule that hides a slipped paper is later than the rules that size it.
3. **A march's turn to the ringed place nearest the unit stands.**
4. **The staff is asked once when the middle of Keep within is moved.** Read in the page: `pickArea` ends the pick, which draws the limits and asks nothing, and then makes the one change through `limSet`, which asks. The two calls the developer counted are what any one change of a limit makes.
5. **The slip's title says what is picked first,** then the order's heading, for every pick: "Course · Task Force 16", "Ships and forces · Hold Espiritu Santo". At 400 px a long heading cut the title short of the word that matters. K7 and J3 say so; one line of the page, by the architect.
6. **The view's step of 0.35 a frame stands.** It is a fifth of a second at sixty frames and longer on a slow machine; J11 says what it is. Nobody has made a touch at once after a card closes: the tools are slower than the ease.
7. **The checks test what the statements say.** The bodies restated in quotation follow lines this stage rewrote; the architect changed the five that quote the slip's title and the one that quotes the course's tick.
8. **Sound to merge** once CI reports success on the pushed commit. The check's result on the tip with every change in is in the line below.

Not seen by anyone: a march and a station at 1160 and 760; a pick begun from a change of Keep within over the plan's paper; a landing's Wait for under a signed order; boats picked on a patrol; a touch at once after a card closes; Escape from the keyboard itself (it was sent by script). Once, after a window was made narrow, the table lay right of the middle and was cut at the edge, and it was not seen again. These go to a tester with stage 6, which opens the same papers.

`python3.12 table/check_screen.py --port 8870`, on the tip with every change in: "all held (2127 checks)".

### The check's two bounds of time, loosened on the architect's word (Dec 1, 2026)

`main`'s own run on the merge of stage 5a failed at K16, "each call returns in under 50 ms (the slowest took 98.89 ms)", on a shared runner, the same check having held on the pull request's run and on every run before; the deploy was skipped for it. F14 has the same bound. Both now make each call five times and hold its best time to 250 ms, by a note of this day in each statement. A bound of time in this check is to catch a list or a pick grown slow enough for a player to feel, and not to measure the machine it runs on; no other check of `table/check_screen.py` holds a time.

## Stage 6: every order to the staff on the paper, as planned (Dec 1, 2026)

Written by the architect with the statements, before any code: V1 to V13 in `every_order_has_a_paper` in `table/check_screen.py`, with notes of that day in `the_paper_reads_as_the_order` (A9), `the_face_and_the_fold` (B5), `one_paper_for_every_order` (Q3) and `the_paper_at_three_sizes` (T4). Class 2, the table alone; no crate changes. The designer's answer to question 2 is its leave: an order against an enemy force opens the paper.

Three things settled from the code before the statements:

1. **`preview` takes an order against a contact.** Tried through a bridge on the Eastern Solomons: `set_intent` of `destroy_force`, with `search_only` and without, is read as any order; for a contact not held it answers "refused", "contact N is not held: the commander's picture holds no contact of that number". So no mend to a crate is needed, and a contact lost while the paper is open is a reading refused, said in the page's own words for it, "We no longer hold the report of the force." A preview of a contact that is held was not made, since the game tried held none: it is the developer's first job, and the stage stops if the staff's reading of one has no tree.
2. **The force of a carrier's or a station order is a blank of THE ORDER,** in the one form of a line and registered for the list and the chart as any line that takes one. It is the order's own key and no limit, so it is not in FORCES. The card offers each kind once, "Operate carriers from here" and "Station a surface force here", and the heading says the kind and the waters.
3. **A station order has a left column** once its force is a line of THE ORDER, and is no longer one column at a wide window.

What else is settled:

- **A contact's card keeps its two buttons and their words;** the choice of the distance leaves the card for the paper, where it is "Round the force", within 80 or 160 miles.
- **The strip of a contact says what its card says** (how many ships, what the heaviest was taken for, how old the report is) and nothing more of the enemy.
- **The heading of an order against a contact has no distance,** which is a blank; signed, the order is said with it, by the function that says it now. It is the difference a deny has (row 88 of `docs/rules/differences.md`), the table's own, and takes no row.
- **What is signed is one approval of a reading,** as every order to the staff; with nothing set on the paper, what is queued is the command the card's button sent.

The checks the record named for this stage that quote the card's buttons or open one of these orders by its button (`orders_on_the_card`, `follow_code`, `a_force_ordered`, `a_force_followed_through_a_bridge`, `a_refusal_at_dusk_through_a_bridge`, `the_empty_floor`, `the_orders_of_rung_three`, `the_staffs_reading`, `the_limits_on_the_paper`) are restated by the developer in quotation and in how they open the order, and listed here; what each holds of what reaches the engine is not changed.

### What is judged by eye in stage 6

**First, before any code:** through a bridge, a game in which the seat holds a contact (the check's own, `a_force_followed_through_a_bridge`, has one): `preview` of `destroy_force` and of the shadow for that contact, and what `with_change` holds (a tree, what it would hand in, its reason). If it holds no tree, stop and report.

**Then, at 1440, 1160, 760 and 400 px, with pictures saved as files:** a contact's card with its two buttons and no distance; the paper of DESTROY THIS FORCE (the strip, Round the force, FORCES unanswered, LIMITS, the reading) and of SHADOW IT; a force named from the chart for it; signed, and its line under SIGNED and YOUR ORDERS as before; a contact lost: an order drafted on a contact, the clock run until it is lost with the draft torn up and drafted again from a card that no longer offers it, and, where the game lets a paper stay open, the refusal's words; a card of open water with "Operate carriers from here" and "Station a surface force here" once each on the 39 days; the carrier's paper with the three likeliest forces, one named from the row, from the list and from the chart; a station order in two columns at 1440; each signed, with what is queued read from SIGNED.

## Stage 6, as built (Dec 1, 2026)

Built by a developer against V1 to V13 (`every_order_has_a_paper`) and the dated notes in A9, B5, Q3 and T4, in `table/index.html` alone, with the check, `table/README.md` and `docs/manual.md`. No crate changed. Pictures are in `/Users/amitpeer/.claude/projects/-Users-amitpeer-Documents-FlagPilot/da53f573-e6f3-44fc-becb-79cce211facf/tool-results/` and named `mcp-Claude_Browser-blob-<n>-<tail>.jpg`.

### The first job: the staff's reading of a held contact

Through a bridge on the table's copy of scenario 133, game A (the check's own; the seat holds contact 1 at (8,0), 2 ships, taken for cruisers): `preview` of `set_intent` with `intent_kind: destroy_force`, `contact: 1`, `distance: 2`, with `search_only` false and true. Both are read as any order is: no `status` (a refusal has `status: "refused"`), `preview` 1 and 2, `intent` 1, `command` echoing `{contact, distance, intent, intent_kind, kind: "set_intent", search_only}` (the page's `draftTop` now reads the distance and the force from it), and a `with_change` of `binds, commands, first_day_below, next_run, no_orders, orders, reason, runs, tree, would_hand_in`. The tree is the one every order has: `arcs`, `groups`, `sub_intents` (destroy: one task, "strike_ships" from base 1, with the bomber group; shadow: one task, "search_waters" from base 1, with the flying boats and an arc of 040 to 140 degrees, 600 nm), `no_orders`, `note`. So the paper's reading has a tree to draw and does: "The staff would take it up in these tasks:" with "Strike ships from base 1" and "Search the waters from base 1". Signed through the page: one `set_intent` queued, `{contact: 1, distance: 4, intent: 1, intent_kind: "destroy_force", kind: "set_intent", search_only: false}` where 160 miles was chosen on the paper, no limit.

### What was built (`table/index.html`)

- **`followOffer` (V1):** two buttons, DESTROY THIS FORCE and SHADOW IT, no `act(`, no choice of the distance; each calls `openPaper('staff', {target: {kind: 'contact', contact: c, name: 'the enemy force', q, r, v}, first})`. Where an order holds the contact the card says it and links it, as before.
- **`ends(target)` (V2, V9):** a contact target gives the two entries (`distance: 2`); waters give, after the patrol's entry, "Operate carriers from here" (`{intent_kind: 'operate_carriers', hex}`) once where the side has a force whose mission is 'carrier' and "Station a surface force here" (`{intent_kind: 'stand_at', hex}`) once where it has one of 'surface_combat'; neither has a `task_force`.
- **`draftHeading` (V3):** one new line for `destroy_force`: "Destroy" or "Shadow" "the enemy force reported at " and `hexWords` of the place. The carrier's and the station order's headings are what the function already said of the words with the force taken out ("Operate carriers from the waters about ...", "Station a surface force in the waters about ...").
- **THE ORDER (V4, V9):** the row `o-follow` ("Round the force", radios `o-follow-2` (chosen) and `o-follow-4`, whose words `showFollow` sets to `round(2)` and `round(4)`; `followDistance()`); `o-force`, the blank of the force, drawn by `drawOrderLine` with `lineBody` as a line of the one form: key `'force'`, name "The force", takes one, `bys: []`, the three likeliest (`least` 3), `lineItems('force')` from `limForces(kind)` (the side's task forces of the mission, by `farFrom` the waters then by name, each with a force's facts), registered in `listLine.force`, held in `draft.force`. `drawLimits` calls it, so any redraw of the paper redraws the blank and its registration; `dropPaper` empties it. `showParts` counts `o-follow` and `o-force` among THE ORDER's blanks, so a station order has a left column and is no longer `single`.
- **`stripWords` and `stripTarget` (V6):** the contact case, "N ships", "taken for X" (one ship) or "heaviest seen X", and `pulsesOld`.
- **`missing(kind, lim, floor, force)` (V10):** 'force' first for the two kinds where `force === null` (strictly: a call with no fourth argument is as it was); `draftForce()` is passed by `limAsk`, `limNeeds`, `askPreview`, `kindLine`, `sourceLine` and `needLine`. `NEEDS_WORD.force` is "a force"; `NOT_NAMED.force` is "No force named yet." (`need-force`).
- **`askPreview` (V7, V10):** `args.distance = followDistance()` for `destroy_force`; `args.task_force = draft.force` for the two kinds. Nothing else of what it sends changed.
- **`draftSet` (V11):** the scope 'order': the change, `drawOrderLine`, `limNeeds`, `limAsk`; quiet (a pick) the change alone. `endPick` ends a pick of the force through `'order'`.
- **`refusalWords` (V8):** `[/contact \d+ is not held/ ...]` gives "We no longer hold the report of the force."
- **`signStaff` (V7):** before the `approve`, for an order against a contact, `GIVEN_ON[contact] = {place, distance, search_only}` as the card set it. `draftTop` takes the distance, the force, the contact and `search_only` from the reading's `command`, so the reading's root line is said as the order is.
- **V12:** `endsInForce(e, target)` gives every order in force of the kind at those waters; `ordersHere` says each as a line with its link (`doingWords`, as before) and still offers the kind.
- **The style:** the force's line is drawn in `#o-force`, with copies of the rules `#p-face` has for a line (each as a rule of its own after the original, so no existing rule's text changed), and `#paper #o-follow .fl { flex: 0 0 auto; }`.
- **Words that went:** the buttons "Operate Task Force N from here" and "Station Task Force N here", the choice of the distance on the card, and the two sentences said when an order against a force was signed from its card.

### Choices the statements left open

1. `ends` entries for a contact end in `null`, as the others do.
2. A signed order against a force is said, as any order is, "Signed: order N. The staff takes it up at 1800."; its line under SIGNED and YOUR ORDERS is as it was.
3. `GIVEN_ON` is set when SIGN AND SEND is pressed, before the `approve` answers (the card set it before its `act` answered); a refused signing leaves it, as the card did.
4. The `o-force` blank's rules are copies of `#p-face`'s, since FORCES and THE ORDER are two parts of the paper and the line is one form; the alternative, moving the blank under `#p-face`, is not the architect's list.
5. A change of the distance asks the staff through `limAsk` (a moment's wait, the old reading may not be signed meanwhile), as a limit's change does; `showFollow` only shows the row and its words.
6. A station order or a carrier's order is not read by the staff until the force is named; the foot says "Not yet given: a force." and the reading's place is empty, as for a supply order without its floor.

### Existing checks touched

Quotation or the way an order is opened only; what each holds of what reaches the engine is unchanged, and `a_force_followed_through_a_bridge` now holds more of it (below).

- `follow_code` (harness): cuts `ends`, stubs `openPaper` and `placeOf`; a click of a button now records what `openPaper` was given, and the call "the card's button sent" is read from `ends(target)[first][1]`, which is what the paper signs with nothing set.
- `a_force_ordered`: the offered buttons (two, no distance), what each opens (target, first), what is sent with nothing set (the same keys, distance 2), the distance chosen on the paper (quotation of `followDistance`, `askPreview` and `openDraft`), the card calls no `act(`, and the quotation of `GIVEN_ON` (`GIVEN_ON[ge[1].contact] = { place: draft.contact.place, distance: followDistance(), ...`).
- `a_force_followed_through_a_bridge`: the order is read by `preview` (it has a tree) and signed by one `approve`; what is queued is the one `set_intent` of the card's keys, with no limit.
- `one_order_paper`: `openPaper('staff'` is in the page three times (the card's orders, the trial's hook, the contact's buttons).
- `the_paper_reads_as_the_order` (A9): the two force headings are the new two, and the two headings of an order against a contact are added; the harness cuts `hexWords`.
- `the_face_and_the_fold` (B11), `every_limit_is_the_commanders` (E4), `the_empty_floor` (C5): the quotations of `missing(...)` gain `draftForce()`; the harnesses stub `draftForce` (`choosing_from_a_list`, `every_line_that_names_a_unit` and `choosing_on_the_chart` likewise) and `drawOrderLine` where they run `drawLimits`.
- `one_paper_for_every_order` (Q3): the harness's list of the paper's ids gains `o-follow` and `o-force`.
- `the_paper_at_three_sizes` (T4): the harness's list gains the two; the station case shows `o-force` and is not single (the dated note), and the old case with nothing shown (`staleStation`) is as it was.
- `choosing_on_the_chart` (K4): the quotation of `endPick`'s `draftSet(`.
- `the_supply_orders_two_numbers` (O2): the quotation of `openDraft`'s calls gains `showFollow()`.

Not touched, and holding as they were (run in the whole): `orders_on_the_card`, `a_refusal_at_dusk_through_a_bridge`, `the_empty_floor` but for C5, `the_orders_of_rung_three`, `the_staffs_reading`, `the_limits_on_the_paper`. None of the older checks *states* a button or a signing word this stage changes in its doc comment.

### Judged by eye

Through a bridge on the table's copy of scenario 133 (game A for the contact, game B, where a report is dropped after 2 pulses and orders may be given inside a day, for the loss) and on the 39 days (one game, the Allies):

1440 px: a contact's card with its two buttons and no distance `...1796118870009-oj14lg.jpg`; DESTROY's paper unanswered (the strip, Round the force, FORCES with "No ship named yet.", LIMITS, "Not yet given: ships and forces, air groups.") `...1796118875317-philwh.jpg`; answered, with the reading `...1796118883127-ot6x85.jpg`; SHADOW at 160 miles, re-asked, the reading a wider arc `...1796118928155-cckefw.jpg`; signed, "Order: Shadow the enemy force reported at 12°00′S 165°27′E (8, 0), within 160 miles" under SIGNED and the order's rings on the chart `...1796118935494-wrf97o.jpg`; the card of the contact once an order holds it, "Shadow the enemy force ... · Order 1" `...1796118943117-sl98vq.jpg`; the open water's card on the 39 days with "Operate carriers from here" and "Station a surface force here" once each `...1796118976150-fmjj3t.jpg`; the carrier's paper empty, "No force named yet." `...1796118982501-vg7x49.jpg`; named from the row, the reading `...1796118996545-lmvpjk.jpg`; from the list, one named takes off the other `...1796119002638-ldvila.jpg`; from the chart, the slip with the force's place, a touch on the tile showing the two forces there `...1796119011972-n2qfve.jpg`, `...1796119036896-o6s1mj.jpg`, one ticked and the paper back `...1796119044639-hjhh06.jpg`; signed, queued `{hex, intent, intent_kind: "operate_carriers", kind: "set_intent", task_force: 2}`, and its line under SIGNED `...1796119053196-pwaz93.jpg`; a station order in two columns `...1796119065990-pw0j8g.jpg`, signed, queued `{hex: [-7, 5], intent_kind: "stand_at", task_force: 4}`, both lines under SIGNED `...1796119077765-gk8v12.jpg`; after a day, the card at the waters of the carrier's order says "Operating Task Force 11 from here · Order 1" and offers both kinds again `...1796119119001-g5neze.jpg`; a contact lost with the paper open, the reading "The staff refuses it: We no longer hold the report of the force.", SIGN AND SEND waiting `...1796119209796-eztrf7.jpg`, and after the clock the contact's card, "This contact is no longer held ..." `...1796119229664-52aqfo.jpg`.

1160 px: the carrier's paper in two columns `...1796119150706-li7p4w.jpg`; DESTROY with air groups named `...1796119332581-jmwnl8.jpg`. 760 px: the carrier's paper, one column, the window's whole `...1796119153970-vnvtpm.jpg`; DESTROY `...1796119331793-gtm86e.jpg`. 400 px: the contact's card `...1796119301246-jj1wad.jpg`; DESTROY `...1796119313828-m1dque.jpg`; the pick of air groups from the chart (the slip, ALL IN VIEW) `...1796119321863-zl3o9a.jpg`; the carrier's paper `...1796119158138-gy2jyu.jpg` and its pick of the force from the chart `...1796119165748-eluhmp.jpg`.

### Found on the way

- **The tile, not the ring, is touched.** A touch on a force's ring from the chart said "Nothing offered lies there." until the touch was on the force's tile; as the architect ruled for K9 (the tile first).
- **The card at 400 px** lies against the window's left edge (no gutter); not changed by this stage.
- **SIGNED says "the carrier force"** for a signed operate-carriers order from before the day, with no name; as the queue entry is worded, as it was.
- **YOUR ORDERS says "Station Placeholder night force B at ..."** for a signed station order on the 39 days; the name is the game's, as it was.

### Not done or not verified

- DESTROY/SHADOW papers at 1160 and 760 were seen with air groups named, not with the reading open.
- A contact lost: the paper stays open only where the clock is moved by something else, as game B allows; the clock was run by a call through the bridge, and the contact's card after the loss was drawn after the page's own NEXT PULSE.
- The station order at 1160, 760 and 400 px was not drawn (the carrier's paper, the same blank, was).
- `python3.12 table/check_screen.py --port 8850`, on the final files, "all held (2205 checks)" (2127 before; 78 more: the 45 checks of `every_order_has_a_paper`, the two that each of its runs in node adds, and the new asserts of the restated ones). A first run on the same files went through a wrapper that goes on past a failed check instead of stopping: no check failed in it, and it ended "all held (2205 checks)".

### The architect's rulings on the build of stage 6 (Dec 1, 2026)

Read at the manager's merge of `main`: the developer's commits against V1 to V13 and the notes of A9, B5, Q3 and T4, the body of `every_order_has_a_paper` against its statements, every older check he restated, the documents and his account of the pictures.

1. **What reaches the engine is what reached it,** and the checks hold it. For an order against a contact the page's own `askPreview` is held to send the card's keys with the distance chosen and no `task_force`, and the game through a bridge is held to queue, after one `preview` and one `approve`, the one `set_intent` the card's button sent, with no limit. A carrier's and a station order send `task_force`, `hex` and their kind as before. `follow_code` reads "the call the button sent" from the entry the button opens, which is what is sent when nothing is set on the paper.
2. **The first job found what was hoped:** the staff reads an order against a held contact as any order, with a tree, and the stage did not stop.
3. **The older checks were restated rightly.** `a_force_ordered` no longer holds a distance chosen on the card, since there is none: the distance is 2 until the paper's choice is 4, and V4 and V7 hold that. T4's case of a station order says "not single", as its note of this stage has it, and its case of a paper with nothing at its left still says single. `orders_on_the_card`, `a_refusal_at_dusk_through_a_bridge`, `the_orders_of_rung_three`, `the_staffs_reading` and `the_limits_on_the_paper` needed nothing and hold.
4. **The developer's choices stand:** the fourth argument of `missing` tested for null and nothing else; a change of the distance asked through `limAsk`; `GIVEN_ON` set as SIGN AND SEND is pressed, as the card set it; the force's blank outside `p-face` with the rules of a line of its own.
5. **Sound to merge** once CI reports success on the pushed commit. The check's result on the tip is in the line below.

Not drawn by anyone: a station order at 1160, 760 and 400; DESTROY and SHADOW at 1160 and 760 with the reading open.

Found by the developer and older than the stage, each to the mend that follows it (the architect's rulings on what the tester found, below): YOUR ORDERS says "Station Placeholder night force B", a word a player is never to read; SIGNED says "Operate the carrier force from" with no force named.

`python3.12 table/check_screen.py --port 8870`, on the tip after the merge of `main`: "all held (2205 checks)".

### The architect's rulings on what the tester found on stage 5b, and four small mends (Dec 1, 2026)

A tester tried stage 5b by hand with real clicks and keys. What passed: Escape from the keyboard in all five picks; a march and a station at 1160 and 760; a pick from a change of Keep within over the plan's paper; a landing's Wait for under a signed order; boats picked on a patrol; the table in its place after a window is made narrow. What did not, and the ruling on each. The mends are the architect's, on a branch of their own cut from stage 6's tip, `claude/order-paper-pick-mends`, with a dated note in each statement they touch.

1. **A touch straight after a card closes missed, the chart still moving under it: mended.** The view moved a share of what was left at each frame drawn, so on a page that draws few frames it took seconds. It moves by the time gone now (J11's note): the same third of a second on any machine. The chart still moves when a card closes, since it is centred on the part nothing covers; what was wrong was how long it took.
2. **At 1160 px the slip lay over the Staff button: mended.** From 1100 px the slip's right edge is 280 px from the window's (K5's note). Seen at 1160: the slip ends 100 px short of the menus.
3. **A long order's heading was cut out of the slip's title: mended.** The title has the slip's full width from 1100 px and runs to two lines (K5's note). Seen at 1160 with a patrol's heading: said whole.
4. **At 400 px a card's lower buttons lie under the chart's controls: held in open work.** It is the card's and older than this record's stages; it is taken up with the card's own layout at a narrow width, with the card that has no gutter at its left.
5. **"Placeholder" in YOUR ORDERS: mended.** `sayIntent` said a carrier's and a station order with the force's name as the file has it; it says it through `cleanName` now, as every other name on the table is said. A player never reads that word.
6. **SIGNED says "Operate the carrier force" with no force named: held in open work,** as a small mend: the entry names its force and the line that says it does not find her.
7. **A ring that moved at 400 px when the slip grew:** the view does not follow the slip's height (`slipBase`), and the architect could not make it move; the likeliest cause is the first fault, the view still on its way when the place's rows came. It is tried again with the first mend in.
8. **What the tester felt, which is no fault and is told to the designer:** a hold given from the chart alone took twelve touches, and for fifteen ships and seventeen air groups the list was quicker; the chart was quicker for the source. That is as it should be at that size. The chart earns its place where there are many places and the commander knows where his forces lie; ALL IN VIEW names what is in view and the count says how many that was.

Tried by the architect in a browser at 1160 on the 39 days: the slip and the menus, and the title in two lines. Not tried by him: the view's ease on a slow page, which wants the tester's five touches again; "Station Night force B" in YOUR ORDERS.

`python3.12 table/check_screen.py --port 8880`, on the tip of the mends with every change in: "all held (2205 checks)".

## Stage 7: an order in force reads as its paper, as planned, in two parts (Dec 1, 2026)

Written by the architect with the statements, before any code, by an architect who took the work over at stage 6's end and read the record, this file and the page first. The record's stage 7 is cut in two, as stages 4 and 5 were: the order itself, and the landings a commander writes under it. The first lays out the plan's paper; the second moves a landing's lines on three papers that share one function (`landingRows`) and takes a landing's lines out of the tree, and each is enough to read in one pull request.

**Stage 7a, the order itself.** The statements are IF1 to IF12 in `an_order_in_force_reads_as_its_paper` in `table/check_screen.py`, with notes of that day in `limits_in_force`, `reason_limits_as_links`, `the_plan_paper_marks_whose_line` (W5), `every_limit_is_the_commanders` (E11), `every_order_has_a_paper` (V13) and `limits_stand_open` (L6). `a_reason_leads_to_his_line` is not restated in 7a: R5 is of a landing's line and waits for 7b. Class 2, the table alone, with one row of `docs/rules/differences.md`.

What is settled for it:

1. **The plan's paper stays a paper that is read,** as the record has it: on `#sheet`, under the title THE PLAN, at the sheet's width and in one column at every width. It has no foot and no signature.
2. **A row is changed by CHANGE, which opens the paper of a change of limits, as now.** A change to an order in force is itself an order: the staff reads it, it may be tried, it is signed and may be taken back. A row answered in place would give this paper a draft, a reading and a foot, and it would be a second order paper.
3. **The parts and their order:** the line "Order N · given day D", which stands where a draft's head line stands and keeps its words; the heading; the strip; THE ORDER; FORCES; LIMITS; THE STAFF'S PLAN; then the folds and WITHDRAW THIS ORDER as now. YOUR PLAN comes between FORCES and LIMITS with 7b.
4. **The heading is the order in the table's words,** as YOUR ORDERS says it, and the tree's root is drawn bare, as it is in a draft's reading. The order is said once.
5. **A deny is said with its distance once signed, wherever an order is said.** `sayIntent` says "Deny the waters round Lunga Roads, within 80 miles". This ends row 88 of `docs/rules/differences.md`: the difference was that the distance was in no words once signed, and the heading of this paper could not say the order as given while `sayIntent` left it out. The row is struck through in 7a's pull request, as the page's ended rows are, with: "Made on Dec 1, 2026 (decision 0252, stage 7a): `sayIntent` says a deny with its distance, so YOUR ORDERS, THE ORDERS, SIGNED and the plan's paper say it as its draft's heading did. The words of the place still differ, "the waters about" on a draft and "the waters round" once signed; that is the table's and stands." The developer writes the day the code is made.
6. **THE ORDER says the kind's own blanks as sent, and none can be changed:** the two numbers of a supply order, a patrol's waters, the distance round a force, the force of a carrier's or a station order. No command changes any of them on an order in force, so the rows have no CHANGE. A deny has no part THE ORDER, as on its draft.
7. **FORCES and LIMITS are the rows the LIMITS fold held, divided as the order paper divides them,** the risk first in LIMITS. Each row keeps its id, its words and its buttons. There is no fold.
8. **The rank is the last row of LIMITS:** "Rank: first", or "Rank: Not ranked", with THE ORDERS, which opens at this order's line. It is a fact and sends nothing, as on a draft.
9. **Pursuit is a row of LIMITS,** out of the fold RISK AND TIMING. It is the one thing on the paper that was sent from behind a closed fold, which rule 2 ends for the order paper and which the designer's first words were about. Its words, its three choices and what each sends are as they were. The fold keeps what is tried and sends nothing.
10. **The staff's part is labelled THE STAFF'S PLAN.** It is where a draft's paper has THE STAFF'S READING: the plans with their APPROVE and CANCEL, the plan as ordered, and the tree.
11. **The strip is the place as a link and then the facts a draft's strip has,** with the miles by sea from the source the order has. For an order against a force the box that says what is followed stands there, as now.

**What is kept as it is, and why it is said:** LEAVE TO THE STAFF stays the word on every set row of the plan's paper, a narrowing limit's among them, where the order paper says CLEAR IT. E9 has it from decision 0245, which the designer agreed; it is told to him as a difference and is not changed here.

**Stage 7b, the landings of his.** Planned here; its statements are written when 7a is read.

1. **YOUR PLAN on the plan's paper,** between FORCES and LIMITS, on an order to seize and hold an island: a row for each landing under the order. A landing of his has its name, YOURS, its lines open with CHANGE and the way back each has now, and GIVE IT BACK TO THE STAFF; a take the staff has yet to form has "left to the staff" and WRITE IT where it is offered now. The fold "LIMITS · ..." of a landing goes: nothing that is sent is behind a fold. In the tree his landing keeps its line and its mark and loses its lines, and a reason's link to his landing (R5) leads to its row of YOUR PLAN.
2. **A written landing's nine lines, in the paper's order, on every paper:** By the end of; then Ships and forces, Land units, Supplied from; then Risk, Not before, Wait for, After, Knowledge. On the landing's own paper they stand under the paper's labels: By the end of in THE ORDER under the paper's sentence, the three in FORCES, the five in LIMITS, and the part headed "THE LANDING · ..." goes; the paper then has two columns at a wide window. In YOUR PLAN, on a draft and on the plan's paper, they stand under the landing's own row in that order with no label between them: a second THE ORDER, FORCES and LIMITS inside YOUR PLAN would read as the paper's own.
3. **The order they are shown in is not the order they are sent in.** `LANDING_LINES` is the model's and gives the bodies their places in what is sent, which a refusal is read back by; it is not reordered. The order shown is a list of its own.
4. Restated with it: `the_plan_paper_marks_whose_line` (W6, W9, W10), `a_reason_leads_to_his_line` (R3, R5), `your_plan_on_the_order_paper`, `every_line_that_names_a_unit` (G4, G5), `limits_stand_open` (L2) and `one_paper_for_every_order` (Q8).

### What is judged by eye in stage 7a

**First, before any code, on this branch as cut (stage 6 and the pick mends), each with a picture saved as a file; a fault is reported at once and not mended inside this stage.** These are what a tester found on stage 5b and the last architect mended without seeing, and what nobody drew of stage 6:

1. Five touches, each made straight after a base's card closes, on a force's tile at sea: how many land on what was aimed at. Before the view was eased by time they missed 5 of 5.
2. At 400 px, a pick of ships and forces on a hold: a touch on a port with several things, so that the slip grows with its rows. Whether the ring under the finger moves.
3. On the 39 days, a station order signed for the night force: YOUR ORDERS says "Station Night force B at ..." and the word "Placeholder" is nowhere on the page.
4. A station order's paper at 1160, 760 and 400 px.
5. DESTROY THIS FORCE and SHADOW IT at 1160 and 760 px with the reading open.

**Then, of this stage, at 1440, 1160, 760 and 400 px, with pictures saved as files:**

- **Rung 2, the supply order in force:** the paper from YOUR ORDERS: the heading, the strip with Thornwick's men, stock and days and the miles from Saltmere, "Never below" and "Each run brings", the ships and the source with CHANGE, the risk first in LIMITS, "Rank: Not ranked" and THE ORDERS, THE STAFF'S PLAN with its tree. Set beside the draft of the same order: that each thing is where the draft had it.
- **The 39 days:** an order to seize and hold an island in force and its plan waiting (APPROVE and CANCEL in THE STAFF'S PLAN, a landing of his still under its line in the tree, WRITE IT); a hold; a cover; a deny, with its distance in the heading, in YOUR ORDERS and under SIGNED; a patrol; a carrier's order and a station order with "The force: ..."; an order against a force, with what is followed in the strip's place and "Round the force: ...".
- **The rank:** two orders ranked on THE ORDERS, then each plan's paper ("Rank: first", "Rank: second"); THE ORDERS from the row, opened at that order's line and marked, and the way back to the plan's paper, if the page gives one.
- **Pursuit** as a row of LIMITS on an order that has it; a choice pressed, the paper read again with it pressed.
- **CHANGE and LEAVE TO THE STAFF** from a row of FORCES and from a row of LIMITS: the change's paper over this one, signed, and the plan's paper read again with the row changed.
- **A link:** "From your order: ..." under a task, and a YOUR LIMITS link in a WHY from a draft's reading, each bringing the row into view and marking it.
- **A plan paged to the next and back; SHOW ON CHART; an order that is ended; a game that is watched** (no CHANGE, no THE ORDERS, no pursuit's choices).
- **At 400 px:** that every row's words and buttons fit the sheet with nothing cut, and the heading of a long order wraps.

### Found on reading, and not this stage's

- **A patrol is said in hexes once signed, whatever the chart shows.** `sayIntent` says "Patrol the waters within 2 hexes of ... with submarines" where the draft's row and the card say miles (`round`). It is the deny's fault of row 88 in another form, and wants a row of its own or a mend with 7b.
- **"given day 2"** at the head of the plan's paper is a day's number where the table says dates elsewhere (`dateOf`). Left as it is: its words are held by `limits_in_force` and `orders_and_signed`.
- **THE ORDERS opened from the plan's paper** takes the sheet; whether it gives a way back to the plan is not known and is on the list above.
- **LEAVE TO THE STAFF on a narrowing limit of an order in force,** against CLEAR IT on a draft, as said above.
- **SIGNED's "Operate the carrier force" with no force named** and **the card's lower buttons under the chart's controls at 400 px** are still held in open work, from the rulings on the tester's finds.

## Stage 7a, as built (Dec 1, 2026)

Built by a developer on `claude/order-paper-stage-7`, in `table/index.html` and `table/check_screen.py` and nowhere else among the code; no crate. Pictures are in `/Users/amitpeer/.claude/projects/-Users-amitpeer-Documents-FlagPilot/da53f573-e6f3-44fc-becb-79cce211facf/tool-results/`, each named below by its file name after `mcp-Claude_Browser-blob-`.

### What the first job found, on the branch as cut, before any code

1. **Five touches straight after a base's card closes, on a force's tile at sea: 5 of 5 landed on what was aimed at** (Transports, Guadalcanal, the 39 days, 1160 px; the base card of Espiritu Santo closed, the touch made 200 ms later at the tile's settled place, pointer events sent from a script, on an idle machine). The chart moves for about 255 ms after the card closes (224 px of it in the case tried) and the tile was within 2 px of its settled place at 200 ms. Not tried: a person's hand, or a machine under load. Pictures: `1796121133002-hcjgpt.jpg` (the chart, the tiles), `1796121178054-yzp4ce.jpg`.
2. **At 400 px, a touch on a port with several things (Espiritu Santo, seven forces): the ring did not move.** The slip grew from 106 to about 365 px and the place's ring stayed where the finger was (5 px of a 1600 px picture, 2.5 px). Pictures: `1796121194228-0hkaxy.jpg` (before), `1796121198913-hvrmwc.jpg` (after).
3. **A station order signed for Night force B on the 39 days: YOUR ORDERS says "Station Night force B at 13°09′S 163°24′E" and "Placeholder" is nowhere on the page.** SIGNED, before the day is ended, says "Order: Station the force at 13°09′S 163°24′E (4, 2)" with no force named (the held item of the tester's finds, item 6; it is `signedLine`'s). Pictures: `1796121231456-cw97ma.jpg`, `1796121251762-0raqx7.jpg`.
4. **A station order's paper, as the branch had it**: at 1160 `1796121256729-5898wr.jpg`, at 760 `1796121260063-whsfdn.jpg`, at 400 `1796121260329-bqsizs.jpg`; its draft at 1160 `1796121224306-6npwd3.jpg`. Nothing cut off at any width.
5. **DESTROY THIS FORCE and SHADOW IT with the reading open**, on the table's copy of scenario 133 (the game of `a_force_followed_through_a_bridge`): at 1160 `1796121321050-ts82va.jpg` and `1796121343777-ygi2l5.jpg`, at 760 `1796121324357-dyvss3.jpg` and `1796121341439-0t58cb.jpg`. The reading is shown under THE STAFF'S READING after the ships and air groups are left to the staff; nothing cut off at either width.

No fault was found by the first job beyond item 3's SIGNED line, which was already held.

### What was built

IF1 to IF12, as stated. `readPlan` puts, in this order: the line; the heading `h3.ptitle#plan-title` (`sayIntent(top, {})`); the strip `#plan-strip` (`planStrip`) or `followPaper`'s box; THE ORDER `#plan-the` (`orderPart`, from the pure `orderRows`); FORCES `#plan-forces` and LIMITS `#plan-limits` (`planLimits`, which now returns `{ forces, limits }`, each a part made by `planPart`, or null where it has no row; its rows are made by `planLimitRow`, the old loop's body, then `pursuitRow` and `rankRow`; the division is the pure `planKeys`); THE STAFF'S PLAN `#plan-staff`; then the folds, WITHDRAW THIS ORDER and the foot as before. The pure `rankSaid` says the rank's words. `sayIntent` says a deny with `round(i.distance)`. `.sheet .doc .pp`, `.pl`, `h3.ptitle` and `#plan-strip` are the style. The strip's measure is kept in `planNmKept` by the pair of base and place and is drawn only while the sheet still shows that order.

### The older checks restated, each in what it cut or quoted

`limits_in_force` (the quote of `doc.appendChild(planLimits(top))`, now `doc.appendChild(lims.limits)`; the quote of `'Pursuit'` in RISK AND TIMING, now `id = 'plim-pursuit'`); `every_limit_is_the_commanders` (E9's two quotes of `planLimits`, now of `planLimitRow`; E11's harness, which reads the two parts of what `planLimits` returns and now defines `WATCH`, `readOrders`, `act` and `readPlan`, and cuts `planLimitRow`, `planPart`, `pursuitRow` and `rankRow`); `the_stop_paper` (its quote of `doc.appendChild(first)` and `doc.appendChild(shown)`, now of `staff.`); `every_order_has_a_paper` (V4's count of "Round the force", which is now said twice on the page, once as the draft's label and once as THE ORDER's row: it counts the label's markup); the check of the watched seat's paper (its quote of `var following = followPaper(top);`, now of `var following = followPaper(top),`). `NODE_PRELUDE` gained `round`, which `sayIntent` now calls: ten harnesses cut `sayIntent` and none of them defined it. `reason_limits_as_links`, W5, V13's body and the quote near `planLimits` at the head of this page's checks needed nothing beyond their notes of Dec 1 and hold as written.

### What was found by eye on this build, 1440, 1160, 760 and 400 px

- **The plan's paper reads like the order paper to a player who knows it**: the heading in the table's words, the place and what the side holds of it under it, THE ORDER, FORCES, LIMITS with the risk first and the rank last, then the staff's part. Rung 2's supply order in force at 1440 `1796122089055-umyxtc.jpg` ("Thornwick (5, 0) · 1,000 men · 20 t of supply · 4 days at 5 t a day · 200 miles by sea from Saltmere", "Never below 5 days of supply", "Each run brings 10 days more", the ships and the source with CHANGE and LEAVE TO THE STAFF, the risk, "Rank: Not ranked", THE STAFF'S PLAN), at 400 `1796122094153-ay700u.jpg` and `1796122097852-r1z9fu.jpg`, at 760 `1796122100339-bqcn61.jpg`, at 1160 `1796122102430-cfzk1f.jpg`. The draft of the same order was not drawn beside it; each row stands in the part the draft has it in.
- **The 39 days at 1440**: an island order with its plan waiting, APPROVE PLAN and CANCEL PLAN in THE STAFF'S PLAN, a landing of his still under its line, WRITE IT, no strip and no THE ORDER `1796121811649-140997.jpg`, `1796121816090-5kcd0u.jpg`; a hold, a cover, a deny (heading "Deny the waters round 13°44′S 165°07′E, within 80 miles", YOUR ORDERS and SIGNED the same) `1796121848423-7ii5qn.jpg`; a patrol, a carrier's and a station order with "The force: ..." (read as text; the station order `1796121496489-s6tc2m.jpg`). An order against a force at 1160, in the strip's place the box of what is followed, "Round the force: within 80 miles" `1796122254546-cche96.jpg`. At 400: a deny `1796122122252-2r7w7q.jpg` (the heading wraps to three lines), a patrol `1796122329995-zgz9sb.jpg`, a carrier's order `1796122338430-t1pjth.jpg`; nothing cut off at 400 on any of them (the sheet's scroll width equals its width).
- **The rank**: "Rank: first" on one order, "Rank: second" on another `1796121899541-6ht2q7.jpg`. THE ORDERS from the row opens at that order's line (4), which is marked for about two seconds and has the focus; the list's ← BACK returns to the plan's paper of that order `1796121855816-oyle9k.jpg`.
- **Pursuit** is a row of LIMITS; GO AND REPORT pressed and the paper read again with it pressed `1796121910331-wez3ce.jpg`.
- **CHANGE and LEAVE TO THE STAFF**, from a LIMITS row (the risk to press: the change paper over the plan `1796121932511-q310qw.jpg`, signed, the plan read again "Risk: press" `1796121943623-2etdd9.jpg`) and from a FORCES row (Air groups to None, signed, "Air groups: None" with CHANGE and LEAVE TO THE STAFF, LEAVE TO THE STAFF signed, "Left to the staff" `1796121952596-hxqkpr.jpg`, `1796122004632-r91j2v.jpg`).
- **The two kinds of link**: "From your order: Risk: press" under a task of an order in force brings the risk's row into view, marks it and puts the focus on its CHANGE `1796122044627-l25hh6.jpg`; "the base it is supplied from" in a task's WHY brings the row Supplied from into view, marked, with the focus on its CHANGE.
- **A plan paged to the next and back** (5 and 4 of 7); **SHOW ON CHART** closes the sheet and marks the order ON CHART under YOUR ORDERS `1796122141130-rx68p7.jpg`.

### What was not drawn or not tried

- The 760 and 1160 pictures of the 39 days' orders other than the station order and the supply order (they are one column, as the supply order shows).
- **An order that is ended, and a game that is watched, were not seen in a browser.** A watched game was begun and given two orders from the agent's door, but its stop paper has no YOUR ORDERS list to open the paper from; IF8 and IF9 hold the watched paper in node (no CHANGE, no pursuit, the rank said with no button), and an ended order has no row of rank and no buttons there too.
- A person's touch after a card closes (item 1), a slow machine.

### Where the page and a statement disagreed, or a choice was made

1. None disagreed. The statements were built as written.
2. `planRow` is a function of the page already (a landing's row of YOUR PLAN); the new row is `planLimitRow`. `planLimits` returns `{ forces, limits }`, so its callers (the paper, E9's and E11's harnesses) read two parts.
3. IF4 says the source is "the order's own, or the one the staff chose": the page reads `limFromState(top.limits).source`, then `supplied_from.base`; with neither the strip has no miles (a hold with no source: "Espiritu Santo · (7, 6) · 2,120 t of supply"). For a place that is neither a base of ours nor waters, the facts are those of an enemy place (`M.estimates`); a take or a neutralise of a place the side holds nothing of has the link and the miles only.
4. The heading is not capitalised again: `sayIntent` begins every kind it says with a capital.

### Seen, older than this stage, and not mended

- **The box `followPaper` makes is run together in the sheet**: "Reported2 shipsTaken forcruiserWhere12°00′S 165°27′E (8, 0)AgeReport 1 pulse old" (`1796122254546-cche96.jpg`). `kv`'s grid is styled for `.card .kv` only. It was so before the stage; a rule `.sheet .doc .follow .kv` like the card's would end it.
- **A patrol's heading says hexes, its THE ORDER row miles**: "Patrol the waters within 2 hexes of 12°00′S 162°03′E with submarines" over "Patrol these waters, within 80 miles" (`1796122329995-zgz9sb.jpg`). This is the item found on reading, now seen on one paper.
- SIGNED says "Station the force at ..." with no force named, before the day ends.

`python3.12 table/check_screen.py --port 8853`, on the final files: "all held (2254 checks)" (2205 before: 49 more, the checks of `an_order_in_force_reads_as_its_paper` less the one that failed). `grep "^def " table/check_screen.py | sort | uniq -d` prints nothing; `cargo fmt --all -- --check` passes. `cargo test --workspace` was not run, as the brief says.

### The architect's rulings on the build of stage 7a (Dec 1, 2026)

Read at the manager's merge of `main`, which brought decision 0248: the developer's four commits against IF1 to IF12 and the dated notes, the body of `an_order_in_force_reads_as_its_paper` against its statements, each older check he restated, the documents, his pictures' account, the merge's three resolutions, and the page in a browser on a patrol in force. Where this section and "Stage 7, as planned" or the developer's account above differ, this section is what stands.

1. **The merge is right, and IF6 was the statement's to mend.** Decision 0248 gives a supply order the three waits (`offersWaits`), and main's `lineOffered` is the one that says so; `planKeys` reads it, so a supply order in force has Not before, Wait for and After among its LIMITS, the rows its plan's paper had on main before this stage. IF6 named a supply order's rows as they were before 0248 and failed on the merged tip for that alone. IF6 has its dated note and its check the six rows. Row 88 struck beside main's rows 89 and 90, and the README's line with both sides' words, are as they should be. Nothing else of IF1 to IF12 is touched by 0248: an enemy base's "Keep it supplied" is a card's, and an operation has no paper yet.
2. **The box of what is followed is set out as on the card.** In the sheet its four facts ran together, since the grid of a card's facts was styled for the card alone. Two rules of the style, by the architect, give `.sheet .doc .follow .kv` the card's grid. It was so before the stage, and 7a put the box where the strip stands, so it is mended here. Seen in a browser by a box of that class put into an open plan's paper: the facts stand in two columns. Not seen on an order against a force in a real game.
3. **A patrol is said by the chart's measure once signed.** `sayIntent` said "within 2 hexes of" whatever the chart showed, and this paper then had hexes in its heading over miles in THE ORDER. It says "Patrol the waters within 80 miles of ... with submarines" where the hexes are not shown, and the words it had where they are. One line of the page, by the architect, with a dated note on IF3; the quotation in `the_submarines` follows it. Seen in a browser on the table's patrol game: the heading, YOUR ORDERS and the row of THE ORDER all say 80 miles. It needs no row of `docs/rules/differences.md`: no record's words differ from it.
4. **SIGNED's "Station the force at ..." with no force named stays in open work,** with "Operate the carrier force": before the day ends the entry's force is not looked up by the line that says it. One mend for both, not this stage's.
5. **The developer's choices stand:** `planLimitRow` for the row, since the page has a `planRow`; `planLimits` giving its two parts; the strip's source read from the order's own limit and then from the staff's choice, and no miles with neither; a base that is its own source left out; the heading as `sayIntent` gives it.
6. **The checks test what the statements say.** The older bodies were restated in what they cut and quote: `limits_in_force`, E9, E11's harness, `the_stop_paper`, V4 (which counts the label's markup now that the words stand on the page twice), the watched seat's check, and the prelude's `round`. None was loosened.
7. **What the first job showed is enough.** Five touches after a card closes all landed; the ring at 400 px moved 2.5 px as the slip grew, which a finger does not see; "Placeholder" is nowhere in YOUR ORDERS; stage 6's papers nobody had drawn have nothing cut off. The five touches were a script's on an idle machine; a person's hand on a slow one is still not tried.
8. **`main` moved again while this was read** (pull request 872, the staff's cruise build: crates, and rows 91 to 95 of the differences page). It is not merged here; the manager merges it and the check is run again on that tip before the pull request is merged.
9. **Sound to merge** once `main` is in, the check holds on that tip and CI reports success on the pushed commit.

Not seen by anyone: a watched game's plan's paper and an ended order's (held in node); an order against a force with the box mended, in a real game; the draft beside the order in force.

`python3.12 table/check_screen.py --port 8870`, on the tip with `main` as the manager merged it (decision 0248) and every ruling in, the release `sim-cli` built there: "all held (2263 checks)".

## Stage 7b: the landings of his, as planned (Dec 1, 2026)

Written by the architect with the statements, before any code: YP1 to YP12 in `the_landings_of_his_read_as_the_paper` in `table/check_screen.py`, with notes of that day in `limits_stand_open` (L2), `one_paper_for_every_order` (Q8), `the_paper_at_three_sizes` (T4), `every_line_that_names_a_unit` (G4, G5), `your_plan_on_the_order_paper` (P6), `the_plan_paper_marks_whose_line` (W6), `a_reason_leads_to_his_line` (R3, R5) and `an_order_in_force_reads_as_its_paper` (IF11, IF12). Class 2, the table alone; no crate and no document of the rules changes. It is as "Stage 7b" under "Stage 7, as planned" has it, with these settled:

1. **The order the lines are shown in is `LANDING_SHOWN`:** By the end of; Ships and forces, Land units, Supplied from; Risk, Not before, Wait for, After, Knowledge. What is sent is made by the model from the limits and not from this list, and `LANDING_LINES` is left as it is.
2. **On the landing's own paper** By the end of stands under the paper's sentence in THE ORDER, the three in FORCES and the five in LIMITS. The part headed "THE LANDING · ..." goes, with its line of what is set: every line stands open on the paper. The foot says no line of the limits and there is no row of rank, as on a change of limits. The paper has two columns at a wide window.
3. **In YOUR PLAN the nine lines stand under the landing's row, in that order, with no label between them.**
4. **YOUR PLAN on the plan's paper has a row for a landing of his and for a take WRITE IT is offered for,** and none for a take of the staff's in force, which is the staff's and is in its tree. The rows are in the tree's order.
5. **In the tree a landing of his keeps its line and its mark** and has no lines or buttons; a link to his landing leads to its row of YOUR PLAN.
6. **Decision 0248 changes nothing here:** its waits are a supply order's, and stage 7a's `planKeys` has them. An operation's paper is that record's own step.
7. **LEAVE TO THE STAFF stays** on a landing's set lines, as on the order's.

### What is judged by eye in stage 7b, at 1440, 1160, 760 and 400 px, with pictures saved as files

- **First, before any code, on 7a as merged:** an order against a force in force, with the box of what is followed (stage 7a's ruling 2: the four facts in two columns, at 1440 and 400); an ended order's plan's paper, if a game gives one; the draft of a supply order beside the same order in force.
- **A draft to seize and hold an island on the 39 days:** a landing written, its nine lines in the new order, each set once (a force from the list and from the chart, a base, a day, Wait for, After, Knowledge with its days, Risk), the reading asked, a line refused and marked, signed; what is queued read from SIGNED, the same as before the stage for the same choices.
- **The landing's own paper,** from WRITE IT on a plan that waits: the sentence and By the end of in THE ORDER, three lines in FORCES, five in LIMITS; two columns at 1440 and 1160, one at 760 and 400; the list and the chart from a line of FORCES and from Wait for; a line refused, marked where it stands; DRY RUN; signed.
- **The plan's paper of that order:** YOUR PLAN between FORCES and LIMITS, a landing of his with its lines open and YOURS, a take with "left to the staff" and WRITE IT; CHANGE and LEAVE TO THE STAFF on a line, signed, the paper read again; GIVE IT BACK TO THE STAFF, its paper, signed, and the row saying "Given back to the staff from 1800." with no button; the tree with his landing's line and no buttons.
- **The links:** "your landing at Lunga" in a reason and YOUR PLAN in a WHY, from the plan's paper and from a draft's reading; YOUR LIMITS "on your landing at Lunga": each at the row, marked.
- **At 400 px:** a landing's row on the plan's paper with every line set: nothing cut off, the buttons in reach.

## Stage 7b, as built (Dec 1, 2026)

Built by a developer on `claude/order-paper-stage-7b`, in `table/index.html` and `table/check_screen.py`, with this file and `table/README.md`; no crate and no document of the rules. Pictures are in `/Users/amitpeer/.claude/projects/-Users-amitpeer-Documents-FlagPilot/da53f573-e6f3-44fc-becb-79cce211facf/tool-results/`, each named below by its file name after `mcp-Claude_Browser-blob-`. The browser pane was small, so the widths 1440, 1160, 760 and 400 were set by the viewport and the pictures are of what the page drew at them, scaled.

### What the first job found, by eye, on 7a as merged, before any code

1. **The box of what is followed is a tidy grid.** An order against a force (the table's copy of scenario 133, game A, DESTROY THIS FORCE, a day run): the four facts stand in two columns, label and value, at 1440 `1796123140893-czit5o.jpg` and at 400 `1796123144929-ixmppb.jpg`; nothing runs together.
2. **An ended order's plan paper was not seen:** no game of the three tried gives a way to it (YOUR ORDERS lists orders in force).
3. **The supply order in force beside its draft** (rung 2, Thornwick in force, a draft of Dunmarrow's): they read alike in their three parts, THE ORDER ("Never below 5 days of supply", "Each run brings 10 days more" against the draft's two blanks), FORCES, LIMITS with the risk first, Keep within, Protected ships, Not before, Wait for, After and the rank last. In force `1796123194255-h5elui.jpg`, the draft `1796123207232-tm14kq.jpg`. Two words differ: the draft says "Ships" and "From", the paper "Ships and forces" and "Supplied from". The paper also has Pursuit before the rank.
4. **A patrol in force says miles everywhere:** "Patrol the waters within 80 miles of 13°09′S 162°03′E with submarines" as the heading and in YOUR ORDERS, "Patrol these waters, within 80 miles" in THE ORDER `1796123234102-hwx8gl.jpg`.

### What was built

YP1 to YP12, as stated. `LANDING_SHOWN` stands beside `LANDING_LINES`, which is as it was. `landingParts(l)` makes the nine rows in the order the model gives them (so each row, its id, registration and way back are what they were) and returns `{ the, forces, limits }`: `the` is the one row of By the end of, `forces` and `limits` are lists; `landingRows(l)` is the three in one list. `planPlace` is unchanged and draws `landingRows(l)`.

The landing's own paper: `openLanding` puts a `div#p-landing-the` under the sentence in `p-unit` (THE ORDER), shows `p-limits`, and no longer shows `p-plan`; `drawLandingPaper` forgets the landing's lines for the list (`forgetLines(true)`), puts By the end of there, three rows in `p-face` and five in `p-limits-body`, marks the sentence `notsent` where the landing itself is refused, calls `showParts()` (so FORCES shows and the paper is not `single`), and keeps the focus. `landingRow(key)` finds a line in the three places; `landingFocus` and the refusal's scroll use it. `landingHead` is gone, so is "THE LANDING · ...", and `planHead` does nothing on this paper. Rules of the style for `#p-landing-the` are the other rows' (a separate block, so the rules the older checks quote are as they were).

The plan's paper: `yourPlan(tree)` walks the tree in its order and makes `planPart('plan-yours', 'YOUR PLAN', rows)` from `hisRow(t)` (a landing of his: head with the name in bold and YOURS, its lines open in `LANDING_SHOWN`'s order by a sort at the draw, since `hisLineRows` is as it was, "Given back to the staff from 1800." and GIVE IT BACK TO THE STAFF) and `writeRow(t)` (the name, "left to the staff", WRITE IT). `readPlan` puts it before LIMITS after the tree is made, and `paperNode` appends neither: `hisBlock` and `writeBlock` are gone. `readPlan(root, N)` marks `.planrow[data-his=N]` and brings it to the middle, else the task's line as before; `limitJump` needed no change, since its rows now stand in YOUR PLAN and it finds them by `data-his`.

What any command sends is what it sent: a landing with every line set sends, under `writtenUnder` and `writtenAlone`, the same bodies in the same places on the page as it stood at 7a (the check keeps the figures); `LANDING_LINES`, `landingBodies`, `landingsSent`, `writtenUnder`, `writtenAlone` and `refusedAlone` are untouched, and `git diff` shows `hisLine`, `hisLineRows`, `giveBackQueued` and `whoseLine` untouched. The queue of one island order with a landing written and every line set (Lunga, in the game of the 39 days) read: the order, its forces limit, Tulagi's take, Lunga's take with its day, then its forces, not before, wait for, after, knowledge and risk, in that order.

### The older checks restated, each in what it cut or quoted

`limits_stand_open` L2 (no "THE LANDING" and no `landingHead`); `one_paper_for_every_order` Q8 (the landing's paper shows LIMITS and FORCES through `p-face` and not `p-plan`); `every_line_that_names_a_unit` G4 and G5 (the harness cuts `landingParts` and indexes the rows by part, `kinds[:4]` is By the end of first; G5 reads `landingParts`); `an_order_in_force_reads_as_its_paper` IF12 (cuts `yourPlan`, `hisRow`, `writeRow`; no 'LIMITS · ' in the page); `the_plan_paper_marks_whose_line` W9 and the check of W4's calls (cut `hisRow`, `yourPlan`) and P6 (cut `landingParts`); and four not named in the notes, each in what it quoted and nothing more: `every_limit_is_the_commanders` E8 (its clause that `landingHead` holds ABOVE is gone with the function; the harness cuts `landingParts`), U1 and U2 of `a_landing_written_under_an_order_in_force` (U1's cuts `hisRow` and reads `t.write` in `yourPlan` and `WRITE IT` in `writeRow`, with none in `paperNode`; U2's list of own functions has `writeRow` for `writeBlock` and no `landingHead`). T4, G13 and the rest needed nothing.

### What was found by eye on this build

- **A draft's YOUR PLAN** (the 39 days, Guadalcanal and Tulagi): By the end of, Ships and forces, Land units, Supplied from, Risk, Not before, Wait for, After, Knowledge under the landing's row with no label between them, each set once (the ships from the list, the land units, the wait from the list, a base ticked, the days and the risk from the lists, Knowledge a count no older than 3 days). The list opens from a line of YOUR PLAN `1796123927883-27dnkt.jpg` (the draft before a landing is written), `1796123944839-g1ossq.jpg` (all set); a line the staff refuses (Risk press, wider than the order) is marked in the warning ink where it stands and the foot says "The staff refuses it." `1796123951871-eds64r.jpg`; signed, SIGNED reads "Order: Seize and hold Guadalcanal and Tulagi · Supplied from: Espiritu Santo · Yours: the landing at Tulagi, the landing at Lunga." `1796123967671-23wfxk.jpg`. At 400 px `1796124457712-s2pv4r.jpg`, at 760 `1796124461870-i2f25p.jpg`, at 1160 `1796124465118-wjgm83.jpg`; nothing cut off.
- **The landing's own paper** from WRITE IT on a plan that waits: two columns at 1440 `1796124209435-3gxwx8.jpg` (the sentence and By the end of and the three lines in the left; the five of LIMITS in the right, the risk first) and at 1160 `1796124353498-6s2981.jpg`; one column at 760 `1796124359173-zxlxsy.jpg` and 400 `1796124364884-4g43no.jpg`, nothing cut off (the paper scrolls). The list from Ships and forces `1796124216623-ngt9bk.jpg`; the chart from Wait for opens the slip "Wait for · your order to seize and hold Guadalcanal and Tulagi" `1796124223449-ce55zd.jpg`; a refusal of the risk marked in LIMITS `1796124233965-5nb6vo.jpg`; DRY RUN opens THE DRY RUN, which stands under the paper (`1796124332524-wxb5oo.jpg` after signing); signed: "The landing at Lunga: written under your order ... · Ships and forces: Fast transports, the Tulagi crossings".
- **The plan's paper**: the take rows, "left to the staff" with WRITE IT, between FORCES and LIMITS `1796124201190-gvj18b.jpg`; a landing of his with its lines open and YOURS, GIVE IT BACK TO THE STAFF under them, at 1440 `1796123990142-2glluq.jpg`; CHANGE of Not before (the change paper over the plan `1796123997656-plzy3w.jpg`, signed) and LEAVE TO THE STAFF of Wait for (signed, the row read "Wait for: As the order above / CHANGE") `1796124043420-z2ugvo.jpg`; at 400 with every line set, buttons in reach `1796124400263-c8rhlg.jpg`. A link from a task's reason, "your landing at Lunga", and the YOUR PLAN link "The landing at Lunga" in a WHY each bring the row into view marked `1796124140789-okxu8g.jpg`; in the tree the landing has its line, YOURS, its state and WHY and no button `1796124146403-adp5no.jpg`.

### Where the page and a statement disagreed, or a choice was made

1. None disagreed. `the` in `landingParts` is the row itself, not a list of one: YP2 says "the one row".
2. `landingFocus` with no line named marks the row of By the end of (it was the landing's `.planrow`).
3. The By the end of row stands in a `div#p-landing-the` that the paper's builder adds under the sentence in `p-unit`; the sentence is marked where the whole landing is refused.
4. `hisLineRows` is as it was (LANDING_LINES order); `hisRow` sorts its rows by `LANDING_SHOWN` at the draw.

### Seen, older than this stage, and not mended

- **After CHANGE or LEAVE TO THE STAFF of a landing's line is signed, the paper read again is the landing's own** ("Order 4 · Capture Lunga", its FORCES and LIMITS), not the order's with the row changed: `signStaff` reads `readPlan(ctx.root)` and the root of a landing's change is the landing's number. The row is changed, and the order's paper is one step back (the order's line of YOUR ORDERS). Not photographed.
- **A landing given back leaves YOUR PLAN at once, and "Given back to the staff from 1800." is not seen in a live game:** `command_state` reports the withdrawn landing `in_force: false` as soon as the withdrawal is queued (it is true again after TAKE BACK), so `hisLine` is null; the tree says ENDED. W10 holds the row's words in node on a state read before the approve. Not photographed.
- **CHOOSE ON THE CHART from a line of the landing's own paper** opens the slip and logs an uncaught `TypeError` (`draftPlace` reads a place of a draft that is null, from `turnToLit` in `startPick`). Not checked whether it is older than 7a; none of the three functions is touched here.

### What was not drawn or not tried

An ended order's paper; a watched game; the YOUR LIMITS link "on your landing at Lunga" (no reason of that game turns on a limit of his landing; `limitJump` is held in node by YP11); the plan's paper's YOUR PLAN at 1160 and 760 (1440 and 400 were drawn); the draft's YOUR PLAN with a landing refused as a whole.

`python3.12 table/check_screen.py --port 8850`, on the final files: "all held (2295 checks)" (2263 before: 32 more, the checks of `the_landings_of_his_read_as_the_paper` in place of its one failing check); `grep "^def " table/check_screen.py | sort | uniq -d` prints nothing; `cargo fmt --all -- --check` passes. `cargo test --workspace` was not run, as the brief says.

### The architect's rulings on the build of stage 7b (Dec 1, 2026)

Read at the manager's merge of `main`: the developer's commits against YP1 to YP12 and the dated notes, the body of `the_landings_of_his_read_as_the_paper` against its statements, each older check he restated, the documents, his account of the pictures, and the page in a browser on the 39 days with a landing of his in force. Where this section and "Stage 7b, as planned" or the developer's account above differ, this section is what stands.

1. **The build is as stated.** `LANDING_LINES` and every function that sends are untouched, and the check holds what a landing with every line set sends to the figures of the page before the stage. `landingParts(l).the` is the row itself and not a list of one; it stands.
2. **The older checks were restated rightly, the three not named in the notes among them.** E8 held that the head of a landing's paper said "As the order above" where nothing was set; that head is gone with `landingHead`, and each line still says it (E8's other clauses). U1 and U2 follow `writeRow` for `writeBlock`. Nothing was loosened.
3. **A change to a landing's line, once signed, reads the order's paper again: mended (YP13).** `signStaff` read the plan of the change's own order, which for a landing's line is the landing, so the player was left on "Order 4 · Capture Lunga" and not on the paper he changed it from. Older than stage 7; YOUR PLAN made it plain. It reads the paper of the order the landing is under, at the landing's row, marked. Seen in a browser: the risk of the landing at Lunga changed and signed, and the paper back at "Seize and hold Guadalcanal and Tulagi" with the row of Lunga marked and "Risk: balanced".
4. **A landing given back keeps its row until 1800: mended (YP14).** The state has the landing out of force as soon as its give-back is signed, so its line left the paper at once and W10 held a line no player saw. `hisLine` gives a line for a landing out of force while its give-back is queued. Its row says "Given back to the staff from 1800." with no button, and its line of the tree says GIVEN BACK FROM 1800, words new with this mend, where it said ENDED hours before it was. Older than stage 7 (decision 0232's step 3). Seen in a browser: the landing at Lunga given back and signed, its row standing with the sentence and no button, the landing at Tulagi still with its buttons. Not seen: the row after TAKE BACK, which W10 holds through the bridge.
5. **CHOOSE ON THE CHART from a line of the landing's own paper threw: mended (YP15).** `turnToLit`, of stage 5a's second pass, asks `draftPlace()` where the order is, and that read a draft the landing's paper does not have. `draftPlace()` gives the landing's own hex there. Held by the check as text; not tried in a browser, since the game in hand had no plan that waited: it is the first thing stage 8's developer tries by hand.
6. **The rows are long, and stand.** A landing with every line set is nine rows and a button. Each is something he may change, and the fold that hid them is what the stage ended.
7. **Sound to merge** once CI reports success on the pushed commit.

Not seen by anyone: a landing refused as a whole; YOUR PLAN on the plan's paper at 1160 and 760; a YOUR LIMITS link to a landing's row; a watched game; an ended order; the pick from the landing's own paper after ruling 5.

`python3.12 table/check_screen.py --port 8870`, on the tip with `main` as the manager merged it and every ruling in, the release `sim-cli` built there: "all held (2298 checks)".

## Stage 8: the stock by day in the staff's reading, as planned, in two parts (Dec 1, 2026)

Written by the architect before any code, on the record's rule 6 and "Stage 8", the first review's finding 1 and the designer's answer to question 1 ((a): the facts stand on the paper for every game). Read for it: `crates/sim-staff/src/proposal.rs` and `projection.rs`, `Proposal` and `SupplyProjection` in `crates/sim-core/src/command.rs`, the side of a preview in `crates/sim-agent/src/staffing.rs`, and the four pages of `docs/engineering/` on determinism, traceability, truth and belief, and layout. It is two pull requests: the crates first, with the test that states the figures, then the table. The table's part reads a key the crates' part adds, and a pull request that touches `sim-core` is read best with nothing of the page in it.

**The hash, said plainly.** `Proposal` is not state. It is worked from a side's view when a proposal is asked for and is stored nowhere (decision 0107, 5; its own doc comment). It is not a field of the world or of the command state, `hash.rs` does not name it, and no save holds it. So decision 0057's rule (a new field of the state goes into `hash::hash_world`, the hash version is raised and the golden files remade) does not apply: no field of the state is added, the hash version is not raised and no hash moves. If the build finds that it must add anything to the world, the command state or a save, it stops and the stage is class 3.

**Truth and belief.** The readings are built from the side's own `SideView` and from nothing else, as the projection beside them is: the side's own base, its own planned use, its own supply lines and its own ships' runs. Nothing of the enemy is in them, and no method is added to `SideView`.

### Stage 8a, the crates: class 2, on terms

**What is built.**

- `sim-core`, `command.rs`: two plain structures and one field. `StockDay { day, stock_t, use_t, days: Option<Fixed>, landing_t, below_floor }`, `StockByDay { hex, floor_days, days: Vec<StockDay> }`, and `Proposal.stock_by_day: Option<StockByDay>`, with a doc comment that says, as `Shortfall`'s does, that it is not state, not hashed and not saved. Every place that makes a `Proposal` sets it; all but the supply doctrine's set `None`.
- `sim-staff`: `Readings` gains one method that gives its readings in that form for a number of days (the stock, the use and the landing of each day, the days of supply as `projection` works them, and `below_floor` as `below_floor` works it); `propose` keeps the loop's readings when the loop ends and fills the field with the first 31 days of them (`PROPOSAL_DAYS` and today). Where the order is not ready to be planned, or the readings cannot be built, the field is `None`. Nothing else of the file moves: no line of the loop, no call's place, no figure.
- `sim-agent`: the function that builds a side of a `preview` gives `stock_by_day` (null, or `{hex, floor_days, days: [{day, stock_t, use_t, days, landing_t, below_floor}]}`), beside `first_day_below`; `preview.schema.json` has it as a required key of both sides, its shape defined once (in `command_defs.schema.json` or `defs.schema.json`, wherever the shared shapes of a preview are); the interface's version goes from 61 to 62 with its line in the version's history. `propose`'s own answer is not changed.
- The test: `crates/sim-agent/tests/stock_by_day.rs`, listed in `tests/integration.rs`. Its doc comment has the statements S1 to S5 and the hand calculation, on scenario 36 on the frozen step 1 figures, and nothing else in the repository has them. The file is committed with one test that fails, for the developer to replace.
- The browser's module (`web/`) gives `preview` through the same code and needs nothing of its own; `web/check.mjs`'s statements 7, 17, 18 and 19 compare each preview with the native door's and hold the new key as written.

**The terms. If one fails, the build stops and is reported; the stage is then class 3.**

1. Every pinned hash as it is: `tests/golden/pinned_hashes.txt` does not change, and the run baselines do not.
2. Every decision of the staff as it is in every recorded game: `replay --check-staff` on each, and `sh scripts/regenerate.sh --check` reporting that the only files that differ are transcripts.
3. Each remade transcript's change is the version's number and the new key alone, in the pull request's last commit (decision 0233, C). A transcript in which anything else moves is a stop.
4. No change to `rng.rs`, `events.rs`, `side_events.rs`, `hash.rs`, `view.rs` or any file of the state; no new draw, event, order or tool; no `Cargo.toml` changed.
5. `cargo fmt --all -- --check` and `cargo clippy --workspace --all-targets -- -D warnings` clean; CI's `cargo test --workspace` is the check of record (it is not run on this machine); the new test and scenario 36's are run by name.

**What the architect is shown:** the diff of the three crates, whole; the test's body against S1 to S5; the two tables of the hand calculation asserted cell for cell; the list of files `regenerate.sh` remade and one transcript's diff; the terms, each answered.

### Stage 8b, the table: class 2

The statements are SD1 to SD9 in `the_reading_by_day` in `table/check_screen.py`, written on a branch of their own, `claude/order-paper-stage-8b`, cut from this one, so that 8a's pull request carries no check that fails for the page. In `table/index.html`, with the check, `table/README.md`, `docs/manual.md`, the two directives and decision 0237's as-built page.

What is settled:

1. **A cell says the day, the stock at its start and what lands that day.** The stock is at the start of the day, before the night's meal, which is how the staff holds it and how the card's days of supply are read. The record's words are these; "after each night's meal" would be a figure the staff does not hold.
2. **A day below the floor is the staff's own reading of it.** On scenario 36 the staff's readings have one day under the floor each time a run is due, because it counts a run's load ashore on the day after she arrives, where the game lands part of it the afternoon she comes. The strip shows that day in the warning ink. It is the staff's count and is shown as it is; whether the staff should count a run ashore sooner is a matter of its doctrine and of a record of its own, and is told to the designer.
3. **The label is "STOCK BY DAY", with one line under it that says what the figures are.** It is a key to a figure and explains no rule.
4. **Nothing is drawn where there is nothing to draw,** and no word stands in its place.
5. **The whole of the 31 days is drawn,** in cells that wrap; nothing scrolls sideways at any width.
6. **The directives' two sentences** that asked for a count by hand ask for a reading, in the words of SD9; rung 1's asks for none. The designer agreed to the rewording with question 1; the words are the architect's.
7. **Not in it:** the strip on the plan's paper of an order in force, which would need `propose` to give the readings; a ship's hours on her row. Both are the record that follows, "what can serve an order".

### What is judged by eye in stage 8b, at 1440, 1160, 760 and 400 px, with pictures saved as files

- **First, before any code:** CHOOSE ON THE CHART from a line of FORCES and from Wait for on a landing's own paper (stage 7b's ruling 5): the slip opens, the table turns to a lit place where none is in view, and the console has no error.
- **Rung 1's supply order,** drafted as its directive says: the strip under the head sentence, the days below the floor, the landing days; the two numbers changed and the strip following; whether a new player reads it without help.
- **Rung 2's two orders,** each with its ship: whether the strip shows the night Dunmarrow goes short with the slow ship named, and that it does not with the fast one. This is the count the directive asked for by hand.
- **Rung 3's supply order told to wait,** and the 39 days: a supply order for Lunga, and a hold, a cover and an island's order with no strip.
- **The paper with the floor not yet given, a reading refused and a reading awaited:** no strip and no gap where it would be.
- **At 400 px:** the strip's rows, a cell of four figures ("1,250"), the label's line.
- **The two directives** read on the page as a player meets them.

## Stage 8a, as built, and the architect's reading (Dec 1, 2026)

Built by a developer against S1 to S5 and the hand calculation in `crates/sim-agent/tests/stock_by_day.rs`, in two commits: the code, the schemas, the version and the test's body; then the five recorded transcripts remade, alone. The developer wrote no account in this file; this section is both.

**What was built.** `sim-core`, `command.rs`: `StockDay`, `StockByDay` and `Proposal.stock_by_day`, each with its words that it is not state, not hashed and not saved. `sim-staff`: `Readings::stock_by_day(hex, floor_days, horizon_days)` in `projection.rs`, the days of supply as `projection` works them and `below_floor` as `below_floor` works it; in `proposal.rs` the loop's readings are kept when the loop ends (`kept`) and the field is filled from them for `PROPOSAL_DAYS`; the air doctrine's proposal sets `None`. `sim-agent`: `stock_by_day_json` and the key in the one function that builds a side of a `preview`; the shape once, in `command_defs.schema.json`; the key required of both sides in `preview.schema.json`; `VERSION` 62 with its line, and the number in every schema and test that pins it (the root `tests/` crate's four by the architect, ruling 7). The test: both lists of runs, both tables cell for cell over 31 days, S3's sum over every pair of days, each run counted ashore on the day after its arrival, the state's hash unchanged by the preview, and a hold's preview with the key null.

**The architect's reading:** the whole diff of the three crates, the test's body against S1 to S5 and the two tables, the schemas, the transcripts' change, and each term.

1. **Nothing of the state is added.** The three crates' change adds two plain structures and a field to a value that is worked when asked. `hash.rs`, `rng.rs`, `events.rs`, `side_events.rs`, `view.rs`, every file of the state and every `Cargo.toml` are untouched. Every quantity is a `Fixed`; there is no float, no hash collection, no draw and no clock. The readings are built from the side's own view as the projection beside them is, and say nothing of the enemy.
2. **The loop is as it was but for keeping what it ends with:** a variable before it and an assignment after the `while`. No call moved and no figure is worked that was not.
3. **Every figure of the hand calculation is met as written,** and the test asserts each cell; no expected number was changed. The two lists of runs are the ones the figures rest on.
4. **The terms hold, so the stage stays class 2.** No pinned hash, run baseline, golden file or save changed. The five transcripts remade differ from what they were in the version's number and nothing else: 124 lines each way, the same line for line once the number is set aside (none of the five holds a preview, so the key is in none). `replay --check-staff` held on the five games it can check. No stop condition was met.
5. **One pin of the version was the table's and the architect's to move:** L11 of the screen check held the answer of a real `trial` to version 61. It reads 62, with a dated note. No other pin of the number is under `table/` or `web/`.
6. **Sound to merge** once CI's whole suite reports success on the pushed commit. Run here by name: the new test, and the table's screen check, whose result is in the line below. **Only CI will have run:** `cargo test --workspace` whole, with the root `tests/` crate and its pinned hashes, and `web/check.mjs` on the built module.
7. **The literals of the interface's version in the root `tests/` crate are mechanical and the architect changed them, 61 to 62** (Dec 3, 2026): scenario 97, whose test is now `the_interface_is_version_62`, scenario 134 and scenario 137b (two tests), with the doc comments that state the number; CI found them, as ruling 6 said only it would. None is a statement of a rule. As decision 0248's ruling 29 did for 60 to 61.

`cargo test -p sim-agent --test integration stock_by_day`: 2 passed. `python3.12 table/check_screen.py --port 8870`, on the tip with `main` as the manager merged it, the pin of L11 moved and the release `sim-cli` built there: "all held (2298 checks)".
