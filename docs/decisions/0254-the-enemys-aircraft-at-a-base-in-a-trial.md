# 0254: The enemy's aircraft at a base, in a trial

Status: a plan by the architect, written on Nov 30, 2026, for what decision 0174 left as "the first thing to mend after the trial is proved" (`docs/open-work.md`, Next: "A trial builds no land air group at an enemy base"). Class 3 (decision 0233): it adds a rule of the trial and a kind of entry to a scenario. Read by an independent review on Nov 30, 2026 and amended on it (the last section). Its two questions were answered by the designer on Nov 30, 2026, each as recommended ("Answered by the designer", below). Nothing is built.

Summary: A trial builds an enemy from what a side holds and believes, and builds no aircraft at any base of his: a side that is raided from a base every day tries a landing against an enemy with no bomber. A scenario will state the aircraft a side believes the enemy has at a base, as it states the forces and the men it believes in, with the same three standings; a trial builds an air group for each, at that base, of the type named or the enemy's first of its role; and a belief of unknown standing is taken as present once the side has been raided by aircraft it recognised as that type. What the enemy does with them is what the side believes he intends, by his staff, as for everything else of his. No game changes, and no game on file states such a belief, so nothing moves.

Standing: Approved by the designer on Nov 30, 2026, with his two answers (this is the rule; the 39 days are given no such beliefs yet); class 3; nothing built; not built at once with decision 0176's figures

## Why

Decision 0174, "What it leaves for later": "An enemy's land air groups. A side knows of them only by the raids it has suffered (decision 0167 tells it the type where recognised). None is built at an enemy base here; a side that is raided from Rabaul every day and tries a landing with no enemy bomber in the picture will be told so by the assumptions, and it is the first thing to mend after the trial is proved." The trial was proved and stage 4 closed on Nov 29, 2026.

What is so today, read from the code and the rulebook:

