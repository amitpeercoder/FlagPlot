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
//! **Built.** This file holds the architect's hand calculation and the
//! tests below it: it was written on Nov 30, 2026, before the build was
//! delegated, and the build added the tests below this comment. It is
//! declared in `tests/all.rs` from the start, as an empty module, so that
//! the guard there needs no exemption.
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
//! - **1d.** `07b_slice_submarines_in_full.toml` is the file stage 5's games
//!   are played on (decision 0257), `07b_slice_submarines.toml` written out
//!   in full, because a game kept as a file of calls cannot name an overlay
//!   (decision 0251, rule 10). Its text after its header comment (the lines
//!   at its top that begin with `#`, and the one empty line after them) is
//!   the resolved text of `07b_slice_submarines.toml`, byte for byte. It
//!   states no `built_on`. Loaded, its objectives make the twenty lines of
//!   statement 3 and the same constant.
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

use std::collections::{BTreeMap, BTreeSet};
use std::path::{Path, PathBuf};

use sim_core::ids::ShipId;
use sim_core::objectives::{
    score, BaseDays, GameResult, Level, Objective, Objectives, OutOfAction, Outcome, ShipPoints,
    Tally,
};
use sim_core::refdata::ShipKind;
use sim_core::state::Side;
use sim_data::{Disk, Scenario};

use crate::common::values::{base, fx, n, ship};
use crate::common::{self, data_dir};

/// The four files, each with the path it is built on, as its own
/// `built_on` writes it.
const FILES: [(&str, &str); 4] = [
    ("07_full_slice.toml", "../07_full_slice.toml"),
    (
        "07_full_slice_submarines.toml",
        "../table-rear-bases/07_full_slice_submarines.toml",
    ),
    (
        "07b_slice_submarines.toml",
        "../table-rear-bases/07b_slice_submarines.toml",
    ),
    (
        "07c_slice_submarines.toml",
        "../table-rear-bases/07c_slice_submarines.toml",
    ),
];

/// The digest of statement 3, written by the architect.
const PIN: &str = "27f65d8c0812be7b";

const KINDS: [(ShipKind, &str); 6] = [
    (ShipKind::Carrier, "carrier"),
    (ShipKind::Battleship, "battleship"),
    (ShipKind::Cruiser, "cruiser"),
    (ShipKind::Destroyer, "destroyer"),
    (ShipKind::Transport, "transport"),
    (ShipKind::Auxiliary, "auxiliary"),
];

fn file(name: &str) -> PathBuf {
    data_dir().join("scenarios/the-scale").join(name)
}

/// A path written as a `built_on` of a file of the folder writes it.
fn below(built_on: &str) -> PathBuf {
    data_dir().join("scenarios/the-scale").join(built_on)
}

fn objectives_of(path: &Path) -> Objectives {
    common::load_live(path)
        .unwrap_or_else(|e| panic!("{e}"))
        .world
        .objectives()
        .expect("objectives")
        .clone()
}

fn points(values: [i64; 6]) -> ShipPoints {
    ShipPoints(
        KINDS
            .iter()
            .zip(values)
            .map(|((kind, _), p)| (*kind, n(p)))
            .collect(),
    )
}

fn table(path: &Path) -> toml::Table {
    toml::from_str(&std::fs::read_to_string(path).expect("read")).expect("TOML")
}

// ------------------------------------------------------- statement 1

#[test]
fn s1a_each_file_states_three_keys_and_its_built_on() {
    for (name, built_on) in FILES {
        let top = table(&file(name));
        let keys: BTreeSet<&str> = top.keys().map(String::as_str).collect();
        assert_eq!(
            keys,
            BTreeSet::from(["built_on", "name", "objectives"]),
            "{name}"
        );
        assert_eq!(top["built_on"].as_str(), Some(built_on), "{name}");
    }
}

#[test]
fn s1b_each_file_plays_the_game_of_the_file_below_it() {
    for (name, built_on) in FILES {
        let path = file(name);
        let ours = common::resolved_text(&path);
        let line = format!("built_on = \"{built_on}\"\n");
        let theirs = Scenario::resolved_text_of(&Disk, &line, &path).expect("resolves");
        let mut ours: toml::Table = toml::from_str(&ours).expect("TOML");
        let mut theirs: toml::Table = toml::from_str(&theirs).expect("TOML");
        let our_name = ours.remove("name").expect("a name");
        let their_name = theirs.remove("name").expect("a name");
        assert!(ours.remove("objectives").is_some(), "{name}");
        assert!(theirs.remove("objectives").is_some(), "{name}");
        assert_eq!(ours, theirs, "{name}");
        // Statement 1c.
        assert_eq!(
            our_name.as_str().expect("text"),
            format!(
                "{}, on the scale of decision 0251",
                their_name.as_str().expect("text")
            ),
            "{name}"
        );
    }
}

