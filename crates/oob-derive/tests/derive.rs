//! The derivation tool against a small synthetic facts directory.
//!
//! `base()` is a complete data set that passes `oob_check::check_files`.
//! Each test edits or adds a few rows in memory and says what must happen.
//!
//! # The base ship, worked by hand
//!
//! The list's date is 1942-08-08 and the rules are those of decision 0020:
//! gun 6 kg per damage point, torpedo 0.4 per kg of warhead, toughness 25
//! long tons per point. Class `us-test-class`, all rows preferred:
//!
//! | Figure | Rows | Working | Result |
//! | --- | --- | --- | --- |
//! | kind | type heavy_cruiser | cruiser | `cruiser` |
//! | cruise_speed_kn | endurance_speed_kn 15 | | 15 |
//! | max_speed_kn | 32.5 | | 32.5 |
//! | fuel_capacity_t | fuel_capacity_lt 1600 | | 1600 |
//! | endurance_nm | 8000 | | 8000 |
//! | cargo_capacity_t | | fixed | 0 |
//! | main_guns | main_battery fit, count 8 | | 8 |
//! | gun_rounds_per_min | rate_of_fire_practical_rpm of the gun, 3.5 | | 3.5 |
//! | gun_rounds_per_gun | main_rounds_per_gun 150 | | 150 |
//! | gun_damage | shell_weight_kg 118 | 118 / 6 = 19.666666 (truncated at six places) | 19.666666 |
//! | torpedo_tubes | torpedo_tubes fit, count 6 | | 6 |
//! | torpedo_tubes_one_side | no split row: not split | the whole count | 6 |
//! | torpedo_damage | warhead_kg 490 | 490 x 0.4 = 196 | 196 |
//! | toughness | displacement_standard_lt 10,000 | 10,000 / 25 = 400 | 400 |
//! | radar | surface_search_radar fit, count 1 | | 1 |
//!
//! So the class row is
//! `1000,Test class,cruiser,15,32.5,1600,8000,0,8,3.5,150,19.666666,6,6,196,400,1`.
//!
//! The gun's design rate of fire (`rate_of_fire_rpm` 5, a theoretical rate)
//! is also in the facts; the tool does not read it.

use std::collections::BTreeMap;
use std::path::{Path, PathBuf};

use oob_derive::{derive, run, Outcome, Outputs};

type Files = BTreeMap<String, String>;

const DATE: &str = "1942-08-08";

const RULES: &str = "constants_are_placeholders = true\n\
    gun_shell_kg_per_damage = 6\n\
    torpedo_damage_per_warhead_kg = \"0.4\"\n\
    displacement_lt_per_toughness = 25\n";

const BASE_ROW: &str =
    "1000,Test class,cruiser,15,32.5,1600,8000,0,8,3.5,150,19.666666,6,6,196,400,1";

/// The class of each ship key the made data uses, for pinning class rows
/// (decision 0077): ships of one class share an id, as the tool's old
/// numbering gave them when their figures were equal. A test of ships of
/// one class with different figures writes its own `class_ids`.
fn class_of(ship: &str) -> &str {
    match ship {
        "shp" | "shp2" => "a-us-test-class",
        "boat" => "b-jp-boat-class",
        other => other,
    }
}

thread_local! {
    /// A test of ships of one class with different figures sets this, so
    /// that each ship has an id of its own (decision 0077).
    static OWN_IDS: std::cell::Cell<bool> = const { std::cell::Cell::new(false) };
}

fn each_ship_has_its_own_id() {
    OWN_IDS.with(|own| own.set(true));
}

/// An inline `class_ids` table: one id for each class, in class order from
/// 1000.
fn pins(ships: &[&str]) -> String {
    if OWN_IDS.with(std::cell::Cell::get) {
        let rows: Vec<String> = ships
            .iter()
            .enumerate()
            .map(|(n, ship)| format!("\"{}\" = [\"{ship}\"]", 1000 + n))
            .collect();
        return format!("class_ids = {{ {} }}\n", rows.join(", "));
    }
    let mut groups: BTreeMap<&str, Vec<&str>> = BTreeMap::new();
    for ship in ships {
        groups.entry(class_of(ship)).or_default().push(ship);
    }
    let rows: Vec<String> = groups
        .values()
        .enumerate()
        .map(|(n, members)| {
            let names: Vec<String> = members.iter().map(|m| format!("\"{m}\"")).collect();
            format!("\"{}\" = [{}]", 1000 + n, names.join(", "))
        })
        .collect();
    format!("class_ids = {{ {} }}\n", rows.join(", "))
}

fn list(ships: &[&str], assumed: &[&str]) -> String {
    let quoted = |names: &[&str]| {
        names
            .iter()
            .map(|n| format!("\"{n}\""))
            .collect::<Vec<_>>()
            .join(", ")
    };
    format!(
        "name = \"Test list\"\ndate = \"{DATE}\"\nrules = \"rules.toml\"\n\
         output = \"../reference/test_out.csv\"\nfirst_class_id = 1000\n\
         ships = [{}]\nradar_unknown_means_none = [{}]\n{}",
        quoted(ships),
        quoted(assumed),
        pins(ships)
    )
}

const FACT_HEADER: &str = "id,entity,attribute,value,valid_from,valid_to,\
    source,locator,accessed,confidence,basis,standing,note\n";

const FIT_HEADER: &str = "id,carrier_type,carrier,slot,item_type,item,count,valid_from,valid_to,\
    source,locator,accessed,confidence,basis,standing,note\n";

const SOURCE_TAIL: &str = "p.1,2026-11-10";

/// A fact row. `from` and `to` are the validity.
#[allow(clippy::too_many_arguments)]
fn fact_row(
    id: u32,
    entity: &str,
    attribute: &str,
    value: &str,
    from: &str,
    to: &str,
    confidence: &str,
    standing: &str,
) -> String {
    format!(
        "{id},{entity},{attribute},{value},{from},{to},a,{SOURCE_TAIL},{confidence},stated,{standing},a note"
    )
}

fn fact(id: u32, entity: &str, attribute: &str, value: &str) -> String {
    fact_row(id, entity, attribute, value, "", "", "medium", "preferred")
}

#[allow(clippy::too_many_arguments)]
fn fit_row(
    id: u32,
    carrier_type: &str,
    carrier: &str,
    slot: &str,
    item_type: &str,
    item: &str,
    count: &str,
    validity: (&str, &str),
    source: &str,
    standing: &str,
) -> String {
    format!(
        "{id},{carrier_type},{carrier},{slot},{item_type},{item},{count},{},{},{source},{SOURCE_TAIL},medium,stated,{standing},a note",
        validity.0, validity.1
    )
}

fn class_fit(id: u32, slot: &str, item_type: &str, item: &str, count: &str) -> String {
    fit_row(
        id,
        "ship_class",
        "us-test-class",
        slot,
        item_type,
        item,
        count,
        ("", ""),
        "a",
        "preferred",
    )
}

fn ship_fit(id: u32, ship: &str, slot: &str, item_type: &str, item: &str, count: &str) -> String {
    fit_row(
        id,
        "ship",
        ship,
        slot,
        item_type,
        item,
        count,
        ("", ""),
        "a",
        "preferred",
    )
}

fn table(header: &str, rows: &[String]) -> String {
    let mut text = header.to_string();
    for row in rows {
        text.push_str(row);
        text.push('\n');
    }
    text
}

fn base() -> Files {
    let empty_fact = FACT_HEADER.to_string();
    let files = [
        (
            "sources.csv",
            "id,key,reliability\n1000,a,A\n1001,b,B\n1002,c,C\n".to_string(),
        ),
        ("places.csv", "id,key\n".to_string()),
        (
            "engagements.csv",
            "id,key,date_from,date_to\n".to_string(),
        ),
        (
            "ship_classes.csv",
            "id,key,name,nation,type\n\
             1000,us-test-class,Test class,us,heavy_cruiser\n\
             1001,jp-boat-class,Boat class,jp,seaplane_carrier\n"
                .to_string(),
        ),
        (
            "ships.csv",
            "id,key,name,nation,class,hull_number\n\
             1000,shp,Shp,us,us-test-class,\n\
             1001,shp2,Shp 2,us,us-test-class,\n\
             1002,boat,Boat,jp,jp-boat-class,\n"
                .to_string(),
        ),
        ("aircraft_types.csv", "id,key\n".to_string()),
        (
            "weapons.csv",
            "id,key\n1000,gun\n1001,tube\n1002,big-gun\n".to_string(),
        ),
        (
            "sensors.csv",
            "id,key\n1000,radar-a\n1001,radar-b\n1002,jp-radar-any\n1003,radar-c\n1004,radar-d\n".to_string(),
        ),
        ("air_units.csv", "id,key,parent\n".to_string()),
        (
            "attributes.csv",
            "key,applies_to,value_type,cardinality\n\
             max_speed_kn,ship_class,decimal,one\n\
             max_speed_kn,ship,decimal,one\n\
             endurance_speed_kn,ship_class,decimal,one\n\
             endurance_nm,ship_class,integer,one\n\
             fuel_capacity_lt,ship_class,integer,one\n\
             displacement_standard_lt,ship_class,integer,one\n\
             main_rounds_per_gun,ship_class,integer,one\n\
             shell_weight_kg,weapon,decimal,one\n\
             rate_of_fire_practical_rpm,weapon,decimal,one\n\
             rate_of_fire_rpm,weapon,decimal,one\n\
             warhead_kg,weapon,decimal,one\n\
             display,sensor,text,one\n"
                .to_string(),
        ),
        ("gaps.csv", "entity_type,entity,what\n".to_string()),
        (
            "ship_class_facts.csv",
            table(
                FACT_HEADER,
                &[
                    fact(1, "us-test-class", "max_speed_kn", "32.5"),
                    fact(2, "us-test-class", "endurance_speed_kn", "15"),
                    fact(3, "us-test-class", "endurance_nm", "8000"),
                    fact(4, "us-test-class", "fuel_capacity_lt", "1600"),
                    fact(5, "us-test-class", "displacement_standard_lt", "10000"),
                    fact(6, "us-test-class", "main_rounds_per_gun", "150"),
                ],
            ),
        ),
        ("ship_facts.csv", empty_fact.clone()),
        ("aircraft_type_facts.csv", empty_fact.clone()),
        (
            "weapon_facts.csv",
            table(
                FACT_HEADER,
                &[
                    fact(1, "gun", "shell_weight_kg", "118"),
                    fact(2, "gun", "rate_of_fire_practical_rpm", "3.5"),
                    fact(3, "tube", "warhead_kg", "490"),
                    fact(4, "big-gun", "shell_weight_kg", "0.1234567"),
                    fact(5, "big-gun", "rate_of_fire_practical_rpm", "2"),
                    fact(6, "gun", "rate_of_fire_rpm", "5"),
                ],
            ),
        ),
        (
            "sensor_facts.csv",
            table(
                FACT_HEADER,
                &[
                    fact(1, "radar-a", "display", "PPI and A-scope"),
                    fact(2, "radar-b", "display", "A-scope"),
                    fact(3, "radar-d", "display", "A-scope and PPI"),
                ],
            ),
        ),
        ("air_unit_facts.csv", empty_fact),
        (
            "fits.csv",
            table(
                FIT_HEADER,
                &[
                    class_fit(1, "main_battery", "weapon", "gun", "8"),
                    class_fit(2, "torpedo_tubes", "weapon", "tube", "6"),
                    class_fit(3, "surface_search_radar", "sensor", "radar-a", "1"),
                ],
            ),
        ),
        (
            "engagement_forces.csv",
            "id,engagement,member_type,member,source,locator,accessed,confidence,basis,standing,note\n"
                .to_string(),
        ),
        (
            "engagement_events.csv",
            "id,engagement,time,range_m,bearing_deg,value,\
             source,locator,accessed,confidence,basis,standing,note\n"
                .to_string(),
        ),
        (
            "engagement_positions.csv",
            "id,engagement,time,lat,lon,bearing_deg,distance_nm,course_deg,speed_kn,\
             source,locator,accessed,confidence,basis,standing,note\n"
                .to_string(),
        ),
        (
            "engagement_outcomes.csv",
            "id,engagement,value,source,locator,accessed,confidence,basis,standing,note\n"
                .to_string(),
        ),
    ];
    files
        .into_iter()
        .map(|(name, text)| (name.to_string(), text))
        .collect()
}

fn replace_row(files: &mut Files, file: &str, id: u32, line: String) {
    let text = files.get_mut(file).expect("a file of the base set");
    let prefix = format!("{id},");
    let mut found = false;
    let rebuilt: Vec<String> = text
        .lines()
        .map(|l| {
            if l.starts_with(&prefix) {
                found = true;
                line.clone()
            } else {
                l.to_string()
            }
        })
        .collect();
    assert!(found, "row {id} of {file}");
    *text = rebuilt.join("\n") + "\n";
}

fn remove_row(files: &mut Files, file: &str, id: u32) {
    let text = files.get_mut(file).expect("a file of the base set");
    let prefix = format!("{id},");
    let kept: Vec<&str> = text.lines().filter(|l| !l.starts_with(&prefix)).collect();
    assert!(kept.len() < text.lines().count(), "row {id} of {file}");
    *text = kept.join("\n") + "\n";
}

fn add_row(files: &mut Files, file: &str, line: String) {
    let text = files.get_mut(file).expect("a file of the base set");
    text.push_str(&line);
    text.push('\n');
}

fn derived(ships: &[&str], files: &Files) -> Result<Outputs, Vec<String>> {
    derive_with_rules(ships, &[], RULES, files)
}

fn derive_with_rules(
    ships: &[&str],
    assumed: &[&str],
    rules: &str,
    files: &Files,
) -> Result<Outputs, Vec<String>> {
    derive("list.toml", &list(ships, assumed), rules, files)
        .map_err(|problems| problems.iter().map(ToString::to_string).collect())
}

#[track_caller]
fn derives(ships: &[&str], files: &Files) -> Outputs {
    derived(ships, files).unwrap_or_else(|problems| panic!("{problems:#?}"))
}

#[track_caller]
fn fails(ships: &[&str], files: &Files) -> Vec<String> {
    derived(ships, files).expect_err("problems expected")
}

#[track_caller]
fn assert_one(problems: &[String], expected: &[&str]) {
    assert_eq!(problems.len(), 1, "{problems:#?}");
    for want in expected {
        assert!(problems[0].contains(want), "`{want}` in {problems:#?}");
    }
}

/// The records of a generated CSV, without its comment lines or header.
fn records(text: &str) -> Vec<Vec<String>> {
    csv::ReaderBuilder::new()
        .comment(Some(b'#'))
        .from_reader(text.as_bytes())
        .records()
        .map(|r| r.expect("a record").iter().map(str::to_string).collect())
        .collect()
}

/// The sources row of a figure of a class row.
fn source_of(outputs: &Outputs, class_id: &str, figure: &str) -> Vec<String> {
    records(&outputs.sources_csv)
        .into_iter()
        .find(|r| r[0] == class_id && r[1] == figure)
        .unwrap_or_else(|| panic!("no sources row for {class_id} {figure}"))
}

fn class_lines(outputs: &Outputs) -> Vec<String> {
    outputs
        .class_csv
        .lines()
        .filter(|l| !l.starts_with('#'))
        .skip(1)
        .map(str::to_string)
        .collect()
}

fn comments(text: &str) -> String {
    text.lines()
        .filter(|l| l.starts_with('#'))
        .collect::<Vec<_>>()
        .join("\n")
}

// The data set itself.

#[test]
fn the_base_data_set_passes_the_checker() {
    let report = oob_check::check_files(&base());
    assert!(report.is_clean(), "{:#?}", report.problems);
}

// A ship with everything preferred.

#[test]
fn a_ship_with_everything_preferred_derives_exactly() {
    let outputs = derives(&["shp"], &base());

    // 118 kg / 6 = 19.666666, written exactly; 490 x 0.4 = 196;
    // 10,000 / 25 = 400; 3.5 rounds a minute stays "3.5".
    assert_eq!(class_lines(&outputs), [BASE_ROW]);
    assert_eq!(
        outputs.class_csv.lines().find(|l| l.starts_with("id,")),
        Some(
            "id,name,kind,cruise_speed_kn,max_speed_kn,fuel_capacity_t,endurance_nm,\
             cargo_capacity_t,main_guns,gun_rounds_per_min,gun_rounds_per_gun,gun_damage,\
             torpedo_tubes,torpedo_tubes_one_side,torpedo_damage,toughness,radar"
        )
    );

    let damage = source_of(&outputs, "1000", "gun_damage");
    assert_eq!(damage[2], "19.666666");
    assert_eq!(
        damage[3],
        "shell_weight_kg of the main_battery weapon / gun_shell_kg_per_damage"
    );
    assert_eq!(damage[4], "fits.csv:1 weapon_facts.csv:1");
    assert_eq!(damage[5], "");
    assert_eq!(source_of(&outputs, "1000", "torpedo_damage")[2], "196");
    assert_eq!(
        source_of(&outputs, "1000", "torpedo_damage")[4],
        "fits.csv:2 weapon_facts.csv:3"
    );
    let toughness = source_of(&outputs, "1000", "toughness");
    assert_eq!((toughness[2].as_str(), toughness[5].as_str()), ("400", ""));
    assert_eq!(toughness[4], "ship_class_facts.csv:5");
    assert_eq!(source_of(&outputs, "1000", "gun_rounds_per_min")[2], "3.5");
    // The practical rate is the one read; the design rate is not.
    assert_eq!(
        source_of(&outputs, "1000", "gun_rounds_per_min")[4],
        "fits.csv:1 weapon_facts.csv:2"
    );
    assert_eq!(source_of(&outputs, "1000", "cargo_capacity_t")[4], "");
    assert_eq!(
        source_of(&outputs, "1000", "kind")[4],
        "ship_classes.csv:1000 ships.csv:1000"
    );
    // 15 figures for the one class row.
    assert_eq!(records(&outputs.sources_csv).len(), 15);

    assert_eq!(records(&outputs.ships_csv), [["shp", "1000", "Test class"]]);
}

#[test]
fn the_header_states_the_constants_as_placeholders() {
    let outputs = derives(&["shp"], &base());
    let header = comments(&outputs.class_csv);
    assert!(header.contains("GENERATED by oob-derive"));
    assert!(header.contains("List: list.toml: Test list (as of 1942-08-08)"));
    assert!(header.contains("Rules: rules.toml"));
    assert!(header.contains("MODEL PARAMETERS AND PLACEHOLDERS, not history"));
    assert!(header.contains("gun_shell_kg_per_damage = 6"));
    assert!(header.contains("torpedo_damage_per_warhead_kg = 0.4"));
    assert!(header.contains("displacement_lt_per_toughness = 25"));
    assert!(header.contains("Exceptions used (decision 0020, 3): none"));
    assert!(header.contains("Radar assumptions used (decision 0019, 5): none"));
}

#[test]
fn a_decimal_with_more_than_six_places_is_a_bad_value() {
    // Weapon `big-gun` has a shell of 0.1234567 kg: seven places.
    let mut files = base();
    replace_row(
        &mut files,
        "fits.csv",
        1,
        class_fit(1, "main_battery", "weapon", "big-gun", "8"),
    );
    let problems = fails(&["shp"], &files);
    assert_one(
        &problems,
        &[
            "shp: bad-value: gun_damage:",
            "weapon_facts.csv:4",
            "more than 6 decimal places",
        ],
    );
}

// Rate of fire: the practical rate only, with no fallback.

#[test]
fn a_weapon_with_only_a_design_rate_is_missing_a_practical_rate() {
    // The base gun has a practical rate (row 2) and a design rate (row 6).
    // Without the practical one, the design rate is not used.
    let mut files = base();
    remove_row(&mut files, "weapon_facts.csv", 2);
    let problems = fails(&["shp"], &files);
    assert_one(
        &problems,
        &[
            "shp: missing: gun_rounds_per_min:",
            "rate_of_fire_practical_rpm of weapon gun: no rows in the facts",
            "a rate_of_fire_rpm row exists (weapon_facts.csv:6 (preferred; 5))",
            "a theoretical or maximum rate, which the tool does not read",
        ],
    );
}

#[test]
fn a_weapon_with_no_rate_at_all_says_so() {
    let mut files = base();
    remove_row(&mut files, "weapon_facts.csv", 2);
    remove_row(&mut files, "weapon_facts.csv", 6);
    let problems = fails(&["shp"], &files);
    assert_one(
        &problems,
        &[
            "shp: missing: gun_rounds_per_min:",
            "no rate_of_fire_rpm row exists either",
        ],
    );
}

#[test]
fn a_practical_rate_that_is_not_readable_is_reported_by_its_standing() {
    // Rows exist but none is preferred: the usual kind says why.
    let mut files = base();
    replace_row(
        &mut files,
        "weapon_facts.csv",
        2,
        fact_row(
            2,
            "gun",
            "rate_of_fire_practical_rpm",
            "3.5",
            "",
            "",
            "low",
            "unconfirmed",
        ),
    );
    let problems = fails(&["shp"], &files);
    assert_one(
        &problems,
        &[
            "shp: not-preferred: gun_rounds_per_min:",
            "weapon_facts.csv:2 (unconfirmed",
        ],
    );
}

// Each kind of problem.

#[test]
fn an_unknown_ship_gives_one_problem_and_nothing_more() {
    let problems = fails(&["nosuch"], &base());
    assert_eq!(problems.len(), 1);
    assert!(
        problems[0].starts_with("nosuch: unknown-ship: "),
        "{problems:?}"
    );
}

#[test]
fn a_missing_fact_names_the_ship_the_fact_and_the_class() {
    let mut files = base();
    remove_row(&mut files, "ship_class_facts.csv", 3);
    let problems = fails(&["shp"], &files);
    assert_one(
        &problems,
        &[
            "shp: missing: endurance_nm:",
            "endurance_nm of class us-test-class",
        ],
    );
}

#[test]
fn a_disputed_fact_is_not_preferred_and_lists_the_rows() {
    let mut files = base();
    replace_row(
        &mut files,
        "ship_class_facts.csv",
        1,
        fact_row(
            1,
            "us-test-class",
            "max_speed_kn",
            "32.5",
            "",
            "",
            "medium",
            "disputed",
        ),
    );
    add_row(
        &mut files,
        "ship_class_facts.csv",
        fact_row(
            7,
            "us-test-class",
            "max_speed_kn",
            "33",
            "",
            "",
            "medium",
            "disputed",
        ),
    );
    let problems = fails(&["shp"], &files);
    assert_one(
        &problems,
        &[
            "shp: not-preferred: max_speed_kn:",
            "ship_class_facts.csv:1 (disputed; 32.5",
            "ship_class_facts.csv:7 (disputed; 33",
            "us-test-class",
        ],
    );
}

#[test]
fn rows_for_other_dates_only_are_not_on_date() {
    let mut files = base();
    replace_row(
        &mut files,
        "ship_class_facts.csv",
        1,
        fact_row(
            1,
            "us-test-class",
            "max_speed_kn",
            "32.5",
            "",
            "1942-01-01",
            "medium",
            "preferred",
        ),
    );
    let problems = fails(&["shp"], &files);
    assert_one(
        &problems,
        &[
            "shp: not-on-date: max_speed_kn:",
            "ship_class_facts.csv:1 (preferred",
        ],
    );
}

#[test]
fn two_preferred_rows_that_disagree_are_a_conflict() {
    // The checker does not compare fits, so two preferred main battery
    // counts can disagree.
    let mut files = base();
    add_row(
        &mut files,
        "fits.csv",
        class_fit(10, "main_battery", "weapon", "gun", "9"),
    );
    let problems = fails(&["shp"], &files);
    assert_one(
        &problems,
        &[
            "shp: conflict: main_guns:",
            "fits.csv:1 (preferred; gun x 8",
            "fits.csv:10 (preferred; gun x 9",
        ],
    );
}

#[test]
fn two_preferred_rows_that_agree_are_fine_and_both_are_cited() {
    let mut files = base();
    add_row(
        &mut files,
        "fits.csv",
        fit_row(
            10,
            "ship_class",
            "us-test-class",
            "main_battery",
            "weapon",
            "gun",
            "8",
            ("", ""),
            "b",
            "preferred",
        ),
    );
    let outputs = derives(&["shp"], &files);
    assert_eq!(class_lines(&outputs), [BASE_ROW]);
    assert_eq!(
        source_of(&outputs, "1000", "main_guns")[4],
        "fits.csv:1 fits.csv:10"
    );
    assert_eq!(
        source_of(&outputs, "1000", "gun_damage")[4],
        "fits.csv:1 fits.csv:10 weapon_facts.csv:1"
    );
}

#[test]
fn unknown_radar_is_a_problem_naming_what_was_found() {
    let mut files = base();
    remove_row(&mut files, "fits.csv", 3);
    let problems = fails(&["shp"], &files);
    assert_one(
        &problems,
        &[
            "shp: radar-unknown: radar:",
            "air_search_radar fit of class us-test-class: no rows",
            "surface_search_radar fit of class us-test-class: no rows",
        ],
    );
}

#[test]
fn a_count_zero_of_a_specific_set_does_not_say_there_was_no_radar() {
    let mut files = base();
    replace_row(
        &mut files,
        "fits.csv",
        3,
        class_fit(3, "surface_search_radar", "sensor", "radar-b", "0"),
    );
    let problems = fails(&["shp"], &files);
    assert_one(
        &problems,
        &[
            "shp: radar-unknown: radar:",
            "fits.csv:3 says radar-b x 0 (a specific set absent",
        ],
    );
}

#[test]
fn a_stand_in_item_with_count_zero_means_no_radar() {
    let mut files = base();
    replace_row(
        &mut files,
        "fits.csv",
        3,
        class_fit(3, "surface_search_radar", "sensor", "jp-radar-any", "0"),
    );
    let outputs = derives(&["shp"], &files);
    assert!(
        class_lines(&outputs)[0].ends_with(",400,0"),
        "{:?}",
        class_lines(&outputs)
    );
    assert_eq!(source_of(&outputs, "1000", "radar")[2], "0");
    assert_eq!(source_of(&outputs, "1000", "radar")[4], "fits.csv:3");
    assert_eq!(source_of(&outputs, "1000", "radar")[5], "");
}

#[test]
fn count_zero_in_both_radar_slots_means_no_radar() {
    let mut files = base();
    replace_row(
        &mut files,
        "fits.csv",
        3,
        class_fit(3, "surface_search_radar", "sensor", "radar-b", "0"),
    );
    add_row(
        &mut files,
        "fits.csv",
        class_fit(10, "air_search_radar", "sensor", "radar-b", "0"),
    );
    let outputs = derives(&["shp"], &files);
    assert!(class_lines(&outputs)[0].ends_with(",400,0"));
    assert_eq!(
        source_of(&outputs, "1000", "radar")[4],
        "fits.csv:3 fits.csv:10"
    );
}

#[test]
fn an_air_search_radar_alone_does_not_give_the_figure() {
    // Decision 0077, 2: radar-a's display has a PPI, and it does not matter.
    let mut files = base();
    replace_row(
        &mut files,
        "fits.csv",
        3,
        class_fit(3, "air_search_radar", "sensor", "radar-a", "1"),
    );
    let outputs = derives(&["shp"], &files);
    assert!(class_lines(&outputs)[0].ends_with(",400,0"));
    assert_eq!(source_of(&outputs, "1000", "radar")[5], "");
    assert!(comments(&outputs.class_csv)
        .contains("not counted, no row gives their display (decision 0077, 3): none"));
}

#[test]
fn an_unmapped_class_type_is_a_problem() {
    let problems = fails(&["boat"], &base());
    assert!(
        problems
            .iter()
            .any(|p| p.starts_with("boat: unmapped-type: kind: ") && p.contains("seaplane_carrier")),
        "{problems:#?}"
    );
}

#[test]
fn an_ambiguous_partial_date_on_a_preferred_row_is_a_problem() {
    let mut files = base();
    replace_row(
        &mut files,
        "ship_class_facts.csv",
        1,
        fact_row(
            1,
            "us-test-class",
            "max_speed_kn",
            "32.5",
            "",
            "1942-08",
            "medium",
            "preferred",
        ),
    );
    let problems = fails(&["shp"], &files);
    assert_one(
        &problems,
        &[
            "shp: ambiguous-date: max_speed_kn:",
            "ship_class_facts.csv:1 (preferred",
        ],
    );
}

#[test]
fn a_ship_without_a_class_is_a_problem() {
    let mut files = base();
    files
        .get_mut("ships.csv")
        .unwrap()
        .push_str("1003,tug,Tug,us,,\n");
    let problems = fails(&["tug"], &files);
    assert_one(&problems, &["tug: no-class: class:", "ships.csv:1003"]);
}

#[test]
fn a_toughness_that_is_not_above_zero_is_a_problem() {
    let mut files = base();
    replace_row(
        &mut files,
        "ship_class_facts.csv",
        5,
        fact(5, "us-test-class", "displacement_standard_lt", "0"),
    );
    let problems = fails(&["shp"], &files);
    assert_one(
        &problems,
        &[
            "shp: zero-toughness: toughness:",
            "= 0, which is not above zero",
        ],
    );
}

#[test]
fn a_toughness_below_one_is_kept_as_a_decimal() {
    // 24 / 25 = 0.96: the figure is no longer cut to a whole number.
    let mut files = base();
    replace_row(
        &mut files,
        "ship_class_facts.csv",
        5,
        fact(5, "us-test-class", "displacement_standard_lt", "24"),
    );
    let outputs = derives(&["shp"], &files);
    assert_eq!(
        class_lines(&outputs),
        ["1000,Test class,cruiser,15,32.5,1600,8000,0,8,3.5,150,19.666666,6,6,196,0.96,1"]
    );
    assert_eq!(source_of(&outputs, "1000", "toughness")[2], "0.96");
    assert_eq!(source_of(&outputs, "1000", "toughness")[5], "");
}

#[test]
fn decimal_damage_and_toughness_are_written_exactly_with_trailing_zeros_trimmed() {
    // Shell 118.5 kg / 6 = 19.75. Warhead 490.5 kg x 0.4 = 196.2.
    // Displacement 10,136 lt / 25 = 405.44.
    let mut files = base();
    replace_row(
        &mut files,
        "weapon_facts.csv",
        1,
        fact(1, "gun", "shell_weight_kg", "118.5"),
    );
    replace_row(
        &mut files,
        "weapon_facts.csv",
        3,
        fact(3, "tube", "warhead_kg", "490.5"),
    );
    replace_row(
        &mut files,
        "ship_class_facts.csv",
        5,
        fact(5, "us-test-class", "displacement_standard_lt", "10136"),
    );
    let outputs = derives(&["shp"], &files);
    assert_eq!(
        class_lines(&outputs),
        ["1000,Test class,cruiser,15,32.5,1600,8000,0,8,3.5,150,19.75,6,6,196.2,405.44,1"]
    );
    assert_eq!(source_of(&outputs, "1000", "gun_damage")[2], "19.75");
    assert_eq!(source_of(&outputs, "1000", "torpedo_damage")[2], "196.2");
    assert_eq!(source_of(&outputs, "1000", "toughness")[2], "405.44");
    // Nothing was truncated, so nothing is noted.
    assert_eq!(source_of(&outputs, "1000", "toughness")[5], "");
}

// Exceptions and assumptions.

fn unconfirmed_displacement(files: &mut Files) {
    replace_row(
        files,
        "ship_class_facts.csv",
        5,
        fact_row(
            5,
            "us-test-class",
            "displacement_standard_lt",
            "10000",
            "",
            "",
            "low",
            "unconfirmed",
        ),
    );
}

