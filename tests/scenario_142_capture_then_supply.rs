//! Scenario 142: capture, then supply. The commander gives two orders on
//! day 1: take the place at B, and keep the enemy's base there supplied,
//! with a floor and an interval of his own, after the place is taken. The
//! staff makes both ready at once, lands the men on day 5, and on day 6, the
//! first morning B is the side's, releases the supply and sends its first
//! run.
//!
//! Proves decision 0248, step 1 (rules 1 to 10: an order told to wait),
//! against a hand calculation. The statements are the record's ("The first
//! scenario, and what its test states", 1 to 15), as the architect's rulings
//! of Nov 30, 2026 made them exact
//! (`docs/decisions/as-built/0248-an-operation-in-phases.md`). The data is
//! placeholder data: see
//! `data/scenarios/an-order-told-to-wait/142_capture_then_supply.toml`. It
//! runs on the frozen step 1 figures with one ground figure of its own,
//! `preparation_per_day` 100, as scenario 81 does. No Japanese man is ashore
//! anywhere in the main game and no estimate is held, so no die is rolled
//! and the staff takes every unit its ships can carry.
//!
//! **Written before the rule is built.** Each test's doc line says whether
//! it passes as the code stood on Nov 30, 2026 (`268f464b`): the tests that
//! hold the rules as they are (the landing, a staff's supply, the refusals
//! that do not change) pass, and the tests of what step 1 adds fail until it
//! is built. None is ignored. Rule 11, the table's paper, is the page's
//! checks and is not stated here.
//!
//! # Hand calculation
//!
//! Written by the architect before the code. Everything is asserted
//! exactly. If the code disagrees, the code or the rule is wrong: do not
//! change a number here to make a test pass. A mismatch goes back to the
//! architect.
//!
//! Every day, hour and weight below was worked by hand from the rules cited
//! and then checked on the engine as it stood on Nov 30, 2026, by playing
//! the same carrying with the commands the code takes today (the supply
//! stated on the morning B is the side's; a release by the commander's own
//! `approve` in a wait's place).
//!
//! ## The rules read
//!
//! - Decision 0248, rules 1 to 10, for the waits, the base not yet the
//!   side's and what the tools show. Decision 0159, rule C, for a wait as a
//!   take has it (scenario 81).
//! - Chapter 8, The doctrine: keep a base supplied: The projection; Each
//!   day, for each intent, items 2 (the leaves), 3 (the runs under way), 4
//!   (a new run: its ships, its load, its days) and 6 (one reason); A run by
//!   night, items 1 to 3; Leaves.
//! - Chapter 8, Taking a place, as scenario 81 proves it. Chapter 1, Days of
//!   supply. Chapter 2, Halting at a marked waypoint and steaming on;
//!   Berths and lighters; Working cargo. Chapter 7, the men's supply.
//!
//! ## Figures
//!
//! - `ground_placeholder_scenario_69.toml`: `daily_supply_t_per_man` 0.005,
//!   so 600 men are charged 3 t a night; `handling_t_per_man` 0.25;
//!   `preparation_per_day` 100.
//! - Class 10, placeholder troop transport, and class 3, placeholder cargo
//!   ship: 10 kn at cruise, 12 kn at full, 3,000 t of cargo, 1,000 t of
//!   fuel over 10,000 nm, so 0.1 t a mile. Class 10 carries 600 men, class
//!   3 none.
//! - `port_sizes.csv` (frozen): size 5 (A) has four berths at 150 t an hour;
//!   size 0 (B and C) works by lighter at 20 t an hour. No fuelling rate is
//!   given, so fuelling takes no hours in a run's days.
//! - The map: A (0,0) to B (4,0) is 160 nm, 16 hours at 10 kn; A to C (0,6)
//!   is 240 nm, 24 hours. B to C is 6 hexes.
//! - A day is hours 0 to 24: the night pulse 0 to 12, the morning 12 to 18,
//!   the afternoon 18 to 24. Day d begins at hour 24 x (d - 1). In the night
//!   pulse the men's supply is charged before any cargo is worked.
//!
//! ## Inputs
//!
//! | Base | Side | Hex | Supply |
//! | ---- | ---- | --- | ------ |
//! | 1, "Placeholder base A" | Allied | A | 1,000 t |
//! | 2, "Placeholder airfield B" | Japanese | B | 0 |
//!
//! Base 2 has no gun, no aircraft and no man, and is on the Allied map. No
//! base has a reserve or fuel to give.
//!
//! Task force 1, Allied, transport mission: ships 1 and 2, placeholder troop
//! transports, 1,000 t of fuel each, stopped at base 1, nothing aboard. Task
//! force 3, Allied, transport mission: ship 4, a placeholder cargo ship,
//! 1,000 t of fuel, stopped at base 1, nothing aboard. Units 1 and 2,
//! Allied, fighting units of 600 men, ashore at A on the defence.
//!
//! The commander's commands of day 1, in this order: intent 1, take the
//! place at B, with a forces limit of task force 1, units 1 and 2 and base 1
//! as the source; intent 2, keep base 2 supplied with a floor of 3 days and
//! an interval of 6, with a forces limit of task force 3 and base 1 as the
//! source, and the limit "after intent 1"; leave to prepare and leave to
//! launch, both given. The game is 9 days.
//!
//! **The numbers the commands give.** Plan 1 is intent 1's and plan 2 is
//! intent 2's, each drafted when its intent is stated. The staff's "ready a
//! landing" under intent 1 is intent 3, the next number. The landing forms
//! base 3, "Landing at (4,0)". The first run of plan 2 is run 1. With no
//! intent 2 in the file (statement 3) the staff's landing is intent 2.
//!
//! ## The landing (statement 3)
//!
//! Scenario 81's case "no limit", which is proved there, carried to its end.
//! The supply landed with the men is 1,200 x 0.005 x 15 = 90 t.
//!
//! | Day | The staff, for intent 1 | What happens |
//! | --- | --- | --- |
//! | 1 | Approves plan 1 to preparing. Forms intent 3, ready a landing by task force 1 at B, with a forces limit of units 1 and 2. Orders `prepare_landing` at B, roster 1 and 2 | Loading 100, rehearsal 100 |
//! | 2 | Notice: the landing is ready. Approves plan 1 to released. Orders a load of supply to a weight of 90 t | Ship 1 loads 90 t |
//! | 3 | Unit 1 set to attack; load unit 1 | Ship 1 takes 600 men, after the night's meal |
//! | 4 | Unit 2 set to attack; load unit 2 | Ship 2 takes 600 men |
//! | 5 | A route to B and back to A, acting at B, and an unload order | Sails at hour 96, halts at B at hour 112. Each ship lands 160 men in the morning and 440 in the afternoon; ship 1 then lands 10 t. Base 3 is formed. Base 2 changes side at the end of the day |
//! | 6 | Marks plan 1 complete. Notice: intent 1 is met | Ship 1 lands 80 t in 4 hours, into base 2: complete at hour 124. The force steams for A at hour 132 |
//! | 7 | none | The force arrives at A at hour 148 |
//!
//! Intent 2 changes nothing of this: a game with intent 2 and its two limits
//! taken out of the file gives the same orders to task force 1 and to units
//! 1 and 2, the same staff commands and notices for plan 1 (the landing's
//! number, 3 or 2, aside), the same plan order of intent 1 each morning, and
//! the same ships 1 and 2 and units 1 and 2 after each day.
//!
//! ## The supply waits (statements 1, 2 and 6)
//!
//! - **Day 1.** Intent 2 is taken in though base 2 is the enemy's (rule 7),
//!   plan 2 is drafted and "after intent 1" is set. Leave to prepare is
//!   given: the staff approves plan 2 to preparing. The wait is unmet (B is
//!   not the side's), so it is not released (rule 2), and base 2 is not the
//!   side's, so no run is weighed (rule 8). One reason, naming the "after"
//!   and the base.
//! - **Days 2 to 5.** No command and no order for plan 2; the same reason,
//!   one a morning; no notice. Plan 2 is preparing. Ship 4 lies at A with
//!   nothing aboard and no commitment.
//! - **The plan order** of intent 2 on each morning from 1 to 5 gives one
//!   thing waited for: intent 1, not met, with no expected day. On the
//!   morning of day 7, plan 2 released, it gives none.
//!
//! ## It begins (statements 4 and 5)
//!
//! **The morning of day 6.** Base 2 is Allied and the enemy holds no base at
//! B: the place of intent 1 is the side's, the wait is met, and leave to
//! launch is given, so the staff approves plan 2 to released. Base 2 is the
//! side's, so the supply is served (rule 9).
//!
//! - **The reading** of that morning at B: the stock of the side's bases in
//!   the hex is base 2's 0 t and base 3's 10 t, 10 t; the use is 1,200 men
//!   ashore, 6 t a day: 1.666666 days, against a floor of 3 days. The 80 t
//!   still aboard ship 1 are a landing's and not a supply run's, and the
//!   projection does not count them.
//! - **A run ordered on day 6** loads on day 6 (under an hour at a berth,
//!   1 day), sails on day 7, and arrives on day 7 (16 hours, 1 day). The
//!   projection: day 6, 10 t; day 7, 10 - 6 = 4 t; day 8, 0 t. The reading
//!   of day 8, the day after it arrives, is 0 t, below 3 days x 6 t = 18 t:
//!   a run is needed.
//! - **Its load:** 18 t less the 4 t of day 7, 14 t, plus 6 days x 6 t,
//!   36 t: **50 t**. Ship 4 has the room. No enemy base is on the side's map
//!   any longer, so it does not go by night and its load order names no
//!   level.
//! - **Its days:** load 6, sail 7, arrive 7; unloading 50 t at 20 t an hour
//!   is 2.5 hours, 1 day; back 1 day: free on day 7 + 3 = 10. Ship 4 is
//!   committed from day 6 to day 9.
//! - **Handed in on day 6,** for plan 2, in this order: `approve`; `add_run`
//!   of 50 t with ship 4, days 6, 7, 7 and 10; `commit_ships`, ship 4, days
//!   6 to 9. One order: task force 3 loads supply to a weight of 50 t.
//!   Night of day 6 at A: ship 4 loads 50 t, 0.333333 hours.
//! - **Day 7.** The load is complete and the plan released: a route to B and
//!   back to A, acting at B, and an unload order. The run's days are as they
//!   were timed, so no `time_run`. Task force 3 sails at hour 144 and halts
//!   at B at hour 160, in the morning pulse with 2 hours of it left: 40 t
//!   landed in the morning and 10 t in the afternoon, complete at hour
//!   162.5, into base 2, the side's lowest-numbered base there.
//! - **Day 8.** The force steams on at the start of the night pulse, hour
//!   168, and arrives at A at hour 184. Ship 4 has burned 320 nm x 0.1 =
//!   32 t: 968 t.
//! - **Days 8 and 9.** No run is needed: the reading is far above the
//!   floor. One reason a morning.
//!
//! **The readings at B,** stock over use, on the mornings the side holds a
//! base there: day 6, 10 t over 6; day 7, 84 over 6 (14 days); day 8, 128
//! over 6; day 9, 122 over 6. On the mornings of days 1 to 5 there is none.
//!
//! **The stocks,** in tons, after each day:
//!
//! | After day | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 |
//! | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
//! | Base 1 | 994 | 898 | 892 | 889 | 889 | 839 | 839 | 839 | 839 |
//! | Base 2 | 0 | 0 | 0 | 0 | 0 | 80 | 124 | 118 | 112 |
//! | Base 3 | | | | | 10 | 4 | 4 | 4 | 4 |
//!
//! Base 1 feeds 1,200 men on the nights of days 1 to 3 and 600 on the night
//! of day 4, 21 t, and loads out 90 t on day 2 and 50 t on day 6. At B the
//! night of day 6 is paid by base 3, 6 t, base 2 holding nothing until the
//! 80 t land later that night; from day 7 base 2 pays.
//!
//! **The men are fed on every night from the landing to the end:** 1,200 of
//! 1,200 at B on the nights of days 6, 7, 8 and 9 (they were aboard on the
//! night of day 5), and no man is unfed anywhere in the game. The supply
//! landed with them would have lasted fifteen days. The run of 50 t was
//! ordered on a reading that did not count the 80 t the lift landed that
//! night: this is the rule as it stands, a finding for the designer and not
//! a number to tune (the as-built file).
//!
//! # Variants
//!
//! Each is the main game's file with what is said. Where nothing is said of
//! the landing it is as above.
//!
//! - **7. Without the "after".** Plan 2 is approved to preparing and to
//!   released on day 1. Base 2 is not the side's on days 1 to 5: no run, one
//!   reason a morning naming the base, no notice, the plan not marked
//!   failed. From day 6 as the main game. The staff's commands for plan 2
//!   differ from the main game's (two approvals on day 1, none on day 6);
//!   what is carried is equal: the `add_run`, every order of every day, and
//!   the stock of bases 1, 2 and 3 after each day.
//! - **8. A base that is the side's, told to wait.** With base 4,
//!   "Placeholder base C", Allied, at C with 30 t, and unit 3, 600 Allied
//!   men ashore there; intent 2 names base 4 with a floor of 10 days and an
//!   interval of 9. The landing forms base 5 at B.
//!   - *Day 1.* Reading at C: 30 t over 3 t, 10 days. A run ordered on day 1
//!     loads on day 1, sails on day 2, arrives on day 2 (24 hours, 1 day).
//!     The reading of day 3 is 24 t, below 10 x 3 = 30 t: needed. The
//!     reading of day 2 is 27 t: load = 3 + 9 x 3 = **30 t**. The enemy's
//!     base 2 lies 6 hexes from C, so the run goes by night: at cruising
//!     speed it arrives with 12 hours of the night left, the level is
//!     20 x 12 = 240 t, and the load order names it. Free on day 2 + 3 = 5:
//!     ship 4 committed from day 1 to day 4. The plan is preparing and the
//!     wait unmet: `approve`, `add_run`, `commit_ships`, and the load order.
//!     Ship 4 loads 30 t on the night of day 1.
//!   - *Days 2 to 5.* The run is loaded and does not sail: one reason a
//!     morning naming the "after", no notice.
//!   - *Day 6.* The wait is met: `approve` to released; the run is timed
//!     again, sail 6, arrive 6, free 9 (`time_run`, `free_ships`,
//!     `commit_ships` from day 6 to day 8); a route to C and back and an
//!     unload order. Base 2 is Allied now, so it goes by day. It sails at
//!     hour 120 and halts at C at hour 144; on the night of day 7, after the
//!     meal, it lands 30 t, complete at hour 145.5; it steams on at hour 156
//!     and arrives at A at hour 180. Ship 4 ends with 1,000 - 48 = 952 t.
//!   - *Base 4,* after days 1 to 9: 27, 24, 21, 18, 15, 12, 39, 36, 33.
//!     *Base 1:* 964, 868, 862, 859 and 859 to the end. Nobody is unfed.
//!   - **Without the wait** plan 2 is released on day 1 and the run sails on
//!     day 2, four days sooner, by night: hour 24, halts at C at hour 48,
//!     lands 30 t on the night of day 3, complete at hour 49.5, steams on at
//!     hour 60, at A at hour 84. Base 4: 27, 24, 51, 48, 45, 42, 39, 36, 33.
//! - **9. "Not before" and "wait for".** In the "after"'s place, "not before
//!   day 8" on intent 2; or, with task force 2 (one placeholder cruiser,
//!   ship 3) that enters at A on day 8, "wait for task force 2". The two
//!   games carry the same. Days 1 to 5: preparing, one reason a morning
//!   naming the wait and the base. Day 6: base 2 is the side's and the plan
//!   is preparing, so the first run is formed and loaded and does not sail
//!   (rule 2): `add_run` of 50 t, days 6, 7, 7 and 10, `commit_ships` from
//!   day 6 to day 9, and the load order, as the main game's. Day 7: loaded
//!   and waiting: one reason naming the wait, no notice. Day 8: `approve`,
//!   `time_run` (sail 8, arrive 8, free 11), `free_ships`, `commit_ships`
//!   from day 8 to day 10, the route and the unload order. It sails at hour
//!   168, halts at B at hour 184, lands 40 t and 10 t, complete at hour
//!   186.5, steams on at hour 192 and arrives at A at hour 208. Base 2 after
//!   days 6 to 9: 80, 74, 118, 112. Base 1: 839 from day 6. The plan order
//!   on mornings 1 to 7: day 8, not met, expected on day 8; or task force 2,
//!   not met, with no expected day (it has not entered).
//! - **10. Never.** Intent 1 withdrawn on day 2: one `cannot_meet` for plan
//!   2, on day 2; one reason on each morning from 2 to 9 and no other
//!   notice; plan 2 preparing to the end. With the "after" cleared on day 4
//!   as well: plan 2 is released on day 4, and base 2, which nobody now
//!   takes, is not the side's: one reason a morning naming the base, no run.
//! - **11. Leave to launch withheld,** with the commander's own `approve` of
//!   plan 1 on day 2, so that the landing goes as above. Plan 2 is approved
//!   to preparing on day 1; the run of 50 t is added and loaded on day 6;
//!   `waits_for_leave_to_launch` is handed in for plan 2 on days 7, 8 and 9
//!   and on no earlier day; the run does not sail and ship 4 ends with 50 t
//!   aboard. In variant 8's game with the same leaves: on days 6, 7, 8 and
//!   9, and on none of days 1 to 5, where the run lies loaded and the wait
//!   is unmet. With his `approve` of plan 2 on day 3 as well, in the main
//!   game: released on day 3 with the wait unmet; nothing carried until day
//!   6, then as the main game. With leave to prepare withheld too:
//!   `waits_for_leave_to_prepare` for plan 2 on day 1.
//! - **12. A wait set after the release.** Variant 7 with "not before day 8"
//!   set on intent 2 on day 3: taken in, and the game carries as variant 7
//!   does. Through the seat's tools, after day 1 is played: the answer to
//!   that `set_limit` says "is released: this limit holds nothing now"; in
//!   the main game, where plan 2 is preparing, it does not.
//! - **13. Refused, each alone,** restated when step 2 was built (ruling 6;
//!   rule 17). Taken in, with nothing refused: a "not before" on a hold of
//!   the commander's, and an "after" on intent 1 naming a "keep supplied" of
//!   the commander's; each limit stands as set. Refused: a "not before" on a
//!   "cover" of his, `NoWaitLimitOn`; an "after" naming that cover, and one
//!   naming an operation of his, `NotAnEndToWaitFor`, in the words "intent:N
//!   is not an order of the commander's whose end can be waited for". A
//!   "not before" on a supply the staff formed: `NoWaitLimitOn`.
//!   - **A staff's supply reads no wait** (ruling 3). In the two orders'
//!     place, intent 1, "control island 1", the island being base 4 at C,
//!     Allied, with 12 t and unit 3's 600 men, and then base 2; with and
//!     without "not before day 8" on intent 1. In both, the staff forms
//!     "keep base 4 supplied" under its hold of base 4 on day 1, with a plan
//!     of its own, approves that plan to preparing and to released on day 2
//!     and adds its run that morning: reading 9 t over 3 t, floor 5 days
//!     (the margin at balanced), no interval set; ordered on day 2 it
//!     arrives on day 3; the reading of day 4 is 3 t, below 15 t; the
//!     reading of day 3 is 6 t; load = 9 + 15 x 3 = **54 t**, ship 4. Task
//!     force 3 has the same orders on each of days 1 to 7 in the two games.
//!     The landing at B is released on day 2 without the limit and on day 8
//!     with it.
//!   - **A plan that failed.** Plan 1 cancelled on day 2, intent 1 left in
//!     force: one `cannot_meet` for plan 2, on day 2, its reason naming the
//!     "after" and that the plan is cancelled. Intent 1 set again on day 4:
//!     from that morning the reason says the place is not yet the side's,
//!     and no further `cannot_meet` is handed in (ruling 7: this needs a
//!     defect on main mended first). The same for a take that waits on a
//!     take: with base 4, Japanese, at C, task force 5 and unit 3, intent 3
//!     "take the place at C" (plan 3) and "after intent 3" on intent 1, plan
//!     3 cancelled on day 2: one `cannot_meet` for plan 1, on day 2, where
//!     today there is none; none for plan 2, whose own "after" names an
//!     intent whose plan stands.
//!   - **Beside a hold.** Intent 5, "hold base 2", with a forces limit of
//!     base 1 as the source, beside intents 1 and 2: the staff forms no
//!     "keep supplied" in the whole game, and plan 2's run of 50 t is added
//!     on day 6 (rule 9a). With intent 2 taken out, it forms "keep base 2
//!     supplied" under intent 5 on day 6, as today.
//! - **14. A base lost** (ruling 4). Base 2 is Allied at the start with
//!   100 t and unit 1 at it; task force 1 lies at base 2 and the commander
//!   holds it; there is no intent 1. Task force 9, Japanese, one placeholder
//!   troop transport with unit 9, 600 men on attack, lies at (4,2). The
//!   commander's own orders: task force 1 loads unit 1 on day 2 and is
//!   routed to A on day 3. The Japanese orders of day 4: a route to B and an
//!   unload. Task force 9 arrives at hour 80 and lands its men; at the end
//!   of day 4 the Allied side, with no man there, is beaten without a fight
//!   and base 2 changes side. No die is rolled.
//!   - With intent 2, "keep base 2 supplied" (plan 1, released on day 1; no
//!     run is needed while he holds it): on days 5 to 9 the plan is released
//!     and not marked failed, and its one reason a morning names the base
//!     and says the supply waits (rule 8). As the code stands it is marked
//!     failed on day 5.
//!   - With intent 2 "hold base 2" in its place, the same forces limit: the
//!     staff forms "keep base 2 supplied" under it on day 1 and, on day 5,
//!     marks plan 1 failed, as today.
//! - **15.** The same start gives the same game. A game rebuilt from what
//!   was handed in to day 5 and played on is the game not interrupted. A
//!   second world, with a Japanese base at C that is not on the Allied map
//!   and 600 Japanese men at it, gives the Allied staff the same commands,
//!   orders, reasons, notices and plan orders on every day: in particular
//!   the base at C, within 15 hexes of B, does not send the run by night.
//!
//! # Properties, in every game above
//!
//! - No run is added for a base that is not the side's on that morning.
//! - No plan of a take or a supply the commander made is released by the
//!   staff on a morning a wait read up its tree is unmet (ruling 5).
//! - The men, the ships and the tons are conserved: the side's men ashore
//!   and aboard are as many after each day; no ship is lost; and the supply
//!   in every base and ship falls each day by what the bases spent and by
//!   what a change of side lost, and by nothing else.
//!
//! # The comparison of games on file (rule 8; Versions, the last but one)
//!
//! Step 1 is checked on the games on file as well as here, before the
//! generated files are remade:
//!
//! ```text
//! sh scripts/compare-scenarios.sh
//! sh scripts/regenerate.sh --check
//! ```
//!
//! and, since the script walks `data/scenarios/*.toml` and the frozen folder
//! and no other (ruling 9), each of `stage-2b-proof/07a_week.toml` and
//! `second-proof/07a_week.toml`, `07b_week.toml`, `07d_week.toml` and
//! `07m_model_week.toml` run with `sim-cli run FILE --events` by the build
//! the branch starts from and by the branch, the two outputs compared with
//! the hash cut from each day's line.
//!
//! What it is read for, a line that differs being shown to the architect
//! and not explained away:
//!
//! - **A supply the staff formed is unchanged:** under a hold or an island,
//!   the same commands, runs and reasons on the same mornings, and marked
//!   failed where its base is lost, as before.
//! - **A supply the commander made whose base is lost now waits:** where a
//!   game on file has one, its plan is no longer marked failed and its
//!   reason says it waits. This is the one difference rule 8 means. The
//!   architect rules on each such game whether rule 8 stands for a lost base
//!   or is narrowed to a base not yet held.
//! - **No take waits differently** but one that is "after" a take whose plan
//!   failed or was cancelled (rule 4).
//! - **Ruling 7's mend moves no game.**
//! - Every other difference is the two refusals' words and the labels.

