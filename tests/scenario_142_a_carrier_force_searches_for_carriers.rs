//! Scenario 142: a carrier force searches for carriers.
//!
//! Proves decision 0250. The pure function's calculation (A) is the
//! architect's hand calculation, set down in the doc comment of
//! `the_half_circle_of_decision_0250` in `crates/sim-staff/src/air.rs`. The
//! statements of the scenario (B) are the architect's, given before the build;
//! the layout's bearings are his hand calculation below. A mismatch goes back
//! to the architect.
//!
//! # The architect's hand calculation (A, the pure function)
//!
//! Given today's narrow arc s..e clockwise on the ten-degree lines (before
//! the 30 degrees are added): w = (e - s) mod 360; if w + 60 >= 180 (the
//! widened arc is a half circle or more), today's widened arc stands; else
//! middle = s + ((w/2 + 5) div 10) x 10 and the arc is middle - 90 .. middle
//! + 90, mod 360.
//!
//! - A1. 140..150 gives w 10, half 5 rounds up to 10, middle 150: 060..240.
//! - A2. 100..170 gives w 70, half 35 rounds to 40, middle 140: 050..230.
//! - A3. 350..010 gives w 20, half 10, middle 000: 270..090.
//! - A4. 200..200 gives w 0, middle 200: 110..290.
//! - A5. 100..210 gives w 110, widened 170: half 55 rounds to 60, middle 160:
//!   070..250.
//! - A6. 100..220 gives w 120, widened 070..250 is 180: it stands.
//! - A7. 090..250: widened 060..280 is 220: it stands.
//! - A8. No narrow arc (no threat, or threats spanning 300 or more: the whole
//!   circle): it stands.
//!
//! # The statements (B)
//!
//! - B1. Day 1 morning: a carrier force whose command's picture holds an enemy
//!   base and no contact on a carrier is ordered the half circle about the
//!   middle of its narrow arc, and the staff's reason says it holds no
//!   carrier contact and names the middle bearing.
//! - B2. An enemy carrier force standing outside today's widened arc and
//!   inside the half circle: today's arc gives no search roll on it, the half
//!   circle gives one (a search event on it exists, whatever the roll).
//! - B3. The morning after that command's picture holds a contact believed a
//!   carrier, the force's arc is today's (the contact among its threats) and
//!   the reason does not speak of a half circle.
//! - B4. With command levels on, a carrier contact held by the side but not in
//!   the force's command's picture does not end the half circle.
//! - B5. A group whose arc the commander holds is not touched.
//! - B6. A base's search arc on the same map is as today's rule gives it.
//! - B7. A force whose widened arc is 180 or more keeps it, and the reason
//!   does not speak of a half circle.
//!
//! # The layout and the architect's hand calculation of its bearings
//!
//! Hexes: C (task force 1, class 4 carrier with fighters and six scouts of
//! radius 300 nm) at (0,0); the Japanese base J at (0,5); the Japanese
//! carrier force F at (5,0); the Allied base A at (-6,0). Hexes are 40 nm:
//! east = 40 x (q + r/2), south = 34.641 x r. The following is the
//! architect's hand calculation.
//!
//! - J (0,5) from C (0,0): east 100, south 173.2; bearing 180 - atan(100 /
//!   173.2) = 180 - 30 = 150. Narrow arc 140..150; widened 110..180; w 10,
//!   half 5 rounds up to 10, middle 150; half circle 060..240.
//! - F (5,0) from C: east 200, south 0; bearing 090 at 200 nm; outside
//!   110..180, inside 060..240. Chance of a sighting on a roll, six scouts of
//!   sweep 20 nm over 180 degrees at 200 nm: 57.295779 x 6 x 20 / (200 x
//!   180) = 0.190985.
//! - With F held: threats at 090 and 150; narrow 090..150; widened 060..180;
//!   a carrier contact is held, so it stands.
//! - B7, a cruiser contact at (-5,0): bearing 270; threats at 150 and 270;
//!   narrow 150..270, w 120; widened 120..300 is 180 degrees; it stands.
//! - Base A (-6,0) to J: east 100 + 240 = 340, south 173.2; bearing 90 +
//!   atan(173.2 / 340) = 90 + 27.0 = 117. Narrow 110..120; widened 080..150.
//!   With F (due east, 090): narrow 090..120; widened 060..150.

use std::collections::BTreeMap;
use std::path::PathBuf;