fn rules_with_exception(row: u32) -> String {
    format!(
        "{RULES}\n[[exception]]\nentity = \"us-test-class\"\nfact = \"displacement_standard_lt\"\n\
         row = {row}\nreason = \"Only one source; the designer accepts it\"\nagreed = \"2026-11-10\"\n"
    )
}

#[test]
fn an_exception_makes_an_unconfirmed_row_readable_and_is_recorded() {
    let mut files = base();
    unconfirmed_displacement(&mut files);
    let without = fails(&["shp"], &files);
    assert_one(
        &without,
        &[
            "shp: not-preferred: toughness:",
            "ship_class_facts.csv:5 (unconfirmed",
        ],
    );

    let outputs = derive_with_rules(&["shp"], &[], &rules_with_exception(5), &files)
        .unwrap_or_else(|p| panic!("{p:#?}"));
    assert_eq!(class_lines(&outputs), [BASE_ROW]);
    let header = comments(&outputs.class_csv);
    assert!(
        header.contains(
            "us-test-class displacement_standard_lt: ship_class_facts.csv row 5 (unconfirmed); \
             reason: Only one source; the designer accepts it; agreed 2026-11-10"
        ),
        "{header}"
    );
    assert_eq!(
        source_of(&outputs, "1000", "toughness")[5],
        "rests on an exception"
    );
    assert_eq!(
        source_of(&outputs, "1000", "toughness")[4],
        "ship_class_facts.csv:5"
    );
    assert_eq!(source_of(&outputs, "1000", "max_speed_kn")[5], "");
}

#[test]
fn an_exception_for_a_row_that_does_not_exist_is_a_problem() {
    let problems = derive_with_rules(&["shp"], &[], &rules_with_exception(99), &base())
        .expect_err("a problem");
    let problems: Vec<String> = problems.to_vec();
    assert_one(
        &problems,
        &["rules: exception: displacement_standard_lt:", "row 99"],
    );
}

#[test]
fn an_exception_for_a_preferred_row_is_unused_and_not_listed() {
    let outputs = derive_with_rules(&["shp"], &[], &rules_with_exception(5), &base())
        .unwrap_or_else(|p| panic!("{p:#?}"));
    assert!(comments(&outputs.class_csv).contains("Exceptions used (decision 0020, 3): none"));
    assert_eq!(source_of(&outputs, "1000", "toughness")[5], "");
}

#[test]
fn a_radar_assumption_is_recorded_in_the_header_and_the_sources() {
    let mut files = base();
    remove_row(&mut files, "fits.csv", 3);
    let outputs =
        derive_with_rules(&["shp"], &["shp"], RULES, &files).unwrap_or_else(|p| panic!("{p:#?}"));
    assert!(class_lines(&outputs)[0].ends_with(",400,0"));
    let header = comments(&outputs.class_csv);
    assert!(
        header.contains("shp: radar unknown in the facts, treated as not fitted"),
        "{header}"
    );
    assert_eq!(
        source_of(&outputs, "1000", "radar")[5],
        "radar assumed none for shp"
    );
}

#[test]
fn an_assumption_is_not_used_when_the_radar_is_known() {
    let outputs =
        derive_with_rules(&["shp"], &["shp"], RULES, &base()).unwrap_or_else(|p| panic!("{p:#?}"));
    assert_eq!(class_lines(&outputs), [BASE_ROW]);
    assert!(
        comments(&outputs.class_csv).contains("Radar assumptions used (decision 0019, 5): none")
    );
}

#[test]
fn list_problems_are_reported() {
    let text = "name = \"x\"\ndate = \"1942-08\"\nrules = \"rules.toml\"\n\
                output = \"../out.csv\"\nfirst_class_id = 1000\n\
                ships = [\"shp\", \"shp\"]\nradar_unknown_means_none = [\"zzz\"]\n\
                class_ids = { \"1000\" = [\"shp\"] }\n";
    let problems: Vec<String> = derive("list.toml", text, RULES, &base())
        .unwrap_err()
        .iter()
        .map(ToString::to_string)
        .collect();
    assert!(
        problems.iter().any(|p| p.starts_with("list: list: date:")),
        "{problems:#?}"
    );
    let text = text.replace("1942-08", "1942-08-08");
    let problems: Vec<String> = derive("list.toml", &text, RULES, &base())
        .unwrap_err()
        .iter()
        .map(ToString::to_string)
        .collect();
    assert_eq!(problems.len(), 2, "{problems:#?}");
    assert!(problems[0].starts_with("list: list: ships: ship `shp` is listed more than once"));
    assert!(problems[1].starts_with("list: list: radar_unknown_means_none: `zzz` is not in ships"));
}

#[test]
fn rules_problems_are_reported() {
    let rules = "constants_are_placeholders = true\n\
                 gun_shell_kg_per_damage = 6.0\n\
                 torpedo_damage_per_warhead_kg = \"0.4000001\"\n\
                 displacement_lt_per_toughness = 25\n\
                 [[exception]]\nentity = \"x\"\nfact = \"y\"\nrow = 1\nreason = \"\"\nagreed = \"2026\"\n";
    let problems: Vec<String> = derive("list.toml", &list(&["shp"], &[]), rules, &base())
        .unwrap_err()
        .iter()
        .map(ToString::to_string)
        .collect();
    assert_eq!(problems.len(), 4, "{problems:#?}");
    assert!(problems[0].starts_with("rules: rules: gun_shell_kg_per_damage: a TOML float"));
    assert!(problems[1].starts_with("rules: rules: torpedo_damage_per_warhead_kg: `0.4000001`"));
    assert!(problems[2].contains("`reason` is empty"));
    assert!(problems[3].contains("`agreed` is `2026`"));
}

#[test]
fn facts_that_fail_the_checker_are_reported_and_nothing_is_derived() {
    let mut files = base();
    files
        .get_mut("places.csv")
        .unwrap()
        .push_str("1000,x\n1000,y\n");
    let problems = fails(&["shp", "nosuch"], &files);
    assert!(!problems.is_empty());
    assert!(
        problems.iter().all(|p| p.starts_with("facts: facts: ")),
        "{problems:#?}"
    );
}

// Reading on a date.

#[test]
fn a_ship_fit_replaces_the_class_fit_for_that_slot_only() {
    each_ship_has_its_own_id();
    let mut files = base();
    add_row(
        &mut files,
        "fits.csv",
        ship_fit(10, "shp2", "main_battery", "weapon", "gun", "9"),
    );
    let outputs = derives(&["shp", "shp2"], &files);
    // shp2 has 9 guns; its other slots still come from the class.
    assert_eq!(
        class_lines(&outputs),
        [
            "1000,\"Test class, main_guns 8\",cruiser,15,32.5,1600,8000,0,8,3.5,150,19.666666,6,6,196,400,1",
            "1001,\"Test class, main_guns 9\",cruiser,15,32.5,1600,8000,0,9,3.5,150,19.666666,6,6,196,400,1",
        ]
    );
    assert_eq!(source_of(&outputs, "1001", "main_guns")[4], "fits.csv:10");
    assert_eq!(
        source_of(&outputs, "1001", "torpedo_tubes")[4],
        "fits.csv:2"
    );
}

#[test]
fn a_ship_fact_replaces_the_class_fact() {
    let mut files = base();
    add_row(
        &mut files,
        "ship_facts.csv",
        fact(1, "shp", "max_speed_kn", "34"),
    );
    let outputs = derives(&["shp"], &files);
    assert_eq!(source_of(&outputs, "1000", "max_speed_kn")[2], "34");
    assert_eq!(
        source_of(&outputs, "1000", "max_speed_kn")[4],
        "ship_facts.csv:1"
    );
    // A ship row that does not hold on the date leaves the class fact.
    let mut files = base();
    add_row(
        &mut files,
        "ship_facts.csv",
        fact_row(
            1,
            "shp",
            "max_speed_kn",
            "34",
            "",
            "1942-01-01",
            "medium",
            "preferred",
        ),
    );
    let outputs = derives(&["shp"], &files);
    assert_eq!(source_of(&outputs, "1000", "max_speed_kn")[2], "32.5");
}

#[test]
fn a_ship_fact_that_is_not_preferred_does_not_replace_the_class_fact_and_is_noted() {
    let mut files = base();
    add_row(
        &mut files,
        "ship_facts.csv",
        fact_row(1, "shp", "max_speed_kn", "34", "", "", "low", "unconfirmed"),
    );
    let outputs = derives(&["shp"], &files);
    let speed = source_of(&outputs, "1000", "max_speed_kn");
    assert_eq!(speed[2], "32.5");
    assert_eq!(speed[4], "ship_class_facts.csv:1");
    assert_eq!(
        speed[5],
        "ship rows holding on the date but not read: ship_facts.csv:1 (unconfirmed)"
    );
    // Only that figure carries the note.
    assert_eq!(source_of(&outputs, "1000", "endurance_nm")[5], "");
}

#[test]
fn a_ship_fact_named_by_an_exception_does_replace_the_class_fact() {
    let mut files = base();
    add_row(
        &mut files,
        "ship_facts.csv",
        fact_row(1, "shp", "max_speed_kn", "34", "", "", "low", "unconfirmed"),
    );
    let rules = format!(
        "{RULES}\n[[exception]]\nentity = \"shp\"\nfact = \"max_speed_kn\"\n\
         row = 1\nreason = \"Only one source\"\nagreed = \"2026-11-10\"\n"
    );
    let outputs =
        derive_with_rules(&["shp"], &[], &rules, &files).unwrap_or_else(|p| panic!("{p:#?}"));
    let speed = source_of(&outputs, "1000", "max_speed_kn");
    assert_eq!(speed[2], "34");
    assert_eq!(speed[4], "ship_facts.csv:1");
    assert_eq!(speed[5], "rests on an exception");
}

#[test]
fn a_ship_fit_that_is_not_preferred_does_not_replace_the_class_fit_and_is_noted() {
    let mut files = base();
    add_row(
        &mut files,
        "fits.csv",
        fit_row(
            10,
            "ship",
            "shp2",
            "main_battery",
            "weapon",
            "gun",
            "9",
            ("", ""),
            "a",
            "unconfirmed",
        )
        // Unconfirmed means weakly supported.
        .replace(",medium,", ",low,"),
    );
    let outputs = derives(&["shp", "shp2"], &files);
    // Both ships read the class's 8 guns, so they share one row.
    assert_eq!(class_lines(&outputs), [BASE_ROW]);
    let note = "ship rows holding on the date but not read: fits.csv:10 (unconfirmed)";
    assert_eq!(source_of(&outputs, "1000", "main_guns")[4], "fits.csv:1");
    assert_eq!(source_of(&outputs, "1000", "main_guns")[5], note);
    // The fit says which weapon, so the weapon's figures carry the doubt.
    assert_eq!(source_of(&outputs, "1000", "gun_damage")[5], note);
    assert_eq!(source_of(&outputs, "1000", "gun_rounds_per_min")[5], note);
    assert_eq!(source_of(&outputs, "1000", "torpedo_tubes")[5], "");
}

#[test]
fn a_ship_row_that_is_not_readable_and_not_on_the_date_is_not_noted() {
    let mut files = base();
    add_row(
        &mut files,
        "ship_facts.csv",
        fact_row(
            1,
            "shp",
            "max_speed_kn",
            "34",
            "",
            "1942-01-01",
            "low",
            "unconfirmed",
        ),
    );
    let outputs = derives(&["shp"], &files);
    assert_eq!(source_of(&outputs, "1000", "max_speed_kn")[5], "");
}

#[test]
fn a_ship_row_that_may_hold_and_is_not_readable_is_noted_as_such() {
    let mut files = base();
    add_row(
        &mut files,
        "ship_facts.csv",
        fact_row(
            1,
            "shp",
            "max_speed_kn",
            "34",
            "1942-08",
            "",
            "low",
            "unconfirmed",
        ),
    );
    let outputs = derives(&["shp"], &files);
    assert_eq!(
        source_of(&outputs, "1000", "max_speed_kn")[5],
        "ship rows holding on the date but not read: ship_facts.csv:1 (unconfirmed, may hold)"
    );
}

#[test]
fn unreadable_ship_rows_are_named_when_the_class_rows_fail_too() {
    let mut files = base();
    remove_row(&mut files, "ship_class_facts.csv", 1);
    add_row(
        &mut files,
        "ship_facts.csv",
        fact_row(1, "shp", "max_speed_kn", "34", "", "", "low", "unconfirmed"),
    );
    let problems = fails(&["shp"], &files);
    assert_one(
        &problems,
        &[
            "shp: missing: max_speed_kn:",
            "max_speed_kn of class us-test-class: no rows in the facts",
            "ship rows not read: ship_facts.csv:1 (unconfirmed)",
        ],
    );
}

#[test]
fn a_ship_row_that_cannot_be_placed_in_time_is_an_ambiguous_date() {
    let mut files = base();
    add_row(
        &mut files,
        "ship_facts.csv",
        fact_row(
            1,
            "shp",
            "max_speed_kn",
            "34",
            "1942-08",
            "",
            "medium",
            "preferred",
        ),
    );
    let problems = fails(&["shp"], &files);
    assert_one(
        &problems,
        &["shp: ambiguous-date: max_speed_kn:", "ship_facts.csv:1"],
    );
}

fn with_class_speed_validity(from: &str, to: &str) -> Files {
    let mut files = base();
    replace_row(
        &mut files,
        "ship_class_facts.csv",
        1,
        fact_row(
            1,
            "us-test-class",
            "max_speed_kn",
            "32.5",
            from,
            to,
            "medium",
            "preferred",
        ),
    );
    files
}

#[test]
fn a_row_ending_before_the_date_is_not_read() {
    let problems = fails(&["shp"], &with_class_speed_validity("", "1942-08-07"));
    assert_one(&problems, &["shp: not-on-date: max_speed_kn:"]);
}

#[test]
fn valid_to_is_exclusive_so_a_row_ending_on_the_date_is_not_read() {
    let problems = fails(&["shp"], &with_class_speed_validity("", "1942-08-08"));
    assert_one(&problems, &["shp: not-on-date: max_speed_kn:"]);
    // The day after, it is read.
    derives(&["shp"], &with_class_speed_validity("", "1942-08-09"));
}

#[test]
fn valid_from_is_inclusive_so_a_row_starting_on_the_date_is_read() {
    derives(&["shp"], &with_class_speed_validity("1942-08-08", ""));
    let problems = fails(&["shp"], &with_class_speed_validity("1942-08-09", ""));
    assert_one(&problems, &["shp: not-on-date: max_speed_kn:"]);
}

#[test]
fn the_single_date_form_is_read_on_that_date_only() {
    derives(
        &["shp"],
        &with_class_speed_validity("1942-08-08", "1942-08-08"),
    );
    let problems = fails(
        &["shp"],
        &with_class_speed_validity("1942-08-09", "1942-08-09"),
    );
    assert_one(&problems, &["shp: not-on-date: max_speed_kn:"]);
    // A partial single date holding on the date cannot be told.
    let problems = fails(&["shp"], &with_class_speed_validity("1942-08", "1942-08"));
    assert_one(&problems, &["shp: ambiguous-date: max_speed_kn:"]);
}

// Torpedoes, grouping, all problems.

#[test]
fn a_count_zero_torpedo_row_gives_no_tubes_and_no_damage() {
    let mut files = base();
    add_row(
        &mut files,
        "fits.csv",
        ship_fit(10, "shp2", "torpedo_tubes", "weapon", "tube", "0"),
    );
    // No warhead is needed when there are no tubes: remove it.
    remove_row(&mut files, "weapon_facts.csv", 3);
    let outputs = derives(&["shp2"], &files);
    let row = &class_lines(&outputs)[0];
    assert_eq!(
        row,
        "1000,Test class,cruiser,15,32.5,1600,8000,0,8,3.5,150,19.666666,0,0,0,400,1"
    );
    assert_eq!(
        source_of(&outputs, "1000", "torpedo_tubes")[4],
        "fits.csv:10"
    );
    assert_eq!(source_of(&outputs, "1000", "torpedo_damage")[2], "0");
    assert_eq!(
        source_of(&outputs, "1000", "torpedo_damage")[4],
        "fits.csv:10"
    );
}

#[test]
fn two_ships_of_one_class_with_different_radar_get_two_named_rows() {
    each_ship_has_its_own_id();
    let mut files = base();
    add_row(
        &mut files,
        "fits.csv",
        ship_fit(
            10,
            "shp2",
            "surface_search_radar",
            "sensor",
            "jp-radar-any",
            "0",
        ),
    );
    let outputs = derives(&["shp", "shp2"], &files);
    // The ids are the list's pins: shp 1000, shp2 1001.
    assert_eq!(
        class_lines(&outputs),
        [
            "1000,\"Test class, radar\",cruiser,15,32.5,1600,8000,0,8,3.5,150,19.666666,6,6,196,400,1",
            "1001,\"Test class, no radar\",cruiser,15,32.5,1600,8000,0,8,3.5,150,19.666666,6,6,196,400,0",
        ]
    );
    assert_eq!(
        records(&outputs.ships_csv),
        [
            ["shp", "1000", "Test class, radar"],
            ["shp2", "1001", "Test class, no radar"],
        ]
    );
}

#[test]
fn ships_with_equal_figures_share_a_row_even_when_one_rests_on_an_assumption() {
    let mut files = base();
    add_row(
        &mut files,
        "fits.csv",
        ship_fit(
            10,
            "shp2",
            "surface_search_radar",
            "sensor",
            "jp-radar-any",
            "0",
        ),
    );
    add_row(
        &mut files,
        "fits.csv",
        ship_fit(
            11,
            "shp",
            "surface_search_radar",
            "sensor",
            "jp-radar-any",
            "0",
        ),
    );
    remove_row(&mut files, "fits.csv", 10);
    // shp: known no radar. shp2: class radar-a (radar). Remove it so shp2
    // is unknown, and let the list assume none for shp2.
    remove_row(&mut files, "fits.csv", 3);
    let outputs = derive_with_rules(&["shp", "shp2"], &["shp2"], RULES, &files)
        .unwrap_or_else(|p| panic!("{p:#?}"));
    assert_eq!(class_lines(&outputs).len(), 1);
    assert_eq!(
        records(&outputs.ships_csv),
        [
            ["shp", "1000", "Test class"],
            ["shp2", "1000", "Test class"]
        ]
    );
    assert_eq!(
        source_of(&outputs, "1000", "radar")[5],
        "radar assumed none for shp2"
    );
    assert!(comments(&outputs.class_csv).contains("shp2: radar unknown in the facts"));
}

#[test]
fn several_problems_across_several_ships_are_all_reported() {
    let mut files = base();
    remove_row(&mut files, "fits.csv", 3);
    remove_row(&mut files, "ship_class_facts.csv", 3);
    let problems = fails(&["boat", "nosuch", "shp"], &files);
    let subjects: Vec<&str> = problems
        .iter()
        .map(|p| p.split(':').next().unwrap())
        .collect();
    // In list order: boat first, nosuch once, shp last.
    let first_nosuch = subjects.iter().position(|s| *s == "nosuch").unwrap();
    let first_shp = subjects.iter().position(|s| *s == "shp").unwrap();
    assert!(subjects[..first_nosuch].iter().all(|s| *s == "boat"));
    assert_eq!(subjects.iter().filter(|s| **s == "nosuch").count(), 1);
    assert!(first_nosuch < first_shp);
    assert!(subjects[first_shp..].iter().all(|s| *s == "shp"));
    // shp: missing endurance and radar unknown.
    assert!(problems
        .iter()
        .any(|p| p.starts_with("shp: missing: endurance_nm:")));
    assert!(problems
        .iter()
        .any(|p| p.starts_with("shp: radar-unknown: radar:")));
    // boat: an unmapped type and its missing facts, all of them.
    assert!(problems
        .iter()
        .any(|p| p.starts_with("boat: unmapped-type: kind:")));
    assert!(problems
        .iter()
        .any(|p| p.starts_with("boat: missing: cruise_speed_kn:")));
    assert!(problems
        .iter()
        .any(|p| p.starts_with("boat: missing: toughness:")));
    assert!(problems
        .iter()
        .any(|p| p.starts_with("boat: missing: main_guns:")));
    // No rate of fire or gun damage problem on top of the missing battery.
    assert!(!problems
        .iter()
        .any(|p| p.starts_with("boat: missing: gun_rounds_per_min:")));
}

#[test]
fn a_figure_needing_an_earlier_one_that_failed_adds_no_problem() {
    let mut files = base();
    remove_row(&mut files, "fits.csv", 1);
    let problems = fails(&["shp"], &files);
    assert_one(
        &problems,
        &[
            "shp: missing: main_guns:",
            "main_battery fit of class us-test-class",
        ],
    );
}

// Files: nothing written with a problem, nothing written by --check.

fn scratch(name: &str) -> PathBuf {
    let dir = Path::new(env!("CARGO_TARGET_TMPDIR")).join(format!("oob_derive_{name}"));
    let _ = std::fs::remove_dir_all(&dir);
    for sub in ["derivation", "oob", "reference"] {
        std::fs::create_dir_all(dir.join(sub)).unwrap();
    }
    dir
}

fn install(dir: &Path, ships: &[&str], assumed: &[&str], files: &Files) {
    std::fs::write(dir.join("derivation/list.toml"), list(ships, assumed)).unwrap();
    std::fs::write(dir.join("derivation/rules.toml"), RULES).unwrap();
    for (name, text) in files {
        std::fs::write(dir.join("oob").join(name), text).unwrap();
    }
}

fn reference_files(dir: &Path) -> Vec<String> {
    let mut names: Vec<String> = std::fs::read_dir(dir.join("reference"))
        .unwrap()
        .map(|e| e.unwrap().file_name().to_string_lossy().into_owned())
        .collect();
    names.sort();
    names
}

fn go(dir: &Path, check_only: bool) -> Outcome {
    run(
        &dir.join("derivation/list.toml"),
        &dir.join("oob"),
        check_only,
    )
    .expect("run")
}

#[test]
fn with_a_problem_nothing_is_written() {
    let dir = scratch("problem");
    let mut files = base();
    remove_row(&mut files, "fits.csv", 3);
    install(&dir, &["shp"], &[], &files);
    match go(&dir, false) {
        Outcome::Problems(problems) => assert_eq!(problems.len(), 1),
        other => panic!("{other:?}"),
    }
    assert!(reference_files(&dir).is_empty());
}

#[test]
fn check_never_writes_even_when_clean() {
    let dir = scratch("check");
    install(&dir, &["shp"], &[], &base());
    match go(&dir, true) {
        Outcome::Clean { files, written, .. } => {
            assert!(!written);
            let names: Vec<_> = files
                .iter()
                .map(|f| f.file_name().unwrap().to_string_lossy().into_owned())
                .collect();
            assert_eq!(
                names,
                ["test_out.csv", "test_out.sources.csv", "test_out.ships.csv"]
            );
        }
        other => panic!("{other:?}"),
    }
    assert!(reference_files(&dir).is_empty());
}

#[test]
fn a_clean_run_writes_the_three_files_and_a_second_run_gives_the_same_bytes() {
    let first = scratch("first");
    let second = scratch("second");
    for dir in [&first, &second] {
        install(dir, &["shp", "shp2"], &[], &base());
        match go(dir, false) {
            Outcome::Clean { written, files, .. } => {
                assert!(written);
                assert_eq!(files.len(), 3);
            }
            other => panic!("{other:?}"),
        }
    }
    // Run the first again over its own output.
    assert!(matches!(go(&first, false), Outcome::Clean { .. }));
    let names = [
        "reference/test_out.csv",
        "reference/test_out.sources.csv",
        "reference/test_out.ships.csv",
    ];
    for name in names {
        let a = std::fs::read(first.join(name)).unwrap();
        let b = std::fs::read(second.join(name)).unwrap();
        assert_eq!(a, b, "{name}");
        let text = String::from_utf8(a).unwrap();
        assert!(!text.contains(env!("CARGO_TARGET_TMPDIR")), "{name}");
        assert!(!text.contains("/Users"), "{name}");
    }
    assert_eq!(
        reference_files(&first),
        ["test_out.csv", "test_out.ships.csv", "test_out.sources.csv"]
    );
}

#[test]
fn the_pure_function_is_deterministic() {
    let a = derives(&["shp", "shp2"], &base());
    let b = derives(&["shp", "shp2"], &base());
    assert_eq!(a, b);
}

#[test]
fn the_command_exits_2_on_a_usage_error_and_1_on_problems() {
    let exe = env!("CARGO_BIN_EXE_oob-derive");
    let status = std::process::Command::new(exe).status().unwrap();
    assert_eq!(status.code(), Some(2));
    let status = std::process::Command::new(exe)
        .args(["list.toml", "--bogus"])
        .status()
        .unwrap();
    assert_eq!(status.code(), Some(2));

    let dir = scratch("exit");
    let mut files = base();
    remove_row(&mut files, "fits.csv", 3);
    install(&dir, &["shp"], &[], &files);
    let output = std::process::Command::new(exe)
        .arg(dir.join("derivation/list.toml"))
        .arg("--facts")
        .arg(dir.join("oob"))
        .output()
        .unwrap();
    assert_eq!(output.status.code(), Some(1));
    let stdout = String::from_utf8(output.stdout).unwrap();
    assert!(stdout.contains("shp: radar-unknown: radar:"), "{stdout}");
    assert!(stdout.trim_end().ends_with(": 1 problem"), "{stdout}");
    assert!(reference_files(&dir).is_empty());

    install(&dir, &["shp"], &[], &base());
    let output = std::process::Command::new(exe)
        .arg(dir.join("derivation/list.toml"))
        .arg("--facts")
        .arg(dir.join("oob"))
        .arg("--check")
        .output()
        .unwrap();
    assert_eq!(output.status.code(), Some(0));
    assert!(String::from_utf8(output.stdout)
        .unwrap()
        .contains("would write:"));
    assert!(reference_files(&dir).is_empty());
}

// The generated file loads and runs.

#[test]
fn the_generated_classes_load_and_a_tiny_scenario_runs() {
    use sim_core::fixed::Fixed;
    use sim_core::ids::{ShipClassId, ShipId};

    let dir = scratch("scenario");
    install(&dir, &["shp", "shp2"], &[], &base());
    assert!(matches!(
        go(&dir, false),
        Outcome::Clean { written: true, .. }
    ));

    let classes = sim_data::load_ship_classes(&dir.join("reference/test_out.csv")).expect("loads");
    let class = &classes[&ShipClassId::new(1000)];
    assert_eq!(class.name, "Test class");
    assert_eq!(class.main_guns, 8);
    assert_eq!(class.gun_rounds_per_min, "3.5".parse::<Fixed>().unwrap());
    assert_eq!(class.gun_rounds_per_gun, 150);
    assert_eq!(class.gun_damage, "19.666666".parse::<Fixed>().unwrap());
    assert_eq!(class.torpedo_tubes, 6);
    assert_eq!(class.torpedo_damage, Fixed::from_int(196));
    assert_eq!(class.toughness, Fixed::from_int(400));
    assert!(class.radar);

    // The 01 transit scenario, with the derived class: Noumea to Espiritu
    // Santo, 11 hexes charged the straight-line miles, 394 nm (decision
    // 0058). At the class's 15 kn cruise speed a 24-hour day covers 360 nm
    // and the remaining 34 nm are finished on day 2. Fuel burned per nm is
    // 1600 t / 8000 nm = 0.2 t, so 394 x 0.2 = 78.8 t, leaving 1521.2 t.
    let repo = Path::new(env!("CARGO_MANIFEST_DIR")).join("../..");
    let data = |p: &str| repo.join("data").join(p).display().to_string();
    let scenario = format!(
        "name = \"Derived classes, transit\"\nplaceholder = true\nseed = 1\ndays = 2\n\
         map = \"{}\"\nship_classes = \"{}\"\nport_sizes = \"{}\"\naircraft_types = \"{}\"\n\
         search = \"{}\"\nsurface_combat = \"{}\"\n\
         [[base]]\nid = 1\nname = \"Noumea\"\nside = \"allied\"\nq = 0\nr = 0\n\
         [[base]]\nid = 2\nname = \"Espiritu Santo\"\nside = \"allied\"\nq = 8\nr = 3\n\
         [[task_force]]\nid = 1\nname = \"Test force\"\nside = \"allied\"\nat_base = 1\nmission = \"transport\"\n\
         [[ship]]\nid = 1\nname = \"Test ship\"\nclass = 1000\nside = \"allied\"\nfuel_t = 1600\ntask_force = 1\n\
         [[order]]\nday = 1\nside = \"allied\"\ntask_force = 1\nkind = \"set_route\"\nwaypoints = [[8, 3]]\n\
         [[order]]\nday = 1\nside = \"allied\"\ntask_force = 1\nkind = \"set_speed\"\nspeed = \"cruise\"\n",
        data("map/placeholder_transit.toml"),
        dir.join("reference/test_out.csv").display(),
        data("reference/step1/port_sizes.csv"),
        data("reference/step1/aircraft_types.csv"),
        data("reference/step1/search.toml"),
        data("reference/step1/surface_combat.toml"),
    );
    let path = dir.join("derivation/scenario.toml");
    std::fs::write(&path, scenario).unwrap();
    let mut loaded = sim_data::Scenario::load(&path).expect("the scenario loads");
    let days = loaded.run_to_end().expect("it runs");
    assert_eq!(days.len(), 2);
    let truth = loaded.world.umpire();
    assert_eq!(
        truth.ships[&ShipId::new(1)].fuel_t,
        "1521.2".parse::<Fixed>().unwrap()
    );
}

// Designed rate of fire by exception, and ammunition not limiting.

fn rules_with_designed_rate(row: u32) -> String {
    format!(
        "{RULES}\n[[exception]]\nentity = \"gun\"\nfact = \"rate_of_fire_rpm\"\n\
         row = {row}\nreason = \"A designed rate, agreed\"\nagreed = \"2026-11-10\"\n"
    )
}

fn list_with_ammunition(ships: &[&str], ammunition: &[&str]) -> String {
    let quoted = |names: &[&str]| {
        names
            .iter()
            .map(|n| format!("\"{n}\""))
            .collect::<Vec<_>>()
            .join(", ")
    };
    format!(
        "{}main_gun_ammunition_not_limiting = [{}]\n",
        list(ships, &[]),
        quoted(ammunition)
    )
}

fn derive_ammunition(
    ships: &[&str],
    ammunition: &[&str],
    files: &Files,
) -> Result<Outputs, Vec<String>> {
    derive(
        "list.toml",
        &list_with_ammunition(ships, ammunition),
        RULES,
        files,
    )
    .map_err(|problems| problems.iter().map(ToString::to_string).collect())
}

#[test]
fn a_designed_rate_is_read_only_by_exception_when_there_is_no_practical_rate() {
    let mut files = base();
    remove_row(&mut files, "weapon_facts.csv", 2);
    // Without the exception: the old error, unchanged.
    assert_one(
        &fails(&["shp"], &files),
        &["rate_of_fire_practical_rpm of weapon gun: no rows in the facts"],
    );
    let outputs = derive_with_rules(&["shp"], &[], &rules_with_designed_rate(6), &files)
        .unwrap_or_else(|p| panic!("{p:#?}"));
    // The designed rate is 5, not the practical 3.5.
    assert_eq!(
        class_lines(&outputs),
        ["1000,Test class,cruiser,15,32.5,1600,8000,0,8,5,150,19.666666,6,6,196,400,1"]
    );
    let source = source_of(&outputs, "1000", "gun_rounds_per_min");
    assert!(
        source[5].contains("designed rate, read by exception"),
        "{source:?}"
    );
    assert!(source[4].contains("weapon_facts.csv:6"), "{source:?}");
    // It is listed among the exceptions used even though the row is preferred.
    let header = comments(&outputs.class_csv);
    assert!(
        header.contains("gun rate_of_fire_rpm: weapon_facts.csv row 6 (preferred); reason: A designed rate, agreed; agreed 2026-11-10"),
        "{header}"
    );
}