use std::collections::{BTreeMap, BTreeSet};
use std::path::PathBuf;
use std::sync::OnceLock;

use serde_json::{json, Value};
use sim_agent::{Seat, Session};
use sim_core::choices::Moment;
use sim_core::command::{
    Awaited, CommandKind, CommandRefusal, CommandState, IntentKind, Leave, Limit, Maker,
    NoticeKind, PlanId, PlanOrder, PlanOutcome, PlanState, Staff, StaffDecisions, StaffOrder,
    Waited, WaitedFor,
};
use sim_core::events::{Event, EventKind};
use sim_core::fixed::Fixed;
use sim_core::hex::Hex;
use sim_core::ids::{BaseId, EntityRef, IntentId, ShipId, TaskForceId};
use sim_core::orders::{Cargo, LandUnitOrder, OrderKind, Posture, TaskForceOrder};
use sim_core::state::{Side, TruthState};
use sim_core::time::Pulse;
use sim_core::view::SideView;
use sim_data::Scenario;
use sim_staff::{as_staffs, staffs, SupplyStaff};

use crate::common;
use crate::common::replace_once as changed;
use crate::common::values::{assert_says, at, command_table, fx, intent, n, text_of};

const A: Hex = Hex { q: 0, r: 0 };
const B: Hex = Hex { q: 4, r: 0 };
const C: Hex = Hex { q: 0, r: 6 };

// ---------------------------------------------------------------- The texts

fn path() -> PathBuf {
    common::data_dir().join("scenarios/an-order-told-to-wait/142_capture_then_supply.toml")
}

fn text() -> String {
    std::fs::read_to_string(path()).expect("the scenario file reads")
}

fn load(text: &str) -> Scenario {
    common::from_text_with(text, &path(), &common::frozen()).expect("the scenario loads")
}

/// `text` with everything from the one place `from` appears up to the one
/// place `to` appears taken out, and `put` in its place; `to` stays.
fn cut(text: &str, from: &str, to: &str, put: &str) -> String {
    assert_eq!(text.matches(from).count(), 1, "{from:?} appears once");
    assert_eq!(text.matches(to).count(), 1, "{to:?} appears once");
    let start = text.find(from).expect("found");
    let end = text.find(to).expect("found");
    assert!(start < end, "{from:?} comes before {to:?}");
    format!("{}{put}{}", &text[..start], &text[end..])
}

