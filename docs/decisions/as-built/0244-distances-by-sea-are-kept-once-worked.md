# 0244, as built: Distances by sea are kept once worked

Built on Nov 28, 2026 from the plan of `docs/decisions/0244-distances-by-sea-are-kept-once-worked.md` as amended on review. This page says what was built, every file changed and why, the measures as measured with no conclusion drawn, what was not done and the checks run. Nothing in `docs/rules/`, `docs/rules/differences.md` or the record was edited here: those are the architect's.

## What was built

In `crates/sim-core/src/map.rs`:

- **The store** (rules 1, 5, 6, 9): `Map` gains `store: Arc<FieldStore>`. `FieldStore` holds `keeps: bool`, one shared empty field, and a `Mutex<Kept>`; `Kept` holds a `BTreeMap<Hex, Arc<BTreeMap<Hex, u32>>>` and the two `u64` counts (`worked`, `emptied`). A clone of a map shares the store. `PartialEq`, `Eq` and `Debug` are written by hand and ignore it; `Debug` prints `debug_struct("Map")` with `hexes`, `land_links`, `islands`, as the derive did. `Default` is still derived.
- **`Map::sea_field(target)`** (rules 3, 5, 8a): returns the shared field. A target ships cannot enter or off the map gives the store's one empty field and is not kept. Otherwise: lock, look, unlock; search with the lock let go; lock, look again, empty the store whole if it holds `KEPT_FIELDS_MAX` (256, a named constant with its reason beside it) fields, insert, count. The lock is `unwrap_or_else(PoisonError::into_inner)`; the guard is held only across `BTreeMap` calls and never across a call out.
- **`Map::sea_distances_fresh(target)`** (rule 2, `pub`, `#[doc(hidden)]`): the search as it was, unchanged, never reading the store. **`sea_distances_to`** keeps its name, signature and result: a copy of the kept field.
- **`sea_distance`, `next_step`, `sea_path`, `sea_charged_nm`** read `sea_field` (rule 4).
- **`Map::changing(&mut self)`** (rule 7, private): the one function every change passes through (`insert`, `add_island`, `add_land_link`). It gives the map a new empty store of its own if the present one is shared or holds a field, keeping whether the map keeps fields, and hands out a `Changing` of mutable borrows of the three parts. A refused land link makes no new store.
- **Doc-hidden `pub` methods** (rule 11a): `fields_worked()`, `store_emptied()` (the bound's emptyings only; `empty_the_store()` is not counted), `empty_the_store()`, `keeping_nothing(self) -> Map`.
- **Tests** (rule 15), seven in the `tests` module: kept equals fresh for every hex of a varied map (closed sides, land, a coast, a wall cutting the sea in two) and for off-map targets, asked once and again, and the copy; asked twice, worked once, shared (`Arc::ptr_eq`), the map's own readings add none; a change (a hex to land, all six sides closed, an island, a land link) gives the fresh field of the changed map, and a refused link leaves the store alone; a changed copy leaves the first map's store and fields as they were; 257 targets then the first again, every answer fresh, one emptying; two maps built alike are equal and print alike whatever each has kept; four threads on copies of one map fill one store and read fresh fields.

## Every line changed outside `map.rs`, and why

| File | Change | Why |
| --- | --- | --- |
| `crates/sim-core/src/movement.rs` | `Mover.field` is `Option<(usize, Arc<BTreeMap<Hex, u32>>)>`; `field_to` takes `map.sea_field(..)` | Rule 4: `Mover::field_to`. Callers read it as `&BTreeMap` unchanged. |
| `crates/sim-core/src/state.rs` | `reroute_centre`: `map.sea_field(waypoint)` for `sea_distances_to` | Rule 4. |
| `crates/sim-core/src/submarine.rs` | `steam_passage`: `map.sea_field(passage.to)` | Rule 4. |
| `crates/sim-core/src/view.rs` | `SideView::sea_field` added beside `sea_distances_to` | Rule 4. Map, common knowledge, not enemy truth. |
| `crates/sim-trial/src/enemy.rs` | `sea_steps` reads `view.sea_field(to)` | Rule 4: it copied a whole field to read one hex. |
| `crates/sim-core/src/world.rs` | `World::keep_no_fields(&mut self)`, `pub`, `#[doc(hidden)]`: `self.map = take(map).keeping_nothing()` | **Not in the plan's rule 11a.** Rule 17's test needs a world whose map keeps nothing, and `World.map` is `pub(crate)` with no seam in the loader. It changes no state or hash. Listed for the architect's ruling. |
| `crates/sim-cli/src/main.rs` | `run` takes `--store-counts`: after the day lines, one line on standard error, "store: N fields worked, the store emptied M times"; usage text | Rule 12. |
| `crates/sim-cli/src/seat_trial.rs` | `UnderWay` holds a clone of the map and the counts at the trial's start; where a trial ends (both `Done` paths) it prints one line on standard error if `FLAGPLOT_STORE_COUNTS` is set: the trial's fields worked and emptyings, and the process's | Rule 12. No other behaviour changes. |
| `docs/commands.md` | One paragraph for the two ways out | Rule 12. |
| `docs/engineering/determinism.md` | The paragraph of rule 11 | Rule 11. |
| `CLAUDE.md` | One line under Determinism | Rule 8. |
| `tests/store_of_distances.rs`, `tests/all.rs` | New test file and its `mod` line | Rules 16 and 17. |

No other caller of `sea_distances_to` was touched. The staff's, the briefing's and the CLI's callers still take a copy, and none was moved on a measure.

### The tests of rules 16 and 17 (`tests/store_of_distances.rs`)

Rule 16: for each of the three maps (`table-rear-bases/07b_slice_submarines.toml` on the south-west Pacific map, `midway/base_midway.toml`, the 39 days on the wide sea), the fields to every base hex and to up to a hundred other hexes taken evenly in the map's order equal the fresh search, asked once, asked again, and as a copy. Rule 17: the first three days of `07b_slice_submarines.toml` are played with both staffs twice, once as loaded and once after `keep_no_fields`, and the hashes of the three days are equal. The tests change no expected number: no existing test, golden file, pin, baseline or recorded game was changed.

## The measures, as measured

Machine as in 0242's step 5 (Apple M3 Pro, 11 cores), release build, `scripts/wide-map/time_the_game.py`, five runs each. **The machine was not quiet:** other sessions were at work, `uptime`'s load averages (1, 5, 15 minutes) before each group are given. "S" is `table-rear-bases/07b_slice_submarines.toml` (1,600 hexes), "W" is `wide-map/placeholder_the_39_days_on_the_wide_sea.toml` (10,395). Step 5's figures are in brackets for reference.

| Measure | Map | Load before | Lowest | Middle | Highest | Step 5 middle |
| --- | --- | --- | --- | --- | --- | --- |
| The 39 days, `run` | S | 22.6, 25.4, 18.1 | 0.081 s | 0.083 s | 0.338 s | 7.134 s |
| The 39 days, `run` | W | 21.1, 25.0, 18.0 | 0.140 s | 0.143 s | 0.153 s | 74.730 s |
| Opening a seat | S | 21.1, 25.0, 18.0 | 0.011 s | 0.012 s | 0.014 s | 0.018 s |
| Opening a seat | W | 21.1, 25.0, 18.0 | 0.026 s | 0.026 s | 0.028 s | 0.073 s |
| `get_briefing`, day 1 | S, W | 21.1, 25.0, 18.0 | 0.001 s | 0.001 s | 0.001 s | 0.001 s, 0.005 s |
| Trial, small | S | 20.9, 24.9, 18.0 | 0.056 s | 0.057 s | 0.057 s | 1.096 s |
| Trial, small | W | 20.9, 24.9, 18.0 | 0.060 s | 0.061 s | 0.061 s | 9.808 s |
| Trial, standard | S | 19.8, 24.6, 17.9 | 0.378 s | 0.379 s | 0.382 s | 20.892 s |
| Trial, standard | W | 19.8, 24.6, 17.9 | 0.393 s | 0.394 s | 0.399 s | 313.233 s |
| Trial, full | S | 16.3, 23.6, 17.7 | 2.334 s | 2.339 s | 2.418 s | 96.451 s |
| Trial, full | W | 14.4, 22.9, 17.5 | 2.404 s | 2.414 s | 2.423 s | 1,129.0 s (one run) |

The trial is the same call as step 5: `preview` of `set_intent` `control_island` of island 3 with nothing under it, then `trial` at the size named; the time is of the `trial` call. The plan written under the intent was not timed. The game's hash on day 1 of S is `c9c15beb522e404f`, as in step 5.

### The counts (rule 10)

| | Fields worked | Emptied by the bound |
| --- | --- | --- |
| `run`, S | 7 | 0 |
| `run`, W | 11 | 0 |
| Trial, small, S and W (five runs each, the same each time) | 0 in the trial; 6 in the process | 0 |
| Trial, standard, S and W | 0 in the trial; 6 in the process | 0 |
| Trial, full, S | 6 in the trial; 12 in the process | 0 |
| Trial, full, W | 5 in the trial; 11 in the process | 0 |

"In the process" is since the seat opened, so it includes the opening of the game; "in the trial" is the difference over the trial.

### Where the time goes now (profile)

`/usr/bin/sample` at 1 ms on the release binary, load 11.5 to 16 at the time. A `run` on W lasts 0.14 s, too short to attach to, so it was started stopped, continued and sampled at once: 47 main-thread samples. **It is a small sample.** Top of stack: `Map::sea_distances_fresh` 11 of 47. Inclusive (largest count on any line naming it): `SupplyStaff::decide` 26, `side_events::project` 9, `Map::sea_field` 7, `forecast_route` 7, `men_due_by_day` 5, `days_of_supply` 5.

The full-size trial on W (the 2.4 s call) was sampled for a second: 649 main-thread samples. Top of stack, in samples: `side_events::project`'s closure 50, `Map::next_step_in` 44, `_platform_memmove` 41, `_xzm_xzone_malloc_tiny` 35, `side_events::project` 32, `_xzm_free_main` 23, `SideView::ship_class` 20, a `Vec` collect over `SideCause` 20, `SideView::men_due_by_day` 17, `Map::sea_distances_fresh` 16, `HaltGround::cargo_place` 14, `sim_staff::raid::last_raid_of` 12. Inclusive (largest line count): `SupplyStaff::decide` 341, `side_events::project` 146, `days_of_supply` 57, `men_due_by_day` 41, `forecast_route` 14, `Map::sea_field` 11, `next_step_in` 5 (its own top-of-stack count is 44).

## The browser's memory

Not taken. `wasm-bindgen` is not installed here and was not installed, so the web build and `node web/check.mjs` could not be run. `cargo check --target wasm32-unknown-unknown -p sim-web` passes.

## What was not done, and why

- The browser's check and memory, as above.
- No caller beyond those of rule 4 was moved to the shared field: no measure asked for it.
- Step 2 (a field as a list) was not built.
- The profile of a `run` is of 47 samples; a longer one needs a longer game or several runs in one process, which no command offers.
- The architect's parts (`docs/rules/`, `differences.md`, the record) were left alone.

## Checks run

- `cargo fmt --all -- --check`: no output, exit 0.
- `cargo clippy --workspace --all-targets -- -D warnings`: `Finished dev profile [unoptimized + debuginfo] target(s)`, no warning.
- `cargo test --workspace`: the tests crate printed `test result: FAILED. 3145 passed; 3 failed; 20 ignored` in 215.73 s; every other test program `ok`. The three failures were the known flake, `scenario_36_one_convoy::a_game_saved_in_the_middle_replays_and_the_staff_checks`, `scenario_40_one_pool_two_hexes::a_game_saved_in_the_middle_replays_and_the_staff_checks` and `scenario_42_interrupts_and_runs::d_a_save_under_another_doctrine_version_still_replays`, each with an empty `run:` message when run with the rest. Run alone with `--test-threads=1` they printed `test result: ok. 3 passed; 0 failed`.
- `sh scripts/regenerate.sh --check`: `regenerate: every generated file is what the engine gives`; `git status` afterwards showed only the files of this change, no generated file remade.
- `node viewer/check.js` on an export of `04a_night_action.toml`: `222 points, worst difference 0.0005 nm  OK`, `All checks passed.`
- `node web/check.mjs`: not run (no `wasm-bindgen`).

## The architect's reading

Made on Nov 28, 2026 on reading the build.

1. **The store is as planned.** The architect read every changed line of `map.rs`. The search is the old one under its own name; a field goes in whole, after a second look under the lock; the search runs with the lock let go; the guard is never held across a call out; `Debug` and the comparison do not take it; a change to a map makes a new store only when the present one is shared or holds something, and never touches the shared one; a target ships cannot enter is never kept.
2. **Nothing a game gives has changed.** The architect ran the 39 days on the wide map with this build and with the build before it and compared the whole output of `run`: byte for byte the same, 319 lines. The developer's `regenerate.sh --check` remade no file. The three tests that failed in the whole run are the save-game tests known to fail together and pass alone, on main as here.
3. **The measure, confirmed in its main figure.** The architect's own run of the 39 days on the wide map: 0.16 seconds of processor time, against 73.6 before; 11 fields worked, the store never emptied. The developer's table stands as measured: a dry run at full size on the wide map in 2.4 seconds against 19 minutes, and on the present map in 2.3 against 96.
4. **The ruling on the measure (rule 13).** A dry run at full size on the wide map is now well under the mark, the present map's minute and a half. Step 2 is not built and is not needed. The two maps now cost the same to play to within the noise of the machine, which was not quiet.
5. **The bound was never reached:** 11 fields in a run and 12 in a process with a full trial, against 256. It stays as a guard.
6. **What the time goes to now,** by the developer's profile of a full trial on the wide map: the supply staff's decision is half of it, and within that the telling of a side's events (`side_events::project`) is the largest single thing, larger than what is left of the forecast. That is the cost `docs/open-work.md` already names, a side's history read again each day. It is not this record's, and at 2.4 seconds for a full trial it does not press; it will with a game of seven months.
7. **`World::keep_no_fields`, which the plan did not name, is accepted.** Rule 17's test needed a world whose map keeps nothing and the world's map cannot be reached from outside the core. It is hidden from the documentation, changes no state and nothing that plays a game can reach a world.
8. **Not done, and still owed:** the browser's check (`node web/check.mjs`) and the browser's memory at the end of the 39 days, for want of `wasm-bindgen` on this machine. CI builds the browser's module and runs its check on this pull request; the memory reading is owed and is noted in `docs/open-work.md`. *Taken on Nov 30, 2026 by stage 6 of decision 0229 (`docs/validation/web-build-speed.md`): 29.2 MB at the end of the 39 days with the store, 410 MB after a dry run of the full size. The reading before the store is not taken and not owed (`as-built/0229-a-build-for-the-browser.md`, "Stage 6 read", ruling 4).*
9. **The rulebook's chapter 2 and row 87 of `differences.md`** are the architect's, in this pull request.

