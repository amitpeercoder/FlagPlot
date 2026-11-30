# 0256: Two orders that want one force, and what an estimate says of the one that waits

Status: a plan by the architect, written on Nov 30, 2026, for what decision 0176 left owed (its rulings, 3; its reading of Nov 24, 2026; `docs/open-work.md`, Next): the case of a plan displaced by a take of another place, with its figures and hand calculation; the lift and the weight of supply in what an estimate says is needed; and the end of an intent that is not a place. Class 3 (decision 0233): it changes a rule of the staff, two rules of the estimate, and adds a scenario. Read by an independent review on Nov 30, 2026 and amended on it (the last section). Its four questions were answered by the designer on Nov 30, 2026, each as recommended ("Answered by the designer", below). Nothing is built. Its number is 0256 because 0254 and 0255 are taken by the plans of pull request 855.

Summary: The case decision 0176 owes could not be given figures on the rules as they stand, because two orders to take two places that name one transport force fight over it each morning and the one lower in priority sails first. The staff will keep a force for the order that has it: a landing keeps its force and its units until its order's plan ends, and of two orders that name the same force the one earlier in the order of service has it. On that rule the case is worked by hand: a take of a second place is met on day 12 and not day 7, or not inside 8 days, and the estimate names it as displaced; with the priorities exchanged the course waits and nothing is displaced. With it, a plan order and an estimate say the lift and the weight of supply a landing needs, and an estimate reads an end that is kept and not reached: a base kept supplied. Waters denied are left out again, with the reason.

Standing: Approved by the designer on Nov 30, 2026, with his four answers (a landing being readied keeps its transports; of two orders that name one force the higher has it until it is done, and no stop for the one that goes without; the paper shows the lift and the supply; an estimate reads a base kept supplied); class 3; three steps; nothing built; step A begins after decisions 0247 and 0253 are merged

## Why

Decision 0176's reading of Nov 24, 2026 gave the owed case its shape: one transport force, two places, two takes in the commander's order of priority; the first take's course has the force; the second plan is met later, or not inside the horizon; the estimate names it under what the other plans lost; and with the priorities exchanged the two lines exchange. It is step 3 of the spec's operation, "A second plan needs some of the same shipping and stock. The staff shows what each order of priority costs the other" (`docs/step3-spec.md`, The operation).

The architect worked the case on scenario 95's map and figures, with a second place and a second unit, and played it on the engine as it stands (main at 3221c5e3) before writing a number. It does not play as the shape says:

