# 0251: The scale of the 39 days, set and frozen

Status: a plan by the architect, written on Nov 29, 2026, as decision 0250 and renumbered 0251 on Nov 30, 2026, because another record, a carrier force searches for carriers, took 0250 on main first; a mention of "decision 0250" as the scale, in a pull request or a message of those two days, means this record. It was written for the first thing stage 5 of step 3 needs (`docs/open-work.md`, Now, 4). Class 3: it sets figures a game is judged by. Built on Nov 30, 2026: what was built and the rulings on its pull request are in `docs/decisions/as-built/0251-the-scale-of-the-39-days.md`. It asked the designer's word on the five questions at its end. Read by a reviewer who had not seen it written, and amended on that reading ("Amended on review"). Answered by the designer on Nov 30, 2026 ("The designer's answers"): approved, with the ships raised against men (rule 5a), and, on his second word the same day, against men only: every other weight rises with them. The amended arithmetic was read by a second reviewer ("Amended on the second review"). History's line is laid out and read ("History's line, read"): no weight is at odds with the record, and the scale goes to the pin as it stands.

Summary: The scale of the 39 days, set and frozen: what a thing is worth in points is the game's weighing and no row of the record can state it, so the record sets what it can (the kinds, the horizon of 184 days, checks on the weights, and history's own line laid out before the freeze) and each weight has its reason written, a ship's set from her company at 100 men a point on the designer's answer of Nov 30, 2026 and every other weight but men raised with her by the same factor, so that only men lose ground; the levels are provisional; the scale lives in new files laid over the 39 days, so no scenario, baseline, golden file or recorded game moves and one test's list gains a folder; frozen by a pin until stage 5's last game is reported

Standing: Approved by the designer on Nov 30, 2026, with his five answers (the ships raised against men and against men only, so every weight but men is doubled, rule 5a; the rest as recommended); class 3; built on Nov 30, 2026 (`as-built/0251-the-scale-of-the-39-days.md`); history's line for the 39 days is laid out and read, and no weight moved on it; renumbered from 0250 on Nov 30, 2026

## The gap

Decision 0054 gave the game a scale of points and called every figure on it a placeholder, "to be set from the record". Stage 5 of step 3 is judged on that scale: the same model plays one side of the 39 days by intent and by unit orders, and by intent it must score no worse, by a margin fixed beforehand (`docs/step3-spec.md`, "The proof"). The spec says the scale is frozen before those games.

Three things have changed since decision 0054 said "set from the record":

- **There is no one scale** (decision 0187, 16). A scenario's scoring is its own. What is left to set is the scale of the 39 days, which decision 0187, rule 3, names.
- **A damaged ship is counted by the days she is away** (decision 0088), and its item 8 says the slice's scenarios take that up "when the scale is set from the record, with their horizons". The 39 days still count her as crippled or not.
- **The levels were sized for a battle of one day.** The 39 days carry 3, 8 and 16. Played from the record's orders the Allied margin is 91, and over 1,000 seeds its median is 112 (`docs/validation/full-slice-39-days-after-stock-fix.md`): a decisive victory in every game. The levels say nothing about this scenario.

## What the record can set, and what it cannot

This is the ruling the rest follows from.

**A point value is not a fact of history.** No source says that a carrier is worth ten of anything, or that a hundred men lost weigh what a destroyer does. A row can say how many men a ship carried, when she was sunk and how long she was away. It cannot say what she was worth beside an airfield. To write a worth and cite a row for it would be to invent a historical figure, which the data rules forbid.

The architect looked for one measure that the fact rows hold for every kind of thing on the scale, from which the weights could be worked by a written rule, and found none:

| Measure | What the rows hold | Why it does not serve |
| --- | --- | --- |
| Men (a ship's complement, an aircraft's crew) | 127 complement rows in `ship_class_facts.csv`; `crew` for aircraft types | It serves between kinds of ship (see the check below), and since the designer's answer of Nov 30, 2026 it sets the level of ships against men lost (rule 5a): by men a destroyer is 2 points and a carrier 19. It does not serve for the rest: it makes an aircraft worth its one to ten men, 122 aircraft worth two or three points, in a campaign the air decided |
| Displacement | 356 rows, 192 of them the standard figure | A battleship outweighs a carrier, and an aircraft weighs nothing |
| Cost, or the time to build | `laid_down` and `commissioned` rows for ships; no cost rows | Two currencies; nothing for aircraft, men or a place |
| What a command gave up for what | Not gathered as rows | It gives an order of worth, not a rate. See "Research wanted" |

So the scale has two sorts of figure, and this record treats them differently:

- **What the record sets:** which kinds of objective the scenario uses, the horizon, history's own result laid beside a game's, and checks that a weight does not contradict a row.
- **What the game weighs:** the rate at which one kind of thing is exchanged for another. These are the architect's weighing, each with its reason written here before any game of stage 5 is played. They would no longer be called placeholders: a placeholder stands in for a figure the record could give, and the record cannot give these. Decision 0187's first guard treats the scale of a scenario for play this way. The 39 days are a scenario of record, and decision 0187, 25, kept the designer's ruling of Nov 13, 2026, that such a scale is set from the record. So this is a new reading of that ruling and of the mark `placeholder`, and it stands only on the designer's word (question 1).

The data rule "anything made up is marked `placeholder`" is about figures of the world the game models. A scenario's scoring is a rule of that scenario, as its length and its missions are.

## The rules

