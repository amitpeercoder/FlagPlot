//! Decision 0244, rules 16 and 17: the map keeps each field of distances by
//! sea once it is worked, and what it keeps is what a fresh search gives. No
//! number is worked by hand here; each test holds the kept field equal to
//! the fresh search ([`Map::sea_distances_fresh`], which never reads the
//! store), or a game played with the store equal to the same game played
//! without it.
//!
//! Rule 16: on each of the three maps the game files use (the south-west
//! Pacific, Midway, and the map from Papua to Midway), the fields to every
//! base hex of one game on it and to a spread of a hundred other hexes equal
//! the fresh search.
//!
//! Rule 17: the first days of the table's 39 days
//! (`table-rear-bases/07b_slice_submarines.toml`, the game the profile of
//! decision 0242's step 5 was taken on) are played twice with both staffs,
//! once as the game is and once on a map that keeps nothing, and the hash of
//! every day is the same.

use std::collections::BTreeSet;

use sim_core::hex::Hex;
use sim_core::map::Map;
use sim_data::Scenario;
use sim_staff::{as_staffs, staffs};

use crate::common::{self, data_dir};

/// The days of rule 17: not fewer than three, and few enough that a debug
/// build runs the test in seconds.
const DAYS: u32 = 3;

fn load(file: &str) -> Scenario {
    common::load_live(&data_dir().join(file)).expect("the game loads")
}

/// The fields to every base hex of the game and to a spread of a hundred
/// other hexes of its map are the fresh search, asked once and asked again.
fn fields_equal_the_fresh_search(file: &str) {
    let scenario = load(file);
    let map = scenario.world.map();
    let mut targets: BTreeSet<Hex> = scenario
        .world
        .umpire()
        .bases
        .values()
        .map(|base| base.hex)
        .collect();
    assert!(!targets.is_empty(), "{file} has bases");
    let hexes: Vec<Hex> = map.iter().map(|(hex, _)| *hex).collect();
    let step = (hexes.len() / 100).max(1);
    targets.extend(hexes.iter().step_by(step).take(100));
    for target in targets {
        let fresh = map.sea_distances_fresh(target);
        assert_eq!(*map.sea_field(target), fresh, "{file}: {target}");
        assert_eq!(*map.sea_field(target), fresh, "{file}: {target} again");
        assert_eq!(map.sea_distances_to(target), fresh, "{file}: {target} copy");
    }
}

#[test]
fn on_the_south_west_pacific_map_a_kept_field_is_the_fresh_search() {
    fields_equal_the_fresh_search("scenarios/table-rear-bases/07b_slice_submarines.toml");
}

#[test]
fn on_the_midway_map_a_kept_field_is_the_fresh_search() {
    fields_equal_the_fresh_search("scenarios/midway/base_midway.toml");
}

#[test]
fn on_the_map_from_papua_to_midway_a_kept_field_is_the_fresh_search() {
    fields_equal_the_fresh_search(
        "scenarios/wide-map/placeholder_the_39_days_on_the_wide_sea.toml",
    );
}

/// The hash of each of the first days, played with both staffs.
fn day_hashes(mut scenario: Scenario) -> Vec<u64> {
    let held = staffs();
    for _ in 0..DAYS {
        scenario
            .next_day_watched(as_staffs(&held), &mut |_, _| {})
            .expect("a day resolves")
            .expect("a day to resolve");
    }
    scenario.world.day_hashes().to_vec()
}

#[test]
fn a_game_is_the_same_with_the_store_as_on_a_map_that_keeps_nothing() {
    let file = "scenarios/table-rear-bases/07b_slice_submarines.toml";
    let with = load(file);
    let mut without = with.clone();
    without.world.keep_no_fields();
    // The two maps are equal, and the second keeps nothing.
    let same: &Map = with.world.map();
    assert_eq!(same, without.world.map());
    let with_hashes = day_hashes(with.clone());
    let without_hashes = day_hashes(without.clone());
    assert_eq!(with_hashes.len(), DAYS as usize);
    assert_eq!(with_hashes, without_hashes);
}
