//! The table's 39 days laid on the wide sea: the placeholder game that
//! decision 0242's step 5 times (rule 22). No rule is proved here and no
//! number of play is asserted: the game is for timing alone, offered to
//! nobody, and it is not the source game played on another map.
//!
//! What is proved is that the file loads, that it is on the map from Papua to
//! Midway (10,395 hexes), that it holds as many ships, task forces, air
//! groups, land units and bases as the source game it was made from, that the
//! two differ in the hexes and the names of the map, its land links and the
//! game, and in nothing else, and that the committed files are the files of
//! the script `scripts/wide-map/lay_on_the_wide_sea.py`, by the checksum
//! that script prints.
//!
//! The tests crate runs no script, so the check is a checksum, not a run of
//! the script: `placeholder_the_39_days_on_the_wide_sea.fnv64` holds the
//! 64-bit FNV-1a checksum of each file the script makes, and the test
//! computes the same of the committed files. A file edited by hand, or made
//! by a script that was changed without the files being made again, fails.
//! `python3 scripts/wide-map/lay_on_the_wide_sea.py --check` says the rest:
//! that the files are what the script gives from the source as it stands.
//!
//! The source is `data/scenarios/table-rear-bases/07b_slice_submarines.toml`,
//! built on other files (decision 0234). Both are read through the resolved
//! text, so a row of the one and of the other is compared as a row.
//!
//! The files are in `data/scenarios/wide-map/`, a folder of their own so that
//! no loop over `data/scenarios/*.toml` runs them (decision 0072).

use std::fs;
use std::path::PathBuf;

use sim_core::hex::Hex;
use sim_core::map::HexKind;
use sim_data::Scenario;

use crate::common::{self, data_dir};

const SOURCE: &str = "scenarios/table-rear-bases/07b_slice_submarines.toml";
const STEM: &str = "scenarios/wide-map/placeholder_the_39_days_on_the_wide_sea";

fn path(suffix: &str) -> PathBuf {
    data_dir().join(format!("{STEM}{suffix}"))
}

fn load(file: PathBuf) -> Scenario {
    common::load_live(&file).expect("the game loads")
}

/// The 64-bit FNV-1a checksum the script prints, in sixteen hex digits.
fn fnv64(bytes: &[u8]) -> String {
    let mut hash: u64 = 0xcbf2_9ce4_8422_2325;
    for byte in bytes {
        hash ^= u64::from(*byte);
        hash = hash.wrapping_mul(0x0100_0000_01b3);
    }
    format!("{hash:016x}")
}

fn rows_of(text: &str, table: &str) -> usize {
    text.lines().filter(|line| *line == table).count()
}

#[test]
fn it_loads_on_the_map_from_papua_to_midway_and_is_marked_a_placeholder() {
    let scenario = load(path(".toml"));
    assert!(scenario.placeholder);
    assert_eq!(
        scenario.name,
        "Placeholder: the 39 days laid on the wide sea, for timing"
    );
    assert_eq!(scenario.days, 39);
    let map = scenario.world.map();
    let hexes = (-60..=58)
        .flat_map(|r| (-80..=80).map(move |q| Hex::new(q, r)))
        .filter(|h| map.get(*h).is_some())
        .count();
    assert_eq!(hexes, 10_395);
    // Its header says what it is and that it is for timing alone.
    let head = common::headers(&path(".toml"));
    assert!(head.contains("FOR TIMING ALONE"));
    assert!(head.contains("scripts/wide-map/lay_on_the_wide_sea.py"));
}

#[test]
fn it_holds_as_many_units_as_the_source_and_differs_from_it_in_hexes_and_names_alone() {
    let source = load(data_dir().join(SOURCE));
    let copy = load(path(".toml"));
    let (a, b) = (source.world.umpire(), copy.world.umpire());
    assert_eq!(a.ships.len(), b.ships.len());
    assert_eq!(a.task_forces.len(), b.task_forces.len());
    assert_eq!(a.air_groups.len(), b.air_groups.len());
    assert_eq!(a.land_units.len(), b.land_units.len());
    assert_eq!(a.bases.len(), b.bases.len());
    assert!(a.ships.len() > 100, "the source holds the 39 days' ships");

    // Every row of the resolved text, held apart or on the map: the same
    // count of each.
    let text_a = common::resolved_text(&data_dir().join(SOURCE));
    let text_b = common::resolved_text(&path(".toml"));
    for table in [
        "[[ship]]",
        "[[task_force]]",
        "[[air_group]]",
        "[[land_unit]]",
        "[[base]]",
        "[[submarine]]",
        "[[command]]",
        "[[estimate]]",
        "[[arrival]]",
        "[[island]]",
    ] {
        assert_eq!(rows_of(&text_a, table), rows_of(&text_b, table), "{table}");
    }
    // Line for line, the two differ only in a hex (`q`, `r`) and in the names
    // of the game, of the map and of the land links.
    let (lines_a, lines_b): (Vec<&str>, Vec<&str>) =
        (text_a.lines().collect(), text_b.lines().collect());
    assert_eq!(lines_a.len(), lines_b.len());
    for (x, y) in lines_a.iter().zip(&lines_b) {
        if x != y {
            let key = x.split(" = ").next().unwrap();
            assert!(
                ["q", "r", "map", "land_links", "name"].contains(&key),
                "a line that is not a hex or a name differs: {x} / {y}"
            );
            assert_eq!(key, y.split(" = ").next().unwrap());
        }
    }
}

#[test]
fn every_base_is_on_a_coast_hex_and_every_force_on_a_hex_ships_can_enter() {
    let copy = load(path(".toml"));
    let truth = copy.world.umpire();
    let map = copy.world.map();
    for base in truth.bases.values() {
        assert_eq!(
            map.get(base.hex).map(|d| d.kind),
            Some(HexKind::Coast),
            "{}",
            base.name
        );
    }
    for force in truth.task_forces.values() {
        assert!(map.is_navigable(force.position()), "{}", force.name);
    }
    // Men ashore are on land or coast.
    for unit in truth.land_units.values() {
        if let Some(hex) = unit.hex {
            assert!(
                matches!(
                    map.get(hex).map(|d| d.kind),
                    Some(HexKind::Land | HexKind::Coast)
                ),
                "{}",
                unit.name
            );
        }
    }
}

#[test]
fn the_committed_files_are_the_files_the_script_made() {
    let sums = fs::read_to_string(path(".fnv64")).expect("the checksums are committed");
    let mut seen = 0;
    for line in sums.lines() {
        let (sum, name) = line
            .split_once("  ")
            .expect("a checksum, two spaces, a name");
        let file = data_dir().join("scenarios/wide-map").join(name);
        let bytes = fs::read(&file).unwrap_or_else(|e| panic!("{name}: {e}"));
        assert_eq!(fnv64(&bytes), sum, "{name} is not what the script made");
        seen += 1;
    }
    assert_eq!(seen, 2, "the game and its land links file");
}