#[test]
fn s1c_each_name_is_the_name_below_and_the_scale() {
    for (name, built_on) in FILES {
        let top = table(&file(name));
        let under: toml::Table =
            toml::from_str(&common::resolved_text(&below(built_on))).expect("TOML");
        assert_eq!(
            top["name"].as_str().expect("a name"),
            format!(
                "{}, on the scale of decision 0251",
                under["name"].as_str().expect("a name")
            ),
            "{name}"
        );
    }
    let first = table(&file("07_full_slice.toml"));
    assert_eq!(
        first["name"].as_str(),
        Some(
            "Scenario 7: The full slice, 7 August to 14 September 1942, on the scale of decision 0251"
        )
    );
}

/// Statement 1d: the file stage 5's games are played on.
const IN_FULL: &str = "07b_slice_submarines_in_full.toml";

#[test]
fn s1d_the_file_in_full_is_its_overlay_written_out() {
    let text = std::fs::read_to_string(file(IN_FULL)).expect("read");
    // The header comment: the lines at the top that begin with `#`, and
    // the one empty line after them.
    let mut body = text.as_str();
    let mut comment_lines = 0;
    while body.starts_with('#') {
        let end = body.find('\n').expect("a comment line ends") + 1;
        body = &body[end..];
        comment_lines += 1;
    }
    assert!(comment_lines > 0, "a header comment");
    let body = body
        .strip_prefix('\n')
        .expect("one empty line after the comment");
    assert!(!body.starts_with('\n'), "only one empty line");
    assert_eq!(
        body,
        common::resolved_text(&file("07b_slice_submarines.toml")),
        "the text after the header is its overlay's resolved text"
    );
    let top = table(&file(IN_FULL));
    assert!(!top.contains_key("built_on"), "no built_on");
    let lines = pin_lines(&objectives_of(&file(IN_FULL)));
    assert_eq!(lines.lines().count(), 20);
    assert_eq!(digest(&lines), PIN);
}

// ------------------------------------------------------- statement 2

fn side_table(allied: bool) -> Vec<Objective> {
    let mut list = vec![
        Objective::ShipsSunk(points([20, 16, 8, 2, 4, 2])),
        Objective::ShipsOutOfAction(points([10, 8, 4, 1, 2, 1])),
        Objective::AircraftDestroyed { points: fx("0.1") },
    ];
    if allied {
        list.push(Objective::CargoLanded {
            base: base(1),
            points_per_t: fx("0.01"),
        });
    }
    list.push(Objective::BaseOpen {
        base: base(1),
        closed: !allied,
        points: n(20),
    });
    list.push(Objective::BaseHeld {
        base: base(1),
        points: n(20),
    });
    list.push(Objective::BaseHeld {
        base: base(4),
        points: n(10),
    });
    list.push(Objective::MenLost {
        points_per_100_men: n(1),
    });
    list
}

#[test]
fn s2_the_four_files_are_one_scale() {
    for (name, built_on) in FILES {
        let o = objectives_of(&file(name));
        assert_eq!(o.levels.minor, n(20), "{name}");
        assert_eq!(o.levels.major, n(40), "{name}");
        assert_eq!(o.levels.decisive, n(60), "{name}");
        assert_eq!(o.horizon_days, 184, "{name}");
        assert_eq!(o.scale_decision, Some(251), "{name}");
        assert!(!o.for_play, "{name}");
        assert_eq!(o.history, None, "{name}");
        assert_eq!(o.allied.objectives.len(), 8, "{name}");
        assert_eq!(o.japanese.objectives.len(), 7, "{name}");
        assert_eq!(o.allied.objectives, side_table(true), "{name}");
        assert_eq!(o.japanese.objectives, side_table(false), "{name}");
        let under = objectives_of(&below(built_on));
        assert_eq!(o.allied.mission, under.allied.mission, "{name}");
        assert_eq!(o.japanese.mission, under.japanese.mission, "{name}");
    }
}

// ------------------------------------------------------- statement 3