1. **The scope is the 39 days.** The scale below is the scoring of the 39 days in every arrangement stage 5 and the table use. The one-day battles of step 2 (scenarios 4, 5, 6 and 17), the proofs of stages 2 to 4 and every scenario that proves a rule keep the scoring they have (decision 0187, 16). Their results stay reported and not judged, their closed reports are not run again, and nothing later reads them. The designer's ruling of Nov 13, 2026 that the scale is set from the record is met for the 39 days and left unmet for the one-day battles, on purpose (question 2).
2. **The unit is men.** One point is 100 enemy men lost. Every scale needs one figure that is nothing but a unit, and this is it; it is the figure decision 0101 gave and decision 0186 measured men landed by.
3. **Damaged ships are counted by the days they are away.** `ships_out_of_action` takes the place of `ships_crippled` for both sides, as decision 0088, item 8, said it would.
4. **The horizon is 184 days,** from the landing on 7 August 1942 (`land_unit_facts` 475) to the last run of the evacuation on 7 February 1943 (`troop_lift_facts` 32 to 34), counted as `docs/research/oob/history-on-the-scale.md`, part 6, counts it. Decision 0088 has a short game state the operation it stands inside, and decision 0187, 20, has the horizon set from the length of the operation. The 39 days end with the fight for the island undecided, so a ship knocked out on day 38 is away from that fight, not from the last day of a file.
5. **Each weight has its reason.** As first written every weight was kept at the figure it had. On the designer's answer to question 3 (Nov 30, 2026) the ships are raised against men by rule 5a, and on his second word the same day, "Ships vs men only", every other weight but men rises with them by the same factor, 2. So the scale is the one first written with every figure doubled but men lost: between ships, aircraft, cargo, the places and the field every rate is the one first written and argued, and only men weigh half what they did beside each. No weight moves for any other reason: no reason from the record moves any of them, and a weight moved with no reason would be an invented figure under another name.

   | Objective | Figure | The reason, and what was checked |
   | --- | --- | --- |
   | `ships_sunk` | carrier 20, battleship 16, cruiser 8, destroyer 2, transport 4, auxiliary 2; the same table for both sides | Set by rule 5a: the destroyer from her company at the unit, the other kinds by their ratios to her, which are checked against the men each kind takes to sea (below) and stand. The six kinds are the engine's; a finer scale waits for finer kinds. As first written: 10, 8, 4, 1, 2, 1 |
   | `ships_out_of_action` | carrier 10, battleship 8, cruiser 4, destroyer 1, transport 2, auxiliary 1, for a ship away for the whole horizon | Half of sunk, the proportion decision 0088's worked case used and the designer read: a ship away for the whole of what is fought over is lost to that fight, and her side still has her after it. The figures follow rule 5a's. As first written: 5, 4, 2, 0.5, 1, 0.5 |
   | `aircraft_destroyed` | 0.1 for one aircraft | Raised with the ships (rule 5a): ten aircraft are 100 men lost, where the plan first had twenty. Twenty aircraft are a destroyer and a carrier is two and a half air groups of 80, as first written. No row weighs an aircraft against a ship. As first written: 0.05 |
   | `men_lost` | 1 for each 100 men | The unit (rule 2) |
   | `base_held` | Lunga (base 1) 20, Tulagi (base 4) 10, for each side | Raised with the ships (rule 5a). Both sides hold the objective, so the place changing hands moves the margin by twice its points: 40 for Lunga, two fleet carriers, as first written. The check below reads that against what the Allied command spent to keep it. As first written: 10 and 5 |
   | `base_open` | Lunga 20, to the Allied side for the days it is open and to the Japanese for the days it is shut | The field flying every day weighs what holding the ground does: the mission names both. The two sides' shares sum to 20, before each is cut to six places. Raised with the ships (rule 5a). As first written: 10 |
   | `cargo_landed` | 0.01 a ton at Lunga, to the Allied side only | 100 tons are a point, where the plan first had 200; 200 tons are a destroyer, as first written. Raised with the ships (rule 5a). The Allied mission names landing the convoy; the Japanese mission names no landing, and what its runs put ashore counts through the place and the field (question 3). As first written: 0.005 |

