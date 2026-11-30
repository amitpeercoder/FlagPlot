//! Scenario 141: the scale of the 39 days, set and frozen (decision 0251).
//! The four files of `data/scenarios/the-scale/` are the 39 days under the
//! scale of that record: each is an overlay (chapter 1, "A scenario built on
//! another") that states its name and the whole `[objectives]` table and
//! nothing else, so each plays the game of the file it is built on.
//!
//! No game is run here. Statements 1 to 3 read the files; statement 4 gives
//! counts written by hand to `sim_core::objectives::score`, which is pure;
//! statement 5 reads what `sim-cli` prints. The files are loaded on the live
//! figures (`common::load_live`), as the table's files are: no number below
//! depends on a figure of the simulation, only on the `[objectives]` table.
//!
//! **Not built yet.** This file holds the architect's hand calculation and
//! no test: it was written on Nov 30, 2026, before the build was delegated,
//! and the build adds the tests below this comment. It is declared in
//! `tests/all.rs` from the start, as an empty module, so that the guard
//! there needs no exemption.
//!
//! # Hand calculation
//!
//! Written by the architect before the code. Everything is asserted
//! exactly. If the code disagrees, the code or a file is wrong: do not
//! change a number here to make a test pass. A mismatch goes back to the
//! architect. The constant of statement 3 moves only in a pull request the
//! architect reads (decision 0233; decision 0251, rule 8).
//!
//! The rules cited: decision 0251, rules 5, 5a, 7, 10 and 11, for the
//! figures, the files and the key; `docs/rules/06-objectives-and-results.md`
//! for how each kind of objective is scored; chapter 1, "A scenario built on
//! another", items 4, 8 and 12, for an overlay and its resolved text.
//!
//! A quantity is a fixed-point number of six places, and a product or a
//! quotient is cut to six places, never rounded. The order in which the
//! scoring multiplies and cuts is the scoring code's, and is written out
//! where it matters.
//!
//! ## The files
//!
//! | File in `data/scenarios/the-scale/` | `built_on` |
//! | --- | --- |
//! | `07_full_slice.toml` | `../07_full_slice.toml` |
//! | `07_full_slice_submarines.toml` | `../table-rear-bases/07_full_slice_submarines.toml` |
//! | `07b_slice_submarines.toml` | `../table-rear-bases/07b_slice_submarines.toml` |
//! | `07c_slice_submarines.toml` | `../table-rear-bases/07c_slice_submarines.toml` |
//!
//! Each file's `name` is the name of the file it is built on, resolved,
//! followed by `, on the scale of decision 0251`. So the first is
//! `Scenario 7: The full slice, 7 August to 14 September 1942, on the scale
//! of decision 0251` (one line in the file).
//!
//! ## The table, the same in all four
//!
//! The top of `[objectives]`:
//!
//! | Key | Value |
//! | --- | --- |
//! | `minor` | 20 |
//! | `major` | 40 |
//! | `decisive` | 60 |
//! | `horizon_days` | 184 |
//! | `scale_decision` | 251 |
//!
//! It states no `history` and no `for_play`.
//!
//! The Allied side's objectives, in this order (the order of the file
//! below, with `ships_out_of_action` where `ships_crippled` stood):
//!
//! | # | Kind | Figures |
//! | --- | --- | --- |
//! | 1 | `ships_sunk` | carrier 20, battleship 16, cruiser 8, destroyer 2, transport 4, auxiliary 2 |
//! | 2 | `ships_out_of_action` | carrier 10, battleship 8, cruiser 4, destroyer 1, transport 2, auxiliary 1 |
//! | 3 | `aircraft_destroyed` | `points` 0.1 |
//! | 4 | `cargo_landed` | `base` 1, `points_per_t` 0.01 |
//! | 5 | `base_open` | `base` 1, `points` 20 |
//! | 6 | `base_held` | `base` 1, `points` 20 |
//! | 7 | `base_held` | `base` 4, `points` 10 |
//! | 8 | `men_lost` | `points_per_100_men` 1 |
//!
//! The Japanese side's objectives, in this order:
//!
//! | # | Kind | Figures |
//! | --- | --- | --- |
//! | 1 | `ships_sunk` | as the Allied side's |
//! | 2 | `ships_out_of_action` | as the Allied side's |
//! | 3 | `aircraft_destroyed` | `points` 0.1 |
//! | 4 | `base_open` | `base` 1, `closed = true`, `points` 20 |
//! | 5 | `base_held` | `base` 1, `points` 20 |
//! | 6 | `base_held` | `base` 4, `points` 10 |
//! | 7 | `men_lost` | `points_per_100_men` 1 |
//!
//! Neither side holds `ships_crippled`, `men_landed` or `submarines_sunk`,
//! and the Japanese side holds no `cargo_landed`.
//!
//! Each side's `mission` is, word for word, the mission of the file the
//! overlay is built on. On Nov 30, 2026 the four files below state the same
//! two missions, so the four tables are then equal whole; the statement
//! does not rest on that.
//!
//! ## Statement 1: the same game
//!
//! For each of the four files:
//!
//! - **1a.** Read as TOML as it is written, with no file below laid under
//!   it, the file has exactly three keys at its top: `built_on`, `name` and
//!   `objectives`. `built_on` is the path of the table above.
//! - **1b.** Take the file's resolved text, and the resolved text of the
//!   one line `built_on = "<that path>"` as it would be found at the file's
//!   own path (`Scenario::resolved_text_of`), which is the file below
//!   written for the new folder: for the first file the names of the files
//!   it reads gain one `../`, and for the other three they are as they
//!   were. Read both as TOML tables and take `name` and `objectives` out of
//!   each. Each held both, and what is left of the one is equal to what is
//!   left of the other. (The resolved text is the table written out, so the
//!   tables equal is the texts equal byte for byte, less the two.)
//! - **1c.** The name taken out of the first is the name taken out of the
//!   second followed by `, on the scale of decision 0251`.
//!
//! The file stage 5's games are recorded on, written out in full beside its
//! overlay (decision 0251, rule 10), is not made by this build. When stage
//! 5's record names it, it joins this statement on the architect's word, in
//! this comment.
//!
//! ## Statement 2: one scale
//!
//! For each of the four files, loaded: the levels are 20, 40 and 60; the
//! horizon is 184 days; `scale_decision` is 251; `for_play` is false; there
//! is no history; the Allied side has the eight objectives of the table, in
//! its order and with its figures, and the Japanese side the seven. Each
//! side's mission is the mission of the file it is built on, loaded. So the
//! four tables are equal but for the missions' words.
//!
//! ## Statement 3: the pin
//!
//! The pin is on the figures and not on the missions' words. For a loaded
//! file its **lines** are these twenty, each ended by one line feed, a
//! number written as the engine writes a fixed-point number (20, 0.1, 0.01)
//! and a base by its number alone:
//!
//! ```text
//! scale_decision 251
//! horizon_days 184
//! minor 20
//! major 40
//! decisive 60
//! allied ships_sunk carrier 20 battleship 16 cruiser 8 destroyer 2 transport 4 auxiliary 2
//! allied ships_out_of_action carrier 10 battleship 8 cruiser 4 destroyer 1 transport 2 auxiliary 1
//! allied aircraft_destroyed 0.1
//! allied cargo_landed base 1 0.01
//! allied base_open base 1 open 20
//! allied base_held base 1 20
//! allied base_held base 4 10
//! allied men_lost 1
//! japanese ships_sunk carrier 20 battleship 16 cruiser 8 destroyer 2 transport 4 auxiliary 2
//! japanese ships_out_of_action carrier 10 battleship 8 cruiser 4 destroyer 1 transport 2 auxiliary 1
//! japanese aircraft_destroyed 0.1
//! japanese base_open base 1 shut 20
//! japanese base_held base 1 20
//! japanese base_held base 4 10
//! japanese men_lost 1
//! ```
//!
//! How a line is made from what is loaded, so that the lines of any table
//! are defined and not these alone: the first five lines are the key and
//! its value (`scale_decision none` where the key is not stated); then the
//! Allied side's objectives in their order, then the Japanese side's, each
//! one line: the side's name, the kind's name, then for a kind with points
//! by kind of ship the six kinds in the order carrier, battleship, cruiser,
//! destroyer, transport, auxiliary, each with its points (0 for a kind not
//! listed); for a kind that names a base, `base` and its number; for
//! `base_open`, `open` or `shut`; then the kind's one figure.
//!
//! The text is 752 bytes. Its **digest** is the FNV-1a hash of those bytes
//! in 64 bits, as `sim_cli::save::hash_hex` writes it:
//!
//! ```text
//! 27f65d8c0812be7b
//! ```
//!
//! For each of the four files the lines are the twenty above and the digest
//! is that constant. The test holds the constant and makes the lines from
//! the loaded objectives; it does not hold the lines. (Worked by the
//! architect outside the engine, with the published FNV-1a figures, offset
//! cbf29ce484222325 and prime 100000001b3, checked on the published vector
//! "foobar", 85944171f73967e8.)
//!
//! And the pin is no pin if it holds anything: the lines of
//! `data/scenarios/07_full_slice.toml`, the placeholder scale, begin
//! `scale_decision none` and their digest is not the constant.
//!
//! ## Statement 4: the arithmetic
//!
//! The objectives are those of `the-scale/07_full_slice.toml`, loaded, and
//! every case below gives the same result on each of the other three. The
//! counts are the architect's own, chosen to meet every figure of the table
//! and every cut; they are no game's and no history's. A tally not named in
//! a case is empty.
//!
//! How each kind is scored (chapter 6): a ship sunk scores her kind's
//! points. A ship out of action scores her kind's points times her share,
//! and her share is her days out (her days of repair at the end and the
//! days she left for a yard with, summed), never more than the horizon,
//! over the horizon, cut to six places; the product is cut again. An
//! aircraft scores 0.1 and a ton 0.01, the product cut. `base_open` scores
//! its points times the days as wanted, over the days counted, cut once.
//! `base_held` scores its points if the base is the side's at the end. Men
//! lost score their number over 100.
//!
//! ### Case A: every objective
//!
//! The Allied side's tally (what it did to the Japanese side):
//!
//! | Count | Value |
//! | --- | --- |
//! | Ships sunk | 1 carrier, 1 battleship, 2 cruisers, 3 destroyers, 2 transports, 1 auxiliary |
//! | Ships crippled | 1 carrier |
//! | Ships out of action | the six of the table below |
//! | Aircraft | 137 |
//! | Cargo at base 1 | 2657.123456 t |
//! | Cargo at base 4 | 500 t |
//! | Base 1's days | 39 counted, 25 open |
//! | Bases held | 1 and 4 |
//! | Men lost | 1,984 |
//! | Men landed at base 1 | 5,000 |
//! | Submarines sunk | 2 |
//!
//! | Ship | Kind | At the end | Left with | Days out | Share | Points |
//! | --- | --- | --- | --- | --- | --- | --- |
//! | 201 | carrier | 30 | 0 | 30 | 30 / 184 = 0.163043 | 10 x 0.163043 = 1.630430 |
//! | 202 | battleship | 0 | 92 | 92 | 92 / 184 = 0.5 | 8 x 0.5 = 4 |
//! | 203 | cruiser | 100 | 150 | 250, counted as 184 | 1 | 4 |
//! | 204 | destroyer | 1 | 0 | 1 | 1 / 184 = 0.005434 | 1 x 0.005434 = 0.005434 |
//! | 205 | transport | 7 | 16 | 23 | 23 / 184 = 0.125 | 2 x 0.125 = 0.25 |
//! | 206 | auxiliary | 61 | 0 | 61 | 61 / 184 = 0.331521 | 1 x 0.331521 = 0.331521 |
//!
//! (30 / 184 = 0.16304347..., 1 / 184 = 0.00543478..., 61 / 184 =
//! 0.33152173..., each cut.)
//!
//! | # | Objective | Working | Points |
//! | --- | --- | --- | --- |
//! | 1 | `ships_sunk` | 20 + 16 + 2 x 8 + 3 x 2 + 2 x 4 + 2 | 68 |
//! | 2 | `ships_out_of_action` | 1.630430 + 4 + 4 + 0.005434 + 0.25 + 0.331521 | 10.217385 |
//! | 3 | `aircraft_destroyed` | 137 x 0.1 | 13.7 |
//! | 4 | `cargo_landed` at base 1 | 2657.123456 x 0.01 = 26.57123456, cut | 26.571234 |
//! | 5 | `base_open` at base 1 | 20 x 25 / 39 = 500 / 39 = 12.82051282..., cut | 12.820512 |
//! | 6 | `base_held`, base 1 | held | 20 |
//! | 7 | `base_held`, base 4 | held | 10 |
//! | 8 | `men_lost` | 1,984 / 100 | 19.84 |
//! | | **Total** | | **181.149131** |
//!
//! The crippled carrier, the 500 t at base 4, the men landed and the
//! submarines score nothing: the scale has no objective for them.
//!
//! The Japanese side's tally (what it did to the Allied side):
//!
//! | Count | Value |
//! | --- | --- |
//! | Ships sunk | 4 cruisers, 1 destroyer, 1 transport |
//! | Ships out of action | the three of the table below |
//! | Aircraft | 73 |
//! | Cargo at base 1 | 800 t |
//! | Base 1's days | 39 counted, 25 open |
//! | Bases held | none |
//! | Men lost | 1,253 |
//!
//! | Ship | Kind | At the end | Left with | Days out | Share | Points |
//! | --- | --- | --- | --- | --- | --- | --- |
//! | 11 | carrier | 40 | 13 | 53 | 53 / 184 = 0.288043 | 10 x 0.288043 = 2.880430 |
//! | 12 | destroyer | 184 | 0 | 184 | 1 | 1 |
//! | 13 | cruiser | 0 | 183 | 183 | 183 / 184 = 0.994565 | 4 x 0.994565 = 3.978260 |
//!
//! (53 / 184 = 0.28804347..., 183 / 184 = 0.99456521..., each cut. The
//! carrier's 2.880430 is the "2.88 points" of decision 0251, rule 6.)
//!
//! | # | Objective | Working | Points |
//! | --- | --- | --- | --- |
//! | 1 | `ships_sunk` | 4 x 8 + 2 + 4 | 38 |
//! | 2 | `ships_out_of_action` | 2.880430 + 1 + 3.978260 | 7.858690 |
//! | 3 | `aircraft_destroyed` | 73 x 0.1 | 7.3 |
//! | 4 | `base_open` at base 1, shut | 39 - 25 = 14 days; 20 x 14 / 39 = 280 / 39 = 7.17948717..., cut | 7.179487 |
//! | 5 | `base_held`, base 1 | not held | 0 |
//! | 6 | `base_held`, base 4 | not held | 0 |
//! | 7 | `men_lost` | 1,253 / 100 | 12.53 |
//! | | **Total** | | **72.868177** |
//!
//! The 800 t score nothing: the Japanese side holds no `cargo_landed`. The
//! two sides' shares of the field, 12.820512 and 7.179487, sum to 19.999999
//! and not to 20, each being cut (decision 0251, rule 5).
//!
//! The Allied margin is 181.149131 - 72.868177 = **108.280954**, and the
//! Japanese margin -108.280954. 108.280954 is at least 60: a decisive
//! Allied victory and a decisive Japanese defeat.
//!
//! Asserted: each objective's points, in the order of the table, for each
//! side; for `ships_out_of_action` its horizon, 184, and each ship's days
//! out, share and points, in ship number order; each side's total, margin
//! and outcome.
//!
//! ### Case B: what a point is
//!
//! Decision 0251, rule 6. The Allied side's tally is 100 men lost, 10
//! aircraft and 100 t of cargo at base 1, and nothing else; the Japanese
//! side's is empty. Men lost 1, aircraft 10 x 0.1 = 1, cargo 100 x 0.01 =
//! 1: the Allied side has **3** points, the Japanese **0**, the margin is 3
//! and the result a stalemate. `base_open` scores nothing for either side:
//! no day of base 1 is counted.
//!
//! ### Case C: the levels
//!
//! Each row is a game of its own. What is not named is empty.
//!
//! | Case | Allied tally | Japanese tally | Allied points | Japanese points | Allied margin | The Allied side's result |
//! | --- | --- | --- | --- | --- | --- | --- |
//! | C1 | holds base 4 | | 10 | 0 | 10 | stalemate |
//! | C2 | 1 carrier sunk | | 20 | 0 | 20 | minor victory |
//! | C3 | 1 carrier sunk | 1 aircraft | 20 | 0.1 | 19.9 | stalemate |
//! | C4 | holds bases 1 and 4 | | 30 | 0 | 30 | minor victory |
//! | C5 | | holds bases 1 and 4 | 0 | 30 | -30 | minor defeat |
//! | C6 | | holds bases 1 and 4; 1 cruiser and 1 destroyer sunk | 0 | 30 + 8 + 2 = 40 | -40 | major defeat |
//! | C7 | 3 carriers sunk | 1 aircraft | 60 | 0.1 | 59.9 | major victory |
//! | C8 | 3 carriers sunk | | 60 | 0 | 60 | decisive victory |
//!
//! A margin equal to a level is that level (C2, C6, C8) and a margin just
//! under it is the level below (C3, C7). C4 and C5 are the two places
//! changing hands: the margin moves by 60, the decisive level (decision
//! 0251, rule 7). The Japanese side's result is the mirror of each.
//!
//! ## Statement 5: the words
//!
//! `sim-cli` is run as a program, which only its own integration tests can
//! do, so this statement's tests are in `crates/sim-cli/tests/`
//! (`scale_decision.rs`, declared in `integration.rs`), and that file says
//! its expected words are written here. They are made as the tests of a
//! scenario for play are (`crates/sim-cli/tests/for_play.rs`): on a copy of
//! `data/scenarios/05_eastern_solomons.toml` in a folder of its own, with
//! the one line `scale_decision = 251` put under `[objectives]`, removed
//! when the test ends.
//!
//! - **5a.** `sim-cli run` on the copy prints, where the result begins, the
//!   line
//!
//!   ```text
//!   Result (the scale of decision 0251):
//!   ```
//!
//!   once, and prints neither `placeholder scale` nor `for play`. The
//!   number is written in four digits, as a record's is. Every other line
//!   it prints is a line `sim-cli run` prints on scenario 5 itself, in the
//!   same order: the key changes the words over the result and no line of
//!   the game or of the points.
//! - **5b.** `sim-cli run data/scenarios/07_full_slice.toml` prints what it
//!   prints today, the line `Result (the placeholder scale of decision
//!   0054):`. Its run baseline
//!   (`crates/sim-cli/tests/run_baseline/07_full_slice.txt`) holds that
//!   already, whole, and is not remade by this build; the test of 5a also
//!   runs scenario 5 as it is and finds that line and not the new one.
//! - **5c.** A batch of the copy has `"scale_decision": 251` in its header,
//!   `"for_play": false`, and `"version": 6`. A batch of scenario 5 as it
//!   is has no key `scale_decision` in its header at all, and
//!   `"version": 6`.
//! - **5d.** The copy with `for_play = true` beside `scale_decision = 251`
//!   does not load: `sim-cli run` fails, and what it prints on standard
//!   error names both keys, `scale_decision` and `for_play`.