#[test]
fn a_designed_rate_by_exception_replaces_a_practical_rate_that_is_not_preferred() {
    let mut files = base();
    replace_row(
        &mut files,
        "weapon_facts.csv",
        2,
        fact_row(
            2,
            "gun",
            "rate_of_fire_practical_rpm",
            "3.5",
            "",
            "",
            "low",
            "unconfirmed",
        ),
    );
    let outputs = derive_with_rules(&["shp"], &[], &rules_with_designed_rate(6), &files)
        .unwrap_or_else(|p| panic!("{p:#?}"));
    assert!(class_lines(&outputs)[0].contains(",8,5,150,"));
}

#[test]
fn without_the_exception_a_designed_rate_is_still_not_read() {
    let mut files = base();
    remove_row(&mut files, "weapon_facts.csv", 2);
    // An exception for another weapon, or another fact, does not help.
    let rules = format!(
        "{RULES}\n[[exception]]\nentity = \"big-gun\"\nfact = \"rate_of_fire_rpm\"\nrow = 6\n\
         reason = \"x\"\nagreed = \"2026-11-10\"\n"
    );
    let problems = derive_with_rules(&["shp"], &[], &rules, &files).expect_err("problems");
    let problems: Vec<String> = problems.iter().map(ToString::to_string).collect();
    assert!(
        problems
            .iter()
            .any(|p| p.contains("a theoretical or maximum rate, which the tool does not read")),
        "{problems:#?}"
    );
}

#[test]
fn a_designed_rate_exception_naming_a_missing_row_is_a_problem() {
    let mut files = base();
    remove_row(&mut files, "weapon_facts.csv", 2);
    let problems =
        derive_with_rules(&["shp"], &[], &rules_with_designed_rate(99), &files).expect_err("p");
    let problems: Vec<String> = problems.iter().map(ToString::to_string).collect();
    assert!(
        problems
            .iter()
            .any(|p| p.contains("rules: exception: rate_of_fire_rpm:") && p.contains("row 99")),
        "{problems:#?}"
    );
}

#[test]
fn an_exception_naming_a_designed_rate_row_for_another_weapon_is_a_problem() {
    // Row 6 is the gun's; naming it for the big gun names no row of it.
    let rules = format!(
        "{RULES}\n[[exception]]\nentity = \"big-gun\"\nfact = \"rate_of_fire_rpm\"\nrow = 6\n\
         reason = \"x\"\nagreed = \"2026-11-10\"\n"
    );
    let problems = derive_with_rules(&["shp"], &[], &rules, &base()).expect_err("a problem");
    assert_eq!(problems.len(), 1, "{problems:#?}");
    assert!(problems[0].to_string().contains("row 6"));
}

#[test]
fn ammunition_not_limiting_is_assumed_only_when_no_row_exists() {
    let mut files = base();
    remove_row(&mut files, "ship_class_facts.csv", 6);
    // Not on the list: the usual missing problem.
    assert_one(
        &fails(&["shp"], &files),
        &["shp: missing: gun_rounds_per_gun:"],
    );
    let outputs =
        derive_ammunition(&["shp"], &["shp"], &files).unwrap_or_else(|p| panic!("{p:#?}"));
    assert_eq!(
        class_lines(&outputs),
        ["1000,Test class,cruiser,15,32.5,1600,8000,0,8,3.5,9999,19.666666,6,6,196,400,1"]
    );
    let source = source_of(&outputs, "1000", "gun_rounds_per_gun");
    assert_eq!(source[4], "");
    assert_eq!(
        source[5],
        "assumption, not a fact: main-gun ammunition is treated as not limiting (decision 0023); 9999 is a marker, not an outfit"
    );
    let header = comments(&outputs.class_csv);
    assert!(
        header.contains("shp: no main_rounds_per_gun row in the facts, main-gun ammunition treated as not limiting"),
        "{header}"
    );
}

#[test]
fn the_ammunition_assumption_has_no_effect_when_a_row_is_readable() {
    let outputs =
        derive_ammunition(&["shp"], &["shp"], &base()).unwrap_or_else(|p| panic!("{p:#?}"));
    assert_eq!(class_lines(&outputs), [BASE_ROW]);
    assert!(
        comments(&outputs.class_csv).contains("Ammunition assumptions used (decision 0023): none")
    );
    assert_eq!(source_of(&outputs, "1000", "gun_rounds_per_gun")[5], "");
}

#[test]
fn a_disputed_ammunition_row_is_still_a_problem_for_a_ship_on_the_list() {
    let mut files = base();
    replace_row(
        &mut files,
        "ship_class_facts.csv",
        6,
        fact_row(
            6,
            "us-test-class",
            "main_rounds_per_gun",
            "150",
            "",
            "",
            "low",
            "disputed",
        ),
    );
    let problems = derive_ammunition(&["shp"], &["shp"], &files).expect_err("a problem");
    assert_one(
        &problems,
        &[
            "shp: not-preferred: gun_rounds_per_gun:",
            "ship_class_facts.csv:6 (disputed",
        ],
    );
}

#[test]
fn an_assumed_ship_gets_its_own_class_row_beside_one_that_reads_the_fact() {
    each_ship_has_its_own_id();
    let mut files = base();
    add_row(
        &mut files,
        "attributes.csv",
        "main_rounds_per_gun,ship,integer,one".to_string(),
    );
    // Move the class's rounds row to a ship row of shp alone, so shp2 has none.
    remove_row(&mut files, "ship_class_facts.csv", 6);
    add_row(
        &mut files,
        "ship_facts.csv",
        fact(2, "shp", "main_rounds_per_gun", "150"),
    );
    let outputs =
        derive_ammunition(&["shp", "shp2"], &["shp2"], &files).unwrap_or_else(|p| panic!("{p:#?}"));
    let lines = class_lines(&outputs);
    assert_eq!(lines.len(), 2, "{lines:#?}");
    assert!(lines.iter().any(|l| l.contains(",150,")));
    assert!(lines.iter().any(|l| l.contains(",9999,")));
}

#[test]
fn an_ammunition_name_that_is_not_in_ships_is_rejected() {
    let problems = derive_ammunition(&["shp"], &["nosuch"], &base()).expect_err("a list problem");
    assert_one(
        &problems,
        &[
            "list: list: main_gun_ammunition_not_limiting:",
            "`nosuch` is not in ships",
        ],
    );
}

// Decision 0029: carrier, anti-aircraft and aircraft figures.
//
// # The air figures of the base ship, worked by hand
//
// `air_base()` adds to the base data set: heavy anti-aircraft `aa-h` x 8;
// light `aa-l` x 8 and `aa-l2` x 10; weights 1 and 0.25.
//
// anti_aircraft = 8 x 1 + (8 + 10) x 0.25 = 8 + 4.5 = 12.5, rounded down: 12.
// aircraft_capacity: no row on a cruiser: 0.
// So the class row is the base row with `,0,12` added.
//
// # The aircraft, worked by hand
//
// Rules: gun 6 kg per damage, torpedo 0.4 per kg, fraction 0.333333, sweep 20.
//
// | Type | Radius | Attack | Protection |
// | --- | --- | --- | --- |
// | fighter-a | combat radius 300 | none, 0 | armour 1, tanks 0 |
// | dive-a | no radius; range 528 x 0.333333 = 175.999824, down: 175 | bomb-a 250 kg / 6 = 41.666666 | 1, 1 |
// | torp-a-plane | no radius; range 759 x 0.333333 = 252.999747, down: 252 | torp-a 200 kg x 0.4 = 80 | 0, 0 |

const AIR_RULES_EXTRA: &str = "anti_aircraft_heavy_weight = \"1\"\n\
    anti_aircraft_light_weight = \"0.25\"\n\
    strike_radius_fraction_of_range = \"0.333333\"\n\
    search_sweep_width_nm = 20\n";

fn air_rules(exceptions: &str) -> String {
    format!("{RULES}{AIR_RULES_EXTRA}{exceptions}")
}

fn exception_text(entity: &str, fact: &str, row: u32) -> String {
    format!(
        "\n[[exception]]\nentity = \"{entity}\"\nfact = \"{fact}\"\nrow = {row}\n\
         reason = \"The architect judged it\"\nagreed = \"2026-11-11\"\n"
    )
}

fn append_lines(files: &mut Files, file: &str, text: &str) {
    files.get_mut(file).expect("a file").push_str(text);
}

/// A fit row whose standing is not preferred, with the low confidence the
/// checker wants for it.
fn weak_fit(line: String) -> String {
    line.replace(",medium,stated,", ",low,stated,")
}

fn air_base() -> Files {
    let mut files = base();
    append_lines(
        &mut files,
        "ship_classes.csv",
        "1002,us-carrier-class,Carrier class,us,carrier\n",
    );
    append_lines(
        &mut files,
        "ships.csv",
        "1003,cvx,Cvx,us,us-carrier-class,\n",
    );
    files.insert(
        "aircraft_types.csv".to_string(),
        "id,key,name,nation,designation,role\n\
         1000,fighter-a,Fighter A,us,F-A,fighter\n\
         1001,dive-a,Dive A,us,D-A,dive_bomber\n\
         1002,torp-a-plane,Torpedo A,us,T-A,torpedo_bomber\n\
         1003,boat-a,Boat A,us,B-A,patrol_flying_boat\n\
         1004,odd-a,Odd A,us,O-A,floatplane_fighter\n\
         1005,heavy-a,Heavy A,us,H-A,heavy_bomber\n\
         1006,land-a,Land A,jp,L-A,land_attack_bomber\n\
         1007,amph-a,Amph A,us,M-A,patrol_amphibian\n"
            .to_string(),
    );
    append_lines(
        &mut files,
        "attributes.csv",
        "aircraft_capacity,ship_class,integer,one\n\
         aircraft_capacity,ship,integer,one\n\
         combat_radius_nm,aircraft_type,integer,many\n\
         range_normal_nm,aircraft_type,integer,one\n\
         pilot_armour,aircraft_type,text,one\n\
         self_sealing_tanks,aircraft_type,text,one\n\
         weight_kg,weapon,decimal,one\n",
    );
    files.insert(
        "weapons.csv".to_string(),
        "id,key,kind\n1000,gun,aa_gun\n1001,tube,torpedo\n1002,big-gun,gun\n\
         1003,bomb-a,bomb\n1004,torp-a,torpedo\n1005,aa-h,aa_gun\n1006,aa-l,aa_gun\n\
         1007,aa-l2,aa_gun\n1008,mg-a,machine_gun\n1009,odd-w,gun\n"
            .to_string(),
    );
    append_lines(
        &mut files,
        "weapon_facts.csv",
        &format!(
            "{}\n{}\n",
            fact(7, "bomb-a", "weight_kg", "250"),
            fact(8, "torp-a", "warhead_kg", "200")
        ),
    );
    append_lines(
        &mut files,
        "fits.csv",
        &format!(
            "{}\n{}\n{}\n",
            class_fit(4, "heavy_aa", "weapon", "aa-h", "8"),
            class_fit(5, "light_aa", "weapon", "aa-l", "8"),
            class_fit(6, "light_aa", "weapon", "aa-l2", "10"),
        ),
    );
    // Aircraft facts.
    let mut n = 0;
    let mut add = |files: &mut Files, entity: &str, attribute: &str, value: &str| {
        n += 1;
        append_lines(
            files,
            "aircraft_type_facts.csv",
            &format!("{}\n", fact(n, entity, attribute, value)),
        );
    };
    add(&mut files, "fighter-a", "combat_radius_nm", "300");
    add(&mut files, "fighter-a", "pilot_armour", "yes");
    add(&mut files, "fighter-a", "self_sealing_tanks", "no");
    add(&mut files, "dive-a", "range_normal_nm", "528");
    add(&mut files, "dive-a", "pilot_armour", "yes");
    add(&mut files, "dive-a", "self_sealing_tanks", "yes");
    add(&mut files, "torp-a-plane", "range_normal_nm", "759");
    add(&mut files, "torp-a-plane", "pilot_armour", "no");
    add(&mut files, "torp-a-plane", "self_sealing_tanks", "no");
    for plane in ["boat-a", "heavy-a", "land-a", "amph-a"] {
        add(&mut files, plane, "range_normal_nm", "600");
        add(&mut files, plane, "pilot_armour", "no");
        add(&mut files, plane, "self_sealing_tanks", "no");
    }
    add(&mut files, "odd-a", "range_normal_nm", "600");
    add(&mut files, "odd-a", "pilot_armour", "no");
    add(&mut files, "odd-a", "self_sealing_tanks", "no");
    for (id, plane, slot, weapon, count) in [
        (7, "dive-a", "bomb_load", "bomb-a", "1"),
        (8, "torp-a-plane", "torpedo_load", "torp-a", "1"),
        (9, "heavy-a", "bomb_load", "bomb-a", "4"),
        (10, "land-a", "torpedo_load", "torp-a", "1"),
        (11, "dive-a", "bomb_load", "aa-h", "2"),
    ] {
        append_lines(
            &mut files,
            "fits.csv",
            &format!(
                "{}\n",
                fit_row(
                    id,
                    "aircraft_type",
                    plane,
                    slot,
                    "weapon",
                    weapon,
                    count,
                    ("", ""),
                    "a",
                    "preferred"
                )
            ),
        );
    }
    files
}

/// A list text with extra top-level keys and extra tables.
fn air_list(ships: &[&str], keys: &str, tables: &str) -> String {
    format!("{}{keys}\n{tables}", list(ships, &[]))
}

fn derive_text(list_text: &str, rules: &str, files: &Files) -> Result<Outputs, Vec<String>> {
    derive("list.toml", list_text, rules, files)
        .map_err(|problems| problems.iter().map(ToString::to_string).collect())
}

#[track_caller]
fn ok_text(list_text: &str, rules: &str, files: &Files) -> Outputs {
    derive_text(list_text, rules, files).unwrap_or_else(|p| panic!("{p:#?}"))
}

fn air_ship(ships: &[&str], files: &Files) -> Result<Outputs, Vec<String>> {
    derive_text(
        &air_list(ships, "air_figures = true\n", ""),
        &air_rules(""),
        files,
    )
}

#[track_caller]
fn air_ok(ships: &[&str], files: &Files) -> Outputs {
    air_ship(ships, files).unwrap_or_else(|p| panic!("{p:#?}"))
}

#[test]
fn the_air_base_data_set_passes_the_checker() {
    let report = oob_check::check_files(&air_base());
    assert!(report.problems.is_empty(), "{:#?}", report.problems);
}

#[test]
fn a_list_without_air_figures_writes_no_new_columns() {
    let files = air_base();
    let outputs = ok_text(&list(&["shp"], &[]), &air_rules(""), &files);
    assert_eq!(class_lines(&outputs), [BASE_ROW]);
    let header = outputs
        .class_csv
        .lines()
        .find(|l| l.starts_with("id,"))
        .unwrap();
    assert!(header.ends_with(",toughness,radar"), "{header}");
    assert!(!comments(&outputs.class_csv).contains("anti_aircraft"));
    assert!(!comments(&outputs.class_csv).contains("not modelled"));
    assert!(outputs.aircraft_csv.is_none());
    assert!(outputs.aircraft_sources_csv.is_none());
}

#[test]
fn air_figures_add_the_two_columns_last() {
    let outputs = air_ok(&["shp"], &air_base());
    let header = outputs
        .class_csv
        .lines()
        .find(|l| l.starts_with("id,"))
        .unwrap();
    assert!(
        header.ends_with(",radar,aircraft_capacity,anti_aircraft"),
        "{header}"
    );
    assert_eq!(class_lines(&outputs), [format!("{BASE_ROW},0,12")]);
    let header = comments(&outputs.class_csv);
    assert!(
        header.contains("anti_aircraft_heavy_weight = 1"),
        "{header}"
    );
    assert!(
        header.contains("anti_aircraft_light_weight = 0.25"),
        "{header}"
    );
}

#[test]
fn anti_aircraft_adds_every_weapon_of_each_slot_and_cites_them_all() {
    let outputs = air_ok(&["shp"], &air_base());
    let row = source_of(&outputs, "1000", "anti_aircraft");
    assert_eq!(row[2], "12");
    assert_eq!(row[4], "fits.csv:4 fits.csv:5 fits.csv:6");
    assert!(row[5].contains("8 heavy, 18 light"), "{row:?}");
    assert!(row[5].contains("exact 12.5, rounded down"), "{row:?}");
}

#[test]
fn a_slot_with_no_rows_is_zero() {
    let mut files = air_base();
    for id in [4, 5, 6] {
        remove_row(&mut files, "fits.csv", id);
    }
    let outputs = air_ok(&["shp"], &files);
    assert_eq!(class_lines(&outputs), [format!("{BASE_ROW},0,0")]);
    let row = source_of(&outputs, "1000", "anti_aircraft");
    assert_eq!(row[4], "");
    assert!(row[5].contains("0 heavy, 0 light"), "{row:?}");
}

#[test]
fn a_ships_own_row_in_a_slot_replaces_the_classs_rows_of_that_slot_only() {
    let mut files = air_base();
    append_lines(
        &mut files,
        "fits.csv",
        &format!(
            "{}\n",
            ship_fit(20, "shp", "heavy_aa", "weapon", "aa-h", "4")
        ),
    );
    let outputs = air_ok(&["shp"], &files);
    // 4 x 1 + 18 x 0.25 = 8.5: 8.
    assert_eq!(class_lines(&outputs), [format!("{BASE_ROW},0,8")]);
    let row = source_of(&outputs, "1000", "anti_aircraft");
    assert_eq!(row[4], "fits.csv:5 fits.csv:6 fits.csv:20");
    assert!(row[5].contains("4 heavy, 18 light"), "{row:?}");
}

#[test]
fn a_ships_own_row_for_another_item_replaces_the_whole_slot() {
    let mut files = air_base();
    append_lines(
        &mut files,
        "fits.csv",
        &format!(
            "{}\n",
            ship_fit(20, "shp", "light_aa", "weapon", "aa-l2", "4")
        ),
    );
    let outputs = air_ok(&["shp"], &files);
    // 8 + 4 x 0.25 = 9.
    assert_eq!(class_lines(&outputs), [format!("{BASE_ROW},0,9")]);
}

#[test]
fn a_ship_row_that_is_not_readable_does_not_replace_the_slot_and_is_noted() {
    let mut files = air_base();
    append_lines(
        &mut files,
        "fits.csv",
        &format!(
            "{}\n",
            weak_fit(fit_row(
                20,
                "ship",
                "shp",
                "heavy_aa",
                "weapon",
                "aa-h",
                "2",
                ("", ""),
                "a",
                "unconfirmed"
            ))
        ),
    );
    let outputs = air_ok(&["shp"], &files);
    assert_eq!(class_lines(&outputs), [format!("{BASE_ROW},0,12")]);
    let row = source_of(&outputs, "1000", "anti_aircraft");
    assert!(row[5].contains("fits.csv:20 (unconfirmed)"), "{row:?}");
}

#[test]
fn rows_for_one_item_that_agree_are_all_cited_and_counted_once() {
    let mut files = air_base();
    append_lines(
        &mut files,
        "fits.csv",
        &format!("{}\n", class_fit(21, "heavy_aa", "weapon", "aa-h", "8")),
    );
    let outputs = air_ok(&["shp"], &files);
    assert_eq!(class_lines(&outputs), [format!("{BASE_ROW},0,12")]);
    assert_eq!(
        source_of(&outputs, "1000", "anti_aircraft")[4],
        "fits.csv:4 fits.csv:5 fits.csv:6 fits.csv:21"
    );
}

#[test]
fn rows_for_one_item_that_disagree_are_a_conflict_naming_them() {
    let mut files = air_base();
    append_lines(
        &mut files,
        "fits.csv",
        &format!("{}\n", class_fit(21, "heavy_aa", "weapon", "aa-h", "6")),
    );
    let problems = air_ship(&["shp"], &files).expect_err("a conflict");
    assert_one(
        &problems,
        &[
            "shp: conflict: anti_aircraft:",
            "heavy_aa fit of class us-test-class, item aa-h",
            "fits.csv:4",
            "fits.csv:21",
        ],
    );
}

#[test]
fn an_exception_naming_one_of_two_disagreeing_rows_settles_it() {
    let mut files = air_base();
    append_lines(
        &mut files,
        "fits.csv",
        &format!("{}\n", class_fit(21, "heavy_aa", "weapon", "aa-h", "6")),
    );
    let rules = air_rules(&exception_text("us-test-class", "heavy_aa", 21));
    let outputs = derive_text(
        &air_list(&["shp"], "air_figures = true\n", ""),
        &rules,
        &files,
    )
    .unwrap_or_else(|p| panic!("{p:#?}"));
    // 6 + 4.5 = 10.5: 10.
    assert_eq!(class_lines(&outputs), [format!("{BASE_ROW},0,10")]);
    assert_eq!(
        source_of(&outputs, "1000", "anti_aircraft")[4],
        "fits.csv:5 fits.csv:6 fits.csv:21"
    );
    assert!(comments(&outputs.class_csv)
        .contains("us-test-class heavy_aa: fits.csv row 21 (preferred)"));
}

#[test]
fn an_item_that_holds_but_is_not_preferred_is_a_problem_and_one_that_does_not_hold_is_ignored() {
    let mut files = air_base();
    append_lines(
        &mut files,
        "fits.csv",
        &format!(
            "{}\n{}\n",
            fit_row(
                22,
                "ship_class",
                "us-test-class",
                "light_aa",
                "weapon",
                "aa-l",
                "9",
                ("1930", "1931"),
                "a",
                "preferred"
            ),
            weak_fit(fit_row(
                23,
                "ship_class",
                "us-test-class",
                "heavy_aa",
                "weapon",
                "gun",
                "3",
                ("", ""),
                "a",
                "unconfirmed"
            )),
        ),
    );
    let problems = air_ship(&["shp"], &files).expect_err("a problem");
    // The 1930 row is a different row of an item that holds by row 5; only
    // item `gun` (unconfirmed, holds) is a problem. Item aa-l has rows 5
    // (holds) and 22 (does not): read as 8.
    assert_one(
        &problems,
        &[
            "shp: not-preferred: anti_aircraft:",
            "item gun",
            "fits.csv:23 (unconfirmed",
        ],
    );
}

#[test]
fn an_item_none_of_whose_rows_holds_on_the_date_is_not_fitted() {
    let mut files = air_base();
    append_lines(
        &mut files,
        "fits.csv",
        &format!(
            "{}\n",
            weak_fit(fit_row(
                22,
                "ship_class",
                "us-test-class",
                "heavy_aa",
                "weapon",
                "gun",
                "3",
                ("1930", "1931"),
                "a",
                "unconfirmed"
            )),
        ),
    );
    let outputs = air_ok(&["shp"], &files);
    assert_eq!(class_lines(&outputs), [format!("{BASE_ROW},0,12")]);
}

#[test]
fn a_row_with_no_count_is_not_a_count_and_is_listed() {
    let mut files = air_base();
    append_lines(
        &mut files,
        "fits.csv",
        &format!("{}\n", class_fit(24, "light_aa", "weapon", "gun", "")),
    );
    let outputs = air_ok(&["shp"], &files);
    assert_eq!(class_lines(&outputs), [format!("{BASE_ROW},0,12")]);
    let row = source_of(&outputs, "1000", "anti_aircraft");
    assert!(row[5].contains("fits.csv:24 count not given"), "{row:?}");
    assert!(!row[4].contains("fits.csv:24"), "{row:?}");
}

#[test]
fn a_ship_row_with_no_count_does_not_replace_the_classs_rows() {
    let mut files = air_base();
    append_lines(
        &mut files,
        "fits.csv",
        &format!(
            "{}\n",
            ship_fit(25, "shp", "heavy_aa", "weapon", "aa-h", "")
        ),
    );
    let outputs = air_ok(&["shp"], &files);
    assert_eq!(class_lines(&outputs), [format!("{BASE_ROW},0,12")]);
}

#[test]
fn a_cruiser_with_no_capacity_row_carries_none_and_a_carrier_with_none_is_missing() {
    let outputs = air_ok(&["shp"], &air_base());
    let row = source_of(&outputs, "1000", "aircraft_capacity");
    assert_eq!(row[2], "0");
    assert!(row[5].contains("none carried"), "{row:?}");

    // A carrier needs the fact; give it the other figures too.
    let mut files = air_base();
    for (id, attribute, value) in [
        (20, "max_speed_kn", "32"),
        (21, "endurance_speed_kn", "15"),
        (22, "endurance_nm", "9000"),
        (23, "fuel_capacity_lt", "5000"),
        (24, "displacement_standard_lt", "20000"),
    ] {
        append_lines(
            &mut files,
            "ship_class_facts.csv",
            &format!("{}\n", fact(id, "us-carrier-class", attribute, value)),
        );
    }
    let problems = air_ship(&["cvx"], &files).expect_err("missing");
    let capacity: Vec<&String> = problems
        .iter()
        .filter(|p| p.contains("aircraft_capacity"))
        .collect();
    assert_eq!(capacity.len(), 1, "{problems:#?}");
    assert!(
        capacity[0].contains("cvx: missing: aircraft_capacity:"),
        "{problems:#?}"
    );
}

#[test]
fn a_carriers_capacity_is_read_from_its_class_fact() {
    let mut files = air_base();
    for (id, attribute, value) in [
        (20, "max_speed_kn", "32"),
        (21, "endurance_speed_kn", "15"),
        (22, "endurance_nm", "9000"),
        (23, "fuel_capacity_lt", "5000"),
        (24, "displacement_standard_lt", "20000"),
        (25, "aircraft_capacity", "72"),
        (26, "main_rounds_per_gun", "100"),
    ] {
        append_lines(
            &mut files,
            "ship_class_facts.csv",
            &format!("{}\n", fact(id, "us-carrier-class", attribute, value)),
        );
    }
    for (id, slot, item, count) in [
        (30, "main_battery", "gun", "8"),
        (31, "torpedo_tubes", "tube", "0"),
        (32, "surface_search_radar", "radar-a", "1"),
    ] {
        append_lines(
            &mut files,
            "fits.csv",
            &format!(
                "{}\n",
                fit_row(
                    id,
                    "ship_class",
                    "us-carrier-class",
                    slot,
                    if slot == "surface_search_radar" {
                        "sensor"
                    } else {
                        "weapon"
                    },
                    item,
                    count,
                    ("", ""),
                    "a",
                    "preferred"
                )
            ),
        );
    }
    let outputs = air_ok(&["cvx"], &files);
    let row = source_of(&outputs, "1000", "aircraft_capacity");
    assert_eq!(row[2], "72");
    assert_eq!(row[4], "ship_class_facts.csv:25");
    assert!(
        class_lines(&outputs)[0].ends_with(",72,0"),
        "{:?}",
        class_lines(&outputs)
    );
}

#[test]
fn a_capacity_row_that_cannot_be_read_is_a_problem_even_without_a_carrier() {
    let mut files = air_base();
    append_lines(
        &mut files,
        "ship_class_facts.csv",
        &format!(
            "{}\n",
            fact_row(
                30,
                "us-test-class",
                "aircraft_capacity",
                "3",
                "",
                "",
                "low",
                "unconfirmed"
            )
        ),
    );
    let problems = air_ship(&["shp"], &files).expect_err("a problem");
    assert_one(
        &problems,
        &[
            "shp: not-preferred: aircraft_capacity:",
            "ship_class_facts.csv:30",
        ],
    );
}

#[test]
fn two_different_radar_sets_do_not_conflict() {
    let mut files = air_base();
    append_lines(
        &mut files,
        "fits.csv",
        &format!(
            "{}\n",
            class_fit(40, "surface_search_radar", "sensor", "radar-b", "1")
        ),
    );
    let outputs = derive_text(&list(&["shp"], &[]), &air_rules(""), &files)
        .unwrap_or_else(|p| panic!("{p:#?}"));
    assert_eq!(class_lines(&outputs), [BASE_ROW]);
    assert_eq!(
        source_of(&outputs, "1000", "radar")[4],
        "fits.csv:3 fits.csv:40 sensor_facts.csv:1 sensor_facts.csv:2"
    );
}

#[test]
fn a_fitted_set_and_a_sourced_none_at_once_are_a_conflict() {
    let mut files = air_base();
    append_lines(
        &mut files,
        "fits.csv",
        &format!(
            "{}\n",
            class_fit(40, "air_search_radar", "sensor", "jp-radar-any", "0")
        ),
    );
    let problems = derive_text(&list(&["shp"], &[]), &air_rules(""), &files).expect_err("conflict");
    assert_one(
        &problems,
        &["shp: conflict: radar:", "fits.csv:3", "fits.csv:40"],
    );
}

#[test]
fn a_row_naming_a_real_set_with_no_count_means_radar() {
    let mut files = air_base();
    remove_row(&mut files, "fits.csv", 3);
    append_lines(
        &mut files,
        "fits.csv",
        &format!(
            "{}\n",
            class_fit(40, "surface_search_radar", "sensor", "radar-a", "")
        ),
    );
    let outputs = derive_text(&list(&["shp"], &[]), &air_rules(""), &files)
        .unwrap_or_else(|p| panic!("{p:#?}"));
    assert_eq!(class_lines(&outputs), [BASE_ROW]);
    assert_eq!(
        source_of(&outputs, "1000", "radar")[4],
        "fits.csv:40 sensor_facts.csv:1"
    );
}

// Surface weapons not modelled.

fn not_modelled_ok(ships: &[&str], keys: &str, files: &Files) -> Outputs {
    ok_text(&air_list(ships, keys, ""), &air_rules(""), files)
}

const NOT_MODELLED_ROW_TAIL: &str = "0,0,0,0,0,0,0,400,1";

#[test]
fn all_ships_not_modelled_get_zero_surface_weapons_without_reading_any_fact() {
    let mut files = base();
    // No weapons facts or fits at all for the main battery or tubes.
    remove_row(&mut files, "fits.csv", 1);
    remove_row(&mut files, "fits.csv", 2);
    let outputs = not_modelled_ok(
        &["shp", "shp2"],
        "surface_weapons_not_modelled = \"all\"\n",
        &files,
    );
    assert_eq!(
        class_lines(&outputs),
        [format!(
            "1000,Test class,cruiser,15,32.5,1600,8000,0,{NOT_MODELLED_ROW_TAIL}"
        )]
    );
    for figure in [
        "main_guns",
        "gun_rounds_per_min",
        "gun_rounds_per_gun",
        "gun_damage",
        "torpedo_tubes",
        "torpedo_damage",
    ] {
        let row = source_of(&outputs, "1000", figure);
        assert_eq!(row[2], "0", "{figure}");
        assert_eq!(row[4], "", "{figure}");
        assert_eq!(
            row[5],
            "assumption of the scenario, not a fact: surface weapons not modelled (decision 0029)",
            "{figure}"
        );
    }
    let header = comments(&outputs.class_csv);
    assert!(
        header.contains("Surface weapons not modelled (decision 0029, 4)"),
        "{header}"
    );
    assert!(
        header.contains("  shp\n# ") || header.contains("  shp"),
        "{header}"
    );
    assert!(header.contains("  shp2"), "{header}");
    assert_eq!(source_of(&outputs, "1000", "toughness")[5], "");
}