- **An enemy base in a picture has an airfield with nothing at it** (chapter 9, How a picture's enemy is made, item 1). The only aircraft an enemy has are those aboard a carrier a contact or a believed force gave him (item 6).
- **A side holds nothing that says what flies from a base.** Its map gives a base's number, name, hex and side (`PublicBase`). Its events give each raid it suffered: the aircraft counted, the weapon, and the type where its people recognised it (`AirAttackAgainst`, `BaseAttackedAgainst`; chapter 5, What the attacked saw). No event says where a raid came from, and the rulebook already says so of the neutralise measure: "A side cannot tell where a raid on it came from" (chapter 8, Neutralising a base).
- **What a side believed at the start is the scenario's** (decision 0173): `[[believed_force]]` and, since decision 0176, `[[believed_men]]`, each with a standing, and `[[believed_intent]]`. They are not state, not belief and never hashed.
- **The enemy of a trial does what the side believes he intends** (item 14): his staff serves the believed intents, and with none he is given no order. An air group at a base is ordered by his staff only under an intent that may use it.

## What was weighed and not chosen

- **Groups made from the raids alone,** with no stated belief: each raid suffered in the last days laid to the nearest enemy base within the recognised type's radius, a group of the largest raid's size. Not chosen. A raid does not say where it came from or whether a carrier flew it; a raid not recognised has no type and so no radius; it needs a figure for how many days a raid is remembered, with no row behind it; and the nearest base is often the wrong one (the bombers over Lunga came from Rabaul, past nearer fields). It would be a second mechanism beside the stated beliefs for the same thing. It is left out by name.
- **A file of the enemy's usual air garrisons by base,** as decision 0174 left "an enemy's composition by his own practice". Not chosen: it is the truth of the order of battle given to a side as belief.
- **A made group given a mission by the trial** (a standing strike at whatever comes), so that it flies whatever the enemy is believed to intend. Not chosen: everything else of the enemy's is ordered by his staff under a believed intent (decision 0161, rule 8), and a second way to make him act would be a second mechanism.

## The rule as planned

### What a scenario states

1. **`[[believed_air]]`** in a scenario states the aircraft a side believes the enemy has at one of his bases. Its keys:
   - `side`: the side that believes it;
   - `name`: words, for the list of what was assumed to name it by;
   - `at_base`: a base of the enemy's on that side's map, the key the believed forces and men name a base by;
   - `role`: `fighter`, `bomber` or `patrol`, as an aircraft type has one;
   - `aircraft`: how many it believes there are, 1 or more;
   - `aircraft_type`: optional, the type it believes they are;
   - `standing`: `present`, `absent` or `unknown`, with the meanings of decision 0173, rule 6;
   - `placeholder`: true where the belief is not from a source, with a `note`.
2. **It is the scenario's, not the world's,** as decision 0173, rule 8, says of a believed force: not state, not belief, never hashed, read by no rule of the engine, and shown to no seat by this record. The loader keeps it with the scenario and hands it to a trial with the side's other beliefs (`Believed` gains `air`).
3. **The loader refuses** an entry with an unknown key, a side, role or standing it does not know, no aircraft, no `at_base` or one that is not an enemy base on the believing side's map, a placeholder with no note, and a named type that the scenario's reference files do not give, that is not of the entry's role, or that the file of sides does not give to the enemy, alone or with the side (so a named type is refused in a scenario that names no file of sides). A scenario built on another (decision 0234) takes the key as it takes `believed_men`.

### What a trial makes of it

4. **When.** The believed aircraft are worked after the believed men (chapter 9, item 15) and before the entry that the enemy fights supplied and what the enemy holds and wants (item 13), each entry in the order of the side's list. A trial refuses a believed aircraft entry that is not the tried side's, as it refuses a believed force, intent or body of men (chapter 9, The pictures of a trial, item 3).
4a. **Set aside,** whatever its standing: an entry whose base is not a base of the enemy's on the side's map on the picture's day (the side has taken it, or it is gone from its map). No group is made, the entry takes no turn, and the list says the base is no longer the enemy's. It is the rule the believed men have (decision 0176, amended 6): a group made at a base that is not in the enemy's half would break the world's invariants and fail every world of the trial.
5. **By its standing.** Believed present: in every world. Believed absent: in no world, and the list says the side ruled them out. Unknown: they take their turns after the believed forces and the believed men of unknown standing, in the order of the list, by the digits of item 9 of chapter 9. No draw is made for any of them.
6. **Raided by them.** An entry of unknown standing is taken as present, in every world, and takes no turn, where the side's own events up to the picture's day hold an air attack on a ship of its own or a raid on a base of its own in which its people recognised the entry's type (rule 7's). The list names the day of the latest such raid. An entry believed absent stays absent: the side ruled out the base, and the type may fly from a deck. A raid that was not recognised raises nothing. Three things follow and are chosen, not overlooked: the type a raid names is the attacking group's own, never its escorts', so only an entry of a type that carries a weapon can be raised, and believed fighters or flying boats never are; an entry that names no type is raised only by the type rule 7 gives it, not by any other type of its role, since a raid by another type is evidence of that type and not of this entry; and one raid raises every unknown entry of its type, at every base, since the raid says nothing of where it came from.
7. **The type** is the one the entry names; with none named, the lowest-numbered type of the entry's role that the file of sides gives to the enemy, alone or with the side (the rule a carrier's groups are made by, decision 0174, rule 9). Where the enemy has no type of the role, or the scenario names no file of sides, the group is not made and the list says so.
8. **The group.** One air group for an entry in a world: the enemy's, at the entry's base, of rule 7's type, with the entry's aircraft all ready and none damaged, its strength the same, at rest, with no fatigue, no pilots counted, the whole patrol share, normal reach, every kind on its target list, nothing claimed and no standing order: as a carrier's group is made, at a base. It is numbered in the air groups' series from 900,001 in the order made, after any group a carrier was given.
9. **The base is as item 1 of chapter 9 makes it:** `trial.toml: enemy_base_supply_t` of supply, an airfield undamaged, no repairs of aircraft. Where the air supply figures are loaded the group's flying draws on that supply as any group's does; the base has no repairs of aircraft, so a damaged aircraft is not mended. No figure is added.
10. **What the enemy does with them is what the side believes he intends** (item 14 of chapter 9, unchanged). His staff orders a group at a base under a believed intent that may use it: a hold of the base it is at, a deny, a neutralise. With no such intent the group is given no order and flies nothing; it is in the world to be bombed on the ground and counted. This holds of fighters too: believed fighters at a base fly no patrol over it unless the side believes the enemy means to hold that base. A scenario that states believed aircraft and means them to fly states the believed intent that flies them; the loader does not check that it does.
11. **The list of what was assumed** gains, each with this rule's number and its figures: the group made (its number, the entry's name, the base, the role, the type and whether it was named, the aircraft, the standing); the entry ruled out; the entry not in this world; the entry taken as present for a raid recognised, with the day; and the group not made for want of a type.
11a. **The estimate and a seat's words.** The estimate groups what was assumed and finds where the worlds part (decision 0176, amended 8 and 9). A believed aircraft entry of unknown standing that rule 6 did not raise and rule 4a did not set aside is a parting, as a force or a body of men of unknown standing is: the worlds with it and the worlds without. The five kinds of rule 11 and the setting aside of rule 4a are grouped under a heading of their own, the aircraft believed at a base, one line for an entry over the worlds. A seat's words (`AssumedOf` in `sim-cli`, `AssumedThing` in `sim-agent`) gain that one kind, named by the entry's name, its base, its aircraft and its standing, and never by a group's number.
12. **No peek.** Rule 6 reads the side's own events and nothing else. Two live games that differ only in what the side cannot see and has not been told give the same pictures, as before.

