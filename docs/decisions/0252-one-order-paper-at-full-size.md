# 0252: One order paper, at full size, for every order

Status: a plan by the architect, written on Nov 30, 2026, at the designer's word ("Go ahead and plan it all"). It waits for an independent review and then for the designer's word. Nothing is built.

Summary: The order paper becomes the table's main page: about twice as wide, in two columns where the window has room, with the same seven parts in the same places for every order there is, to the staff or to a unit. LIMITS stands open, and nothing an order sends is behind a fold. What an order is given with is named from a list that works at hundreds of ships (a filter, groups by force and by port, a count) or by touching the chart, for which the paper draws back to a slip; the two write one draft. A row says the facts of a ship that bear on the order, and the staff's reading gains its figures by day. No rule of the game changes. Seven stages: five are the table's alone (class 2), one adds fields to a tool's answer (class 2) and one adds a tool to the seat (class 3).

Standing: A plan by the architect, Nov 30, 2026; waits for an independent review and the designer's word; nothing built; would amend decision 0221, rule 8 (the parts), decision 0240 (the parts, their order, the width, rule F and two rows of the heading's table), decision 0232's as-built order of the parts, and decision 0245, rules 9 and 10 (what a list offers, and where that is worked); class 3 as a plan

## Why

The designer was playing rung 2 on the table on Nov 30, 2026, with the paper for "Keep Thornwick supplied" open. His words, in order:

> "As a whole, the command screen is the main game's interface and where I would expect the player to spend most of their time. I think it should be much more substantial. Also, the limits section is easy to miss. Either don't hide it or have another solution"

The manager showed him a sketch of a paper twice as wide, in two columns, with the place's facts in a strip, each ship a row with its facts, LIMITS open and the staff's reading with a strip of the stock by day. He answered:

> "It's much better. Need to also cater for large/huge scenario where there are hundreds of ships. Maybe the user can set ports and ships/task forces from the map? Go ahead and plan it all"

> "Also - all orders sheets should be similar. It would require heavy mental load if for every order type the user will need to reacquaint themselves"

So four things are asked: a paper of some substance; limits that cannot be missed; naming ports, ships and task forces at the size of hundreds of ships, from the chart as a first way; and one layout for every kind of order.

Decision 0245 saw the third coming. Its "What it does not do" ends: "It does not group a long list by base or by force, or let a touch on the chart tick what lies there. Both are wanted for games with hundreds of ships and are the next step after this." This is that step.

## A word on words

The designer says "order sheet" and "command screen". The page and the records call it the order paper (`#paper`), and "sheet" is already the page's word for a paper that is read (`#sheet`: the briefing, the plan, the estimate). This record keeps "the order paper", or "the paper". Nothing a player reads changes its name.

## What stands today

Read from `table/index.html` at `origin/main` on Nov 30, 2026.

**The paper** is `#paper`, a card of `min(400px, …)` at the right, which shares its class with the card of what was touched. Its parts, top to bottom: the way back, the head line, the heading, the order's own controls, the face (`p-face`: the forces lines and the source), IN WHOSE HANDS, the staff's reading, LIMITS folded, YOUR PLAN folded, the foot.

**Eight kinds of paper** are opened (`openPaper`): `staff`, `limit` (a change of limits), `giveback`, `landing` (a landing written under an order in force), and four direct orders, `force`, `air`, `land` and `boat`. An order against a contact, DESTROY THIS FORCE and SHADOW IT, opens no paper: it is signed from the contact's card with no reading and no limits, though the limits model offers that kind ships, air groups and risk (`LIMITS_OFFERED.destroy_force`). Decision 0240 said that this difference from decision 0221, rule 8 "goes into `docs/rules/differences.md` with stage A"; no row there has it.

**The limits** are one model (`LIMITS_OFFERED` to `limitsNote`). `faceKeys` puts the forces lines and the source on the face; `hasFold` says a kind has a fold where it offers Keep within, Strike first, Protected ships or a landing's lines; the fold's closed line is "LIMITS · Risk: balanced · nothing else set". An order's rank among the orders is a limit too (`priority`), set for all the orders together on THE ORDERS paper and not on a draft.

**The lists.** A forces line is a column of ticks, 190 px high, scrolled. For a supply order the list is only what carries cargo, nearest first, then by what it carries (decision 0245, rule 9, `limSupplyShips`); for every other kind it is every unit of the kind, by nearness as the crow flies (`limShips`, `limAir`, `limUnits`, `limBoats`). To draw a list the page asks `get_entity` once for each force, once for each base and once for each ship in port.

