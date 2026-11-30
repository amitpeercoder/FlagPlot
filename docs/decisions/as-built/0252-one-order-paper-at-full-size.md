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