## What it amends

- **Decision 0174, "What it leaves for later",** whose first unbuilt line this builds, and chapter 9's "Not built" paragraph, which loses "an enemy's land air groups, which a side knows only by the raids it suffers".
- **Decision 0173,** which gains a fourth kind of entry beside rules 5 and 7, and decision 0176, rule 2, whose order of turns for the unknown gains the aircraft after the men.

When this is built its text moves to chapter 9 ("The pictures of a trial", item 1; "How a picture's enemy is made", a section after "The men a side believes may be ashore") and chapter 1 ("A game from a scenario"); the glossary's "Enemy's half" and "Assumption" are checked and "Believed aircraft" is added; `docs/commands.md` gains the key.

## What a side learns by it

Nothing in its game. A world of a trial is not the side's game. The estimate a seat is shown names what was assumed where it mattered, as it does today, and so may name a believed group. Whether a seat should be shown its side's stated beliefs at all is decision 0173's open line and is not changed here.

## Rule card

| | |
| --- | --- |
| Reads | A side's view: its map of the enemy's bases, the aircraft types and whose each is, its own events of air attacks and raids suffered (the day and the type recognised). That side's believed aircraft. A trial's number and world. The trial's figures as they are |
| Writes | Nothing in any game. A picture's enemy half gains air groups at a base; the list of what was assumed gains entries |
| Reuses | The believed entries and their three standings (decision 0173); the turns of the unknown (decision 0174, rule 14; decision 0176, rule 2); the type by role and the made group (decision 0174, rule 9); the made base (rule 5); the type recognised in a raid (decision 0167); the enemy's intents by his staff (decision 0161, rule 8) |
| New | The scenario's key; one field of `Believed`; six kinds of assumption; one kind of thing assumed in the estimate and in a seat's words |
| Draws | None |
| Events | None |
| Versions | The agent interface's version rises by one if a seat's words gain a kind (rule 11a). Nothing else is expected to move: no state, no hash, no order, no saved game, no rule of the engine or the staff. If the build finds another must, it stops and comes back |

**Determinism.** No draw and no floating point. Entries, bases, types and events are walked in their own order. A trial reads the side's events once when its pictures are made; decision 0172's list of costs that grow with a campaign's length gains that reading, and it is made only where the side states a belief of unknown standing.

## The figures

None is added. The aircraft and the type of an entry are a scenario's statement of a belief, a placeholder until a source gives what that command believed, as decision 0173, rule 12, says of the forces.