const BEFORE_SUPPLY: &str = "# MARK: before the supply\n";
const AFTER_SUPPLY: &str = "# MARK: after the supply\n";
const INTENT_1: &str = "# Intent 1: take the place at B.\n";
const SUPPLY_OF_B: &str = "base = 2\nfloor_days = 3\ninterval_days = 6\n";
const SUPPLY_OF_C: &str = "base = 4\nfloor_days = 10\ninterval_days = 9\n";
const AFTER_1: &str = "# The limit that tells the supply to wait (decision 0248, rule 1).\n[[command]]\nday = 1\nside = \"allied\"\nkind = \"set_limit\"\nlimit = \"after\"\nintent = 2\nother_intent = 1\n";
const NOT_BEFORE_8: &str = "[[command]]\nday = 1\nside = \"allied\"\nkind = \"set_limit\"\nlimit = \"not_before\"\nintent = 2\nfrom_day = 8\n";
const WAIT_FOR_2: &str = "[[command]]\nday = 1\nside = \"allied\"\nkind = \"set_limit\"\nlimit = \"wait_for\"\nintent = 2\ntask_force = 2\n";
const LAUNCH_GIVEN: &str = "leave = \"launch\"\ngiven = true\n";
const LAUNCH_WITHHELD: &str = "leave = \"launch\"\ngiven = false\n";
const PREPARE_GIVEN: &str = "leave = \"prepare\"\ngiven = true\n";
const PREPARE_WITHHELD: &str = "leave = \"prepare\"\ngiven = false\n";

/// His supply order with no wait, and a hold of base 2 with the same forces
/// limit, each as intent 2.
const OWN_SUPPLY: &str = "[[command]]\nday = 1\nside = \"allied\"\nkind = \"set_intent\"\nintent = 2\nintent_kind = \"keep_supplied\"\nbase = 2\nfloor_days = 3\ninterval_days = 6\n\n[[command]]\nday = 1\nside = \"allied\"\nkind = \"set_limit\"\nlimit = \"forces\"\nintent = 2\ntask_forces = [3]\nsource = 1\n\n";
const HOLD_AS_2: &str = "[[command]]\nday = 1\nside = \"allied\"\nkind = \"set_intent\"\nintent = 2\nintent_kind = \"hold\"\nbase = 2\n\n[[command]]\nday = 1\nside = \"allied\"\nkind = \"set_limit\"\nlimit = \"forces\"\nintent = 2\ntask_forces = [3]\nsource = 1\n\n";

fn base_c(side: &str, supply_t: u32) -> String {
    format!("[[base]]\nid = 4\nname = \"Placeholder base C\"\nside = \"{side}\"\nq = 0\nr = 6\nsupply_t = {supply_t}\nfuel_t = 0\n\n")
}

const UNIT_3_AT_C: &str = "[[land_unit]]\nid = 3\nname = \"Placeholder Third\"\nside = \"allied\"\nmen = 600\nq = 0\nr = 6\n\n";
const UNIT_3_AT_A: &str = "[[land_unit]]\nid = 3\nname = \"Placeholder Third\"\nside = \"allied\"\nmen = 600\nq = 0\nr = 0\n\n";
const FORCE_2_ENTERS_8: &str = "[[task_force]]\nid = 2\nname = \"Placeholder cruiser force 2\"\nside = \"allied\"\nq = 0\nr = 0\nmission = \"surface_combat\"\nenters = 8\n\n[[ship]]\nid = 3\nname = \"Placeholder cruiser 3\"\nclass = 1\nside = \"allied\"\nfuel_t = 2000\ntask_force = 2\n\n";
const FORCE_5: &str = "[[task_force]]\nid = 5\nname = \"Placeholder transport force 5\"\nside = \"allied\"\nat_base = 1\nmission = \"transport\"\n\n[[ship]]\nid = 5\nname = \"Placeholder troop transport 5\"\nclass = 10\nside = \"allied\"\nfuel_t = 1000\ntask_force = 5\n\n";
const ISLAND: &str = "[[island]]\nnumber = 1\nname = \"Placeholder island\"\nplaces = [{ base = 4 }, { base = 2 }]\n\n";
/// A Japanese base at C that is not on the Allied map, with men at it.
const HIDDEN_BASE_6: &str = "[[base]]\nid = 6\nname = \"Placeholder hidden base C\"\nside = \"japanese\"\nq = 0\nr = 6\nsupply_t = 500\nfuel_t = 0\non_map = false\n\n";
const JAPANESE_UNIT_8_AT_C: &str = "[[land_unit]]\nid = 8\nname = \"Placeholder Japanese Eighth\"\nside = \"japanese\"\nmen = 600\nq = 0\nr = 6\n\n";
const JAPANESE_FORCE_9: &str = "[[task_force]]\nid = 9\nname = \"Placeholder Japanese transport force 9\"\nside = \"japanese\"\nq = 4\nr = 2\nmission = \"transport\"\n\n[[ship]]\nid = 9\nname = \"Placeholder troop transport 9\"\nclass = 10\nside = \"japanese\"\nfuel_t = 1000\ntask_force = 9\n\n";
const JAPANESE_UNIT_9_ABOARD: &str = "[[land_unit]]\nid = 9\nname = \"Placeholder Japanese Ninth\"\nside = \"japanese\"\nmen = 600\ntask_force = 9\nposture = \"attack\"\n\n";
/// The commander holds task force 1 and takes unit 1 off B himself; the
/// Japanese land on day 4.
const LOST_ORDERS: &str = "\n[[command]]\nday = 1\nside = \"allied\"\nkind = \"hold\"\ntask_force = 1\n\n[[order]]\nday = 2\nside = \"allied\"\ntask_force = 1\nkind = \"load\"\nunit = 1\ncargo = \"none\"\n\n[[order]]\nday = 3\nside = \"allied\"\ntask_force = 1\nkind = \"set_route\"\nwaypoints = [[0, 0]]\n\n[[order]]\nday = 4\nside = \"japanese\"\ntask_force = 9\nkind = \"set_route\"\nwaypoints = [[4, 0]]\n\n[[order]]\nday = 4\nside = \"japanese\"\ntask_force = 9\nkind = \"unload\"\n";

fn set_limit(day: u32, body: &str) -> String {
    command_table(day, &format!("kind = \"set_limit\"\n{body}"))
}

fn approve(day: u32, plan: u32) -> String {
    command_table(day, &format!("kind = \"approve\"\nplan = {plan}"))
}

/// Statement 3: the file with intent 2 and its two limits taken out.
fn without_supply() -> String {
    cut(&text(), BEFORE_SUPPLY, AFTER_SUPPLY, "")
}

/// Variant 7: intent 2 with no wait.
fn without_after() -> String {
    changed(&text(), AFTER_1, "")
}

/// Variant 8: base 4 at C, the side's, with unit 3, and intent 2 for it.
fn base_of_the_sides(wait: bool) -> String {
    let t = at(&text(), "bases", &base_c("allied", 30));
    let t = at(&t, "units", UNIT_3_AT_C);
    let t = changed(&t, SUPPLY_OF_B, SUPPLY_OF_C);
    if wait {
        t
    } else {
        changed(&t, AFTER_1, "")
    }
}

/// Variant 9: "not before day 8", or "wait for task force 2", which enters
/// on day 8, in the "after"'s place.
fn not_before_8() -> String {
    changed(&text(), AFTER_1, NOT_BEFORE_8)
}

fn wait_for_2() -> String {
    changed(
        &at(&text(), "forces", FORCE_2_ENTERS_8),
        AFTER_1,
        WAIT_FOR_2,
    )
}

/// Variant 11: leave to launch withheld, and the commander's own approval
/// of plan 1 on day 2.
fn launch_withheld(t: &str) -> String {
    at(
        &changed(t, LAUNCH_GIVEN, LAUNCH_WITHHELD),
        "orders",
        &approve(2, 1),
    )
}

/// Variant 13, a staff's supply: the island of C, the side's, and B.
fn island(not_before: bool) -> String {
    let t = at(
        &text(),
        "bases",
        &format!("{}{ISLAND}", base_c("allied", 12)),
    );
    let t = at(&t, "units", UNIT_3_AT_C);
    let t = cut(&t, INTENT_1, AFTER_SUPPLY, "");
    let mut order = command_table(
        1,
        "kind = \"set_intent\"\nintent = 1\nintent_kind = \"control_island\"\nisland = 1",
    );
    if not_before {
        order.push_str(&set_limit(
            1,
            "limit = \"not_before\"\nintent = 1\nfrom_day = 8",
        ));
    }
    at(&t, "after the supply", &order)
}

/// Variant 13, a take that waits on a take: intent 3, take the place at C,
/// and "after intent 3" on intent 1.
fn take_on_take() -> String {
    let t = at(&text(), "bases", &base_c("japanese", 0));
    let t = at(&t, "forces", FORCE_5);
    let t = at(&t, "units", UNIT_3_AT_A);
    let more = format!(
        "{}{}{}",
        command_table(
            1,
            "kind = \"set_intent\"\nintent = 3\nintent_kind = \"take_place\"\nhex = [0, 6]"
        ),
        set_limit(
            1,
            "limit = \"forces\"\nintent = 3\ntask_forces = [5]\nland_units = [3]\nsource = 1"
        ),
        set_limit(1, "limit = \"after\"\nintent = 1\nother_intent = 3"),
    );
    at(&t, "after the supply", &more)
}

/// Variant 13, beside a hold: intent 5, hold base 2, with base 1 as its
/// source.
fn beside_a_hold(t: &str) -> String {
    let hold = format!(
        "{}{}",
        command_table(
            1,
            "kind = \"set_intent\"\nintent = 5\nintent_kind = \"hold\"\nbase = 2"
        ),
        set_limit(1, "limit = \"forces\"\nintent = 5\nsource = 1"),
    );
    at(t, "orders", &hold)
}

/// Variant 14: base 2 the side's at the start and lost at the end of day 4,
/// with `order` (his supply, or a hold) as intent 2.
fn base_lost(order: &str) -> String {
    let t = changed(
        &text(),
        "name = \"Placeholder airfield B\"\nside = \"japanese\"\nq = 4\nr = 0\nsupply_t = 0\n",
        "name = \"Placeholder airfield B\"\nside = \"allied\"\nq = 4\nr = 0\nsupply_t = 100\n",
    );
    let t = changed(
        &t,
        "name = \"Placeholder transport force 1\"\nside = \"allied\"\nat_base = 1\n",
        "name = \"Placeholder transport force 1\"\nside = \"allied\"\nat_base = 2\n",
    );
    let t = changed(
        &t,
        "name = \"Placeholder First\"\nside = \"allied\"\nmen = 600\nq = 0\nr = 0\n",
        "name = \"Placeholder First\"\nside = \"allied\"\nmen = 600\nq = 4\nr = 0\n",
    );
    let t = at(&t, "forces", JAPANESE_FORCE_9);
    let t = at(&t, "units", JAPANESE_UNIT_9_ABOARD);
    let t = cut(&t, INTENT_1, AFTER_SUPPLY, order);
    at(&t, "orders", LOST_ORDERS)
}

/// Statement 15: the main game in a world with a Japanese base at C that is
/// not on the Allied map, and men at it.
fn second_world() -> String {
    at(
        &at(&text(), "bases", HIDDEN_BASE_6),
        "units",
        JAPANESE_UNIT_8_AT_C,
    )
}

// ---------------------------------------------------------------- The harness

/// What the Allied side's morning holds at the staff's moment
/// (`Moment::Orders`: the commander's commands taken in, before the staff
/// is asked).
#[derive(Clone, PartialEq, Debug)]
struct Morning {
    state: CommandState,
    orders: Vec<PlanOrder>,
    /// The stock and the planned use of the side at B and at C, where it
    /// holds a base there.
    reading: BTreeMap<(i32, i32), (Fixed, Fixed)>,
    /// For each intent of the commander's in force, the waits read up its
    /// tree that are unmet, worked here from the side's view.
    unmet: BTreeMap<u32, Vec<String>>,
}

/// The waits read up the tree of `id` that are unmet this morning, worked
/// by the test from the side's view (decision 0248, rule 3).
fn unmet_waits(view: &SideView<'_>, id: IntentId) -> Vec<String> {
    let state = view.command_state();
    let today = view.day() + 1;
    let waits = state.waits_read_up(id);
    let source = state
        .intents
        .get(&id)
        .and_then(|i| i.limits.forces.as_ref())
        .and_then(|f| f.source)
        .and_then(|s| view.bases().find(|b| b.id == s))
        .map(|b| b.hex);
    let mut out = Vec::new();
    if let Some((day, _)) = waits.not_before {
        if today < day {
            out.push(format!("not before day {day}"));
        }
    }
    for (awaited, _) in &waits.wait_for {
        let met = match awaited {
            Awaited::TaskForce(force) => {
                view.may_use(EntityRef::TaskForce(*force))
                    && view.task_forces().any(|f| {
                        f.id == *force && Some(f.from_hex) == source && f.toward_hex.is_none()
                    })
            }
            Awaited::LandUnit(unit) => {
                view.may_use(EntityRef::LandUnit(*unit))
                    && view
                        .land_units()
                        .any(|u| u.id == *unit && u.men_ashore > 0 && u.hex == source)
            }
        };
        if !met {
            out.push(format!("wait for {awaited}"));
        }
    }
    for (other, _) in &waits.after {
        let ours = match state.intents.get(other).map(|i| i.kind) {
            Some(IntentKind::TakePlace { hex, .. }) => {
                view.bases().any(|b| b.hex == hex) && !view.enemy_bases().any(|b| b.hex == hex)
            }
            _ => false,
        };
        if !ours {
            out.push(format!("after {other}"));
        }
    }
    out
}

fn morning_of(view: SideView<'_>) -> Morning {
    let state = view.command_state().clone();
    let reading = [B, C]
        .into_iter()
        .filter_map(|hex| {
            view.days_of_supply(hex)
                .map(|d| ((hex.q, hex.r), (d.stock_t, d.planned_use.total_t())))
        })
        .collect();
    let unmet = state
        .intents_in_force()
        .filter(|i| i.maker == Maker::Commander)
        .map(|i| (i.id.raw(), unmet_waits(&view, i.id)))
        .collect();
    Morning {
        orders: SupplyStaff.plan_orders(view),
        state,
        reading,
        unmet,
    }
}