use sim_core::command::StaffDecisions;
use sim_core::events::{Event, EventKind};
use sim_core::ids::{AirGroupId, TaskForceId};
use sim_core::orders::{AirGroupOrder, OrderKind};
use sim_core::state::Side;
use sim_data::Scenario;
use sim_staff::{as_staffs, staffs};

use crate::common;
use crate::common::replace_once as changed;

fn path() -> PathBuf {
    common::data_dir().join(
        "scenarios/a-carrier-force-searches-for-carriers/142_a_carrier_force_searches_for_carriers.toml",
    )
}

fn text() -> String {
    std::fs::read_to_string(path()).expect("the scenario file reads")
}

/// The seed at which the scouts sight F in the first morning (a roll of
/// 0.190985 on each search).
fn sighting(text: &str) -> String {
    changed(text, "seed = 1942", "seed = 4")
}

/// Command levels on, with the contact of a carrier at F's hex.
fn levels_on(text: &str) -> String {
    let t = changed(
        text,
        "placeholder = true\n",
        "placeholder = true\ncommand_levels = true\n",
    );
    changed(
        &t,
        "air_combat = \"../../reference/air_combat.toml\"\n",
        "air_combat = \"../../reference/air_combat.toml\"\nreports = \"../../reference/reports_placeholder_scenario_62.toml\"\n",
    )
}

const CONTACT: &str = "\n[[contact]]\nside = \"allied\"\nq = 5\nr = 0\nship_count = 1\nkind = \"carrier\"\nage_pulses = 0\n";

/// A carrier contact seen by base A's command alone, command levels on.
fn contact_of_base_a_alone(text: &str) -> String {
    format!("{}{}seen_by = {{ base = 1 }}\n", levels_on(text), CONTACT)
}

/// The same contact told to every command, command levels on.
fn contact_told_to_all(text: &str) -> String {
    format!("{}{}", levels_on(text), CONTACT)
}

/// The commander's own arc on the scouts, held.
fn held_arc(text: &str) -> String {
    format!(
        "{text}\n[[order]]\nday = 1\nside = \"allied\"\nair_group = 2\nkind = \"set_air_mission\"\nmission = \"search\"\n\n[[order]]\nday = 1\nside = \"allied\"\nair_group = 2\nkind = \"set_search_arc\"\nfrom_deg = 0\nto_deg = 40\nrange_nm = 300\n\n[[command]]\nday = 1\nside = \"allied\"\nkind = \"hold\"\nair_group = 2\nsetting = \"search_arc\"\n"
    )
}

/// A cruiser to the west at (-5,0), which widens the arc to 180.
fn cruiser_west(text: &str) -> String {
    format!("{text}\n[[contact]]\nside = \"allied\"\nq = -5\nr = 0\nship_count = 1\nkind = \"cruiser\"\nage_pulses = 0\n")
}

/// A cover intent for base A with a group of flying boats.
fn cover_from_base_a(text: &str) -> String {
    format!("{text}\n[[air_group]]\nid = 3\nname = \"Placeholder flying boats 3\"\nside = \"allied\"\nbase = 1\naircraft_type = 1\nready = 6\n\n[[command]]\nday = 1\nside = \"allied\"\nkind = \"set_intent\"\nintent = 2\nintent_kind = \"cover\"\nbase = 1\n\n[[command]]\nday = 1\nside = \"allied\"\nkind = \"set_limit\"\nlimit = \"forces\"\nintent = 2\nair_groups = [3]\n")
}

struct Played {
    handed: BTreeMap<u32, StaffDecisions>,
    events: Vec<Event>,
}

fn play(text: &str) -> Played {
    let mut scenario: Scenario =
        common::from_text_with(text, &path(), &common::frozen()).expect("the scenario loads");
    let held = staffs();
    let mut handed = BTreeMap::new();
    loop {
        let day = scenario.world.day() + 1;
        let summary = scenario
            .next_day_watched(as_staffs(&held), &mut |_, _| {})
            .expect("a day resolves");
        if summary.is_none() {
            break;
        }
        handed.insert(
            day,
            scenario
                .world
                .staff_handed_in()
                .get(&Side::Allied)
                .cloned()
                .unwrap_or_default(),
        );
    }
    Played {
        handed,
        events: scenario.world.events().iter().cloned().collect(),
    }
}

impl Played {
    /// The search arc the staff ordered `group` on `day`, and the words of
    /// the reason it gave.
    fn arc_of(&self, day: u32, group: u32) -> Option<((u32, u32), String)> {
        self.handed[&day].orders.iter().find_map(|o| match &o.kind {
            OrderKind::AirGroup {
                target,
                order:
                    AirGroupOrder::SetSearchArc {
                        from_deg, to_deg, ..
                    },
            } if *target == AirGroupId::new(group) => {
                Some(((*from_deg as u32, *to_deg as u32), o.reason.worked.clone()))
            }
            _ => None,
        })
    }