**The chart while a paper is open.** A touch does nothing unless a pick is on. Five picks exist, each of one place: a course's points, a march's place, a boat's station, the middle of Keep within, and the source ("CHOOSE ON THE CHART" beside its list, on a draft). No pick names a ship, a force, an air group or a land unit. The chart's view is already moved to the part no paper covers (`coverLeft`, `coverRight`, `easeView`).

**What the seat's tools give today.**

| Wanted on the paper | Given today | By |
| --- | --- | --- |
| A place's stock, its use a day, its days of supply | Yes | `list_bases`, `days_of_supply` (`stock_t`, `planned_use_t`, `days`) |
| The men at a place | Yes | `list_forces`, the land units and their men ashore |
| Miles by sea between two places | Yes | `measure`, `sea_route` |
| A ship's class and kind, where she lies, what cargo and how many men she carries, her fuel | Yes | `get_entity` |
| A ship's speed | No, for a ship in port. A force's is in `measure`, `passage` | |
| Hours of steaming to a place | For a task force only | `measure`, `passage` |
| Every ship of the side with those facts, in one answer | No: one call for each force, base and ship in port | |
| Which units can do the job of an order | For a supply order, worked in the page; for no other kind (decision 0245, rule 10) | |
| The first run of a supply order, and every run it plans | Yes | `preview`: `next_run`, `runs`, `first_day_below` |
| The stock expected at a place day by day | For an order in force (`propose`, `projection`). For a draft the staff works it and `preview` leaves it out but for `first_day_below` | |

**The size of the games on file.** The largest game the table offers is the 39 days: 76 Allied ships and 57 Japanese, 15 task forces a side, 17 air groups a side, 10 and 15 land units. The largest file of all is the soak, scenario 45, which is not for play: 107 Allied ships and 153 Japanese in 88 forces. No file has hundreds of ships on a side.

## The plan

### Rule 1: seven parts, in one order, for every order

Every paper has these parts and no others, in this order. A part's label and place are the same on every paper; what stands in it is the kind's own.

1. **The head.** The way back; the head line in small capitals ("ORDER TO THE STAFF · DRAFT" and the others, as decision 0240 has them); the heading.
2. **The strip:** what is known of the thing the order is about, in one line of facts. A base of ours: its men, what they eat a day, its stock and its days of supply, and once a source is named the miles by sea from it. An enemy place, or a contact: what the seat holds of it and how old, as its card says it. Waters: where they are, and the miles from the nearest base of ours. A unit, on a direct order: where it is and its state, as the head of its card says them. The strip says nothing the thing's card does not say.
3. **THE ORDER:** the kind's own blanks. The days and the interval of a supply order, the hexes of a patrol, the distance round a contact, a force's speed, readiness, course, fuel and ships, an air group's mission and arc, a land unit's posture and march, a boat's station.
4. **FORCES:** what the order is given with: the forces lines in decision 0245's order (ships and forces, from where they lie, air groups, land units, boats), then the source. Each starts unanswered and is answered as that decision has it.
5. **YOUR PLAN,** on an order to seize and hold an island (decision 0232): a row for each landing, left to the staff or written.
6. **LIMITS:** every other limit the kind offers, the risk first, each a row (rule 2).
7. **THE STAFF'S READING:** its head sentence, its figures by day where the staff has them (rule 6), its tree, THE STAFF'S WORKING IN FULL, and what a dry run says. On a direct order this part holds what the order would do as drafted and its costs (`p-summary`, `p-costs`), and IN WHOSE HANDS.

Then **the foot:** what is not yet answered, one line of the limits, when the order acts, and SIGN AND SEND, DRY RUN, TEAR UP. It is held in view.

**In two columns,** where the window has room: the head and the strip run across the top and the foot across the bottom; the left column holds THE ORDER, FORCES and YOUR PLAN, the right LIMITS and THE STAFF'S READING. **In one column** the parts keep that order, 3 to 7. One order is learned, and the columns only flow it.

**A part a kind has nothing for is not drawn,** and the rest keep their order. No line is written to say why a part is absent. One exception: on an order to the staff LIMITS is always drawn, and where the kind offers no limit beyond its forces it says "Nothing to set.", which are the page's words today.