/// A game played to its end with both sides' staffs.
struct Game {
    /// What each side's staff handed in, by day, in the form
    /// `common::played::rebuilt` reads.
    handed: BTreeMap<Side, BTreeMap<u32, StaffDecisions>>,
    /// `[0]` the start, `[d]` after day `d`.
    truth: Vec<TruthState>,
    mornings: BTreeMap<u32, Morning>,
    events: Vec<Event>,
    hashes: Vec<u64>,
}

fn play(text: &str) -> Game {
    play_on(load(text), BTreeMap::new(), Vec::new(), BTreeMap::new())
}

/// Plays `scenario` on from where it stands, with what went before.
fn play_on(
    mut scenario: Scenario,
    mut handed: BTreeMap<Side, BTreeMap<u32, StaffDecisions>>,
    mut truth: Vec<TruthState>,
    mut mornings: BTreeMap<u32, Morning>,
) -> Game {
    let held = staffs();
    if truth.is_empty() {
        truth.push(scenario.world.umpire().clone());
    }
    loop {
        let day = scenario.world.day() + 1;
        let mut morning = None;
        let summary = scenario
            .next_day_watched(as_staffs(&held), &mut |world, moment| {
                if let Moment::Orders { .. } = moment {
                    morning = Some(morning_of(world.side_view(Side::Allied)));
                }
            })
            .expect("a day resolves");
        if summary.is_none() {
            break;
        }
        for side in Side::ALL {
            let of = scenario
                .world
                .staff_handed_in()
                .get(&side)
                .cloned()
                .unwrap_or_default();
            handed.entry(side).or_default().insert(day, of);
        }
        mornings.insert(day, morning.expect("the staff's moment was passed"));
        truth.push(scenario.world.umpire().clone());
    }
    Game {
        handed,
        truth,
        mornings,
        events: scenario.world.events().iter().cloned().collect(),
        hashes: scenario.world.day_hashes().to_vec(),
    }
}

/// An order of the staff, plainly, with the task force or unit it is for.
#[derive(Clone, PartialEq, Eq, Debug)]
enum Given {
    Landing(u32, Hex, Vec<u32>),
    /// The force, the weight and the level.
    LoadTo(u32, Fixed, Option<Fixed>),
    Attack(u32),
    Defend(u32),
    LoadUnit(u32, u32),
    Route(u32, Vec<Hex>, Vec<Hex>),
    Unload(u32),
    Other(String),
}

fn given(o: &StaffOrder) -> Given {
    match &o.kind {
        OrderKind::TaskForce {
            target,
            order: TaskForceOrder::PrepareLanding { hex, roster },
        } => Given::Landing(target.raw(), *hex, roster.iter().map(|u| u.raw()).collect()),
        OrderKind::TaskForce {
            target,
            order:
                TaskForceOrder::LoadTo {
                    cargo: Cargo::Supply,
                    weight_t,
                    each_t,
                },
        } => Given::LoadTo(target.raw(), *weight_t, *each_t),
        OrderKind::LandUnit {
            target,
            order:
                LandUnitOrder::SetPosture {
                    posture,
                    when_spent: None,
                },
        } if *posture == Posture::Attack => Given::Attack(target.raw()),
        OrderKind::LandUnit {
            target,
            order:
                LandUnitOrder::SetPosture {
                    posture,
                    when_spent: None,
                },
        } if *posture == Posture::Defend => Given::Defend(target.raw()),
        OrderKind::TaskForce {
            target,
            order: TaskForceOrder::LoadUnit { unit, cargo: None },
        } => Given::LoadUnit(target.raw(), unit.raw()),
        OrderKind::TaskForce {
            target,
            order:
                TaskForceOrder::SetRoute {
                    waypoints,
                    act_at,
                    stand_at,
                },
        } if stand_at.is_empty() => Given::Route(
            target.raw(),
            waypoints.clone(),
            act_at.iter().copied().collect(),
        ),
        OrderKind::TaskForce {
            target,
            order: TaskForceOrder::Unload,
        } => Given::Unload(target.raw()),
        other => Given::Other(format!("{other:?}")),
    }
}

impl Given {
    /// The task force the order is to, if it is to one.
    fn force(&self) -> Option<u32> {
        match self {
            Given::Landing(f, ..)
            | Given::LoadTo(f, ..)
            | Given::LoadUnit(f, _)
            | Given::Route(f, ..)
            | Given::Unload(f) => Some(*f),
            _ => None,
        }
    }

    /// Whether it is to task force 1 or to unit 1 or 2: the landing's.
    fn of_the_landing(&self) -> bool {
        match self {
            Given::Attack(u) | Given::Defend(u) => *u == 1 || *u == 2,
            other => other.force() == Some(1),
        }
    }
}

/// A staff command, plainly.
#[derive(Clone, PartialEq, Eq, Debug)]
enum Cmd {
    Approve(u32),
    /// The plan, the load, the ships, and the days: load, sail, arrive, free.
    AddRun(u32, Fixed, Vec<u32>, [u32; 4]),
    /// The plan, the ships, and the days from and to.
    Commit(u32, Vec<u32>, u32, u32),
    Free(u32, Vec<u32>),
    /// The plan, the run, and the days: load, sail, arrive, free.
    Time(u32, u32, [u32; 4]),
    Failed(u32),
    Complete(u32),
    /// The parent and the kind.
    Form(u32, IntentKind),
    /// A forces limit of the staff's on an intent, with its land units.
    Limit(u32, Vec<u32>),
    Other(String),
}

fn raw(ships: &BTreeSet<ShipId>) -> Vec<u32> {
    ships.iter().map(|s| s.raw()).collect()
}

fn cmd(c: &CommandKind) -> Cmd {
    match c {
        CommandKind::Approve { plan } => Cmd::Approve(plan.raw()),
        CommandKind::AddRun { plan, run } => Cmd::AddRun(
            plan.raw(),
            run.load_t,
            raw(&run.ships),
            [run.days.load, run.days.sail, run.days.arrive, run.days.free],
        ),
        CommandKind::CommitShips {
            plan,
            ships,
            from_day,
            to_day,
            ..
        } => Cmd::Commit(plan.raw(), raw(ships), *from_day, *to_day),
        CommandKind::FreeShips { plan, ships } => Cmd::Free(plan.raw(), raw(ships)),
        CommandKind::TimeRun { plan, run, days } => Cmd::Time(
            plan.raw(),
            *run,
            [days.load, days.sail, days.arrive, days.free],
        ),
        CommandKind::MarkPlan { plan, outcome } => match outcome {
            PlanOutcome::Failed => Cmd::Failed(plan.raw()),
            PlanOutcome::Complete => Cmd::Complete(plan.raw()),
        },
        CommandKind::FormIntent { parent, kind } => Cmd::Form(parent.raw(), *kind),
        CommandKind::SetLimit(Limit::Forces { intent, limit }) => Cmd::Limit(
            intent.raw(),
            limit.land_units.iter().map(|u| u.raw()).collect(),
        ),
        other => Cmd::Other(format!("{other:?}")),
    }
}

impl Cmd {
    /// The plan the command names, if it names one.
    fn plan(&self) -> Option<u32> {
        match self {
            Cmd::Approve(p)
            | Cmd::AddRun(p, ..)
            | Cmd::Commit(p, ..)
            | Cmd::Free(p, _)
            | Cmd::Time(p, ..)
            | Cmd::Failed(p)
            | Cmd::Complete(p) => Some(*p),
            _ => None,
        }
    }
}

fn not_met(thing: WaitedFor, expected_day: Option<u32>) -> Waited {
    Waited {
        thing,
        met: false,
        expected_day,
    }
}

impl Game {
    fn days(&self) -> u32 {
        self.truth.len() as u32 - 1
    }

    fn allied(&self, day: u32) -> &StaffDecisions {
        &self.handed[&Side::Allied][&day]
    }

    fn orders(&self, day: u32) -> Vec<Given> {
        self.allied(day).orders.iter().map(given).collect()
    }

    /// The orders of `day` to task force `force`.
    fn orders_to(&self, day: u32, force: u32) -> Vec<Given> {
        self.orders(day)
            .into_iter()
            .filter(|g| g.force() == Some(force))
            .collect()
    }

    /// Every order to task force `force`, with its day.
    fn all_orders_to(&self, force: u32) -> Vec<(u32, Given)> {
        (1..=self.days())
            .flat_map(|d| self.orders_to(d, force).into_iter().map(move |g| (d, g)))
            .collect()
    }

    /// The orders of the landing: to task force 1 and to units 1 and 2.
    fn landing_orders(&self) -> Vec<(u32, Given)> {
        (1..=self.days())
            .flat_map(|d| {
                self.orders(d)
                    .into_iter()
                    .filter(Given::of_the_landing)
                    .map(move |g| (d, g))
            })
            .collect()
    }

    fn commands(&self, day: u32) -> Vec<Cmd> {
        self.allied(day)
            .commands
            .iter()
            .map(|c| cmd(&c.kind))
            .collect()
    }

    /// The staff's commands of `day` that name `plan`.
    fn commands_of(&self, day: u32, plan: u32) -> Vec<Cmd> {
        self.commands(day)
            .into_iter()
            .filter(|c| c.plan() == Some(plan))
            .collect()
    }

    /// Every staff command that names `plan`, with its day.
    fn all_commands_of(&self, plan: u32) -> Vec<(u32, Cmd)> {
        (1..=self.days())
            .flat_map(|d| self.commands_of(d, plan).into_iter().map(move |c| (d, c)))
            .collect()
    }

    /// Every `add_run` of the game, with its day.
    fn runs_added(&self) -> Vec<(u32, Cmd)> {
        (1..=self.days())
            .flat_map(|d| {
                self.commands(d)
                    .into_iter()
                    .filter(|c| matches!(c, Cmd::AddRun(..)))
                    .map(move |c| (d, c))
            })
            .collect()
    }

    /// Every sub-intent the staff formed, with its day, parent and kind.
    fn formed(&self) -> Vec<(u32, u32, IntentKind)> {
        (1..=self.days())
            .flat_map(|d| {
                self.commands(d).into_iter().filter_map(move |c| match c {
                    Cmd::Form(parent, kind) => Some((d, parent, kind)),
                    _ => None,
                })
            })
            .collect()
    }

    /// The number the engine gave the `nth` intent the staff formed on
    /// `day`, in the order of its `form_intent` commands.
    fn formed_number(&self, day: u32, nth: usize) -> u32 {
        self.events
            .iter()
            .filter_map(|e| match &e.kind {
                EventKind::IntentFormed {
                    side: Side::Allied,
                    intent,
                    ..
                } if e.day == day => Some(intent.raw()),
                _ => None,
            })
            .nth(nth)
            .expect("an intent formed")
    }

    /// The notices for `plan`, each with its day.
    fn notices(&self, plan: u32) -> Vec<(u32, NoticeKind)> {
        (1..=self.days())
            .flat_map(|d| {
                self.allied(d)
                    .notices
                    .iter()
                    .filter(move |nt| nt.plan.raw() == plan)
                    .map(move |nt| (d, nt.kind))
            })
            .collect()
    }

    /// The no-order reasons of `day` serving intent `of`.
    fn reasons(&self, day: u32, of: u32) -> Vec<String> {
        self.allied(day)
            .no_orders
            .iter()
            .filter(|r| r.serves.intent == Some(intent(of)))
            .map(text_of)
            .collect()
    }

    /// The one no-order reason of `day` serving intent `of`.
    fn reason(&self, day: u32, of: u32) -> String {
        let reasons = self.reasons(day, of);
        assert_eq!(reasons.len(), 1, "day {day}, intent {of}: {reasons:?}");
        reasons[0].clone()
    }

    /// The plan's state as the morning of `day` finds it.
    fn plan_state(&self, day: u32, plan: u32) -> PlanState {
        self.mornings[&day].state.plans[&PlanId::new(plan)].state
    }

    /// The changes of the plan's state, each with its day.
    fn plan_changes(&self, plan: u32) -> Vec<(u32, PlanState)> {
        self.events
            .iter()
            .filter_map(|e| match &e.kind {
                EventKind::PlanStateChanged {
                    side: Side::Allied,
                    plan: p,
                    to,
                    ..
                } if p.raw() == plan => Some((e.day, *to)),
                _ => None,
            })
            .collect()
    }

    fn plan_order(&self, day: u32, of: u32) -> &PlanOrder {
        self.mornings[&day]
            .orders
            .iter()
            .find(|o| o.intent.raw() == of)
            .unwrap_or_else(|| panic!("an order for intent {of} on morning {day}"))
    }

    fn supply(&self, day: u32, b: u32) -> Fixed {
        self.truth[day as usize].bases[&BaseId::new(b)].supply_t
    }

    /// The supply of base `b` after each day from `from` to the end.
    fn supply_from(&self, from: u32, b: u32) -> Vec<Fixed> {
        (from..=self.days()).map(|d| self.supply(d, b)).collect()
    }

    fn side_of(&self, day: u32, b: u32) -> Side {
        self.truth[day as usize].bases[&BaseId::new(b)].side
    }

    fn ship(&self, day: u32, s: u32) -> &sim_core::state::Ship {
        &self.truth[day as usize].ships[&ShipId::new(s)]
    }

    fn changed_side_day(&self, b: u32) -> Option<u32> {
        self.events.iter().find_map(|e| match &e.kind {
            EventKind::BaseChangedSide { base, .. } if base.raw() == b => Some(e.day),
            _ => None,
        })
    }