5a. **A ship's worth is her company at the unit.** The designer's answer to question 3 (Nov 30, 2026) raises the ships against men lost, toward what the complement rows give. The rule, written before the figures:
   - **The destroyer is the measure.** Her figure is the median complement of the destroyer classes on file, 17 classes and 204 men (the check below says how a class's figure is taken), at the unit of rule 2: 204 / 100 = 2.04, written as the whole number 2.
   - **Every other kind keeps the ratio to the destroyer this record argued and checked:** carrier 10, battleship 8, cruiser 4, transport 2, auxiliary 1. So: carrier 20, battleship 16, cruiser 8, destroyer 2, transport 4, auxiliary 2.
   - **`ships_out_of_action` stays half of sunk** for a ship away the whole horizon: carrier 10, battleship 8, cruiser 4, destroyer 1, transport 2, auxiliary 1.
   - **Every other weight but men rises with the ships, by the factor the ships rose.** That factor is the destroyer's new figure over her first, 2 over 1. So: an aircraft 0.1, a ton landed 0.01, Lunga held 20 and Tulagi 10, the field at Lunga 20. This is the designer's second word of Nov 30, 2026, "Ships vs men only" ("The designer's answers", under 3): the answer was of ships against men, so a ship keeps against aircraft, cargo, the places and the field the rate the plan first gave her, and only men lose ground. As the rule first stood, for part of that day, nothing but the ships moved, and a ship weighed twice what the plan gave her beside all of them.
   - **`men_lost` alone keeps its figure,** 1 for each 100 men: it is the unit (rule 2).

   Why each kind is not set from its own rows. By her own median a carrier would be 19, a battleship 14, a heavy cruiser 7, a light cruiser 5 and an oiler 2, and a transport has no class row at all. The engine has one kind of cruiser and one of carrier, so a figure for each kind would be a choice between rows, and the transport's would be a guess. One measured kind and the ratios already argued give figures that each kind's own rows meet within about a quarter, but for the light cruiser, as before (the check below). The figures are still the game's weighing (question 1): the rows give the level its reason, and do not make a ship's worth a fact of history.

   The reason first given for the lower level, that a ship sunk does not lose her whole company while men lost ashore are counted whole, is no longer the scale's. The designer weighed it the other way. A ship is lost whole, whatever part of her company is saved.

6. **What the weights say in plain words,** so that they can be judged as a whole. One point is: 100 men lost, 10 aircraft, 100 tons landed at Lunga, or 1.95 days of the field open. A destroyer sunk is two of those: 200 men, 20 aircraft, 200 tons. A carrier sunk is twenty: 2,000 men, 200 aircraft, 2,000 tons, the field open all 39 days, or half of Lunga changing hands. A carrier away 53 days of the 184, as Enterprise was (`ship_facts` 613 to 617), is 10 x 53 / 184 = 2.88 points. As first written, before rule 5a, every figure but men's was half of this: a destroyer was one point and 100 men, a carrier ten and 1,000 men, and Enterprise's 53 days 1.44. Against each other the ships, the aircraft, the tons, the field and the places stand as they did.
7. **The levels are provisional, and the record says plainly that they tell little:** `minor = 20`, `major = 40`, `decisive = 60`, each the margin moved when one end of a mission goes the other way. Both sides hold `base_held` for each place, so a place changing hands moves the margin by twice its points.
   - **Minor, 20:** Tulagi changing hands, or a fleet carrier sunk.
   - **Major, 40:** Lunga changing hands.
   - **Decisive, 60:** both places changing hands.

   As first written they were 10, 20 and 30. Their footing is the places, so they rise with the places (rule 5a); a level left where it was would have changed what it means.

   They are on one footing and follow from the missions. They do not describe this scenario well, and no three numbers read from zero can: the Allied side begins by taking both places, which is 30 points before anything else, and the game from the record's orders ends at a margin near 138 (near 88 as first written, before rule 5a). A level read from zero calls nearly every game of the 39 days a decisive Allied victory. What would describe it is a result read against history's own line, which is the rule decision 0187, 9, set aside for a record of its own (question 5). Stage 5's proof reads the margin and not the level, so this costs the proof nothing. The architect had seen games on the old levels before choosing (the baseline game's margin of 91, one game of staff against staff at 44, the reports' median of 112, the proofs' medians near 60 either way) and says so.
8. **Frozen means this.** From the designer's word until stage 5's last game is reported, no figure of the table in rule 5, the horizon or the levels changes. A test pins the table (below). Before stage 5's record fixes its build, a figure may be amended once, by an amendment to this record with its reason, and only if no game of stage 5 has been played. After that, a fault found in the scale is written down and reported beside the proof's result; the scale is not mended during the proof. The pin is a check that a figure did not change by accident. That it does not change on purpose is a rule the architect keeps, not something a test can enforce. The points a damaged ship scores also rest on the three yard figures of `surface_combat.toml`, which the table does not hold: stage 5's record fixes its build by commit, and that holds them and every other figure for the length of the proof.
8a. **History's line comes before the freeze.** After the designer's word and before the pin is written, history's own result for the 39 days is laid out on this scale from the rows on file, as `history-on-the-scale.md` did for the battles, by a research agent, and read by the architect. A count the rows do not give is a range or a named gap, never a guess. If the line shows a weight to be at odds with the record, the weight is amended here with its reason, and the amendment goes to the designer. If it shows nothing of the kind, the scale is frozen as it stands and the line is printed beside every result of stage 5.
9. **Stage 5's own record still fixes its margin,** the "no worse by" of the proof, in these points, with the operational measures the spec asks for beside it. This record does not.

## The checks against the record

Each is a test a weight could fail. None sets a figure, and an estimate here is not evidence for anything else.

**Between kinds of ship: the men each takes to sea.** From the 127 `complement` rows of `data/oob/ship_class_facts.csv`, rows of every standing, one figure for a class (the median of its rows) and the median of the classes of each type:

| Type in the rows | Classes | Median complement | With a destroyer as 1 | The scale's ratio | Her men at the unit | The scale (rule 5a) |
| --- | --- | --- | --- | --- | --- | --- |
| Carrier | 8 | 1,944.5 | 9.5 | 10 | 19.4 | 20 |
| Carrier, the three light carriers counted in | 11 | 1,660 | 8.1 | 10 | 16.6 | 20 |
| Battleship | 6 | 1,408.75 | 6.9 | 8 | 14.1 | 16 |
| Heavy cruiser | 11 | 729.5 | 3.6 | 4 | 7.3 | 8 |
| Light cruiser | 8 | 510 | 2.5 | 4 | 5.1 | 8 |
| Destroyer | 17 | 204 | 1 | 1 | 2.0 | 2 |
| Oiler | 3 | 160 | 0.8 | 1 | 1.6 | 2 |

The last two columns were added with rule 5a. "Her men at the unit" is the median complement over 100. The destroyer's 2 is her 2.04 written whole, and since every other kind keeps its ratio to her, the last two columns differ as the two before them do.

Between kinds the scale stands within about a quarter of the men, but for the light cruiser, which the engine's one kind of cruiser cannot price apart (decision 0078). The engine's carrier is one kind too, and Ryujo, a light carrier, is the carrier sunk in the baseline game. No class row gives a transport's complement; one ship's row states 178 for AP-6 in its words (`ship_facts` 2623) and rows 3242 to 3285 give the accommodations of six cargo ships, which nobody has read for this. So the transport's ratio of 2 to a destroyer, 4 points since rule 5a, is unchecked; by AP-6's one row she would be about 2 points, her 178 men at the unit, and near a destroyer's worth, not twice it.