#[test]
fn ships_not_modelled_by_name_get_a_separate_class_row() {
    each_ship_has_its_own_id();
    let outputs = not_modelled_ok(
        &["shp", "shp2"],
        "surface_weapons_not_modelled = [\"shp2\"]\n",
        &base(),
    );
    let lines: Vec<String> = class_lines(&outputs)
        .iter()
        .map(|l| l.split_once(',').expect("an id").1.to_string())
        .collect();
    assert_eq!(lines.len(), 2, "{lines:#?}");
    assert!(
        lines.contains(&BASE_ROW.split_once(',').unwrap().1.to_string()),
        "{lines:#?}"
    );
    assert!(
        lines.contains(&format!(
            "\"Test class, surface weapons not modelled\",cruiser,15,32.5,1600,8000,0,{NOT_MODELLED_ROW_TAIL}"
        )),
        "{lines:#?}"
    );
    let ships = records(&outputs.ships_csv);
    assert_eq!(ships[0][0], "shp");
    assert_eq!(ships[1][0], "shp2");
    assert_ne!(ships[0][1], ships[1][1]);
    let header = comments(&outputs.class_csv);
    assert!(header.contains("  shp2"), "{header}");
    assert!(
        !header.contains("  shp\n") && !header.ends_with("  shp"),
        "{header}"
    );
}

#[test]
fn a_not_modelled_name_that_is_not_in_ships_is_rejected() {
    let problems = derive_text(
        &air_list(
            &["shp"],
            "surface_weapons_not_modelled = [\"nobody\"]\n",
            "",
        ),
        &air_rules(""),
        &base(),
    )
    .expect_err("a problem");
    assert_one(
        &problems,
        &[
            "list: list: surface_weapons_not_modelled:",
            "`nobody` is not in ships",
        ],
    );
    let problems = derive_text(
        &air_list(&["shp"], "surface_weapons_not_modelled = \"some\"\n", ""),
        &air_rules(""),
        &base(),
    )
    .expect_err("a problem");
    assert_one(&problems, &["surface_weapons_not_modelled", "\"all\""]);
}

// Exceptions and years.

fn speed_row(from: &str, to: &str, standing: &str, confidence: &str) -> String {
    fact_row(
        1,
        "us-test-class",
        "max_speed_kn",
        "32.5",
        from,
        to,
        confidence,
        standing,
    )
}

#[test]
fn a_year_only_row_is_ambiguous_until_an_exception_names_it() {
    let files = with_class_speed_validity("1942", "1943");
    let problems = fails(&["shp"], &files);
    assert_one(
        &problems,
        &[
            "shp: ambiguous-date: max_speed_kn:",
            "ship_class_facts.csv:1",
        ],
    );

    let rules = format!(
        "{RULES}{}",
        exception_text("us-test-class", "max_speed_kn", 1)
    );
    let outputs =
        derive_with_rules(&["shp"], &[], &rules, &files).unwrap_or_else(|p| panic!("{p:#?}"));
    assert_eq!(class_lines(&outputs), [BASE_ROW]);
    let row = source_of(&outputs, "1000", "max_speed_kn");
    assert_eq!(row[4], "ship_class_facts.csv:1");
    assert_eq!(row[5], "rests on an exception");
    assert!(
        comments(&outputs.class_csv)
            .contains("us-test-class max_speed_kn: ship_class_facts.csv row 1 (preferred); reason: The architect judged it; agreed 2026-11-11"),
        "{}",
        comments(&outputs.class_csv)
    );
}

#[test]
fn an_exception_does_not_make_a_year_only_row_hold_when_it_clearly_does_not() {
    let rules = format!(
        "{RULES}{}",
        exception_text("us-test-class", "max_speed_kn", 1)
    );
    for (from, to) in [("1943", "1944"), ("", "1941"), ("1943", "")] {
        let files = with_class_speed_validity(from, to);
        let problems = derive_with_rules(&["shp"], &[], &rules, &files).expect_err("not on date");
        assert_one(
            &problems,
            &["shp: not-on-date: max_speed_kn:", "ship_class_facts.csv:1"],
        );
    }
}

#[test]
fn an_exception_on_a_year_only_row_that_is_not_preferred_is_read_too() {
    let mut files = base();
    replace_row(
        &mut files,
        "ship_class_facts.csv",
        1,
        speed_row("1942", "1943", "unconfirmed", "low"),
    );
    let rules = format!(
        "{RULES}{}",
        exception_text("us-test-class", "max_speed_kn", 1)
    );
    let outputs =
        derive_with_rules(&["shp"], &[], &rules, &files).unwrap_or_else(|p| panic!("{p:#?}"));
    assert_eq!(class_lines(&outputs), [BASE_ROW]);
}

#[test]
fn a_ship_row_with_a_year_only_date_named_by_an_exception_replaces_the_class_row() {
    let mut files = base();
    append_lines(
        &mut files,
        "ship_facts.csv",
        &format!(
            "{}\n",
            fact_row(
                1,
                "shp",
                "max_speed_kn",
                "30",
                "1942",
                "1943",
                "medium",
                "preferred"
            )
        ),
    );
    let problems = fails(&["shp"], &files);
    assert_one(
        &problems,
        &["shp: ambiguous-date: max_speed_kn:", "ship_facts.csv:1"],
    );
    let rules = format!("{RULES}{}", exception_text("shp", "max_speed_kn", 1));
    let outputs =
        derive_with_rules(&["shp"], &[], &rules, &files).unwrap_or_else(|p| panic!("{p:#?}"));
    assert!(
        class_lines(&outputs)[0].contains(",30,"),
        "{:?}",
        class_lines(&outputs)
    );
}

// Aircraft types.

const AIRCRAFT_HEADER: &str =
    "id,name,role,search_range_nm,sweep_width_nm,strike_range_nm,attack_weapon,attack_damage,pilot_armour,self_sealing_tanks";

fn plane_list(planes: &[(&str, Option<&str>)]) -> String {
    let tables: String = planes
        .iter()
        .map(|(kind, load)| match load {
            Some(load) => format!("[[aircraft]]\ntype = \"{kind}\"\nload = \"{load}\"\n"),
            None => format!("[[aircraft]]\ntype = \"{kind}\"\n"),
        })
        .collect();
    air_list(
        &["shp"],
        "aircraft_output = \"../reference/test_aircraft.csv\"\nfirst_aircraft_type_id = 2000\n",
        &tables,
    )
}

fn planes(planes: &[(&str, Option<&str>)], files: &Files) -> Result<Outputs, Vec<String>> {
    derive_text(&plane_list(planes), &air_rules(""), files)
}

#[track_caller]
fn planes_ok(list: &[(&str, Option<&str>)], files: &Files) -> Outputs {
    planes(list, files).unwrap_or_else(|p| panic!("{p:#?}"))
}

fn aircraft_lines(outputs: &Outputs) -> Vec<String> {
    outputs
        .aircraft_csv
        .as_ref()
        .expect("an aircraft file")
        .lines()
        .filter(|l| !l.starts_with('#'))
        .map(str::to_string)
        .collect()
}

fn plane_source(outputs: &Outputs, type_id: &str, figure: &str) -> Vec<String> {
    records(
        outputs
            .aircraft_sources_csv
            .as_ref()
            .expect("a sources file"),
    )
    .into_iter()
    .find(|r| r[0] == type_id && r[1] == figure)
    .unwrap_or_else(|| panic!("no sources row for {type_id} {figure}"))
}

#[test]
fn the_aircraft_file_has_its_header_and_a_row_per_type_with_hand_worked_figures() {
    let outputs = planes_ok(
        &[
            ("fighter-a", None),
            ("dive-a", Some("bomb-a")),
            ("torp-a-plane", Some("torp-a")),
        ],
        &air_base(),
    );
    assert_eq!(
        aircraft_lines(&outputs),
        [
            AIRCRAFT_HEADER,
            "2000,Fighter A,fighter,300,20,300,none,0,1,0",
            "2001,Dive A,bomber,175,20,175,bomb,41.666666,1,1",
            "2002,Torpedo A,bomber,252,20,252,torpedo,80,0,0",
        ]
    );
    let csv = outputs.aircraft_csv.as_ref().unwrap();
    assert!(csv.starts_with("# GENERATED by oob-derive from the facts in data/oob. Do not edit.\n"));
    let header = comments(csv);
    assert!(
        header.contains("strike_radius_fraction_of_range = 0.333333"),
        "{header}"
    );
    assert!(header.contains("search_sweep_width_nm = 20"), "{header}");
    assert!(
        header.contains("Exceptions used (decision 0020, 3 and 0029, 5): none"),
        "{header}"
    );
    let sources = outputs.aircraft_sources_csv.as_ref().unwrap();
    assert!(sources.starts_with("# GENERATED by oob-derive. Do not edit.\n"));
    assert!(sources.contains("type_id,figure,value,rule,facts,note"));

    // The sources.
    let radius = plane_source(&outputs, "2000", "strike_range_nm");
    assert_eq!(radius[2], "300");
    assert!(
        radius[3].starts_with("combat_radius_nm of the type"),
        "{radius:?}"
    );
    assert_eq!(radius[4], "aircraft_type_facts.csv:1");
    let radius = plane_source(&outputs, "2001", "search_range_nm");
    assert_eq!(radius[2], "175");
    assert!(radius[3].contains("range_normal_nm"), "{radius:?}");
    assert_eq!(radius[4], "aircraft_type_facts.csv:4");
    assert!(
        radius[5].contains("exact 175.999824, rounded down"),
        "{radius:?}"
    );
    assert!(
        radius[5].contains("combat_radius_nm not readable"),
        "{radius:?}"
    );
    let radius = plane_source(&outputs, "2002", "strike_range_nm");
    assert!(
        radius[5].contains("exact 252.999747, rounded down"),
        "{radius:?}"
    );
    let damage = plane_source(&outputs, "2001", "attack_damage");
    assert_eq!(damage[2], "41.666666");
    assert_eq!(damage[4], "fits.csv:7 weapon_facts.csv:7");
    let damage = plane_source(&outputs, "2002", "attack_damage");
    assert_eq!(damage[4], "fits.csv:8 weapon_facts.csv:8");
    let weapon = plane_source(&outputs, "2001", "attack_weapon");
    assert_eq!(
        weapon[4], "fits.csv:7",
        "rows for other weapons are not cited"
    );
    assert_eq!(plane_source(&outputs, "2000", "attack_weapon")[2], "none");
    assert_eq!(plane_source(&outputs, "2000", "sweep_width_nm")[4], "");
    assert_eq!(
        plane_source(&outputs, "2001", "pilot_armour")[4],
        "aircraft_type_facts.csv:5"
    );
    assert_eq!(
        plane_source(&outputs, "2000", "role")[4],
        "aircraft_types.csv:1000"
    );
}

#[test]
fn every_facts_role_maps_to_a_simulation_role() {
    let outputs = planes_ok(
        &[
            ("boat-a", None),
            ("amph-a", None),
            ("heavy-a", Some("bomb-a")),
            ("land-a", Some("torp-a")),
        ],
        &air_base(),
    );
    let lines = aircraft_lines(&outputs);
    assert_eq!(lines[1], "2000,Boat A,patrol,199,20,199,none,0,0,0");
    assert_eq!(lines[2], "2001,Amph A,patrol,199,20,199,none,0,0,0");
    assert_eq!(
        lines[3],
        "2002,Heavy A,bomber,199,20,199,bomb,41.666666,0,0"
    );
    assert_eq!(lines[4], "2003,Land A,bomber,199,20,199,torpedo,80,0,0");
}

#[test]
fn a_role_with_no_simulation_role_is_a_problem_naming_it() {
    let problems = planes(&[("odd-a", None)], &air_base()).expect_err("a problem");
    assert_one(
        &problems,
        &["odd-a: unmapped-type: role:", "floatplane_fighter"],
    );
}

#[test]
fn a_patrol_aircraft_may_carry_a_load() {
    let outputs = planes_ok(&[("boat-a", Some("bomb-a"))], &{
        let mut files = air_base();
        append_lines(
            &mut files,
            "fits.csv",
            &format!(
                "{}\n",
                fit_row(
                    12,
                    "aircraft_type",
                    "boat-a",
                    "bomb_load",
                    "weapon",
                    "bomb-a",
                    "2",
                    ("", ""),
                    "a",
                    "preferred"
                )
            ),
        );
        files
    });
    assert_eq!(
        aircraft_lines(&outputs)[1],
        "2000,Boat A,patrol,199,20,199,bomb,41.666666,0,0"
    );
}

#[test]
fn a_fighter_with_a_load_and_a_bomber_without_one_are_problems() {
    let problems = planes(&[("fighter-a", Some("bomb-a"))], &air_base()).expect_err("a problem");
    assert_one(
        &problems,
        &["fighter-a: bad-value: attack_weapon:", "fighter"],
    );
    let problems = planes(&[("dive-a", None)], &air_base()).expect_err("a problem");
    assert_one(
        &problems,
        &["dive-a: bad-value: attack_weapon:", "bomber", "no load"],
    );
}

#[test]
fn a_load_the_facts_do_not_hold_for_the_type_is_a_problem() {
    // bomb-a is in the facts, but not as a load of the torpedo bomber.
    let problems = planes(&[("torp-a-plane", Some("bomb-a"))], &air_base()).expect_err("a problem");
    assert_one(
        &problems,
        &[
            "torp-a-plane: missing: attack_weapon:",
            "no bomb_load or torpedo_load fit row names `bomb-a`",
        ],
    );
    // A weapon that is not a weapon at all.
    let problems = planes(&[("dive-a", Some("nothing"))], &air_base()).expect_err("a problem");
    assert_one(&problems, &["dive-a: unknown-type: load:", "`nothing`"]);
    let problems = planes(&[("no-such-plane", None)], &air_base()).expect_err("a problem");
    assert_one(&problems, &["no-such-plane: unknown-type: aircraft:"]);
}

#[test]
fn a_load_whose_weapon_has_no_weight_is_missing_its_damage() {
    // dive-a has a bomb_load row for aa-h, which has no weight_kg.
    let problems = planes(&[("dive-a", Some("aa-h"))], &air_base()).expect_err("a problem");
    assert_one(
        &problems,
        &[
            "dive-a: missing: attack_damage:",
            "weight_kg of weapon aa-h",
        ],
    );
}

#[test]
fn rows_of_a_load_that_differ_only_in_count_agree() {
    let mut files = air_base();
    append_lines(
        &mut files,
        "fits.csv",
        &format!(
            "{}\n",
            fit_row(
                12,
                "aircraft_type",
                "dive-a",
                "bomb_load",
                "weapon",
                "bomb-a",
                "2",
                ("", ""),
                "b",
                "preferred"
            )
        ),
    );
    let outputs = planes_ok(&[("dive-a", Some("bomb-a"))], &files);
    assert_eq!(
        plane_source(&outputs, "2000", "attack_weapon")[4],
        "fits.csv:7 fits.csv:12"
    );
}

#[test]
fn a_sourced_radius_is_used_where_exactly_one_value_can_be_read() {
    let mut files = air_base();
    // Two preferred rows that agree are fine, and both are cited.
    append_lines(
        &mut files,
        "aircraft_type_facts.csv",
        &format!("{}\n", fact(30, "dive-a", "combat_radius_nm", "210")),
    );
    append_lines(
        &mut files,
        "aircraft_type_facts.csv",
        &format!("{}\n", fact(31, "dive-a", "combat_radius_nm", "210")),
    );
    let outputs = planes_ok(&[("dive-a", Some("bomb-a"))], &files);
    assert_eq!(
        aircraft_lines(&outputs)[1],
        "2000,Dive A,bomber,210,20,210,bomb,41.666666,1,1"
    );
    assert_eq!(
        plane_source(&outputs, "2000", "strike_range_nm")[4],
        "aircraft_type_facts.csv:30 aircraft_type_facts.csv:31"
    );
}

#[test]
fn preferred_radii_that_disagree_are_a_conflict_until_an_exception_names_one() {
    let mut files = air_base();
    for (id, value) in [(30, "210"), (31, "250")] {
        append_lines(
            &mut files,
            "aircraft_type_facts.csv",
            &format!("{}\n", fact(id, "dive-a", "combat_radius_nm", value)),
        );
    }
    let problems = planes(&[("dive-a", Some("bomb-a"))], &files).expect_err("a conflict");
    assert_one(
        &problems,
        &[
            "dive-a: conflict: strike_range_nm:",
            "aircraft_type_facts.csv:30",
            "aircraft_type_facts.csv:31",
        ],
    );
    let rules = air_rules(&exception_text("dive-a", "combat_radius_nm", 31));
    let outputs = derive_text(&plane_list(&[("dive-a", Some("bomb-a"))]), &rules, &files)
        .unwrap_or_else(|p| panic!("{p:#?}"));
    assert_eq!(
        aircraft_lines(&outputs)[1],
        "2000,Dive A,bomber,250,20,250,bomb,41.666666,1,1"
    );
    let radius = plane_source(&outputs, "2000", "search_range_nm");
    assert_eq!(radius[4], "aircraft_type_facts.csv:31");
    assert_eq!(radius[5], "rests on an exception");
    let header = comments(outputs.aircraft_csv.as_ref().unwrap());
    assert!(
        header.contains("dive-a combat_radius_nm: aircraft_type_facts.csv row 31 (preferred)"),
        "{header}"
    );
}

#[test]
fn a_radius_row_that_is_not_readable_falls_back_to_the_range_and_says_so() {
    let mut files = air_base();
    append_lines(
        &mut files,
        "aircraft_type_facts.csv",
        &format!(
            "{}\n",
            fact_row(
                30,
                "dive-a",
                "combat_radius_nm",
                "999",
                "",
                "",
                "low",
                "unconfirmed"
            )
        ),
    );
    let outputs = planes_ok(&[("dive-a", Some("bomb-a"))], &files);
    assert_eq!(
        aircraft_lines(&outputs)[1],
        "2000,Dive A,bomber,175,20,175,bomb,41.666666,1,1"
    );
    let note = &plane_source(&outputs, "2000", "strike_range_nm")[5];
    assert!(note.contains("combat_radius_nm not readable"), "{note}");
    assert!(
        note.contains("aircraft_type_facts.csv:30 (unconfirmed"),
        "{note}"
    );
}

#[test]
fn the_range_fraction_rounds_down_and_759_gives_252() {
    // 528 x 0.333333 = 175.999824; 759 x 0.333333 = 252.999747.
    let outputs = planes_ok(
        &[("dive-a", Some("bomb-a")), ("torp-a-plane", Some("torp-a"))],
        &air_base(),
    );
    let lines = aircraft_lines(&outputs);
    assert!(
        lines[1].starts_with("2000,Dive A,bomber,175,20,175,"),
        "{lines:?}"
    );
    assert!(
        lines[2].starts_with("2001,Torpedo A,bomber,252,20,252,"),
        "{lines:?}"
    );
}

#[test]
fn with_neither_a_radius_nor_a_range_there_is_a_problem() {
    let mut files = air_base();
    remove_row(&mut files, "aircraft_type_facts.csv", 4);
    let problems = planes(&[("dive-a", Some("bomb-a"))], &files).expect_err("a problem");
    assert_one(
        &problems,
        &[
            "dive-a: missing: strike_range_nm:",
            "combat_radius_nm",
            "range_normal_nm",
        ],
    );
}

#[test]
fn protection_flags_are_yes_or_no_and_anything_else_is_a_problem() {
    let mut files = air_base();
    replace_row(
        &mut files,
        "aircraft_type_facts.csv",
        5,
        fact(5, "dive-a", "pilot_armour", "partial"),
    );
    let problems = planes(&[("dive-a", Some("bomb-a"))], &files).expect_err("a problem");
    assert_one(
        &problems,
        &["dive-a: bad-value: pilot_armour:", "`partial`"],
    );

    let mut files = air_base();
    remove_row(&mut files, "aircraft_type_facts.csv", 3);
    let problems = planes(&[("fighter-a", None)], &files).expect_err("missing");
    assert_one(&problems, &["fighter-a: missing: self_sealing_tanks:"]);
}

#[test]
fn a_year_only_protection_row_needs_an_exception() {
    let mut files = air_base();
    replace_row(
        &mut files,
        "aircraft_type_facts.csv",
        5,
        fact_row(
            5,
            "dive-a",
            "pilot_armour",
            "yes",
            "1942",
            "",
            "medium",
            "preferred",
        ),
    );
    let problems = planes(&[("dive-a", Some("bomb-a"))], &files).expect_err("ambiguous");
    assert_one(
        &problems,
        &[
            "dive-a: ambiguous-date: pilot_armour:",
            "aircraft_type_facts.csv:5",
        ],
    );
    let rules = air_rules(&exception_text("dive-a", "pilot_armour", 5));
    let outputs = derive_text(&plane_list(&[("dive-a", Some("bomb-a"))]), &rules, &files)
        .unwrap_or_else(|p| panic!("{p:#?}"));
    assert_eq!(
        aircraft_lines(&outputs)[1],
        "2000,Dive A,bomber,175,20,175,bomb,41.666666,1,1"
    );
    assert_eq!(
        plane_source(&outputs, "2000", "pilot_armour")[5],
        "rests on an exception"
    );
}

#[test]
fn exceptions_may_name_rows_of_the_aircraft_facts_and_must_name_real_ones() {
    let rules = air_rules(&exception_text("dive-a", "pilot_armour", 99));
    let problems = derive_text(
        &plane_list(&[("dive-a", Some("bomb-a"))]),
        &rules,
        &air_base(),
    )
    .expect_err("a problem");
    assert_one(&problems, &["rules: exception: pilot_armour:", "row 99"]);
    let rules = air_rules(&exception_text("dive-a", "pilot_armour", 5));
    derive_text(
        &plane_list(&[("dive-a", Some("bomb-a"))]),
        &rules,
        &air_base(),
    )
    .unwrap_or_else(|p| panic!("{p:#?}"));
}

#[test]
fn an_exception_may_read_an_unconfirmed_weapon_weight() {
    let mut files = air_base();
    replace_row(
        &mut files,
        "weapon_facts.csv",
        7,
        fact_row(
            7,
            "bomb-a",
            "weight_kg",
            "250",
            "",
            "",
            "low",
            "unconfirmed",
        ),
    );
    let problems = planes(&[("dive-a", Some("bomb-a"))], &files).expect_err("not preferred");
    assert_one(
        &problems,
        &[
            "dive-a: not-preferred: attack_damage:",
            "weapon_facts.csv:7",
        ],
    );
    let rules = air_rules(&exception_text("bomb-a", "weight_kg", 7));
    let outputs = derive_text(&plane_list(&[("dive-a", Some("bomb-a"))]), &rules, &files)
        .unwrap_or_else(|p| panic!("{p:#?}"));
    assert_eq!(
        plane_source(&outputs, "2000", "attack_damage")[5],
        "rests on an exception; load bomb-a"
    );
}

#[test]
fn aircraft_list_problems_are_reported() {
    // Entries without an output path and an id.
    let problems = derive_text(
        &air_list(&["shp"], "", "[[aircraft]]\ntype = \"fighter-a\"\n"),
        &air_rules(""),
        &air_base(),
    )
    .expect_err("problems");
    assert!(
        problems
            .iter()
            .any(|p| p.contains("list: list: aircraft_output:")),
        "{problems:#?}"
    );
    assert!(
        problems
            .iter()
            .any(|p| p.contains("list: list: first_aircraft_type_id:")),
        "{problems:#?}"
    );
    // Twice the same type.
    let problems =
        planes(&[("fighter-a", None), ("fighter-a", None)], &air_base()).expect_err("problems");
    assert_one(&problems, &["list: list: aircraft:", "more than once"]);
    // An output without entries.
    let problems = derive_text(
        &air_list(&["shp"], "aircraft_output = \"../reference/x.csv\"\n", ""),
        &air_rules(""),
        &air_base(),
    )
    .expect_err("problems");
    assert_one(
        &problems,
        &["list: list: aircraft_output:", "no [[aircraft]]"],
    );
}

#[test]
fn the_rules_file_must_hold_the_constants_a_list_needs() {
    let problems =
        derive_text(&plane_list(&[("fighter-a", None)]), RULES, &air_base()).expect_err("problems");
    for name in ["strike_radius_fraction_of_range", "search_sweep_width_nm"] {
        assert!(
            problems
                .iter()
                .any(|p| p.contains(&format!("rules: rules: {name}:"))),
            "{problems:#?}"
        );
    }
    let problems = derive_text(
        &air_list(&["shp"], "air_figures = true\n", ""),
        RULES,
        &air_base(),
    )
    .expect_err("problems");
    assert_eq!(problems.len(), 2, "{problems:#?}");
    // A constant that is not a number is a rules problem.
    let rules = format!("{RULES}strike_radius_fraction_of_range = 0.5\n");
    let problems =
        derive_text(&plane_list(&[("fighter-a", None)]), &rules, &air_base()).expect_err("a float");
    assert!(
        problems.iter().any(|p| p.contains("TOML float")),
        "{problems:#?}"
    );
}

#[test]
fn a_run_writes_the_aircraft_file_and_its_sources_beside_the_others() {
    let dir = scratch("aircraft");
    std::fs::write(
        dir.join("derivation/list.toml"),
        plane_list(&[("fighter-a", None), ("dive-a", Some("bomb-a"))]),
    )
    .unwrap();
    std::fs::write(dir.join("derivation/rules.toml"), air_rules("")).unwrap();
    for (name, text) in &air_base() {
        std::fs::write(dir.join("oob").join(name), text).unwrap();
    }
    match go(&dir, true) {
        Outcome::Clean { written, files, .. } => {
            assert!(!written);
            assert_eq!(files.len(), 5, "{files:?}");
        }
        other => panic!("{other:?}"),
    }
    assert!(reference_files(&dir).is_empty());
    match go(&dir, false) {
        Outcome::Clean { written, files, .. } => {
            assert!(written);
            assert_eq!(files.len(), 5);
        }
        other => panic!("{other:?}"),
    }
    assert_eq!(
        reference_files(&dir),
        [
            "test_aircraft.csv",
            "test_aircraft.sources.csv",
            "test_out.csv",
            "test_out.ships.csv",
            "test_out.sources.csv"
        ]
    );
    let text = std::fs::read_to_string(dir.join("reference/test_aircraft.csv")).unwrap();
    assert!(!text.contains("/Users"));
    let first = std::fs::read(dir.join("reference/test_aircraft.sources.csv")).unwrap();
    assert!(matches!(go(&dir, false), Outcome::Clean { .. }));
    assert_eq!(
        first,
        std::fs::read(dir.join("reference/test_aircraft.sources.csv")).unwrap()
    );
}

// A list with no ships, and a radius read from a row the list names.
//
// # Worked by hand
//
// `dive-a` has range 528 and no readable radius, so the usual rule gives
// 528 x 0.333333 = 175.999824, down: 175. A weak row 40 says 400 for
// 1942-08-07 only (the list's date is 1942-08-08). The list names row 40
// for `dive-a`: radius 400, search 400, strike 400, whatever the date and
// standing of the row. A rules-file exception naming row 41 (preferred,
// 300) for the same figure is not used for that list.

fn shipless_list(tables: &str) -> String {
    format!(
        "name = \"Test planes\"\ndate = \"{DATE}\"\nrules = \"rules.toml\"\nships = []\n\
         aircraft_output = \"../reference/test_aircraft.csv\"\nfirst_aircraft_type_id = 2100\n\
         {tables}"
    )
}

fn radius_files() -> Files {
    let mut files = air_base();
    append_lines(
        &mut files,
        "aircraft_type_facts.csv",
        &format!(
            "{}\n{}\n",
            fact_row(
                40,
                "dive-a",
                "combat_radius_nm",
                "400",
                "1942-08-07",
                "1942-08-07",
                "low",
                "unconfirmed"
            ),
            fact(41, "dive-a", "combat_radius_nm", "300"),
        ),
    );
    files
}

fn chosen(row: &str, reason: &str) -> String {
    let mut text = String::from("[[aircraft]]\ntype = \"dive-a\"\nload = \"bomb-a\"\n");
    if !row.is_empty() {
        text.push_str(&format!("combat_radius_row = {row}\n"));
    }
    if !reason.is_empty() {
        text.push_str(&format!("combat_radius_reason = \"{reason}\"\n"));
    }
    shipless_list(&text)
}

#[test]
fn a_list_with_no_ships_writes_only_the_aircraft_files() {
    let files = air_base();
    let text = shipless_list("[[aircraft]]\ntype = \"fighter-a\"\n");
    let outputs = ok_text(&text, &air_rules(""), &files);
    assert!(outputs.class_csv.is_empty());
    assert!(outputs.sources_csv.is_empty());
    assert!(outputs.ships_csv.is_empty());
    assert_eq!(
        aircraft_lines(&outputs),
        [
            "id,name,role,search_range_nm,sweep_width_nm,strike_range_nm,attack_weapon,attack_damage,pilot_armour,self_sealing_tanks",
            "2100,Fighter A,fighter,300,20,300,none,0,1,0"
        ]
    );
    // A run writes two files, and a check names two.
    let dir = scratch("shipless");
    std::fs::write(dir.join("derivation/list.toml"), text).unwrap();
    std::fs::write(dir.join("derivation/rules.toml"), air_rules("")).unwrap();
    for (name, text) in &files {
        std::fs::write(dir.join("oob").join(name), text).unwrap();
    }
    match go(&dir, true) {
        Outcome::Clean { written, files, .. } => {
            assert!(!written);
            assert_eq!(files.len(), 2, "{files:?}");
        }
        other => panic!("{other:?}"),
    }
    assert!(reference_files(&dir).is_empty());
    assert!(matches!(go(&dir, false), Outcome::Clean { .. }));
    assert_eq!(
        reference_files(&dir),
        ["test_aircraft.csv", "test_aircraft.sources.csv"]
    );
}

#[test]
fn a_list_with_neither_ships_nor_aircraft_is_a_problem() {
    let text = shipless_list("");
    let problems = derive_text(&text, &air_rules(""), &air_base()).expect_err("a problem");
    assert!(
        problems
            .iter()
            .any(|p| p.contains("list: list: ships:") && p.contains("neither ships nor")),
        "{problems:#?}"
    );
}

#[test]
fn a_class_output_without_ships_and_ships_without_one_are_problems() {
    let text = "name = \"t\"\ndate = \"1942-08-08\"\nrules = \"rules.toml\"\nships = []\n\
        output = \"../reference/x.csv\"\nfirst_class_id = 1\n\
        aircraft_output = \"../reference/a.csv\"\nfirst_aircraft_type_id = 1\n\
        [[aircraft]]\ntype = \"fighter-a\"\n";
    let problems = derive_text(text, &air_rules(""), &air_base()).expect_err("problems");
    for field in ["output", "first_class_id"] {
        assert!(
            problems
                .iter()
                .any(|p| p.contains(&format!("list: list: {field}:")) && p.contains("no ships")),
            "{problems:#?}"
        );
    }
    let text = "name = \"t\"\ndate = \"1942-08-08\"\nrules = \"rules.toml\"\nships = [\"shp\"]\n";
    let problems = derive_text(text, &air_rules(""), &air_base()).expect_err("problems");
    for field in ["output", "first_class_id"] {
        assert!(
            problems
                .iter()
                .any(|p| p.contains(&format!("list: list: {field}:"))
                    && p.contains("required when the list has ships")),
            "{problems:#?}"
        );
    }
}