**What is the same on every paper:** the parts, their labels, their order and their places; how a line is answered (rule 3); the foot and its keys (Ctrl+Enter signs, Escape tears up or asks); where NOT SENT is said. **What differs:** the rows inside THE ORDER, FORCES and LIMITS, by the tables below.

### The kinds against the parts

Orders to the staff. FORCES and LIMITS are the limits model's rows for the kind (`LIMITS_OFFERED`); nothing is added or taken away.

| Kind | The strip | THE ORDER | FORCES | LIMITS |
| --- | --- | --- | --- | --- |
| Hold a place | our base | nothing | ships and forces, air groups, land units, source | risk, strike first |
| Keep it supplied | our base | never below, each run brings | ships, from | risk, keep within, protected ships |
| Cover it from the air | our base | nothing | air groups | risk |
| Seize and hold an island | the enemy place | nothing (YOUR PLAN is its own part) | ships and forces, air groups, land units, source | risk, keep within, strike first, not before, wait for, after, knowledge |
| Capture a place only | the enemy place | nothing | as the island | as the island |
| Neutralise a place | the enemy place | nothing | ships and forces, from where they lie, air groups | risk, strike first |
| Deny waters | the waters | the distance (the card's choice, said) | ships and forces, from where they lie, air groups | risk, strike first with "these waters first" |
| Patrol with submarines | the waters | the hexes | boats | "Nothing to set." |
| Operate carriers from here | the waters | nothing | the force (rule 5) | risk, strike first |
| Station a surface force here | the waters | nothing | the force (rule 5) | risk |
| Destroy an enemy force, or shadow it (rule 5) | the contact | the distance round it; destroy or shadow | ships and forces, air groups | risk |

The other papers.

| Paper | The strip | THE ORDER | FORCES | YOUR PLAN | LIMITS | The reading's part |
| --- | --- | --- | --- | --- | --- | --- |
| A change of limits | the order's place | its sentence | the forces lines, where they are what is changed | no | the line changed, where it is one of these | the staff's reading |
| Given back to the staff | the order's place | its sentence | no | no | no | the staff's reading |
| A landing written under an order | the landing's place | its sentence; by the end of | ships, land units, source, each "As the order above" until narrowed | no | risk, not before, wait for, after, knowledge | the staff's reading, and the two plans of a dry run |
| A direct order to a task force | the force | speed, readiness, course, fuel, its ships | no | no | no | what it does, its costs, in whose hands |
| To an air group | the group | mission, arc, target | no | no | no | the same |
| To a land unit | the unit | posture, when spent, march, a quiet day | no | no | no | the same |
| To a boat | the boat | station | no | no | no | the same |

### Rule 2: limits stand open, and nothing an order sends is behind a fold

- **LIMITS has no fold.** Every limit the kind offers is a row, in one order on every paper: risk, keep within, strike first, protected ships, not before, wait for, after, knowledge. A row not set says "Not set" in the paper's dim ink and holds its one control; a row set says what is set in full ink, with CLEAR IT. Decision 0245, rule 7 stands: such a row needs no answer.
- **YOUR PLAN has no fold** either: its rows are short, and a landing he writes opens its lines under its own row, as now.
- **The rule:** nothing that an order sends is behind a fold. The folds that stay hold things to read: THE STAFF'S WORKING IN FULL and a task's WHY.
- **The foot says the limits in one line,** which is the fold's closed line today (`foldLine`): "Limits · Risk: balanced · nothing else set", or what is set. The foot is in view wherever the paper is scrolled to, so the line is too; touching it brings LIMITS into view.
- **Risk** is the first row of LIMITS on every kind that offers it. The special case of decision 0240, rule F, where a kind whose fold would hold one line has that line on the face, goes: with no fold there is no case.
- **Rank** stays where it is, on THE ORDERS paper, where all the orders are seen together. It is not a row of a draft.

This is in keeping with decision 0245: the forces lines and the source are still on the face, in FORCES, and still must be answered; a narrowing limit is still "Not set" until he sets it. What changes is that he sees every one of them without opening anything.

### Rule 3: a line that names units is answered from a list or from the chart, and both write one draft

A line of FORCES, and the rows Protected ships and Wait for, name units. Each such line has the same three things on every paper.

**What is named.** Under the line's label, a row for each unit named, with its facts (rule 4) and a way to take it off; then the count, "2 named of 41 that can do it"; then two controls, CHOOSE FROM THE LIST and CHOOSE ON THE CHART. Where few can do the job, every one of them is a row with a tick and there is nothing to open: this is rung 2's paper, two ships and two rows. "Few" is eight or fewer, to be tried by hand and changed by the architect if it reads badly.

**The list.** CHOOSE FROM THE LIST opens the list in the body of the paper, between the head and the foot, in both columns' room; DONE brings the paper back. It has:

- a box that filters as he types, on a name, a class, a kind or a place;
- three ways to group, BY FORCE, BY PORT and none. BY FORCE: each task force a row that is ticked whole, with the ships it has under it to read, then the ships in port in no force under their port. BY PORT: each port, the forces lying there and the single ships there, then the forces at sea by the place they are nearest;
- the order within a group, and of the groups: the fittest first, then the nearest, then by name (decision 0245, rule 9, and rule 4 below for what "fittest" is);
- a tick on a port's line that names every single ship offered there;
- the count, kept in view: how many are named, and how many can do the job;
- the keys: the arrows move, the space bar ticks, Escape or DONE goes back.

**A task force is named whole.** It is sent as a force (`task_forces`), as now, and its ships are not offered one by one. A commander who wants part of a force detaches it first by a direct order to the force, as now. Single ships are those in port in no force, as now.

**The chart.** CHOOSE ON THE CHART is a pick like the five there are, with three differences.

- **The paper draws back to a slip:** one bar that says the order's heading, the line being answered, the count, the names of what is named, and DONE. The stop column stays where it is. The chart then has the window, and its view is eased to the part the slip does not cover, as it is for any paper today. DONE, or Escape, brings the paper back as it was, with the line answered.
- **What can do the job is lit.** Every hex that holds something the line offers has a ring in the pick's colour, with the number there where it is more than one; everything else on the chart is drawn fainter. What is named is drawn filled. The lit things are exactly the list's rows: one function gives both.
- **A touch names or takes off.** A touch on a force alone in its hex names it, or takes it off. A touch on a hex that holds more than one thing the line offers (a port with ships and forces, a base with air groups, a place with several units) shows them in the slip, each a row with its tick and its facts: the list, filtered to that place. A touch on nothing lit says, as the source's pick does now, to touch one of the things lit.
- **Several are picked** by going on touching until DONE. The slip also has ALL IN VIEW, which names every lit thing now on the screen: he looks at an area and takes what is there. A line that takes one thing only (the source, the force of rule 5, Wait for) ends the pick at the first touch, as the source's pick does now.

**The two stay in step** because there is one draft: the list's ticks, the chart's marks, the slip's count and the rows on the paper are all drawn from the draft's limits (`lim`), and every change goes through the one function that changes them (`limSet`), which draws the paper, the marks and the count again and asks the staff again.

**Ports.** The source is chosen on the chart on a draft today. The same pick is given to every paper that has a source line: the change of limits and a written landing, where it is offered. The order's own place is still what he touched on the chart before the paper opened.

### Rule 4: a row says the facts that bear on the order, and they are the game's own

A unit's row, on the paper, in the list and in the slip, says in one line what is known of it that bears on this order.

| Line | A row says |
| --- | --- |
| Ships and forces | the name; for a force its mission and how many ships; for a ship her class and kind; where she lies; the miles by sea to the order's place and the hours of steaming at cruise; her speed; what she carries that the order uses (tons of cargo for supply, men for a landing); for a supply order, the days of the place's need that is; the day she can first be used, where it is not yet |
| Air groups | the name; the type and role; aircraft ready; where it lies; whether the order's place is in its reach from there |
| Land units | the name; its men; where it is, ashore or aboard what |
| Boats | the name; where she is; what she is doing; salvoes left |
| The source | the base's name; its stock; the miles by sea to the order's place |

**Nothing of this is worked in the page.** The page prints what a tool answers. Where a figure is not in a tool's answer today (a ship's speed, the hours for a ship in port, the days of a place's need a ship carries) the row leaves it out until the tool gives it (stage 7); the page does not divide miles by knots, or tons by tons a day. The reason is the one `measure` was built on: a distance, a speed or a time has one arithmetic, the rules' own.

**"Can do the job" moves into the seat's tools.** Today the page decides it for a supply order, and decision 0245, rule 10 left every other kind to be settled "kind by kind as each is built, each with the fact the seat's tools must give". At hundreds of ships that test and the facts above must come in one answer, and an agent's seat has the same use for it. Stage 7 adds a tool that gives, for one line of one order, the side's units that can do the job, the fittest first, each with its row's facts. The test for each kind is the staff's own: a unit is offered where the doctrine that serves the kind could give it a task under a forces limit that names it. The architect writes each kind's test from the doctrine's code, with its statement, when stage 7 is briefed; where a doctrine has no such test the line offers every unit of the kind, by nearness, as decision 0245, rule 10 has it now. A unit not offered is not shown (decision 0245, rule 9). Until stage 7 the lists offer what they offer today.

**No caption explains a rule.** A row is facts of that unit; the strip is facts of that place. Nothing on the paper says how a figure is used.

### The ruling on the ladder

The manager put this to the architect: a row that says "20 hours to Thornwick" and "6 days here" does the count that rung 2's directive asks of the player ("Count before you choose").

**Ruled: the facts stand on the paper.** Four reasons.

1. The paper is one for every game. Decision 0240, rule F, keeping decision 0222, rule 13, has it that "nothing is hidden by scenario", and a paper that hid a ship's speed on one rung would be a second paper to learn.
2. At hundreds of ships nobody divides miles by knots forty times. The facts are what makes naming a ship an order and not a guess.
3. The pillars put the staff's working where the commander can read it (pillar 2), and cut any task that only the player can do. A sum the staff could do and does not show is such a task.
4. The paper answers the count already. With a ship ticked the reading says when the first run would load and be due, before he signs; the designer's standing word is that the reading is shown before signing. The row only says sooner what the reading says a touch later.

**What becomes of rung 2.** It is then a lesson in the control: two orders, a ship named on each, the reading read, both signed on the first evening. Its decision is made by reading two rows, and that is no longer a count. Whether rung 2 should instead be given figures that the rows do not settle is a plan of its own and is not made here (question 1). Until the designer answers, rung 2 stands as built: its game, its mission and its verdict do not move. One sentence of its directive, "Count before you choose.", will no longer be what the game asks once stage 7 is built; that sentence is read again by the architect with stage 7, and nothing else of the rung is touched.

### Rule 5: every order is given on the paper

One layout for every order means every order has a paper.

- **An order against a contact** opens the paper. DESTROY THIS FORCE and SHADOW IT on a contact's card open it as any order on a card does: the strip is the contact as the seat holds it, THE ORDER has the distance round the force and the choice of destroy or shadow, FORCES has ships and forces and air groups, LIMITS has the risk, and the staff reads it before it is signed. It takes one touch more than now. In return the order has its reading, and the limits the model has offered it since decision 0222 can be set; under decision 0245 they are his to name. This ends the difference from decision 0221, rule 8 that decision 0240 found.
- **A carrier force and a surface force are named on the paper.** Today a card of waters has a button for each such force ("Operate Task Force 17 from here"), which at thirty forces is thirty buttons. The card offers each kind once ("Operate carriers from here", "Station a surface force here"), and the force is the one blank of FORCES, answered from the list or the chart as any line, and needed before the staff is asked (decision 0240, rule N). The heading is the kind's and the place's ("Operate carriers from the waters round Lunga") and still does not follow a blank. What is sent is what is sent now.

### Rule 6: the staff's reading says its figures by day, where the staff has them

- **What exists.** The staff's proposal for a supply order holds a projection: for each day it reaches, the stock at the start of the day, the planned use of that day and the days of supply (`SupplyProjection`, decision 0107, 35), with the runs it proposes counted in. `propose` gives all of it for an order in force. `preview` gives a draft's runs and the first day below the floor and leaves the readings out.
- **What is new.** `preview` gives the projection it already works, in the form `propose` gives it. Nothing is computed that is not computed today.
- **What the paper draws.** Under the reading's head sentence, a strip with a cell for each day the projection reaches: the day, and the stock at its start. A day a run lands on is marked, and a day whose figure is below the floor he gave is drawn in the warning ink. The sentence the reading has now ("No run is needed yet. The first, of 25 t, would load on day 3 and be due on day 4.") stays above it. The strip is the staff's projection and is said as that: it is under THE STAFF'S READING and nowhere else.
- **Other kinds.** A proposal for another kind carries no figure by day, and the reading shows none. Where an order to hold or to take a place forms a supply under it, whether the reading shows that supply's strip is settled when stage 3 is briefed, from what `preview` then carries. A dry run's estimate stays the paper it is.

### Rule 7: the paper's size, and the chart under it

The manager's second point: a paper this wide covers most of the chart, which matters if he is to choose from the chart.

**Ruled: the paper is for writing and the chart for choosing, one at a time.** At full size the paper may cover the chart; CHOOSE ON THE CHART, and every pick there is, draws it back to the slip and gives the chart the window (rule 3). The player never works the chart through a gap beside the paper.

Three sizes, by the room the paper has and not by the game:

| The room | The paper |
| --- | --- |
| Two columns fit (the paper can be about 720 px or more beside the stop column) | Two columns, to about 820 px. The foot held at the bottom |
| One column (from 760 px of window) | One column, 400 px, as now; the parts in rule 1's order; the foot held at the bottom, with the reading's head sentence and the limits' line in it, so that both are in view while he writes above |
| Narrow (under 760 px, a phone or a narrow pane) | The paper takes the whole window, in one column, with its own way back; the foot is its last part, as now. A pick gives the whole window to the chart, with the slip along the bottom. The list takes the whole window |

The figures are to be tried by hand in each stage and are the architect's to change on what is seen. The live site was seen by the manager at about 400 px wide; that is the narrow row, and it is tried at that width in every stage.

The card of what was touched keeps its 400 px. The paper and the card no longer share one width.

### What does not change

- What any order sends, key for key. The paper is laid out again; the commands are the ones sent now. An order against a contact gains a reading before it is signed and may then carry limits, sent as any order's are.
- Decision 0245: every forces line and the source start unanswered and are answered before the order is sent; "Leave to the staff" is offered only where it is true; a paper under another order reads "As the order above".
- Decision 0240: the heading in words, rule N (what an order needs is a blank that starts empty), the foot, the look of a blank.
- Decision 0219: every order is taken at any hour, and the foot says when it acts.
- The words: "order", "direct order", "the staff's reading", "Not set", "Left to the staff", "None named". Never "placeholder".
- One seat. The paper reads the seat's tools and nothing else.
- The plan paper, the stop paper, SIGNED, YOUR ORDERS and THE ORDERS.

## The paper of rung 2, as it would open in two columns

For the eye only: the places of the parts. The figures are the directive's and the sketch's own, and none is an expected value of a test. The rows show stage 7's facts.

```
← BACK TO THORNWICK
ORDER TO THE STAFF · DRAFT
Keep Thornwick supplied
1,000 men · eats 5 t a day · holds 25 t, 5 days
------------------------------------------------------------------------------
THE ORDER                              | LIMITS
Never below [   ] days of supply       | Risk            Preserve [Balanced] Press
Each run brings [   ] days more        | Keep within     Not set
                                       | Protected ships Not set
FORCES                                 |
Ships        No ship named yet.        | THE STAFF'S READING
[ ] Halberry · freighter · at Saltmere |
    200 miles, 20 hours · 10 knots     |
    carries 3,000 t                    |
[ ] Merrowdale · fast transport · at   |
    Saltmere · 200 miles, 13 hours     |
    16 knots · carries 30 t, 6 days    |
    of Thornwick's need                |
From  [            v ]  CHOOSE ON THE CHART   No source named yet.
------------------------------------------------------------------------------
Not yet given: the days of supply, a ship, the source.
Limits · Risk: balanced · nothing else set
Acts at 1800, with tonight's orders        [ SIGN AND SEND ]  [ DRY RUN ]  [ TEAR UP ]
```

## Stages

The plan takes class 3's ceremony under decision 0233: it amends parts the designer confirmed in decisions 0221, 0240 and 0245, so it has an independent review and waits on his word. Each stage is one branch and one pull request. For each the architect writes the check's statements before the build is briefed; they are named here and not written. A statement that draws a list at size runs the page's pure functions in node over a list the check makes (400 ships in 60 forces and 12 ports, with no scenario file), since no game on file has that many.

For every stage the architect is shown: the statements restated and the new ones passing; the paper tried by hand in a browser on rung 2 and on the 39 days, at 1440, 1100, 760 and 400 px wide, with a picture of each; `table/README.md` and `docs/manual.md` changed where they describe the paper; and the pull request.

| Stage | What it builds | Class | Where |
| --- | --- | --- | --- |
| 1 | Limits stand open | 2 | the table |
| 2 | The seven parts, the two columns and the three sizes | 2 | the table |
| 3 | The reading's figures by day | 2 | `sim-agent` (a field of `preview`), the table |
| 4 | The list | 2 | the table |
| 5 | Choosing on the chart | 2 | the table |
| 6 | Every order on the paper | 2 | the table |
| 7 | A tool for what can serve an order, and the rows' facts | 3 | `sim-agent` (a new tool), the table, rung 2's directive |

**Stage 1, limits stand open.** Rule 2, on the paper as it is today, one column and 400 px: LIMITS and YOUR PLAN lose their folds, the rows say "Not set" or what is set, the foot gains the limits' line. Small, and first, because it answers the plainest of his words. New statements: `limits_stand_open` in `check_screen.py`. Restated: `the_face_and_the_fold` (the fold and its closed line; the one-line case of rule F), `every_limit_is_the_commanders` (the closed line's words), `the_fold_and_the_keys`, `the_limits_on_the_paper`, `your_plan_on_the_order_paper` (P1). `web/check.mjs`: none new; statement 15 holds the page as shipped.