**What the same rows say against the unit, which the scale follows since the designer's answer.** By men alone a destroyer of 204 is 2 points at the unit and a carrier 19. As first written the scale kept every ship at half that, a destroyer at 1 and a carrier at 10, for the reason that a complement measures a ship's size and not her loss: a ship sunk does not lose her whole company, and men lost ashore are counted whole. The reviewer named it the weight a reader is most likely to dispute, question 3 put it to the designer, and he raised the ships (rule 5a). The level now meets the rows: 2 against 2.04 for the destroyer, 20 against 19.4 for the carrier.

**The place against the ships spent for it.** After the 39 days the Allied side lost Wasp on 15 September (`ship_facts` 171, 174) and Hornet on 27 October at Santa Cruz (`ship_facts` 4010 to 4012), and kept the island. The rows give each sinking; that Wasp was covering a convoy for the island is not on a row and is a gap. As first written two fleet carriers were 20 points and Lunga changing hands was 20, so the scale did not say the place was worth less than what was in fact paid to keep it. Both sinkings are after the 39 days, and this is a reading of two events, not a derivation: it bounds the figure from below only, and weakly.

Since rule 5a the reading is the one first written, on doubled figures: two fleet carriers are 40 points and Lunga changing hands is 40. While rule 5a raised the ships alone, for part of Nov 30, 2026, the two carriers were 40 against the place's 20 and the reading had turned; the architect named that to the designer, who answered that he had meant ships against men only ("The designer's answers", under 3), and the places rose with the ships. The check passes as weakly as it first did: a ship lost is not a price a command agreed to pay, the field's 20 for flying stands beside the place's 40, and both sinkings are outside the game. It sets no figure.

