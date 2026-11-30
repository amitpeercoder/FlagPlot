# 0255: Fighters over the transports of a landing

Status: a plan by the architect, written on Nov 30, 2026, for what decision 0148 left out, "A patrol over the beach is not flown" (`docs/open-work.md`, Next: "Fighters over the transports of a landing"). Class 3 (decision 0233): it adds an order, state, an event and a rule of the air to the engine, and changes two rules of the staff. Read by an independent review on Nov 30, 2026 and amended on it (the last section). Its questions were answered by the designer on Nov 30, 2026, each as recommended ("Answered by the designer", below). Nothing is built.

Summary: A fighter's patrol covers the hex its group is in and no other, so a carrier that stands off a landing leaves the transports with no fighter over them; the record's carriers kept fighters there through the day. A fighter group may now be ordered to keep a share of its patrol over another hex within its radius, a patrol station; the aircraft there fight a raid on that hex as any patrol does and pay for the distance in wear and fatigue. Under an order to take a place, at balanced and at press, the staff brings a carrier force in to where its fighters reach the place, and on each morning transports lie there or are due it sends half of each fighter group's patrol over them, until the place is taken and the force goes home. At preserve the force the carriers stand off as they do today and fly none. Under an order to control an island the carriers stand where they do today, and fly a station only where that is already inside their fighters' radius.

Standing: Approved by the designer on Nov 30, 2026, with his answers (the carriers come in under "take a place" only, and "preserve the force" keeps them out; half the patrol, a placeholder); class 3; nothing built; the build begins after decisions 0247 and 0253 are merged and, by the architect's recommendation, after the last of stage 5's games

## Why

Decision 0148, item 7: "A patrol over the beach is not flown. A fighter's patrol covers its own force. Cover of the transports and of the men ashore is by what the carrier strikes and finds." Its "What it leaves for later" names "a patrol over another force or over a beach, which the air rules do not have."

What is so today, read from the rulebook and the code:

- **A patrol is over its group's own hex** (chapter 5, The split): "The patrol defends the hex the group is in, against every enemy raid that attacks that side's forces or base there". The patrol of a side over a hex is the sum of its groups' there, over ships and base together (`airstrike/raids.rs`, `patrol_shares`). So transports in the carriers' own hex, or at a base with fighters, are covered already. Transports anywhere else are not.
- **The covering hex is set by the bombers** (chapter 8, Operating a carrier force, item 20): the first hex on the way to the place within the least strike radius of the bomber groups aboard. On the 39 days the Allied carriers' least bomber radius is 190 nm (the TBF-1, type 2002 of `aircraft_types_eastern_solomons.csv`) and their fighters' is 105 nm (the F4F-4, type 2000; `aircraft_type_facts.csv` row 244: the radius with no drop tank). The carriers stand up to four hexes, 160 nm, from the place, where no fighter of theirs could reach the transports if it were sent. The Japanese carriers' least bomber radius is 175 nm (type 2005) and their fighters' 261 nm (type 2003): their fighters reach from where they stand.
- **Escorts already fly to another hex and fight there,** inside the group's reach, and their sortie is noted at twice the distance (chapter 5, Which raid the escorts join; What counts as a sortie). A patrol's sortie is noted at a distance of 0.