#[test]
fn a_radius_row_named_by_the_list_is_read_whatever_its_date_and_standing() {
    let files = radius_files();
    // Without the choice: the usual rule, 175.
    let plain = derive_text(
        &shipless_list("[[aircraft]]\ntype = \"dive-a\"\nload = \"bomb-a\"\n"),
        &air_rules(""),
        &files,
    )
    .unwrap_or_else(|p| panic!("{p:#?}"));
    assert_eq!(
        aircraft_lines(&plain)[1],
        "2100,Dive A,bomber,300,20,300,bomb,41.666666,1,1"
    );
    // With the choice, and a rules exception for the same figure that the
    // list's choice replaces.
    let rules = air_rules(&exception_text("dive-a", "combat_radius_nm", 41));
    let outputs = derive_text(&chosen("40", "flown on the seventh"), &rules, &files)
        .unwrap_or_else(|p| panic!("{p:#?}"));
    assert_eq!(
        aircraft_lines(&outputs)[1],
        "2100,Dive A,bomber,400,20,400,bomb,41.666666,1,1"
    );
    for figure in ["search_range_nm", "strike_range_nm"] {
        let row = plane_source(&outputs, "2100", figure);
        assert_eq!(row[4], "aircraft_type_facts.csv:40");
        assert!(row[5].contains("flown on the seventh"), "{row:?}");
        assert!(
            row[5].contains("own choice of row 40 (unconfirmed)"),
            "{row:?}"
        );
    }
    let header = comments(outputs.aircraft_csv.as_ref().unwrap());
    assert!(
        header.contains(
            "dive-a combat_radius_nm: aircraft_type_facts.csv row 40 (unconfirmed); the list's own choice, reason: flown on the seventh"
        ),
        "{header}"
    );
    // The rules exception for row 41 is not listed: the list did not use it.
    assert!(!header.contains("row 41"), "{header}");
}

#[test]
fn a_radius_row_that_does_not_exist_or_is_not_a_radius_of_the_type_is_a_problem() {
    let files = radius_files();
    let problems = derive_text(&chosen("999", "r"), &air_rules(""), &files).expect_err("missing");
    assert_one(
        &problems,
        &[
            "dive-a: exception: strike_range_nm:",
            "combat_radius_row 999 is not a row",
        ],
    );
    // Row 1 is `fighter-a combat_radius_nm`: another type.
    let problems = derive_text(&chosen("1", "r"), &air_rules(""), &files).expect_err("other type");
    assert_one(
        &problems,
        &["combat_radius_row 1 is a row about `fighter-a`"],
    );
    // Row 5 is `fighter-a`'s pilot_armour in air_base; use dive-a's own
    // range row (4: dive-a range_normal_nm) for the wrong attribute.
    let problems = derive_text(&chosen("4", "r"), &air_rules(""), &files).expect_err("attribute");
    assert_one(
        &problems,
        &["combat_radius_row 4 is a row about `dive-a` range_normal_nm"],
    );
}

#[test]
fn a_radius_row_and_its_reason_go_together_and_the_reason_is_not_empty() {
    let files = radius_files();
    let problems = derive_text(&chosen("40", ""), &air_rules(""), &files).expect_err("no reason");
    assert_one(
        &problems,
        &["list: list: aircraft:", "give both or neither"],
    );
    let problems = derive_text(&chosen("", "because"), &air_rules(""), &files).expect_err("no row");
    assert_one(
        &problems,
        &["list: list: aircraft:", "give both or neither"],
    );
    let problems = derive_text(&chosen("40", "  "), &air_rules(""), &files).expect_err("empty");
    assert_one(&problems, &["list: list: aircraft:", "must not be empty"]);
}

#[test]
fn the_eastern_solomons_list_still_derives_exactly_the_files_in_data_reference() {
    let root = Path::new(env!("CARGO_MANIFEST_DIR")).join("../..");
    let read = |path: &str| std::fs::read_to_string(root.join(path)).expect(path);
    let (facts, unread) = oob_check::read_dir(&root.join("data/oob"));
    assert!(unread.is_empty());
    let outputs = derive(
        "eastern_solomons.toml",
        &read("data/derivation/eastern_solomons.toml"),
        &read("data/derivation/rules.toml"),
        &facts,
    )
    .unwrap_or_else(|p| panic!("{p:#?}"));
    assert_eq!(
        outputs.class_csv,
        read("data/reference/ship_classes_eastern_solomons.csv")
    );
    assert_eq!(
        outputs.sources_csv,
        read("data/reference/ship_classes_eastern_solomons.sources.csv")
    );
    assert_eq!(
        outputs.ships_csv,
        read("data/reference/ship_classes_eastern_solomons.ships.csv")
    );
    assert_eq!(
        outputs.aircraft_csv.as_deref(),
        Some(read("data/reference/aircraft_types_eastern_solomons.csv").as_str())
    );
    assert_eq!(
        outputs.aircraft_sources_csv.as_deref(),
        Some(read("data/reference/aircraft_types_eastern_solomons.sources.csv").as_str())
    );
}

#[test]
fn the_rabaul_guadalcanal_list_still_derives_exactly_the_files_in_data_reference() {
    let root = Path::new(env!("CARGO_MANIFEST_DIR")).join("../..");
    let read = |path: &str| std::fs::read_to_string(root.join(path)).expect(path);
    let (facts, unread) = oob_check::read_dir(&root.join("data/oob"));
    assert!(unread.is_empty());
    let outputs = derive(
        "rabaul_guadalcanal.toml",
        &read("data/derivation/rabaul_guadalcanal.toml"),
        &read("data/derivation/rules.toml"),
        &facts,
    )
    .unwrap_or_else(|p| panic!("{p:#?}"));
    assert_eq!(
        outputs.aircraft_csv.as_deref(),
        Some(read("data/reference/aircraft_types_rabaul_guadalcanal.csv").as_str())
    );
    assert_eq!(
        outputs.aircraft_sources_csv.as_deref(),
        Some(read("data/reference/aircraft_types_rabaul_guadalcanal.sources.csv").as_str())
    );
}

/// The class and aircraft files of a list with air figures, as generated,
/// against the committed ones.
fn assert_air_list_derives_the_files_in_data_reference(list: &str) {
    let root = Path::new(env!("CARGO_MANIFEST_DIR")).join("../..");
    let read = |path: &str| std::fs::read_to_string(root.join(path)).expect(path);
    let (facts, unread) = oob_check::read_dir(&root.join("data/oob"));
    assert!(unread.is_empty());
    let outputs = derive(
        &format!("{list}.toml"),
        &read(&format!("data/derivation/{list}.toml")),
        &read("data/derivation/rules.toml"),
        &facts,
    )
    .unwrap_or_else(|p| panic!("{p:#?}"));
    assert_eq!(
        outputs.class_csv,
        read(&format!("data/reference/ship_classes_{list}.csv"))
    );
    assert_eq!(
        outputs.sources_csv,
        read(&format!("data/reference/ship_classes_{list}.sources.csv"))
    );
    assert_eq!(
        outputs.ships_csv,
        read(&format!("data/reference/ship_classes_{list}.ships.csv"))
    );
    assert_eq!(
        outputs.aircraft_csv.as_deref(),
        Some(read(&format!("data/reference/aircraft_types_{list}.csv")).as_str())
    );
    assert_eq!(
        outputs.aircraft_sources_csv.as_deref(),
        Some(read(&format!("data/reference/aircraft_types_{list}.sources.csv")).as_str())
    );
}

#[test]
fn the_coral_sea_list_still_derives_exactly_the_files_in_data_reference() {
    assert_air_list_derives_the_files_in_data_reference("coral_sea");
}

#[test]
fn the_midway_list_still_derives_exactly_the_files_in_data_reference() {
    assert_air_list_derives_the_files_in_data_reference("midway");
}

#[test]
fn the_two_seas_list_still_derives_exactly_the_files_in_data_reference() {
    assert_air_list_derives_the_files_in_data_reference("two_seas");
}

#[test]
fn the_savo_island_list_still_derives_exactly_the_files_in_data_reference() {
    let root = Path::new(env!("CARGO_MANIFEST_DIR")).join("../..");
    let read = |path: &str| std::fs::read_to_string(root.join(path)).expect(path);
    let (facts, unread) = oob_check::read_dir(&root.join("data/oob"));
    assert!(unread.is_empty());
    let outputs = derive(
        "savo_island.toml",
        &read("data/derivation/savo_island.toml"),
        &read("data/derivation/rules.toml"),
        &facts,
    )
    .unwrap_or_else(|p| panic!("{p:#?}"));
    assert_eq!(
        outputs.class_csv,
        read("data/reference/ship_classes_savo_island.csv")
    );
    assert_eq!(
        outputs.sources_csv,
        read("data/reference/ship_classes_savo_island.sources.csv")
    );
    assert_eq!(
        outputs.ships_csv,
        read("data/reference/ship_classes_savo_island.ships.csv")
    );
    assert!(outputs.aircraft_csv.is_none());
}

#[test]
fn machine_guns_are_not_counted_and_their_rows_are_not_read() {
    let mut files = air_base();
    // A machine gun in the slot, with a disputed row and a blank count.
    append_lines(
        &mut files,
        "fits.csv",
        &format!(
            "{}\n{}\n",
            weak_fit(fit_row(
                50,
                "ship_class",
                "us-test-class",
                "light_aa",
                "weapon",
                "mg-a",
                "24",
                ("", ""),
                "a",
                "disputed"
            )),
            class_fit(51, "light_aa", "weapon", "mg-a", ""),
        ),
    );
    let outputs = air_ok(&["shp"], &files);
    assert_eq!(class_lines(&outputs), [format!("{BASE_ROW},0,12")]);
    let row = source_of(&outputs, "1000", "anti_aircraft");
    assert!(
        row[5].contains("machine guns not counted: fits.csv:50 fits.csv:51"),
        "{row:?}"
    );
    assert!(!row[4].contains("fits.csv:50"), "{row:?}");
    assert!(!row[5].contains("count not given"), "{row:?}");
}

#[test]
fn a_weapon_of_another_kind_or_unknown_in_an_aa_slot_is_a_problem() {
    let mut files = air_base();
    append_lines(
        &mut files,
        "fits.csv",
        &format!("{}\n", class_fit(50, "light_aa", "weapon", "odd-w", "2")),
    );
    let problems = air_ship(&["shp"], &files).expect_err("a problem");
    assert_one(
        &problems,
        &[
            "shp: unknown-type: anti_aircraft:",
            "`odd-w` has kind `gun`",
            "fits.csv:50",
        ],
    );
}

// Achieved rates of fire (decision 0070).
//
// The class is `us-test-class`: eight guns, a sourced practical rate of 3.5.
// Cases, each worked by hand (shells / (guns x minutes), truncated at the
// sixth place):
//
// | Ship | Shells | Span | Working | Rate |
// | --- | --- | --- | --- | --- |
// | shp | 200 | 10 min, a duration row | 200 / 80 | 2.5 |
// | shp2 | 90 | 2350 to 0010 across midnight, 20 min, two event rows | 90 / 160 | 0.5625 |
// | shp (second battle) | 120 | 10 min | 120 / 80 | 1.5 |
//
// Medians: one case, 2.5. Two cases (even), (0.5625 + 2.5) / 2 = 1.53125.
// Three cases (odd), the middle of 0.5625, 1.5, 2.5 = 1.5.

const OUTCOME_HEADER: &str = "id,engagement,ship,measure,value,as_stated,source,locator,accessed,\
    confidence,basis,standing,note\n";
const EVENT_HEADER: &str = "id,engagement,time,kind,actor,target,means,range_m,bearing_deg,\
    position,value,as_stated,source,locator,accessed,confidence,basis,standing,note\n";

fn outcome(id: u32, engagement: &str, ship: &str, measure: &str, value: &str) -> String {
    format!(
        "{id},{engagement},{ship},{measure},{value},stated,a,{SOURCE_TAIL},low,stated,unconfirmed,a note"
    )
}

fn event(id: u32, time: &str, kind: &str, actor: &str) -> String {
    format!(
        "{id},eng,{time},{kind},{actor},,,,,,,said,a,{SOURCE_TAIL},low,stated,unconfirmed,a note"
    )
}

/// The base set with two engagements, outcome rows 1 to 6 and event rows
/// 10 to 13.
fn fire_base() -> Files {
    let mut files = base();
    files.insert(
        "engagements.csv".to_string(),
        table(
            "id,key,name,date_from,date_to,zone\n",
            &[
                "1000,eng,Eng,1942-08-08,1942-08-09,".to_string(),
                "1001,eng2,Eng 2,1942-08-08,1942-08-09,".to_string(),
            ],
        ),
    );
    files.insert(
        "engagement_outcomes.csv".to_string(),
        table(
            OUTCOME_HEADER,
            &[
                outcome(1, "eng", "shp", "main_rounds_fired", "200"),
                outcome(2, "eng", "shp", "firing_duration_min", "10"),
                outcome(3, "eng", "shp2", "main_rounds_fired", "90"),
                outcome(4, "eng2", "shp", "rounds_fired_in_window", "120"),
                outcome(5, "eng2", "shp", "duration_min", "10"),
                outcome(6, "eng", "shp", "firing_duration_min", "4"),
                outcome(7, "eng", "shp", "main_rounds_fired", "800"),
                outcome(8, "eng", "boat", "main_rounds_fired", "100"),
                outcome(9, "eng", "shp", "hits", "5"),
            ],
        ),
    );
    files.insert(
        "engagement_events.csv".to_string(),
        table(
            EVENT_HEADER,
            &[
                event(10, "1942-08-08T23:50", "open_fire", "shp2"),
                event(11, "1942-08-09T00:10", "cease_fire", "shp2"),
                event(12, "1942-08-08T23:50", "open_fire", "shp2"),
                event(13, "1942-08-08T23:52", "check_fire", "shp2"),
            ],
        ),
    );
    files
}

const BLOCK: &str = "[fire_rate]\nmin_span_minutes = 5\n";

fn case(kind: &str, ship: &str, class: &str, engagement: &str, rows: &str) -> String {
    format!(
        "[[fire_rate.case]]\nkind = \"{kind}\"\nship = \"{ship}\"\nclass = \"{class}\"\n\
         engagement = \"{engagement}\"\n{rows}\nreason = \"a reason\"\nagreed = \"2026-11-13\"\n"
    )
}

fn case_one() -> String {
    case(
        "salvo",
        "shp",
        "us-test-class",
        "eng",
        "shells_row = 1\nspan_row = 2",
    )
}

fn case_two() -> String {
    case(
        "salvo",
        "shp2",
        "us-test-class",
        "eng",
        "shells_row = 3\nspan_from_event = 10\nspan_to_event = 11",
    )
}

fn case_three() -> String {
    case(
        "salvo",
        "shp",
        "us-test-class",
        "eng2",
        "shells_row = 4\nspan_row = 5",
    )
}

fn with_block(parts: &[String]) -> String {
    format!("{RULES}{BLOCK}{}", parts.join("\n"))
}

fn rate_of(ships: &[&str], rules: &str, files: &Files) -> String {
    let outputs = derive_with_rules(ships, &[], rules, files)
        .unwrap_or_else(|problems| panic!("{problems:#?}"));
    // gun_rounds_per_min is column 9 of the class row.
    records(&outputs.class_csv)[0][9].clone()
}

#[track_caller]
fn rule_fails(rules: &str, files: &Files) -> Vec<String> {
    derive_with_rules(&["shp"], &[], rules, files).expect_err("problems expected")
}

#[test]
fn without_a_fire_rate_block_the_sourced_rate_stands() {
    let files = fire_base();
    assert_eq!(rate_of(&["shp"], RULES, &files), "3.5");
    let outputs = derive_with_rules(&["shp"], &[], RULES, &files).expect("derives");
    assert!(!outputs.class_csv.contains("Achieved rates"));
}

#[test]
fn the_lesser_of_the_sourced_and_the_achieved_rate_is_the_figure() {
    // One case, odd: 2.5 against a sourced 3.5.
    let files = fire_base();
    let rules = with_block(&[case_one()]);
    assert_eq!(rate_of(&["shp"], &rules, &files), "2.5");
    let outputs = derive_with_rules(&["shp"], &[], &rules, &files).expect("derives");
    let row = source_of(&outputs, "1000", "gun_rounds_per_min");
    assert!(
        row[5].contains(
            "rate in action (decision 0070): the lesser of the sourced rate 3.5 and the achieved rate 2.5 of kind salvo, the median of 1 case"
        ),
        "{row:?}"
    );
    for cite in [
        "engagement_outcomes.csv:1",
        "engagement_outcomes.csv:2",
        "fits.csv:1",
    ] {
        assert!(row[4].contains(cite), "{cite} in {row:?}");
    }
    // The class CSV's header states the cases.
    let header = comments(&outputs.class_csv);
    assert!(header.contains("# Achieved rates of fire (decision 0070):"));
    assert!(header.contains("#   salvo: median 2.5 of 1 case"));
    assert!(header.contains("#   destroyer: no case: the sourced rate is kept"));
    assert!(header.contains("shp (eng), salvo: 200 / (8 x 10) = 2.5"));
}

#[test]
fn a_sourced_rate_below_the_achieved_rate_is_kept() {
    // 800 / 80 = 10 against a sourced 3.5.
    let files = fire_base();
    let rules = with_block(&[case(
        "salvo",
        "shp",
        "us-test-class",
        "eng",
        "shells_row = 7\nspan_row = 2",
    )]);
    assert_eq!(rate_of(&["shp"], &rules, &files), "3.5");
}

#[test]
fn an_even_number_of_cases_gives_the_mean_of_the_middle_two() {
    // 2.5 and 0.5625: (0.5625 + 2.5) / 2 = 1.53125. The second case's span
    // is two event rows, 2350 to 0010 across midnight: 20 minutes.
    let files = fire_base();
    let rules = with_block(&[case_one(), case_two()]);
    assert_eq!(rate_of(&["shp"], &rules, &files), "1.53125");
    let outputs = derive_with_rules(&["shp"], &[], &rules, &files).expect("derives");
    assert!(comments(&outputs.class_csv).contains("shp2 (eng), salvo: 90 / (8 x 20) = 0.5625"));
}

#[test]
fn an_odd_number_of_cases_gives_the_middle_one() {
    let files = fire_base();
    let rules = with_block(&[case_one(), case_two(), case_three()]);
    assert_eq!(rate_of(&["shp"], &rules, &files), "1.5");
}

#[test]
fn a_span_under_the_minimum_is_a_problem() {
    let files = fire_base();
    let rules = with_block(&[case(
        "salvo",
        "shp",
        "us-test-class",
        "eng",
        "shells_row = 1\nspan_row = 6",
    )]);
    let problems = rule_fails(&rules, &files);
    assert_one(
        &problems,
        &[
            "rules: rules: fire_rate case shp (eng)",
            "4 minutes, under min_span_minutes 5",
        ],
    );
    // Events two minutes apart.
    let rules = with_block(&[case(
        "salvo",
        "shp2",
        "us-test-class",
        "eng",
        "shells_row = 3\nspan_from_event = 12\nspan_to_event = 13",
    )]);
    assert_one(
        &rule_fails(&rules, &files),
        &["2 minutes, under min_span_minutes 5"],
    );
}

#[test]
fn a_ship_whose_class_differs_from_the_case_is_a_problem() {
    let files = fire_base();
    // `boat` is of jp-boat-class in ships.csv.
    let rules = with_block(&[case(
        "salvo",
        "boat",
        "us-test-class",
        "eng",
        "shells_row = 8\nspan_row = 2",
    )]);
    let problems = rule_fails(&rules, &files);
    assert!(
        problems.iter().any(|p| p
            .contains("ship `boat` is of class `jp-boat-class` in ships.csv, not `us-test-class`")),
        "{problems:#?}"
    );
}

#[test]
fn a_case_that_does_not_match_its_rows_is_a_problem() {
    let files = fire_base();
    // Shells row of another ship; a measure that is not a count of shells;
    // a span row of another engagement; two spans at once; none.
    for (rows, want) in [
        (
            "shells_row = 3\nspan_row = 2",
            "shells row 3 is about `shp2`",
        ),
        ("shells_row = 9\nspan_row = 2", "has measure `hits`"),
        (
            "shells_row = 1\nspan_row = 5",
            "span row 5 is about `shp` in `eng2`",
        ),
        (
            "shells_row = 1\nspan_row = 1",
            "span row 1 has measure `main_rounds_fired`",
        ),
        (
            "shells_row = 99\nspan_row = 2",
            "shells row 99 is not a row",
        ),
        (
            "shells_row = 1\nspan_row = 2\nspan_from_event = 10\nspan_to_event = 11",
            "exactly one span",
        ),
        ("shells_row = 1", "exactly one span"),
        (
            "shells_row = 1\nspan_from_event = 11\nspan_to_event = 10",
            "has actor `shp2`, not `shp`",
        ),
    ] {
        let rules = with_block(&[case("salvo", "shp", "us-test-class", "eng", rows)]);
        let problems = rule_fails(&rules, &files);
        assert!(
            problems.iter().any(|p| p.contains(want)),
            "`{want}` in {problems:#?}"
        );
    }
}

#[test]
fn a_class_with_no_kind_or_no_case_keeps_its_sourced_rate() {
    // The only case is a destroyer's: the cruiser class has a salvo kind
    // with no case, so its sourced rate stands.
    let files = fire_base();
    let rules = with_block(&[case(
        "destroyer",
        "shp",
        "us-test-class",
        "eng",
        "shells_row = 1\nspan_row = 2",
    )]);
    assert_eq!(rate_of(&["shp"], &rules, &files), "3.5");
}

#[test]
fn a_continuous_class_takes_the_continuous_median() {
    let files = fire_base();
    let rules = with_block(&[
        case(
            "continuous",
            "shp",
            "us-test-class",
            "eng",
            "shells_row = 1\nspan_row = 2",
        ),
        case(
            "salvo",
            "shp2",
            "us-test-class",
            "eng",
            "shells_row = 3\nspan_from_event = 10\nspan_to_event = 11",
        ),
        "[[fire_rate.continuous]]\nclass = \"us-test-class\"\nrows = [1]\n\
         reason = \"a reason\"\nagreed = \"2026-11-13\"\n"
            .to_string(),
    ]);
    // Continuous 2.5, not the salvo 0.5625.
    assert_eq!(rate_of(&["shp"], &rules, &files), "2.5");
    let outputs = derive_with_rules(&["shp"], &[], &rules, &files).expect("derives");
    assert!(comments(&outputs.class_csv)
        .contains("#   continuous class us-test-class: rows engagement_outcomes.csv:1"));
}

#[test]
fn a_continuous_row_that_is_not_an_outcome_row_is_a_problem() {
    let files = fire_base();
    let rules = with_block(&[
        case_one(),
        "[[fire_rate.continuous]]\nclass = \"us-test-class\"\nrows = [99]\n\
         reason = \"a reason\"\nagreed = \"2026-11-13\"\n"
            .to_string(),
    ]);
    assert_one(
        &rule_fails(&rules, &files),
        &["row 99 is not a row of engagement_outcomes.csv"],
    );
}

fn no_sourced(row: u32) -> String {
    format!(
        "[[fire_rate.no_sourced_rate]]\nclass = \"us-test-class\"\nrow = {row}\n\
         reason = \"a reason\"\nagreed = \"2026-11-13\"\n"
    )
}

#[test]
fn a_class_with_no_sourced_rate_takes_the_achieved_rate_even_above_it() {
    // 800 / 80 = 10, above the sourced 3.5, which is not read: weapon_facts
    // row 2 is the gun's practical rate.
    let files = fire_base();
    let rules = with_block(&[
        case(
            "salvo",
            "shp",
            "us-test-class",
            "eng",
            "shells_row = 7\nspan_row = 2",
        ),
        no_sourced(2),
    ]);
    assert_eq!(rate_of(&["shp"], &rules, &files), "10");
    let outputs = derive_with_rules(&["shp"], &[], &rules, &files).expect("derives");
    let row = source_of(&outputs, "1000", "gun_rounds_per_min");
    assert!(
        row[5].contains("no sourced rate (weapon_facts.csv row 2 not read for this class); the achieved rate 10 of kind salvo, the median of 1 case"),
        "{row:?}"
    );
}

#[test]
fn a_no_sourced_rate_row_that_is_not_the_weapons_is_a_problem() {
    // Row 3 is the torpedo's warhead.
    let files = fire_base();
    let rules = with_block(&[case_one(), no_sourced(3)]);
    assert_one(
        &rule_fails(&rules, &files),
        &[
            "shp: exception:",
            "names weapon_facts.csv row 3",
            "not a row of weapon gun",
        ],
    );
}

#[test]
fn a_weapon_with_no_practical_rate_takes_the_achieved_rate() {
    let mut files = fire_base();
    remove_row(&mut files, "weapon_facts.csv", 2);
    remove_row(&mut files, "weapon_facts.csv", 6);
    let rules = with_block(&[case_one()]);
    assert_eq!(rate_of(&["shp"], &rules, &files), "2.5");
    // Without the block it is still a missing rate.
    assert_one(&fails(&["shp"], &files), &["missing"]);
}

// The search radius of an aircraft type (decision 0075).
//
// Test type `dive-a`: range_normal_nm 528 (fact 4), so its strike radius is
// 528 x 0.333333 = 175.999824, down to 175, as in the tests above.

const SEARCH_BLOCK: &str = "\n[search_radius]\ndivisor_of_scouting_range = 3\n";

fn search_exception(entity: &str, fact: &str, row: u32) -> String {
    format!(
        "\n[[search_radius.exception]]\nentity = \"{entity}\"\nfact = \"{fact}\"\nrow = {row}\n\
         reason = \"The architect judged it\"\nagreed = \"2026-11-13\"\n"
    )
}

/// The air base with the two attributes the search radius reads declared.
fn search_base() -> Files {
    let mut files = air_base();
    append_lines(
        &mut files,
        "attributes.csv",
        "range_max_nm,aircraft_type,integer,one\nscouting_radius_nm,aircraft_type,integer,one\n",
    );
    files
}

fn add_fact(files: &mut Files, line: String) {
    append_lines(files, "aircraft_type_facts.csv", &format!("{line}\n"));
}

/// A range_max_nm row for dive-a that cannot be read without an exception.
fn weak_range(id: u32, value: &str) -> String {
    fact_row(
        id,
        "dive-a",
        "range_max_nm",
        value,
        "",
        "",
        "low",
        "disputed",
    )
}

fn search_of(rules_tail: &str, files: &Files) -> Result<Outputs, Vec<String>> {
    derive_text(
        &plane_list(&[("dive-a", Some("bomb-a"))]),
        &air_rules(&format!("{SEARCH_BLOCK}{rules_tail}")),
        files,
    )
}

#[test]
fn a_preferred_maximum_range_gives_a_third_of_it_as_the_search_radius() {
    // Hand calculation. range_max_nm 1,200 is preferred, the only row, so it
    // is read: 1200 / 3 = 400 exactly. The strike radius is not touched:
    // 528 x 0.333333 = 175.999824, down to 175.
    let mut files = search_base();
    add_fact(&mut files, fact(500, "dive-a", "range_max_nm", "1200"));
    let outputs = search_of("", &files).unwrap_or_else(|p| panic!("{p:#?}"));
    assert_eq!(
        aircraft_lines(&outputs)[1],
        "2000,Dive A,bomber,400,20,175,bomb,41.666666,1,1"
    );
    let search = plane_source(&outputs, "2000", "search_range_nm");
    assert!(search[3].contains("decision 0075"), "{search:?}");
    assert_eq!(search[4], "aircraft_type_facts.csv:500");
    assert!(search[5].contains("1200 / 3 = 400"), "{search:?}");
    assert!(!search[5].contains("exception"), "{search:?}");
    // The strike radius keeps its own rule and its own row.
    let strike = plane_source(&outputs, "2000", "strike_range_nm");
    assert_eq!(strike[4], "aircraft_type_facts.csv:4");
    assert!(outputs.search_not_settled.is_empty());
    let header = comments(outputs.aircraft_csv.as_ref().unwrap());
    assert!(
        header.contains("Search radius exceptions used (decision 0075): none"),
        "{header}"
    );
}

#[test]
fn a_sourced_scouting_radius_is_read_before_a_third_of_the_range() {
    // scouting_radius_nm 333 is preferred and read as it is; the range
    // 1200 / 3 = 400 is not used.
    let mut files = search_base();
    add_fact(&mut files, fact(500, "dive-a", "range_max_nm", "1200"));
    add_fact(&mut files, fact(501, "dive-a", "scouting_radius_nm", "333"));
    let outputs = search_of("", &files).unwrap_or_else(|p| panic!("{p:#?}"));
    assert_eq!(
        aircraft_lines(&outputs)[1],
        "2000,Dive A,bomber,333,20,175,bomb,41.666666,1,1"
    );
    assert_eq!(
        plane_source(&outputs, "2000", "search_range_nm")[4],
        "aircraft_type_facts.csv:501"
    );
}

#[test]
fn a_range_row_that_is_not_preferred_is_read_only_by_a_search_radius_exception() {
    // Row 500 (1,200, unconfirmed) cannot be read: the search radius is not
    // settled and the strike radius 175 is kept, and the run still succeeds.
    let mut files = search_base();
    add_fact(&mut files, weak_range(500, "1200"));
    let outputs = search_of("", &files).unwrap_or_else(|p| panic!("{p:#?}"));
    assert_eq!(
        aircraft_lines(&outputs)[1],
        "2000,Dive A,bomber,175,20,175,bomb,41.666666,1,1"
    );
    // An exception of the top-level list for another fact does not count.
    let other = exception_text("dive-a", "pilot_armour", 5);
    let outputs = search_of(&other, &files).unwrap_or_else(|p| panic!("{p:#?}"));
    assert_eq!(
        aircraft_lines(&outputs)[1],
        "2000,Dive A,bomber,175,20,175,bomb,41.666666,1,1"
    );
    // A search_radius exception names it: 1200 / 3 = 400.
    let named = search_exception("dive-a", "range_max_nm", 500);
    let outputs = search_of(&named, &files).unwrap_or_else(|p| panic!("{p:#?}"));
    assert_eq!(
        aircraft_lines(&outputs)[1],
        "2000,Dive A,bomber,400,20,175,bomb,41.666666,1,1"
    );
    let search = plane_source(&outputs, "2000", "search_range_nm");
    assert_eq!(search[4], "aircraft_type_facts.csv:500");
    assert!(search[5].contains("rests on an exception"), "{search:?}");
    let header = comments(outputs.aircraft_csv.as_ref().unwrap());
    assert!(
        header.contains("dive-a range_max_nm: aircraft_type_facts.csv row 500 (disputed)"),
        "{header}"
    );
    // The strike radius did not use it, and it is not listed as an
    // ordinary exception.
    let strike = plane_source(&outputs, "2000", "strike_range_nm");
    assert_eq!(strike[4], "aircraft_type_facts.csv:4");
    assert!(!strike[5].contains("exception"), "{strike:?}");
    assert!(
        header.contains("Exceptions used (decision 0020, 3 and 0029, 5): none"),
        "{header}"
    );
}

#[test]
fn a_top_level_exception_for_the_range_is_read_by_the_search_radius_too() {
    let mut files = search_base();
    add_fact(&mut files, weak_range(500, "1200"));
    let top = exception_text("dive-a", "range_max_nm", 500);
    let outputs = search_of(&top, &files).unwrap_or_else(|p| panic!("{p:#?}"));
    assert_eq!(
        aircraft_lines(&outputs)[1],
        "2000,Dive A,bomber,400,20,175,bomb,41.666666,1,1"
    );
    let header = comments(outputs.aircraft_csv.as_ref().unwrap());
    assert!(
        header.contains("dive-a range_max_nm: aircraft_type_facts.csv row 500 (disputed)"),
        "{header}"
    );
}

