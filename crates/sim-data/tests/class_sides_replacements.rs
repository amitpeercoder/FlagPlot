//! Decision 0173, the architect's ruling 3: a replacement's aircraft type is
//! checked against the file of sides, as a ship's class and an air group's
//! type are. An arrival names an air group and no type of its own, so the
//! type it brings is its group's, which the check reads already.
//!
//! # Hand calculation
//!
//! `data/scenarios/07_full_slice.toml` names `class_sides_full_slice.csv`,
//! which gives type 2103 (the Betty, `g4m1-11`) to the Japanese side alone.
//! The file's first replacement stream is the Japanese at base 2 in type
//! 2103: it loads. The same file with that stream's type written 2101 (the
//! Dauntless, `sbd-3`, which the file gives to the Allied side alone) is a
//! Japanese replacement of a type the file of sides gives to the other side
//! alone, and is refused, naming the type and the side that has it.

use std::path::Path;

use sim_data::Scenario;

const FILE: &str = "data/scenarios/07_full_slice.toml";
const STREAM: &str =
    "[[replacement]]\nside = \"japanese\"\nbase = 2\naircraft_type = 2103\naircraft_per_day = 2";

fn root() -> std::path::PathBuf {
    Path::new(env!("CARGO_MANIFEST_DIR")).join("../..")
}

fn text() -> String {
    std::fs::read_to_string(root().join(FILE)).expect("the full slice reads")
}

#[test]
fn a_replacement_of_the_sides_own_type_loads() {
    let path = root().join(FILE);
    assert!(text().contains(STREAM), "the stream the test alters");
    Scenario::from_text(&text(), &path).expect("the file as it is loads");
}

#[test]
fn a_replacement_of_a_type_the_other_side_alone_has_is_refused() {
    let path = root().join(FILE);
    let altered = text().replacen(STREAM, &STREAM.replacen("2103", "2101", 1), 1);
    assert_ne!(altered, text());
    let message = match Scenario::from_text(&altered, &path) {
        Ok(_) => panic!("the replacement of the other side's type loaded"),
        Err(e) => e.to_string().to_lowercase(),
    };
    assert!(
        message.contains("replacement")
            && message.contains("japanese")
            && message.contains("aircraft type 2101")
            && message.contains("allied side alone"),
        "{message}"
    );
}
