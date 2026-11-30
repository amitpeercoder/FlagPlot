# 0252: One order paper, at full size, for every order

Status: a plan by the architect, written on Nov 30, 2026, at the designer's word ("Go ahead and plan it all"), reviewed the same day by a reader who had not seen it and amended from the eighteen findings ("What the review found", at the end). Agreed by the designer on Nov 30, 2026 ("Yes, build it"), with both questions answered as the architect recommended. Nothing is built yet.

Summary: The order paper becomes the table's main page: about twice as wide, in two columns where the window has room, with the same seven parts in the same places for every order, to the staff or to a unit, and for an order in force when it is read. LIMITS stands open, and nothing an order sends is behind a fold. What an order is given with is named from a list that works at hundreds of ships (a filter, groups by force and by port, a count) or by touching the chart, for which the paper draws back to a slip; the two write one draft. The staff's reading gains the stock by day. No rule of the game changes. Eight stages, each class 2: seven are the table's alone and one adds a field to what `preview` gives. Which units can do the job of each kind of order, and a ship's speed and hours on her row, are a record of their own.

Standing: Agreed by the designer on Nov 30, 2026 ("Yes, build it"), after an independent review; question 1 answered (a), the facts stand on the paper for every game and stage 8 is built, and question 2, an order against an enemy force opens the paper; nothing built; amends decision 0220's table rules 1 and 2, decision 0221, rule 8 and amended rule 12, decision 0222, rule 1 and rule 15 on review, decision 0232's as-built order of the parts, decision 0240 (the parts and their order, rule F, the width, the foot below 760 px, two rows of the heading's table and "the card's ORDERS YOU CAN GIVE" under "What does not change"), and decision 0245, rules 4 and 7 (where the risk and the narrowing limits stand); class 3 as a plan, each stage class 2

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

Read from `table/index.html` and the crates at `origin/main` on Nov 30, 2026.

**The paper** is `#paper`, a card of `min(400px, …)` at the right, which shares its class with the card of what was touched. Its parts, top to bottom: the way back, the head line, the heading, the order's own controls, the face (`p-face`: the forces lines and the source), IN WHOSE HANDS, the staff's reading, LIMITS folded, YOUR PLAN folded, the foot. The foot is held at the bottom from 760 px of window and is the last part below that.

**Eight kinds of paper** are opened (`openPaper`): `staff`, `limit` (a change of limits), `giveback`, `landing` (a landing written under an order in force), and four direct orders, `force`, `air`, `land` and `boat`. An order against a contact, DESTROY THIS FORCE and SHADOW IT, opens no paper: it is signed from the contact's card with the distance chosen there, no reading and no limits (decision 0220's table rules 1 and 2), though the limits model offers that kind ships, air groups and risk (`LIMITS_OFFERED.destroy_force`). Decision 0240 said that this difference from decision 0221, rule 8, and the difference between a deny's draft heading and its words once signed, go "into `docs/rules/differences.md` with stage A". Neither row is there.

**An order in force** is read on the plan paper (`#sheet`, THE PLAN): its tree, and each limit of his with CHANGE, in a layout of its own.

**The limits** are one model (`LIMITS_OFFERED` to `limitsNote`). `faceKeys` puts the forces lines and the source on the face; `hasFold` says a kind has a fold where it offers Keep within, Strike first, Protected ships or a landing's lines; the fold's closed line is "LIMITS · Risk: balanced · nothing else set". An order's rank is a limit too (`priority`), set for all the orders together on THE ORDERS paper and not on a draft (decision 0222, rule 15 on review); an order he has not ranked comes after those he has (rule 5).

**The lists.** A forces line is a column of ticks, 190 px high, scrolled. For a supply order the list is only what carries cargo, the nearest first, then what carries most (decision 0245, rule 9, `limSupplyShips`); for every other kind it is every unit of the kind, by nearness as the crow flies (rule 10; `limShips`, `limAir`, `limUnits`, `limBoats`). Protected ships is a list of single ships, those of the transport forces and those in port (`limTransportShips`). Wait for is one choice among the task forces and the land units. A direct order to a force names units too: the ships it detaches, the force it joins, the force it fuels from. To draw a list the page asks `get_entity` once for each force, once for each base and once for each ship in port.

**The chart while a paper is open.** A touch does nothing unless a pick is on. Five picks exist, each of one place: a course's points, a march's place, a boat's station, the middle of Keep within, and the source ("CHOOSE ON THE CHART" beside its list, on a draft). No pick names a ship, a force, an air group or a land unit. The chart's view is moved sideways to the part no paper covers (`coverLeft`, `coverRight`, `easeView`); nothing moves it up or down.

**Given off the paper today,** each where the thing it is about is seen: a base's reserve on the base's card; the orders' ranks on THE ORDERS; leave to launch and to prepare, a plan's APPROVE and CANCEL, the answer to a pursuit, what stops the clock, TAKE BACK and "Return it to the staff" on the stop paper and the cards.

**What the seat's tools give today.**

| Wanted on the paper | Given today | By |
| --- | --- | --- |
| A place's stock, its planned use a day, its days of supply | Yes | `list_bases`, `days_of_supply` (`stock_t`, `planned_use_t`, `days`) |
| The men at a place | Yes | `list_forces`, the land units and their men ashore |
| Miles by sea between two places | Yes | `measure`, `sea_route` |
| A ship's class and kind, where she lies, what cargo and how many men she carries, her fuel | Yes | `get_entity` |
| A ship's speed | No, for a ship in port. A force's is in `measure`, `passage` | |
| Hours of steaming to a place | For a task force only (`SideView::forecast_passage` takes a force) | `measure`, `passage` |
| Every ship of the side with those facts, in one answer | No: one call for each force, base and ship in port | |
| Which units can do the job of an order | For a supply order, worked in the page; for no other kind (decision 0245, rule 10) | |
| The first run of a supply order, and every run it plans | Yes | `preview`: `next_run`, `runs` |
| The stock expected at a place day by day | Only without the draft's own runs. The proposal's `projection` is built before the runs are planned (`crates/sim-staff/src/proposal.rs`, `Readings::build` on the state before, then the planning loop), and counts the landings of approved plans only. The readings with the proposed runs landed are the loop's own and are dropped. `propose` gives the projection whole; `preview` gives its `first_day_below` alone | |

