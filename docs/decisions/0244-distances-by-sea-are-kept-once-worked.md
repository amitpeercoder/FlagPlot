# 0244: Distances by sea are kept once worked

Status: a plan by the architect, written on Nov 28, 2026 on the measure of decision 0242's step 5. Class 2 (decision 0233): it changes no rule, no state and no result. Read by an independent review on Nov 28, 2026 and amended from its findings ("Amended on review", at the end).

Summary: A game spends 98 parts in 100 of its time working out the same fields of distances by sea again and again, and on the map from Papua to Midway that makes a dry run at full size take 19 minutes. The map keeps each field once it is worked and hands the same one back when asked again. No rule, no state, no hash and no recorded game changes; the proof is that every pinned file is byte for byte what it was, and that a kept field is always the field a fresh search gives.

Standing: A plan by the architect, Nov 28, 2026; amended on an independent review the same day; built and read by the architect, step 2 not needed

## Why

Decision 0242's step 5 laid the table's 39 days on the map from Papua to Midway and timed it (`as-built/0242-a-map-from-papua-to-midway.md`, "Step 5" and the architect's reading of it):

| Measure | Present map, 1,600 hexes | Wide map, 10,395 hexes |
| --- | --- | --- |
| The 39 days, both staffs | 7.1 s | 74 s |
| A dry run, small | 1.1 s | 9.8 s |
| A dry run, standard | 21 s | about 5 minutes |
| A dry run, full size | 96 s | 19 minutes |

`Map::sea_distances_to` holds 98 to 99 parts in 100 of the samples on both maps. It searches the whole sea from a target hex and returns a new sorted map of every hex's distance, each time it is called.

Most calls ask for a field that was worked a moment before. The chain the profile names: the staff asks a base's spare supply (`source::base_spare`), which asks `SideView::days_of_supply` twice; each asks `men_due_by_day`, which forecasts the passage of every force carrying cargo to that hex; and a forecast makes a field to the same hex once to check the route, once or twice more if the force is between hex centres, and once more for every pulse of the passage, because a new `Mover` is built each pulse and a `Mover` keeps its field only for its own life. Every one of those fields has the same target.

Decision 0017 saw this coming. Its rule 12 says the path is not stored, because the map does not change and a stored path would be a second copy of what the map says; and it lists as deferred "a cache for path distances, if the 180-day soak needs it". The soak did not need it. The wide map does.

## What was weighed

- **Keep the fields in the map (chosen).** Every caller is served at once, in the core, the staff, the briefing and the trial, with no change to what any of them is told.
- **Mend the callers one at a time.** The forecast could carry one field through its pulses, and `days_of_supply` could be asked once, not twice. Each is a real saving, but there are some forty callers in six crates, three already keep stores of their own (`sim-staff`'s `route::Fields`, the briefing's warnings, the `Mover`), and the next caller written would bring the cost back. Left for later, where a measure after this record asks for it.
- **A faster search.** The search inserts into a sorted map hex by hex. A field held as a plain list in the order of the map's hexes would be several times quicker to make and far smaller. It changes the type every caller reads. Not in step 1; it is step 2 here, and built only if step 1's measure asks.
- **A store in the world, not the map.** The world is cloned for every world of a trial and the store would be worked again in each. The map is the thing the fields are a function of, and the map's own doc comment says it is read-only once a game starts.

## The plan

### What is kept, and where

1. **`Map` gains a store of fields.** One entry for a target hex: the field `sea_distances_to` gives for it. The store is not part of what a map is: two maps with the same hexes, land links and islands are equal whatever each has kept, and `Debug` prints nothing of it.
2. **A field is worked by the search that exists today, unchanged,** the first time it is asked for, and kept. Asked again, the kept one is handed back. The search stays in the code as a function of its own, so that a test can compare the two.
3. **A new method hands the kept field back shared** (`Map::sea_field(target)`, giving an `Arc` of the sorted map), so that asking again costs a lookup and not a copy. `sea_distances_to` keeps its name, its signature and its result, and gives a copy of the kept field: a caller left alone is still served, at the price of the copy.
4. **`sea_distance`, `next_step`, `sea_path` and `sea_charged_nm` read the kept field** inside `Map`, and so do the callers on the path the profile names: `Mover::field_to`, `TaskForce::reroute_centre`, `submarine::steam_passage`, and `sim-trial`'s `sea_steps`, which copies a whole field to read one hex. `SideView` gains the same method beside its `sea_distances_to`. Other callers are moved to the shared field only where the measure of rule 12 shows a copy still costs; none need be.
5. **The store is behind a `std::sync::Mutex`.** `Map` must stay `Send` and `Sync`: a trial under way is `Send` and owns a map (`sim-agent`'s `TrialUnderWay`), and tests play copies of one world on several threads at once (`tests/scenario_16_all_together.rs`, `tests/proof_stage_4_harness.rs`). With rule 6 those copies fill one store at the same moment. That is sound, because every map that shares a store is equal to every other that shares it, and a field is a function of the map alone. Four things follow, and each is held in the build:
   - **The search runs with the lock let go.** Lock, look, unlock; search; lock, put in. Two threads may both search for one target; both get the same field and one is kept. Otherwise every search of the threaded tests would wait behind one lock.
   - **The lock is never held across a call out of the store's own code,** and `Debug`, `PartialEq` and `Clone` do not take it. In the browser, on one thread, the standard library's lock panics if taken twice; natively the same mistake never returns.
   - **A poisoned lock is read through,** not turned into a panic: a field goes in whole or not at all, so a panic elsewhere leaves nothing half-made.
   - **Under threads the counts of rule 10 and the moment the store is emptied depend on timing.** Nothing but a test and `sim-cli` reads them, and a test that reads them builds a map of its own.
   No code that plays a game starts a thread, so in a game the lock is never contended. The browser's build already carries `Mutex` in the core (decision 0229, ruling 9). This departs on purpose from `choices::TraceCell`, whose copy is a copy of its own: a store copied whole or left behind would be worked again in each of a trial's worlds.
6. **A copy of a map shares the store of the map it was copied from.** A trial copies the map once for each of its worlds; all of them then read and fill one store, which is where the trial's time goes. This is sound because copies are equal maps and a field is a function of the map alone.
7. **A map that is changed lets go of its store.** Every change to a map passes through one private function of `map.rs` that first gives the map a new empty store of its own, and then hands out the thing to be changed; `insert`, `add_island` and `add_land_link` all use it, and so must any method added later. It does not empty the shared store: a copy that is changed must not disturb the map it was copied from. It makes a new store only if the present one is shared or holds something, so that the loader, which builds a map hex by hex, pays nothing. An island or a land link cannot change a distance by sea; they pass through the same function so that there is one rule and no judgement.
8. **The fields of `Map` are private to `map.rs` today and stay so** (the review confirmed it: no `get_mut`, `get` gives a shared reference, and every test that writes a world's map goes through the three methods). The danger that no test would catch is a later method that takes the map for writing and forgets rule 7; `CLAUDE.md` gains one line under Determinism saying so.
8a. **A target that ships cannot enter, or that is off the map, is not kept.** One shared empty field is handed back. Hexes off the map are without number and would fill the store with nothing.

### What bounds it

9. **The store holds at most 256 fields.** A field of the wide map is about a quarter of a megabyte as a sorted map, so the store is bounded near 64 megabytes there and near 10 on the present map. When a field would be the 257th, the store is emptied first. Which fields are kept can never change a result, by rule 2, so the bound needs no care for order; emptying whole is the simplest rule that cannot be wrong. The number is a figure of the engine, not of a game, and is named as a constant with this reason beside it.
10. **Whether 256 is enough is measured, not assumed.** The staff's choice of a station forecasts a route to each candidate hex, each a different target; a turn of that could fill the store and empty it again. The store counts the fields it has worked and the times it was emptied (rule 11), and the measure of rule 12 reports both for the 39 days on each map. If the store is emptied often, the bound is raised or step 2 is built; that is the architect's ruling on reading the numbers.

### What is not state

11. **Nothing is added to the state, the hash or a saved game.** The map is not hashed (`hash.rs`: "the rules and the map are the same for a whole game") and a saved game holds no map. `docs/engineering/determinism.md` gains a short paragraph: a thing kept for speed that is a pure function of the map may be kept outside the state, on three conditions: it is never read to decide anything but through the function it stands for, it is let go when its input changes, and a test holds it equal to the function worked afresh. The two counts of rule 10 are read by tests and by `sim-cli` (rule 12) and by nothing that plays the game or decides anything. Which fields a store holds may depend on thread timing in a test; it is never read.
11a. **What `Map` shows for this, all taking `&self`, all `pub` and hidden from the documentation:** the fresh search under its own name (rule 2), which the tests compare against and which never reads the store; the two counts, as `u64`; a method that empties the store; and a way to make a map that keeps nothing (rule 17). A staff holds a `&Map` and could call the emptying; it would cost it time and change nothing. `sim-staff`'s and `sim-trial`'s source scans are left as they are.

### The measure

12. **The table of decision 0242's step 5 is taken again** on the same two games with the same script (`scripts/wide-map/time_the_game.py`), on a machine as quiet as can be had: the 39 days with both staffs, the opening of a seat, and a dry run at the small, standard and full sizes, five runs where step 5 took five. So that the counts can leave the process, `sim-cli run` gains an option that prints the two counts on a line of standard error at the end, and the door a seat is served through prints the same when a trial ends if an environment variable asks; both are listed for the architect. The browser's memory at the end of the 39 days on the present map is read from `time.html` (decision 0229, ruling 38) before and after, since a browser's memory never shrinks and the store may hold tens of megabytes. With them: the fields worked and the emptyings of rule 10, and a profile of one run on the wide map to say where the time goes now. The figures go in this record's as-built notes as measured.
13. **No time is promised here.** What is expected, so that a surprise is seen as one: the run on the wide map falls from 74 seconds to a few seconds. What the architect rules on reading the measure: whether a dry run at full size on the wide map is now short enough for the table (the mark is the present map's time today, about a minute and a half), and if it is not, which of step 2 and the callers of "What was weighed" comes next.

### The proof that nothing changes

14. **Every pinned file is byte for byte what it was.** `sh scripts/regenerate.sh --check` passes with no file remade: the run baselines, the agent's golden files, the viewer's measure fixture, the recorded games, the pinned hashes, the batch fixture. `cargo test --workspace` passes with no test changed but those added here. The browser's check (`node web/check.mjs`) agrees call for call with the native door. No golden, pin or recorded game is moved in this pull request; if one would have to move, the build stops and it comes back to the architect.
15. **A kept field is the field a fresh search gives.** Tests in `sim-core`, as properties with no number worked by hand:
    - On a map with closed sides, land and a sea cut in two, for every hex of the map as target: the kept field equals the fresh search, asked once and asked again, and a target on land or off the map gives the empty field both ways.
    - After `insert` changes a hex's kind or closes a side, the field to a target is the fresh search on the changed map, not the one kept before.
    - A copy of a map, then changed: the copy's fields are those of the changed map and the first map's are still its own.
    - Past the bound: 257 targets asked in turn, then the first again; every answer equals the fresh search, and the count of emptyings is 1.
    - Asked twice for one target, the count of fields worked is 1.
    - Two maps built alike are equal though one has kept fields and the other none.
16. **The same on the generated maps, in the tests crate:** for each of the three maps, the fields to every base hex of one game on it and to a spread of a hundred other hexes equal the fresh search.
17. **A game is the same with the store as without.** Rule 14 is the main proof of this: every pinned hash and recorded game was made before there was a store. Beside it, one test plays the first days of `table-rear-bases/07b_slice_submarines.toml`, the game the profile was taken on, twice: once as it is and once on a map that keeps nothing, and holds the hash of every day equal. The number of days is the developer's to choose so that the test runs in seconds in a debug build, and not fewer than three.

### The rulebook

18. **Chapter 2 of the rulebook is amended by the architect in the same pull request.** It says today that "the field is worked out again when the force turns to the next waypoint". The rule and every result stand; the words become that the engine may keep a field once worked, the map not changing. Decision 0017's rule 12 says the next step "is worked out from the map each time": the path is still not stored, and this record takes up that decision's deferred item, "a cache for path distances". Decision 0017 is not rewritten; `docs/rules/differences.md` gains a row saying where its words and the code now differ, with this ruling.

## Step 2, only if the measure asks

A field held as a list of distances in the order of the map's hexes, with the map keeping each hex's place in that order, and the search run over the list. It would make a field several times quicker to work and some six times smaller, and the bound of rule 9 could rise with it. It changes the type the callers read, so it is a wider change with its own review. Two callers read a field in its sorted order, one of them with a random draw over it (`sim-trial`'s `draw_hex`, `sim-staff`'s station candidates); the map's hexes are in that same order, and step 2 would have to keep it. It is named here so that the measure of rule 12 has something to be weighed against; it is not planned in detail and is not built under this record without the architect's ruling on the measure.

## Rule card

Not a rule. It reads the map. It writes nothing of the state. It adds to `Map` a store that is not state, not hashed, not saved and not compared.

## What it leaves out

- **The forecast is still made again each time it is asked.** `days_of_supply` forecasts each passage from the start, up to twice for one question of the staff's. With the fields kept, that is the next cost, and the measure will say how large.
- **The stores the callers already keep** (`sim-staff`'s `route::Fields`, the briefing's, the `Mover`'s) are left as they are. They become cheap, not wrong.
- **The saved game that does not replay and the viewer's two failing checks** found in 0242's step 5 are not this record's (`docs/open-work.md`).

## What the architect must be shown

Class 2: the architect reads the pull request. He is shown the diff of `crates/sim-core/src/map.rs` whole; every line outside it that changed, with the reason; the output of `sh scripts/regenerate.sh --check` and of `git status` after it; the whole-workspace test run as printed; the browser's check as printed; and the table of rule 12 with the counts of rule 10.

## Amended on review

An independent review on Nov 28, 2026 found nothing that blocks the build and five things to change, all taken:

1. **Rule 5 understated the threads.** Copies of one world on several threads fill one shared store at once, in two test files. The rule now says why that is sound and holds four things in the build: the search outside the lock, the lock never held across a call out, a poisoned lock read through, and counts that are not to be trusted under threads.
2. **The tests needed things `Map` did not show.** Rule 11a names them.
3. **Rule 17 was weak and slow:** emptying the store each day still kept fields within a day, on a game the profile was not taken on. It now plays the profiled game on a map that keeps nothing, for a few days.
4. **The counts had no way out of the process.** Rule 12 gives them one.
5. **One place every change to a map passes through,** which makes a new store only when it must (rules 7 and 8), and a line in `CLAUDE.md`.

Also taken from its notes: targets off the map are not kept (rule 8a); `sea_steps` in the trial is moved to the shared field (rule 4); the browser's memory is measured (rule 12); decision 0017's words are answered in `differences.md` (rule 18); step 2 must keep the order two callers read (step 2). The review estimated that the store cannot thrash in the bad sense, since each loop that repeats a field uses one target at a time, and that the gain is plausible but not certain, the forecast itself being the next cost.