**History.** What the Allied command believed of the Japanese aircraft at Rabaul and the fields beside it on the evening before 7 August 1942 is in the record and is not in `data/oob`: no row holds an estimate by one side of the other's air strength. It is a named gap, with the rest of the first week of August (`docs/open-work.md`, "What the architect settles from the research"). The rows on file of what was at Rabaul are the truth (`air_unit_facts.csv`), and the truth is never written into a belief.

**The 39 days are given none by this record.** The designer ruled on Nov 28, 2026 that their beliefs stay as they are, "Leave as fog of war" (`docs/decisions/as-built/0161-the-trial.md`, ruling 6). Question 2 asks whether that still holds for this.

## What moves

Nothing, and the build shows it: `sh scripts/regenerate.sh` changes no baseline, pin, golden file or recorded game but the new scenario's own. No scenario on file states `[[believed_air]]`, and a scenario without one gives a trial the pictures it gave before, byte for byte (statement 12 of the hand calculation asserts it on scenario 93).

## How it is ordered against other work

- **Decision 0247** (being built in `crates/sim-staff`) and **decision 0253** (built after it) are in the staff. This is in `sim-core` (`believed.rs`), `sim-data` (the scenario's loader), `sim-trial` (`enemy.rs`, `assumption.rs`, `estimate.rs`, `lib.rs`), `sim-agent` (`trial.rs`) and `sim-cli` (the hand-over to a trial, `seat_trial.rs`). It meets neither and may be built beside either.
- **Decision 0176's figures** (being planned on `claude/0176-figures`) are in `sim-trial`'s estimate, and so is rule 11a: the two share `crates/sim-trial/src/estimate.rs` and the seat's words. They are not built at once: whichever is approved first is merged first and the other is built from `origin/main` as it leaves it. This one changes no estimate of a scenario that states no believed aircraft, so 0176's hand calculation does not move by it.
- **The six steps of the doctrine clean-up** are in `crates/sim-staff/src` alone. This build touches no file of theirs.
- **Stage 5.** A game of stage 5 asks trials. This build changes no trial of a scenario that states no believed aircraft, so it may merge at any time; if question 2 is answered yes, the entries for the 39 days are a change of their own and are not merged between the day stage 5's record fixes its build and the last of its games.

## The case and its test

Scenario 145 if the number is free when the build begins, `data/scenarios/145_the_enemys_aircraft.toml`, with its test `tests/scenario_145_the_enemys_aircraft.rs`, on the frozen step 1 figures. The architect moves "The hand calculation" below into the test's doc comment, word for word, before any code is delegated, with every test empty and marked "statement written, not built"; from then on it is there and nowhere else, and this section keeps one line that names the file.

## The hand calculation

Written by the architect before the code. Everything is asserted exactly. If the code disagrees, the code or the rule is wrong: no number here is changed to make a test pass, and a mismatch goes back to the architect.

### Inputs

- **The map and the bases** of scenario 50: open sea; base 1, Allied, at (0,0); base 2, Japanese, at (5,0), on the Allied side's map. A hex is 40 nm, so the bases are 200 nm apart.
- **The classes and types** of scenario 93, from `ship_classes.csv` and `aircraft_types.csv`: class 4 is a carrier of 36 aircraft; type 1 is a flying boat (patrol), type 2 a carrier scout (patrol), type 3 a dive bomber (bomber, a strike radius of 250 nm), type 4 a fighter (a reach of 250 nm). **The file of sides** of scenario 93, which gives every class and type to both sides.
- **The trial's figures:** `trial.toml` as it is (1,000 t and 500 t, seed 1942). The ground figures `ground.toml`, as scenario 93 names them, and the frozen `air_combat.toml`, as scenario 50 names it, which statements 9 and 10 need for a raid to fly. No fatigue, wear, upkeep or air supply figures.
- **Allied:** task force 1, one ship of class 1, stopped at base 1 with no order. **Japanese:** nothing, but in statements 9 and 10.
- **The trial:** trial 1, of the Allied side, from the evening before day 1, of 8 worlds unless a statement says otherwise. Each statement is this scenario with the beliefs it names and no others.

### Statements

1. **Present, by its role.** One entry: "Bombers at base 2", `at_base = 2`, bomber, 10 aircraft, present, no type named. In each of worlds 1 to 8 the enemy's half holds base 2 as before and one air group: 900,001, Japanese, at base 2, of type 3 (the lowest-numbered bomber), 10 ready, none damaged, strength 10, at rest, a patrol share of 1, normal reach, pilots not counted, no order. The eight pictures are equal. The list names the group, the entry, base 2, bomber, type 3 "by its role", 10 and present.
2. **A type named.** Statement 1's entry and a second after it: "Fighters at base 2", fighter, 6, present, `aircraft_type = 4`. Every world holds group 900,001 as in statement 1 and group 900,002: type 4, 6 ready. The list says type 4 was named.
3. **After a carrier's groups.** Statement 1's entry, and the Allied side holds one contact: 1 ship taken for a carrier, at (3,2), age 0. Every world holds ship 900,001 of class 4 with groups 900,001 (fighters, 36 / 3 = 12 of type 4) and 900,002 (bombers, 24 of type 3) aboard, as scenario 93's statement 2 makes them; the believed bombers are group 900,003, at base 2.
4. **Absent.** Statement 1's entry with the standing absent: no world holds an air group. The list says the side ruled it out.
5. **Unknown, in its turn.** In the order of the scenario's file: a believed force, "Cruisers", cruiser, 2 ships, unknown, last known at base 2 on day 0; statement 1's entry, unknown; statement 2's second entry, unknown. Over 8 worlds: the force is in worlds 2, 4, 6 and 8 (digit 0); the bombers in worlds 3, 4, 7 and 8 (digit 1); the fighters in worlds 5, 6, 7 and 8 (digit 2). Each of the eight combinations is one world. In a world with both groups the bombers are 900,001 and the fighters 900,002; in a world with the fighters alone they are 900,001. In a world an entry is not in, the list says so.
6. **After the men.** Statement 5 with one body of believed men, "Garrison", 500 men at base 2, unknown, in the file between the force and the bombers. Over 16 worlds: the force is digit 0, the men digit 1, the bombers digit 2 (worlds 5 to 8 and 13 to 16) and the fighters digit 3 (worlds 9 to 16). Over 8 worlds the fighters are in none, and each of those lists says they are not in the world.
7. **No type of the role.** Statement 1 with a file of sides that gives type 3 to the Allied side alone (made in the test, as scenario 93's test makes the one of its case 2; no new file of sides is written): the enemy has no bomber type, no group is made in any world, and the list says the group was not made for want of a type of its role. With `aircraft_type = 3` named in that scenario, the loader refuses the scenario.
8. **The loader refuses** each of: `aircraft = 0`; `at_base = 1` (the believing side's own); `at_base = 7` (no such base); no `at_base`; `role = "scout"`; `aircraft_type = 4` with `role = "bomber"`; `aircraft_type = 99`; `placeholder = true` with no note; a named type in the scenario with its `class_sides` key removed; an unknown key.
9. **Raided by them.** A game of one day: Japanese air group 5, 10 aircraft of type 3 at base 2, with the scenario's order to strike base 1; base 1 has no gun and no aircraft. The beliefs are statement 5's force and bombers, both unknown. The trial is of the Allied side from the evening of day 1.
   - On the frozen figures (`raid_recognised_chance` 0) the Allied side's event of the raid names no type: the bombers take their turn, worlds 3, 4, 7 and 8.
   - With `raid_recognised_chance` 1 (`common::altered_reference`) the Allied side's `BaseAttackedAgainst` of day 1 names type 3: the bombers are in all 8 worlds, as group 900,001 (the cruisers carry none), the list of each says they are taken as present for the raid of day 1, and the force keeps digit 0 (worlds 2, 4, 6 and 8).
   - With `raid_recognised_chance` 1 and, in place of the bombers' entry, statement 2's fighters (type 4) with the standing unknown: the raid was by type 3, so nothing raises the fighters, and they take digit 1 (worlds 3, 4, 7 and 8).
   - No peek: a game equal to the first but for a second Japanese group at base 2, air group 6, 8 aircraft of type 4 at rest with no order, which never flies, gives the Allied side the same events and the trial the same eight pictures as the first.
10. **Flown by his staff.** Statement 1's entry, and one believed intent: the Japanese side means to neutralise base 1. A trial of 2 worlds for 1 day with an empty course. In each world, on day 1, the Japanese staff forms a raid on base 1 from base 2 (200 nm against the bombers' 250) and orders group 900,001 to strike base 1; the group launches its 10 in the morning (balanced: none held back, at least 6 wanted, no escort needed), and no aircraft is lost. Without the believed intent, group 900,001 is in each world, is given no order and launches nothing. With the intent and the entry absent, no base of his qualifies, his staff hands in that it cannot meet the intent, and nothing flies.
11. **A scenario built on another** that adds statement 1's entry gives statement 1's pictures.
12. **Nothing moves without one.** Scenario 93's pictures, in each of its cases, are byte for byte what they were before this build.

13. **Set aside.** Statement 1's entry in a picture whose side's map no longer gives base 2 to the enemy (the test hands the trial a half and a view of a game in which base 2 has changed side): no group is made in any world, every world builds, and the list says the base is no longer the enemy's. With statement 5's three entries the bombers and the fighters, both at base 2, are set aside and take no turn: the force alone has a digit.
14. **Another side's entry.** A trial of the Allied side handed an entry whose `side` is Japanese is refused.
15. **The estimate.** Statement 5's bombers alone, unknown, and the Allied side's own intent to hold base 1 as the course; a trial of 2 worlds for 1 day. The bombers are in world 2 and not in world 1. The estimate of the intent names one parting, the entry "Bombers at base 2", with world 2 on one side and world 1 on the other, and its list of what was assumed holds one line for the entry under the aircraft believed at a base. A seat's words for it name the entry, base 2, 10 aircraft and "unknown", and no group's number.

### Properties

- **More believed never fewer made.** Raising an entry's aircraft from 10 to 20 changes that group's aircraft and nothing else in any picture.
- **An entry never moves another's turn but by being unknown.** Changing statement 5's bombers from unknown to present leaves the force on digit 0 and moves the fighters to digit 1.
- **No draw.** The pictures of statement 5 are the same for seeds 1942 and 7.

## How it is judged

1. The test passes as the hand calculation states.
2. `sh scripts/regenerate.sh` moves nothing but scenario 145's own new files.

## What it leaves out

- **Groups made from raids alone,** with no stated belief (weighed above). A side that states no belief of a base and is raided from it is still tried against no bomber there, and the list of what was assumed does not say that it was raided. It goes to `docs/open-work.md`.
- **Belief that changes otherwise.** A count of aircraft seen on the ground by a reconnaissance, a claim of aircraft destroyed there, and the losses a side's fighters claim take nothing from an entry and add nothing to it.
- **A check that a believed intent uses the believed aircraft** (rule 10), fighters over their own base among them.
- **An entry raised by a raid of another type of its role,** and a raid laid to one base of several (rule 6).
- **The enemy's guns and works at a base,** which stay as decision 0174, rule 5, has them.
- **The 39 days' entries** (question 2), and the research of what each command believed in the first week of August 1942.
- **A seat shown its side's beliefs.**

## Building steps

One branch and one pull request, after the designer's answers.

1. The architect moves the hand calculation into the test's doc comment, each test empty and marked.
2. `sim-core`: `BelievedAir` in `believed.rs`. `sim-data`: the key, its checks, `Scenario::believed_air`, the list of keys a scenario built on another takes. `sim-trial`: rules 4 to 11a, in `enemy.rs`, `assumption.rs` and `estimate.rs`; `Believed` gains `air`, and every place that writes a `Believed` out in full gains `air: Vec::new()`, each named in the pull request: the tests of scenarios 93, 94, 95, 96, 100, 110, 111 and 137b, `tests/common/stage_4.rs` and `crates/sim-cli/src/timing.rs` as the reviewer counted them, with no expected number of any touched. `sim-cli`: the hand-over and `seat_trial.rs`. `sim-agent`: `trial.rs`.
3. Scenario 145 and its test filled to the statements.
4. The rulebook, the glossary and `docs/commands.md` in the same pull request; the as-built notes in `docs/decisions/as-built/`.

## Questions for the designer

1. **Is a stated belief the way an enemy's aircraft at a base come into a trial?** The scenario says what the side believed was there, with a standing, and one raid by bombers the side recognised as that type turns "unknown" into "present", in every world and at every base the side believes that type may be. The architect recommends yes. The other way, making groups from the raids alone, guesses the base and the numbers from events that say neither, and is left out. Its cost is that a side with no stated belief of a base is still tried against no aircraft there however often it is raided.
2. **Should the 39 days be given such beliefs now?** For the Allied side, bombers and fighters believed at Rabaul, and the believed intents that fly them (a denial of the waters off Lunga or the neutralising of a field once the side holds one, for the bombers; a hold of Rabaul, for fighters to rise over it), each a marked placeholder until the first week of August is researched. The architect recommends not now: his ruling of Nov 28, 2026 left the 39 days' beliefs as fog of war, the entries would change every estimate of a trial on the 39 days, and they are better written once, from rows. Until then the rule is built and tested and the 39 days' trials are as they were. If he would rather have placeholders now, they are a change of their own, class 3, after this build.

## Answered by the designer on Nov 30, 2026

Put to him by the manager after the review, and answered each as the architect recommended.

1. **Is this the rule?** "Yes." A stated belief is the way an enemy's aircraft at a base come into a trial, and a raid by bombers the side recognised as that type turns "unknown" into "present". Groups made from the raids alone stay left out.
2. **Should the 39 days be given such beliefs now?** "Not yet." His ruling of Nov 28, 2026 stands: the 39 days' beliefs are left as they are, and their entries wait for the research of the first week of August 1942. The rule is built and tested, and the 39 days' trials are as they were.

## Amended on review, Nov 30, 2026

An independent reader, given the record and the files it names and not the reasoning, redid the hand calculation and found its numbers right: the digits of statements 5 and 6, the group numbers, the loader's passing of a believed neutralise of the side's own base, the raid of statement 10 and the events of statement 9. He made ten findings; those the architect checked against the code held, and each is taken.

1. **A base that is no longer the enemy's** would put a group at a base outside the enemy's half and fail every world (`invariants.rs`, `AirGroupAtUnknownBase`, `AirGroupAtOtherSidesBase`). Rule 4a and statement 13 are new.
2. **The estimate and a seat's words were not planned,** and the record said it did not meet decision 0176's work, which is in the estimate. Rule 11a and statement 15 are new; the files are named; the ordering says the two share `estimate.rs`.
3. **The inputs did not load the air combat figures** statements 9 and 10 need. Named.
4. **Rule 6 raised less than it read.** It now says what it cannot raise (fighters and flying boats; an entry by a raid of another type of its role) and that one raid raises every base's entry of the type; question 1 says the last to the designer.
5. **A trial did not refuse another side's entry.** Rule 4 and statement 14.
6. **The key is `at_base`,** as the believed forces and men have it (`crates/sim-data/src/scenario/beliefs.rs`).
7. **The files the build touches** in `tests/` and `sim-cli` are named in the building steps, and statement 7's file of sides is made in the test.
8. **Believed fighters never defend their base unless a hold is believed.** Said in rule 10 and added to question 2.
9. **Four small inaccuracies** (a believed intent has no standing; the quotation is the rulebook's; a damaged aircraft is not mended because the base has no repairs; where the entries stand against "the enemy fights supplied"). Corrected.
10. **The class and the rest of the ordering** he found right.

Not checked by the architect and left to the build to confirm: the reviewer's count of the files that write a `Believed` out in full, and the names `AssumedOf` and `AssumedThing`.
