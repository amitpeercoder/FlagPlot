# 0253: The supplies of one order share its ships

Status: a plan by the architect, written on Nov 30, 2026, for the third of the three costs of the supply staff's way of working (decision 0161, "The reading of three seeds", and the designer's answer of Nov 24, 2026; `docs/open-work.md`, Next). Class 3 (decision 0233): it changes a rule of the staff and moves the games of two closed proofs. Read by an independent review on Nov 30, 2026 and amended on it (the last section). Its three questions were answered by the designer on Nov 30, 2026, each as recommended ("Answered by the designer", below). Nothing is built.

Summary: Under one order to control an island the staff forms a supply for each place and each base beside one, and they draw on one pool of ships. Today a force goes whole to the first of them that needs a run, so one base's load takes the only force while the men one hex away have none. On a morning when two or more of an order's supplies need a run, the staff will deal the free ships among them one at a time, to the one with the least of its load covered, and divide a force to do it. A rank the commander sets on one of them is read first: it takes the ships its load asks and no more. A force he named by its number is not divided. No rule of the engine changes.

Standing: Approved by the designer on Nov 30, 2026, with his three answers (this is the rule; by rank; a force he named stays whole); class 3; nothing built; the build begins after decision 0247 is merged

## Why

Decision 0161's reading of three seeds named three things that cost the Japanese side days of supply on the 39 days, each the rule as written. This is the third: **a force goes whole to one base.** In seed 54 a load of 15 days for base 6 took the only force there was while the men at Lunga had none, and about 980 men went unfed from day 17 to day 23. Decision 0231, amended 2, had said the same of the order of service when it was written: the two supplies draw on one pool, the earlier number is served first, and "a commander cannot today rank one place of an island above the land beside it".

Three facts from the code and the data, each checked by the architect on main at aecf9605:

- **A ship in a force brings its whole force** (rulebook, chapter 8, "The doctrine: keep a base supplied", A new run, Its ships; `planner.rs`, `free_units_with`). A run's ships are whole units, taken until their room covers the load, and its load is filled into them in ship order, so the ships after those the load fills sail empty.
- **The force of the measured case cannot carry even one base's load.** The Japanese run of 18 August is five placeholder fast transports of 30 t each, 150 t. Base 6's men eat about 8.2 t a day; a load of the floor's 5 days and the interval's 15 is about 164 t. So no rule that only left behind the ships a load does not fill would have left one for Lunga. The ships have to be shared.
- **A rank on a place is read today, and does the same harm the other way.** The commander's `set_limit` of a priority on an intent the staff formed is taken by intake, and the supply doctrine reads a rank on the supply itself or on the hold above it before the island's (decision 0222, rule 6; `morning.rs`, `priority_order`). The table does not offer it: THE ORDERS ranks his own orders only. Played on the case below with the staff's hold ranked 1, the ranked place takes the whole force for a load that three of its four ships carry, and the base beside it is unfed.

**The case as the engine plays it today** (the case of "The hand calculation" below, played by the architect on main at aecf9605): the supply of the dump D, intent 3, takes the force of four ships whole for a load of 90 t that three of them carry, and commits all four from day 2 to day 5. The supply of the place P, intent 5, says it cannot be met on each of days 2 to 5. P's 800 men are unfed on the nights of days 5, 6 and 7 and lose 40, 38 and 36: 114 men, with 1,000 t at the source and a ship that sailed empty.

A staff officer with four ships and two garrisons a hex apart sends some to each. This makes the staff do that.

## What was weighed and not chosen

- **A run takes ships, not forces:** of a force, only the ships its load fills, on every run. It is the wider rule and may be right. It does not reach the measured case (the load fills every ship), it changes every game in which a force is roomier than a load (the Allied convoy of the 39 days is 21 ships of 3,000 t), it leaves the question of the escorts open for every run, and by night more ships land more (decision 0162), so "the ships its load fills" is not one number. Left out, and named in open work as the next thing to weigh once the other two costs are mended.
- **Named places served first.** Decision 0231's first rule 5, withdrawn on review and declined a second time with the figure in sight: a second order of service beside the contract's. Not reopened. A share prefers no kind of place.
- **One run for the island, landing at each base in turn.** A run has one destination and one unload order; a run with stops is a new kind of run for one case.
- **A share in proportion, worked as a fraction of ships.** Ships are whole. Dealing them one at a time to the supply least covered gives the share that makes the least-covered part as large as it can be, and is two lines to state and to check by hand.
- **Keeping ships back for a supply that will need a run later.** The staff keeps no free ship idle for an intent that will need one later (decision 0107, ruling 13). That stands. This rule shares only among supplies that need a run the same morning, which is what the three seeds showed: the garrison's need is standing and the landed men's begins as they land.
- **Sharing the source's tons.** The measured cost is ships; Rabaul's stock never bound. Tons are taken in the order of service as before.
- **A force the commander named, divided all the same.** The engine checks an order to a force against every forces limit on its chain that binds ships, and a part detached from a force he named by number is outside his limit. Making it inside is a change to what a limit means in `sim-core`. Not made here (rule 8, and question 3).