#[test]
fn ranges_that_disagree_with_nothing_to_settle_them_keep_the_strike_radius_and_say_so() {
    // Rows 500 (1,200) and 501 (1,100), neither preferred, no exception:
    // not settled, the strike radius 175 is the search radius, the run
    // succeeds, and the type is listed.
    let mut files = search_base();
    add_fact(&mut files, weak_range(500, "1200"));
    add_fact(&mut files, weak_range(501, "1100"));
    let outputs = search_of("", &files).unwrap_or_else(|p| panic!("{p:#?}"));
    assert_eq!(
        aircraft_lines(&outputs)[1],
        "2000,Dive A,bomber,175,20,175,bomb,41.666666,1,1"
    );
    let search = plane_source(&outputs, "2000", "search_range_nm");
    assert!(
        search[3].starts_with("search radius not settled: "),
        "{search:?}"
    );
    assert!(
        search[3].ends_with("; the strike radius is kept (decision 0075)"),
        "{search:?}"
    );
    assert!(
        search[5].contains("search radius not settled"),
        "{search:?}"
    );
    assert_eq!(outputs.search_not_settled.len(), 1);
    assert!(
        outputs.search_not_settled[0].starts_with("dive-a: "),
        "{:?}",
        outputs.search_not_settled
    );
    let header = comments(outputs.aircraft_csv.as_ref().unwrap());
    assert!(
        header.contains("Search radius not settled (the strike radius is kept):\n#   dive-a: "),
        "{header}"
    );
}

#[test]
fn a_type_with_no_range_row_at_all_keeps_the_strike_radius_and_is_listed() {
    let outputs = search_of("", &search_base()).unwrap_or_else(|p| panic!("{p:#?}"));
    assert_eq!(
        aircraft_lines(&outputs)[1],
        "2000,Dive A,bomber,175,20,175,bomb,41.666666,1,1"
    );
    assert_eq!(outputs.search_not_settled.len(), 1);
    assert!(
        outputs.search_not_settled[0].contains("no rows in the facts"),
        "{:?}",
        outputs.search_not_settled
    );
}

#[test]
fn without_the_search_radius_block_the_search_range_is_the_strike_radius() {
    // A readable maximum range is there, but the rules file has no
    // [search_radius] block, so nothing reads it: search = strike = 175, no
    // search lines in the header, nothing listed. (The test of the aircraft
    // file above, with no such row, covers the same for every older rules
    // file.)
    let mut files = search_base();
    add_fact(&mut files, fact(500, "dive-a", "range_max_nm", "1200"));
    let outputs = derive_text(
        &plane_list(&[("dive-a", Some("bomb-a"))]),
        &air_rules(""),
        &files,
    )
    .unwrap_or_else(|p| panic!("{p:#?}"));
    assert_eq!(
        aircraft_lines(&outputs)[1],
        "2000,Dive A,bomber,175,20,175,bomb,41.666666,1,1"
    );
    assert!(outputs.search_not_settled.is_empty());
    let header = comments(outputs.aircraft_csv.as_ref().unwrap());
    assert!(!header.contains("0075"), "{header}");
}

#[test]
fn a_search_radius_exception_must_name_a_real_row_of_the_entity_and_fact() {
    let mut files = search_base();
    add_fact(&mut files, weak_range(500, "1200"));
    // No such row.
    let problems =
        search_of(&search_exception("dive-a", "range_max_nm", 999), &files).expect_err("a problem");
    assert_one(&problems, &["rules: exception: range_max_nm:", "row 999"]);
    // Row 5 exists, but it is a pilot_armour row.
    let problems =
        search_of(&search_exception("dive-a", "range_max_nm", 5), &files).expect_err("a problem");
    assert_one(&problems, &["rules: exception: range_max_nm:", "row 5"]);
    // Row 500 exists but for another type.
    let problems = search_of(
        &search_exception("torp-a-plane", "range_max_nm", 500),
        &files,
    )
    .expect_err("a problem");
    assert_one(&problems, &["rules: exception: range_max_nm:", "row 500"]);
}

#[test]
fn the_search_radius_divisor_must_be_a_whole_number_above_zero() {
    for bad in ["0", "\"3\"", "3.0"] {
        let rules = air_rules(&format!(
            "\n[search_radius]\ndivisor_of_scouting_range = {bad}\n"
        ));
        let problems = derive_text(
            &plane_list(&[("dive-a", Some("bomb-a"))]),
            &rules,
            &search_base(),
        )
        .expect_err("a problem");
        assert!(
            problems
                .iter()
                .any(|p| p.contains("divisor_of_scouting_range")),
            "{bad}: {problems:#?}"
        );
    }
}

// Decision 0077: which radar sets give the radar figure. The expected values
// are the architect's hand derivation in that record ("The hand derivation").

/// The sets of the base data: radar-a has a display of "PPI and A-scope"
/// (sensor_facts row 1), radar-b "A-scope" (row 2), radar-d "A-scope and
/// PPI" (row 3), radar-c no display row. Each case replaces the base ship's
/// fit (row 3) and gives the figure and the note.
fn radar_case(
    slot: &str,
    item: &str,
    count: &str,
    assumed: &[&str],
) -> Result<Outputs, Vec<String>> {
    let mut files = base();
    replace_row(
        &mut files,
        "fits.csv",
        3,
        class_fit(3, slot, "sensor", item, count),
    );
    derive_with_rules(&["shp"], assumed, RULES, &files)
}

#[track_caller]
fn radar_figure(outputs: &Outputs) -> String {
    source_of(outputs, "1000", "radar")[2].clone()
}

const NOT_COUNTED: &str = "Radar sets not counted, no row gives their display (decision 0077, 3):";

#[test]
fn made_case_a_surface_set_with_a_ppi_display_counts() {
    let outputs = radar_case("surface_search_radar", "radar-a", "1", &[]).expect("derives");
    assert_eq!(radar_figure(&outputs), "1");
    assert!(class_lines(&outputs)[0].ends_with(",400,1"));
    // The display row is cited beside the fit.
    assert_eq!(
        source_of(&outputs, "1000", "radar")[4],
        "fits.csv:3 sensor_facts.csv:1"
    );
    assert_eq!(source_of(&outputs, "1000", "radar")[5], "");
}

#[test]
fn made_case_the_same_set_at_count_zero_does_not() {
    // A count of 0 of a specific set says only that it was absent: with
    // nothing else on record the radar is unknown, so it is refused without
    // the list's assumption and 0 with it; and a second slot at 0 says none.
    let problems = radar_case("surface_search_radar", "radar-a", "0", &[]).expect_err("unknown");
    assert_one(&problems, &["shp: radar-unknown: radar:", "radar-a x 0"]);
    let outputs = radar_case("surface_search_radar", "radar-a", "0", &["shp"]).expect("derives");
    assert_eq!(radar_figure(&outputs), "0");
    let mut files = base();
    replace_row(
        &mut files,
        "fits.csv",
        3,
        class_fit(3, "surface_search_radar", "sensor", "radar-a", "0"),
    );
    add_row(
        &mut files,
        "fits.csv",
        class_fit(10, "air_search_radar", "sensor", "radar-a", "0"),
    );
    let outputs = derives(&["shp"], &files);
    assert_eq!(radar_figure(&outputs), "0");
    assert!(!comments(&outputs.class_csv).contains("shp: "));
}

#[test]
fn made_case_a_surface_set_with_an_a_scope_only_gives_0_with_no_note() {
    let outputs = radar_case("surface_search_radar", "radar-b", "1", &[]).expect("derives");
    assert_eq!(radar_figure(&outputs), "0");
    assert!(class_lines(&outputs)[0].ends_with(",400,0"));
    assert_eq!(source_of(&outputs, "1000", "radar")[5], "");
    assert!(comments(&outputs.class_csv).contains(&format!("{NOT_COUNTED} none")));
}

#[test]
fn made_case_a_surface_set_with_no_display_row_gives_0_and_is_named() {
    let outputs = radar_case("surface_search_radar", "radar-c", "1", &[]).expect("derives");
    assert_eq!(radar_figure(&outputs), "0");
    assert!(class_lines(&outputs)[0].ends_with(",400,0"));
    let header = comments(&outputs.class_csv);
    assert!(
        header.contains(&format!("{NOT_COUNTED}\n#   shp: radar-c (fits.csv:3)")),
        "{header}"
    );
    assert_eq!(
        source_of(&outputs, "1000", "radar")[5],
        "not counted: no row gives the display of radar-c (fits.csv:3) (decision 0077)"
    );
}

#[test]
fn made_case_an_air_search_set_with_a_ppi_display_and_no_surface_fit_gives_0() {
    let outputs = radar_case("air_search_radar", "radar-d", "1", &[]).expect("derives");
    assert_eq!(radar_figure(&outputs), "0");
    assert!(class_lines(&outputs)[0].ends_with(",400,0"));
    // A radar fit is on record, so this is no assumption and no gap.
    let header = comments(&outputs.class_csv);
    assert!(header.contains("Radar assumptions used (decision 0019, 5): none"));
    assert!(header.contains(&format!("{NOT_COUNTED} none")));
}

#[test]
fn made_case_the_no_radar_stand_in_at_count_zero_gives_0() {
    let outputs = radar_case("surface_search_radar", "jp-radar-any", "0", &[]).expect("derives");
    assert_eq!(radar_figure(&outputs), "0");
    assert_eq!(source_of(&outputs, "1000", "radar")[4], "fits.csv:3");
}

#[test]
fn made_case_no_radar_fit_at_all_is_0_under_the_assumption_and_refused_without_it() {
    let mut files = base();
    remove_row(&mut files, "fits.csv", 3);
    let outputs = derive_with_rules(&["shp"], &["shp"], RULES, &files).expect("derives");
    assert_eq!(radar_figure(&outputs), "0");
    assert!(comments(&outputs.class_csv)
        .contains("shp: radar unknown in the facts, treated as not fitted"));
    assert_eq!(
        source_of(&outputs, "1000", "radar")[5],
        "radar assumed none for shp"
    );
    let problems = fails(&["shp"], &files);
    assert_one(&problems, &["shp: radar-unknown: radar:"]);
}

#[test]
fn a_display_row_that_is_not_preferred_is_not_read_and_the_set_is_named() {
    let mut files = base();
    replace_row(
        &mut files,
        "sensor_facts.csv",
        1,
        fact_row(
            1,
            "radar-a",
            "display",
            "PPI and A-scope",
            "",
            "",
            "low",
            "unconfirmed",
        ),
    );
    let outputs = derives(&["shp"], &files);
    assert_eq!(radar_figure(&outputs), "0");
    assert!(comments(&outputs.class_csv).contains("shp: radar-a (fits.csv:3)"));
}

/// Decision 0077, "Savo Island": every class of the real list, worked by
/// the architect. The ship, the radar figure, and whether the tool names a
/// set as not counted for it.
#[test]
fn savo_island_every_class_has_radar_0_and_two_sets_are_named() {
    let root = Path::new(env!("CARGO_MANIFEST_DIR")).join("../..");
    let read = |path: &str| std::fs::read_to_string(root.join(path)).expect(path);
    let (facts, unread) = oob_check::read_dir(&root.join("data/oob"));
    assert!(unread.is_empty());
    let outputs = derive(
        "savo_island.toml",
        &read("data/derivation/savo_island.toml"),
        &read("data/derivation/rules.toml"),
        &facts,
    )
    .unwrap_or_else(|p| panic!("{p:#?}"));
    let class_of: BTreeMap<String, String> = records(&outputs.ships_csv)
        .into_iter()
        .map(|r| (r[0].clone(), r[1].clone()))
        .collect();
    let radar_of: BTreeMap<String, String> = records(&outputs.class_csv)
        .into_iter()
        .map(|r| (r[0].clone(), r.last().expect("a figure").clone()))
        .collect();
    // Canberra (County, Kent subclass): Type 271, no display row.
    // Astoria, Quincy (New Orleans): no surface set read. Chicago
    // (Northampton): a set of type not stated. Blue, Ralph Talbot (Bagley):
    // an air-search SC. Bagley, Patterson, Helm, Jarvis (Bagley), Wilson
    // (Benham) and Vincennes (New Orleans): the list's assumption. The
    // Japanese: the stand-in for no radar.
    let ships = [
        "chokai",
        "aoba",
        "kako",
        "kinugasa",
        "furutaka",
        "tenryu",
        "yubari",
        "yunagi",
        "hmas-canberra",
        "ca-29-chicago",
        "dd-386-bagley",
        "dd-392-patterson",
        "ca-44-vincennes",
        "ca-39-quincy",
        "ca-34-astoria",
        "dd-388-helm",
        "dd-408-wilson",
        "dd-387-blue",
        "dd-390-ralph-talbot",
        "dd-393-jarvis",
    ];
    for ship in ships {
        let class = &class_of[ship];
        assert_eq!(radar_of[class], "0", "{ship}");
    }
    assert_eq!(class_of.len(), ships.len());
    assert!(
        radar_of.values().all(|v| v == "0"),
        "every class of the list has radar 0: {radar_of:?}"
    );
    let header = comments(&outputs.class_csv);
    assert!(
        header.contains(&format!(
            "{NOT_COUNTED}\n#   hmas-canberra: uk-type271-radar (fits.csv:102)\n#   ca-29-chicago: us-radar-type-unstated (fits.csv:291)\n"
        )),
        "{header}"
    );
    // The assumption is used for these six and for no others.
    for ship in [
        "dd-386-bagley",
        "dd-392-patterson",
        "dd-388-helm",
        "dd-408-wilson",
        "dd-393-jarvis",
        "ca-44-vincennes",
    ] {
        assert!(
            header.contains(&format!(
                "{ship}: radar unknown in the facts, treated as not fitted"
            )),
            "{ship}"
        );
    }
    assert_eq!(header.matches("radar unknown in the facts").count(), 6);
    // The two classes whose set is not counted say so in the sources file,
    // and no other class does.
    let noted: Vec<String> = records(&outputs.sources_csv)
        .into_iter()
        .filter(|r| r[1] == "radar" && r[5].contains("not counted"))
        .map(|r| r[5].clone())
        .collect();
    assert_eq!(
        noted,
        [
            "not counted: no row gives the display of uk-type271-radar (fits.csv:102) (decision 0077)",
            "not counted: no row gives the display of us-radar-type-unstated (fits.csv:291) (decision 0077)",
        ]
    );
}

// Decision 0077 (as built): class rows are pinned by id in the list file.

/// The made list with `class_ids` as given (an inline table, or nothing).
fn pinned_list(ships: &[&str], class_ids: &str) -> String {
    list(ships, &[]).replace(&pins(ships), class_ids)
}

fn pinned(ships: &[&str], class_ids: &str, files: &Files) -> Result<Outputs, Vec<String>> {
    derive_text(&pinned_list(ships, class_ids), RULES, files)
}

#[test]
fn a_list_that_generates_class_files_without_a_class_ids_table_is_refused() {
    let problems = pinned(&["shp"], "", &base()).expect_err("refused");
    assert_one(&problems, &["list: list: class_ids:", "required"]);
}

#[test]
fn ships_pinned_to_one_id_with_different_figures_are_refused_naming_the_figure() {
    let mut files = base();
    add_row(
        &mut files,
        "fits.csv",
        ship_fit(10, "shp2", "main_battery", "weapon", "gun", "9"),
    );
    let problems = pinned(
        &["shp", "shp2"],
        "class_ids = { \"1000\" = [\"shp\", \"shp2\"] }\n",
        &files,
    )
    .expect_err("refused");
    assert_one(
        &problems,
        &[
            "shp2: list: main_guns:",
            "class id 1000",
            "shp has main_guns 8",
            "shp2 has 9",
        ],
    );
}

#[test]
fn a_ship_of_the_list_with_no_pinned_id_is_refused() {
    let problems = pinned(
        &["shp", "shp2"],
        "class_ids = { \"1000\" = [\"shp\"] }\n",
        &base(),
    )
    .expect_err("refused");
    assert_one(
        &problems,
        &["class_ids:", "ship `shp2` has no class id pinned"],
    );
}

#[test]
fn a_pinned_ship_that_is_not_in_the_list_is_refused() {
    let problems = pinned(
        &["shp"],
        "class_ids = { \"1000\" = [\"shp\", \"shp2\"] }\n",
        &base(),
    )
    .expect_err("refused");
    assert_one(&problems, &["class_ids:", "`shp2`", "is not in ships"]);
}

#[test]
fn an_id_pinned_twice_is_refused() {
    let problems = pinned(
        &["shp", "shp2"],
        "class_ids = { \"1000\" = [\"shp\"], \"01000\" = [\"shp2\"] }\n",
        &base(),
    )
    .expect_err("refused");
    assert_one(&problems, &["class_ids:", "class id 1000 is pinned twice"]);
}

#[test]
fn a_ship_pinned_twice_is_refused() {
    let problems = pinned(
        &["shp"],
        "class_ids = { \"1000\" = [\"shp\"], \"1001\" = [\"shp\"] }\n",
        &base(),
    )
    .expect_err("refused");
    assert_one(&problems, &["class_ids:", "ship `shp` is pinned twice"]);
}

#[test]
fn a_pinned_id_below_first_class_id_is_refused() {
    let problems =
        pinned(&["shp"], "class_ids = { \"999\" = [\"shp\"] }\n", &base()).expect_err("refused");
    assert_one(&problems, &["class_ids:", "below first_class_id 1000"]);
}

#[test]
fn two_rows_of_one_class_with_equal_figures_stay_two_rows_named_by_their_ships() {
    let ids = "class_ids = { \"1000\" = [\"shp\"], \"1005\" = [\"shp2\"] }\n";
    let outputs = pinned(&["shp", "shp2"], ids, &base()).expect("derives");
    let lines = class_lines(&outputs);
    assert_eq!(
        lines,
        [
            BASE_ROW.replace("Test class", "Test class (Shp)"),
            BASE_ROW
                .replace("Test class", "Test class (Shp 2)")
                .replace("1000,", "1005,"),
        ]
    );
    assert_eq!(
        records(&outputs.ships_csv),
        [
            ["shp", "1000", "Test class (Shp)"],
            ["shp2", "1005", "Test class (Shp 2)"],
        ]
    );
}

/// Decision 0077: every ship of the two lists keeps the class id it had on
/// main before the lists pinned them. The ids are written here, from
/// `origin/main:data/reference/ship_classes_*.ships.csv`, not read from a
/// generated file.
#[test]
fn every_ship_of_the_savo_island_and_eastern_solomons_lists_keeps_its_id() {
    let savo: &[(&str, u32)] = &[
        ("chokai", 1003),
        ("aoba", 1000),
        ("kako", 1001),
        ("kinugasa", 1000),
        ("furutaka", 1001),
        ("tenryu", 1004),
        ("yubari", 1005),
        ("yunagi", 1002),
        ("hmas-canberra", 1006),
        ("ca-29-chicago", 1012),
        ("dd-386-bagley", 1007),
        ("dd-392-patterson", 1007),
        ("ca-44-vincennes", 1010),
        ("ca-39-quincy", 1011),
        ("ca-34-astoria", 1011),
        ("dd-388-helm", 1007),
        ("dd-408-wilson", 1009),
        ("dd-387-blue", 1008),
        ("dd-390-ralph-talbot", 1008),
        ("dd-393-jarvis", 1007),
    ];
    let eastern: &[(&str, u32)] = &[
        ("cv-3-saratoga", 2015),
        ("ca-32-new-orleans", 2016),
        ("ca-36-minneapolis", 2016),
        ("dd-348-farragut", 2012),
        ("dd-351-macdonough", 2012),
        ("dd-352-worden", 2012),
        ("dd-353-dale", 2012),
        ("dd-360-phelps", 2018),
        ("cv-6-enterprise", 2020),
        ("bb-55-north-carolina", 2017),
        ("ca-33-portland", 2019),
        ("cl-51-atlanta", 2010),
        ("dd-363-balch", 2018),
        ("dd-397-benham", 2011),
        ("dd-398-ellet", 2011),
        ("dd-401-maury", 2014),
        ("dd-435-grayson", 2013),
        ("dd-436-monssen", 2013),
        ("shokaku", 2007),
        ("zuikaku", 2006),
        ("chikuma", 2008),
        ("hiei", 2002),
        ("kirishima", 2002),
        ("kumano", 2003),
        ("suzuya", 2003),
        ("nagara", 2004),
        ("akigumo", 2001),
        ("kazagumo", 2009),
        ("makigumo", 2009),
        ("yugumo", 2009),
        ("akizuki", 2000),
        ("hatsukaze", 2001),
        ("ryujo", 2005),
        ("tone", 2008),
        ("amatsukaze", 2001),
        ("tokitsukaze", 2001),
    ];
    let root = Path::new(env!("CARGO_MANIFEST_DIR")).join("../..");
    let read = |path: &str| std::fs::read_to_string(root.join(path)).expect(path);
    let (facts, unread) = oob_check::read_dir(&root.join("data/oob"));
    assert!(unread.is_empty());
    for (list, expected) in [("savo_island", savo), ("eastern_solomons", eastern)] {
        let outputs = derive(
            &format!("{list}.toml"),
            &read(&format!("data/derivation/{list}.toml")),
            &read("data/derivation/rules.toml"),
            &facts,
        )
        .unwrap_or_else(|p| panic!("{p:#?}"));
        let got: BTreeMap<String, String> = records(&outputs.ships_csv)
            .into_iter()
            .map(|r| (r[0].clone(), r[1].clone()))
            .collect();
        assert_eq!(got.len(), expected.len(), "{list}");
        for (ship, id) in expected {
            assert_eq!(got[*ship], id.to_string(), "{list}: {ship}");
        }
        // No two rows share a name.
        let names: std::collections::BTreeSet<String> = records(&outputs.class_csv)
            .into_iter()
            .map(|r| r[1].clone())
            .collect();
        assert_eq!(names.len(), records(&outputs.class_csv).len(), "{list}");
    }
}

// Torpedo tubes that bear on one side (decisions 0074 and 0083).
//
// # The hand derivation, from decision 0074
//
// Each test is one line of that decision's table, on the base class
// `us-test-class` whose tubes fit is set to T. B is `torpedo_tubes_one_side`.
//
// | Test | T | Rows read | Working | B |
// | --- | --- | --- | --- | --- |
// | Bagley | 16 | 8 on a side (preferred, medium); wing | the number is read: 8; wing gives 16 / 2 = 8, they agree | 8 |
// | Takao, for Chokai | 8 | 4 on a side, by exception, unconfirmed | the number is read: 4 | 4 |
// | Tenryu | 6 | 6 on a side, by exception; centreline, unconfirmed and not read | 6 | 6 |
// | Yubari | 4 | 4 on a side, by exception | 4 | 4 |
// | Farragut | 8 | 8 on a side; centreline | the number is read: 8; centreline gives all 8, they agree | 8 |
// | Farragut, number taken out | 8 | centreline | no number; the position gives T | 8 |
// | Bagley, number taken out | 16 | wing | no number; the position gives 16 / 2 | 8 |
// | Kamikaze | 6 | none | not split: T, and the class is named | 6 |
// | Mahan | 12 | 8 on a side; mixed | the number is read: 8; mixed says nothing against it | 8 |
// | Mahan, number taken out | 12 | mixed | stops: a mixed fit with no number | refused |
//
// A class with no tubes has B = 0 and reads nothing more.

const SPLIT_FIGURE: &str = "torpedo_tubes_one_side";

/// The base ship with T tubes, and the split rows given: (attribute, value,
/// confidence, standing).
fn with_split(tubes: u32, rows: &[(&str, &str, &str, &str)]) -> Files {
    let mut files = base();
    replace_row(
        &mut files,
        "fits.csv",
        2,
        class_fit(2, "torpedo_tubes", "weapon", "tube", &tubes.to_string()),
    );
    let mut attributes = files["attributes.csv"].clone();
    attributes.push_str("torpedo_tubes_per_broadside,ship_class,integer,one\n");
    attributes.push_str("torpedo_mount_position,ship_class,text,one\n");
    files.insert("attributes.csv".to_string(), attributes);
    for (n, (attribute, value, confidence, standing)) in rows.iter().enumerate() {
        let id = 100 + u32::try_from(n).expect("a few rows");
        add_row(
            &mut files,
            "ship_class_facts.csv",
            fact_row(
                id,
                "us-test-class",
                attribute,
                value,
                "",
                "",
                confidence,
                standing,
            ),
        );
    }
    files
}

const NUMBER: &str = "torpedo_tubes_per_broadside";
const POSITION: &str = "torpedo_mount_position";

fn rules_excepting(rows: &[u32]) -> String {
    let mut text = RULES.to_string();
    for row in rows {
        text.push_str(&format!(
            "\n[[exception]]\nentity = \"us-test-class\"\nfact = \"{NUMBER}\"\nrow = {row}\n\
             reason = \"One weak source; read for the test\"\nagreed = \"2026-11-13\"\n"
        ));
    }
    text
}

#[track_caller]
fn tubes_and_one_side(outputs: &Outputs) -> (String, String) {
    let row = records(&outputs.class_csv).remove(0);
    // id, name, kind, speeds .. gun_damage (12 columns), then the two tubes.
    (row[12].clone(), row[13].clone())
}

#[track_caller]
fn assert_split(outputs: &Outputs, tubes: &str, one_side: &str) {
    assert_eq!(
        tubes_and_one_side(outputs),
        (tubes.to_string(), one_side.to_string())
    );
}

#[test]
fn bagley_a_number_and_a_wing_position_that_agree_give_the_number() {
    let files = with_split(
        16,
        &[
            (NUMBER, "8", "medium", "preferred"),
            (POSITION, "wing", "medium", "preferred"),
        ],
    );
    let outputs = derives(&["shp"], &files);
    assert_split(&outputs, "16", "8");
    let figure = source_of(&outputs, "1000", SPLIT_FIGURE);
    assert_eq!(figure[2], "8");
    assert!(figure[4].contains("ship_class_facts.csv:100"), "{figure:?}");
    assert!(figure[4].contains("ship_class_facts.csv:101"), "{figure:?}");
    assert!(!figure[5].contains("not split"), "{figure:?}");
    assert!(
        comments(&outputs.class_csv).contains("Torpedo tubes not split (decision 0074, 3): none")
    );
}

#[test]
fn takao_for_chokai_an_unconfirmed_number_is_read_by_exception() {
    let files = with_split(8, &[(NUMBER, "4", "low", "unconfirmed")]);
    // Without the exception the row is not readable: not split, 8 of 8.
    let outputs = derives(&["shp"], &files);
    assert_split(&outputs, "8", "8");
    // With it, 4.
    let outputs = derive_with_rules(&["shp"], &[], &rules_excepting(&[100]), &files)
        .unwrap_or_else(|p| panic!("{p:#?}"));
    assert_split(&outputs, "8", "4");
    assert_eq!(
        source_of(&outputs, "1000", SPLIT_FIGURE)[5],
        "rests on an exception"
    );
}

#[test]
fn tenryu_a_number_by_exception_wins_over_an_unread_position() {
    let files = with_split(
        6,
        &[
            (NUMBER, "6", "low", "unconfirmed"),
            (POSITION, "centreline", "low", "unconfirmed"),
        ],
    );
    let outputs = derive_with_rules(&["shp"], &[], &rules_excepting(&[100]), &files)
        .unwrap_or_else(|p| panic!("{p:#?}"));
    assert_split(&outputs, "6", "6");
    // The position row is not preferred and no exception names it: not cited.
    let figure = source_of(&outputs, "1000", SPLIT_FIGURE);
    assert!(figure[4].contains("ship_class_facts.csv:100"), "{figure:?}");
    assert!(
        !figure[4].contains("ship_class_facts.csv:101"),
        "{figure:?}"
    );
}

#[test]
fn yubari_four_of_four_by_exception() {
    let files = with_split(4, &[(NUMBER, "4", "low", "unconfirmed")]);
    let outputs = derive_with_rules(&["shp"], &[], &rules_excepting(&[100]), &files)
        .unwrap_or_else(|p| panic!("{p:#?}"));
    assert_split(&outputs, "4", "4");
}

#[test]
fn farragut_a_number_and_a_centreline_position_agree() {
    let rows = [
        (NUMBER, "8", "medium", "preferred"),
        (POSITION, "centreline", "medium", "preferred"),
    ];
    let outputs = derives(&["shp"], &with_split(8, &rows));
    assert_split(&outputs, "8", "8");

    // With the number taken out, the position gives T.
    let outputs = derives(&["shp"], &with_split(8, &rows[1..]));
    assert_split(&outputs, "8", "8");
    assert!(!source_of(&outputs, "1000", SPLIT_FIGURE)[5].contains("not split"));
}

#[test]
fn bagley_with_the_number_taken_out_the_wing_position_halves() {
    let outputs = derives(
        &["shp"],
        &with_split(16, &[(POSITION, "wing", "medium", "preferred")]),
    );
    assert_split(&outputs, "16", "8");
}

#[test]
fn kamikaze_with_no_row_is_not_split_and_is_named() {
    let outputs = derives(&["shp"], &with_split(6, &[]));
    assert_split(&outputs, "6", "6");
    let header = comments(&outputs.class_csv);
    assert!(
        header.contains("not split: no row says how its tubes bear"),
        "{header}"
    );
    assert!(header.contains("  shp (Test class)"), "{header}");
    assert_eq!(outputs.torpedo_not_split, ["shp (Test class)"]);
    assert_eq!(
        source_of(&outputs, "1000", SPLIT_FIGURE)[5],
        "not split: no row says how its tubes bear"
    );
}

#[test]
fn mahan_a_number_is_read_and_a_mixed_position_says_nothing_against_it() {
    let rows = [
        (NUMBER, "8", "medium", "preferred"),
        (POSITION, "mixed", "medium", "preferred"),
    ];
    let outputs = derives(&["shp"], &with_split(12, &rows));
    assert_split(&outputs, "12", "8");
    // With the number taken out a mixed fit stops the derivation.
    let problems = fails(&["shp"], &with_split(12, &rows[1..]));
    assert_one(
        &problems,
        &[
            "shp: bad-value: torpedo_tubes_one_side:",
            "`mixed`",
            "the position alone does not give the tubes on one side",
            "ship_class_facts.csv:100",
        ],
    );
}

#[test]
fn a_fixed_position_with_no_number_stops_the_derivation() {
    let problems = fails(
        &["shp"],
        &with_split(6, &[(POSITION, "fixed", "medium", "preferred")]),
    );
    assert_one(&problems, &["bad-value", "`fixed`", "alone does not give"]);
}

#[test]
fn a_number_above_the_tubes_stops_the_derivation() {
    let problems = fails(
        &["shp"],
        &with_split(6, &[(NUMBER, "7", "medium", "preferred")]),
    );
    assert_one(
        &problems,
        &[
            "shp: bad-value: torpedo_tubes_one_side:",
            "7 tubes on one side is above the 6 tubes",
            "ship_class_facts.csv:100",
        ],
    );
}

#[test]
fn a_number_of_zero_where_there_are_tubes_stops_the_derivation() {
    let problems = fails(
        &["shp"],
        &with_split(6, &[(NUMBER, "0", "medium", "preferred")]),
    );
    assert_one(
        &problems,
        &["bad-value", "0 tubes on one side where the fit has 6"],
    );
}

#[test]
fn wing_mounts_with_an_odd_number_of_tubes_stop_the_derivation() {
    let problems = fails(
        &["shp"],
        &with_split(5, &[(POSITION, "wing", "medium", "preferred")]),
    );
    assert_one(&problems, &["bad-value", "an odd number, cannot be halved"]);
}

#[test]
fn a_number_and_a_position_that_disagree_stop_the_derivation() {
    // Centreline mounts bear all the tubes on either side: 4 of 8 disagrees.
    let problems = fails(
        &["shp"],
        &with_split(
            8,
            &[
                (NUMBER, "4", "medium", "preferred"),
                (POSITION, "centreline", "medium", "preferred"),
            ],
        ),
    );
    assert_one(
        &problems,
        &[
            "shp: conflict: torpedo_tubes_one_side:",
            "centreline mounts bear all 8",
        ],
    );
    // Wing mounts give half: 6 of 8 disagrees.
    let problems = fails(
        &["shp"],
        &with_split(
            8,
            &[
                (NUMBER, "6", "medium", "preferred"),
                (POSITION, "wing", "medium", "preferred"),
            ],
        ),
    );
    assert_one(
        &problems,
        &[
            "shp: conflict: torpedo_tubes_one_side:",
            "wing mounts give 4",
        ],
    );
}