**What the baseline game shows of the balance.** In the game played from the record's orders, the Allied side's 108 points on the old scale were: Japanese men lost 40, cargo 22, ships 18, the two places 15, the field 7, aircraft 6. The largest line is men lost. Of the 4,033 Japanese men, 2,073 died unfed and 420 surrendered (the baseline's event log); the rest fell in the fights. So half of the largest Allied line is hunger, which the Allied side earns by what it sinks and shuts and not by fighting ashore. The line is kept at the unit, and question 3 names it; the designer let it stand. On the scale as rule 5a leaves it the same game gives the Allied side 177 points: cargo 44, men lost 40, ships 37 (36 sunk and 1 away), the two places 30, the field 13, aircraft 12. Men lost is no longer the largest line. Cargo is, by little: every line doubled but men, and cargo was the second. Cargo is a line the Allied side alone holds (question 3, which the designer let stand), so its doubling moves the margin whole, by 22 points in this game; history's line (rule 8a) reads it next.

**History's own result on this scale for the 39 days.** This is what the earlier records meant by "set from the record" (decision 0088, "What it leaves out"; the purpose of `history-on-the-scale.md`). As first written it was not done. It is laid out in `docs/research/oob/history-on-the-scale-39-days.md`, as far as the rows go, with each gap shown as a range, and read by the architect ("History's line, read").

## How it is frozen, and what moves

10. **The scale is written in new files, laid over the 39 days.** An overlay (decision 0234) that states `name` and the whole `[objectives]` table replaces the table below and nothing else (chapter 1, "A scenario built on another", item 4). Objectives are not state and are not in the hash (decision 0054, 5), so each new file plays the same game, day for day, as the file it is built on. The files, in a new folder `data/scenarios/the-scale/`:

    | New file | Built on | What it is |
    | --- | --- | --- |
    | `07_full_slice.toml` | `../07_full_slice.toml` | The 39 days from the record's orders, both sides scripted |
    | `07_full_slice_submarines.toml` | `../table-rear-bases/07_full_slice_submarines.toml` | The table's 39 days, as the table has them today |
    | `07b_slice_submarines.toml` | `../table-rear-bases/07b_slice_submarines.toml` | The same, the arrangement the table gives a person against the engine's staff |
    | `07c_slice_submarines.toml` | `../table-rear-bases/07c_slice_submarines.toml` | The same, the third arrangement |

    Stage 5's record names the file it plays, by its hash. If it wants an arrangement not in this list, that file is made the same way and its table is held to the pin. **A game kept as a recorded game cannot name an overlay** (chapter 1, "A scenario built on another", item 14, held by `tests/scenarios_built_on_another.rs`). So the file stage 5's games are recorded on is written out in full, by `sim-cli resolve` from its overlay, beside it in the same folder, and statement 1 holds it to the file below as it holds the overlays.
11. **One new key, so that a result says which scale it is on.** `sim-cli run` prints "Result (the placeholder scale of decision 0054):" over every scenario that is not for play, which would be untrue of these files. `[objectives]` gains an optional whole number, `scale_decision`. With `scale_decision = 251` the result is printed under "Result (the scale of decision 0251):", and a batch file's header carries the key. A file that does not state it is read, printed and written exactly as today: the key is written to a batch header only when the scenario states it, and the batch version does not change. The loader refuses the key together with `for_play = true`. It is carried beside `for_play` in `Objectives`, which is not state.
12. **One existing test is edited, and nothing else that exists moves.** `property_no_game_on_file_moves` in `tests/scenario_119_hunger_takes_time.rs` walks every file under `data/scenarios`, folders included, reads each one resolved, and lists the folders whose files may name the hunger figures. The three files built on `table-rear-bases` resolve to those figures, so `the-scale/` joins that list, on the architect's word, with a comment that they are games of `table-rear-bases/` under another scale; the property's words stand. No scenario file is edited, so no hash of a file changes. No game changes, so no golden file, run baseline, export, saved game, recorded game, kept game or pin moves, and no existing test's expected number moves. The frozen copies in `data/scenarios/step2-frozen/` are not touched. A recorded game is tied to its scenario's bytes and its briefings quote each objective's points, which is why the scale is not written into the existing files: `full_slice_five_days_sonnet`, `second_proof_week_sonnet` and the proofs' reports would all have broken or been made untrue.
13. **What is new, in the build:**
    - the four files of rule 10;
    - the key of rule 11 in `sim-data`'s loader, `sim-core`'s `Objectives` and `sim-cli`'s words, with its loader tests;
    - one test file, `tests/scenario_141_the_scale_of_the_39_days.rs` (the number is the next free at the build), holding the statements below;
    - `docs/rules/06-objectives-and-results.md`: "Each scenario's scale" says that a scenario of record's scale is the placeholder scale unless it states `scale_decision`, and that the 39 days' files of `the-scale` carry the scale of this record; the "Known limit" lines are narrowed to the scenarios that still carry placeholders; the scenario file's keys gain `scale_decision`;
    - `docs/glossary.md`: "Scale (of a scenario)" and the key; `docs/commands.md` where it gives the words over a result;
    - `docs/step3-spec.md`, the row "The objectives scale set from the record", and `CLAUDE.md`'s Status line "every point value is one", each changed to what is then true;
    - `scripts/README.md` or the web pack's list only if the table takes the files (question 4).
14. **What walks the scenarios.** The loops over `data/scenarios/*.toml` do not enter a folder. Tests that do (`scenario_119`, above; `scenario_123`, which reads the raw text and passes) are named in the build's brief, and the developer runs the whole suite before anything else and reports any other test that sees the new folder: one that fails is not mended without the architect. CI's export of every scenario and the web pack's list (`crates/sim-cli/tests/pack_from_source.rs`) do not take the new files unless question 4 is answered "now".

## The statements the test holds

Written here as statements; the expected numbers are written by the architect in the test file's doc comment before the build is delegated, and nowhere else.

1. **The same game.** For each new file, the resolved text less its `name` and its `[objectives]` table is, byte for byte, the resolved text of the file it is built on less the same two.
2. **One scale.** The `[objectives]` tables of the four new files are equal but for the two missions' words, which each takes from the file below.
3. **The pin.** The digest of that table is a constant in the test. A change to any figure fails it, and the constant moves only in a pull request the architect reads (decision 0233).
4. **The arithmetic,** on counts written by hand and given to `objectives::score`, which is pure: no game is run, so no later change to a rule or a figure of the simulation moves it. The counts and the expected points are in the test's doc comment and only there.
5. **The words.** `sim-cli run` on a file that states `scale_decision = 251` prints the result under the words of rule 11, and on `data/scenarios/07_full_slice.toml` prints what it prints today.

### A worked case, to show the arithmetic

An illustration for the reader. It is not the test's hand calculation and no test reads it. The case as first written was checked to the digit by the reviewer; it is worked again here by the architect on the figures of rule 5a as the designer's second word left them (Nov 30, 2026), and that working was recomputed to the digit by a second reviewer, with the scoring code's own order of multiplying and cutting ("Amended on the second review"). The counts, the days of repair and the shares are as they were; only the points moved.

The counts are those of the game `sim-cli run data/scenarios/07_full_slice.toml` plays at commit fa5974be (the run baseline has them). Decisions 0247 and 0249 will move that game; the case stands as arithmetic on these counts whatever the game becomes, which is why statement 4 runs no game and takes counts of its own. Yard figures as `surface_combat.toml` has them: 2 days for a point of flotation damage, 5 for a system degraded, 30 for a system out, the sum rounded up to a whole day. No force left for a yard. A share is the days out, never more than 184, over 184, cut to six places.

Ships afloat and damaged at the end:

| Ship | Side | Kind | Damage | Days of repair | Share | Points to the enemy |
| --- | --- | --- | --- | --- | --- | --- |
| 1, Enterprise | Allied | carrier | flotation 10.521884; flight deck degraded | 21.043768 + 5 = 26.043768, so 27 | 27 / 184 = 0.146739 | 10 x 0.146739 = 1.467390 |
| 43 | Allied | cruiser | flotation 95; two systems out, one degraded | 190 + 60 + 5 = 255 | 1 | 4 |
| 48 | Allied | cruiser | flotation 75; one out, two degraded | 150 + 30 + 10 = 190 | 1 | 4 |
| 49 | Allied | cruiser | flotation 60; two degraded | 120 + 10 = 130 | 130 / 184 = 0.706521 | 4 x 0.706521 = 2.826084 |
| 40 | Japanese | cruiser | flotation 1.25 | 2.5, so 3 | 3 / 184 = 0.016304 | 4 x 0.016304 = 0.065216 |
| 41 | Japanese | cruiser | flotation 20; two degraded | 40 + 10 = 50 | 50 / 184 = 0.271739 | 4 x 0.271739 = 1.086956 |

| Objective | Allied | Japanese |
| --- | --- | --- |
| `ships_sunk` | a carrier and two cruisers: 20 + 8 + 8 = 36 | a cruiser and a destroyer: 8 + 2 = 10 |
| `ships_out_of_action` | 2 ships: 0.065216 + 1.086956 = 1.152172 | 4 ships: 1.467390 + 4 + 4 + 2.826084 = 12.293474 |
| `aircraft_destroyed` | 122: 12.2 | 61: 6.1 |
| `cargo_landed` at Lunga | 4,390.4 t: 43.904 | |
| `base_open` at Lunga | 26 of 39 days: 20 x 26 / 39 = 13.333333 | shut 13 of 39 days: 20 x 13 / 39 = 6.666666 |
| `base_held`, Lunga and Tulagi | 20 + 10 | 0 + 0 |
| `men_lost` | 4,033: 40.33 | 357: 3.57 |
| **Total** | **176.919505** | **38.630140** |

The Allied margin is 176.919505 - 38.630140 = 138.289365, at least 60: a decisive Allied victory, as rule 7 said nearly every game would be. On the scale the file carries today the same game is 108.048666 against 16.953333, a margin of 91.095333. Every line but men lost is doubled: ships sunk from 18 to 36 for the Allied side and 5 to 10 for the Japanese, aircraft, cargo, the field and the places each to twice their points. Damaged ships are counted by their days away, at twice the figures first written: the Japanese side had 2 for one cruiser with her propulsion out and now has 12.293474 for four ships, and the Allied side had nothing and now has 1.152172.

As first written, with every figure but men's at half, the same counts came to 108.624752 against 21.100070, a margin of 87.524682. Rule 5a moves the Allied total by 68.294753 and the Japanese by 17.530070, and the margin by 50.764683. That is each side's total less its men lost, once more: 108.624752 - 40.33 = 68.294752 for the Allied side, the last place lost where the field's share is cut to six places after the doubling and not before, and 21.100070 - 3.57 = 17.530070 for the Japanese.

## Research wanted

Item 1 comes before the freeze (rule 8a). The others do not hold it up: each is a check or a reading that goes beside stage 5's results. A missing fact stays a gap.

1. **History's own line on this scale for the 39 days,** laid out as `history-on-the-scale.md` laid out the battles: for each ship of the scenario's own list, sunk or damaged between 7 August and 14 September 1942, her fate and her days away from rows already in `ship_facts.csv` and `engagement_outcomes.csv`. With it, from the rows on file: men lost ashore by side, the days the field was open, and what the rows give of aircraft and tons, each gap a range. No new source is needed for most; it is a table to make and check against the scenario's ships.
2. **Aircraft lost for good by every cause, each side, 7 August to 14 September.** A gap today (`history-on-the-scale.md`, parts 2 and 7): US losses by all causes, US bombers, Japanese fighters lost to other causes and Japanese aircraft destroyed on the ground. From the kind of source the air measures already cite: the 1st Marine Aircraft Wing's and the carriers' war diaries and action reports, and for the Japanese side the air flotillas' records as an official history prints them.
3. **Tons landed at Lunga by day, 7 August to 14 September.** Gaps at `data/oob/gaps.csv` lines 614, 652, 653 and 1019. From the 1st Marine Division's Final Report, Phases III and IV, annexes on logistics, which rows 1893 to 1903 of `engagement_outcomes.csv` already cite in part.
4. **The complement of the transports and cargo ships of the slice,** for the one ratio the check could not make: first read from what is on file (`ship_facts` 2623 and 3242 to 3285, the ship data books' accommodations), filed as `complement` rows of their classes; DANFS for the rest.
5. **A stated judgement of how the position stood in the middle of September 1942,** in a source's own words, as one row, for the history note. The window is the project's own and no source judges it (`history-on-the-scale.md`, part 5); the nearest named period is the Marine report's Phase IV, to 18 September. From Miller, *Guadalcanal: The First Offensive*, and Hough, Ludwig and Shaw, both already cited.
6. **What each command said it would risk, and for what,** as rows of stated orders: the withdrawal of the carriers on 8 August and the reason given; the directive under which the carriers covered the September convoys; on the Japanese side the order of aims of the operation of late August (the carriers first, or the convoy), and the decision to give the island up. From the dispatches as official histories print them and from the Pacific Fleet's running estimate (the "Gray Book"), which is public. These give an order of worth, never a rate. If they contradict a weight of rule 5 before stage 5's record fixes its build, rule 8 allows one amendment.

## What it costs

- **Between everything but men the rates first written are kept, and that will read as little done.** What is done is the ruling that they are the game's weighing, the reasons, the checks, the change of kind, the horizon and the freeze, with history's line to come before it, and the ships set from a row on the designer's answer, with every weight but men following them (rule 5a). The alternative, a rule that works every weight from rows, was looked for and would have been a derivation in name only.
- **Men lost weigh half what they did beside everything else** (rule 5a). That is the designer's answer and it is all the answer does. In the baseline game it takes men lost from the largest Allied line to the second, behind cargo, which only the Allied side scores; and the Japanese men who died unfed, half of that line, now weigh half as much beside the ships and the tons that starved them.
- **The levels doubled with the places** (rule 7), on the architect's reading that their footing is the places. They are provisional either way.
- **The levels say little** (rule 7), and stay so until a result is read against history's line.
- **Stage 5's recorded games need a file written in full** beside its overlay (rule 10), a copy that statement 1 keeps true.
- **Two scales stand for the 39 days until the old files are retired:** the placeholder scale in the files the closed proofs ran, and this one in the new files. A result says which it is on. The closed proofs' margins cannot be laid beside stage 5's.
- **The count of days away is as good as the yard function,** whose three figures are placeholders no row sizes (decision 0069). In the record Enterprise was away 53 days for damage the model would give about 27 to. That is a figure of the simulation and is not touched here.
- **A side still cannot see most of its score in play:** men lost, ships out of action and the enemy's base are not observable (chapter 6). The table shows no points in play, by the designer's standing rule; a model's seat is shown each objective's worth.
- **One key more in the scenario format.**

## What it leaves out

- **The one-day battles' scales** (rule 1; question 2).
- **The yard function's figures,** and a finer kind of ship than the engine's six.
- **Scoring a side against history's result** (decision 0187, 9): still a rule of its own, not planned.
- **The assessment in words that decision 0157 asks for,** the mission judged, held or not, with losses as its cost. The words are the table's and wait for the interface, and question 5 is the same matter from the scale's side.
- **Men landed for either side** (decision 0186, 3, left it to this record): not added. The Allied men are all ashore by the landing's script or the commander's plan and count through the places; the Japanese men landed count through the places and the field, and against the Japanese side when they are lost.
- **The 39 days on the wide map** (`data/scenarios/wide-map/`), which carries a copy of the old table: it takes this scale when a scenario of record or for play is built on that map.

## Rule card

| | |
| --- | --- |
| Reads | The scenario's `[objectives]` table: one new optional key, `scale_decision` |
| Writes | Nothing. No state, no event, no draw, no hash. The words over a printed result and one key of a batch header |

## For the designer

The questions stand as they were asked on Nov 29, 2026, with the figures of the scale as first written (200 tons a point, the Allied side 15 points up at the start). The answers are below them, and the figures in force are rule 5's.

1. **Is it right that the weights are the game's weighing, kept with their reasons and no longer marked placeholders, and that "set from the record" means the kinds, the horizon, the checks and history's line laid beside the result?** This reads your ruling of Nov 13, 2026 anew, and the data rule that anything made up is marked `placeholder`, for a scenario of record; decision 0187 allowed it only for a scenario for play. The architect recommends yes. The other course is to hold stage 5 until research item 6 is in and read the weights against it first; that buys an order of worth and still no rate, and the architect would not wait for it.
2. **The scope: the 39 days alone, the one-day battles left on the placeholder scale for good.** Recommended. Nothing judges them, and setting them would move four closing reports and every baseline that prints a result.
3. **The weights themselves, read as rule 6 puts them.** Recommended as they stand. Three a designer might weigh otherwise: ships against men, where the complement rows would have every ship at twice her points beside men lost; 100 men lost as a destroyer whatever they died of, which makes Japanese men lost the largest Allied line and half of it hunger; and 200 tons landed as a point for the Allied side with nothing like it for the Japanese. A change to any is made here, before the freeze, with its reason.
4. **When the table's 39 days take the new files.** Recommended: after stage 5's games, in a step of its own, since a kept game is tied to its file. Until then a person at the table is scored at the end on the old scale, and sees no points before it.
5. **Should a result of the 39 days be read against history's own line, and not from zero?** The levels cannot say much of a game one side starts 15 points up (rule 7). Recommended: yes, as a record of its own (decision 0187, 9), after stage 5, which does not need it; until then the levels stand as provisional and history's line is printed beside each result.

## The designer's answers

Given on Nov 30, 2026, and passed to the architect by the manager the same day in these words.

1. **The weights are the game's weighing, kept with their reasons and no longer placeholders:** "YES".
2. **The scope is the 39 days alone, the one-day battles left on the placeholder scale:** "YES".
3. **The weights themselves:** he chose "Ships up against men": raise the ship values toward what the complement rows imply, about double against men lost. The figures were left to the architect, to be set by a written rule from the complement check that keeps the ratios between kinds as this record argues them. The other two weights he might have moved, 100 men lost as a destroyer whatever they died of and cargo for the Allied side only, stand as proposed.
4. **The table's 39 days take the new files after stage 5's games, as a step of its own:** "YES".
5. **A result of the 39 days read against history's own line, as a record of its own after stage 5:** "YES".

**What the architect did with answer 3.** Rule 5a, written before its figures: the destroyer from the median of her 17 classes' complements at 100 men a point, 2.04 written as 2, and every other kind by the ratio to her this record had argued. Ships sunk: carrier 20, battleship 16, cruiser 8, destroyer 2, transport 4, auxiliary 2. Ships out of action for the whole horizon, half of that: 10, 8, 4, 1, 2, 1. As the rule first stood nothing else moved, so the ships had risen against aircraft, cargo, the places and the field as well as against men: a fleet carrier sunk was Lunga changing hands. The architect named that under the answer and asked.

**His second word on answer 3, the same day.** Asked "Did you mean ships against men only?", the designer answered: "Ships vs men only". So the places, the field, cargo and aircraft are raised by the factor the ships were, 2, and only men lose ground; the ships keep the figures above. An aircraft is 0.1, a ton landed 0.01, Lunga held 20 and Tulagi 10, the field at Lunga 20, and men lost stay at 1 for each 100. The levels, whose footing is the places, are 20, 40 and 60 by the architect's reading of rule 7; the designer was not asked about them. Rule 5 and its table, rule 5a, rule 6's plain words, rule 7, the check of the place, the reading of the baseline's balance, the worked case and "What it costs" are amended to match; what each said as first written is kept beside it. No game of stage 5 has been played and no pin is written, so this is the scale as approved and not the one amendment rule 8 allows.

**What is now in force.** The record is approved, class 3, with nothing built. History's line for the 39 days is laid out and read (rule 8a; "History's line, read"). The order from here: the architect's hand calculation in the test's doc comment; then the build and the pin.

## History's line, read

Rule 8a. A research agent laid out history's own result for the 39 days from the rows on file (`docs/research/oob/history-on-the-scale-39-days.md`, Nov 30, 2026), on the figures before the designer's second word. The architect read it against the rows it cites (the sinkings and returns of the ships, the counts of the fights, the field's dates, the tons, the air measures: each row read said what the sheet says of it), worked its arithmetic again on the scale as it stands, with the scoring code's order of cutting, and ruled on its three notes.

**The line.** As it is printed beside a result of the 39 days (the sheet, 7e): the Allied side 122.547683 to 156.008109, the Japanese side 66.248827 to 74.956860, an Allied margin of **47.590823 to 89.759282**. On the scenario's 40 named ships alone, and the rows' whole range for the field (7a to 7c), it is 77.878865 to 120.942675. The game from the record's orders (the worked case) is at 138.289365, above both.

1. **The scenario's list of named ships holds none of the ships sunk at Savo, so on that list ships sunk read 20 to 0.** Ruled: history's line counts the whole record's ships in the window, each at the engine's kind. The 93 invented ships of the scenario stand where those ships stood, and a game sinks them: a line of the named ships alone would call a game that repeats Savo to the ship 32 points worse than history. "Research wanted", 1, asked for the scenario's own list, and that was the architect's error in the asking. The kinds: a heavy or a light cruiser is the engine's cruiser, a destroyer-transport a destroyer (as the scenario's own are), a seaplane carrier an auxiliary. Left out are a grounding and a stranding the enemy did not do. In the range and not at its low: George F. Elliott, whose loss is disputed; Yayoi, sunk in the operation against Milne Bay, which the scenario does not play; four ships whose return rests on a low, unconfirmed row. Ships sunk are then 36 to 38 for the Allied side against 42 to 46 for the Japanese, and ships away 4.03 to 4.68 against 10.40 to 11.22. No weight is in question: it is which ships are counted.
2. **Japanese men lost.** On the figures the sheet was first worked on it was the largest Allied line; since the designer's second word it is the largest only at its outer high. The rows put 1,770 to 1,984 men on the counted fights (3,522 by an American claim for a phase that runs four days past the window) and no death on hunger or sickness before 15 September (the sheet's gap 3). Ruled: the weight stands, on the designer's answer to question 3. What the line shows is of the game and not of the scale: the baseline game of the worked case has 4,033 Japanese men lost, 2,073 of them unfed, where the record has none unfed that a row dates. That is decision 0205's matter (hunger takes time) and the measures of hunger, and it is to be said beside any result of stage 5 in which men die unfed inside the 39 days. It moves no figure here.
3. **The field's days come from five rival dates.** Ruled, and the range narrowed by the objective's own meaning, not by preferring a source: `base_open` counts a day the base ended with supply and a ready aircraft of an air group at it, and no air group was at the field before 20 August (`place_facts` 47 and 53). So the field is open 25 or 26 of the 39 days, as 9 September ("practically inoperative", `engagement_outcomes` 1341) is counted shut or not, and the baseline game's 26 is at the line. The earlier dates stay in the sheet as the rows' range, and no row's standing changes. It is a gap in the rows and no conflict with a weight.

**Is a weight at odds with the record?** No. The line was looked at for the three things it could show. The places: held by the Allied side at the end in the record as in the game, 30 points on either. Cargo, which the designer's second word made the largest line of the baseline game: the rows give 1,620 to 2,657 tons with no ceiling, against the game's 4,390, so on the line it is the fourth line at its low and the game is high in tons, not the weight in points. Ships against men: at the line's low the ships (36 and 4) weigh twice the men (17.7), and the rows cannot say that is wrong. So the scale is frozen as it stands when the pin is written (rule 8), and this line is printed beside every result of stage 5.

**What the levels do with it.** Rule 7 said no level read from zero describes this scenario. The line bears it out only in part: at its low, 47.59, history is a major Allied victory and not a decisive one, and at its high a decisive one. The levels stay provisional (question 5).

**What stays open, and holds nothing up:** the gaps the sheet names (14), of which the aircraft, the tons and the Japanese dead by cause are "Research wanted", 2 and 3, and the sheet's gap 3.

## Amended on review

A reviewer who had not seen the plan written read it against the records, the code, the rows and the baseline, and recomputed the complement medians and the worked case. The architect's ruling on each finding:

1. **"Nothing that exists moves" was false.** Held up. One test walks the folders and would fail (rule 12, now named), and a recorded game cannot name an overlay, which the plan had not seen (rule 10, the file written in full). Rule 14 is rewritten.
2. **History's own line was what the earlier records meant, and the plan had put it off as research.** Held up. It now comes before the freeze (rule 8a), from the rows on file.
3. **The complement check contradicts the level of ships against men by two to one, and the plan did not say so.** Held up. It is said in the table of measures and in the check, and is put to the designer (question 3). The weight is kept, with its reason.
4. **Decision 0187's first guard is for scenarios for play; for a scenario of record the designer's ruling stands.** Held up. The reading is now stated as new and as the designer's to give, with the mark `placeholder` named (question 1).
5. **Facts.** Held up, each mended: the oiler is outside a fifth (now "a quarter", with the figures in a table); the light carriers counted in give 8.1; a transport's complement is on a row in words and the cargo ships' accommodations are on file (research item 4); an aircraft's crew runs to ten; the displacement rows are 356; half of the Japanese men lost in the baseline game died unfed, which the plan had put down to the fights. The rows cited, the 184 days, the baseline's figures and the worked case were found right.
6. **The levels mixed two footings, and still said nothing of the scenario.** Held up. They are restated on one footing as provisional (10, 20, 30), the record says why no level read from zero serves, and the matter goes to the designer (question 5).
7. **The worked case put expected numbers in the record.** Held up in part. The case stays as an illustration, since a reader cannot judge the change of kind without one; statement 4 no longer takes its counts, and the test's numbers are in the test alone.
8. **The freeze pins only the table.** Held up. Rule 8 now says what the pin is and is not, and that stage 5's build, fixed by commit, holds the yard figures.
9. **The place check uses two sinkings after the 39 days.** Held up; the check says so and is called weak.
10. **The Status line named this section before it existed.** It does now.

## Amended on the second review

On Nov 30, 2026, after the designer's second word, a reviewer who had seen neither rule 5a worked nor this amendment made was given the record and its files and recomputed, from the rows and the scoring code: the complement table (127 rows, the classes counted, each median, each ratio), rule 5a's figures, rule 6's plain words, rule 7's levels, the worked case to six places with the code's order of multiplying and cutting, the reading of the baseline's balance and the check of the place. Every figure was found right. The architect's ruling on each finding:

1. **Questions 3 and 5 still carry the figures of the scale as first written, and question 5 cites rule 7, which now says 30.** Held up. The questions are kept as asked, and a line over them now says so.
2. **Another record uses this number.** Decision 0249, merged, calls "decision 0250" the rule that a carrier force searches for carriers, and that plan was numbered 0250 too. Held up. That record reached main first and keeps the number; this one is renumbered 0251 the same day, with its key (`scale_decision = 251`) and the words over a result.
3. **"By AP-6's one row she would be about 2" could be read as a ratio or as points.** Held up. It is points, and now says so.
4. **The two shares of `base_open` sum to 19.999999 on 26 and 13 days, each being cut.** Held up; rule 5's table says "before each is cut".
5. **The Status line said the record "needs" the designer's word and then that he had answered.** Held up, mended.