## The rule as planned

All of it is the supply doctrine's (`crates/sim-staff`). "Served alone" means served by the doctrine as it stands today, with the free units of that morning.

1. **The supplies that share.** The dealing is made once for a root on a morning, at the turn of the first of its supplies, in the order of service, that weighs a new run. At that turn the staff weighs that supply and each later "keep supplied" in force that it formed under the same root (one order of the commander's; as the game is built, the supply under each hold of an island and the supply of each base beside a place) and that reads the same source, each **as if it were the next served**: with the free units it would have at that turn (its own: a ship protected for another intent, or held, is not among them), with what the intents served earlier that morning have committed, and with the source's tons as they stand at that turn. Those that would be given a new run share. **A supply of another root ends the set:** a later supply of this root does not share if a "keep supplied" of another root that reads any of the same ships lies between it and the first in the order of service; it is served at its own turn, as today, so no intent of another order is passed over. With fewer than two in the set, nothing in this record applies to that root that morning: every run is formed as today, a force going whole.
2. **What each asks.** Its load as that weighing's sum gives it, before the cut to the ships' room: the floor's stock on the day it arrives less the reading of that day, not below 0, plus the planned use of the interval's days, cut to the source's tons as today. It is fixed there and is not worked again with the ships dealt.
3. **The ships are dealt.** The ships of that morning's free units that can carry supply (room to take more, or supply aboard), in ship number order, one at a time:
   - to the supply of the best rank (rank 1 first), read up the tree, that is not yet covered; a supply with no rank on it or above it comes after every ranked one;
   - among supplies of equal rank, to the one with the smallest part of what it asks covered, the parts compared by multiplying across and never by a quotient; where the parts are equal, to the earlier in the order of service.

   A supply is covered when the supply aboard the ships dealt to it and the room they have to take more are at least what it asks. A ship is dealt only to a supply whose own free units hold it. A unit with a ship short of the fuel for a supply's round trip is not dealt to that supply, whole, as such a unit is set aside today; its ships go to the next supply the rule gives that can use them, or to none. When every sharing supply is covered the ships left are not taken, and stay free. The ships dealt to a later supply are held for it until its turn that morning, as the ships of a run added earlier the same morning are held.
4. **A ship of a force that can carry nothing** (no room and nothing aboard) goes with the part of its force that has the most ships, the earlier in the order of service where two are equal. Where no ship of its force is dealt, it stays.
5. **Each run is then the doctrine's run as it is,** handed in at its own supply's turn (its plan is approved at that turn), with the ships dealt to it as its ships: its load cut to their room, its days, its route, its fuel, the night's speed and limit (decision 0145; the ships are still chosen before the night is reckoned, decision 0162), its commitment, its `cannot_meet` where the reading it checks is still below the floor, and the words of displaced demand, which name the other run of that morning as they name any commitment.
6. **A force is divided by detaching.** Where the ships of one force are dealt to more than one supply, or some are dealt and some are left, the staff gives the force one order to detach for each part that leaves it (`DetachShips`, an order the engine has and no doctrine gave until now). Where every ship of the force is dealt, the part of the supply earliest in the order of service keeps the force and the others are detached, in the order of service. Where ships are left undealt, they keep the force and every part is detached. The order to detach a part serves the intent of the supply the part goes to, and is handed in before any other order to the force it leaves, so that the load of the part that stays is given to the ships that stay. The orders of a part's run go to its new force. The engine takes in every forming order of a morning first and then the other orders by the force they are for, so a detached force's number is the view's next task force number, plus the forces formed in port that morning, plus its place among that morning's detachings in the order the engine takes them in (by the force left, then as handed in); the proposal counts the same way. Ships dealt to one supply from more than one force, or from port, are formed and joined into one force as today.
7. **The limit follows the ships.** On the morning a part is detached, before the runs are added, the staff names the detached ships, by ship, in the forces limit of every hold and every supply beside a place that it formed under that root, so that the new force is inside the limit its orders are checked against (a force is inside a limit that names every ship of it). The island's pool, set each morning it differs, is from then what it is today (the forces it named, a force found stopped at the source with nothing aboard, each while it has a ship afloat) and the ships so named, each while afloat. Where the island's doctrine, which is asked after the supply's, sets a limit on the same morning, it sets it with the ships named that morning: the last limit handed in on a morning never drops a ship named. No limit of the commander's is touched.
8. **A force the commander named goes whole.** A free force that a forces limit of the commander's on the chain of any sharing supply names by its number is not divided: it is dealt as one, at the place of its lowest-numbered ship, its ships' room together. He divides it by naming its ships and not the force, or by leaving the ships to the staff.
9. **Everything else is the contract's order, unchanged.** The supplies are served in priority order. Supplies under different roots, and the commander's own, do not share: at equal rank the lower number has the force (`docs/step3-spec.md`, the command contract). A run under way keeps its ships until it is back. No ship is kept idle for a later need. The source's tons are taken in the order of service.
10. **What the staff says.** The reason of each run so formed says that the ships free at the source were shared, names each other supply with what it asked and the ships it was given, and says what would change it: a rank on this supply or on its hold, more ships at the source, or fewer supplies in need. Where rule 8 kept a force whole, the reason of the supply left without a ship names the force, the limit and the intent it is set on, and says it would change with the ships named and not the force. The reason's list of limits (decision 0222, rule 5) names the priority and the forces limits it speaks of. **A proposal deals as the day does** (`proposal.rs`), so that what the table shows of a plan is what is played.

## What it amends

- **Decision 0231, amended 2, and its rule 5 in the rulebook** ("Controlling an island", Men beside a place, item 5: "The order of service is the contract's ... No second order of service puts a named place first"). That ruling called the order by number under one island the command contract's tie-break and declined a rule written after a figure was seen. This rule is also written after a figure was seen, seed 54's, and it does change who has a ship under one island. It differs in two things: it prefers no kind of place, and it was listed as owed by the designer's answer of Nov 24, 2026. Whether that is enough is his (question 1).
- **Decision 0107, rulings 10, 11, 13 and 15, as the rulebook states them:** "A free ship goes to the first intent, in this order, that needs a run that day" ("The doctrine: keep a base supplied", Each day, for each intent), and "Under one root a unit or a force serves the first intent, in this order, that takes it that morning" ("Controlling an island", The tree each morning). Both gain the exception of rule 1; for intents of different roots and for everything but a supply's ships they stand.
- **"A ship in a force brings its whole force"** (A new run, Its ships), which gains the exception of rule 6.
- **`docs/rules/08-the-staff/command-state.md`, "Order among intents",** which gains a pointer.

When this is built, its text moves to chapter 8 of the rulebook: "The doctrine: keep a base supplied" (Each day, for each intent; A new run; A proposal), and "Controlling an island" (The tree each morning; Men beside a place, item 5, rewritten; The source kept, and its pool). The glossary's "Free ship" and "Displaced demand" are checked and "Share of the ships" is added.

## What a side learns by it

Nothing new. The staff reads its own ships, forces, bases, intents and limits. A side sees its own orders, commands and reasons whole, and `ShipsDetached` for its own force as it does today (`side_events.rs`). The enemy sees none of it. Two games that differ only in what the side cannot see give the same orders.

## Rule card

| | |
| --- | --- |
| Reads | The side's command state: the intents in force with their makers, parents and ranks read up the tree; the forces limits on each chain, whose each is and whether it names a force by number; plans, runs, commitments and holds. The side's view: its ships (class, room, supply and fuel aboard, where they lie), its forces (ships, stopped where, readying a landing or not), its bases' supply and reserves, the engine's routes, the next task force number. The supply doctrine's own projection for each supply |
| Writes | By the staff's commands only: `set_limit` of a forces limit on a hold or a supply the staff formed (the detached ships named), `add_run`, `commit_ships`, as today. By its orders: `DetachShips`, and the forming, join, load, speed, route and unload orders as today |
| Reuses | The supply doctrine whole for each run; the priority read up the tree (decision 0222, rule 6); detaching and joining as the engine has them; a force inside a limit by its ships (`force_in_forces_limit`); the island's pool (decisions 0152 and 0163) |
| New | The dealing of rule 3. One use of an order no doctrine gave before. Ships named in the pool's limit |
| Draws | None |
| Events | No new kind. `ShipsDetached`, with the reason "ordered", is recorded by the engine as for a commander's order |
| Versions | The doctrine's label rises by one from where it stands when this is built. The rules label, the state's layout, the saved game's version and the agent interface are expected to stand. If the build finds the engine must change, it stops and comes back |

Why not one limit on the quantity already there: the cut to the ships' room stays the only limit on a load. The dealing decides which ships a run has, where today the order of service alone decides it.

**Determinism.** No floating point: the parts are compared by a product of fixed-point numbers, widened or by `mul_div`, never divided. Ships, supplies and forces are walked in number order from `BTreeMap`s. No draw. No field of the state: limits, runs and commitments are state already.

## What moves

11. **The doctrine's label,** wherever a file carries it: the five saved games under `crates/sim-cli/tests/recorded_games/` (`eastern_solomons_haiku`, `eastern_solomons_sonnet`, `full_slice_five_days_sonnet`, `keep_two_bases_fed_sonnet`, `second_proof_week_sonnet`), that folder's `README.md`, the browser's pack (decision 0229), `docs/commands.md`, the rulebook's pages that state it (the reviewer names `saved.md`, `tools.md`, `take.md` and `island.md`), and any test that states it.
12. **Games that play differently.** Only a game in which two supplies under one island need a run on one morning from one pool. Expected, and to be shown, not assumed:
    - the 39 days wherever the Japanese side states "control an island": `stage-3-proof/07a_slice.toml` and `07b_slice.toml`, the table's copies (`table-hunger`, `table-boats`, `table-rear-bases`, and `five-days` and `second-proof` where a side states an island), and the full size on the table when it is put back;
    - scenario 130's digest rows for those files (its statement 24), each remade on the architect's word as decision 0231's was;
    - any pin in `tests/golden/pinned_hashes.txt` and any file under `crates/sim-cli/tests/run_baseline/` of such a game.
13. **Games expected not to move but for the label:** scenario 135 (on its day 2 only the dump's supply needs a run), scenarios 76, 77, 86, 90 and 94, scenarios 136, 137 and 137b, `stage-4-proof/case_w3` and the wide map's 39 days (each has an island; each is on this list until item 14 shows otherwise), the two battles for play and Midway, the ladder's rungs, and every game with no island. `stage-3-proof/07c_slice.toml`, where the Japanese side has no order, moves only if the Allied side's two islands ever share, which they do not: they are two roots.
14. **The build's first step is a list, before anything is remade** (as decision 0247, rule 12): every baseline, pin, digest row, recorded game and proof file that differs, each with `scripts/compare-scenarios.sh`'s result. The architect reads each and says which are remade. A game on the list of item 13 that moves is a finding and stops the build.
15. **The closed proofs are not judged again.** Stage 3's proof (decisions 0153 and 0159) and stage 4's (decision 0161) were run and ruled on; their reports and the designer's rulings stand as written. After the build, **conditions 3 and 13 of stage 4's proof are read again and reported,** by the same scripts (`scripts/stage-4-proof/run.sh`, `scripts/unfed/`) on the same arrangement and the same 1,000 seeds, each side by itself, set beside the proof's figures (the Japanese side: 0.0692 and 0.1161 against a mark of 0.05) and beside the same reading made on main at the commit this build branches from, so that what this rule did is not mixed with what decision 0247 did. The men lost unfed where no base of the side stood are reported beside them as before. The report goes under `docs/validation/` and is read by the architect. No mark moves, nothing is tuned to the reading, and there is no second judgement.
16. **What the reading may show is not known.** The rule shares a shortage; it does not end one. Six transports before day 23 are still six. Condition 3 (the men landed) is expected to fall, since the landed men are no longer left with no ship on a morning both need one; condition 13 (the garrison) may rise, since the garrison's run has fewer ships. Said now so that neither is a discovery.
17. **The staff's time** is measured before and after with `sim-cli time`: each sharing supply is weighed once more on a morning of sharing.

## How it is ordered against other work

- **Decision 0247** (the staff cruises unless it chases) is being built in `crates/sim-staff` and raises the doctrine's label and remakes the same pins and recorded games. **This build begins only after 0247 is merged,** from `origin/main` as it leaves it. 0247 is in the carrier, the stand, the station and the way, and by the reviewer's reading of its branches in `air.rs`, `cover.rs` and `lib.rs` too; this is in `doctrine.rs`, `planner.rs`, `morning.rs`, `fleet.rs`, `handin.rs`, `proposal.rs`, `island.rs`, `beside.rs` and `lib.rs`. 0247 leaves a supply run as it is (its rule 3), so the two rules do not meet; `lib.rs`, the label and the pins do. This record, a document, may merge before.
- **The six steps of the doctrine clean-up** (`docs/validation/staff-doctrine-survey.md`) keep every hash and every recorded word, and step 1 (the priority key in `morning.rs`, the two `hex_of` and the withdrawals in `island.rs` and `beside.rs`) and step 6 (the look-ups, in most files of the crate, `proposal.rs` among them) are in this build's files. **This build goes before the six steps:** it is the one that moves games, and the steps are then shown to move nothing on the base it leaves. If the manager has begun a step when this is approved, this build waits for that one step to merge and no step is begun beside it; steps 2 to 5 are in other files but are still taken one at a time with it, not beside it.
- **Stage 5.** Men lost unfed are a line of the scale of the 39 days (decision 0251). This build merges before stage 5's record fixes its build, or waits until the last of stage 5's games; it is not merged between.
- **Costs (i) and (ii)** of the three seeds each get a record and a hand calculation of their own after this, and conditions 3 and 13 are read again after each.

## The case and its test

Scenario 144 if the number is free when the build begins, in a folder of its own, `data/scenarios/the-ships-shared/` (decision 0072), on scenario 135's map, with its test `tests/scenario_144_the_ships_shared.rs`. It runs on the frozen step 1 figures with scenario 76's ground figures, as scenario 135 does. The architect moves "The hand calculation" below into the test's doc comment, word for word, before any code is delegated, with every test empty and marked "statement written, not built"; from then on it is there and nowhere else, and this section keeps one line that names the file.

## The hand calculation

Written by the architect before the code. Everything is asserted exactly. If the code disagrees, the code or the rule is wrong: no number here is changed to make a test pass, and a mismatch comes back to the architect.

**What it was checked on.** The supply doctrine's part of every figure below (each load asked, each run's tons, days, hours and commitment, and every stock) was worked by hand and then played on the engine as it stood on Nov 30, 2026 (main at aecf9605), in copies of the case that stand in for its parts: the dump alone with ships 1 and 3; the place alone with ships 2 and 4, and with ships 1 to 3; the dump alone with ship 4; the dump alone with the ships lying in two forces, which are joined; and the whole case as it plays today, with the staff's hold ranked and unranked, with five ships, and with the commander naming the force and naming its ships. Each gave the figures written here. What is the rule's own (which ships each supply is dealt, the detaching, the limits that name ships, and the words of the reasons) could be checked on nothing and rests on the statement.

### Inputs

Scenario 135's map: A at (0,0), port size 5 (four berths at 150 t an hour); D at (4,0) and P at (5,0), port size 0 (no berth; 20 t an hour by lighter), joined by a land link. A to D is 160 nm and A to P is 200 nm. The game is 12 days.

| Base | Side | Hex | Supply |
| --- | --- | --- | --- |
| 1, "Placeholder source A" | Allied | A | 1,000 t |
| 2, "Placeholder anchorage P" | Allied | P | 16 t |
| 3, "Placeholder dump D" | Allied | D | 20 t |
| 5, "Placeholder shore J" | Japanese | (6,4) | 0 |

Base 5 is not on the Allied map. No base has a reserve or fuel. Task force 1, Allied, on the transport mission, stopped at base 1: ships 1, 2, 3 and 4, each the placeholder fast transport with cargo (`ship_classes_placeholder_fast_transport_cargo.csv`: 16 kn, 30 t of cargo, 500 t of fuel, 4,000 nm), each with 500 t of fuel and nothing aboard. Unit 1, 1,000 men, at D; unit 2, 800 men, at P; both Allied fighting units on the defence. A man eats 0.005 t a day; of the unfed one in twenty is lost each night, cut to a whole man. Island 1 is base 2. On day 1 the Allied commander states "control island 1" with no limit, and gives both leaves. No enemy base is on the Allied map, so every run goes by day and no die is rolled.

### The tree, and the two needs

On the first morning the staff forms, as in scenario 135: intent 2, hold base 2; intent 3, keep base 3 supplied (plan 2); intent 4, deny the waters; intent 5, keep base 2 supplied, under intent 2 (plan 3). The source is base 1 and the pool task force 1. Both supplies are first served on day 2.

- **D uses** 1,000 x 0.005 = 5 t a day; its floor's stock is 5 x 5 = 25 t. It holds 15 t on the morning of day 2.
- **P uses** 800 x 0.005 = 4 t a day; its floor's stock is 5 x 4 = 20 t. It holds 12 t on the morning of day 2.
- A run ordered on day 2 loads that day (each ship's 30 t at a berth takes 12 minutes), sails at the first hour of day 3 and is due on day 3: 160 nm at 16 kn is 10 hours and 200 nm is 12.5 hours. The reading checked is day 4's.
- **D needs a run:** day 4's reading is 15 - 5 - 5 = 5 t, below 25 t. It asks 25 - 10 + 15 x 5 = 90 t.
- **P needs a run:** day 4's reading is 12 - 4 - 4 = 4 t, below 20 t. It asks 20 - 8 + 15 x 4 = 72 t.

They ask 162 t of four ships that carry 120 t.

### The ships dealt (rule 3)

Neither supply has a rank. Intent 3 is the earlier in the order of service.

| Ship | D's part before | P's part before | Dealt to | Why |
| --- | --- | --- | --- | --- |
| 1 | 0 of 90 | 0 of 72 | D | Equal; D is earlier |
| 2 | 30 of 90 | 0 of 72 | P | 0 x 90 is less than 30 x 72 |
| 3 | 30 of 90 | 30 of 72 | D | 30 x 72 = 2,160 is less than 30 x 90 = 2,700 |
| 4 | 60 of 90 | 30 of 72 | P | 30 x 90 = 2,700 is less than 60 x 72 = 4,320 |

D has ships 1 and 3, 60 t of room; P has ships 2 and 4, 60 t.

### Day 2

Every ship of task force 1 is dealt, so D's part keeps the force and P's is detached (rule 6).

- The dealing is made at intent 3's turn. The forces limits of intents 2 and 3 are each set to base 1, task force 1 and ships 2 and 4 (rule 7), before either run is added. From then to the end of the game both limits name ships 2 and 4; the mornings on which the island's pool sets them again (the detached force found stopped at the source with nothing aboard, and gone after day 11's join) are the island's as today and are not asserted.
- Run 1 of plan 2, for D: 60 t (90 t asked, cut to the ships' room), ships 1 and 3, loading day 2, due day 3; the two ships committed from day 2 to day 5.
- Run 1 of plan 3, for P: 60 t (72 t asked, cut to the ships' room), ships 2 and 4, loading day 2, due day 3; the two ships committed from day 2 to day 5.
- Run 1 of plan 2 is added at intent 3's turn and run 1 of plan 3 at intent 5's, after plan 3 is approved there.
- Orders: to task force 1, detach ships 2 and 4, serving intent 5, taken in before the load; to task force 1, load supply to a weight of 60 t, serving intent 3; to the detached force, load supply to a weight of 60 t, serving intent 5. No force is formed in port that morning, so the detached force has the view's next task force number. None is refused. `ShipsDetached` names task force 1, the new force and ships 2 and 4, with the reason "ordered".
- Each of the four ships loads 30 t that night. Base 1 holds 880 t.
- Neither plan hands in `cannot_meet`: with its run landed, D's reading of day 4 is 5 + 60 = 65 t against 25 t, and P's is 4 + 60 = 64 t against 20 t. Each run's reason says the ships were shared, names the other supply, what it asked and its ships, and says it would change with a rank or more ships (rule 10).

### Day 3

Each force is given its route out and back, acting at its base, and an unload order. Both sail at the first hour of the day.

- Task force 1 reaches D after 10 hours, in the night pulse, after the night's feeding. Ships 1 and 3 land 30 t each in 1.5 hours. Base 3: 10 - 5 + 60 = 65 t.
- The detached force reaches P after 12.5 hours, in the morning pulse. Ships 2 and 4 land 30 t each in 1.5 hours. Base 2: 8 - 4 + 60 = 64 t.

### Day 11: the parts are one pool

D's stock is 30 t on the morning of day 11, and day 13's reading is 30 - 5 - 5 = 20 t, below 25 t. On the morning of day 10 it was 35 t, day 12's reading 25 t, not below 25 t: no run. P needs none: a run is needed on the first morning its stock is below 20 + 2 x 4 = 28 t, and it holds 32 t on the morning of day 12. So on day 11 one supply needs a run, nothing is shared, and the morning is as today (rule 1):

- D asks 25 - 25 + 75 = 75 t. Its pool is task force 1 (ships 1 and 3) and the detached force (ships 2 and 4), both stopped at base 1 and free. The first unit's room, 60 t, does not cover 75 t, so both go, each whole: run 2 of plan 2, 75 t, four ships, loading day 11, due day 12, the four committed from day 11 to day 14. The detached force is ordered to join task force 1 and ceases to be. Base 1 holds 805 t.
- On day 12 the force lands 75 t at D in the night pulse: 25 - 5 + 75 = 95 t.

### Supply at the end of each day

| Day | Base 1 | Base 2 (P) | Base 3 (D) |
| --- | --- | --- | --- |
| 1 | 1,000 | 12 | 15 |
| 2 | 880 | 8 | 10 |
| 3 | 880 | 64 | 65 |
| 4 | 880 | 60 | 60 |
| 5 | 880 | 56 | 55 |
| 6 | 880 | 52 | 50 |
| 7 | 880 | 48 | 45 |
| 8 | 880 | 44 | 40 |
| 9 | 880 | 40 | 35 |
| 10 | 880 | 36 | 30 |
| 11 | 805 | 32 | 25 |
| 12 | 805 | 28 | 95 |

### The men

Every man is fed every night. Unit 1 ends with 1,000 men and unit 2 with 800. On the engine as it stood before the rule, unit 2 lost 40, 38 and 36 men on the nights of days 5, 6 and 7 and ended with 686.

### Properties

Each is a variant made from the scenario's text, as scenario 135's are.

1. **A fifth ship, and a sixth: more ships never leave a base with less in the days the first runs feed.** With ship 5 in the force, it is dealt to D (60 x 72 = 4,320 is less than 60 x 90 = 5,400), which is then covered: D's run is 90 t in ships 1, 3 and 5, and P's 60 t in ships 2 and 4. At the end of day 3 base 3 holds 95 t and base 2 holds 64 t. With ship 6 as well, it is dealt to P, the only one not covered: P's run is 72 t in ships 2, 4 and 6 (30, 30 and 12 t), and base 2 holds 76 t at the end of day 3. In both, each base's stock at the end of each of days 1 to 9 is no lower than in the main case. (After that the later runs fall on other days, and a base may hold less on a given day.)
2. **A rank on the place** (question 2). With a scenario command of day 2 that sets a priority of rank 1 on intent 2, the staff's hold: P is ranked through its hold and D is not. Ships 1, 2 and 3 are dealt to P, which is covered at 90 t of room against 72 t asked; ship 4 is dealt to D. P's run is 72 t (30, 30 and 12 t) and keeps task force 1; D's is 30 t in ship 4, detached. At the end of day 3 base 2 holds 8 - 4 + 72 = 76 t and base 3 holds 10 - 5 + 30 = 35 t. D's plan hands in no `cannot_meet` on day 2 (its reading of day 4 with the run landed is 5 + 30 = 35 t against 25 t). On day 5 D's plan hands in `cannot_meet` (its stock is 30 t, day 7's reading 20 t against 25 t, and every ship is committed to day 5); on day 6 it is given a run. No man of either unit is lost in the 12 days. On the engine as it stood before the rule the ranked place took all four ships for the same 72 t, and unit 1 lost 50, 47 and 45 men on the nights of days 5, 6 and 7.
3. **A force the commander named goes whole** (rule 8, question 3). With a forces limit on intent 1 that names task force 1 and base 1: the force is dealt as one, to D. D's run is 90 t with four ships, committed from day 2 to day 5; P's plan hands in `cannot_meet` on days 2 to 5, and its reason of day 2 names task force 1, the forces limit and intent 1, and says it would change with the ships named; unit 2 loses 40, 38 and 36 men on the nights of days 5, 6 and 7 and ends with 686. The runs, the stocks and the men are today's; the reasons gain rule 10's words.
4. **The ships named, and not the force.** With a forces limit on intent 1 that names ships 1, 2, 3 and 4 and base 1: the runs, the ships, the stocks and the men are the main case's, and no staff order is refused.
5. **One need, no share.** With base 2 holding 500 t at the start: only D needs a run on day 2, and the force goes whole: 90 t with four ships, no ship detached, no limit naming a ship.
6. **Nothing is made or lost.** At the end of every day of the main case, the supply at the three bases, the supply aboard the four ships and the supply eaten since the start sum to 1,036 t.
7. **Blind to what the side cannot see.** With 500 t at base 5: every order, command and reason of the Allied side is the main case's.
8. **Scenario 135 is as it was.** Its events are the same before and after the build but for the doctrine's label.

## How it is judged

1. The case's test passes as its hand calculation states.
2. The list of item 14 shows that nothing moved where no two supplies share.
3. Conditions 3 and 13 are read again and reported (item 15). Nothing is tuned to them, and if the men landed or the garrison are fed worse than before, that is reported and goes to the architect; the dealing is not changed after the fact to move a figure.

## What it leaves out

- **A lone run still takes each force whole.** So once a force has been divided, a later run that needs more than one part takes each part whole, and a supply that needs a ship while that run is out has none. Whether a run should take ships and not forces at all is the wider rule weighed above; it goes to `docs/open-work.md`.
- **A supply that will need a run while the ships are away** is not counted in the share of the morning they leave.
- **The source's tons,** which are still taken in the order of service.
- **Two orders on one pool.** Two islands of one side supplied from one source do not share with each other: on the 39 days the Japanese side's Guadalcanal and Tulagi both draw on Rabaul, and between them the lower number has the ships, as the contract says (question 1).
- **Escorts and names.** Each run chooses its escort as it does today. A force detached twice is named "..., detached, detached" by the engine; a better name is the table's or a later mend's.
- **Supplies under different orders,** and the commander's own supply orders, where the contract's order stands.
- **The table.** Nothing of `table/` changes in this build. The staff's reasons say what was shared and what a rank would do. Whether the island's paper should offer a rank on a place and on a base beside it is question 2.
- **The other two costs:** the two mornings between a ship in port and its orders, and the ships of a finished run kept committed after they are back.
- **More ships.** The scenario's six Japanese transports before day 23 are the record's, and are not changed.

## Building steps

One branch and one pull request, after the designer's answers and after decision 0247 is merged.

1. The architect moves the hand calculation into the test's doc comment and writes the scenario's statements, each test empty and marked.
2. The list of what differs (item 14), made by a first build of rules 1 to 9 with nothing remade; the architect reads it.
3. Rules 1 to 10 in the supply doctrine and the island's pool, with unit tests of the dealing (ranks, equal parts, a ship with no fuel for one supply, a ship that carries nothing, a named force dealt as one); the doctrine's label raised.
4. The scenario and its test filled to the statements; the baselines, pins, digest rows and recorded games remade as the architect ruled on the list.
5. The rulebook and the glossary, in the same pull request; the as-built notes in `docs/decisions/as-built/`.
6. The reading of conditions 3 and 13 (item 15) and its report; the staff's time (item 17).

## Questions for the designer

1. **Is this the rule?** Under one order of his, on a morning two or more of its places need a run, the staff shares the free ships among them by what each asks, and divides a force to do it. The architect recommends yes. The command contract's order (the higher rank, then the earlier date, then the lower number) is read as the order among his orders; how the staff divides one order's ships among the tasks it formed for that order is the staff's craft, as which unit lands first under a take is. This overturns the reading of decision 0231, amended 2, which called the order by number under one island the contract's own ("What it amends"); it is asked as that, not as a mend. It stops at the order: two islands on one pool do not share, and a supply of another order that lies between two of this order's ends the share, so no order of his is passed over by it. If he reads the contract as binding inside an order too, this rule is not built and the cost stands as the rule as written.
2. **Is a rank the way he puts one place of an island above the land beside it?** A rank set on the staff's hold of a place, or on the staff's supply of a base beside one, is read today, and with this rule the ranked one takes the ships it asks and the rest go on to the others. The architect recommends yes, with no new command, and that the table offer it on the island's paper (RANK HIGHER and RANK LOWER on its places and the bases fed beside them) as a change of its own after this build, with its own plan. One thing he should know: a rank is one list for the whole side, so a place ranked 1 is also served before every unranked order of his.
3. **Does a force he named by its number go whole?** The architect recommends yes for this build: it is his formation, the reason says so and says how to change it, and no rule of the engine moves. Its cost is at the table, where decision 0245 has him name the ships of every order: a player who ticks a task force for an island gets today's behaviour for that force. The other course is a change in `sim-core`, that a part detached by the staff from a force a limit names is inside that limit; it is class 3 with its own record and would follow this one.

## Answered by the designer on Nov 30, 2026

His answers as the manager relayed them to the architect that day, each the recommendation:

1. **"Is this the rule?"** Yes. Rules 1 to 10 stand as written, and decision 0231's reading, amended 2, is overturned as "What it amends" says.
2. **"Is a rank the way you put one place on an island above the land beside it?"** Yes, by rank. No new command. The table's offering of it on the island's paper is a change of its own after this build, with its own plan.
3. **"If you named a task force by its number on the order, does it stay whole?"** Stays whole. Rule 8 stands, and no change to `sim-core` is planned for it.

**The hand calculation's place.** It stays in this record until the build is briefed. The first commit of the build moves it, word for word, into the doc comment of `tests/scenario_144_the_ships_shared.rs` (or the next free number), each test empty and marked, and leaves here one line that names the file.

## Amended on review, Nov 30, 2026

The plan was read by a reviewer who had not seen it written, against the code and the rulebook, with five games played on the engine as it stands (the case as today, ranked, with the force named, with the ships named, and with the split stood in for by a commander's order to detach). The reviewer reproduced every figure of the hand calculation that the present engine can show, found rule 8's claim about the engine true and scenario 135 believable as unmoved, and found the following. What is below is the architect's, and the text above is as amended.

**Taken.**

1. **Where the dealing is made, and other orders** (rule 1, rewritten). A run is handed in at its own supply's turn, where its plan is approved, so ships dealt to a later supply are held across whatever is served between. As first written that would have passed a supply of another order over. The dealing is now made at the first sharing supply's turn, each later supply weighed as if next served, and a supply of another root on the same ships ends the set. The reviewer proposed dealing only the ships left after every intent before the last sharing supply; ending the set says the same of the contract and needs no second pass. On one game of the proof's arrangement played for this (the file's own seed), the Japanese supplies are formed in the order base 1's, Tulagi's, base 6's and then the landed men's, so nothing of the other island lies between the two that the three seeds name.
2. **The number of a detached force, and the detach before the load** (rule 6). A detach is not a forming order and is taken in after them.
3. **The limits** (rule 7, and the hand calculation's day 2). "No limit is set on any later morning" was wrong: the island's pool adds a force found empty at the source and drops one that has ceased, as it does today. The statement now asserts only that the ships stay named. The hazard that the island's own limit of the same morning would drop them is closed in the rule.
4. **What it amends** is a section, and names the two sentences of the rulebook that say the opposite, decision 0107's rulings and decision 0231's. Question 1 says that it overturns a reading.
5. **"Served alone", the ask fixed, each supply's own free units, the source's tons at the turn, the intent a detach serves** (rules 1 to 3 and 6).
6. **The proposal deals as the day does** (rule 10), and `handin.rs`, `proposal.rs` and `lib.rs` are in the build's files.
7. **Two islands on one pool do not share:** said in "What it leaves out" and in question 1.
8. **What moves:** scenarios 136, 137 and 137b, `case_w3` and the wide map's 39 days are named; so are the documents that carry the label. They are the reviewer's leads and the list of item 14 settles them.
9. **Small things:** property 1's title; property 2's `cannot_meet` of day 5; property 3's reasons; "rank 1 first"; escorts and names.

**Not taken.**

- **A ship short of fuel left behind and the rest of its force sailing.** The reviewer read rules 3 and 4 as changing today's rule that a unit with one ship short is set aside whole, and asked that it be said. It is not changed: rule 3 now keeps the unit whole for that supply.
- **A force wholly inside by its named ships not added to the pool by number.** The island's pool is left to do what it does; the ships stay named beside it.
- **A second pass that serves the other orders first.** See 1.

**Not settled by the review, and said:** the reviewer could not play the rule, which is not built. The dealing, the detaching, the limits and the words rest on the statement.