**Stage 2, the parts and the sizes.** Rules 1 and 7 for all eight kinds of paper: the strip, the labels, the order of the parts, two columns, the narrow paper, the foot's lines. The strip is drawn from what the cards read now and from `measure`'s `sea_route`; no tool changes. New: `one_paper_for_every_order` (the table of kinds against the parts, held for each kind of paper). Restated: `one_order_paper`, `the_paper_reads_as_the_order` (A1's order of parts, the width), `the_words_and_what_the_papers_say` (the width it pins in `body.papered #prompt`), `the_empty_floor` (the fact of the place moves into the strip), `land_unit_orders`, `your_plan_on_the_order_paper`. `web/check.mjs`: none new.

**Stage 3, the reading's figures by day.** Rule 6. `preview` gives the projection; the agent interface's version rises and the recorded games whose transcripts hold a `preview` are remade for it, once, in the pull request's last commit (decision 0233, C). Class 2: a field added to what a tool gives, with the rules as they are; no tool kind is added. The architect is also shown the diff in `sim-agent`, a test there on the frozen figures whose statements and expected readings he writes first in its doc comment, and each remade transcript's diff being the version and the new field alone. New in `check_screen.py`: `the_reading_by_day`. Restated: `the_staffs_reading`, `the_readings_mends` (M6, M7). `web/check.mjs`: statements 7, 17, 18 and 19 compare each `preview` with the native door's and pin nothing, so they hold the new field as written; none is restated.

**Stage 4, the list.** Rule 3's first two parts: the rows of what is named, the count, the inline ticks where few, and the list with its filter, groups, order and keys, for every line that names units, on what the lists offer today. New: `choosing_from_a_list` (the groups, the order, the filter and the count over the made list of 400; a force ticked whole; a port's tick). Restated: `every_limit_is_the_commanders`, `the_limits_on_the_paper`, `a_ship_in_port_is_named`, and the helpers that tick a ship by its place in a list (`rung_one_order`, `rung_two_order`, `rung_three_take`, `rung_three_supply`). `web/check.mjs`: none new.