    /// Where the force arrived or halted, with the hour.
    fn arrivals(&self, force: u32) -> Vec<(Hex, Fixed)> {
        self.events
            .iter()
            .filter_map(|e| match &e.kind {
                EventKind::TaskForceArrived {
                    task_force,
                    hex,
                    elapsed_hours,
                }
                | EventKind::TaskForceHalted {
                    task_force,
                    hex,
                    elapsed_hours,
                    ..
                } if task_force.raw() == force => Some((*hex, *elapsed_hours)),
                _ => None,
            })
            .collect()
    }

    fn unloading_complete(&self, force: u32) -> Vec<(u32, Fixed)> {
        self.events
            .iter()
            .filter_map(|e| match &e.kind {
                EventKind::UnloadingComplete {
                    task_force,
                    base,
                    elapsed_hours,
                } if task_force.raw() == force => Some((base.raw(), *elapsed_hours)),
                _ => None,
            })
            .collect()
    }

    fn landed(&self, units: &[u32]) -> Vec<(u32, Pulse, u32, u32)> {
        self.events
            .iter()
            .filter_map(|e| match &e.kind {
                EventKind::MenLanded { unit, men, .. } if units.contains(&unit.raw()) => {
                    Some((e.day, e.pulse?, unit.raw(), *men))
                }
                _ => None,
            })
            .collect()
    }

    /// The nights the side's men at `hex` were charged: the day, the men,
    /// the men fed and the men unfed.
    fn fed_at(&self, hex: Hex) -> Vec<(u32, u32, u32, u32)> {
        self.events
            .iter()
            .filter_map(|e| match &e.kind {
                EventKind::MenFed {
                    side: Side::Allied,
                    hex: at,
                    men,
                    fed,
                    unfed,
                    ..
                } if *at == hex => Some((e.day, *men, *fed, *unfed)),
                _ => None,
            })
            .collect()
    }

    fn nobody_unfed(&self) -> bool {
        !self.events.iter().any(|e| {
            matches!(
                &e.kind,
                EventKind::MenFed { unfed, .. } if *unfed > 0
            )
        })
    }

    /// The commands refused, each with its day, the command and the reason.
    fn refusals(&self) -> Vec<(u32, CommandKind, CommandRefusal)> {
        self.events
            .iter()
            .filter_map(|e| match &e.kind {
                EventKind::CommandRefused {
                    command, reason, ..
                } => Some((e.day, command.clone(), *reason)),
                _ => None,
            })
            .collect()
    }

    /// Nothing the commander or the staff said was refused.
    fn nothing_refused(&self) {
        let refused: Vec<&Event> = self
            .events
            .iter()
            .filter(|e| {
                matches!(
                    e.kind,
                    EventKind::OrderRejected { .. } | EventKind::CommandRefused { .. }
                )
            })
            .collect();
        assert!(refused.is_empty(), "{refused:?}");
    }
}

fn main_game() -> &'static Game {
    static GAME: OnceLock<Game> = OnceLock::new();
    GAME.get_or_init(|| play(&text()))
}

/// The game with no intent 2 in the file.
fn landing_alone() -> &'static Game {
    static GAME: OnceLock<Game> = OnceLock::new();
    GAME.get_or_init(|| play(&without_supply()))
}

fn landing_kind() -> IntentKind {
    IntentKind::ReadyLanding {
        force: TaskForceId::new(1),
        hex: B,
        by_day: None,
    }
}

/// The landing's orders, by day: scenario 81's case "no limit".
fn the_landing() -> Vec<(u32, Given)> {
    vec![
        (1, Given::Landing(1, B, vec![1, 2])),
        (2, Given::LoadTo(1, n(90), None)),
        (3, Given::Attack(1)),
        (3, Given::LoadUnit(1, 1)),
        (4, Given::Attack(2)),
        (4, Given::LoadUnit(1, 2)),
        (5, Given::Route(1, vec![B, A], vec![B])),
        (5, Given::Unload(1)),
    ]
}

/// The first run for base 2, as the main game adds it on day 6.
fn run_of_50() -> Cmd {
    Cmd::AddRun(2, n(50), vec![4], [6, 7, 7, 10])
}

fn route_to(place: Hex) -> Vec<Given> {
    vec![
        Given::Route(3, vec![place, A], vec![place]),
        Given::Unload(3),
    ]
}

/// The supply's first run goes on day 6 as the main game's does: added,
/// loaded, sailed on day 7, and base 2 at 112 t at the end.
fn assert_carried_as_the_main_game(g: &Game) {
    assert_eq!(g.runs_added(), vec![(6, run_of_50())]);
    assert_eq!(
        g.all_orders_to(3),
        vec![
            (6, Given::LoadTo(3, n(50), None)),
            (7, Given::Route(3, vec![B, A], vec![B])),
            (7, Given::Unload(3)),
        ]
    );
    assert_eq!(g.arrivals(3), vec![(B, n(160)), (A, n(184))]);
    assert_eq!(g.supply(9, 2), n(112));
    assert_eq!(g.supply(9, 1), n(839));
}

// ---------------------------------------------------------------- Statement 1

/// Fails until step 1 is built: today intent 2 is refused, "Not your base".
#[test]
fn s1_taken_in_for_a_base_that_is_not_the_sides() {
    let g = main_game();
    g.nothing_refused();
    let state = &g.mornings[&1].state;
    let found = &state.intents[&intent(2)];
    assert!(found.in_force());
    assert_eq!(found.maker, Maker::Commander);
    assert_eq!(
        found.kind,
        IntentKind::KeepSupplied {
            base: BaseId::new(2),
            floor_days: 3,
            interval_days: Some(6),
        }
    );
    assert_eq!(found.limits.after, Some(intent(1)));
    assert_eq!(found.plan, PlanId::new(2));
    assert_eq!(g.plan_state(1, 2), PlanState::Draft);
    assert_eq!(g.side_of(0, 2), Side::Japanese);
    let drafted: Vec<(u32, u32, u32)> = g
        .events
        .iter()
        .filter_map(|e| match &e.kind {
            EventKind::PlanDrafted {
                side: Side::Allied,
                plan,
                intent,
            } => Some((e.day, plan.raw(), intent.raw())),
            _ => None,
        })
        .collect();
    assert_eq!(drafted, vec![(1, 1, 1), (1, 2, 2)]);
}

/// Passes today and must go on passing: rule 7 lets through only a base on
/// the side's map.
#[test]
fn s1_a_base_off_the_map_is_refused_as_one_that_does_not_exist() {
    let t = changed(
        &at(&text(), "bases", HIDDEN_BASE_6),
        "days = 9\n",
        "days = 1\n",
    );
    let more = format!(
        "{}{}",
        command_table(
            1,
            "kind = \"set_intent\"\nintent = 7\nintent_kind = \"keep_supplied\"\nbase = 6\nfloor_days = 3"
        ),
        command_table(
            1,
            "kind = \"set_intent\"\nintent = 8\nintent_kind = \"keep_supplied\"\nbase = 99\nfloor_days = 3"
        ),
    );
    let g = play(&at(&t, "orders", &more));
    let refused: Vec<CommandRefusal> = g
        .refusals()
        .into_iter()
        .filter(|(_, command, _)| {
            matches!(
                command,
                CommandKind::SetIntent { intent: i, .. } if i.raw() == 7 || i.raw() == 8
            )
        })
        .map(|(_, _, reason)| reason)
        .collect();
    assert_eq!(
        refused,
        vec![
            CommandRefusal::NotYourBase(BaseId::new(6)),
            CommandRefusal::NotYourBase(BaseId::new(99)),
        ]
    );
    assert_eq!(
        refused[0].to_string().replace("base:6", "X"),
        refused[1].to_string().replace("base:99", "X")
    );
}

// ---------------------------------------------------------------- Statement 2

/// Fails until step 1 is built.
#[test]
fn s2_it_waits_and_carries_nothing() {
    let g = main_game();
    assert_eq!(g.commands_of(1, 2), vec![Cmd::Approve(2)]);
    assert_eq!(g.plan_changes(2).first(), Some(&(1, PlanState::Preparing)));
    for day in 1..=5 {
        if day > 1 {
            assert_eq!(g.plan_state(day, 2), PlanState::Preparing, "day {day}");
            assert!(g.commands_of(day, 2).is_empty(), "day {day}");
        }
        assert!(g.orders_to(day, 3).is_empty(), "day {day}");
        assert_says(&g.reason(day, 2), &["after intent:1", "base:2"]);
        let aboard = g.ship(day, 4);
        assert_eq!(aboard.supply_t, n(0), "day {day}");
        assert_eq!(aboard.fuel_t, n(1000), "day {day}");
    }
    for day in 1..=6 {
        let committed = &g.mornings[&day].state.commitments;
        assert!(
            committed
                .get(&ShipId::new(4))
                .is_none_or(|list| list.is_empty()),
            "morning {day}"
        );
        assert!(
            g.mornings[&day].state.plans[&PlanId::new(2)]
                .runs
                .is_empty(),
            "morning {day}"
        );
    }
    assert!(g.notices(2).is_empty(), "{:?}", g.notices(2));
    assert!(g.runs_added().iter().all(|(day, _)| *day >= 6));
}

// ---------------------------------------------------------------- Statement 3

/// Passes today and must go on passing: the landing of scenario 81's case
/// "no limit", with intent 2 in the file and without it.
#[test]
fn s3_the_landing_as_it_is_with_no_supply_order() {
    for (name, g) in [("with", main_game()), ("without", landing_alone())] {
        assert_eq!(g.days(), 9, "{name}");
        assert_eq!(g.landing_orders(), the_landing(), "{name}");
        assert_eq!(
            g.all_commands_of(1),
            vec![
                (1, Cmd::Approve(1)),
                (2, Cmd::Approve(1)),
                (6, Cmd::Complete(1)),
            ],
            "{name}"
        );
        assert_eq!(
            g.notices(1),
            vec![(2, NoticeKind::Ready), (6, NoticeKind::Met)],
            "{name}"
        );
        assert_eq!(g.arrivals(1), vec![(B, n(112)), (A, n(148))], "{name}");
        assert_eq!(
            g.landed(&[1, 2]),
            vec![
                (5, Pulse::Morning, 1, 160),
                (5, Pulse::Morning, 2, 160),
                (5, Pulse::Afternoon, 1, 440),
                (5, Pulse::Afternoon, 2, 440),
            ],
            "{name}"
        );
        assert_eq!(g.unloading_complete(1), vec![(2, n(124))], "{name}");
        assert_eq!(g.side_of(4, 2), Side::Japanese, "{name}");
        assert_eq!(g.side_of(5, 2), Side::Allied, "{name}");
        assert_eq!(g.changed_side_day(2), Some(5), "{name}");
        assert_eq!(g.supply(5, 3), n(10), "{name}");
        assert_eq!(g.supply(6, 3), n(4), "{name}");
        for s in [1, 2] {
            assert_eq!(g.ship(9, s).fuel_t, n(968), "{name}, ship {s}");
        }
        assert!(g.nobody_unfed(), "{name}");
        assert!(
            g.formed().contains(&(1, 1, landing_kind())),
            "{name}: {:?}",
            g.formed()
        );
    }
}

/// Fails until step 1 is built, on its first line: the two games agree in
/// everything of intent 1 only where intent 2 is taken in.
#[test]
fn s3_the_landing_is_not_touched_by_the_supply_order() {
    let with = main_game();
    let without = landing_alone();
    with.nothing_refused();
    // The staff's landing is intent 3 with intent 2 in the file, and 2
    // without it.
    assert_eq!(with.formed_number(1, 0), 3);
    assert_eq!(without.formed_number(1, 0), 2);
    assert_eq!(with.landing_orders(), without.landing_orders());
    assert_eq!(with.all_commands_of(1), without.all_commands_of(1));
    assert_eq!(with.notices(1), without.notices(1));
    for day in 1..=9u32 {
        for s in [1, 2] {
            assert_eq!(with.ship(day, s), without.ship(day, s), "day {day}");
        }
        let units = |g: &Game| -> Vec<sim_core::state::LandUnit> {
            g.truth[day as usize].land_units.values().cloned().collect()
        };
        assert_eq!(units(with), units(without), "day {day}");
        // The plan order of intent 1 is as it is today, the number of the
        // task under it aside.
        let order = |g: &Game| {
            let mut o = g.plan_order(day, 1).clone();
            for task in &mut o.tasks {
                task.intent = intent(0);
            }
            o
        };
        assert_eq!(order(with), order(without), "morning {day}");
    }
    // The stocks, to the morning the supply's first run loads at A.
    for day in 1..=5u32 {
        for b in [1, 2] {
            assert_eq!(with.supply(day, b), without.supply(day, b), "day {day}");
        }
    }
    assert_eq!(with.supply(6, 2), n(80));
    assert_eq!(without.supply(6, 2), n(80));
}

// ---------------------------------------------------------------- Statements 4 and 5

/// Fails until step 1 is built.
#[test]
fn s4_it_begins_on_the_first_morning_b_is_the_sides() {
    let g = main_game();
    assert_eq!(g.side_of(5, 2), Side::Allied);
    assert_eq!(g.plan_state(6, 2), PlanState::Preparing);
    assert!(g.mornings[&6].unmet[&2].is_empty());
    assert_eq!(g.mornings[&5].unmet[&2], vec!["after intent:1".to_string()]);
    assert_eq!(g.mornings[&6].reading[&(4, 0)], (n(10), n(6)));
    assert_eq!(
        g.commands_of(6, 2),
        vec![Cmd::Approve(2), run_of_50(), Cmd::Commit(2, vec![4], 6, 9),]
    );
    assert_eq!(
        g.plan_changes(2),
        vec![(1, PlanState::Preparing), (6, PlanState::Released)]
    );
    assert_eq!(g.orders_to(6, 3), vec![Given::LoadTo(3, n(50), None)]);
    assert_eq!(g.ship(6, 4).supply_t, n(50));
}

