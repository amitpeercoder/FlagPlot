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