#[test]
fn rows_of_the_number_that_disagree_stop_the_derivation_as_for_any_fact() {
    // Two disputed rows, both read by exception, that say different things.
    let files = with_split(
        8,
        &[
            (NUMBER, "4", "low", "disputed"),
            (NUMBER, "8", "low", "disputed"),
        ],
    );
    let problems = derive_with_rules(&["shp"], &[], &rules_excepting(&[100, 101]), &files)
        .expect_err("a problem");
    let problems: Vec<String> = problems.iter().map(ToString::to_string).collect();
    assert_one(
        &problems,
        &["shp: conflict: torpedo_tubes_one_side:", "disagree"],
    );
}

#[test]
fn a_class_with_no_tubes_has_none_on_one_side_and_reads_no_split_row() {
    // Rows that would stop the derivation are not read where T is 0.
    let mut files = with_split(0, &[(POSITION, "mixed", "medium", "preferred")]);
    // A count of 0 is a fit row with count 0.
    replace_row(
        &mut files,
        "fits.csv",
        2,
        class_fit(2, "torpedo_tubes", "weapon", "tube", "0"),
    );
    let outputs = derives(&["shp"], &files);
    assert_split(&outputs, "0", "0");
    assert!(outputs.torpedo_not_split.is_empty());
}

#[test]
fn the_figure_follows_torpedo_tubes_in_the_header_and_the_sources() {
    let outputs = derives(&["shp"], &with_split(6, &[]));
    let header = outputs
        .class_csv
        .lines()
        .find(|l| l.starts_with("id,"))
        .expect("a header");
    assert!(
        header.contains("gun_damage,torpedo_tubes,torpedo_tubes_one_side,torpedo_damage,"),
        "{header}"
    );
    let sources: Vec<String> = records(&outputs.sources_csv)
        .into_iter()
        .map(|r| r[1].clone())
        .collect();
    let at = sources.iter().position(|f| f == "torpedo_tubes").unwrap();
    assert_eq!(sources[at + 1], SPLIT_FIGURE);
}

#[test]
fn a_class_whose_surface_weapons_are_not_modelled_has_none_on_one_side() {
    let outputs = not_modelled_ok(
        &["shp"],
        "surface_weapons_not_modelled = \"all\"\n",
        &with_split(6, &[]),
    );
    assert_split(&outputs, "0", "0");
    assert!(outputs.torpedo_not_split.is_empty());
}

/// The Savo Island list on the real facts and rules (decision 0083's table):
/// T and B of each class row.
#[test]
fn the_savo_island_list_gives_the_tubes_of_decision_0083() {
    let root = Path::new(env!("CARGO_MANIFEST_DIR")).join("../..");
    let read = |path: &str| std::fs::read_to_string(root.join(path)).expect(path);
    let (facts, unread) = oob_check::read_dir(&root.join("data/oob"));
    assert!(unread.is_empty());
    let outputs = derive(
        "savo_island.toml",
        &read("data/derivation/savo_island.toml"),
        &read("data/derivation/rules.toml"),
        &facts,
    )
    .unwrap_or_else(|p| panic!("{p:#?}"));
    let got: BTreeMap<String, (String, String)> = records(&outputs.class_csv)
        .into_iter()
        .map(|r| (r[1].clone(), (r[12].clone(), r[13].clone())))
        .collect();
    let pair = |t: &str, b: &str| (t.to_string(), b.to_string());
    let want = [
        ("Aoba class", pair("8", "4")),
        ("Furutaka class", pair("8", "4")),
        ("Takao class", pair("8", "4")),
        ("Tenryu class", pair("6", "6")),
        ("Yubari class", pair("4", "4")),
        ("Kamikaze class (1922)", pair("6", "6")),
        ("County class (Kent subclass)", pair("8", "4")),
        (
            "Bagley class (Bagley, Patterson, Helm, Jarvis)",
            pair("16", "8"),
        ),
        ("Bagley class (Blue, Ralph Talbot)", pair("16", "8")),
        ("Benham class", pair("16", "8")),
        ("New Orleans class (Vincennes)", pair("0", "0")),
        ("New Orleans class (Quincy, Astoria)", pair("0", "0")),
        ("Northampton class", pair("0", "0")),
    ];
    assert_eq!(got.len(), want.len(), "{got:#?}");
    for (name, expected) in want {
        assert_eq!(got[name], expected, "{name}");
    }
    // Only Kamikaze (Yunagi) is not split.
    assert_eq!(
        outputs.torpedo_not_split,
        ["yunagi (Kamikaze class (1922))"]
    );
}

// A row of a later date, read by exception (decision 0200). The list's
// date is 8 August 1942.

fn later_exception(block: &str, entity: &str, fact: &str, row: u32) -> String {
    format!(
        "\n[[{block}]]\nentity = \"{entity}\"\nfact = \"{fact}\"\nrow = {row}\nlater = true\n\
         reason = \"The architect judged it already so\"\nagreed = \"2026-11-21\"\n"
    )
}

/// The rules with the search block, the given top-level exceptions and the
/// given search radius exceptions, in that order of the file.
fn later_rules(top: &str, search: &str) -> String {
    air_rules(&format!("{top}{SEARCH_BLOCK}{search}"))
}

#[test]
fn a_later_range_is_read_for_the_search_radius_and_marked_with_its_date() {
    // Hand calculation. Row 500, range_max_nm 1,500, disputed, valid from
    // 1943-09-01, after the list's 1942-08-08: read by the later exception,
    // 1500 / 3 = 500. The strike radius is not touched (175).
    let mut files = search_base();
    add_fact(
        &mut files,
        fact_row(
            500,
            "dive-a",
            "range_max_nm",
            "1500",
            "1943-09-01",
            "",
            "low",
            "disputed",
        ),
    );
    // Without the exception the row does not hold: not settled, 175 kept.
    let outputs = derive_text(
        &plane_list(&[("dive-a", Some("bomb-a"))]),
        &later_rules("", ""),
        &files,
    )
    .unwrap_or_else(|p| panic!("{p:#?}"));
    assert_eq!(
        aircraft_lines(&outputs)[1],
        "2000,Dive A,bomber,175,20,175,bomb,41.666666,1,1"
    );
    let search = later_exception("search_radius.exception", "dive-a", "range_max_nm", 500);
    let outputs = derive_text(
        &plane_list(&[("dive-a", Some("bomb-a"))]),
        &later_rules("", &search),
        &files,
    )
    .unwrap_or_else(|p| panic!("{p:#?}"));
    assert_eq!(
        aircraft_lines(&outputs)[1],
        "2000,Dive A,bomber,500,20,175,bomb,41.666666,1,1"
    );
    let source = plane_source(&outputs, "2000", "search_range_nm");
    assert_eq!(source[4], "aircraft_type_facts.csv:500");
    assert!(source[5].contains("rests on an exception"), "{source:?}");
    assert!(
        source[5].contains(
            "read from a row of a later date: aircraft_type_facts.csv:500, valid from 1943-09-01"
        ),
        "{source:?}"
    );
    let strike = plane_source(&outputs, "2000", "strike_range_nm");
    assert!(!strike[5].contains("later"), "{strike:?}");
    let header = comments(outputs.aircraft_csv.as_ref().unwrap());
    assert!(
        header.contains(
            "dive-a range_max_nm: aircraft_type_facts.csv row 500 (disputed); reason: The architect judged it already so; agreed 2026-11-21; later = true: read from a row of a later date, valid from 1943-09-01 (decision 0200)"
        ),
        "{header}"
    );
    assert!(!header.contains("do nothing on this list"), "{header}");
}

#[test]
fn a_preferred_later_row_is_listed_as_an_exception_and_marked() {
    // Rule 11. dive-a's armour: row 5 (yes, preferred, undated) is replaced
    // by row 600 (no, preferred, valid from 1943-01-01). Row 5 would be a
    // row of the time, so it is taken out first.
    let mut files = search_base();
    remove_row(&mut files, "aircraft_type_facts.csv", 5);
    add_fact(
        &mut files,
        fact_row(
            600,
            "dive-a",
            "pilot_armour",
            "no",
            "1943-01-01",
            "",
            "medium",
            "preferred",
        ),
    );
    let top = later_exception("exception", "dive-a", "pilot_armour", 600);
    let outputs = derive_text(
        &plane_list(&[("dive-a", Some("bomb-a"))]),
        &later_rules(&top, ""),
        &files,
    )
    .unwrap_or_else(|p| panic!("{p:#?}"));
    assert_eq!(
        aircraft_lines(&outputs)[1],
        "2000,Dive A,bomber,175,20,175,bomb,41.666666,0,1"
    );
    let armour = plane_source(&outputs, "2000", "pilot_armour");
    assert!(armour[5].contains("rests on an exception"), "{armour:?}");
    assert!(armour[5].contains("valid from 1943-01-01"), "{armour:?}");
    let header = comments(outputs.aircraft_csv.as_ref().unwrap());
    assert!(
        header.contains("dive-a pilot_armour: aircraft_type_facts.csv row 600 (preferred)"),
        "{header}"
    );
}

#[test]
fn a_later_row_is_refused_where_a_row_of_the_time_holds() {
    // Rule 10: dive-a's armour row 5 (yes, preferred) holds on the date, so
    // the later row 600 is refused, whatever it says.
    let mut files = search_base();
    add_fact(
        &mut files,
        fact_row(
            600,
            "dive-a",
            "pilot_armour",
            "yes",
            "1943-01-01",
            "",
            "medium",
            "preferred",
        ),
    );
    let top = later_exception("exception", "dive-a", "pilot_armour", 600);
    let problems = derive_text(
        &plane_list(&[("dive-a", Some("bomb-a"))]),
        &later_rules(&top, ""),
        &files,
    )
    .expect_err("a problem");
    assert_one(
        &problems,
        &[
            "dive-a: exception: pilot_armour:",
            "later = true for aircraft_type_facts.csv:600",
            "aircraft_type_facts.csv:5",
            "decision 0200, 10",
        ],
    );
}

#[test]
fn a_later_exception_whose_row_is_not_later_does_nothing_and_the_header_says_so() {
    // Rule 9. Row 500 (1,500, disputed) begins on 1942-01-01, before the
    // list's date: the later exception does not read it, nor act as a plain
    // one, so the search radius is not settled and the strike radius is kept.
    let mut files = search_base();
    add_fact(
        &mut files,
        fact_row(
            500,
            "dive-a",
            "range_max_nm",
            "1500",
            "1942-01-01",
            "",
            "low",
            "disputed",
        ),
    );
    let search = later_exception("search_radius.exception", "dive-a", "range_max_nm", 500);
    let outputs = derive_text(
        &plane_list(&[("dive-a", Some("bomb-a"))]),
        &later_rules("", &search),
        &files,
    )
    .unwrap_or_else(|p| panic!("{p:#?}"));
    assert_eq!(
        aircraft_lines(&outputs)[1],
        "2000,Dive A,bomber,175,20,175,bomb,41.666666,1,1"
    );
    assert_eq!(outputs.search_not_settled.len(), 1);
    let header = comments(outputs.aircraft_csv.as_ref().unwrap());
    assert!(
        header.contains(
            "Exceptions saying later = true that do nothing on this list, the row they name not beginning after its date (decision 0200, 9):\n#   dive-a range_max_nm: aircraft_type_facts.csv row 500 (valid from 1942-01-01) does not begin after 1942-08-08"
        ),
        "{header}"
    );
    assert!(
        header.contains("Search radius exceptions used (decision 0075): none"),
        "{header}"
    );
}

#[test]
fn a_later_class_fact_reaches_the_class_file_marked() {
    // Rule 8 for a ship's class, and rule 5 in the class sources. The
    // class's displacement row 5 is replaced by an unconfirmed row of
    // 1943; the later exception reads it, and the toughness (10000 / 25 =
    // 400) is that of the base row.
    let mut files = base();
    replace_row(
        &mut files,
        "ship_class_facts.csv",
        5,
        fact_row(
            5,
            "us-test-class",
            "displacement_standard_lt",
            "10000",
            "1943-01-01",
            "",
            "low",
            "unconfirmed",
        ),
    );
    let fails_without = derive_with_rules(&["shp"], &[], RULES, &files).expect_err("a problem");
    assert_one(&fails_without, &["shp: not-on-date: toughness:"]);
    let rules = format!(
        "{RULES}{}",
        later_exception("exception", "us-test-class", "displacement_standard_lt", 5)
    );
    let outputs =
        derive_with_rules(&["shp"], &[], &rules, &files).unwrap_or_else(|p| panic!("{p:#?}"));
    assert_eq!(class_lines(&outputs), [BASE_ROW]);
    let toughness = source_of(&outputs, "1000", "toughness");
    assert!(
        toughness[5].contains("rests on an exception"),
        "{toughness:?}"
    );
    assert!(
        toughness[5].contains(
            "read from a row of a later date: ship_class_facts.csv:5, valid from 1943-01-01"
        ),
        "{toughness:?}"
    );
    assert!(
        comments(&outputs.class_csv)
            .contains("later = true: read from a row of a later date, valid from 1943-01-01"),
        "{}",
        comments(&outputs.class_csv)
    );
}

#[test]
fn partial_protected_tanks_read_as_no_and_say_so() {
    // Rule 12: dive-a's tanks row 6 says partial: 0, with the note. The
    // same word for armour is not yes or no.
    let mut files = air_base();
    replace_row(
        &mut files,
        "aircraft_type_facts.csv",
        6,
        fact(6, "dive-a", "self_sealing_tanks", "partial"),
    );
    let outputs = planes_ok(&[("dive-a", Some("bomb-a"))], &files);
    assert!(
        aircraft_lines(&outputs)[1].ends_with(",1,0"),
        "{:?}",
        aircraft_lines(&outputs)
    );
    let tanks = plane_source(&outputs, "2000", "self_sealing_tanks");
    assert!(tanks[5].contains("partial"), "{tanks:?}");
    assert!(tanks[5].contains("reads as no"), "{tanks:?}");
    replace_row(
        &mut files,
        "aircraft_type_facts.csv",
        5,
        fact(5, "dive-a", "pilot_armour", "partial"),
    );
    let problems = planes(&[("dive-a", Some("bomb-a"))], &files).expect_err("a problem");
    assert_one(
        &problems,
        &["dive-a: bad-value: pilot_armour:", "not yes or no"],
    );
}

// An oiler (decision 0206). The class `us-oiler-class` is of the type oiler;
// its ships `oil1`, `oil2` and `oil3`. On the list's date, 1942-08-08:
//
// | Figure | Rows | Working | oil1 | oil2 | oil3 |
// | --- | --- | --- | --- | --- | --- |
// | kind | type oiler | auxiliary | auxiliary | auxiliary | auxiliary |
// | cruise_speed_kn | class endurance_speed_kn 16.5 | | 16.5 | 16.5 | 16.5 |
// | max_speed_kn | class 18 | | 18 | 18 | 18 |
// | fuel_capacity_t | fuel_capacity_bbl x factor 0.1516 | class 15,000; oil2's own 14,850 | 2274 | 2251.26 | 2274 |
// | endurance_nm | class 12,000 | | 12000 | 12000 | 12000 |
// | cargo_capacity_t | cargo_oil_capacity_bbl x 0.1516 | oil1 101,638; oil2 103,233; oil3 none, estimated as her sisters: the least, 101,638 (decision 0207) | 15408.3208 | 15650.1228 | 15408.3208 |
// | surface weapons | none by kind; oil1's main battery fit is not read | | 0 | 0 | 0 |
// | toughness | displacement_light_lt 7,256 / 25 | | 290.24 | 290.24 | 290.24 |
// | radar | none on file, assumed none | | 0 | 0 | 0 |
// | anti_aircraft | oil1: 3 heavy x 1 + 8 light x 0.25 | others no fit | 5 | 0 | 0 |
// | fuels_at_sea | type oiler | | 1 | 1 | 1 |

fn oiler_base() -> Files {
    let mut files = air_base();
    append_lines(
        &mut files,
        "ship_classes.csv",
        "1003,us-oiler-class,Oiler class,us,oiler\n",
    );
    append_lines(
        &mut files,
        "ships.csv",
        "1004,oil1,Oil 1,us,us-oiler-class,\n\
         1005,oil2,Oil 2,us,us-oiler-class,\n\
         1006,oil3,Oil 3,us,us-oiler-class,\n",
    );
    append_lines(
        &mut files,
        "attributes.csv",
        "displacement_light_lt,ship_class,integer,one\n\
         fuel_oil_barrel_factor_lt,ship_class,decimal,one\n\
         fuel_capacity_bbl,ship_class,integer,one\n\
         fuel_capacity_bbl,ship,integer,one\n\
         cargo_oil_capacity_bbl,ship_class,integer,one\n\
         cargo_oil_capacity_bbl,ship,integer,one\n",
    );
    append_lines(
        &mut files,
        "ship_class_facts.csv",
        &[
            fact(101, "us-oiler-class", "max_speed_kn", "18"),
            fact(102, "us-oiler-class", "endurance_speed_kn", "16.5"),
            fact(103, "us-oiler-class", "endurance_nm", "12000"),
            fact(104, "us-oiler-class", "displacement_light_lt", "7256"),
            fact(105, "us-oiler-class", "fuel_oil_barrel_factor_lt", "0.1516"),
            fact(106, "us-oiler-class", "fuel_capacity_bbl", "15000"),
        ]
        .map(|l| l + "\n")
        .concat(),
    );
    // The gap row that lets oil3's cargo be estimated (decision 0207, rule 2).
    append_lines(&mut files, "gaps.csv", "ship,oil3,cargo_oil_capacity_bbl\n");
    append_lines(
        &mut files,
        "ship_facts.csv",
        &[
            fact(101, "oil1", "cargo_oil_capacity_bbl", "101638"),
            fact(102, "oil2", "cargo_oil_capacity_bbl", "103233"),
            fact(103, "oil2", "fuel_capacity_bbl", "14850"),
        ]
        .map(|l| l + "\n")
        .concat(),
    );
    append_lines(
        &mut files,
        "fits.csv",
        &[
            ship_fit(101, "oil1", "heavy_aa", "weapon", "aa-h", "3"),
            ship_fit(102, "oil1", "light_aa", "weapon", "aa-l", "8"),
            ship_fit(103, "oil1", "main_battery", "weapon", "gun", "1"),
        ]
        .map(|l| l + "\n")
        .concat(),
    );
    files
}

const OILERS: [&str; 3] = ["oil1", "oil2", "oil3"];

/// The list's entry for oil3's cargo, as her sisters (decision 0207, rule 5).
const LEAST: &str = "[[estimate]]\nship = \"oil3\"\nattribute = \"cargo_oil_capacity_bbl\"\nmethod = \"sisters\"\nby = \"the architect\"\ndate = \"2026-11-21\"\nreason = \"The least the rows support\"\n";

fn oiler_list(ships: &[&str], tables: &str) -> String {
    each_ship_has_its_own_id();
    format!("{}air_figures = true\n\n{tables}", list(ships, ships))
}

#[test]
fn an_oiler_is_an_auxiliary_with_the_mark_her_fuel_and_cargo_in_barrels_and_no_guns() {
    let outputs = ok_text(&oiler_list(&OILERS, LEAST), &air_rules(""), &oiler_base());
    let header = outputs
        .class_csv
        .lines()
        .find(|l| !l.starts_with('#'))
        .expect("a header");
    // The list has an entry, so the class file ends with the column of the
    // estimated figures (decision 0207, rule 10).
    assert!(
        header.ends_with(",aircraft_capacity,anti_aircraft,fuels_at_sea,estimated"),
        "{header}"
    );
    let rows: Vec<Vec<String>> = records(&outputs.class_csv)
        .into_iter()
        .map(|r| r[2..].to_vec())
        .collect();
    let row = |fuel: &str, cargo: &str, aa: &str, estimated: &str| -> Vec<String> {
        [
            "auxiliary",
            "16.5",
            "18",
            fuel,
            "12000",
            cargo,
            "0",
            "0",
            "0",
            "0",
            "0",
            "0",
            "0",
            "290.24",
            "0",
            "0",
            aa,
            "1",
            estimated,
        ]
        .map(str::to_string)
        .to_vec()
    };
    assert_eq!(
        rows,
        vec![
            row("2274", "15408.3208", "5", ""),
            row("2251.26", "15650.1228", "0", ""),
            row("2274", "15408.3208", "0", "cargo_capacity_t"),
        ]
    );
    // The fuel cites the barrels and the factor; the cargo of oil3 cites
    // her sisters' rows and says it is the least of theirs.
    let fuel = source_of(&outputs, "1000", "fuel_capacity_t");
    assert_eq!(fuel[4], "ship_class_facts.csv:105 ship_class_facts.csv:106");
    assert!(fuel[5].contains("15000 barrels x 0.1516"), "{fuel:?}");
    let cargo = source_of(&outputs, "1002", "cargo_capacity_t");
    assert_eq!(
        cargo[4],
        "ship_class_facts.csv:105 ship_facts.csv:101 ship_facts.csv:102"
    );
    // The rule column says estimated, not read; the note gives the working.
    assert!(
        cargo[3].starts_with("estimated, not read from a row (decision 0207)"),
        "{cargo:?}"
    );
    assert!(
        cargo[5].contains("estimated as her sisters")
            && cargo[5].contains("the least of her sisters' rows, 101638"),
        "{cargo:?}"
    );
    // No main battery by kind: oil1's fit is not read.
    let guns = source_of(&outputs, "1000", "main_guns");
    assert_eq!(guns[4], "");
    assert!(guns[3].starts_with("0 by kind"), "{guns:?}");
    let toughness = source_of(&outputs, "1000", "toughness");
    assert_eq!(toughness[4], "ship_class_facts.csv:104");
    assert!(comments(&outputs.class_csv).contains("No surface weapons by kind"));
    assert!(comments(&outputs.class_csv).contains("Estimated, not read (decision 0207)"));
}

#[test]
fn without_the_list_s_rule_a_ship_with_no_cargo_row_is_missing() {
    let problems = derive_text(&oiler_list(&OILERS, ""), &air_rules(""), &oiler_base())
        .expect_err("oil3 has no cargo row");
    assert_one(
        &problems,
        &[
            "oil3",
            "cargo_capacity_t",
            // No barrels row and no entry: the cargo is read by weight.
            "cargo_capacity_lt of class us-oiler-class: no rows",
        ],
    );
}

#[test]
fn the_least_of_her_sisters_reads_no_row_her_sisters_cannot_read() {
    // oil1's row disputed: only oil2's is read, so oil3 has 103,233.
    let mut files = oiler_base();
    replace_row(
        &mut files,
        "ship_facts.csv",
        101,
        fact_row(
            101,
            "oil1",
            "cargo_oil_capacity_bbl",
            "101638",
            "",
            "",
            "medium",
            "disputed",
        ),
    );
    let outputs = ok_text(
        &oiler_list(&["oil2", "oil3"], LEAST),
        &air_rules(""),
        &files,
    );
    let cargo = records(&outputs.class_csv)
        .into_iter()
        .map(|r| r[7].clone())
        .collect::<Vec<_>>();
    assert_eq!(cargo, vec!["15650.1228", "15650.1228"]);
}

#[test]
fn a_list_with_no_oiler_has_no_column_of_the_mark() {
    let outputs = ok_text(
        &air_list(&["shp"], "air_figures = true\n", ""),
        &air_rules(""),
        &oiler_base(),
    );
    let header = outputs
        .class_csv
        .lines()
        .find(|l| !l.starts_with('#'))
        .expect("a header");
    assert!(
        header.ends_with(",aircraft_capacity,anti_aircraft"),
        "{header}"
    );
}

#[test]
fn a_gun_of_another_kind_in_an_anti_aircraft_row_that_does_not_hold_is_no_problem() {
    // A gun of kind `gun` in oil1's heavy_aa slot for 1941 only: the list's
    // date is 1942-08-08, so the row is not read and its kind is not asked.
    let mut files = oiler_base();
    add_row(
        &mut files,
        "fits.csv",
        fit_row(
            104,
            "ship",
            "oil1",
            "heavy_aa",
            "weapon",
            "odd-w",
            "3",
            ("1941", "1941"),
            "a",
            "preferred",
        ),
    );
    let outputs = ok_text(&oiler_list(&["oil1", "oil2"], ""), &air_rules(""), &files);
    assert_eq!(records(&outputs.class_csv)[0][18], "5");
    // The same row holding on the date is still refused.
    replace_row(
        &mut files,
        "fits.csv",
        104,
        fit_row(
            104,
            "ship",
            "oil1",
            "heavy_aa",
            "weapon",
            "odd-w",
            "3",
            ("1942-01-01", ""),
            "a",
            "preferred",
        ),
    );
    let problems = derive_text(&oiler_list(&["oil1", "oil2"], ""), &air_rules(""), &files)
        .expect_err("a gun of kind gun that holds");
    assert_one(&problems, &["anti_aircraft", "odd-w", "has kind `gun`"]);
}

/// The lists of the oilers (decisions 0206 and 0207) derive exactly their
/// files.
#[test]
fn the_lists_of_the_oilers_derive_exactly_the_files_in_data_reference() {
    let root = Path::new(env!("CARGO_MANIFEST_DIR")).join("../..");
    let read = |path: &str| std::fs::read_to_string(root.join(path)).expect(path);
    let (facts, unread) = oob_check::read_dir(&root.join("data/oob"));
    assert!(unread.is_empty());
    for (list, experience) in [
        ("coral_sea_oilers", true),
        ("coral_sea_japanese_oilers", true),
        ("five_days_oilers", false),
    ] {
        let outputs = derive(
            &format!("{list}.toml"),
            &read(&format!("data/derivation/{list}.toml")),
            &read("data/derivation/rules.toml"),
            &facts,
        )
        .unwrap_or_else(|p| panic!("{p:#?}"));
        assert_eq!(
            outputs.class_csv,
            read(&format!("data/reference/ship_classes_{list}.csv"))
        );
        assert_eq!(
            outputs.sources_csv,
            read(&format!("data/reference/ship_classes_{list}.sources.csv"))
        );
        assert_eq!(
            outputs.ships_csv,
            read(&format!("data/reference/ship_classes_{list}.ships.csv"))
        );
        assert_eq!(outputs.aircraft_csv, None);
        assert_eq!(
            outputs.experience_csv,
            experience.then(|| read(&format!("data/reference/ship_experience_{list}.ships.csv")))
        );
    }
}

// A figure estimated from like ships (decision 0207). The ship `tk1` is of
// the class `jp-tk-class`, of the type oiler, with no light displacement
// row of its own or its class's. Her figures on 1942-08-08:
//
// | Figure | Rows | Working |
// | --- | --- | --- |
// | cruise / max speed | class 16 / 19 | read |
// | fuel_capacity_t | fuel_capacity_lt 1100 | by weight: no barrels row, no barrels entry |
// | endurance_nm | class 15,000 | read |
// | cargo_capacity_t | cargo_capacity_lt 12,487 | by weight |
// | toughness | displacement_light_lt, ESTIMATED | the estimate / 25 |
//
// Her light displacement, by ratio from deadweight_lt (her own ship row,
// 10,000; the class row 12,345 is replaced by it). The like classes are the
// other classes of the type oiler with class rows of both attributes:
//
// | Class | light | deadweight | ratio |
// | --- | --- | --- | --- |
// | like-a-class | 6,000 | 15,000 | 0.4 |
// | like-b-class | 4,000 | 16,000 | 0.25 |
//
// The mean is (0.4 + 0.25) / 2 = 0.325, so 10,000 x 0.325 = 3,250; the
// least is 10,000 x 0.25 = 2,500 and the greatest 10,000 x 0.4 = 4,000.
// Toughness is 3,250 / 25 = 130. A class `like-half-class` with a light
// displacement and no deadweight, and the carrier class with both rows,
// are not like classes.

const TK_ENTRY: &str = "[[estimate]]\nship = \"tk1\"\nattribute = \"displacement_light_lt\"\nmethod = \"ratio\"\nfrom = \"deadweight_lt\"\nby = \"the architect\"\ndate = \"2026-11-21\"\nreason = \"No row, the like classes' mean\"\n";

fn estimate_base() -> Files {
    let mut files = air_base();
    append_lines(
        &mut files,
        "ship_classes.csv",
        "1010,jp-tk-class,Tk class,jp,oiler\n\
         1011,like-a-class,Like A class,us,oiler\n\
         1012,like-b-class,Like B class,us,oiler\n\
         1013,like-half-class,Like half class,us,oiler\n",
    );
    append_lines(
        &mut files,
        "ships.csv",
        "1020,tk1,Tk 1,jp,jp-tk-class,\n\
         1021,tk2,Tk 2,jp,jp-tk-class,\n\
         1022,tk3,Tk 3,jp,jp-tk-class,\n\
         1023,lb1,Lb 1,us,like-b-class,\n",
    );
    append_lines(
        &mut files,
        "attributes.csv",
        "displacement_light_lt,ship_class,integer,one\n\
         displacement_light_lt,ship,integer,one\n\
         deadweight_lt,ship_class,integer,one\n\
         deadweight_lt,ship,integer,one\n\
         cargo_capacity_lt,ship_class,integer,one\n\
         cargo_capacity_lt,ship,integer,one\n\
         cargo_oil_capacity_bbl,ship_class,integer,one\n\
         cargo_oil_capacity_bbl,ship,integer,one\n\
         fuel_oil_barrel_factor_lt,ship_class,decimal,one\n",
    );
    append_lines(&mut files, "gaps.csv", "ship,tk1,displacement_light_lt\n");
    append_lines(
        &mut files,
        "ship_class_facts.csv",
        &[
            fact(201, "jp-tk-class", "max_speed_kn", "19"),
            fact(202, "jp-tk-class", "endurance_speed_kn", "16"),
            fact(203, "jp-tk-class", "endurance_nm", "15000"),
            fact(204, "jp-tk-class", "fuel_capacity_lt", "1100"),
            fact(205, "jp-tk-class", "cargo_capacity_lt", "12487"),
            fact(206, "jp-tk-class", "deadweight_lt", "12345"),
            fact(211, "like-a-class", "displacement_light_lt", "6000"),
            fact(212, "like-a-class", "deadweight_lt", "15000"),
            fact(213, "like-b-class", "displacement_light_lt", "4000"),
            fact(214, "like-b-class", "deadweight_lt", "16000"),
            fact(215, "like-half-class", "displacement_light_lt", "100"),
            // Another type, with both rows and a very different ratio.
            fact(216, "us-carrier-class", "displacement_light_lt", "9000"),
            fact(217, "us-carrier-class", "deadweight_lt", "10000"),
        ]
        .map(|l| l + "\n")
        .concat(),
    );
    append_lines(
        &mut files,
        "ship_facts.csv",
        &(fact(201, "tk1", "deadweight_lt", "10000") + "\n"),
    );
    files
}

fn tk_list(keys: &str, tables: &str) -> String {
    each_ship_has_its_own_id();
    format!(
        "{}air_figures = true\n{keys}\n{tables}",
        list(&["tk1"], &["tk1"])
    )
}

fn tk_ok(tables: &str, files: &Files) -> Outputs {
    ok_text(&tk_list("", tables), &air_rules(""), files)
}

fn tk_fails(tables: &str, files: &Files) -> Vec<String> {
    derive_text(&tk_list("", tables), &air_rules(""), files).expect_err("problems expected")
}

fn header_line(outputs: &Outputs) -> &str {
    outputs
        .class_csv
        .lines()
        .find(|l| l.starts_with("id,"))
        .expect("a header")
}

#[test]
fn the_estimate_base_passes_the_checker() {
    let report = oob_check::check_files(&estimate_base());
    assert!(report.is_clean(), "{:#?}", report.problems);
}