**The size of the games on file.** The largest game the table offers is the 39 days: 76 Allied ships and 57 Japanese, 15 task forces a side, 17 air groups a side, 10 and 15 land units. The largest file of all is the soak, scenario 45, which is not for play: 107 Allied ships and 153 Japanese in 88 forces. No file has hundreds of ships on a side.

## The plan

### Rule 1: seven parts, in one order, for every order

Every paper has these parts and no others, in this order. A part's label and place are the same on every paper; what stands in it is the kind's own.

1. **The head.** The way back; the head line in small capitals ("ORDER TO THE STAFF · DRAFT" and the others, as decision 0240 has them); the heading.
2. **The strip:** what is known of the thing the order is about, in one line of facts, in the words its card uses. A base of ours: its men, its stock, and its days of supply at so many tons a day ("5 days at 5 t a day", the card's words; the figure is the planned use, which is more than what the men eat). An enemy place, or a contact: what the seat holds of it and how old. Waters: where they are. A unit, on a direct order: where it is and its state, as the head of its card says them. The strip adds one thing the card does not have, from `measure`'s `sea_route`: the miles by sea from the source once one is named, and for waters the miles from the nearest base of ours.
3. **THE ORDER:** the kind's own blanks. The days and the interval of a supply order, the hexes of a patrol, the distance round a contact, the force of a carrier's or a station order (rule 5), a force's speed, readiness, course, fuel and ships, an air group's mission and arc, a land unit's posture and march, a boat's station.
4. **FORCES:** what the order is given with: the forces lines in decision 0245's order (ships and forces, from where they lie, air groups, land units, boats), then the source. Each starts unanswered and is answered as that decision has it.
5. **YOUR PLAN,** on an order to seize and hold an island (decision 0232): a row for each landing, left to the staff or written.
6. **LIMITS:** every other limit the kind offers, the risk first, each a row (rule 2).
7. **THE STAFF'S READING:** its head sentence, the stock by day where the staff has it (rule 6), its tree, THE STAFF'S WORKING IN FULL, and what a dry run says. On a direct order this part holds what the order would do as drafted and its costs (`p-summary`, `p-costs`), and IN WHOSE HANDS.

Then **the foot,** held in view at every size: the reading's head sentence; one line of the limits; what is not yet answered; when the order acts; and SIGN AND SEND, DRY RUN, TEAR UP.

**In two columns,** where the window has room: the head and the strip run across the top and the foot across the bottom; the left column holds THE ORDER, FORCES and YOUR PLAN, the right LIMITS and THE STAFF'S READING. **In one column** the parts keep that order, 3 to 7. One order is learned, and the columns only flow it.

**Why the reading is last.** Decision 0240 found the staff's answer "the last thing on the paper", out of sight, and its stage B moved it up under the order. This puts it last again in one column, for two reasons. The reading is the answer to everything above it, the limits among them, and a paper read downwards should end at the answer and the signature. And the first of his words on this paper is that the limits are missed where they lie below the reading. What 0240 found is met another way: the reading's head sentence is in the foot, which is in view wherever the paper is scrolled to, at every size; touching it brings the reading into view.

**A part a kind has nothing for is not drawn,** and the rest keep their order. No line is written to say why a part is absent. One exception: on an order to the staff LIMITS is always drawn, and where the kind offers no limit beyond its forces it holds the row of the order's rank alone (rule 2).

**What is the same on every paper:** the parts, their labels, their order and their places; how a line that names units is answered (rule 3); the foot and its keys (Ctrl+Enter signs, Escape tears up or asks); where NOT SENT is said. **What differs:** the rows inside THE ORDER, FORCES and LIMITS, by the tables below.

**An order in force reads as its paper.** The plan paper of an order in force says the order as given under the same labels in the same order: the heading, the strip, THE ORDER, FORCES, YOUR PLAN and LIMITS, each row as it was sent, with the CHANGE it has now; then the staff's tree as now. A player who knows the paper he signed finds each thing in the same place when he reads the order again. The plan paper stays a paper that is read: it stays on `#sheet`, at its width, and keeps its tree, its APPROVE and CANCEL and its dry run as they are.

### The kinds against the parts

Orders to the staff. FORCES and LIMITS are the limits model's rows for the kind (`LIMITS_OFFERED`); nothing is added or taken away, but the row of rank, which is on every one and is left out of the table.

| Kind | The strip | THE ORDER | FORCES | LIMITS |
| --- | --- | --- | --- | --- |
| Hold a place | our base | nothing | ships and forces, air groups, land units, source | risk, strike first |
| Keep it supplied | our base | never below, each run brings | ships, from | risk, keep within, protected ships |
| Cover it from the air | our base | nothing | air groups | risk |
| Seize and hold an island | the place it was opened from, ours or the enemy's | nothing (YOUR PLAN is its own part) | ships and forces, air groups, land units, source | risk, keep within, strike first, not before, wait for, after, knowledge |
| Capture a place only | the enemy place | nothing | as the island | as the island |
| Neutralise a place | the enemy place | nothing | ships and forces, from where they lie, air groups | risk, strike first |
| Deny waters | the waters | the distance (the card's choice, said) | ships and forces, from where they lie, air groups | risk, strike first with "these waters first" |
| Patrol with submarines | the waters | the hexes | boats | rank alone |
| Operate carriers from here | the waters | the force | none | risk, strike first |
| Station a surface force here | the waters | the force | none | risk |
| Destroy an enemy force, or shadow it (rule 5) | the contact | the distance round it; destroy or shadow | ships and forces, air groups | risk |

The other papers.

| Paper | The strip | THE ORDER | FORCES | YOUR PLAN | LIMITS | The reading's part |
| --- | --- | --- | --- | --- | --- | --- |
| A change of limits | the order's place | its sentence | the forces lines, where they are what is changed | no | the line changed, where it is one of these | the staff's reading |
| Given back to the staff | the order's place | its sentence | no | no | no | the staff's reading |
| A landing written under an order | the landing's place | its sentence; by the end of | ships, land units, source, each "As the order above" until narrowed | no | risk, not before, wait for, after, knowledge | the staff's reading, and the two plans of a dry run |
| A direct order to a task force | the force | speed, readiness, course, fuel and the force it fuels from, its ships (those detached, the force joined) | no | no | no | what it does, its costs, in whose hands |
| To an air group | the group | mission, arc, target | no | no | no | the same |
| To a land unit | the unit | posture, when spent, march, a quiet day | no | no | no | the same |
| To a boat | the boat | station | no | no | no | the same |

### Rule 2: limits stand open, and nothing an order sends is behind a fold

- **LIMITS has no fold.** Every limit the kind offers is a row, in one order on every paper: risk, keep within, strike first, protected ships, not before, wait for, after, knowledge, rank. A row not set says "Not set" in the paper's dim ink and holds its one control; a row set says what is set in full ink, with CLEAR IT.
- **YOUR PLAN has no fold** either: its rows are short, and a landing he writes opens its lines under its own row, as now.
- **The rule:** nothing that an order sends is behind a fold. The folds that stay hold things to read: THE STAFF'S WORKING IN FULL and a task's WHY.
- **The foot says the limits in one line,** which is the fold's closed line today (`foldLine`): "Limits · Risk: balanced · nothing else set", or what is set. The foot is held in view at every size (rule 7), so the line is in view on a phone as on a wide window; touching it brings LIMITS into view.
- **Risk** is the first row of LIMITS on every kind that offers it.
- **Rank is a row of fact.** A new order is not ranked, and comes after those he has ranked; that was said nowhere on its paper. The last row of LIMITS says "Rank · Not ranked", or on a paper about an order in force its rank, with the way to THE ORDERS, where the ranks are set together as now. The row sends nothing and is not a control: a rank is a place among the orders and is chosen where they are all seen.

**What this amends, exactly.**

- Decision 0222, rule 1 ("LIMITS, folded"), as decisions 0240 and 0245 left it: there is no fold.
- Decision 0222, rule 15 on review ("Rank is on YOUR ORDERS in the stop paper, not on each order's paper"): the rank is still set there, and is now said on each order's paper.
- Decision 0240, rule F, whole: with no fold there is no closed line and no case of a fold that would hold one line.
- Decision 0245, rule 4, its last sentence (the risk on the face where the fold would hold it alone): the risk is always the first row of LIMITS.
- Decision 0245, rule 7, its words "stay in the fold" and "the fold's closed line": the narrowing limits are rows of LIMITS and the line is the foot's. The rest of rule 7 stands: such a limit is "Not set" until he sets it and needs no answer.
- Decision 0232's as-built order of the parts (check P1): YOUR PLAN comes before LIMITS.

Decision 0245's substance is kept: the forces lines and the source are still on the face, in FORCES, and still must be answered. What changes is that he sees every limit without opening anything.

### Rule 3: a line that names units is answered from a list or from the chart, and both write one draft

These lines name units, and each has the one form below on every paper, at every size of game.

| Line | On | What it lists | Takes |
| --- | --- | --- | --- |
| Ships and forces | orders to the staff | task forces, each whole, and the single ships in port in no force | many |
| Air groups, land units, boats | orders to the staff | the side's units of the kind | many |
| The source | orders to the staff | the side's bases, as `sourceChoices` gives them | one |
| Protected ships | a supply order's LIMITS | single ships: those of the transport forces and those in port, as now | many |
| Wait for | a landing's LIMITS | task forces and land units | one |
| The force | a carrier's or a station order (rule 5) | the side's carrier forces, or its surface forces | one |
| Fuel from | a direct order to a force | forces with a ship that fuels others at sea, as now | one |
| Detach; Join | a direct order to a force | the force's own ships; the forces in its hex | many; one |

Decision 0245's order of a list stands and nothing here changes it: a supply order's ships by nearness, then by what they carry, then by name (rule 9); every other list by nearness, then by name (rule 10). The lists offer what they offer today.

**The form of a line.** Under the line's label:

- a row for each unit named, with its facts (rule 4) and a way to take it off;
- then, where units are still offered and not named, the first of them in the list's order as rows with a tick, so that six rows show in all; rung 2's two ships are two rows, and a side with seventy sees the six likeliest;
- then the count, "2 named of 41 offered";
- then two controls, CHOOSE FROM THE LIST and CHOOSE ON THE CHART.

The form is the same whether two are offered or four hundred; only the count differs. Six is what the list's window shows today (190 px of rows 30 px high) and is the architect's to change on trying. CHOOSE ON THE CHART is left off a line whose things have no places of their own to touch: Detach, whose ships all lie in the force, and Join, whose forces lie in its hex.

**The list.** CHOOSE FROM THE LIST opens the list in the body of the paper, between the head and the foot, in both columns' room; DONE brings the paper back. It has:

- a box that filters as he types, on a name, a class, a kind or a place;
- three ways to group, BY FORCE, BY PORT and none. BY FORCE: each task force a row, with the ships it has under it to read, then the ships in port in no force under their port. BY PORT: each port, the forces lying there and the single ships there, then the forces at sea by the place they are nearest. For air groups and land units the groups are the places they lie;
- within a group, and of the groups, the list's order as decision 0245 has it;
- a tick on a group's line that names everything offered in it;
- the count, kept in view: how many are named, and how many are offered;
- the keys: the arrows move, the space bar ticks, Escape or DONE goes back.

**A task force is named whole on the forces line.** It is sent as a force (`task_forces`), as now, and its ships are not offered one by one there. A commander who wants part of a force detaches it first by a direct order, as now. Protected ships is the one line where the ships of a force are named singly: there BY FORCE shows each transport force with its ships under it, each with its own tick, and the force's line ticks them all.

**The chart.** CHOOSE ON THE CHART is a pick like the five there are, with these differences.

- **The paper draws back to a slip.** The slip is a bar along the top of the window, from the stop column's right edge (or the window's left, where the stop paper is a drawer) to the window's right, two lines high. It says the order's heading; the line being answered; the count; the first names of what is named, then "and 37 more", which opens the list; the facts of the thing last touched, as its row has them; and TAKE BACK THE LAST, ALL IN VIEW and DONE. The chart's view is eased to the part below the slip: `easeView` gains a cover at the top, which it does not have today.
- **What is offered is lit.** Every hex that holds something the line offers has a ring in the pick's colour, with the number there where it is more than one; everything else on the chart is drawn fainter. What is named is drawn filled. The lit things are exactly the list's rows: one function gives both.
- **A touch names or takes off.** A touch on a hex that holds one thing the line offers names it, or takes it off. A touch on a hex that holds more than one (a port with ships and forces, a base with air groups, a place with several units) shows them in the slip, each a row with its tick and its facts: the list, filtered to that place. On Protected ships a touch on a transport force's hex shows the force's ships so. A touch on nothing lit says, as the source's pick does now, to touch one of the things lit.
- **Several are picked** by going on touching until DONE. ALL IN VIEW names every lit thing whose hex's centre is drawn inside the window and not under the stop column or the slip. TAKE BACK THE LAST undoes the last touch or the last ALL IN VIEW, and may be pressed again for the one before. A line that takes one thing ends the pick at the first touch, as the source's pick does now.
- **What is put by while the paper is a slip:** the staff is not asked at each touch, and the reading is not shown; it is asked once at DONE. A touch opens no card, as in every pick today; the facts of the thing touched are in the slip. DONE, or Escape, brings the paper back as it was, with the line answered.

**The two stay in step** because there is one draft and one function that changes it. Today the limits are in `lim` and change through `limSet`, while the force of a carrier's order is a key of the order itself (`task_force`) and a force's detached ships are the unit paper's own. All of them become changes made through one function of the draft, of which `limSet` is the case for a limit; it draws the paper, the list, the chart's marks and the slip's count again, and asks the staff again where there is a reading. The list's ticks, the chart's marks, the slip and the rows are all drawn from the draft and from nothing else.

**Ports.** The source is chosen on the chart on a draft today. The same pick is given to every paper that has a source line: the change of limits and a written landing. The order's own place is still what he touched on the chart before the paper opened.

### Rule 4: a row says the facts that bear on the order, and they are the game's own

A unit's row, on the paper, in the list and in the slip, says in one line what is known of it that bears on this order, from what the seat's tools give today.

| Line | A row says |
| --- | --- |
| Ships and forces | the name; for a force its mission and how many ships; for a ship her class and kind; where she lies; the miles by sea to the order's place; what she carries that the order uses (tons of cargo for supply, men for a landing); the day she can first be used, where it is not yet |
| Air groups | the name; the type and role; aircraft ready; where it lies |
| Land units | the name; its men; where it is, ashore or aboard what |
| Boats | the name; where she is; what she is doing; salvoes left |
| The source | the base's name; its stock; the miles by sea to the order's place |

**Nothing of this is worked in the page.** The page prints what a tool answers. It does not divide miles by knots, or tons by tons a day. The reason is the one `measure` was built on: a distance, a speed or a time has one arithmetic, the rules' own.

**No caption explains a rule.** A row is facts of that unit; the strip is facts of that place. Nothing on the paper says how a figure is used.

**What the rows do not say yet, and the record that follows.** The sketch he liked had a ship's speed, her hours to the place and the days of the place's need she carries. No tool gives the first two for a ship in port, and the page may not work the third. They need, with three other things, a record of their own, "what can serve an order", which is named here and not planned:

- a ship's speed and her hours to a place where she lies in port, which is a new method of the side's view in `sim-core` (the forecast takes a task force today) or the staff's own days of a run;
- which units can do the job of each kind of order (decision 0245, rule 10, still open for every kind but supply), which is the staff's knowledge and so a new question to the staff (`trait Staff` in `sim-core`, its doctrines in `sim-staff`), with each kind's test written in that record from the doctrine's code;
- one answer that lists a side's units with their facts, in place of a call for each force, base and ship, with what it costs at hundreds of ships measured;
- a new tool of the seat, which is listed in `sim-agent`, `sim-cli` (`mcp.rs`) and the browser's module, and is class 3 under decision 0233.

Until that record is built the lists offer what they offer today, the count says "offered" and not "can do it", and the page still asks for each force, base and ship in port. That is slow and sound at the size of the games on file; it is the first thing the following record mends.

### The ruling on the ladder, and what is put to the designer

The manager put this to the architect: a row that says "20 hours to Thornwick" and "6 days here" does the count that rung 2's directive asks of the player ("Count before you choose").

**What the count is.** By decision 0237's own account miles and knots do not settle rung 2: the slow ship is 56 hours from the far place, which is less than its three days of food, and she is late because of when a run loads and when the night's meal is eaten. "The landing days themselves are the answer and are left for him to count" (as-built 0237). So it is not a ship's row that gives rung 2 away. It is the staff's reading, which says the day a run would load and be due, and rule 6's stock by day, which would show the night the far place goes short. The same strip bears on rung 1, whose lesson is the two numbers of a supply order, and on rung 3, whose second directive says "Count the rations, and do not leave it late."

**What cuts each way.** For the facts: the paper is one for every game (decision 0240, rule F: "nothing is hidden by scenario"), and a paper that showed less on a rung would be a second paper to learn. At hundreds of ships nobody works forty passages by hand. Pillar 2 puts the staff's working where the commander reads it. The designer's standing word is that the reading is shown before signing, and the reading today already says when a first run would load and be due. Against: the amendment proposed to the pillars' cut on micromanagement says that inside a level "one thing is the player's to do: he writes the part of the plan that the level teaches". If the paper says the answer before he signs, the level teaches the control and the reading of the staff, and not the count.

**The architect's view,** which is question 1 and not a ruling: the facts stand. The part the level teaches is still his to write: he names the ship and gives the numbers, and nothing writes them for him. The same proposed text says he "may try it in a dry run and amend it" before he fights; the reading is the same leave given sooner. And a count that is hard only because the staff withholds its working is not a decision. What a rung should ask of him, once the paper shows the staff's working, is then a matter for the plan of rung 4, and the three rungs built stand as lessons in giving an order and reading the staff.

**What this plan does meanwhile.** Stage 8, the stock by day, was the one stage that waited on his answer, which he gave on Nov 30, 2026: the facts stand. No rung's game, mission, verdict or directive is touched by this plan. If he answers that the facts stand, the sentences of the directives that ask for a count ("Count before you choose." on rung 2, "Count the rations" on rung 3) are read again by the architect with stage 8.

### Rule 5: every order to the staff, and every direct order, is given on the paper

- **An order against a contact opens the paper.** DESTROY THIS FORCE and SHADOW IT on a contact's card open it as any order on a card does: the strip is the contact as the seat holds it, THE ORDER has the distance round the force and the choice of destroy or shadow, FORCES has ships and forces and air groups, LIMITS has the risk, and the staff reads it before it is signed. It takes one touch more than now. In return the order has its reading, and the limits the model has offered it since decision 0222 can be set; under decision 0245 they are his to name. This amends decision 0220's table rules 1 (the distance chosen on the card) and 2 ("No other call is made to give the order"): the order is previewed and approved as every order to the staff is. Whether `preview` takes this kind of order as it takes the others is confirmed by the architect before stage 6 is briefed; if it does not, stage 6 gains that mend and its class is said again.
- **A carrier force and a surface force are named on the paper.** Today a card of waters has a button for each such force ("Operate Task Force 17 from here"), which at thirty forces is thirty buttons. The card offers each kind once ("Operate carriers from here", "Station a surface force here"), and the force is a blank of THE ORDER: it is the order's own key and not a limit, it takes one force, and it is needed before the staff is asked (decision 0240, rule N). It is answered as rule 3's lines are. The heading is the kind's and the place's ("Operate carriers from the waters round Lunga") and still does not follow a blank. What is sent is what is sent now. This amends two rows of decision 0240's table of headings and its line "The card's ORDERS YOU CAN GIVE" under "What does not change".
- **What stays off the paper, and why.** A base's reserve, the orders' ranks, leave to launch and to prepare, APPROVE and CANCEL of a plan, the answer to a pursuit, what stops the clock, TAKE BACK and the return of a unit to the staff. Each is a standing figure, a switch or an answer about something already in force, signed where that thing is seen, in one touch. None is an order drafted, read by the staff and signed, which is what the paper is for.
- **The two rows owed to `docs/rules/differences.md`** by decision 0240 are settled: the contact's row is not written, since stage 6 ends the difference, and the as-built file says so; the deny's row (its draft heading against its words once signed) is written with stage 2.

### Rule 6: the staff's reading says the stock by day

- **What exists.** The staff plans a supply order's runs in a loop over its own readings of the place: the stock at the start of each day, that day's planned use, and the days of supply, with each run it proposes landed on its day. Those readings are dropped when the loop ends. The proposal carries another projection, made before the loop, which counts no run of the draft.
- **What is new.** The proposal keeps the readings the loop ends with, beside the projection it has, and `preview` gives them. This is a field of `Proposal` in `sim-core` (which is worked when asked and is not state: not hashed, not saved), the line that fills it in `sim-staff`, and the field of the answer in `sim-agent` with its schema. Nothing the staff decides changes, and no figure is worked that the staff does not work today; what changes is that one is kept.
- **What the paper draws.** Under the reading's head sentence, a strip with a cell for each day the readings reach: the day, and the stock at its start with the draft's runs landed. A day a run lands on is marked, and a day whose figure is below the floor he gave is drawn in the warning ink. The sentence the reading has now ("No run is needed yet. The first, of 25 t, would load on day 3 and be due on day 4.") stays above it. The strip is the staff's and is said as that: it is under THE STAFF'S READING and nowhere else.
- **Other kinds.** A proposal for another kind carries no figure by day, and the reading shows none. A dry run's estimate stays the paper it is.

### Rule 7: the paper's size, and the chart under it

The manager's second point: a paper this wide covers most of the chart, which matters if he is to choose from the chart.

**Ruled: the paper is for writing and the chart for choosing, one at a time.** At full size the paper may cover the chart; CHOOSE ON THE CHART, and every pick there is, draws it back to the slip and gives the chart the window (rule 3). The player never works the chart through a gap beside the paper.

**Pillar 4** says the map is the interface and cuts "modal spreadsheet screens": "Lists exist as a secondary view, never as the only route to a decision." The plan is held to that: every line that names something on the chart can be answered on the chart, and the list is the other way and never the only one. A paper that covers the chart while he writes is the cost of his first words, that this page should be "much more substantial"; the slip is what keeps the chart one touch away.

Three sizes, by the room the paper has and not by the game. The room is the window's width less the stop column where it is a column (from 1100 px of window) and less the margins; where the stop paper is a drawer it takes no room.

| The room | The paper |
| --- | --- |
| 720 px or more | Two columns, to 820 px (two of today's 400 px columns and the space between; 720 is two of 350) |
| Less, in a window of 760 px or more | One column, 400 px, as now; the parts in rule 1's order |
| A window under 760 px (a phone or a narrow pane) | The paper takes the whole window, in one column, with its own way back. A pick gives the whole window to the chart, with the slip along the top. The list takes the whole window |

**The foot is held at the bottom at every size.** This amends decision 0240, where below 760 px the foot is the paper's last part: there the paper was a short card in the lower half of the window, and here it has the whole of it.

The figures are to be tried by hand and are the architect's to change on what is seen. The live site was seen by the manager at about 400 px wide; that is the narrow row, and every stage is tried at that width. A paper that is read and is opened from the order paper (the estimate of a dry run, a plan) lies over it as now and gives way back to it; that is tried by hand at each size, since the order paper is now wider than the paper over it.

The card of what was touched keeps its 400 px. The paper and the card no longer share one width.

### What does not change

- What any order sends, key for key. The paper is laid out again; the commands are the ones sent now. An order against a contact gains a reading before it is signed and may then carry limits, sent as any order's are.
- Decision 0245: every forces line and the source start unanswered and are answered before the order is sent; "Leave to the staff" is offered only where it is true; a paper under another order reads "As the order above"; what a list offers and its order (rules 9 and 10).
- Decision 0240: the heading in words, rule N (what an order needs is a blank that starts empty), the look of a blank.
- Decision 0219: every order is taken at any hour, and the foot says when it acts.
- The words: "order", "direct order", "the staff's reading", "Not set", "Left to the staff", "None named". Never "placeholder".
- One seat. The paper reads the seat's tools and nothing else.
- The stop paper, SIGNED, YOUR ORDERS and THE ORDERS.

## The paper of rung 2, as it would open in two columns

For the eye only: the places of the parts. The figures are the directive's, and none is an expected value of a test.

```
← BACK TO THORNWICK
ORDER TO THE STAFF · DRAFT
Keep Thornwick supplied
1,000 men · 25 t of supply · 5 days at 5 t a day
------------------------------------------------------------------------------
THE ORDER                              | LIMITS
Never below [   ] days of supply       | Risk            Preserve [Balanced] Press
Each run brings [   ] days more        | Keep within     Not set
                                       | Protected ships Not set
FORCES                                 | Rank            Not ranked · THE ORDERS
Ships        No ship named yet.        |
[ ] Halberry · freighter · at Saltmere | THE STAFF'S READING
    200 miles · carries 3,000 t        |
[ ] Merrowdale · fast transport · at   |
    Saltmere · 200 miles · carries 30 t|
0 named of 2 offered                   |
CHOOSE FROM THE LIST  CHOOSE ON THE CHART
From         No source named yet.      |
CHOOSE FROM THE LIST  CHOOSE ON THE CHART
------------------------------------------------------------------------------
Limits · Risk: balanced · nothing else set
Not yet given: the days of supply, a ship, the source.
Acts at 1800, with tonight's orders        [ SIGN AND SEND ]  [ DRY RUN ]  [ TEAR UP ]
```

## What was weighed and not chosen

- **The fold kept, opened by default.** It answers "don't hide it" on the day and leaves a control that hides the limits again. Not chosen: he asked that they not be missed, and a thing that can be folded can be missed.
- **A paper narrow enough to leave the chart beside it,** so that he picks through the gap. At 1440 px with the stop column the gap beside an 820 px paper is under 200 px, and beside a 400 px paper the paper is what he found too slight. Not chosen for the slip, which gives the chart the window when it is wanted.
- **The stop column put by while a paper is open,** to give the paper and the chart its room. Not chosen: the clock, his orders and what is signed are what he checks an order against, and it would be a second thing moving when a paper opens.
- **The list in a window of its own, over the chart.** Not chosen: pillar 4's cut on modal tables; the list is the paper's own body and DONE is one touch.
- **A box drawn on the chart to take what is inside it.** Not chosen: a drag moves the table. ALL IN VIEW does that work with the view he has.
- **Every unit of a kind shown, those that cannot do the job in fainter ink with the fact that rules them out.** Not chosen: decision 0245, rule 9 has a list offer only what can do the job, and "why not this ship" is a matter for the record on what can serve an order.
- **The tool for what can serve an order planned here,** as this plan's first draft had it as a seventh stage. Not chosen, on the review: each kind's test must be written from the doctrine's code before the designer is asked to approve it, the tool reaches four crates, and its cost at size is not measured. It is a record of its own.
- **The projection `preview` already has, drawn as it is.** Not chosen: it leaves the draft's own runs out, so on a draft it would show the place going short on days a proposed run feeds it.
- **Rank as a control on the draft.** Not chosen: a rank is a place among all the orders (decision 0222, rule 15 on review). It is said on the paper and set where they are all seen.

## Stages

The plan takes class 3's ceremony under decision 0233: it amends parts the designer confirmed in decisions 0220, 0221, 0222, 0240 and 0245, so it had an independent review and waits on his word. Each stage is one branch and one pull request, and each is class 2: it changes what the table or a tool gives and no rule. For each the architect writes the check's statements before the build is briefed; they are named here and not written.

**At size.** No game on file has hundreds of ships a side, and none is made here. Two things stand in. The check runs the page's pure functions in node over a list it makes: 400 ships in 60 forces and 60 ports, 120 air groups, 80 land units and 40 boats. And the page gains one hook for a trial by hand, beside the two it has (`window.flagplotLayout`, `window.flagplotChartHash`): it draws the chart and a paper from a model handed to it, of that size, and sends nothing. With it the list, the rings, the counts, the fading and a pick are tried on the chart at size in stages 4 and 5.

For every stage the architect is shown: the statements restated and the new ones passing; the paper tried by hand in a browser on rung 2 and on the 39 days, at 1440, 1100, 760 and 400 px wide, with a picture of each; `table/README.md` and `docs/manual.md` changed where they describe the paper; and the pull request.

| Stage | What it builds | Class | Where |
| --- | --- | --- | --- |
| 1 | Limits stand open | 2 | the table |
| 2 | The seven parts in one order, on every paper | 2 | the table, `docs/rules/differences.md` |
| 3 | Two columns and the three sizes | 2 | the table |
| 4 | The form of a line, and the list | 2 | the table |
| 5 | Choosing on the chart | 2 | the table |
| 6 | Every order to the staff on the paper | 2 | the table |
| 7 | An order in force reads as its paper | 2 | the table |
| 8 | The stock by day in the reading | 2 | `sim-core`, `sim-staff`, `sim-agent`, the table |

**Stage 1, limits stand open.** Rule 2, on the paper as it is today, one column and 400 px: LIMITS and YOUR PLAN lose their folds, the rows say "Not set" or what is set, the row of rank is added, the foot gains the limits' line. Small, and first, because it answers the plainest of his words. New statements: `limits_stand_open` in `check_screen.py`. Restated: `the_face_and_the_fold` (the fold, its closed line, the one-line case of rule F), `every_limit_is_the_commanders` (the closed line's words, the risk's place), `the_fold_and_the_keys`, `the_limits_on_the_paper`, `your_plan_on_the_order_paper` (P1), `a_reason_leads_to_his_line` (R5, which opens the fold `p-plan`). `web/check.mjs`: none new; statement 15 holds the page as shipped.

**Stage 2, the parts.** Rule 1 in one column, for all eight kinds of paper: the strip, the labels, the order of the parts, the foot's lines, and the foot held at every width. The strip is drawn from what the cards read now and from `measure`'s `sea_route`; no tool changes. The deny's row is written into `docs/rules/differences.md`. New: `one_paper_for_every_order` (the tables of kinds against the parts, held for each kind of paper). Restated: `one_order_paper`, `the_paper_reads_as_the_order` (A1's order of parts, the foot below 760 px), `the_face_and_the_fold` (B1, the reading's place), `the_empty_floor` (the fact of the place moves into the strip), `land_unit_orders`, `the_staffs_reading`, `your_plan_on_the_order_paper`. `web/check.mjs`: none new.

**Stage 3, the sizes.** Rule 7: two columns, the narrow paper that takes the window, the paper's width apart from the card's. New: `the_paper_at_three_sizes`. Restated: `the_paper_reads_as_the_order` (the width), `the_words_and_what_the_papers_say` (the width it pins in `body.papered #prompt`). Tried by hand with care at each width, and with a paper that is read opened over it.

**Stage 4, the form of a line, and the list.** Rule 3 but for the chart, and rule 4: the rows of what is named and the likeliest, the count, the list with its filter, groups, order and keys, for every line of rule 3's table, the direct order's among them; one function for every change to a draft. CHOOSE ON THE CHART is on the source alone, as now, until stage 5. The hook for a trial at size. New: `choosing_from_a_list` (the form of a line the same at 2 and at 400; the groups, the order, the filter and the count over the made list; a force named whole; Protected ships singly; a group's tick). Restated: `every_limit_is_the_commanders`, `the_limits_on_the_paper`, `the_face_and_the_fold` and `your_plan_on_the_order_paper` (they run `limShips`, `limSupplyShips` and `limAir`), `a_ship_in_port_is_named`, and the helpers that tick a ship by its place in a list (`rung_one_order`, `rung_two_order`, `rung_three_take`, `rung_three_supply`). No check holds a force's Detach, Join and Fuel from lines today; the new statements do. `web/check.mjs`: none new.

**Stage 5, choosing on the chart.** Rule 3's chart: the slip, the view eased below it, the lit and the named, a touch, a place with several, ALL IN VIEW and TAKE BACK THE LAST, the pick on every line that has places and on every paper with a source. New: `choosing_on_the_chart` (one function gives the list's rows and the chart's lit things; a pick and a tick write the same draft; a one-thing line ends at the first touch; ALL IN VIEW is undone whole; the paper comes back as it was and the staff is asked once). Restated: `the_face_and_the_fold` (B10, the source's pick) and `the_submarines` (the line it quotes of the chart's touch, which gains a pick). Tried by hand at size through the hook: this is the stage a script reads least of.

**Stage 6, every order to the staff on the paper.** Rule 5: the contact's two orders, and the carrier's and the station order with the force as a blank. New: `every_order_has_a_paper`. Restated: `orders_on_the_card` (the card's buttons), `the_paper_reads_as_the_order` (two rows of the heading's table), `follow_code` (it runs `followOffer` in node), `a_force_ordered`, `a_force_followed_through_a_bridge` and `a_refusal_at_dusk_through_a_bridge` (the contact's order is previewed and approved; what reaches the engine is held to be what it was), and wherever a check opens a carrier's or a station order by its button: `the_empty_floor`, `the_orders_of_rung_three`, `the_staffs_reading`, `the_limits_on_the_paper`, `the_face_and_the_fold`. `web/check.mjs`: none new.

**Stage 7, an order in force reads as its paper.** Rule 1's last paragraph: the plan paper's account of the order as given, under the paper's labels in the paper's order, each row with its CHANGE. New: `an_order_in_force_reads_as_its_paper`. Restated: `limits_in_force`, `the_plan_paper_marks_whose_line`, `reason_limits_as_links`, `a_reason_leads_to_his_line`.

**Stage 8, the stock by day.** Rule 6. The designer answered question 1 for it on Nov 30, 2026; it may go at any time after stage 2. It touches three crates: `Proposal` gains the field in `sim-core`, `sim-staff` keeps the loop's readings, `sim-agent` gives them in `preview` and its schema (`crates/sim-agent/schemas/preview.schema.json`, and `command_defs.schema.json` if the shape is defined there). Class 2 on these terms, which the architect is shown: every pinned hash as it is; the staff's decisions as they are in every recorded game (`replay --check-staff`); a test in `sim-agent` on the frozen figures whose statements and expected readings he writes first in its doc comment and nowhere else; the agent interface's version raised, and each remade transcript's change being the version and the new field alone, in the pull request's last commit (decision 0233, C). If a hash or a decision moves the stage is class 3 and stops. New in `check_screen.py`: `the_reading_by_day`. Restated: `the_staffs_reading`, `the_readings_mends` (M6, M7). `web/check.mjs`: statements 7, 17, 18 and 19 compare each `preview` with the native door's and pin nothing, so they hold the new field as written; none is restated.

Stages 1, 2 and 3 go first, in that order. Stages 4, 5, 6 and 7 follow in that order. The as-built file for this record is written with each stage.

## Rule card

No rule of the game is added, changed or removed: no state, no draw, no event, no order, no tool kind, nothing hashed or saved.

One thing is added to what a seat is given, at stage 8: `preview` gives the readings the staff's planning ends with. Reads: the staff's proposal for the draft, which `preview` already asks for, and which reads the seat's `SideView`. Writes: nothing. What a side learns by it: nothing of the enemy; the readings are of the side's own base, its own planned use and its own ships' runs.

## What it leaves out

- **What can serve an order:** which units can do the job of each kind, a ship's speed and hours, the days of a place's need she carries, and one answer in place of many calls. A record of its own (rule 4).
- **No rung is planned again** (question 1).
- **Part of a task force is not named** on a forces line.
- **A unit that is not offered is not shown,** and the paper does not say why.
- **The deny order's distance stays the card's choice** of two, and is not made a blank.
- **What an agent's seat or a scenario's commands get by default does not change.** An agent gains the field of stage 8 and is asked for nothing new.
- **The stop column is not laid out again,** and what is signed off the paper stays there (rule 5).
- **The glossary and `docs/rules/` do not change,** but for the one row of `differences.md`: no rule does. `table/README.md` and `docs/manual.md` change with each stage.
- **No game of hundreds of ships a side is made.**

## Questions for the designer, and his answer

Both were put to him on Nov 30, 2026 as written below, each with the architect's recommendation, with the question "Do you agree the plan, with the architect's answer to both questions?" He answered: "Yes, build it". So the plan is agreed; question 1 is (a), the facts stand on the paper for every game, and stage 8 no longer waits; question 2, an order against an enemy force opens the paper. Two things follow and are kept in `docs/open-work.md`, "Next": the record for what can serve an order (rule 4), and the directives' sentences that ask for a count, read again with stage 8.

1. **Do the facts stand on the paper, on every rung?** The staff's reading already says when a first run would load and be due, and stage 8 would add the stock by day; a later record would add a ship's hours to her row. With them the counts that the three rungs' directives ask of the player are read off the paper before he signs. Either (a) the facts stand, for every game; the rungs built stay as they are, as lessons in giving an order and reading the staff, the directives' sentences that ask for a count are reworded with stage 8, and what a rung should ask of him is taken up when rung 4 is planned; or (b) the paper holds back the staff's figures by day, on the ladder or everywhere, and stage 8 is not built. **The architect recommends (a):** what a level teaches is still his to write, the pillars already give him a dry run before he fights, and a count that is hard only because the staff does not show its working is not the decision the game is about.
2. **An order against an enemy force opens the paper.** DESTROY THIS FORCE and SHADOW IT are signed from the contact's card today with one touch, no reading and no limits. Under the plan they open the paper as every order does: one touch more, and the order has its reading and its forces and risk to name. The other course keeps them on the card as the one order that is not given on the paper. **The architect recommends that they open the paper.**

## What the review found

An independent reader, given the record and the code and not the reasoning, made eighteen findings on Nov 30, 2026. Each was checked against the source by the architect. All are accepted; two in part.

| | The finding | Ruling | What changed |
| --- | --- | --- | --- |
| 1 | The projection `preview` could give leaves out the draft's own runs | Accepted; read in `proposal.rs`. The loop's readings are kept and given | Rule 6; stage 8 names `sim-core` and `sim-staff` and its terms; what was weighed |
| 2 | The tool's stage named too few crates and under-stated what it reads | Accepted | The tool is taken out of this plan; rule 4 names the crates for the record that follows |
| 3 | Each kind's test and "fittest" were left to the brief, and the order reversed decision 0245, rule 9 | Accepted, by the reviewer's second course: a record of its own. Decision 0245's order of a list stands and is not changed | Rule 3, rule 4; seven stages became eight with no class 3 stage |
| 4 | The amendments were not stated exactly | Accepted | The Standing; "What this amends, exactly" under rule 2; rules 5 and 7; the two rows owed to `differences.md` |
| 5 | "One layout" was not one: two forms of a line by count, a direct order's lines outside rule 3, the plan paper left out, rule 5 overclaiming | Accepted. One form of a line at every count; the direct order's lines are in rule 3's table; an order in force reads as its paper (stage 7); rule 5 says what stays off the paper and why. In part: a line whose things have no places of their own (Detach, Join) has no pick on the chart, since there is nothing there to touch | Rules 1, 3 and 5; stage 7 |
| 6 | Protected ships and Wait for do not fit "a force is named whole" | Accepted | Rule 3's table and the paragraph on a force named whole |
| 7 | The force of a carrier's order is not in the limits model | Accepted: it is the order's own key and stands in THE ORDER; one function changes a draft | Rules 1, 3 and 5; the kinds' table |
| 8 | In one column the reading went back to the bottom unargued, and the foot is not held below 760 px | Accepted. The order is argued; the foot holds the reading's head sentence and is held at every size | Rule 1, "Why the reading is last"; rule 7 |
| 9 | The ruling on the ladder cited one side of the pillars, mistook what settles rung 2 and passed over rungs 1 and 3 | Accepted. It is no longer a ruling: it is question 1, with both sides and the three rungs | "The ruling on the ladder, and what is put to the designer"; question 1; stage 8 waits on it |
| 10 | A new order is silently ranked last | Accepted: a row of fact, with the way to THE ORDERS | Rule 2 |
| 11 | Statements the stages break were not named | Accepted | The stages' lists; stage 8 names the schemas |
| 12 | The test at size was ships only and the chart at size was tried nowhere | Accepted | "At size": the wider made list and the hook |
| 13 | The slip was vague | Accepted | Rule 3, the chart |
| 14 | "That can do it" claims a judgement nobody has made | Accepted: "offered" | Rule 3 |
| 15 | "Eats 5 t a day" mislabels the planned use, and the strip's own rule contradicted itself | Accepted: the card's words, and the miles named as the one thing added | Rule 1, the strip; the picture |
| 16 | No "What was weighed and not chosen" | Accepted | That section |
| 17 | Pillar 4 was not weighed | Accepted | Rule 7 |
| 18 | Stage 2 too large; "beside the stop column" undefined; the paper against `#sheet`; the island's strip; figures with no basis; a control shown before it is built | Accepted. In part: the figures are still the architect's to change on trying, and each now says what it rests on | Stages 2 and 3 split; rule 7; the kinds' table; rule 3 (six rows); stage 4 |