**Stage 5, choosing on the chart.** Rule 3's third part: the slip, the lit and the named, a touch, a place with several, ALL IN VIEW, the source's pick on every paper that has a source. New: `choosing_on_the_chart` (one function gives the list's rows and the chart's lit things; a pick and a tick write the same limits; a one-thing line ends at the first touch; the paper comes back as it was). Restated: `the_face_and_the_fold` (B10, the source's pick) and `the_submarines` (the line it quotes of the chart's touch, which gains a pick). Tried by hand with care: this is the stage a script reads least of.

**Stage 6, every order on the paper.** Rule 5. New: `every_order_has_a_paper`. Restated: `orders_on_the_card` (the card's buttons), `the_paper_reads_as_the_order` (two rows of the heading's table), `a_force_ordered`, `a_force_followed_through_a_bridge` and `a_refusal_at_dusk_through_a_bridge` (the contact's order is now previewed and approved; what is sent to the engine is held to be what it was). `docs/rules/differences.md` gains no row: the difference decision 0240 found is ended and the as-built file says so. `web/check.mjs`: none new.

**Stage 7, what can serve an order.** Rule 4: the tool, the rows' facts from it, and the page's own test for a supply order and its calls of `get_entity` for the lists taken out. Class 3, because a tool kind is added to the seat; this record, its review and the designer's word are its plan, and the tool's card is below. The architect writes, before the brief: the test for each kind from the doctrine's code; the statements and the hand calculation of a test in `sim-agent` on the frozen figures, in its doc comment and nowhere else; and the reading of rung 2's directive. New in `check_screen.py`: `what_can_serve_an_order` (the page prints the tool's answer and works no figure of its own; the lists and the lit things are the tool's rows). Restated: `choosing_from_a_list` and `choosing_on_the_chart` (their source), `every_limit_is_the_commanders` (rules 9 and 10), `rung_two_on_the_list` if the directive's sentence is changed. `web/check.mjs`: one new statement, numbered when written: the tool asked for each line of the orders of statements 7, 17, 18 and 19, each answer the native door's, byte for byte. The agent interface's version rises and transcripts are remade as in stage 3.

Stages 1 and 2 go first and in that order. Stage 3 may go at any time after 2. Stages 4, 5 and 6 follow 2 in that order. Stage 7 is last: the paper is whole without it, at the size of the games on file, and it is the only stage that waits on a count of what the tool costs at hundreds of ships.

The as-built file for this record is written with each stage.

## The tool's card

No rule of the game is added, changed or removed: no state, no draw, no event, no order, nothing hashed. Two things are added to what a seat is given.

**`preview` gains the projection (stage 3).** Reads: the staff's proposal for the draft, which `preview` already makes. Writes: nothing.

**A tool that lists what can serve an order (stage 7).** Its name is settled at the brief. Asked: an order as `preview` is asked it (a kind and its place) or the number of an order in force; one line (ships and forces, air groups, land units, boats, the source); and the source, where one is named. Answers: the side's units that can do the job on that line, the fittest first, each with the facts of rule 4's table, and how many of the kind there are in all.

- Reads: the seat's `SideView` and nothing else. The side's own ships, forces, air groups, land units, boats and bases; the map's distances by sea (decision 0244's kept fields); a force's passage by the movement step's own code, as `measure` reads it; the planned use of the side's own base; the place of the order, which for an enemy base is the place the side is given, and for a contact the hex the side believes, as `measure` takes them today.
- Writes: nothing.
- What a side learns by it: nothing of the enemy. Every unit in the answer is the side's own. The order's place is one the commander named. No answer changes with anything the side cannot see.