// Rules 5 and 6: by ratio, the mean over every like class, her own row read
// ship over class; the least and the greatest in the note.
#[test]
fn a_ratio_estimate_is_her_own_row_times_the_mean_of_the_like_classes_ratios() {
    let outputs = tk_ok(TK_ENTRY, &estimate_base());
    let toughness = source_of(&outputs, "1000", "toughness");
    // 10,000 x 0.325 = 3,250; / 25 = 130.
    assert_eq!(toughness[2], "130", "{toughness:?}");
    let note = &toughness[5];
    assert!(note.contains("estimated by ratio"), "{note}");
    assert!(note.contains("her deadweight_lt 10000"), "{note}");
    assert!(note.contains("x 0.325"), "{note}");
    assert!(note.contains("over 2 like classes"), "{note}");
    assert!(note.contains("like-a-class 6000 / 15000 = 0.4"), "{note}");
    assert!(note.contains("like-b-class 4000 / 16000 = 0.25"), "{note}");
    assert!(
        note.contains("displacement_light_lt 3250"),
        "the value: {note}"
    );
    assert!(note.contains("least 2500 (like-b-class)"), "{note}");
    assert!(note.contains("greatest 4000 (like-a-class)"), "{note}");
    // The ship's own row, not the class's 12,345, is cited with the like
    // classes' rows.
    assert!(note.contains("ship_facts.csv:201"), "{note}");
    assert!(
        !toughness[4].contains("ship_class_facts.csv:206"),
        "{toughness:?}"
    );
    assert!(toughness[4].contains("ship_facts.csv:201"), "{toughness:?}");
    // Rows of both like classes are cited.
    for row in ["211", "212", "213", "214"] {
        assert!(
            toughness[4].contains(&format!("ship_class_facts.csv:{row}")),
            "{toughness:?}"
        );
    }
    // Never the other type or the class with one row.
    for row in ["215", "216", "217"] {
        assert!(
            !toughness[4].contains(&format!("ship_class_facts.csv:{row}")),
            "{toughness:?}"
        );
    }
    // Rule 9: the rule column of the figure says estimated; any other
    // figure keeps its usual rule.
    assert!(
        toughness[3].starts_with("estimated, not read from a row (decision 0207)"),
        "{toughness:?}"
    );
    assert!(
        toughness[3].contains("toughness is it / displacement_lt_per_toughness"),
        "{toughness:?}"
    );
    let speed = source_of(&outputs, "1000", "max_speed_kn");
    assert!(!speed[3].starts_with("estimated"), "{speed:?}");
    assert_eq!(speed[2], "19");
    // Weight, since no row gives her fuel or cargo in barrels.
    assert_eq!(source_of(&outputs, "1000", "fuel_capacity_t")[2], "1100");
    assert_eq!(source_of(&outputs, "1000", "cargo_capacity_t")[2], "12487");
}

// Rule 10: the `estimated` column, only where the list has an entry, naming
// the figures that rest on one; rule 13: the check's count.
#[test]
fn the_estimated_column_names_the_figures_and_is_there_only_with_an_entry() {
    let with = tk_ok(TK_ENTRY, &estimate_base());
    assert!(
        header_line(&with).ends_with(",fuels_at_sea,estimated"),
        "{}",
        header_line(&with)
    );
    assert_eq!(records(&with.class_csv)[0].last().unwrap(), "toughness");
    // The header says so too.
    let header = comments(&with.class_csv);
    assert!(
        header.contains("Estimated, not read (decision 0207)"),
        "{header}"
    );
    assert!(
        header.contains("tk1 displacement_light_lt: by ratio, from her deadweight_lt 10000"),
        "{header}"
    );
    // The check's lines.
    assert_eq!(with.estimated.len(), 2, "{:?}", with.estimated);
    assert_eq!(
        with.estimated[0],
        "1 attribute estimated (decision 0207), for tk1"
    );
    assert!(with.estimated[1].contains("least 2500 (like-b-class)"));
    assert!(with.estimated[1].contains("greatest 4000 (like-a-class)"));

    let without = tk_ok("", &estimate_base_with_light());
    assert!(
        !header_line(&without).contains("estimated"),
        "{}",
        header_line(&without)
    );
    assert!(without.estimated.is_empty());
    assert!(!comments(&without.class_csv).contains("Estimated, not read"));
}

/// The base with a light displacement row for the class, so that nothing
/// needs estimating.
fn estimate_base_with_light() -> Files {
    let mut files = estimate_base();
    append_lines(
        &mut files,
        "ship_class_facts.csv",
        &(fact(230, "jp-tk-class", "displacement_light_lt", "5000") + "\n"),
    );
    files
}

// Rule 5: each division is cut toward zero at the sixth place: 1000 / 3000 is
// 0.333333, and 9 x 0.333333 is 2.999997; toughness is that / 25 = 0.11999988,
// cut at six places to 0.119999.
#[test]
fn each_division_of_the_ratio_is_cut_at_the_sixth_place() {
    let mut files = estimate_base();
    replace_row(
        &mut files,
        "ship_class_facts.csv",
        211,
        fact(211, "like-a-class", "displacement_light_lt", "1000"),
    );
    replace_row(
        &mut files,
        "ship_class_facts.csv",
        212,
        fact(212, "like-a-class", "deadweight_lt", "3000"),
    );
    remove_row(&mut files, "ship_class_facts.csv", 213);
    remove_row(&mut files, "ship_class_facts.csv", 214);
    replace_row(
        &mut files,
        "ship_facts.csv",
        201,
        fact(201, "tk1", "deadweight_lt", "9"),
    );
    let outputs = tk_ok(TK_ENTRY, &files);
    let toughness = source_of(&outputs, "1000", "toughness");
    assert!(
        toughness[5].contains("like-a-class 1000 / 3000 = 0.333333"),
        "{toughness:?}"
    );
    assert!(
        toughness[5].contains("displacement_light_lt 2.999997"),
        "{toughness:?}"
    );
    assert_eq!(toughness[2], "0.119999", "{toughness:?}");
    assert!(
        toughness[5].contains("over 1 like classes"),
        "{toughness:?}"
    );
}

// Rule 6: a class of the same type with only one of the two rows is not a
// like class, nor is one of another type: the answer is as without them.
// (The base holds both already; here the half class gets its deadweight
// too, so that it is a like class, and the mean moves: 6000/15000 = 0.4,
// 4000/16000 = 0.25, 100/1000 = 0.1; the mean is 0.75 / 3 = 0.25, so
// 10,000 x 0.25 = 2,500 and toughness is 100.)
#[test]
fn a_class_with_one_row_is_no_like_class_until_it_has_both() {
    let files = estimate_base();
    let before = source_of(&tk_ok(TK_ENTRY, &files), "1000", "toughness");
    assert_eq!(before[2], "130");
    assert!(before[5].contains("over 2 like classes"), "{before:?}");
    // Only a deadweight, no light displacement: not a like class either.
    let mut other = estimate_base();
    append_lines(
        &mut other,
        "ship_class_facts.csv",
        &(fact(231, "like-half-class", "deadweight_lt", "1000") + "\n"),
    );
    let both = source_of(&tk_ok(TK_ENTRY, &other), "1000", "toughness");
    assert_eq!(both[2], "100", "{both:?}");
    assert!(both[5].contains("over 3 like classes"), "{both:?}");
    assert!(
        both[5].contains("like-half-class 100 / 1000 = 0.1"),
        "{both:?}"
    );
    // A class with a deadweight only.
    let mut only_dw = estimate_base();
    append_lines(
        &mut only_dw,
        "ship_class_facts.csv",
        &(fact(232, "like-half-class", "deadweight_lt", "7") + "\n"),
    );
    remove_row(&mut only_dw, "ship_class_facts.csv", 215);
    let outputs = source_of(&tk_ok(TK_ENTRY, &only_dw), "1000", "toughness");
    assert_eq!(outputs[2], "130", "{outputs:?}");
}

// Rule 6: a like class whose row cannot be read fails the estimate, naming
// it; it is not passed over.
#[test]
fn a_like_class_whose_row_cannot_be_read_fails_the_estimate() {
    let mut files = estimate_base();
    replace_row(
        &mut files,
        "ship_class_facts.csv",
        213,
        fact_row(
            213,
            "like-b-class",
            "displacement_light_lt",
            "4000",
            "",
            "",
            "low",
            "unconfirmed",
        ),
    );
    let problems = tk_fails(TK_ENTRY, &files);
    assert!(
        problems
            .iter()
            .any(|p| p.contains("tk1") && p.contains("toughness") && p.contains("like-b-class")),
        "{problems:#?}"
    );
}

// Rule 2: no like class at all fails the estimate.
#[test]
fn no_like_class_fails_the_estimate() {
    let mut files = estimate_base();
    for id in [211, 212, 213, 214] {
        remove_row(&mut files, "ship_class_facts.csv", id);
    }
    let problems = tk_fails(TK_ENTRY, &files);
    assert_one(&problems, &["tk1", "toughness", "no like class", "oiler"]);
}

// Rule 11: a row of the attribute, of any standing, for the ship or her
// class drives the estimate out: the check fails until the entry is taken
// out.
#[test]
fn a_row_of_the_estimated_attribute_drives_the_estimate_out() {
    for (file, row) in [
        (
            "ship_facts.csv",
            fact_row(
                240,
                "tk1",
                "displacement_light_lt",
                "5000",
                "",
                "",
                "low",
                "unconfirmed",
            ),
        ),
        (
            "ship_class_facts.csv",
            fact_row(
                240,
                "jp-tk-class",
                "displacement_light_lt",
                "5000",
                "",
                "",
                "low",
                "unconfirmed",
            ),
        ),
        // A row of another date counts too.
        (
            "ship_class_facts.csv",
            fact_row(
                240,
                "jp-tk-class",
                "displacement_light_lt",
                "5000",
                "1930",
                "1931",
                "medium",
                "preferred",
            ),
        ),
    ] {
        let mut files = estimate_base();
        add_row(&mut files, file, row);
        let problems = tk_fails(TK_ENTRY, &files);
        assert_one(
            &problems,
            &[
                "tk1",
                "estimate:",
                "a row is filed",
                "take out the list's [[estimate]] entry",
                "(decision 0207, rule 11)",
            ],
        );
        // Without the entry the row is read in the usual way (or refused as
        // an unconfirmed row would be): the entry is what fails.
    }
}

// Rule 2: an estimate needs a gap row naming the ship.
#[test]
fn an_estimate_with_no_gap_row_fails() {
    let mut files = estimate_base();
    files.insert(
        "gaps.csv".to_string(),
        "entity_type,entity,what\n".to_string(),
    );
    let problems = tk_fails(TK_ENTRY, &files);
    assert_one(
        &problems,
        &["tk1", "no row of gaps.csv", "(decision 0207, rule 2)"],
    );
    // A gap row of another kind of entity, for the same key, is no gap row.
    let mut other = estimate_base();
    files_set_gaps(&mut other, "ship_class,tk1,displacement_light_lt\n");
    assert_one(&tk_fails(TK_ENTRY, &other), &["tk1", "no row of gaps.csv"]);
}

fn files_set_gaps(files: &mut Files, rows: &str) {
    files.insert(
        "gaps.csv".to_string(),
        format!("entity_type,entity,what\n{rows}"),
    );
}

// Rule 3: only what a ship is may be estimated.
#[test]
fn an_attribute_that_may_not_be_estimated_is_refused_at_parse() {
    for attribute in ["aircraft_capacity", "main_rounds_per_gun", "anti_aircraft"] {
        let entry = TK_ENTRY.replace("displacement_light_lt", attribute);
        let problems = tk_fails(&entry, &estimate_base());
        assert!(
            problems.iter().any(|p| p.contains(attribute)
                && p.contains("may not be estimated")
                && p.contains("rule 3")),
            "{attribute}: {problems:#?}"
        );
    }
}

// Rule 5: the methods and what each takes.
#[test]
fn entries_that_do_not_fit_their_method_are_refused() {
    // Sisters is for a ship, not a class.
    let class_sisters = "[[estimate]]\nclass = \"jp-tk-class\"\nattribute = \"cargo_capacity_lt\"\nmethod = \"sisters\"\nby = \"a\"\ndate = \"2026-11-21\"\nreason = \"r\"\n";
    assert!(tk_fails(class_sisters, &estimate_base())
        .iter()
        .any(|p| p.contains("as her sisters is for a ship, not a class")));
    // Ratio without `from`.
    let no_from = TK_ENTRY.replace("from = \"deadweight_lt\"\n", "");
    assert!(tk_fails(&no_from, &estimate_base())
        .iter()
        .any(|p| p.contains("by ratio names `from`")));
    // `from` the attribute itself.
    let same = TK_ENTRY.replace(
        "from = \"deadweight_lt\"",
        "from = \"displacement_light_lt\"",
    );
    assert!(tk_fails(&same, &estimate_base())
        .iter()
        .any(|p| p.contains("by ratio names `from`")));
    // Sisters with a `from`.
    let sisters_from = "[[estimate]]\nship = \"tk1\"\nattribute = \"cargo_capacity_lt\"\nmethod = \"sisters\"\nfrom = \"x\"\nby = \"a\"\ndate = \"2026-11-21\"\nreason = \"r\"\n";
    assert!(tk_fails(sisters_from, &estimate_base())
        .iter()
        .any(|p| p.contains("names no `from`")));
    // A third method is not one of the two.
    let third = TK_ENTRY.replace("\"ratio\"", "\"rate\"");
    assert!(tk_fails(&third, &estimate_base())
        .iter()
        .any(|p| p.contains("not one of the two")));
    // A date that is not a full date; an empty `by`.
    let bad_date = TK_ENTRY.replace("2026-11-21", "2026-11");
    assert!(tk_fails(&bad_date, &estimate_base())
        .iter()
        .any(|p| p.contains("not a full date")));
    let no_by = TK_ENTRY.replace("by = \"the architect\"", "by = \"\"");
    assert!(tk_fails(&no_by, &estimate_base())
        .iter()
        .any(|p| p.contains("`by` must not be empty")));
}

// Rule 6: an entry does not name its like classes; rule 8 is said when a
// class it names has the attribute estimated in another list.
#[test]
fn an_entry_naming_its_like_classes_is_refused_and_says_rule_8_where_one_is_estimated() {
    let named = format!("{TK_ENTRY}like_classes = [\"like-a-class\", \"like-b-class\"]\n");
    let problems = tk_fails(&named, &estimate_base());
    assert_one(
        &problems,
        &["tk1", "names its like classes", "(decision 0207, rule 6)"],
    );
    assert!(!problems[0].contains("rule 8"), "{problems:#?}");
    // Another list estimates like-b-class's light displacement: the message
    // adds the rule-8 sentence for that class, not for the other.
    let others = BTreeMap::from([(
        "other.toml".to_string(),
        "[[estimate]]\nclass = \"like-b-class\"\nattribute = \"displacement_light_lt\"\nmethod = \"ratio\"\nfrom = \"deadweight_lt\"\nby = \"a\"\ndate = \"2026-11-21\"\nreason = \"r\"\n".to_string(),
    )]);
    let problems: Vec<String> = oob_derive::derive_among(
        "list.toml",
        &tk_list("", &named),
        &air_rules(""),
        &estimate_base(),
        &others,
    )
    .expect_err("problems")
    .iter()
    .map(ToString::to_string)
    .collect();
    // Two problems: the entry's own, and the like class the tool finds
    // with an estimated attribute (rule 8 again, for the figure).
    assert_eq!(problems.len(), 2, "{problems:#?}");
    for want in [
        "names its like classes",
        "class like-b-class has its displacement_light_lt estimated in other.toml",
        "an estimate never rests on an estimate (decision 0207, rule 8)",
    ] {
        assert!(problems[0].contains(want), "`{want}` in {problems:#?}");
    }
    assert!(
        !problems[0].contains("class like-a-class has"),
        "{problems:#?}"
    );
}

// Rule 8: a like class the tool finds that has either attribute estimated in
// another list fails the estimate (a class entry, or an entry for a ship of
// the class; either attribute).
#[test]
fn a_like_class_with_an_attribute_estimated_in_another_list_fails_the_estimate() {
    let cases = [
        ("class", "like-b-class", "displacement_light_lt"),
        ("class", "like-b-class", "deadweight_lt"),
        ("ship", "lb1", "displacement_light_lt"),
        ("ship", "lb1", "deadweight_lt"),
    ];
    for (kind, subject, attribute) in cases {
        let other = format!(
            "[[estimate]]\n{kind} = \"{subject}\"\nattribute = \"{attribute}\"\nmethod = \"ratio\"\nfrom = \"x_lt\"\nby = \"a\"\ndate = \"2026-11-21\"\nreason = \"r\"\n"
        );
        let others = BTreeMap::from([("other.toml".to_string(), other)]);
        let result = oob_derive::derive_among(
            "list.toml",
            &tk_list("", TK_ENTRY),
            &air_rules(""),
            &estimate_base(),
            &others,
        );
        let problems: Vec<String> = result
            .expect_err("rule 8")
            .iter()
            .map(ToString::to_string)
            .collect();
        assert!(
            problems.iter().any(|p| p.contains("tk1")
                && p.contains("class like-b-class")
                && p.contains("estimated in other.toml")
                && p.contains("rule 8")),
            "{kind} {subject} {attribute}: {problems:#?}"
        );
    }
    // The list's own text among the others changes nothing, and an unrelated
    // estimate in another list changes nothing.
    let unrelated = BTreeMap::from([
        ("list.toml".to_string(), TK_ENTRY.to_string()),
        (
            "other.toml".to_string(),
            "[[estimate]]\nclass = \"like-b-class\"\nattribute = \"max_speed_kn\"\nmethod = \"ratio\"\nfrom = \"x\"\nby = \"a\"\ndate = \"2026-11-21\"\nreason = \"r\"\n"
                .to_string(),
        ),
        ("not_a_list.toml".to_string(), "this is not = toml = at all".to_string()),
    ]);
    let outputs = oob_derive::derive_among(
        "list.toml",
        &tk_list("", TK_ENTRY),
        &air_rules(""),
        &estimate_base(),
        &unrelated,
    )
    .expect("clean");
    assert_eq!(source_of(&outputs, "1000", "toughness")[2], "130");
}

// Rule 8, within the list: an estimate worked from an attribute the list also
// estimates for her.
#[test]
fn an_estimate_does_not_rest_on_another_estimate_of_the_same_ship() {
    // Her cargo by ratio from her light displacement, which is itself
    // estimated: refused. (No class cargo row and a gap row, so that the
    // entry is otherwise allowed.)
    let mut files = estimate_base();
    remove_row(&mut files, "ship_class_facts.csv", 205);
    append_lines(&mut files, "gaps.csv", "ship,tk1,cargo_capacity_lt\n");
    let both = format!(
        "{TK_ENTRY}\n[[estimate]]\nship = \"tk1\"\nattribute = \"cargo_capacity_lt\"\nmethod = \"ratio\"\nfrom = \"displacement_light_lt\"\nby = \"a\"\ndate = \"2026-11-21\"\nreason = \"r\"\n"
    );
    let problems = tk_fails(&both, &files);
    assert!(
        problems
            .iter()
            .any(|p| p.contains("which the list also estimates") && p.contains("rule 8")),
        "{problems:#?}"
    );
}

// An entry no figure reads is a problem.
#[test]
fn an_entry_read_by_no_figure_is_a_problem() {
    // displacement_standard_lt is not read for an oiler, whose toughness is
    // from her light displacement.
    let unused = format!(
        "{TK_ENTRY}\n[[estimate]]\nship = \"tk1\"\nattribute = \"displacement_standard_lt\"\nmethod = \"ratio\"\nfrom = \"deadweight_lt\"\nby = \"a\"\ndate = \"2026-11-21\"\nreason = \"r\"\n"
    );
    let problems = tk_fails(&unused, &estimate_base());
    assert_one(
        &problems,
        &[
            "tk1",
            "displacement_standard_lt",
            "read by no figure of a listed ship",
        ],
    );
}

// An entry naming a ship that is not on the list is refused.
#[test]
fn an_entry_for_a_ship_not_in_the_list_is_refused() {
    let entry = TK_ENTRY.replace("\"tk1\"", "\"tk2\"");
    let problems = tk_fails(&entry, &estimate_base());
    assert!(
        problems
            .iter()
            .any(|p| p.contains("ship `tk2` is not in ships")),
        "{problems:#?}"
    );
}

// Rule 5, as her sisters: the least of the readable rows of the other ships
// of her class; a sister whose row cannot be read on the date is passed
// over. Two entries make "2 attributes" in the check's line.
// tk2 12,000, tk3 11,000 -> the least 11,000; with tk3's row unconfirmed it
// is 12,000.
#[test]
fn as_her_sisters_is_the_least_of_the_rows_her_sisters_can_be_read_to_give() {
    let mut files = estimate_base();
    // No class cargo row: the cargo is hers by her sisters.
    remove_row(&mut files, "ship_class_facts.csv", 205);
    append_lines(&mut files, "gaps.csv", "ship,tk1,cargo_capacity_lt\n");
    append_lines(
        &mut files,
        "ship_facts.csv",
        &[
            fact(202, "tk2", "cargo_capacity_lt", "12000"),
            fact(203, "tk3", "cargo_capacity_lt", "11000"),
        ]
        .map(|l| l + "\n")
        .concat(),
    );
    let sisters = "[[estimate]]\nship = \"tk1\"\nattribute = \"cargo_capacity_lt\"\nmethod = \"sisters\"\nby = \"the architect\"\ndate = \"2026-11-21\"\nreason = \"her sisters\"\n";
    let tables = format!("{TK_ENTRY}\n{sisters}");
    let outputs = tk_ok(&tables, &files);
    let cargo = source_of(&outputs, "1000", "cargo_capacity_t");
    assert_eq!(cargo[2], "11000", "{cargo:?}");
    assert!(
        cargo[3].starts_with("estimated, not read from a row (decision 0207)"),
        "{cargo:?}"
    );
    assert!(cargo[5].contains("estimated as her sisters"), "{cargo:?}");
    assert!(
        cargo[5].contains("tk2 12000") && cargo[5].contains("tk3 11000"),
        "{cargo:?}"
    );
    assert_eq!(cargo[4], "ship_facts.csv:202 ship_facts.csv:203");
    assert_eq!(
        records(&outputs.class_csv)[0].last().unwrap(),
        "cargo_capacity_t toughness"
    );
    assert_eq!(
        outputs.estimated[0],
        "2 attributes estimated (decision 0207), for tk1"
    );
    assert_eq!(outputs.estimated.len(), 3);
    // tk3's row unconfirmed: passed over, and tk2's 12,000 is the least.
    replace_row(
        &mut files,
        "ship_facts.csv",
        203,
        fact_row(
            203,
            "tk3",
            "cargo_capacity_lt",
            "11000",
            "",
            "",
            "low",
            "unconfirmed",
        ),
    );
    let outputs = tk_ok(&tables, &files);
    assert_eq!(source_of(&outputs, "1000", "cargo_capacity_t")[2], "12000");
    // No sister with a readable row: the estimate fails.
    remove_row(&mut files, "ship_facts.csv", 202);
    let problems = tk_fails(&tables, &files);
    assert_one(
        &problems,
        &[
            "tk1",
            "cargo_capacity_t",
            "no sister of her class has a readable row",
        ],
    );
}

// An oiler with no barrels row, and no entry for barrels, reads her fuel and
// cargo by weight and needs no barrel factor (decision 0207); an entry for
// the barrels attribute makes the cargo be read in barrels: the least of her
// sisters', 80,000, x 0.1516 = 12,128, while her fuel is still by weight.
#[test]
fn an_oiler_reads_weight_unless_a_row_or_an_entry_gives_barrels() {
    let by_weight = tk_ok(TK_ENTRY, &estimate_base());
    assert_eq!(source_of(&by_weight, "1000", "fuel_capacity_t")[2], "1100");
    assert_eq!(
        source_of(&by_weight, "1000", "cargo_capacity_t")[2],
        "12487"
    );
    assert!(
        source_of(&by_weight, "1000", "cargo_capacity_t")[3].starts_with("cargo_capacity_lt"),
        "the cargo's rule is the weight rule"
    );
    assert!(
        !source_of(&by_weight, "1000", "cargo_capacity_t")[3].contains("fuel_oil_barrel_factor_lt"),
        "no barrel factor is read"
    );
    let mut files = estimate_base();
    append_lines(&mut files, "gaps.csv", "ship,tk1,cargo_oil_capacity_bbl\n");
    append_lines(
        &mut files,
        "ship_facts.csv",
        &[
            fact(202, "tk2", "cargo_oil_capacity_bbl", "100000"),
            fact(203, "tk3", "cargo_oil_capacity_bbl", "80000"),
        ]
        .map(|l| l + "\n")
        .concat(),
    );
    let barrels = "[[estimate]]\nship = \"tk1\"\nattribute = \"cargo_oil_capacity_bbl\"\nmethod = \"sisters\"\nby = \"a\"\ndate = \"2026-11-21\"\nreason = \"her sisters\"\n";
    let tables = format!("{TK_ENTRY}\n{barrels}");
    // The factor is wanted now and there is none.
    let problems = tk_fails(&tables, &files);
    assert!(
        problems
            .iter()
            .any(|p| p.contains("fuel_oil_barrel_factor_lt")),
        "{problems:#?}"
    );
    append_lines(
        &mut files,
        "ship_class_facts.csv",
        &(fact(240, "jp-tk-class", "fuel_oil_barrel_factor_lt", "0.1516") + "\n"),
    );
    let outputs = tk_ok(&tables, &files);
    let cargo = source_of(&outputs, "1000", "cargo_capacity_t");
    // 80,000 x 0.1516 = 12,128.
    assert_eq!(cargo[2], "12128", "{cargo:?}");
    assert!(
        cargo[3].starts_with("estimated, not read from a row (decision 0207)"),
        "{cargo:?}"
    );
    assert!(cargo[3].contains("fuel_oil_barrel_factor_lt"), "{cargo:?}");
    // Her fuel stays by weight: no barrels row for it.
    assert_eq!(source_of(&outputs, "1000", "fuel_capacity_t")[2], "1100");
    assert_eq!(
        records(&outputs.class_csv)[0].last().unwrap(),
        "cargo_capacity_t toughness"
    );
}

// `anti_aircraft_unknown_means_none`: a ship with no fit row of either slot
// has the figure 0 with the assumption's note and a line in the header; with
// a fit row, or with no such key, nothing is noted.
#[test]
fn the_anti_aircraft_assumption_is_noted_where_used_and_not_where_a_fit_exists() {
    let keys = "anti_aircraft_unknown_means_none = [\"tk1\"]";
    let outputs = ok_text(&tk_list(keys, TK_ENTRY), &air_rules(""), &estimate_base());
    let aa = source_of(&outputs, "1000", "anti_aircraft");
    assert_eq!(aa[2], "0", "{aa:?}");
    assert!(
        aa[5].contains("assumption of the scenario, not a fact: anti-aircraft guns unknown in the facts, treated as none"),
        "{aa:?}"
    );
    let header = comments(&outputs.class_csv);
    assert!(
        header.contains("Anti-aircraft assumptions used (decision 0207):"),
        "{header}"
    );
    assert!(
        header.contains("tk1: anti-aircraft guns unknown in the facts, treated as none"),
        "{header}"
    );
    // No such key: no note and no header line.
    let plain = tk_ok(TK_ENTRY, &estimate_base());
    assert!(!source_of(&plain, "1000", "anti_aircraft")[5].contains("assumption"));
    assert!(!comments(&plain.class_csv).contains("Anti-aircraft assumptions"));
    // A fit row of her class: counted (2 heavy x 1 = 2), and not an
    // assumption.
    let mut files = estimate_base();
    add_row(
        &mut files,
        "fits.csv",
        fit_row(
            40,
            "ship_class",
            "jp-tk-class",
            "heavy_aa",
            "weapon",
            "aa-h",
            "2",
            ("", ""),
            "a",
            "preferred",
        ),
    );
    let outputs = ok_text(&tk_list(keys, TK_ENTRY), &air_rules(""), &files);
    let aa = source_of(&outputs, "1000", "anti_aircraft");
    assert_eq!(aa[2], "2", "{aa:?}");
    assert!(!aa[5].contains("assumption"), "{aa:?}");
    assert!(comments(&outputs.class_csv)
        .contains("Anti-aircraft assumptions used (decision 0207): none"));
    // A ship the key names must be in ships.
    let problems = derive_text(
        &tk_list("anti_aircraft_unknown_means_none = [\"nobody\"]", TK_ENTRY),
        &air_rules(""),
        &estimate_base(),
    )
    .expect_err("a problem");
    assert!(
        problems
            .iter()
            .any(|p| p.contains("`nobody` is not in ships")),
        "{problems:#?}"
    );
}

// `run` gives the check's lines for the list on disk and reads the other
// lists of its folder for rule 8; a list with no entry gives none.
#[test]
fn run_gives_the_estimated_lines_and_reads_the_lists_beside_it() {
    let dir = scratch("estimates");
    let files = estimate_base();
    std::fs::write(dir.join("derivation/rules.toml"), air_rules("")).unwrap();
    for (name, text) in &files {
        std::fs::write(dir.join("oob").join(name), text).unwrap();
    }
    let list_path = dir.join("derivation/list.toml");
    std::fs::write(&list_path, tk_list("", TK_ENTRY)).unwrap();
    match run(&list_path, &dir.join("oob"), true).expect("run") {
        Outcome::Clean {
            estimated, written, ..
        } => {
            assert!(!written);
            assert_eq!(estimated.len(), 2, "{estimated:?}");
            assert_eq!(
                estimated[0],
                "1 attribute estimated (decision 0207), for tk1"
            );
            assert!(estimated[1].starts_with("tk1 displacement_light_lt: by ratio"));
        }
        other => panic!("{other:?}"),
    }
    // A list with no entry (and a row, so nothing needs one).
    let mut with_row = estimate_base();
    append_lines(
        &mut with_row,
        "ship_class_facts.csv",
        &(fact(230, "jp-tk-class", "displacement_light_lt", "5000") + "\n"),
    );
    std::fs::write(
        dir.join("oob/ship_class_facts.csv"),
        &with_row["ship_class_facts.csv"],
    )
    .unwrap();
    std::fs::write(&list_path, tk_list("", "")).unwrap();
    match run(&list_path, &dir.join("oob"), true).expect("run") {
        Outcome::Clean { estimated, .. } => assert!(estimated.is_empty(), "{estimated:?}"),
        other => panic!("{other:?}"),
    }
    // Rule 8 across the files of the folder: a list beside it estimates
    // like-b-class's deadweight.
    std::fs::write(
        dir.join("oob/ship_class_facts.csv"),
        &estimate_base()["ship_class_facts.csv"],
    )
    .unwrap();
    std::fs::write(&list_path, tk_list("", TK_ENTRY)).unwrap();
    std::fs::write(
        dir.join("derivation/other.toml"),
        "[[estimate]]\nship = \"lb1\"\nattribute = \"deadweight_lt\"\nmethod = \"ratio\"\nfrom = \"displacement_light_lt\"\nby = \"a\"\ndate = \"2026-11-21\"\nreason = \"r\"\n",
    )
    .unwrap();
    match run(&list_path, &dir.join("oob"), true).expect("run") {
        Outcome::Problems(problems) => {
            let text: Vec<String> = problems.iter().map(ToString::to_string).collect();
            assert!(
                text.iter().any(|p| p.contains("class like-b-class")
                    && p.contains("estimated in other.toml")
                    && p.contains("rule 8")),
                "{text:#?}"
            );
        }
        other => panic!("{other:?}"),
    }
}