/// Fails until step 1 is built.
#[test]
fn s5_the_days_and_the_weights() {
    let g = main_game();
    assert_carried_as_the_main_game(g);
    assert_eq!(g.all_commands_of(2).len(), 4, "{:?}", g.all_commands_of(2));
    assert_eq!(g.unloading_complete(3), vec![(2, fx("162.5"))]);
    // The readings at B, stock and use, on the mornings the side holds a
    // base there.
    for day in 1..=5 {
        assert!(g.mornings[&day].reading.is_empty(), "morning {day}");
    }
    let readings = [10, 84, 128, 122];
    for day in 6..=9u32 {
        assert_eq!(
            g.mornings[&day].reading[&(4, 0)],
            (n(readings[(day - 6) as usize]), n(6)),
            "morning {day}"
        );
    }
    // The stocks.
    assert_eq!(
        g.supply_from(1, 1),
        stocks(&[994, 898, 892, 889, 889, 839, 839, 839, 839])
    );
    assert_eq!(
        g.supply_from(1, 2),
        stocks(&[0, 0, 0, 0, 0, 80, 124, 118, 112])
    );
    assert_eq!(g.supply_from(5, 3), stocks(&[10, 4, 4, 4, 4]));
    // The men are fed on every night from the landing to the end.
    assert_eq!(
        g.fed_at(B),
        vec![
            (6, 1200, 1200, 0),
            (7, 1200, 1200, 0),
            (8, 1200, 1200, 0),
            (9, 1200, 1200, 0),
        ]
    );
    assert!(g.nobody_unfed());
    // The ships.
    let cargo_ship = g.ship(9, 4);
    assert_eq!(cargo_ship.fuel_t, n(968));
    assert_eq!(cargo_ship.supply_t, n(0));
    assert_eq!(g.ship(7, 4).fuel_t, n(984));
    for day in 8..=9 {
        assert_eq!(g.reasons(day, 2).len(), 1, "day {day}");
    }
    assert!(g.notices(2).is_empty(), "{:?}", g.notices(2));
}

// ---------------------------------------------------------------- Statement 6

/// Fails until step 1 is built.
#[test]
fn s6_the_plan_order_gives_the_wait() {
    let g = main_game();
    for day in 1..=5 {
        let o = g.plan_order(day, 2);
        assert_eq!(o.plan, PlanId::new(2), "morning {day}");
        assert_eq!(
            o.plan_state,
            if day == 1 {
                PlanState::Draft
            } else {
                PlanState::Preparing
            },
            "morning {day}"
        );
        assert_eq!(
            o.waits_for,
            vec![not_met(WaitedFor::Intent(intent(1)), None)],
            "morning {day}"
        );
    }
    let o = g.plan_order(7, 2);
    assert_eq!(o.plan_state, PlanState::Released);
    assert!(o.waits_for.is_empty(), "{:?}", o.waits_for);
}

// ---------------------------------------------------------------- Variant 7

/// Fails until step 1 is built.
#[test]
fn v7_without_the_after_the_base_itself_holds_the_supply() {
    let g = play(&without_after());
    let main = main_game();
    g.nothing_refused();
    assert_eq!(g.commands_of(1, 2), vec![Cmd::Approve(2), Cmd::Approve(2)]);
    assert_eq!(
        g.plan_changes(2),
        vec![(1, PlanState::Preparing), (1, PlanState::Released)]
    );
    for day in 1..=5 {
        let reason = g.reason(day, 2);
        assert_says(&reason, &["base:2"]);
        assert!(!reason.contains("after intent:1"), "day {day}: {reason}");
        assert_eq!(g.plan_state(day + 1, 2), PlanState::Released, "day {day}");
    }
    assert!(g.notices(2).is_empty(), "{:?}", g.notices(2));
    // What is carried is the main game's.
    assert_carried_as_the_main_game(&g);
    assert_eq!(g.runs_added(), main.runs_added());
    for day in 1..=9u32 {
        assert_eq!(g.orders(day), main.orders(day), "day {day}");
        for b in [1, 2] {
            assert_eq!(g.supply(day, b), main.supply(day, b), "day {day}");
        }
    }
    assert_eq!(g.supply_from(5, 3), main.supply_from(5, 3));
}

// ---------------------------------------------------------------- Variant 8

/// The first run for base 4, as added on day 1.
fn run_of_30() -> Cmd {
    Cmd::AddRun(2, n(30), vec![4], [1, 2, 2, 5])
}

fn stocks(v: &[i64]) -> Vec<Fixed> {
    v.iter().map(|t| n(*t)).collect()
}

/// Fails until step 1 is built: today the "after" on a supply is refused,
/// and the run sails on day 2.
#[test]
fn v8_a_base_of_the_sides_told_to_wait_loads_and_does_not_sail() {
    let g = play(&base_of_the_sides(true));
    g.nothing_refused();
    assert_eq!(g.mornings[&1].reading[&(0, 6)], (n(30), n(3)));
    assert_eq!(
        g.commands_of(1, 2),
        vec![Cmd::Approve(2), run_of_30(), Cmd::Commit(2, vec![4], 1, 4),]
    );
    assert_eq!(
        g.orders_to(1, 3),
        vec![Given::LoadTo(3, n(30), Some(n(240)))]
    );
    assert_eq!(g.ship(1, 4).supply_t, n(30));
    for day in 2..=5 {
        assert_eq!(g.plan_state(day, 2), PlanState::Preparing, "day {day}");
        assert!(g.commands_of(day, 2).is_empty(), "day {day}");
        assert!(g.orders_to(day, 3).is_empty(), "day {day}");
        assert_says(&g.reason(day, 2), &["after intent:1"]);
        assert_eq!(g.ship(day, 4).supply_t, n(30), "day {day}");
    }
    assert!(g.notices(2).is_empty(), "{:?}", g.notices(2));
    assert_eq!(g.changed_side_day(2), Some(5));
    assert_eq!(
        g.commands_of(6, 2),
        vec![
            Cmd::Approve(2),
            Cmd::Time(2, 1, [1, 6, 6, 9]),
            Cmd::Free(2, vec![4]),
            Cmd::Commit(2, vec![4], 6, 8),
        ]
    );
    assert_eq!(g.orders_to(6, 3), route_to(C));
    assert_eq!(g.runs_added(), vec![(1, run_of_30())]);
    assert_eq!(g.arrivals(3), vec![(C, n(144)), (A, n(180))]);
    assert_eq!(g.unloading_complete(3), vec![(4, fx("145.5"))]);
    assert_eq!(
        g.supply_from(1, 4),
        stocks(&[27, 24, 21, 18, 15, 12, 39, 36, 33])
    );
    assert_eq!(
        g.supply_from(1, 1),
        stocks(&[964, 868, 862, 859, 859, 859, 859, 859, 859])
    );
    assert_eq!(g.ship(9, 4).fuel_t, n(952));
    assert!(g.nobody_unfed());
    // The landing is as the main game's, and forms base 5.
    assert_eq!(g.landing_orders(), the_landing());
    assert_eq!(g.supply(5, 5), n(10));
}

/// Passes today and must go on passing: a supply with no wait, for a base
/// that is the side's.
#[test]
fn v8_without_the_wait_it_sails_four_days_sooner() {
    let g = play(&base_of_the_sides(false));
    g.nothing_refused();
    assert_eq!(
        g.commands_of(1, 2),
        vec![
            Cmd::Approve(2),
            Cmd::Approve(2),
            run_of_30(),
            Cmd::Commit(2, vec![4], 1, 4),
        ]
    );
    assert_eq!(
        g.all_orders_to(3),
        vec![
            (1, Given::LoadTo(3, n(30), Some(n(240)))),
            (2, Given::Route(3, vec![C, A], vec![C])),
            (2, Given::Unload(3)),
        ]
    );
    assert_eq!(g.all_commands_of(2).len(), 4, "{:?}", g.all_commands_of(2));
    assert_eq!(g.arrivals(3), vec![(C, n(48)), (A, n(84))]);
    assert_eq!(g.unloading_complete(3), vec![(4, fx("49.5"))]);
    assert_eq!(
        g.supply_from(1, 4),
        stocks(&[27, 24, 51, 48, 45, 42, 39, 36, 33])
    );
    assert_eq!(g.ship(9, 4).fuel_t, n(952));
    assert!(g.nobody_unfed());
    assert_eq!(g.landing_orders(), the_landing());
}

// ---------------------------------------------------------------- Variant 9

/// What both games of variant 9 carry, and that the plan order of mornings
/// 1 to 7 gives `waited`; `words` are the wait's in the reason.
fn assert_released_on_day_8(g: &Game, waited: Waited, words: &[&str]) {
    g.nothing_refused();
    assert_eq!(g.commands_of(1, 2), vec![Cmd::Approve(2)]);
    for day in 1..=5 {
        let reason = g.reason(day, 2);
        assert_says(&reason, words);
        assert_says(&reason, &["base:2"]);
        assert!(g.orders_to(day, 3).is_empty(), "day {day}");
    }
    // Day 6: the base is the side's and the plan is preparing: the first
    // run is formed and loaded, and does not sail (rule 2).
    assert_eq!(g.plan_state(6, 2), PlanState::Preparing);
    assert_eq!(
        g.commands_of(6, 2),
        vec![run_of_50(), Cmd::Commit(2, vec![4], 6, 9)]
    );
    assert_eq!(g.orders_to(6, 3), vec![Given::LoadTo(3, n(50), None)]);
    // Day 7: loaded and waiting.
    assert!(g.commands_of(7, 2).is_empty());
    assert!(g.orders_to(7, 3).is_empty());
    assert_says(&g.reason(7, 2), words);
    assert_eq!(g.ship(7, 4).supply_t, n(50));
    // Day 8: released, timed again and sent.
    assert_eq!(
        g.commands_of(8, 2),
        vec![
            Cmd::Approve(2),
            Cmd::Time(2, 1, [6, 8, 8, 11]),
            Cmd::Free(2, vec![4]),
            Cmd::Commit(2, vec![4], 8, 10),
        ]
    );
    assert_eq!(g.orders_to(8, 3), route_to(B));
    assert_eq!(
        g.plan_changes(2),
        vec![(1, PlanState::Preparing), (8, PlanState::Released)]
    );
    assert!(g.notices(2).is_empty(), "{:?}", g.notices(2));
    assert_eq!(g.arrivals(3), vec![(B, n(184)), (A, n(208))]);
    assert_eq!(g.unloading_complete(3), vec![(2, fx("186.5"))]);
    assert_eq!(g.supply_from(6, 2), stocks(&[80, 74, 118, 112]));
    assert_eq!(g.supply_from(6, 1), stocks(&[839, 839, 839, 839]));
    assert_eq!(g.ship(9, 4).fuel_t, n(968));
    for day in 1..=7 {
        assert_eq!(
            g.plan_order(day, 2).waits_for,
            vec![waited],
            "morning {day}"
        );
    }
    assert!(g.plan_order(9, 2).waits_for.is_empty());
    assert_eq!(g.landing_orders(), the_landing());
}

/// Fails until step 1 is built.
#[test]
fn v9_not_before_a_day_later_than_the_day_b_is_the_sides() {
    let g = play(&not_before_8());
    assert_released_on_day_8(&g, not_met(WaitedFor::Day(8), Some(8)), &["day 8"]);
}

/// Fails until step 1 is built.
#[test]
fn v9_wait_for_a_task_force_that_enters_on_a_later_day() {
    let g = play(&wait_for_2());
    assert_released_on_day_8(
        &g,
        not_met(
            WaitedFor::Force(Awaited::TaskForce(TaskForceId::new(2))),
            None,
        ),
        &["task_force:2", "day 8"],
    );
    // Task force 2 is waited for and given no order.
    assert!(g.all_orders_to(2).is_empty());
}

// ---------------------------------------------------------------- Variant 10

fn withdrawn_on_day_2() -> String {
    at(
        &text(),
        "orders",
        &command_table(2, "kind = \"withdraw_intent\"\nintent = 1"),
    )
}

/// Fails until step 1 is built.
#[test]
fn v10_a_wait_that_can_never_be_met_is_said_once() {
    let g = play(&withdrawn_on_day_2());
    assert_eq!(g.notices(2), vec![(2, NoticeKind::CannotMeet)]);
    assert_says(
        &g.reason(2, 2),
        &["after intent:1", "intent:1 is withdrawn"],
    );
    for day in 3..=9 {
        assert_says(&g.reason(day, 2), &["after intent:1"]);
        assert!(g.commands_of(day, 2).is_empty(), "day {day}");
        assert_eq!(g.plan_state(day, 2), PlanState::Preparing, "day {day}");
    }
    assert_eq!(g.plan_changes(2), vec![(1, PlanState::Preparing)]);
    assert!(g.runs_added().is_empty());
}