    /// The arcs the scouts flew, in the order they flew them.
    fn flown(&self, group: u32) -> Vec<(u32, u32)> {
        self.events
            .iter()
            .filter_map(|e| match &e.kind {
                EventKind::SearchFlown {
                    air_group,
                    from_deg,
                    to_deg,
                    ..
                } if *air_group == AirGroupId::new(group) => Some((*from_deg, *to_deg)),
                _ => None,
            })
            .collect()
    }

    /// The rolls of group `group` on task force `force`: (distance in nm,
    /// sighted).
    fn rolls(&self, group: u32, force: u32) -> Vec<(String, bool)> {
        self.events
            .iter()
            .filter_map(|e| match &e.kind {
                EventKind::SearchAttempt {
                    air_group,
                    task_force,
                    distance_nm,
                    sighted,
                    ..
                } if *air_group == AirGroupId::new(group)
                    && *task_force == TaskForceId::new(force) =>
                {
                    Some((distance_nm.to_string(), *sighted))
                }
                _ => None,
            })
            .collect()
    }
}

#[test]
fn b1_the_half_circle_with_no_carrier_contact() {
    let played = play(&text());
    let (arc, said) = played.arc_of(1, 2).expect("the scouts are given an arc");
    assert_eq!(arc, (60, 240));
    assert!(
        said.contains("holds no contact believed a carrier"),
        "{said}"
    );
    assert!(said.contains("half circle about 150"), "{said}");
}

#[test]
fn b2_a_carrier_outside_today_s_arc_and_inside_the_half_circle_is_rolled_on() {
    let played = play(&text());
    // Today's widened arc is 110 to 180 and F lies at 090.
    assert_eq!(played.flown(2)[0], (60, 240));
    let rolls = played.rolls(2, 2);
    assert!(!rolls.is_empty());
    assert_eq!(rolls[0].0, "200");
}

#[test]
fn b3_the_morning_after_a_carrier_is_held_the_arc_is_today_s() {
    let played = play(&sighting(&text()));
    assert!(played.rolls(2, 2)[0].1, "the first roll sights F");
    let (arc, said) = played.arc_of(2, 2).expect("an arc on day 2");
    assert_eq!(arc, (60, 180));
    assert!(!said.contains("half circle"), "{said}");
}

#[test]
fn b4_a_carrier_contact_outside_the_command_s_picture_does_not_end_the_half_circle() {
    let played = play(&contact_of_base_a_alone(&text()));
    let (arc, said) = played.arc_of(1, 2).expect("an arc on day 1");
    assert_eq!(arc, (60, 240));
    assert!(said.contains("half circle about 150"), "{said}");
    // Told to every command, the same contact ends it; so with command levels
    // off.
    let told = play(&contact_told_to_all(&text()));
    let (arc, said) = told.arc_of(1, 2).expect("an arc on day 1");
    assert_eq!(arc, (60, 180));
    assert!(!said.contains("half circle"), "{said}");
    let off = play(&format!("{}{}", text(), CONTACT));
    assert_eq!(off.arc_of(1, 2).expect("an arc").0, (60, 180));
}

#[test]
fn b5_a_held_arc_is_not_touched() {
    let played = play(&held_arc(&text()));
    for day in 1..=2 {
        assert_eq!(played.arc_of(day, 2), None, "day {day}");
    }
    assert_eq!(played.flown(2), vec![(0, 40); 4]);
}

#[test]
fn b6_a_base_s_arc_is_as_today() {
    let played = play(&cover_from_base_a(&text()));
    assert_eq!(played.arc_of(1, 3).expect("an arc").0, (80, 150));
    assert!(!played.arc_of(1, 3).unwrap().1.contains("half circle"));
    // With F sighted on day 1 the base's arc takes it as a threat, as today.
    let sighted = play(&cover_from_base_a(&sighting(&text())));
    assert_eq!(sighted.arc_of(2, 3).expect("an arc").0, (60, 150));
    assert!(!sighted.arc_of(2, 3).unwrap().1.contains("half circle"));
}

#[test]
fn b7_a_widened_arc_of_180_stands() {
    let played = play(&cruiser_west(&text()));
    let (arc, said) = played.arc_of(1, 2).expect("an arc on day 1");
    assert_eq!(arc, (120, 300));
    assert!(!said.contains("half circle"), "{said}");
}
