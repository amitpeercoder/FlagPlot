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