/// Fails until step 1 is built.
#[test]
fn v10_the_limit_cleared_and_it_goes_on_from_that_morning() {
    let cleared = at(
        &withdrawn_on_day_2(),
        "orders",
        &set_limit(4, "limit = \"after\"\nintent = 2"),
    );
    let g = play(&cleared);
    assert_eq!(g.notices(2), vec![(2, NoticeKind::CannotMeet)]);
    assert_eq!(g.commands_of(4, 2), vec![Cmd::Approve(2)]);
    assert_eq!(
        g.plan_changes(2),
        vec![(1, PlanState::Preparing), (4, PlanState::Released)]
    );
    // Nobody takes B now: the supply waits for its base (rule 8).
    for day in 4..=9 {
        let reason = g.reason(day, 2);
        assert_says(&reason, &["base:2"]);
        assert!(!reason.contains("after intent:1"), "day {day}: {reason}");
    }
    assert!(g.runs_added().is_empty());
    assert!(!g
        .all_commands_of(2)
        .iter()
        .any(|(_, c)| *c == Cmd::Failed(2)));
}

// ---------------------------------------------------------------- Variant 11

fn waits_to_launch(g: &Game, plan: u32) -> Vec<u32> {
    g.notices(plan)
        .into_iter()
        .filter(|(_, kind)| *kind == NoticeKind::WaitsForLeave(Leave::Launch))
        .map(|(day, _)| day)
        .collect()
}

/// Fails until step 1 is built.
#[test]
fn v11_leave_to_launch_is_asked_when_the_first_run_is_loaded() {
    let g = play(&launch_withheld(&text()));
    g.nothing_refused();
    assert_eq!(g.landing_orders(), the_landing());
    assert_eq!(g.commands_of(1, 2), vec![Cmd::Approve(2)]);
    assert_eq!(
        g.commands_of(6, 2),
        vec![run_of_50(), Cmd::Commit(2, vec![4], 6, 9)]
    );
    assert_eq!(g.orders_to(6, 3), vec![Given::LoadTo(3, n(50), None)]);
    assert_eq!(waits_to_launch(&g, 2), vec![7, 8, 9]);
    assert_eq!(g.notices(2).len(), 3, "{:?}", g.notices(2));
    assert_eq!(g.plan_changes(2), vec![(1, PlanState::Preparing)]);
    assert_eq!(g.all_orders_to(3).len(), 1);
    assert_eq!(g.ship(9, 4).supply_t, n(50));
    assert_eq!(g.supply(9, 2), n(62));
}

/// Fails until step 1 is built: today the notice is handed in from day 2.
#[test]
fn v11_no_leave_is_asked_for_a_loaded_run_while_the_wait_is_unmet() {
    let g = play(&launch_withheld(&base_of_the_sides(true)));
    g.nothing_refused();
    assert_eq!(
        g.commands_of(1, 2),
        vec![Cmd::Approve(2), run_of_30(), Cmd::Commit(2, vec![4], 1, 4),]
    );
    assert_eq!(waits_to_launch(&g, 2), vec![6, 7, 8, 9]);
    assert_eq!(g.notices(2).len(), 4, "{:?}", g.notices(2));
    assert_eq!(g.plan_changes(2), vec![(1, PlanState::Preparing)]);
    assert_eq!(g.ship(9, 4).supply_t, n(30));
}

/// Fails until step 1 is built.
#[test]
fn v11_his_own_approval_releases_it_and_it_still_waits_for_the_base() {
    let g = play(&at(&launch_withheld(&text()), "orders", &approve(3, 2)));
    g.nothing_refused();
    assert_eq!(
        g.plan_changes(2),
        vec![(1, PlanState::Preparing), (3, PlanState::Released)]
    );
    // The release is his, not the staff's.
    assert_eq!(g.commands_of(3, 2), vec![]);
    assert_eq!(g.mornings[&3].unmet[&2], vec!["after intent:1".to_string()]);
    for day in 3..=5 {
        assert_says(&g.reason(day, 2), &["base:2"]);
    }
    assert_eq!(
        g.commands_of(6, 2),
        vec![run_of_50(), Cmd::Commit(2, vec![4], 6, 9)]
    );
    assert_carried_as_the_main_game(&g);
    assert!(waits_to_launch(&g, 2).is_empty());
}

/// Fails until step 1 is built.
#[test]
fn v11_with_leave_to_prepare_withheld_it_waits_as_any_draft() {
    let t = changed(
        &changed(&text(), LAUNCH_GIVEN, LAUNCH_WITHHELD),
        PREPARE_GIVEN,
        PREPARE_WITHHELD,
    );
    let g = play(&changed(&t, "days = 9\n", "days = 1\n"));
    g.nothing_refused();
    assert_eq!(
        g.notices(2),
        vec![(1, NoticeKind::WaitsForLeave(Leave::Prepare))]
    );
    assert!(g.commands_of(1, 2).is_empty());
    assert!(g.plan_changes(2).is_empty());
}

// ---------------------------------------------------------------- Variant 12

/// Fails until step 1 is built.
#[test]
fn v12_a_wait_set_after_the_release_holds_nothing() {
    let late = at(
        &without_after(),
        "orders",
        &set_limit(3, "limit = \"not_before\"\nintent = 2\nfrom_day = 8"),
    );
    let g = play(&late);
    g.nothing_refused();
    assert_eq!(
        g.mornings[&3].state.intents[&intent(2)].limits.not_before,
        Some(8)
    );
    assert_eq!(
        g.plan_changes(2),
        vec![(1, PlanState::Preparing), (1, PlanState::Released)]
    );
    assert_carried_as_the_main_game(&g);
}

/// A session as `sim-cli` opens one, the Allied seat played, with the
/// scenario's own commands taken in on their days.
fn session_of(text: &str) -> Session {
    let mut scenario = load(text);
    let commands = scenario.scripted_commands().clone();
    scenario.replace_commands(BTreeMap::new());
    let inside = scenario.orders_inside_a_day();
    let script_inside = scenario.scripted_orders_inside_day().clone();
    let name = scenario.name.clone();
    Session::new(
        scenario.world,
        &name,
        scenario.days,
        Seat::Player,
        Seat::Script(BTreeMap::new()),
    )
    .with_staffs(staffs())
    .with_commands(commands)
    .with_orders_inside_a_day(inside, script_inside)
}

fn ask(s: &mut Session, tool: &str, args: Value) -> Value {
    s.call(Side::Allied, tool, &args)
        .unwrap_or_else(|e| panic!("{tool} {args}: {}", e.message))
}

/// Fails until step 1 is built (rule 5: the tool's answer says so).
#[test]
fn v12_the_tools_answer_says_the_limit_holds_nothing() {
    let limit = json!({"limit": "not_before", "intent": 2, "from_day": 8});
    const WORDS: &str = "is released: this limit holds nothing now";
    // Plan 2 released on day 1.
    let mut s = session_of(&without_after());
    ask(&mut s, "end_day", json!({}));
    let a = ask(&mut s, "set_limit", limit.clone());
    assert_eq!(a["status"], "queued", "{a}");
    assert!(a.to_string().contains(WORDS), "{a}");
    // Plan 2 preparing: the limit would hold it, and the answer does not
    // say otherwise.
    let mut s = session_of(&text());
    ask(&mut s, "end_day", json!({}));
    let a = ask(&mut s, "set_limit", limit);
    assert_eq!(a["status"], "queued", "{a}");
    assert!(!a.to_string().contains(WORDS), "{a}");
}

// ---------------------------------------------------------------- Variant 13

/// Restated by the architect when step 2 was built (ruling 6; rule 17): the
/// two refusals step 1 had are lifted, and what rule 17 still refuses is
/// stated beside them.
#[test]
fn v13_a_wait_on_a_hold_and_an_after_naming_a_supply_are_taken_in() {
    let more = format!(
        "{}{}{}{}",
        command_table(
            1,
            "kind = \"set_intent\"\nintent = 5\nintent_kind = \"hold\"\nbase = 1"
        ),
        set_limit(1, "limit = \"not_before\"\nintent = 5\nfrom_day = 3"),
        command_table(
            1,
            "kind = \"set_intent\"\nintent = 6\nintent_kind = \"keep_supplied\"\nbase = 1\nfloor_days = 3"
        ),
        set_limit(1, "limit = \"after\"\nintent = 1\nother_intent = 6"),
    );
    let t = changed(&text(), "days = 9\n", "days = 1\n");
    let taken = at(&t, "orders", &more);
    let g = play(&taken);
    g.nothing_refused();
    let state = &g.mornings[&1].state;
    assert_eq!(state.intents[&intent(5)].limits.not_before, Some(3));
    assert_eq!(state.intents[&intent(1)].limits.after, Some(intent(6)));

    // What rule 17 still refuses: a wait on a kind that is none of the
    // five, and an "after" naming an operation or such a kind.
    let still = format!(
        "{}{}{}{}{}",
        command_table(
            1,
            "kind = \"set_intent\"\nintent = 7\nintent_kind = \"cover\"\nbase = 1"
        ),
        set_limit(1, "limit = \"not_before\"\nintent = 7\nfrom_day = 3"),
        set_limit(1, "limit = \"after\"\nintent = 5\nother_intent = 7"),
        command_table(
            1,
            "kind = \"set_intent\"\nintent = 8\nintent_kind = \"operation\"\nname = \"Placeholder Anvil\""
        ),
        set_limit(1, "limit = \"after\"\nintent = 5\nother_intent = 8"),
    );
    let g = play(&at(&taken, "orders", &still));
    let refused: Vec<(u32, CommandRefusal)> = g
        .refusals()
        .into_iter()
        .map(|(day, _, reason)| (day, reason))
        .collect();
    assert_eq!(
        refused,
        vec![
            (1, CommandRefusal::NoWaitLimitOn(intent(7))),
            (1, CommandRefusal::NotAnEndToWaitFor(intent(7))),
            (1, CommandRefusal::NotAnEndToWaitFor(intent(8))),
        ]
    );
    assert_eq!(
        refused[1].1.to_string(),
        "intent:7 is not an order of the commander's whose end can be waited for"
    );
}

/// The supply the staff forms for base 4 under the island: its number, and
/// its plan's.
fn staffs_supply(g: &Game) -> (u32, u32) {
    let nth = g
        .commands(1)
        .into_iter()
        .filter(|c| matches!(c, Cmd::Form(..)))
        .position(|c| {
            matches!(
                c,
                Cmd::Form(_, IntentKind::KeepSupplied { base, .. }) if base.raw() == 4
            )
        })
        .expect("the staff forms a supply for base 4 on day 1");
    let number = g.formed_number(1, nth);
    let plan = g
        .events
        .iter()
        .find_map(|e| match &e.kind {
            EventKind::PlanDrafted { plan, intent, .. } if intent.raw() == number => {
                Some(plan.raw())
            }
            _ => None,
        })
        .expect("it has a plan of its own");
    (number, plan)
}

/// Passes today and must go on passing: a wait on a supply the staff formed
/// is refused (rule 1).
#[test]
fn v13_refused_a_wait_on_a_supply_the_staff_formed() {
    let t = changed(&island(false), "days = 9\n", "days = 2\n");
    let (number, _) = staffs_supply(&play(&t));
    let told = set_limit(
        2,
        &format!("limit = \"not_before\"\nintent = {number}\nfrom_day = 5"),
    );
    let g = play(&at(&t, "orders", &told));
    let refused: Vec<(u32, CommandRefusal)> = g
        .refusals()
        .into_iter()
        .map(|(day, _, reason)| (day, reason))
        .collect();
    assert_eq!(
        refused,
        vec![(2, CommandRefusal::NoWaitLimitOn(intent(number)))]
    );
}

/// Passes today and must go on passing (rule 1; ruling 3): the island's
/// "not before" holds its landing and not the supply the staff formed.
#[test]
fn v13_a_staffs_supply_reads_no_wait_of_its_island() {
    let plain = play(&island(false));
    let told = play(&island(true));
    let (number, plan) = staffs_supply(&plain);
    assert_eq!(staffs_supply(&told), (number, plan));
    for (name, g) in [("without", &plain), ("with", &told)] {
        assert_eq!(g.mornings[&2].reading[&(0, 6)], (n(9), n(3)), "{name}");
        let of_plan: Vec<(u32, Cmd)> = g
            .all_commands_of(plan)
            .into_iter()
            .filter(|(day, _)| *day <= 7)
            .collect();
        assert_eq!(
            of_plan[..3],
            [
                (2, Cmd::Approve(plan)),
                (2, Cmd::Approve(plan)),
                (2, Cmd::AddRun(plan, n(54), vec![4], [2, 3, 3, 6])),
            ],
            "{name}"
        );
        assert!(
            matches!(
                g.orders_to(2, 3)[..],
                [Given::LoadTo(3, weight, _)] if weight == n(54)
            ),
            "{name}: {:?}",
            g.orders_to(2, 3)
        );
        assert_eq!(g.orders_to(3, 3), route_to(C), "{name}");
    }
    for day in 1..=7 {
        assert_eq!(plain.orders_to(day, 3), told.orders_to(day, 3), "day {day}");
        assert_eq!(
            plain.commands_of(day, plan),
            told.commands_of(day, plan),
            "day {day}"
        );
    }
    // The island's limit holds its landing: the take's plan, drafted when
    // the staff formed it.
    let take_plan = |g: &Game| -> u32 {
        g.events
            .iter()
            .find_map(|e| match &e.kind {
                EventKind::PlanDrafted { plan, intent, .. }
                    if matches!(
                        g.mornings[&2].state.intents[intent].kind,
                        IntentKind::TakePlace { .. }
                    ) =>
                {
                    Some(plan.raw())
                }
                _ => None,
            })
            .expect("the staff's take has a plan")
    };
    let released = |g: &Game| -> Option<u32> {
        g.plan_changes(take_plan(g))
            .into_iter()
            .find(|(_, to)| *to == PlanState::Released)
            .map(|(day, _)| day)
    };
    assert_eq!(released(&plain), Some(2));
    assert_eq!(released(&told), Some(8));
}