fn six(points: &ShipPoints) -> String {
    KINDS
        .iter()
        .map(|(kind, word)| format!("{word} {}", points.of(*kind)))
        .collect::<Vec<_>>()
        .join(" ")
}

fn line_of(side: &str, objective: &Objective) -> String {
    let rest = match objective {
        Objective::ShipsSunk(p) | Objective::ShipsCrippled(p) | Objective::ShipsOutOfAction(p) => {
            six(p)
        }
        Objective::AircraftDestroyed { points } => points.to_string(),
        Objective::CargoLanded { base, points_per_t } => {
            format!("base {} {points_per_t}", base.raw())
        }
        Objective::BaseOpen {
            base,
            closed,
            points,
        } => format!(
            "base {} {} {points}",
            base.raw(),
            if *closed { "shut" } else { "open" }
        ),
        Objective::BaseHeld { base, points } => format!("base {} {points}", base.raw()),
        Objective::MenLost { points_per_100_men } => points_per_100_men.to_string(),
        Objective::MenLanded {
            base,
            points_per_100_men,
        } => format!("base {} {points_per_100_men}", base.raw()),
        Objective::SubmarinesSunk { points } => points.to_string(),
    };
    format!("{side} {} {rest}\n", objective.name())
}

/// The lines the pin is of, made from the loaded objectives as the
/// statement defines them.
fn pin_lines(o: &Objectives) -> String {
    let key = o
        .scale_decision
        .map_or("none".to_string(), |decision| decision.to_string());
    let mut text = format!(
        "scale_decision {key}\nhorizon_days {}\nminor {}\nmajor {}\ndecisive {}\n",
        o.horizon_days, o.levels.minor, o.levels.major, o.levels.decisive
    );
    for objective in &o.allied.objectives {
        text.push_str(&line_of("allied", objective));
    }
    for objective in &o.japanese.objectives {
        text.push_str(&line_of("japanese", objective));
    }
    text
}

fn digest(text: &str) -> String {
    sim_cli::save::hash_hex(text.as_bytes())
}

#[test]
fn s3_the_pin_holds_the_figures_of_each_file() {
    for (name, _) in FILES {
        let text = pin_lines(&objectives_of(&file(name)));
        assert_eq!(text.lines().count(), 20, "{name}");
        assert_eq!(text.len(), 752, "{name}");
        assert_eq!(digest(&text), PIN, "{name}");
    }
}

#[test]
fn s3_the_pin_is_no_pin_if_it_holds_the_placeholder_scale() {
    let o = objectives_of(&data_dir().join("scenarios/07_full_slice.toml"));
    let text = pin_lines(&o);
    assert!(text.starts_with("scale_decision none\n"));
    assert_ne!(digest(&text), PIN);
}

#[test]
fn s3_the_digest_is_the_published_fnv_1a() {
    // The published vector the architect checked the constant with.
    assert_eq!(digest("foobar"), "85944171f73967e8");
}

/// Prints the twenty lines and the digest of one file, for the pull
/// request's description: `cargo test --test all s3_print -- --nocapture`.
#[test]
fn s3_print_the_lines_of_one_file() {
    let text = pin_lines(&objectives_of(&file("07_full_slice.toml")));
    println!("{text}{}", digest(&text));
}

// ------------------------------------------------------- statement 4

fn out_of_action(rows: &[(u32, ShipKind, u32, u32)]) -> BTreeMap<ShipId, OutOfAction> {
    rows.iter()
        .map(|(id, kind, at_end, left_with)| {
            (
                ship(*id),
                OutOfAction {
                    kind: *kind,
                    at_end: *at_end,
                    left_with: *left_with,
                },
            )
        })
        .collect()
}

fn allied_tally_a() -> Tally {
    Tally {
        sunk: BTreeMap::from([
            (ShipKind::Carrier, 1),
            (ShipKind::Battleship, 1),
            (ShipKind::Cruiser, 2),
            (ShipKind::Destroyer, 3),
            (ShipKind::Transport, 2),
            (ShipKind::Auxiliary, 1),
        ]),
        crippled: BTreeMap::from([(ShipKind::Carrier, 1)]),
        aircraft: 137,
        cargo_t: BTreeMap::from([(base(1), fx("2657.123456")), (base(4), n(500))]),
        base_days: BTreeMap::from([(base(1), BaseDays { days: 39, open: 25 })]),
        out_of_action: out_of_action(&[
            (201, ShipKind::Carrier, 30, 0),
            (202, ShipKind::Battleship, 0, 92),
            (203, ShipKind::Cruiser, 100, 150),
            (204, ShipKind::Destroyer, 1, 0),
            (205, ShipKind::Transport, 7, 16),
            (206, ShipKind::Auxiliary, 61, 0),
        ]),
        bases_held: BTreeSet::from([base(1), base(4)]),
        men_lost: 1984,
        men_landed: BTreeMap::from([(base(1), 5000)]),
        submarines_sunk: 2,
    }
}