## What it leaves out

- **Rung 2 is not planned again** (question 1).
- **Part of a task force is not named** on a forces line. A force is named whole; a part is detached first by a direct order.
- **A unit that cannot do the job is not shown,** and the paper does not say why a ship is not in a list.
- **Rank is not on a draft.** It stays on THE ORDERS paper.
- **The deny order's distance stays the card's choice** of two, and is not made a blank.
- **A box drawn on the chart to take what is inside it** is not planned. ALL IN VIEW does that work with the view he already has; a drawn box fights the drag that moves the table.
- **What an agent's seat or a scenario's commands get by default does not change.** An agent gains the tool of stage 7 and the field of stage 3 and is asked for nothing new.
- **The plan paper and the stop column are not laid out again.**
- **The glossary and `docs/rules/` do not change:** no rule does. `table/README.md` and `docs/manual.md` change with each stage.
- **No game of hundreds of ships a side is made.** The lists are held at that size by a made list in the check; the 39 days is the largest game the paper is tried on by hand.

## Questions for the designer

1. **Rung 2, once the rows say the hours and the days.** The plan rules that the facts stand on the paper for every game. Rung 2's choice of ships is then read off two rows. Either (a) rung 2 stays as built, as the rung where the control is learned (two orders, a ship named on each, the reading read), and one sentence of its directive is changed with stage 7; or (b) rung 2 is given new figures so that the rows alone do not settle it, which is a plan of its own with its own hand calculation. **The architect recommends (a),** and that what a rung of the ladder should ask, now that the paper does the sums, is taken up when rung 4 is planned.
2. **An order against an enemy force opens the paper.** DESTROY THIS FORCE and SHADOW IT are signed from the contact's card today with one touch, no reading and no limits. Under the plan they open the paper as every order does: one touch more, and the order has its reading and its forces and risk to name. The other course keeps them on the card as the one order that is not given on the paper. **The architect recommends that they open the paper.**
