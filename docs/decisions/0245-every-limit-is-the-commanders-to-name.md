# 0245: Every limit is the commander's to name

Status: decided by the designer on Nov 28, 2026, and written by the architect. Reviewed before the build by a reader who had not seen the plan.

Summary: On an order's paper no limit starts at "the staff's choice". The forces lines (ships and forces, air groups, land units, boats) and the source start empty on the face of every order that can carry them, and the commander names what the order is given. Every such line is answered before the order is sent: units named, none, or left to the staff, which is a choice he makes on that line and not what he gets by saying nothing. A list offers only what can do the job, the likeliest first. No rule of the game changes: the engine reads a limit as it did.

Standing: Decided by the designer; amended on review (rules 1 to 3, 5, 6, 6a, 7 and 11); amends decision 0222, rule 1 ("each at the staff's choice until set") and its ruling on the fold, decision 0228 as the table presents the staff's choice of a source, decision 0232 as a landing's lines start, and decision 0240, rules F and N (the face of the paper); built for the table (rule 10's "can do the job" for kinds other than a supply order is still to settle)

## Why

The designer, playing rung 1 on Nov 28, 2026, on the order paper's Ships and From lines: "I want the default to be user-assigned. For everything. Because this game is about giving orders." Asked whether that is every limit of every order or only the ships and the source: "Every limit." On the lists: "Offer only ships and task forces with ships that can do the job. Also, show by relevancy - task force and ships that are close to source or target and/or are most suitable for the job."

Decision 0222 put the limits on the paper "each at the staff's choice until set", folded away. A player who signs such a paper has given the staff an end and nothing else, and what the staff then takes is the staff's order, not his. Decision 0240 already made a supply order's ships and source blanks that start empty. This makes that the rule of every order.

## The rule

All of it is the table's (`table/index.html`). The tools, the engine and a scenario's commands are as they were: an intent with no forces limit is still the staff's free choice, for an agent and for a scenario file.

### The forces lines

1. **Each forces line starts unanswered.** Ships and forces, air groups, land units, boats: on a new paper nothing is ticked and nothing is chosen for him. Beside an unanswered line the paper says that nothing is named yet, as a supply order's lines do today. Unanswered is a state of a draft only: it is never sent, and a paper that reads an order in force never shows it (rule 11). A kind of which the side has nothing at all (no air group, no land unit or no boat in the game) has no line and asks for no answer: found on trying the page, where a game with no aircraft asked for its air groups.
2. **A line is answered in one of three ways:** units ticked, which are sent as named; "None", which sends that kind in the forces limit's `none_of`, so that the staff uses nothing of it (decision 0222, ruling A); or "Leave to the staff", which leaves that kind unbound, as an unset limit is today. Each may be taken back. None of the three is the starting state.
3. **Every forces line is answered before the order is sent.** While one is unanswered SIGN AND SEND waits and the line says what is not named yet. An empty line is not read as "None": as first written this plan had it so, and the review showed that an order with one line named and the rest empty would then go out with whole arms cut off and nothing said (a hold with its men and source named and no ship would form a supply with no ship to carry it).
4. **The forces lines stand on the face of the paper,** under the heading, for every kind of order that offers them, in the order ships and forces, air groups, land units, boats, with "From where they lie" under the ships line where the kind offers it. They are what the order is given with (decision 0240's test for the face). Where that leaves a kind's fold holding the risk alone, the risk stands on the face and the kind has no fold (decision 0240, rule F).
5. **"Leave to the staff" is offered only where it is true.** On an order to take a place that stands under no island, every forces limit on its chain binds the air groups whether it names one or not (`groups_on_chain`, decision 0151, 4), so air groups left unnamed are none. There the air groups line offers units and "None" and no more. Changing that reading is the engine's and is not asked here.

### The source

6. **The source starts unanswered on the face** of every order that offers one (hold, take a place, control an island; a supply order has it already) and is answered before the order is sent: a base named, or "None named". What follows from "None named" is not the same in every game: the staff chooses a source only for a hold with men or an island, and only in a game whose scenario says its staff does (decision 0228; the ladder's games do not), and elsewhere no supply is formed. The table is not told which, so the choice does not promise either: the staff's reading under the order says what it would do, as it does for every draft. A supply order still needs a base named.

### A paper under another order

6a. **Under an order above it, a line starts "As the order above"** and sends nothing: a landing written under an island (decision 0232), or any order whose limits are read down from a parent. Nothing there must be answered. He may still narrow a line by ticking units, as now; a landing sends no "None" (decision 0232's `landingLim`), and a source named there is the parent's or is refused, so it is not asked for.

### The other limits

7. **A limit that only narrows is "not set", not "the staff's choice".** Keep within, strike first, protected ships, not before, wait for, after and knowledge stay in the fold and need no answer. Unset, each says "Not set" where it said "The staff's choice". The fold's closed line says "nothing else set" where it said "the rest the staff's choice". The same words change wherever the table says them: the plan paper's way back ("Back to the staff's choice" becomes "Leave to the staff", which clears the forces limit whole, kinds and source together, as now), the staff's "our choice", and YOUR ORDERS.
8. **Risk starts at balanced,** as now. The designer was asked and left it.

### The lists

9. **A list offers only what can do the job, the likeliest first.** For a supply order: a ship in port whose class carries cargo, and a task force with such a ship afloat; first the nearest to the place supplied or to the source once named, then the one that carries most, then by name; each line says what it carries. The seat's tools give a ship's `cargo_capacity_t` for this (agent interface 59).
10. **For the other kinds the lists are ordered by nearness** to the order's place, then by name, and offer what they offer today. What "can do the job" means for each kind (guns for a bombardment, range for a strike, lift for a landing) is settled kind by kind as each is built, each with the fact the seat's tools must give.

### An order already in force

11. **The plan's paper shows what was sent.** A kind in `none_of` reads "None"; a kind not bound reads "Left to the staff"; units named read as ticked. Changing any is the command it is today (decision 0222, rule 9). A source that was not named reads "None named", as it does on a draft, whoever gave the order (found on trying the page: it had read "Left to the staff", which rule 6 does not promise). An order from a scenario's commands or an agent, with no limit, reads "Left to the staff" on every forces line. The readers of an order in force (`limFromBodies`, `limFromState`, the plan's parts and the fold's line) never give "unanswered".

## What a side learns by it

Nothing. Every limit is the side's own, and a ship's cargo capacity is the side's knowledge of its own ship.

## Rule card

No rule of the game is added. The table reads: the draft's limits, the side's forces, bases and ships in port, and a ship's `cargo_capacity_t`. It writes: the `set_limit` bodies sent with the order, which gain `none_of` for each forces line left empty.

## Games on file

None moves. No scenario file, recorded game or staffed game is given a limit by this; the agent interface's version rose to 59 for rule 9 and the transcripts of five recorded games were remade for the version alone.

## Found on review and not this plan's

`docs/rules/08-the-staff/commands.md` says a take's forces limit with no source is refused; the code refuses only an order to keep a place supplied. The row is checked and put right with the build.

## What it does not do

- **It does not change what an agent's seat or a scenario's commands get by default.** An intent with no limit is the staff's free choice there. Whether an agent should also be made to name its forces is not asked here.
- **It does not define "can do the job" beyond a supply order** (rule 10).
- **It does not make an order with many lines quick to give.** An order to seize and hold an island has four lines and a source to answer, and its list of land units is every unit of the side. That is the cost of the ruling and the reason for the next step.
- **It does not group a long list** by base or by force, or let a touch on the chart tick what lies there. Both are wanted for games with hundreds of ships and are the next step after this.

## The checks

`table/check_screen.py`, statements B1 to B10 and those that quote "The staff's choice", are rewritten to these rules by the architect before the build. The directives of rungs 1 and 3, which tell the player where the lines are, are read again against the new face.