fn japanese_tally_a() -> Tally {
    Tally {
        sunk: BTreeMap::from([
            (ShipKind::Cruiser, 4),
            (ShipKind::Destroyer, 1),
            (ShipKind::Transport, 1),
        ]),
        aircraft: 73,
        cargo_t: BTreeMap::from([(base(1), n(800))]),
        base_days: BTreeMap::from([(base(1), BaseDays { days: 39, open: 25 })]),
        out_of_action: out_of_action(&[
            (11, ShipKind::Carrier, 40, 13),
            (12, ShipKind::Destroyer, 184, 0),
            (13, ShipKind::Cruiser, 0, 183),
        ]),
        men_lost: 1253,
        ..Tally::default()
    }
}

fn scored(o: &Objectives, allied: Tally, japanese: Tally) -> GameResult {
    score(
        o,
        &BTreeMap::from([(Side::Allied, allied), (Side::Japanese, japanese)]),
    )
}

#[test]
fn s4_case_a_every_objective() {
    for (name, _) in FILES {
        let o = objectives_of(&file(name));
        let result = scored(&o, allied_tally_a(), japanese_tally_a());

        let allied = &result.allied;
        let want = [
            ("ships_sunk", "68"),
            ("ships_out_of_action", "10.217385"),
            ("aircraft_destroyed", "13.7"),
            ("cargo_landed", "26.571234"),
            ("base_open", "12.820512"),
            ("base_held", "20"),
            ("base_held", "10"),
            ("men_lost", "19.84"),
        ];
        assert_eq!(allied.objectives.len(), want.len(), "{name}");
        for (line, (kind, points)) in allied.objectives.iter().zip(want) {
            assert_eq!(line.kind, kind, "{name}");
            assert_eq!(line.points, fx(points), "{name} allied {kind}");
        }
        assert_eq!(allied.total, fx("181.149131"), "{name}");

        let out = &allied.objectives[1];
        assert_eq!(out.horizon_days, Some(184), "{name}");
        let ships: Vec<_> = out
            .ships_out
            .iter()
            .map(|s| (s.ship, s.days_out, s.share, s.points))
            .collect();
        assert_eq!(
            ships,
            vec![
                (ship(201), 30, fx("0.163043"), fx("1.63043")),
                (ship(202), 92, fx("0.5"), n(4)),
                (ship(203), 250, n(1), n(4)),
                (ship(204), 1, fx("0.005434"), fx("0.005434")),
                (ship(205), 23, fx("0.125"), fx("0.25")),
                (ship(206), 61, fx("0.331521"), fx("0.331521")),
            ],
            "{name}"
        );

        let japanese = &result.japanese;
        let want = [
            ("ships_sunk", "38"),
            ("ships_out_of_action", "7.85869"),
            ("aircraft_destroyed", "7.3"),
            ("base_open", "7.179487"),
            ("base_held", "0"),
            ("base_held", "0"),
            ("men_lost", "12.53"),
        ];
        assert_eq!(japanese.objectives.len(), want.len(), "{name}");
        for (line, (kind, points)) in japanese.objectives.iter().zip(want) {
            assert_eq!(line.kind, kind, "{name}");
            assert_eq!(line.points, fx(points), "{name} japanese {kind}");
        }
        assert_eq!(japanese.total, fx("72.868177"), "{name}");

        let out = &japanese.objectives[1];
        assert_eq!(out.horizon_days, Some(184), "{name}");
        let ships: Vec<_> = out
            .ships_out
            .iter()
            .map(|s| (s.ship, s.days_out, s.share, s.points))
            .collect();
        assert_eq!(
            ships,
            vec![
                (ship(11), 53, fx("0.288043"), fx("2.88043")),
                (ship(12), 184, n(1), n(1)),
                (ship(13), 183, fx("0.994565"), fx("3.97826")),
            ],
            "{name}"
        );

        assert_eq!(allied.margin, fx("108.280954"), "{name}");
        assert_eq!(japanese.margin, fx("-108.280954"), "{name}");
        assert_eq!(allied.outcome, Outcome::Victory(Level::Decisive), "{name}");
        assert_eq!(japanese.outcome, Outcome::Defeat(Level::Decisive), "{name}");
        // The two shares of base 1 sum to 19.999999, each being cut.
        assert_eq!(fx("12.820512") + fx("7.179487"), fx("19.999999"));
    }
}