fn cannot_meet_days(g: &Game, plan: u32) -> Vec<u32> {
    g.notices(plan)
        .into_iter()
        .filter(|(_, kind)| *kind == NoticeKind::CannotMeet)
        .map(|(day, _)| day)
        .collect()
}

/// Fails until step 1 is built, and until the defect of ruling 7 is mended:
/// today setting intent 1 again on day 4 stops the game.
#[test]
fn v13_after_an_order_whose_plan_was_cancelled_is_never_until_it_is_set_again() {
    let more = format!(
        "{}{}",
        command_table(2, "kind = \"cancel_plan\"\nplan = 1"),
        command_table(
            4,
            "kind = \"set_intent\"\nintent = 1\nintent_kind = \"take_place\"\nhex = [4, 0]"
        ),
    );
    let g = play(&at(&text(), "orders", &more));
    g.nothing_refused();
    assert_eq!(g.days(), 9);
    assert_eq!(cannot_meet_days(&g, 2), vec![2]);
    assert_says(&g.reason(2, 2), &["after intent:1", "cancelled"]);
    assert_says(&g.reason(3, 2), &["after intent:1", "cancelled"]);
    // Set again on day 4: "not yet" from that morning.
    let reason = g.reason(4, 2);
    assert_says(&reason, &["after intent:1", "not yet the side's"]);
    assert!(!reason.contains("cancelled"), "{reason}");
    assert_eq!(g.mornings[&4].unmet[&2], vec!["after intent:1".to_string()]);
    // Never released while B is the enemy's.
    for (day, to) in g.plan_changes(2) {
        if to == PlanState::Released {
            assert_eq!(g.side_of(day - 1, 2), Side::Allied, "day {day}");
        }
    }
}

/// Fails until step 1 is built: the change to a take's wait (rule 4). Today
/// no notice is handed in and the take waits with no word.
#[test]
fn v13_a_take_that_waits_on_a_take_whose_plan_was_cancelled() {
    let g = play(&at(
        &take_on_take(),
        "orders",
        &command_table(2, "kind = \"cancel_plan\"\nplan = 3"),
    ));
    g.nothing_refused();
    assert_eq!(g.plan_changes(3).last(), Some(&(2, PlanState::Cancelled)));
    assert_eq!(cannot_meet_days(&g, 1), vec![2]);
    assert_eq!(g.plan_changes(1), vec![(1, PlanState::Preparing)]);
    // Intent 2's own "after" names intent 1, whose plan stands: not yet.
    assert!(cannot_meet_days(&g, 2).is_empty());
    assert_eq!(g.plan_changes(2), vec![(1, PlanState::Preparing)]);
    assert!(g.runs_added().is_empty());
}

fn supplies_formed(g: &Game) -> Vec<(u32, u32, IntentKind)> {
    g.formed()
        .into_iter()
        .filter(|(_, _, kind)| matches!(kind, IntentKind::KeepSupplied { .. }))
        .collect()
}

/// Fails until step 1 is built (rule 9a).
#[test]
fn v13_beside_a_hold_his_supply_serves_the_place() {
    let g = play(&beside_a_hold(&text()));
    g.nothing_refused();
    assert!(supplies_formed(&g).is_empty(), "{:?}", supplies_formed(&g));
    assert_eq!(g.runs_added(), vec![(6, run_of_50())]);
    assert_eq!(g.orders_to(6, 3), vec![Given::LoadTo(3, n(50), None)]);
    assert_eq!(g.orders_to(7, 3), route_to(B));
}

/// Passes today and must go on passing: with no supply order of his, the
/// hold forms its own on the morning B is the side's.
#[test]
fn v13_with_no_supply_order_the_hold_forms_its_own() {
    let g = play(&beside_a_hold(&without_supply()));
    g.nothing_refused();
    assert_eq!(
        supplies_formed(&g),
        vec![(
            6,
            5,
            IntentKind::KeepSupplied {
                base: BaseId::new(2),
                floor_days: 5,
                interval_days: None,
            }
        )]
    );
}

// ---------------------------------------------------------------- Variant 14

/// The start both games of variant 14 share, and the day base 2 is lost.
fn assert_lost_on_day_4(g: &Game) {
    g.nothing_refused();
    assert_eq!(g.side_of(0, 2), Side::Allied);
    assert_eq!(g.arrivals(9), vec![(B, n(80))]);
    assert_eq!(g.changed_side_day(2), Some(4));
    assert_eq!(g.side_of(3, 2), Side::Allied);
    assert_eq!(g.side_of(4, 2), Side::Japanese);
    assert_eq!(g.arrivals(1), vec![(A, n(64))]);
}

/// Fails until step 1 is built: today plan 1 is marked failed on day 5.
#[test]
fn v14_his_supply_of_a_base_that_is_lost_waits_for_it() {
    let g = play(&base_lost(OWN_SUPPLY));
    assert_lost_on_day_4(&g);
    assert_eq!(
        g.plan_changes(1),
        vec![(1, PlanState::Preparing), (1, PlanState::Released)]
    );
    assert_eq!(
        g.all_commands_of(1),
        vec![(1, Cmd::Approve(1)), (1, Cmd::Approve(1))]
    );
    for day in 5..=9 {
        assert_eq!(g.plan_state(day, 1), PlanState::Released, "day {day}");
        assert_says(&g.reason(day, 2), &["base:2", "wait"]);
    }
    assert!(g.notices(1).is_empty(), "{:?}", g.notices(1));
    assert!(g.runs_added().is_empty());
}

/// Passes today and must go on passing: a supply the staff formed is marked
/// failed where its base is lost (rule 8).
#[test]
fn v14_a_staffs_supply_of_a_base_that_is_lost_is_marked_failed() {
    let g = play(&base_lost(HOLD_AS_2));
    assert_lost_on_day_4(&g);
    assert_eq!(
        supplies_formed(&g),
        vec![(
            1,
            2,
            IntentKind::KeepSupplied {
                base: BaseId::new(2),
                floor_days: 5,
                interval_days: None,
            }
        )]
    );
    assert_eq!(
        g.all_commands_of(1),
        vec![
            (1, Cmd::Approve(1)),
            (1, Cmd::Approve(1)),
            (5, Cmd::Failed(1)),
        ]
    );
    assert_eq!(g.plan_changes(1).last(), Some(&(5, PlanState::Failed)));
}

// ---------------------------------------------------------------- Statement 15

/// Passes today and must go on passing.
#[test]
fn s15_the_same_start_gives_the_same_game() {
    let again = play(&text());
    let main = main_game();
    assert_eq!(again.hashes, main.hashes);
    assert_eq!(again.handed, main.handed);
    assert_eq!(again.mornings, main.mornings);
}

/// Passes today and must go on passing.
#[test]
fn s15_saved_on_day_5_and_resumed() {
    let through = main_game();
    let at_5 = common::played::rebuilt(load(&text()), &through.handed, 5);
    assert_eq!(at_5.world.day_hashes(), &through.hashes[..5]);
    let first: BTreeMap<Side, BTreeMap<u32, StaffDecisions>> = through
        .handed
        .iter()
        .map(|(side, days)| {
            (
                *side,
                days.iter()
                    .filter(|(day, _)| **day <= 5)
                    .map(|(day, of)| (*day, of.clone()))
                    .collect(),
            )
        })
        .collect();
    let resumed = play_on(
        at_5,
        first,
        through.truth[..=5].to_vec(),
        through
            .mornings
            .iter()
            .filter(|(day, _)| **day <= 5)
            .map(|(day, m)| (*day, m.clone()))
            .collect(),
    );
    assert_eq!(resumed.hashes, through.hashes);
    assert_eq!(resumed.handed, through.handed);
    assert_eq!(resumed.mornings, through.mornings);
}

/// Passes today (where intent 2 is refused in both worlds) and must go on
/// passing once it is taken in: nothing the side cannot see moves what its
/// staff hands in.
#[test]
fn s15_two_worlds_that_differ_in_what_the_side_cannot_see() {
    let main = main_game();
    let other = play(&second_world());
    assert_eq!(other.side_of(0, 6), Side::Japanese);
    assert_ne!(other.hashes, main.hashes);
    assert_eq!(other.handed[&Side::Allied], main.handed[&Side::Allied]);
    for day in 1..=9 {
        assert_eq!(
            other.mornings[&day].orders, main.mornings[&day].orders,
            "morning {day}"
        );
        assert_eq!(
            other.mornings[&day].state, main.mornings[&day].state,
            "morning {day}"
        );
    }
}

// ---------------------------------------------------------------- The properties

/// Every game above that plays to its end as the code stands or will.
fn every_game() -> Vec<(&'static str, String)> {
    vec![
        ("the main game", text()),
        ("3, no supply order", without_supply()),
        ("7, without the after", without_after()),
        ("8, told to wait", base_of_the_sides(true)),
        ("8, without the wait", base_of_the_sides(false)),
        ("9, not before", not_before_8()),
        ("9, wait for", wait_for_2()),
        ("10, never", withdrawn_on_day_2()),
        ("11, launch withheld", launch_withheld(&text())),
        (
            "11, launch withheld at C",
            launch_withheld(&base_of_the_sides(true)),
        ),
        ("13, the island", island(false)),
        ("13, the island told to wait", island(true)),
        ("13, a take on a take", take_on_take()),
        ("13, beside a hold", beside_a_hold(&text())),
        ("14, his supply lost", base_lost(OWN_SUPPLY)),
        ("14, a hold's supply lost", base_lost(HOLD_AS_2)),
        ("15, the second world", second_world()),
    ]
}

/// The supply in every base and aboard every ship.
fn tons(truth: &TruthState) -> Fixed {
    let ashore = truth
        .bases
        .values()
        .fold(Fixed::ZERO, |sum, b| sum + b.supply_t);
    truth.ships.values().fold(ashore, |sum, s| sum + s.supply_t)
}

/// The men of `side`, ashore and aboard.
fn men(truth: &TruthState, side: Side) -> u32 {
    let ashore: u32 = truth
        .land_units
        .values()
        .filter(|u| u.side == side)
        .map(|u| u.men_ashore)
        .sum();
    let aboard: u32 = truth
        .ships
        .values()
        .filter(|s| s.side == side)
        .filter_map(|s| s.troops.map(|t| t.men))
        .sum();
    ashore + aboard
}

/// Passes today and must go on passing.
#[test]
fn in_every_game_no_run_is_added_for_a_base_that_is_not_the_sides() {
    for (name, text) in every_game() {
        let g = play(&text);
        for (day, run) in g.runs_added() {
            let Cmd::AddRun(plan, ..) = run else {
                continue;
            };
            let state = &g.mornings[&day].state;
            let base = state
                .intents_in_force()
                .filter(|i| i.plan.raw() == plan)
                .find_map(|i| match i.kind {
                    IntentKind::KeepSupplied { base, .. } => Some(base),
                    _ => None,
                })
                .unwrap_or_else(|| panic!("{name}, day {day}: plan {plan} has a supply"));
            assert_eq!(
                g.truth[(day - 1) as usize].bases[&base].side,
                Side::Allied,
                "{name}, day {day}: {base}"
            );
        }
    }
}

/// Passes today and must go on passing (ruling 5): a take or a supply the
/// commander made is not released by the staff while a wait read up its
/// tree is unmet.
#[test]
fn in_every_game_the_staff_releases_nothing_of_his_that_is_told_to_wait() {
    for (name, text) in every_game() {
        let g = play(&text);
        for day in 1..=g.days() {
            let state = &g.mornings[&day].state;
            let mut approvals: BTreeMap<u32, u32> = BTreeMap::new();
            for c in g.commands(day) {
                if let Cmd::Approve(plan) = c {
                    *approvals.entry(plan).or_default() += 1;
                }
            }
            for (plan, times) in approvals {
                // A plan drafted this morning is the staff's own, for an
                // intent it formed after the morning was read.
                let Some(found) = state.plans.get(&PlanId::new(plan)) else {
                    continue;
                };
                let released = match found.state {
                    PlanState::Draft => times >= 2,
                    PlanState::Preparing => times >= 1,
                    _ => false,
                };
                let owner = &state.intents[&found.intent];
                let his = owner.maker == Maker::Commander
                    && matches!(
                        owner.kind,
                        IntentKind::TakePlace { .. } | IntentKind::KeepSupplied { .. }
                    );
                if released && his {
                    let unmet = &g.mornings[&day].unmet[&owner.id.raw()];
                    assert!(
                        unmet.is_empty(),
                        "{name}, day {day}, plan {plan}: {unmet:?}"
                    );
                }
            }
        }
    }
}

/// Passes today and must go on passing.
#[test]
fn in_every_game_the_men_the_ships_and_the_tons_are_conserved() {
    for (name, text) in every_game() {
        let g = play(&text);
        for day in 1..=g.days() {
            let before = &g.truth[(day - 1) as usize];
            let after = &g.truth[day as usize];
            for side in Side::ALL {
                // A unit that enters on a later day is not in this game.
                assert_eq!(men(after, side), men(before, side), "{name}, day {day}");
            }
            for ship in before.ships.keys() {
                assert!(after.ships.contains_key(ship), "{name}, day {day}: {ship}");
            }
            let gone =
                g.events
                    .iter()
                    .filter(|e| e.day == day)
                    .fold(Fixed::ZERO, |sum, e| match &e.kind {
                        EventKind::BaseSupplySpent { paid_t, .. } => sum + *paid_t,
                        EventKind::BaseChangedSide { supply_lost_t, .. } => sum + *supply_lost_t,
                        _ => sum,
                    });
            assert_eq!(tons(before) - tons(after), gone, "{name}, day {day}");
        }
    }
}