**What the record says** (`data/oob`, the engagement `watchtower-landing`, each row read from USS Wasp's action report of 14 August 1942):

| Row | What it says |
| --- | --- |
| `engagement_positions.csv` 556 | Wasp's launching position on 7 August: 84 miles, 240 degrees from Tulagi |
| 557 | The air support force at dawn on 8 August: 87 miles, 167 degrees from Tulagi |
| `engagement_events.csv` 2453, 2454 | Four fighters over the carrier area from daylight on 7 August, eight after 0715 |
| 2456 | "A continuous attack group of 4 VF and 9 VSB was maintained over Transport Group YOKE", 7 August; an attack group kept on call, with no hour given |
| 2462, and `engagement_outcomes.csv` 4203 | "a continuous combat patrol of eight fighters over the transport area until 1200", 8 August |
| 2457, 2461 | Every fighter put in the air for the fighter director when a raid was reported |
| 2463, 2464 | The carriers asked to retire late on 8 August |

So the carriers stood inside their fighters' radius of the transports, and each kept a part of its patrol over them. Eighty-four and 87 miles are both inside the 105 nm of row 244, and a force brought in to the first hex within 105 nm stands 80 nm from the place along a row of the grid, or 69 nm where the first such hex is off the row: the rule below puts the carriers near where the rows have them with no figure set to do it. Wasp's captain judged the procedure "a correct one when enemy air opposition is weak" (`engagement_outcomes.csv` 4207).

## What was weighed and not chosen

- **A patrol mission that names a hex,** the whole patrol going there. Not chosen: a carrier with one fighter group would strip her own cover to give any, and the rows show one squadron doing both at once.
- **Fewer aircraft on station the further it is,** for the time spent on the way. Not chosen now: row 2456's report "gives no hours on station for each flight" (its note), no row gives a squadron's strength on 7 August (rows 105 and 219 of `air_unit_facts.csv` are for 24 August, 28 and 25, in dispute), and so no row sizes it. The chapter's own limit is "a hard reach ... no partial effort", and an escort fights at full strength at the end of its reach. Distance is paid in wear and fatigue, which already read a sortie's distance. It is left out by name.
- **Moving the covering hex only on the days transports are there.** Not chosen: a carrier task names one hex, and a hex that changes by the day is a second rule of where a force stands.
- **Leaving the covering hex where the bombers put it** and flying a station only where it happens to be in the fighters' radius. Not chosen: on the 39 days it never is, and the rule would do nothing where the record is.
- **The staff's cover task for a run** (chapter 8, Escorting and covering a run) given fighters from a base. That is a patrol over another force by land fighters: the order below allows it, and no doctrine gives it here.

## The rule as planned

### The engine: a patrol station

1. **The order.** `set_patrol_station` for an air group names a hex of the map and a share from 0 to 1, or names nothing and clears the station. It is a standing order, as a patrol share is. It is refused for a hex off the map and for a share outside 0 to 1, each with a reason of its own, and accepted for any group at any hour; it does nothing for a group that is not on combat air patrol. A scenario's orders and a seat's may give it; there is no scenario key for a group that starts with one.
2. **The split.** A fighter group on combat air patrol is split as today: of the F aircraft it is able to fly, its patrol is F times its patrol share, cut, and the rest are its escorts. Where the group has a station, the station's hex is not the group's own, and the air distance from the group's hex to the station is no more than its type's strike radius (the radius, whatever the group's reach order), the **station part** is the patrol times the station share, cut to a whole number, and the **home part** is the rest of the patrol. Otherwise there is no station part and the patrol is the home part, as today. The test is made in each daylight pulse on where the group then is.
3. **Escorts that do not go** join the home part, as today they join the patrol (chapter 5, Which raid the escorts join). They never join the station part.
4. **The patrol over a hex** is the sum, for one side, of the home parts of its fighter groups in the hex and the station parts of its groups whose station it is. Everything a patrol does is then as it stands: it defends that side's forces and base in the hex against every raid on them, it is divided among the raids there, it is fired on by their escorts and fires at them and at the bombers. A group with both parts is in two pools, and the hits a pool takes come off a group only up to what it has in that pool.
5. **A pilot of the station part** shot down draws as a patrol's pilot does, where the group's pilots are counted (the same draw, `PatrolPilot`): at `air_combat.toml: crew_recovered_beside_own_force` where a ship of the group's side is afloat in the station's hex, else at `crew_recovered_over_own_base` where a base of its side is in that hex, else at `crew_recovered_open_sea`; the ships and the base are read as they stand when the loss is taken. The home part's pilots draw as today.
6. **Its sortie.** The station part is noted in each daylight pulse it is flown as a sortie of a kind of its own, the patrol station (a value of `SortieKind` added at the end), of its aircraft, at twice the air distance from the group's hex to the station, after the home part's sortie and before the escorts'. An aircraft lost from the station part comes off this sortie and no other, and one lost from the home part off the home part's: today a loss comes off the group's first sortie of its kind (`upkeep.rs`, `note_loss`), which with two sorties of one kind would leave shot-down aircraft in the station's sortie to be worn and landed. Wear, fatigue (the group's longest sortie) and the supply for sorties read it as they read a patrol's, the supply at the patrol's figure. It is never rolled for running out of fuel: it is inside the radius. Its aircraft are in the air as any sortie's are, and where the group's deck is lost they come home to no deck from the ship's hex, as escorts do (chapter 5, Coming home to no deck).
7. **The event.** `PatrolStationFlown` (the group, the hex, the aircraft, the distance one way) is recorded for each group in each daylight pulse its station part has an aircraft, caused by the group's mission order, its share order and its station order. It is one of the events that say the group flew. Nothing is recorded where none goes. The group's side sees it whole; the enemy sees nothing of it.
8. **What can be asked.** `measure`'s choice `fighter_split` for a side's own group gives the home part, the station part and the escorts, and where a station is ordered and none goes, why: not on patrol, or the distance against the radius.
9. **State.** An air group gains its station (the hex and the share, or none) and the order that set it. They are hashed in their place and named in `hash::name_every_field`; a picture of a world carries them; a group made by any rule (a scenario's without the order, a group formed where aircraft landed, a trial's) has none. A rebase leaves the order as it is, and the test of rule 2 is made from the new base. No draw is added.

### The staff: where the carriers stand, and the station

10. **The covering hex of a take, at balanced and at press.** For a carrier task formed under a "take a place" (chapter 8, Operating a carrier force, Under take a place, item 20), the reach is the least strike radius, at normal reach, among the bomber groups aboard, and, where the risk of the end is balanced or press on the morning of the forming and a fighter group aboard that may be used has a smaller radius, that fighter group's. The reason names the group that sets it, as today. At preserve the force the reach is the bombers' alone, as today. With no bomber group aboard the hex is the hex the force is in, as today. "Moved to look" (the item 25 of Under take a place) uses the hex this gives. The hex is chosen once, when the task is formed, as today: a risk changed afterwards does not move the force. So an end set to preserve the force after the forming leaves the carriers at the near hex until the commander moves them, and an end raised from preserve the force leaves them at the far one, where rule 11's stations are ordered and the engine flies none; the reason of rule 14 says so each morning.
10a. **Under "control an island" the covering hex is as it is today,** by the bombers alone (Under "control an island", item 25). An island is never marked complete and its carrier tasks are never sent home, so a hex inside the fighters' radius would hold the carriers there for as long as the order stands; the designer chose this course ("Answered by the designer", 1).
11. **The station.** On each morning a carrier task is served whose risk, read up the tree that morning, is balanced or press, the staff finds **the place**: for a task under a "take a place" that is released and not met, that take's hex; for a task under an island's denial, the hex of the first take of the island's tree, in the island's order, whose plan is released and whose place is not the side's, whatever the force's bombers reach. Where there is a place it looks for **transports at the place**: a task force of the side's on the transport mission with a ship afloat that lies in the place's hex; or one that is under way and not halted, has the place's hex among the waypoints of its route not yet reached, and that the engine's forecast of the route through those waypoints in their order (`forecast_route`, `entered_in`) has entering the place's hex on the day now beginning. A force halted short of the place is not counted until it is under way again. Where there are any, each fighter group aboard that item 1 sets to the patrol is ordered a station at the place's hex with a share of `STATION_SHARE`, where it has not that station already. Where there are none, or no place, a group aboard whose station the staff ordered is ordered to clear it. The staff does not test the radius: the engine does, in each pulse, on where the force then is.
12. **At preserve the force** no station is ordered, and a group aboard whose station the staff ordered is ordered to clear it: the fighters are the force's own.
13. **When the place is taken.** On the first morning the end is met, with the route home of item 24, each group aboard whose station the staff ordered is ordered to clear it. Under an island rule 11 clears it on the first morning it finds no place.
13a. **A station the commander ordered is his.** The staff clears and changes only a station set by an order of its own, read from the order that set it. A group whose station a seat ordered is given no station order by the staff, and the reason says so. A force the commander holds is not served, as today, and its groups' stations stand as they are.
14. **Reasons.** The reason of a station gives the place, the transports there or due and the pulse they are due in, each group's patrol and the part sent, and the distance from the hex the force is in to the place against the group's radius; where the distance is the greater it says none will go from there.
15. **The figure.** `STATION_SHARE` is one half, a constant of the doctrine in `sim-staff`, the same at balanced and at press, and a placeholder, marked so where it is written. The rows do not settle it. On 7 August four fighters were kept over the transports (row 2456, as part of an attack group, with no hour) beside four over the carriers from daylight and eight after 0715 (rows 2453 and 2454): a half at most early, a third for most of the day. On the morning of 8 August eight were over the transports (row 2462) and no row gives the carriers' own. One half is the architect's choice between a third and what 8 August may have been; it is exact in fixed point, where a third of a patrol of 12 cuts to 3. Saratoga's and Enterprise's patrols over the transports are a gap, no row holding them, and so is any squadron's strength on 7 August. Because the share is of the patrol, and the patrol share falls as the risk rises, press puts fewer fighters over the transports than balanced (a patrol of 6 gives 3, a patrol of 3 gives 1), and at balanced the carriers' own patrol is halved on those days; question 3 says so.

## What it amends

- **Decision 0148, item 7** ("A patrol over the beach is not flown") and its "What it leaves for later" ("A patrol over another force or over a beach"), which rules 1 to 9 and 11 replace for the beach; item 2 (the reach), by rule 10; item 8 ("its groups are left as they are"), by rule 13.
- **Chapter 5:** The six missions (combat air patrol: "over its own hex"), Air group orders, The split, Which raid the escorts join, The patrol divided among raids, Aircraft lost (the pilot of a patrol), What counts as a sortie, and Known limits. **Chapter 1:** Air group orders and Every reason an order is refused, the events a side sees, The state hash.
- **Chapter 8, Operating a carrier force, Under take a place:** items 20, 22 ("A fighter group aboard is the force's cover: it is given no order by this"), 23 ("A fighter's patrol covers its own force and is not flown over a beach") and 24; **Under "control an island":** item 27, and `island.md`'s row that names the covering hex, which gains a pointer. (The page numbers two items 25 and two 26; each is named here by its section.)
- **Chapter 5 also:** Coming home to no deck and Fire among a carrier's aircraft (the aircraft in the air), A group lost with its ship, and `measure`'s choices.

When this is built its text moves to those sections, and the glossary's "Covering hex" is rewritten and "Patrol station", "Station part" and "Home part" are added.

## What a side learns by it

Of the enemy, nothing new. A side sees its own order accepted, its own `PatrolStationFlown`, and its own patrol's fights and losses as it sees them today. The attacker sees his own losses and nothing of where the fighters came from. The checks of the order are made on the hex and the share alone. The staff reads its own forces, routes and groups.

## Rule card

| | |
| --- | --- |
| Reads | An air group's mission, patrol share, station and aircraft able to fly; its hex and the station's; its type's strike radius; the side's ships and bases in the station's hex (rule 5). The staff: its carrier tasks and their risk, its transport forces, where they lie and the engine's forecast of their routes, the groups aboard and their stations |
| Writes | An air group's station and its order (by the order alone). Through the patrol as it stands: aircraft and pilots lost, the sorties of the pulse, and by them wear, fatigue and supply |
| Reuses | The split, the patrol over a hex and all its fights; the sortie and what reads it; the three chances of a crew recovered; the escorts' way of flying to another hex; the carrier doctrine's patrol (item 1); the forecast of a route |
| New | One order, one field of an air group with its order, one event, one constant of the doctrine |
| Draws | None new. The patrol's draws are keyed as they are |
| Events | `PatrolStationFlown`, the side's own |
| Versions | The state's layout, the rules label, the saved game's version, the agent interface's version and the doctrine's label each rise by one from where they stand when this is built |

Why two shares on one patrol: the patrol share divides a group between its patrol and its escorts; the station share divides the patrol between two hexes. They are not two limits on one quantity.

**Determinism.** No floating point: each part is a product of fixed-point numbers cut once. No draw is added and no stream is shared: a patrol group's pilot draws are keyed on the group and the escort group that fired, and an escort group fires at one hex in a pulse. Groups and forces are walked in number order.

**Truth and belief.** The engine's test reads the truth of the group's own side. The staff reads its side's view and gives orders; nothing of the enemy is read.

## What moves

16. **Every pin** of `tests/golden/pinned_hashes.txt`, for the state's layout; and the labels wherever a file carries them (the recorded games, their `README.md`, the browser's pack, `docs/commands.md`, the rulebook's pages that state them).
17. **Games that play differently:** only a game in which a carrier force serves a take or an island at balanced or press and either a fighter group aboard has a smaller radius than the bombers (the force stands nearer) or transports lie at the place or are due (stations are ordered, and with fatigue or wear loaded the fighters tire and wear by the distance). Expected, and to be shown, not assumed:
    - scenarios 73 and 83, whose hand calculations this record restates (below); with them the digest of scenario 73's staff orders that scenario 77 pins (`EARLIER_STAFF_DIGESTS`), scenario 130's digest rows for `73_carrier_cover.toml` and `83_a_force_moved_to_look.toml` (part F), and scenario 129's statement 18, which plays scenario 73's game, each remade or restated on the architect's word;
    - the 39 days wherever a side with carriers states "control an island" or "take a place": `stage-3-proof/07a_slice.toml`, `07b_slice.toml` and `07c_slice.toml`, the files of stage 4's proof, the table's copies, the wide map's 39 days, and scenario 130's digest rows for them. By rule 10a the carriers of an island stand where they stood. The Japanese carriers there are inside their fighters' radius of the place (175 nm against 261), so on each morning their transports are at a place not yet theirs, or due, half of each fighter group's patrol flies up to 350 nm out and back and tires by it. The Allied carriers' fighters do not reach (up to 160 nm against 105): their stations are ordered and the engine flies none;
    - every other scenario from 67 on in which a carrier force serves a take at balanced or press, which the list of item 19 finds;
    - the three games for play (the Eastern Solomons over five days, the Coral Sea and Midway) where a side's carriers serve a take or an island, and with them the band of 650 in 1,000 (`docs/engineering/roles-and-tests.md`), which is read again for each that moves;
    - any pin and any file under `crates/sim-cli/tests/run_baseline/` of such a game.
18. **Games expected not to move but for the pins and the labels:** every game with no carrier task under a take or an island; every game whose carriers there are at preserve the force; the battles of step 2 (no staff), whose measures and reports stand; the ladder's rungs 1 and 3. A game with a carrier task under a take or an island gains orders, and so moves in its staff's hand-ins, even where no aircraft flies differently.
19. **The build's first step is a list, before anything is remade** (as decision 0247, rule 12, and decision 0253, item 14): every baseline, digest row, recorded game and proof file that differs but for a hash or a label, each with `scripts/compare-scenarios.sh`'s result. The architect reads each and says which are remade. A game on the list of item 18 that moves is a finding and stops the build.
20. **The closed proofs are not judged again.** Stage 3's proof and stage 4's were run and ruled on; their reports and the designer's rulings stand as written. On the 39 days the Japanese carriers will keep fighters over their transports at a place and tire by it; the Allied carriers, under an island, will not move and will fly none. What that does to losses on either side, to conditions 3 and 13 of stage 4's proof on the Japanese side and to the scale of the 39 days (decision 0251) is not known, and is reported from the list of item 19, with the margin of the 39 days at 1,000 seeds before and after. Nothing is tuned to it, and there is no second judgement.
21. **The staff's and the engine's time** is measured before and after with `sim-cli time`: one forecast of a route for each transport force under way on each morning a carrier task is served.

## How it is ordered against other work

- **Decision 0247** (the staff cruises unless it chases) is being built in `crates/sim-staff`, in `carrier.rs`, `cover.rs` and `air.rs` among others: the files of rules 10 to 14. **This build begins only after 0247 is merged.** Scenario 73's days, which the statements below stand on, are read again by the architect on the base 0247 leaves before the hand calculation is moved into the test.
- **Decision 0253** (approved, built after 0247) raises the doctrine's label and remakes pins and recorded games. **This build begins after 0253 is merged,** so that the two lists of what moves are not mixed and conditions 3 and 13 are read on 0253 alone. The two rules do not meet: 0253 is in the supply doctrine and the island's pool.
- **Decision 0176's figures** (being planned on `claude/0176-figures`) are in `sim-trial`. This build is in `sim-core` and `sim-staff` and meets it only at the labels; whichever is merged second takes the labels as it finds them. A trial's worlds are played by the staffs, so an estimate of a landing under carrier cover changes with this rule: 0176's hand calculation, if it stands on such a landing, is read on the base it is built from.
- **Decision 0254** (the enemy's aircraft at a base, in a trial), this record's companion, moves nothing and may be built before or beside this.
- **Stage 5.** The 39 days move (item 20). This build merges before stage 5's record fixes its build, or waits until the last of stage 5's games; it is not merged between. The architect's recommendation is after: stage 5 is nearer than this build, and its games should be played on the staff the closed proofs had.
- **The six steps of the doctrine clean-up** keep every hash and every recorded word; step 6 (the look-ups) is in most files of `crates/sim-staff/src`, `cover.rs` and `carrier.rs` among them. **The steps do not wait for this build.** They follow decisions 0247 and 0253 as `docs/open-work.md` has them, and stage 5 does not wait on them. This build, coming after stage 5's games, is built on whatever base the steps have left, and is never built beside a step: if one has begun when this build is to begin, it waits for that step to merge. A step is shown to move nothing on the base it starts from, whichever side of this build that is.

## The cases and their tests

- **The engine:** scenario 146 if the number is free when the build begins, `data/scenarios/146_a_patrol_station.toml`, with its test `tests/scenario_146_a_patrol_station.rs`, on the frozen step 1 figures with the fatigue figures loaded and the wear, upkeep and supply figures not.
- **The staff:** scenario 73, `tests/scenario_73_carrier_cover.rs`, whose hand calculation the architect restates as below; and one variant of it in scenario 146's file for rule 10.

The architect moves "The hand calculation" below into the two tests' doc comments, word for word, before any code is delegated, with every new test empty and marked "statement written, not built"; from then on it is there and nowhere else, and this section keeps one line that names the files.

## The hand calculation

Written by the architect before the code. Everything is asserted exactly, except what each roll hits, which is the air rules' draw; where a statement depends on a draw it says so and gives the bound. If the code disagrees, the code or the rule is wrong: no number here is changed to make a test pass, and a mismatch goes back to the architect.

### Figures

A hex is 40 nm. The placeholder fighter (type 4) has a strike radius of 250 nm, no pilot armour and no self-sealing tanks; the placeholder dive bomber (type 3) the same radius and neither protection. `fighter_hit_chance` is 0.3, `patrol_drawn_off_share` 1 and `patrol_before_attack_share` 1. A group that flew in a daylight pulse gains 3 and 2 for each 100 nm of its longest sortie, there and back; one that did not loses 5; nothing changes at night. A group is able to fly its ready aircraft times 100 less its fatigue, over 100, cut. A base strike launches once a day, in the morning where the base is in reach then.

### Scenario 146, the engine: inputs

A placeholder map of its own, `data/map/placeholder_patrol_station.toml`: open sea for q from 0 to 12 and r from 0 to 6, with (10,0) and (10,5) coast hexes. The game is 2 days. No staff plays.

- **Allied.** Base 2 at (10,0), with no gun, no aircraft and no man. Task force 1, on the carrier mission: ship 1, a placeholder carrier, stopped at (4,0) with no route. Aboard her, air group 1: 12 fighters of type 4, all ready, pilots not counted. Task force 2, on the transport mission: ship 2, a placeholder transport, stopped at (10,0). The scenario's orders of day 1 for group 1, in this order: the combat air patrol mission; a patrol share of 0.5; `set_patrol_station`, the hex (10,0), the share 0.5.
- **Japanese.** Base 3 at (10,5), with no gun. Air group 5 at base 3: 10 dive bombers of type 3, all ready, with the scenario's order of day 1 for the base strike mission at base 2.
- **Distances.** (4,0) to (10,0): 6 hexes, 240 nm. (10,5) to (10,0): 5 hexes, 200 nm. (4,0) to (10,5): 40 times the root of 36 + 25 + 30 = 91, 381.6, 382 nm: the carrier is beyond the bombers.

### Scenario 146: day 1

1. **The morning's split.** Group 1 is able to fly 12. Its patrol is 12 x 0.5 = 6 and its escorts 6. The station is 240 nm away, inside 250: the station part is 6 x 0.5 = 3 and the home part 3. No raid leaves the carrier, so the escorts stay on deck and join nothing.
2. **`PatrolStationFlown`:** group 1, (10,0), 3 aircraft, 240 nm, in the morning, caused by its mission, share and station orders. The Japanese side is shown no such event.
3. **The raid.** Group 5 launches 10 at base 2. The Allied patrol over (10,0) is 3, and the one raid's share is 3. It has no escort, so nothing fires at the patrol. The patrol fires: none is drawn off (D = 0), the rest is 3, none goes at escorts (X = 0), and 3 shots go at the bombers, all before the attack, at 0.3 x 1 x 1 = 0.3: expected 0.9. `AirFight`: firer group 1, at group 5, 3 shots, chance 0.3, expected 0.9. Its hits, h, are drawn: 0 to 3. The bombers that attack base 2 are 10 - h.
4. **The sorties of the morning** for group 1: a patrol of 3 at 0 nm, then a patrol station of 3 at 480 nm. It gains 3 + 2 x 4.8 = 12.6: fatigue 12.6. Group 5 gains 3 + 2 x 4 = 11.
5. **The afternoon.** Group 1 is able to fly 12 x 0.874 = 10.488, cut to 10. Its patrol is 5 and its escorts 5; the station part is 5 x 0.5 = 2.5, cut to 2, and the home part 3. `PatrolStationFlown`: 2 aircraft. No raid flies: the strike is once a day. Group 1 gains 12.6 again: 25.2 at the end of day 1. Group 5 loses 5: 6.
6. **No aircraft of group 1 is lost** on day 1, and it has 12 ready at its end.

### Scenario 146: the morning of day 2

7. Group 1 is able to fly 12 x 0.748 = 8.976, cut to 8: a patrol of 4, a station part of 2, a home part of 2, escorts 4. Group 5 launches what it is able to fly of its 10 - h at fatigue 6 (with h = 0, 9.4 cut to 9). The patrol over (10,0) is 2: 2 shots at the bombers at 0.3, expected 0.6.

### Scenario 146: what must always hold

8. **Without the order** (the same game with no `set_patrol_station`): the patrol of 6 is all over (4,0); no `PatrolStationFlown` and no `AirFight` is recorded on either day; group 5 attacks base 2 with 10 on day 1; group 1 gains 3 in each pulse and has fatigue 6 at the end of day 1. But for the state's layout, this game is the game the engine plays today.
9. **Beyond the radius** (the carrier stopped at (3,0), 280 nm from the station): the order is accepted; no station part flies and no `PatrolStationFlown` is recorded; the patrol of 6 is over (3,0); the raid meets no patrol; group 1's fatigue at the end of day 1 is 6. `measure`'s `fighter_split` for group 1 gives a home part of 6, a station part of 0, escorts 6 and the reason: 280 nm against 250.
10. **Cleared.** With a second order on day 2, `set_patrol_station` with nothing named, day 1 is statements 1 to 6 and on day 2 no station part flies.
11. **The parts add up.** In every pulse of every game here the home part and the station part are the patrol, and the patrol and the escorts are the aircraft able to fly.
12. **A larger share never puts fewer over the station.** With a station share of 1 the morning's parts are 6 over (10,0) and 0 over (4,0), the raid's share is 6 and 6 shots go at the bombers, expected 1.8; with a share of 0, statement 8's fights.
13. **The order refused:** for the hex (40,0), off the map; for a share of 1.5; for a share of -0.1. Accepted for group 5, a bomber group, and it does nothing.
14. **With an escort.** Add Japanese air group 6 at base 3: 8 fighters of type 4, with the scenario's orders of day 1 for the combat air patrol mission and a patrol share of 0, and give group 1 its pilots counted, 12. On the morning of day 1 group 6's escorts are 8 and go with the raid ((10,0) is 200 nm from them, inside 250): `EscortsSent`, 8. The raid is 18 aircraft and its share of the patrol over (10,0) is 3.
    - The escorts fire at the patrol: 8 shots at 0.3, expected 2.4. Their hits, k, are drawn. Group 1 loses the smaller of k and 3, never more, though it has 12 ready: only its station part is in that pool.
    - The patrol fires: all 3 are drawn off by the escorts (D = 3), nothing is left (R = 0), so 3 shots go at the escorts at 0.3, expected 0.9, and none at the bombers. All 10 bombers attack.
    - Where group 1 lost an aircraft, its pilot draws at `crew_recovered_beside_own_force`, for ship 2 is afloat at (10,0); the breakdown of the `AircraftLost` names that chance. In the same game without task force 2 it names `crew_recovered_over_own_base`, for base 2 is the side's. (With both frozen figures at 1 no pilot is lost in either; the test changes one figure to 0 with `common::altered_reference` to tell them apart: with `crew_recovered_over_own_base` at 0 and no task force 2, group 1's pilots at the end of the morning are 12 less the aircraft it lost.)
14a. **A loss comes off its own sortie.** Statement 14's game with the frozen `air_upkeep.toml` loaded (`wear_base_chance` 0.05, `wear_chance_per_100_nm` 0.02). With m the aircraft group 1 lost in the morning, the smaller of k and 3: its `AircraftWorn` of the morning for the patrol is of 3 aircraft at 0 nm, at a chance of 0.05; its `AircraftWorn` for the patrol station is of 3 - m aircraft at 480 nm, at 0.05 + 0.02 x 4.8 = 0.146; and where m is 3 no `AircraftWorn` is recorded for the station, for no aircraft came back. Never is the patrol's sortie cut by a loss over the station.
15. **Replays.** The game of statements 1 to 7 saved and replayed gives the same hashes day by day, and a world built from its picture at the end of day 1 holds group 1's station and plays day 2 as statement 7.

### Scenario 73, the staff, restated

Scenario 73 as it stands on `origin/main` today (its inputs, the landing's days and the covering hex are unchanged: the fighters' radius is the bombers', 250 nm, so rule 10 moves nothing and the reason of the forming still names group 3). Task force 2 sails at hour 96 and arrives at B, (10,0), at hour 136, in the morning pulse of day 6.

16. **Days 2 to 5:** the carrier's orders are as they were. On the morning of day 5 task force 2 lies stopped at A with no route in the side's view, and on no earlier morning is it under way: no station is ordered.
17. **The morning of day 6.** Task force 2 is under way with (10,0) ahead, and the forecast of its route has it enter (10,0) on day 6, in the morning. The risk is balanced. Group 1, which item 1 sets to the patrol, is ordered a station at (10,0) with a share of 0.5: one order, where the carrier had none on day 6. Its reason gives B, task force 2 due in the morning of day 6, a patrol of 6 and 3 sent, and 240 nm against 250.
18. **Day 6, in each daylight pulse:** group 1 is able to fly 12 (no fatigue figures are loaded): a patrol of 6, of which 3 over (10,0) and 3 over (4,0), and 6 escorts, which go with group 3's raid on base 2 in the morning as they did. `PatrolStationFlown`, 3 aircraft at 240 nm, in the morning and in the afternoon. There is no Japanese aircraft: nothing is fought.
19. **The morning of day 7.** The intent is met: group 1 is ordered to clear its station, and the force is routed to A. Two orders, where the carrier had one.
20. **The count.** The carrier is given 8 orders on day 2, 2 on day 3, 1 on day 6 and 2 on day 7; the transports 8: twenty-one in all, where there were nineteen, and six staff commands as before. No staff order is refused, and no aircraft is lost.
21. **Press.** The patrol share is 0.25: on day 6 the patrol is 3 and the station part 3 x 0.5 = 1.5, cut to 1.
22. **Preserve the force** is as it is restated in scenario 73 today: the plan is never released and the carrier is given no order.

### Scenario 83, the staff, restated

Scenario 83 as it stands on `origin/main` today: scenario 73's inputs with the carrier moved to look on day 1. Its transports sail at hour 120 and arrive at hour 160, in the morning pulse of day 7; base 2 changes side at the end of day 7.

22a. **The morning of day 7:** group 1 is ordered a station at (10,0) with a share of 0.5, one order where the carrier had none. **The morning of day 8:** the station is cleared beside the route to A, two orders where there was one. On the morning of day 6 the transports lie stopped at A with no route in the side's view, and no station is ordered. The carrier and her groups are given fifteen orders, where there were thirteen, and with the landing's seven twenty-two in all, where there were twenty.

### The covering hex (rule 10), a variant in scenario 146's file

Scenario 73 with group 1 of a type of scenario 146's own, "Placeholder short fighter" (type 6, the first id no placeholder types file has given: 5 is scenario 116's dive bomber; a fighter, a strike radius of 200 nm, otherwise as type 4), in a types file of its own, frozen beside the others.

23. **At balanced,** on the morning of day 2 the reach is 200 nm, set by group 1. Along the row, (4,0) is 240 nm from B and (5,0) is 200 nm: the covering hex is (5,0), 200 nm from A and from B. The reason of the forming names B, the force's hex (0,0), the reach 200 nm and group 1, and (5,0) with its two distances. Only the forming is asserted: the passage is decision 0247's.
24. **At preserve the force with type 6, and at balanced with type 4,** by a test of the forming alone in `sim-staff` (scenario 73 is never released at preserve the force): the reach is 250 nm, set by group 3, and the hex is (4,0). By the same kind of test: a carrier task formed under an island's denial with type 6 aboard, at balanced, has the reach 250 nm (rule 10a); a transport force halted short of the place is not counted, and is counted on the morning it is under way again (rule 11); and a station a seat ordered is neither changed nor cleared by the staff (rule 13a).

## How it is judged

1. The two tests pass as the hand calculation states.
2. The list of item 19 shows that nothing moved where no carrier force serves a take or an island at balanced or press.
3. The 39 days' margin before and after is reported (item 20). Nothing is tuned to it.

## What it leaves out

- **Fewer aircraft on station the further it is,** and a patrol's time in the air at all: a named gap in the rows (weighed above).
- **A patrol over another force by the staff:** fighters from a base over a run or a force at sea, a carrier's over another force (Ryujo over the convoy on 24 August, row 2467). The order allows each; no doctrine gives one.
- **Cover of ships that unload at a place already taken.** The station ends when the take is met. On 8 August the transports unloaded for a day after the field was taken.
- **Bombers kept over the beach on call** (the nine scout bombers of row 2456): support of the men ashore from the air is not built.
- **Every fighter put up when a raid is reported** (rows 2457 and 2461): there is no warning and no fighter director (chapter 5, Known limits).
- **The carriers leaving when the cover has cost too much** (rows 2463 and 2464): a force goes home for fuel and when the place is taken, and for nothing else.
- **A covering hex chosen against the enemy's bases,** which decision 0148 left and this leaves.
- **Carriers of an island that come in for its landings and stand off after:** a covering hex that changes while a task stands (rule 10a; question 1).
- **A covering hex reckoned again when the risk changes** (rule 10).
- **A station share the commander names,** and the order on the table: a seat may give the order to a group directly; no limit of an intent carries a share, and nothing of `table/` changes in this build.
- **A station beyond the radius on extended reach.**

## Building steps

One branch and one pull request, after the designer's answers and after decisions 0247 and 0253 are merged.

1. The architect reads scenario 73 on that base, then moves the hand calculation into the two tests' doc comments, each new test empty and marked.
2. The engine: rules 1 to 9 in `sim-core` (the new value of `SortieKind` and what reads a sortie's kind among them), the order in `sim-data`'s scenario orders, `sim-agent`'s orders and `sim-cli`'s export, `side_events.rs` for the new event, the hash and its version; scenario 146 filled to statements 1 to 15. At this step no game on file may move but for the pins: shown before step 3.
3. The list of what differs (item 19), made by a first build of rules 10 to 14 with nothing remade; the architect reads it.
4. Rules 10 to 15 in the carrier's cover, with unit tests of the reach by risk and of the transports found; scenarios 73 and 83 and the variant filled to statements 16 to 24; the labels raised.
5. The baselines, pins, digest rows and recorded games remade as the architect ruled on the list; the band read again for each game for play that moved.
6. The rulebook and the glossary in the same pull request; the as-built notes in `docs/decisions/as-built/`; the report of item 20 and the times of item 21.

## Questions for the designer

1. **Do the carriers come in to where their fighters reach the landing, and under which orders?** Under an order to take a place, at balanced and at press, the staff would stand a carrier force at the first hex from which its fighters, and not only its bombers, reach the place: for the Allied carriers of August 1942 about two hexes from the place, where the record has them (84 and 87 miles from Tulagi), in place of up to four. They are then inside the reach of whatever bombs the landing until the place is taken, when the staff sends them home. Wasp's captain called the procedure right "when enemy air opposition is weak". **The architect recommends yes for an order to take a place, and no for an order to control an island.** An island's order never ends and its carriers are never sent home, so there the near hex would hold the carriers two hexes from the island for as long as the order stands, the whole 39 days, where Fletcher left on the second evening. The cost of that recommendation is that on the 39 days as the proofs state them, with both sides ordered to control islands, the Allied carriers stay out of their fighters' radius and put no fighter over the transports: the rule is in the game and the Allied staff does not use it there. A commander who wants the cover orders the taking of the place and names the carriers. Carriers of an island that come in for its landings and stand off after need a covering hex that changes by the day, and are a record of their own if he wants them.
2. **Is "preserve the force" the way he keeps them out?** At preserve the force the carriers would stand where the bombers put them, as today, and fly no fighter over the transports. The architect recommends yes: it is the one lever he has on an order, it is already what makes a carrier force keep three quarters of its fighters overhead and close on nothing, and it needs no new limit. One thing he should know: the hex is chosen when the carriers are first sent, so changing the risk afterwards changes the fighters' orders and not where the carriers stand.
3. **Is half of the patrol the share over the transports?** The rows do not settle it: one carrier's report has a third for most of 7 August and no comparison for 8 August, and there is no row for the other two carriers. The architect recommends half, as a marked placeholder of the doctrine that a later record may move when Saratoga's and Enterprise's reports are read. Two things follow from its being a share of the patrol and not of the squadron. At balanced a carrier's own patrol is halved on the days she covers transports. And at press, where a quarter of the fighters are the patrol and the rest go with the strikes, fewer fighters are over the transports than at balanced (1 of 12 against 3 of 12 in the test's game). If he would rather the transports' cover did not thin as he presses, the share is taken of the whole squadron instead, and the architect restates the numbers. A commander can already order a station and its share of a group directly; no limit of an order carries one.

## Answered by the designer on Nov 30, 2026

Put to him by the manager after the review, and answered each as the architect recommended.

1. **Under which orders do the carriers come in?** "Take a place" only. Under an order to take a place, at balanced and at press, the carriers stand where their fighters reach the place; under an order to control an island they stand where they do today (rules 10 and 10a as written). The cost said in the question stands: on the 39 days as the proofs state them the Allied staff flies no fighter over the transports.
2. **Is "preserve the force" the way he keeps them out?** He was not asked this apart. The answer he chose to question 1 was put to him with the words that "preserve the force" keeps them out, and he chose it: it is recorded as accepted within that answer (rules 10 and 12 as written).
3. **Is half of the patrol the share?** Half the patrol, a placeholder. The share stays a share of the patrol and not of the squadron, so press puts fewer fighters over the transports than balanced, as the question said.

## Amended on review, Nov 30, 2026

An independent reader, given the record and the files it names and not the reasoning, redid the hand calculation of scenario 146 and of scenario 73's days and found the numbers right: the splits and cuts, the patrol's shots, the fatigue, the air distances, that escorts with no raid stay on deck, that a strike on a base is met by the patrol in its hex, the hours of scenario 73 and its count of twenty-one. He made fifteen findings. The architect checked the first four, the reach on file and scenario 83's days against the code and the data; they held. Each finding is taken as follows.

1. **The list of what moves missed tests that would fail:** scenario 83 (thirteen and twenty become fifteen and twenty-two), scenario 77's pinned digest of scenario 73, scenario 130's two digest rows, scenario 129's statement 18. Added to item 17; scenario 83 is restated (statement 22a).
2. **The 39 days were misdescribed.** An island never ends, so the near hex would have held the Allied carriers for the whole order, not "until the island is theirs"; and the least bomber radius on file is the TBF-1's 190 nm, four hexes, not 200 and five. Corrected throughout, and the design changed on it: rule 10 is now for a take alone and rule 10a leaves an island's carriers where they stand, with question 1 putting both courses and their costs to the designer.
3. **A loss over the station would come off the home part's sortie** (`upkeep.rs`, `note_loss` takes the first sortie of the kind), leaving shot-down aircraft to be worn and landed. Rule 6 gives the station a sortie kind of its own; statement 14a is new.
4. **Aircraft type 5 is taken** (scenario 116's dive bomber). The variant's type is 6.
5. **Rule 11 could not be decided from the forecast as written.** It now says which waypoints, that a halted force is not counted, and what "ahead" means; a test is named in statement 24.
6. **The staff would have cleared a station the commander ordered.** Rule 13a.
7. **Press puts fewer fighters over the transports than balanced.** Said in rule 15 and put in question 3, with the other course.
8. **The Japanese side moves too:** its carriers are inside their fighters' radius today. Said in items 17 and 20.
9. **The figure of one half was overstated.** Rule 15 now says what each row gives and that the figure is a placeholder; the captain's judgement (row 4207) is cited.
10. **Scenario 146's inputs were underspecified:** a map of its own, and the mission and the share given by the scenario's orders.
11. **The ordering would have held the six steps past stage 5.** The steps no longer wait on this build.
12. **Two risks were read with the case between them undecided.** Rule 10 says the hex is chosen once and what follows either way; question 2 tells the designer.
13. **Engine cases left open:** coming home to no deck, when rule 5 reads the hex, a held force, and an island's place that depended on the bombers' reach. Rules 5, 6, 11 and 13a say each.
14. **Missing and ambiguous references** in "What it amends". Corrected.
15. **The status line was ahead of the record.** It is true now.

One point was not taken as put: the reviewer's note that the first hex within 105 nm may be 69 nm away is recorded in "Why", and no statement depends on it.