#[test]
fn s4_case_b_what_a_point_is() {
    for (name, _) in FILES {
        let o = objectives_of(&file(name));
        let allied = Tally {
            men_lost: 100,
            aircraft: 10,
            cargo_t: BTreeMap::from([(base(1), n(100))]),
            ..Tally::default()
        };
        let result = scored(&o, allied, Tally::default());
        assert_eq!(result.allied.total, n(3), "{name}");
        assert_eq!(result.japanese.total, n(0), "{name}");
        assert_eq!(result.allied.margin, n(3), "{name}");
        assert_eq!(result.allied.outcome, Outcome::Stalemate, "{name}");
        for side in [&result.allied, &result.japanese] {
            let open = side
                .objectives
                .iter()
                .find(|line| line.kind == "base_open")
                .expect("base_open");
            assert_eq!(open.points, n(0), "{name}");
        }
    }
}

fn holds(bases: &[u32]) -> Tally {
    Tally {
        bases_held: bases.iter().map(|b| base(*b)).collect(),
        ..Tally::default()
    }
}

#[test]
fn s4_case_c_the_levels() {
    let carriers = |count: u32| Tally {
        sunk: BTreeMap::from([(ShipKind::Carrier, count)]),
        ..Tally::default()
    };
    let aircraft = |count: u32| Tally {
        aircraft: count,
        ..Tally::default()
    };
    let c6 = Tally {
        sunk: BTreeMap::from([(ShipKind::Cruiser, 1), (ShipKind::Destroyer, 1)]),
        ..holds(&[1, 4])
    };
    struct Row {
        case: &'static str,
        allied: Tally,
        japanese: Tally,
        allied_points: &'static str,
        japanese_points: &'static str,
        margin: &'static str,
        outcome: Outcome,
    }
    let row = |case, allied, japanese, a, j, margin, outcome| Row {
        case,
        allied,
        japanese,
        allied_points: a,
        japanese_points: j,
        margin,
        outcome,
    };
    let none = Tally::default;
    let rows = vec![
        row(
            "C1",
            holds(&[4]),
            none(),
            "10",
            "0",
            "10",
            Outcome::Stalemate,
        ),
        row(
            "C2",
            carriers(1),
            none(),
            "20",
            "0",
            "20",
            Outcome::Victory(Level::Minor),
        ),
        row(
            "C3",
            carriers(1),
            aircraft(1),
            "20",
            "0.1",
            "19.9",
            Outcome::Stalemate,
        ),
        row(
            "C4",
            holds(&[1, 4]),
            none(),
            "30",
            "0",
            "30",
            Outcome::Victory(Level::Minor),
        ),
        row(
            "C5",
            none(),
            holds(&[1, 4]),
            "0",
            "30",
            "-30",
            Outcome::Defeat(Level::Minor),
        ),
        row(
            "C6",
            none(),
            c6,
            "0",
            "40",
            "-40",
            Outcome::Defeat(Level::Major),
        ),
        row(
            "C7",
            carriers(3),
            aircraft(1),
            "60",
            "0.1",
            "59.9",
            Outcome::Victory(Level::Major),
        ),
        row(
            "C8",
            carriers(3),
            none(),
            "60",
            "0",
            "60",
            Outcome::Victory(Level::Decisive),
        ),
    ];
    for (name, _) in FILES {
        let o = objectives_of(&file(name));
        for r in &rows {
            let result = scored(&o, r.allied.clone(), r.japanese.clone());
            let case = r.case;
            assert_eq!(result.allied.total, fx(r.allied_points), "{name} {case}");
            assert_eq!(
                result.japanese.total,
                fx(r.japanese_points),
                "{name} {case}"
            );
            assert_eq!(result.allied.margin, fx(r.margin), "{name} {case}");
            assert_eq!(result.allied.outcome, r.outcome, "{name} {case}");
            assert_eq!(
                result.japanese.outcome,
                r.outcome.mirror(),
                "{name} {case} mirror"
            );
        }
    }
}