- **Two root takes that name one transport force both form a landing for it.** Where the commander names all three of the task forces, the land units and the source, the first choice (chapter 8, Taking a place, Prepare, items 2 and 3) asks only that the force lies stopped at the source. Nothing asks whether another take has it. On the inputs of the case below, with the take of B given on day 2 at rank 1 (the reviewer's run): the force is ordered to prepare a landing at B on day 2, at C on day 3 and at B on day 4; both units are ordered aboard on day 4 and only the unit for C goes; a load to 90 t is ordered; the force sails for C on day 5; C is taken on day 6 and B on day 10. The take lower in priority went first. With no rank on the second take the same contest goes the other way: B on day 5 and C on day 11. The architect's own first run, with the second unit to be used from day 1, gave the same contest a day earlier each way.
- **The contract says who has it.** "Where two intents need the same force, the higher priority has it" (`docs/step3-spec.md`, Competing demands). The staff keeps that between two supply runs, and, since decision 0232 (its rule 11; `docs/rules/differences.md`, row 85), between two takes under one island: a landing keeps what it has, and what the commander named for a take is that take's. It was never made for two takes that are orders of their own. Decision 0245 has the commander name the forces of every order at the table, so two orders of his that name the same transports are what a player will write.

So what is owed is a rule before it is a figure. The estimate itself needs nothing new to show a plan displaced: its counting is built and tested (decision 0176, amended 11).

Two things were left with the case (decision 0176, amended 5, and "What it leaves for later"; decisions 0178 and 0181 passed the first on). An estimate says what a course needs in men and not in ships or tons, though decision 0161's rule 13 lists "men, lift, supply for the days". And an estimate of an order to keep a base supplied, or to deny waters, says only that it has no end to read, so a take that draws a base's stock below the floor another order set shows nothing under what the other plans lost. The spec's own example of a displaced plan is of that kind: "keep the convoy where it is, or borrow it and take the shortage".

## What was weighed

- **Give the case figures on today's rules.** Not done: what plays today is a contest decided by which take is served last, and a hand calculation would pin it.
- **A higher order takes the force from a landing being readied.** The spec's words allow it: the higher priority has the force "among the forces not held to another task by a protected commitment", and "a changed priority is a new allocation from the next day". The architect recommends against it, and asks (question 1). The built reading of the contract, in the supply doctrine since decision 0107 and under an island since decision 0232, is that what a run or a landing has it keeps until it is back, and priority decides among what is free. Taking a force from a landing half readied loses its loading and its rehearsal's place, needs a rule for a landing stood down and taken up again, and leaves a commander who ranks a new order with two landings neither of which is ready. He has the direct means already: he withdraws the lower order or holds its force, and the estimate shows him what each order of priority costs before he chooses.
- **Only "a landing keeps what it has", with no reading of what was named.** Then a take higher in the order that is still waiting (for its men, for a leave) loses its named force to any take that forms a landing first, whatever the ranks. The commander's order would hold only on the morning two takes choose together.
- **The lift and the supply read from the worlds' orders, not the plan order.** An estimate could read what was loaded and what sailed in the worlds it played. It would say what the course took and not what it has to draw on, and the plan order a commander reads outside a trial would still not say what is to sail. The staff already works both figures; the plan order carries them.
- **A met day for an end that is kept.** An order to keep a base supplied is met most days and its cost is the days it is not. "Met and kept by a day" hides a dip that recovers. It is given in days.

## The rules as planned

### A. A force two takes want

These are for "take a place", whoever made it and wherever it stands, a root or under an island. They carry decision 0232's rule 11 (chapter 8, Taking a place, Under "control an island", item 4, its second and fourth parts) to takes that are not under one island; between orders of his own the order of service decides what was only named (rule 2). Where "the order of service" is said, it is the order the staff serves intents in: by rank, 1 first, read up the tree, then those with none, each by number.

1. **A landing keeps what it has.** While a "ready a landing" is in force under a take whose plan has not ended, the force the task is of, and the task forces and land units of its forces limit, are kept from every other take of the side, whatever the order of service. What a take's own landing has is never kept from that take: this rule goes before rule 2.
2. **What he named is kept from the takes after it.** The task forces and the land units named in the forces limit of a take the commander made, whose plan has not ended, are kept from every take later in the order of service, whether the later take names them or leaves the choice to the staff. A take earlier in the order may have them, named or chosen, unless a landing has them (rule 1): the higher order has the force. A plan not ended is a draft, one preparing and one released; what a take named comes free on the morning its plan is marked complete, cancelled or failed, and a take set again keeps it again. Under one island the two parts of decision 0232's rule 11 stand as they are: there what he named for a node is kept from the takes beside it whatever their order.
3. **The test is made wherever a take chooses a force or a unit:** in the first choice where the commander named all three, which makes no test of another intent today; in the staff's own choice (With no forces named, item 1), which today keeps what an intent of another tree served before names, and what a landing has only between takes of one island; in the choice made again on the first count; and for a later lift and a second lift. One function gives what is kept from a take, as today.
4. **A take that goes without forms nothing with what is kept,** and chooses among what is left to it by the rules as they are. Where nothing is left, it forms no landing and gives no order under the end; its reason each morning names the force or unit and the take that has it, and says that it comes free when that take's plan ends. It hands in no notice for this: it can meet its end, later (question 2 asks whether he is to be stopped for it). Its plan is made ready on leave to prepare as today.
5. **Its plan order says so.** What a plan order waits for (decision 0159, 16) gains one kind: a force or a unit another take has, naming it and that take, not met, with no day. So the day expected ashore is not given, as for any wait with no day. The estimate's "what it needs and has" carries it as it carries every wait.
6. **Left as it is:**
   - What the staff may not take for a take it assembles from the limit of an intent of another tree served before it (With no forces named, item 1). It reads every kind of intent, does not look at that intent's plan, and keeps a source base too. So a force named by a take that has been met is free to a later take that names it and not to one that leaves the choice to the staff, and two landings may sail from one base only where the later names the base. It is written in `docs/open-work.md` and the architect rules on it when a game needs it.
   - The supply doctrine and the lifts of a hold. A force readying a landing is already no free unit of a supply pool (decision 0232, rule 11, its third part). A force a take has named and has formed no landing with is still a free unit to them: rule 2 is between takes.
   - The order of service itself. The spec breaks a tie of rank by the earlier date and then the lower number; the staff serves by rank and then by number, for every kind. Not changed here.

### B. The lift and the supply a landing needs

7. **A plan order of a "take a place" gains the lift and the supply of its first lift,** while a landing is formed under it and no man of the landing's units is ashore at the place. Each is worked by the function the take's own orders are worked by, and by no second formula.
   - **The lift:** the landing's force; the fighting men of the landing's units; the berths they take and in how many ships, by the choice of ships of Prepare, item 4; and the berths and the ships that carry men of the whole force.
   - **The supply:** the daily charge of those men; the days it is reckoned for (15, or the days the check that the place can be held sets); the weight wanted, the charge times the days; what is aboard; what the source holds above its reserve that the take may draw; the room of the force's ships; and the weight the staff reckons to load to, the least of them as the load order reckons it on that stock (`take.rs`, `supply`). It is a reckoning on the stock as the plan order is asked: what the men at the source eat before the load is taken is not taken off it.
   Neither is given where no landing is formed, for a later lift, or for an intent of another kind.
8. **The estimate's "what it needs and has" carries both,** from the plan order it already reads (chapter 9, The estimate, rule 7). A seat's words say them in the lines decision 0243 made: the supply under what it needs and lacks where the weight reckoned is below the weight wanted, with the shortfall; else both under what it needs and has. Men short of the men wanted are said there already.
9. **Cover is not added.** The tasks under the order already name each cover, escort, bombardment and carrier task (the plan order's tasks). What a course needs in cover as a figure is left out.

### C. An end that is kept

10. **Two kinds of end.** An end reached is a place being the side's: take a place, control an island, hold (chapter 9, The estimate, rule 1, unchanged). An end kept is a state that is to hold on every day: keep a base supplied. An estimate reads both. An intent of any other kind has no end an estimate can read, as today.
11. **Kept, of a day.** One function says whether a keep supplied is kept at the end of a day, from the side's own view, and it can be put to a live game's view as to a world's, as the test of a place met can: the side holds a base in the hex of the intent's base, and the side's days of supply in that hex (the glossary's figure: the stock of all its bases there over the planned use of the day) are at least the intent's floor, or there is no figure because there is no planned use. A hex in which the side holds no base is not kept, and that includes a base the order lawfully waits for (decision 0248): the estimate gives the days and does not judge them. The figure is read at the day's end, where its own rule says it reads the same as at the next morning.
12. **Which intents.** A keep supplied of the commander's own that is in force, whatever the state of its plan: the end is his and the plan is the means. A keep supplied the staff formed under a hold is not read by itself, and a hold is read as a place, as today (What it leaves out).
13. **What a trial keeps.** The play records, for the side tried, at the end of each day, whether each such intent is kept, by rule 11, from the view it already takes for the bases (decision 0176, amended 1). Nothing else of the world is read.
14. **How it stood,** in place of how it went, for an end kept: the worlds played; those in which it was kept at the end of every day played; the days not kept, as the lowest, the middle and the highest over the worlds played; and, over the worlds with such a day, the first day not kept, as the earliest, the middle and the latest. Each world keeps its own two figures. A world that could not be played is counted apart, as today.
15. **What the other plans lost** reads an end kept too. Another intent of the commander's with an end kept is given with the course and without: the worlds in which it was kept on every day, and the middle of the days not kept over the worlds played. It is named as displaced where it is kept on every day in fewer worlds with the course, or its middle of days not kept is higher.
16. **Where the worlds part** gives each side of a parting its figures of rule 14 for an end kept, and shows the parting where they differ.
17. **The words** say "kept on every day in N of M worlds" and the days, and no chance, per cent or points.

## Rule card

- **Reads.** A: the side's command state (intents, their forces limits, plans and their states) and its own forces and units, through its view. B: the same, the force's ships and their classes, the source's stock and reserve, the ground figures. C: a world of a trial through the view of the side tried: its bases and its days of supply in a hex.
- **Writes.** A: nothing new: an order to prepare a landing where today there is one, or none and a reason. No state, event, draw or hash; the doctrine's version rises by one. B and C: nothing in any game; a plan order and an estimate are worked when asked and stored nowhere.
- **Reuses.** A: decision 0232's rule 11 and its function, without the island. B: the take's choice of ships and its reckoning of supply. C: days of supply (decision 0107), the estimate's counting of worlds, its middle and its partings (decision 0176).
- **New.** One kind of thing a plan order waits for. Two parts of a plan order. A second kind of end in an estimate, with its record of a day.

## What it amends

- **Chapter 8, Taking a place:** Prepare, items 2 and 3, and With no forces named, item 1, gain the test of rules 1 to 3; Under "control an island", item 4, its second and fourth parts, are stated once for every take and cited there. The plan order gains rules 5 and 7. By the architect, in the build's pull request.
- **Chapter 9, The estimate:** rule 1 (the end of an intent), rule 4 (how it went), rule 7 (what it needs and has), the rule of what the other plans lost and the rule of the partings; and "Not built" loses the lift and the weight of supply.
- **The spec's "a changed priority is a new allocation from the next day"** is true of what is free. A force a landing has, or that an order earlier in the order of service named, stays with it until that order's plan ends. This is the reading the supply doctrine and decision 0232 already built; question 1 asks the designer whether it is his.
- **Decision 0176:** its standing line, and "What it leaves for later", point here.

## What moves

18. **A's first step is a list, before anything is remade,** as decision 0247's rule 12 has it: every run baseline, pinned hash, recorded game and proof scenario that differs with rules 1 to 5 built. The architect reads each and rules. What is expected, and not measured: a game moves only where two takes of one side that are not under one island want the same transport force or the same land unit while the first's plan has not ended. The scenarios of record with two orders to control an island on one side (the 39 days and its proofs) are the ones to read first.
19. **One statement on file will move.** Scenario 95's property "a plan displaced" is two takes of one place that name one force, the earlier with its landing formed on day 1. Its statement of Nov 19, 2026 (unit 1 lands on day 4 and unit 2 stays at A) was read from a build's run. By rules 1 and 2 the earlier take keeps the force and unit 2 lands. The architect restates it in the build's pull request, before the code.
20. **The doctrine's version rises by one** with A, and the saves, recorded games and the browser's pack that carry it are remade as decision 0230 did, listed in the pull request.
21. **The agent interface's number rises with each step:** with A for the plan order's new wait, with B and C for what `plan_order` and `trial` answer. B and C move no game. A recorded game that holds an answer of either tool, and a kept game that plays a `trial` call again (decision 0178, rule 20), is listed by the build before it is remade. The table reads what a plan waits for and shows a trial's lines as the seat's tool gives them; each build looks at it with the new wait and the new lines.
22. **The staff's time** is measured before and after A with `sim-cli time`.

## The order of the build

Three steps, each one branch and one pull request, each class 3 and read by the architect.

- **Step 1, rule A,** with the scenario and the first part of the hand calculation. It is in `crates/sim-staff/src/assemble.rs`, `take.rs`, `lifts.rs`, `order.rs`, `told.rs` and `lib.rs` (the version); `crates/sim-core/src/command.rs` (the new kind of wait, which is not state and not hashed); and wherever the kinds of wait are read: `crates/sim-trial/src/estimate.rs`, `crates/sim-cli/src/seat_trial.rs`, `crates/sim-agent` (`staffing.rs`, `trial.rs`, and the interface's number) and `table/index.html`.
- **Step 2, rule B.** `order.rs` and `take.rs` in the staff, the plan order's type in `sim-core`, `crates/sim-trial/src/estimate.rs` and the seat's words.
- **Step 3, rule C.** `crates/sim-trial` (`play.rs`, `estimate.rs`) and the seat's words. Nothing in the staff.

Against what else is planned in the same files:

- **Decision 0247** is being built in `crates/sim-staff` and raises the doctrine's version and remakes pins. **Step 1 begins only after 0247 is merged,** from `origin/main` as it leaves it. 0247 leaves a lift as it is (its rule 10: a lift is at cruise already), so no number of this hand calculation moves with it; the version, the pins and `lib.rs` are shared.
- **Decision 0253** is approved and builds after 0247, in `doctrine.rs`, `planner.rs`, `morning.rs`, `fleet.rs`, `handin.rs`, `proposal.rs`, `island.rs`, `beside.rs` and `lib.rs`. It names none of step 1's files but `lib.rs`, and it too raises the version and remakes pins. **Step 1 begins after 0253 is merged.** The two rules do not meet: 0253 deals supply ships among the supplies of one order, and a force readying a landing is no free unit of a supply pool already.
- **The six steps of the doctrine clean-up** keep every hash and every word. **Step 1 goes before them,** as 0253 does and for its reason: it is a build that may move games, and the steps are then shown to move nothing on the base it leaves. If a step has been begun when step 1 is ready, step 1 waits for that one step to merge and no step is begun beside it. Steps 2 and 3 of this record touch `order.rs` and `take.rs` only to read; they are taken one at a time with the clean-up's steps, not beside one.
- **Decision 0248** (an operation in phases) is approved and not built, and its first build is in the staff's waits. It and step 1 are not built beside each other; whichever is second begins from `origin/main` as the first leaves it. Step 1's new kind of wait is added at the end of the list, after any 0248 adds.
- **Stage 5.** Step 1 merges before stage 5's record fixes its build, or waits until the last of stage 5's games; it is not merged between. Steps 2 and 3 change no game, but they change what a seat is shown, and a model's game of stage 5 reads a seat's tools: they are held to the same rule.
- **This record,** a document, may merge before any of them.

## The case and its test

Scenario 145 if the number is free when the build begins (141 is decision 0251's test on file and decision 0247's plan names it too; decisions 0248 and 0253 name 142 to 144), in a folder of its own, `data/scenarios/two-orders-one-force/` (decision 0072), with its test `tests/scenario_145_two_orders_one_force.rs`. It runs on the frozen step 1 figures with scenario 68's ground figures, scenario 95's figures of the trial and scenario 95's file of sides, each of which has its frozen copy. The architect moves "The hand calculation" below into the test's doc comment, word for word, before any code is delegated, with every test empty and marked "statement written, not built"; from then on it is there and nowhere else, and this section keeps one line that names the file. The tests of parts 2 and 3 stay empty and marked until steps 2 and 3.

## The hand calculation

Written by the architect before the code. Everything is asserted exactly. If the code disagrees, the code or the rule is wrong: no number here is changed to make a test pass, and a mismatch comes back to the architect.

**What it was checked on.** The rule is not built, so the case cannot be played. Each part of it that the present engine can show was worked by hand and then played on the engine as it stood on Nov 30, 2026 (main at 3221c5e3), in copies of the case that stand in for the rule: the take of C alone, which is things as they stand; the take of B alone, which is the course; the two together with the second unit not to be used until day 7, so that its take waits as the rule would make it wait, which gives the days of the main case; the two together with the first unit not to be used until day 9, which gives the days of the priorities exchanged; and each of those with base 1 at 150 t, which gives part 3's stock. Each gave the figures written here. What is the rule's own (which take has the force on which morning, the reasons, and the plan order's new wait) could be checked on nothing and rests on the statement. The lift and the supply of part 2 are the figures the staff's reasons print today; the estimate's new fields of parts 2 and 3 rest on the statement.

### Figures

Scenario 68's ground figures, as scenario 95's hand calculation gives them: a unit fires one shot for each 100 firing men, every shot hits and takes 50 men; a side is beaten where the other attacked and it has no man left; a man eats 0.005 t a day; a size 0 port works 20 t an hour for each ship and a man weighs 0.25 t, so 80 men an hour; at balanced the staff wants 2 men for each man of its estimate; a day of preparing gives 100 of loading and of rehearsal. A day is a night pulse of 12 hours, then a morning and an afternoon of 6 hours each (chapter 1). The placeholder troop transport cruises at 10 knots and carries 600 men and 3,000 t. A is at (0,0), B at (4,0), 160 nautical miles and 16 hours from A, and C at (0,6), 240 miles and 24 hours.

### Inputs

Scenario 95's map, figures and ships, with these changes:

- **Bases.** Base 1, Allied, at A, 1,000 t of supply and no fuel. Base 2, Japanese, at B, and base 3, Japanese, at C, each 200 t of supply and no fuel.
- **Task force 1,** Allied, on the transport mission, stopped at base 1: ships 1 and 2, placeholder troop transports.
- **Land units.** Allied unit 1, 600 fighting men at A. Allied unit 2, 600 fighting men at A, which the side may use from day 3 (`available_from = 3`). Japanese unit 10, 200 men at B, and unit 11, 100 men at C, each on defend.
- **The Allied side's opening estimates:** 200 enemy men at B and 100 at C. No believed men and no believed force.
- **The game's commands,** all Allied, all of day 1: intent 2, take the place at (0,6); its forces limit, task force 1, unit 2 and base 1 as the source; leave to prepare given; leave to launch given.
- **The game is 14 days.** It is played to the evening of day 1 with both staffs before any trial is asked. On day 1 the take of C has no unit it may use: unit 2, the only unit named, may be used from day 3. Its plan is made ready on the leave given, and it forms nothing. (It is not the wait for men of decision 0159, which needs a unit chosen.)

**The course:** for the Allied side on the first day played, intent 10, take the place at (4,0); its forces limit, task force 1, unit 1 and base 1 as the source; its priority, rank 1. The side's leaves are given already.

**The trials:** of the Allied side, from the evening of day 1, trial 1, 4 worlds for 12 days, which are days 2 to 13; and a second trial of the same worlds with an empty course, things as they stand.

### The worlds

In every world the enemy has base 2 at B and base 3 at C, each with 200 t of supply and no fuel, land unit 900,001, 100 men on defend at C, and land unit 900,002, 200 men on defend at B, each from the side's estimate. Nothing is of unknown standing, so the four worlds are the same in everything below.

### Part 1: a plan displaced

**Things as they stand,** the take of C alone:

| Day | The Allied staff | What happens |
| --- | --- | --- |
| 2 | No unit it may use, as on day 1: it forms nothing | |
| 3 | Unit 2 may be used. The men wanted are 2 x 100 = 200 and unit 2's 600 are enough. Forms the landing by task force 1 at C with unit 2 | Loading 100; unit 2's rehearsal 100 |
| 4 | The landing is ready. Releases the plan. A load of supply to 600 x 0.005 x 15 = 45 t | Ship 1 loads 45 t |
| 5 | Unit 2 set to attack; load unit 2 | Ship 1 takes 600 men |
| 6 | A route to C and back to A, acting at C, and an unload order | Sails at the start of the day and is at C, 24 hours on, as the day ends |
| 7 | | In the night pulse ship 1 lands 600 men in 7.5 hours and then the 45 t. The fight: 6 shots take all 100 of unit 900,001; its 1 shot takes 50 of unit 2. Base 3 is Allied at the end of the day |
| 8 | Marks the plan complete; the notice "met" | |

The end of intent 2 is met on day 7 in each of the 4 worlds.

**With the course.** On day 2 the takes are served in the order intent 10, at rank 1, then intent 2.

| Day | Intent 10, the take of B | Intent 2, the take of C | What happens |
| --- | --- | --- | --- |
| 2 | Its plan is made ready. The men wanted are 2 x 200 = 400 and unit 1's 600 are enough. Forms the landing by task force 1 at B with unit 1 | Task force 1 is kept for intent 10 (rules 1 and 2), and the force is asked of before the units: it forms nothing. Its reason names task force 1 and intent 10 | Loading 100; unit 1's rehearsal 100 |
| 3 | Ready. Releases the plan. A load of supply to 45 t | Unit 2 may be used. As day 2 | Ship 1 loads 45 t |
| 4 | Unit 1 set to attack; load unit 1 | As day 2 | Ship 1 takes 600 men |
| 5 | A route to B and back to A, acting at B, and an unload order | As day 2 | Sails at the start of the day and arrives 16 hours on, 4 hours into the morning. Ship 1 lands 160 men in the morning's last 2 hours and 440 in the afternoon, and then 10 t. The fight: 6 shots take all 200 of unit 900,002; its 2 shots take 100 of unit 1. Base 2 is Allied at the end of the day |
| 6 | Marks the plan complete; the notice "met" | Task force 1 is kept for no one, and it is not stopped at the source: it forms nothing | The last 35 t are landed in the night pulse. The force steams 120 miles in the two daylight pulses |
| 7 | | As day 6: the force is at sea on this morning | It steams the last 40 miles in the night pulse and lies stopped at A |
| 8 | | Forms the landing by task force 1 at C with unit 2 | Loading 100; unit 2's rehearsal 100 |
| 9 | | Ready. Releases the plan. A load of supply to 45 t | Ship 1 loads 45 t |
| 10 | | Unit 2 set to attack; load unit 2 | Ship 1 takes 600 men |
| 11 | | A route to C and back to A, acting at C, and an unload order | Sails, and is at C as the day ends |
| 12 | | | Ship 1 lands 600 men and the 45 t in the night pulse. The fight as above. Base 3 is Allied at the end of the day |
| 13 | | Marks the plan complete; the notice "met" | |

Task force 1 is ordered to prepare a landing twice in the 12 days and no more: at B on day 2 and at C on day 8. Unit 2 is given no order before day 10. No man of unit 2 is carried to B and none of unit 1 to C.

**The estimate of intent 10,** with the trial of things as they stand given:

- **How it went.** 4 worlds played. Met and kept in 4: the earliest day 5, the middle day 5, the latest day 5. Lost again in none; not met in none; none could not be played.
- **What it cost the side,** lowest, middle, highest: men lost to the enemy 150, 150, 150 (100 at B and 50 at C in every world); every other cost 0, 0, 0. **What the trial's enemy lost:** men 300, 300, 300; every other 0, 0, 0. Each world's own figures: met on day 5, not lost again, 150 and 300.
- **What it needs and has,** from world 1's plan order at the end of day 2: men wanted 400, to hand 600; it waits for nothing; the day expected ashore is day 5. The same in all four worlds.
- **What was assumed,** each in 4 worlds: base 2 and base 3, each with 200 t of supply and 0 t of fuel; 200 men at B and 100 men at C, from the side's estimates; the enemy given no belief; the enemy given no intent. No leave was given by the course that the side had not given. No parting.
- **What its other plans lost.** Intent 2, take the place at (0,6): met and kept in 4 worlds with the course, the middle day 12; in 4 without, the middle day 7. It is named as displaced: met later, day 12 against day 7.

**Properties of part 1.**

- **Not met inside the horizon.** The same two trials for 8 days, days 2 to 9. With the course the take of C has loaded its supply on day 9 and has not sailed. The estimate of intent 10: met and kept in 4 on day 5; the side's men lost to the enemy 100, 100, 100 and the enemy's 200, 200, 200. Intent 2: met and kept in no world with the course and in 4 without, the middle day 7. It is named as displaced: in fewer worlds, none against 4.
- **The priorities exchanged.** The course without its rank: intent 10 and intent 2 have none, and are served in the order of their numbers, intent 2 first. For 12 days. Task force 1 is named by intent 2, which is earlier and whose plan has not ended (rule 2): on day 2 intent 10 forms nothing, its reason names task force 1 and intent 2, and its plan order at the end of day 2 waits for task force 1, which intent 2 has, not met and with no day, and gives no day expected ashore. Intent 2 goes as in things as they stand, and C is taken on day 7. On day 8 its plan is marked complete; the force, which sailed from C in the morning pulse of day 7 and steams the last 120 miles in the night pulse of day 8, is at sea that morning. On day 9 intent 10 forms its landing; it is ready, released and loads 45 t on day 10; unit 1 is loaded on day 11; it sails and lands on day 12, and base 2 is Allied at the end of day 12. The estimate of intent 10: met and kept in 4, on day 12, 12 and 12; costs as the main case. Intent 2: met and kept in 4 with the course and 4 without, the middle day 7 in each. It is not named as displaced.
- **The same with the ranks said.** With intent 2 given rank 1 in the game's commands of day 1 and the course's rank 2, the estimate is that of the priorities exchanged. With intent 2 given rank 2 and the course's rank 1, it is the main case's.
- **A landing keeps what it has.** With unit 2 to be used from day 1, the take of C forms its landing on day 1 in the live game. The course at rank 1, tried from the evening of day 1 for 12 days, does not take the force (rule 1): the take of C sails on day 4 and takes C on day 5; the force is back and stopped at A during day 6; intent 10 forms its landing on day 7 and takes B on day 10. Intent 2 is met and kept in 4 worlds on day 5 with the course and without, and is not named as displaced.
- **No contest.** In no world of any trial above is task force 1 ordered to prepare a landing for one place while a landing for another is in force under a take whose plan has not ended, and in none are both units aboard it.
- **The same twice,** and the live game untouched: its hash before and after the trials and the estimates is the same.

### Part 2: the lift and the supply

The main case. World 1's plan order of intent 10 at the end of day 2, which the estimate carries:

- **The lift:** task force 1; 600 fighting men; they take 600 berths in 1 ship; the force has 1,200 berths in 2 ships that carry men.
- **The supply:** the daily charge is 600 x 0.005 = 3 t; for 15 days; the weight wanted is 45 t; 0 t is aboard; base 1 holds 1,000 - 6 - 6 = 988 t above its reserve, the men at A having eaten 6 t on each of days 1 and 2; the room of the two ships is 6,000 t; the staff reckons to load to 45 t.

**Properties of part 2.**

- **Short of supply.** With base 1 holding 40 t at the start, it holds 40 - 6 - 6 = 28 t at the end of day 2. The plan order's supply: wanted 45 t, the source holds 28 t above its reserve, and the staff reckons to load to 28 t; the seat's words put it under what it needs and lacks, short by 17 t. Only the plan order of the end of day 2 is read. (On day 3 the men at A eat 6 t before the load, ship 1 takes 22 t, and from day 4 the men at A go unfed in this copy: none of it is this property's.)
- **Not given where no landing is formed.** In the priorities exchanged, intent 10's plan order at the end of day 2 gives no lift and no supply.
- **The plan order outside a trial.** In the live game, `plan_order` of intent 2 on the evening of day 3, played on with both staffs, gives the lift (task force 1, 600 men in 600 berths in 1 ship of 2) and the supply (3 t a day for 15 days, 45 t).

### Part 3: an end that is kept

The main case with two changes: base 1 holds 150 t at the start; and the game's commands of day 1 gain intent 3, keep base 1 supplied at a floor of 10 days, with no forces limit, so the staff gives no order for it. The landings go on the days of part 1. The two trials are for 8 days, days 2 to 9.

Base 1's stock and the planned use at A, at the end of each day. The men ashore at A are fed in the night pulse, and a load is taken after it.

| Day | With the course: stock, use, days | Without: stock, use, days |
| --- | --- | --- |
| 1 (the live game) | 150 - 6 = 144 | 144 |
| 2 | 138 t, 6 t, 23 | 138 t, 6 t, 23 |
| 3 | 138 - 6 - 45 = 87 t, 6 t, 14.5 | 132 t, 6 t, 22 |
| 4 | 81 t; unit 1 is aboard: 3 t, 27 | 132 - 6 - 45 = 81 t, 6 t, 13.5 |
| 5 | 78 t, 3 t, 26 | 75 t; unit 2 is aboard: 3 t, 25 |
| 6 | 75 t, 3 t, 25 | 72 t, 3 t and 3 t for unit 2, whose force's route ends at A: 12 |
| 7 | 72 t, 3 t, 24 | 69 t, 3 t, 23 |
| 8 | 69 t, 3 t, 23 | 66 t, 3 t, 22 |
| 9 | 69 - 3 - 45 = 21 t, 3 t, 7 | 63 t, 3 t, 21 |

Day 6 without the course is 12 days and not 24 because the men of unit 2, aboard a force whose route ends at A, are counted as due at A (chapter 8, Days of supply: a force whose route ends in the hex). It is above the floor either way and nothing here rests on it; see "Seen on the way".

- **The estimate of intent 3 with the course.** How it stood: 4 worlds played; kept on every day in none; the days not kept 1, 1, 1; the first day not kept day 9, 9 and 9. Each world: 1 day, the first day 9.
- **The estimate of intent 3 in things as they stand.** Kept on every day in 4; the days not kept 0, 0, 0; no first day.
- **The estimate of intent 10,** what its other plans lost, two lines. Intent 2: as the 8 days of part 1, displaced, in fewer worlds. Intent 3, keep base 1 supplied: kept on every day in no world with the course and in 4 without; the middle of the days not kept 1 against 0. It is named as displaced: kept in fewer worlds.

**Properties of part 3.**

- **No planned use is kept; no base is not.** Inside the crate, on records made by the test: a day with no figure because nothing is planned to be used is kept; a day on which the side holds no base in the hex is not.
- **A dip that recovers.** Inside the crate: an end kept on days 2 to 4, not on days 5 and 6 and again from day 7 has 2 days not kept and a first day of 5, and is not among the worlds kept on every day.
- **Displaced by days alone.** Inside the crate: another intent kept on every day in world 1 alone of 4, with the course and without, whose days not kept are 0, 3, 3 and 4 with the course (the middle, at place 2, is 3) and 0, 1, 1 and 2 without (the middle 1), is named as displaced by its days; with 0, 1, 1 and 2 in both it is not named.
- **A plan that is a draft is read.** Part 3's intent 3 has no forces limit and its plan is a draft throughout; it is read all the same (rule 12).
- **An intent of another kind** still has no end an estimate can read: the estimate of a "deny an area" gives the costs and says so.
- **`sim-trial` reads a world only where it did,** and its source test passes with the allowances it has.

## Seen on the way

Not part of this plan, and not mended by it. Each is in `docs/open-work.md`.

- **Men aboard a lift are counted as due at the base the force comes home to.** The planned use of a hex counts the men aboard a force with an unload order "whose route ends there". The staff routes a lift to the place and back to its source, so on the day the lift lies at the place its men are counted as due at the source, and the source's days of supply read low for that day (part 3, day 6). A keep supplied of the source could plan a run on it. The architect classes the mend when it is taken up; it changes what days of supply reads and is not housekeeping.
- **The day expected ashore is a day early where the passage ends as a day ends.** The take of C sails at the start of day 6, is at C 24 hours on as the day ends, and lands in the night pulse of day 7; its plan order gives day 6. The take of B, 16 hours, is given day 5 and lands on day 5. Nothing here asserts the day expected ashore of the take of C.
- **A take loads from a source below the floor of an order that keeps that source supplied.** Part 3 is that case: the load of day 9 takes base 1 from 23 days to 7 against a floor of 10. The spec has stock at a base "committed by weight and by day as forces are". With rule C the estimate shows it, for a keep supplied of the commander's own. Whether the staff should refuse or cut the load is not planned here.

## What it leaves out

- **A higher order taking a force from a landing being readied** (What was weighed; question 1).
- **A take that fails and keeps its force.** A landing keeps its force until its take's plan ends, so a take that is stopped ashore and never met keeps a force it has no men to send. The commander frees it by withdrawing the order or cancelling its plan. A case with men believed at the first place, in which the second take is met in fewer worlds, would show it and is not worked here: its fights run on for the length of the horizon and turn on a draw.
- **What rule 6 leaves as it is:** the staff's own choice against another tree, the supply pool and a hold's lifts against a force only named, and the tie of rank by date.
- **Two takes that each keep what the other needs.** A landing keeps its units (rule 1), and an earlier take keeps what it named from it (rule 2). Where an earlier take names a unit a later take's landing has, and also names one that landing's later lift needs, neither goes on until he changes a limit, and each morning's reasons name the other take. It is his to undo; the staff does not.
- **Waters denied.** A deny is met on a day that ends with no contact held in its waters, and its measure works that in the agent interface from the side's events (`sim_agent::deny_measure`). `sim-trial` may not read the agent interface, and a second working from the contacts in a view would be a second formula that can part from the first: a contact carried into a world of a trial has no report in that world's events. It waits for the day's test to be one function that both read, which is a change of its own to `sim-core`'s view.
- **A hold starved by a course.** A hold is read as a place, so a course that takes the stock its staff-formed supply needed is not named under it.
- **The lift and the supply before a landing is formed.** A take that waits shows neither (question 3).
- **The lift and supply of a later lift and a second lift,** and cover as a figure.
- **"Neutralise a base" and "destroy a force" as ends kept.** A neutralise is met on a day no base of the side is raided, and a trial builds no land air group at an enemy base (decision 0174), so it would read as kept on every day in every world. A destroy is a deny whose centre moves, and waits with it.
- **Why a day was not kept:** the estimate gives the days and not the cause. The staff's reasons in the world give it.

## Questions for the designer

Class 3: the plan waited for his word on each. The architect's recommendation is given with each, and his answers follow.

1. **Does a landing that is being readied keep its transports when you give a new order a higher rank?** The architect recommends yes: what a landing has it keeps until its order is met, cancelled or withdrawn, and a rank decides between orders that have not yet begun to load. It is how supply runs and the places of one island already work. The spec's words read the other way ("a changed priority is a new allocation from the next day"), so this is asked as a reading of the contract and not as a mend. If you want the higher order to take the ships, the rule is rewritten and the hand calculation with it.
2. **Of two orders that name the same force, does the higher have it until it is done, even while that order waits?** The architect recommends yes. It is what makes your order of priority hold from the day you give it. Its cost: a higher order that is stuck (waiting for men, for a leave, or stopped ashore) holds the ships it named, and the lower order's reason says so each morning until you change a rank, a limit or the order. A higher order that names no force may have the staff choose one a lower order named, so long as no landing has it. With it: **are you to be stopped when an order of yours goes without its force?** The plan hands in no notice, since the order can still be met later, and the table's turns stop on a notice. The architect recommends no stop for now: the estimate shows it before you give the order, and the morning's reason after. If you want to be stopped, it is a new kind of notice with its own small plan.
3. **Should the paper for a landing say what is to sail: the ships and berths, and the tons of supply against what the base can give?** The architect recommends yes (rule B), in the plan order and in every estimate, from the morning the landing is formed. An order that is still waiting for its force shows neither; showing them earlier is left out.
4. **Should an estimate say, of an order to keep a base supplied, on how many days it held and on how many it did not, and name it under what the other plans lost when a course costs it days?** The architect recommends yes (rule C), for that kind and no other yet. Waters denied wait for a change of their own.

## Answered by the designer on Nov 30, 2026

His answers as the manager relayed them to the architect that day, each the recommendation:

1. **"Does a landing that is being readied keep its transports when you give a new order a higher rank?"** Yes, as a reading of the contract. Rule 1 stands, and the spec's "a changed priority is a new allocation from the next day" is read as "What it amends" says: of what is free.
2. **"Of two orders that name the same force, does the higher have it until it is done, even while that order waits?"** Yes. Rule 2 stands. **"Are you to be stopped when an order of yours goes without its force?"** No. Rule 4 stands: no notice, and no new kind of notice is planned.
3. **"Should the paper for a landing say what is to sail?"** Yes: the ships, the berths and the tons against what the source can give, from the morning the landing is formed. Rule B stands.
4. **"Should an estimate say, of an order to keep a base supplied, on how many days it held and on how many it did not, and name it under what the other plans lost?"** Yes. Rule C stands, for that kind alone.

So rules 1 to 17 stand as written, in three steps, in the order of "The order of the build". The hand calculation stays in this record until step A is briefed; the first commit of that build moves it, word for word, into the test's doc comment.

## Amended on review, Nov 30, 2026

The plan was read by a reviewer who had not seen it written, against the records, the rulebook and the code, with the case played on the engine as it stands in seven copies: the inputs as stated at rank 1 and with no rank, the three stand-ins of "What it was checked on", base 1 at 150 t with intent 3, and base 1 at 40 t. The reviewer reproduced every day of the two tables of part 1, the estimate of intent 10 (met in 4 worlds on day 5, 150 and 300 men, the plan order, the four worlds alike, displaced on day 12 against day 7), the three properties that can be played (8 days, the priorities exchanged, a landing keeps what it has), part 2's 988 t, 6,000 t and berths, every cell of part 3's table, and the men counted as due at A; and found that the plan order and its kinds of wait are not state and not hashed. What is below is the architect's, and the text above is as amended.

**Taken.**

1. **Rule 1 goes before rule 2, and a take's own landing is never kept from it.** As first written the two rules could each keep from a take what its own landing had. The lock that remains, two takes each keeping what the other needs, is named in "What it leaves out".
2. **Rule 2 keeps what he named from the takes after it, not from every take.** As first written a lower order's naming barred a higher order that left the choice to the staff, which carried decision 0232's rule for the nodes of one island across separate orders and against the contract. Question 2 now says it.
3. **The take of C does not wait for its men on day 1.** With its only unit not yet to be used, the staff chooses no unit and the wait of decision 0159 does not arise; its plan is made ready. The inputs and the rows of days 1 to 5 are restated. No day moved.
4. **The contest of "Why" is restated from the reviewer's run on the case's own inputs.** The first draft gave the days of the architect's first run, which had the second unit usable from day 1, and said both units and 90 t were aboard: only one unit went aboard, and 45 t.
5. **"Displaced by days alone" could not hold.** With two worlds of four kept on every day the middle of the days not kept is 0. The property is restated with figures whose middles are 3 and 1.
6. **Waters denied are left out.** The first draft read a deny by "the test of the deny's own measure". That measure is worked in the agent interface from events, `sim-trial` cannot read it, and a second working could part from it. Rule C is now of a keep supplied alone; question 4 and the summary say so.
7. **"The weight the lift will have aboard" is the weight the staff reckons to load to.** In the 40 t copy the staff orders a load to 28 t and the ship takes 22 t, the night's feeding coming first. The berths test of rule 8 could never fire and is gone.
8. **The files of step 1,** and that the agent interface's number rises with step 1 too.
9. **Scenario 95's statement will move,** not may (item 19).
10. **Which keep supplied is read, and in what state of its plan** (rule 12); a base lawfully waited for; a hold starved by a course, left out.
11. **Rule 3's account of what the staff's own choice tests today,** the source base in rule 6, the tie by date, the supply pool and a hold's lifts against a force only named, the scenario numbers, and the halves added to questions 2 and 3.

**Not taken.**

- **Closing rule 6 now,** by having the staff's own choice read "plan not ended" for a take. It would move every game on file in which a take has been met and a later one assembles, which nobody has measured, for a case this plan does not need. It stays open and is written in `docs/open-work.md`, not in `docs/rules/differences.md`, which is for where a record and the code differ.
- **The lift shown before a landing is formed.** The staff holds a lift for a take that waits for men, and not for one that waits for a force. It is in question 3 as left out.

**Not settled by the review, and said:** nothing of rules A, B or C could be played, since none is built. Which take has the force on which morning, the new wait, the new parts of the plan order and the estimate's reading of an end kept rest on the statement. The day expected ashore a day early (Seen on the way) was not checked by the reviewer; it is the architect's reading of two runs.
