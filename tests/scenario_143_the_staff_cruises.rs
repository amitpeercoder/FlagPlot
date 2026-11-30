//! Scenario 143: the staff cruises unless it chases.
//!
//! Proves decision 0247. The statements and every number here are the
//! architect's, written on Nov 29, 2026 before any code. A mismatch goes back
//! to the architect, and nobody else changes a statement or a number here.
//!
//! # The setting
//!
//! A placeholder scenario made for the test, on a placeholder map of open
//! sea with no real ship: `data/scenarios/the-staff-cruises/
//! 143_the_staff_cruises.toml`, in a folder of its own (decision 0072). The
//! test builds its variants from the text of that file. It runs on the
//! frozen step 1 figures, with the fuelling figures and the two classes of
//! scenario 108.
//!
//! Hexes are 40 nm, and on open water every step is charged 40 nm. The night
//! is 12 hours and each daylight pulse 6, so a force under way all day steams
//! 24 hours. An order of the staff given on a morning acts from the night
//! that begins the next day.
//!
//! The ships:
//!
//! | Class | Cruise | Full | Fuel | Endurance at cruise | Burn at cruise |
//! | --- | --- | --- | --- | --- | --- |
//! | 4, placeholder carrier | 16 kn | 30 kn | 3,000 t | 9,000 nm | 3000 / 9000 = 0.333333 t a mile |
//! | 15, placeholder cruiser | 15 kn | 30 kn | 2,000 t | 8,000 nm | 2000 / 8000 = 0.25 t a mile |
//! | 16, placeholder destroyer | 15 kn | 30 kn | 500 t | 4,000 nm | 500 / 4000 = 0.125 t a mile |
//!
//! A force cruises at its slowest ship's cruise, 15 kn, and a ship in a slow
//! force burns at her own cruise rate a mile, never less. At full speed the
//! force makes 30 kn and a destroyer burns (30 / 15) squared = 4 times as
//! much, 0.5 t a mile: 1,000 nm on full tanks.
//!
//! The margins are the stand's: 1.5 at preserve the force, 1.2 at balanced,
//! 1 at press. Every statement is at balanced unless it says otherwise. The
//! destroyer is the ship that is short in every case, so only her fuel is
//! varied; the carrier's and the cruisers' tanks are full.
//!
//! Side A has:
//!
//! - **C, a carrier force:** one carrier of class 4 with an air group, and
//!   two destroyers of class 16. Its home port is base B at (0,0), a coast
//!   hex that fuels, where it begins stopped. It is ordered to operate at the
//!   hex H.
//! - **G, a surface force:** two cruisers of class 15 and two destroyers of
//!   class 16, stopped at sea at (0,10) with no home port, ordered to stand
//!   at a station X on the row r = 10. A base B2 that fuels lies 5 hexes
//!   (200 nm) by sea from X in every variant.
//!
//! There is no enemy and no contact unless a statement gives one.
//!
//! # Statements
//!
//! ## A carrier force goes to its hex at cruise
//!
//! 1. **It sails at cruise.** H is 12 hexes from B: 480 nm, 480 / 15 = 32
//!    hours at cruise, more than the night, and 480 / 30 = 16 hours at full
//!    speed. On the first morning the staff routes C to H with the speed
//!    cruise, and its line says cruise. Before this rule it ordered full
//!    speed and said "full speed, cruise taking 32 hours, more than the
//!    night's 12".
//! 2. **It arrives when cruise brings it.** C steams 180 nm in its first
//!    night, 90 in each daylight pulse, 360 in its first day, and the last
//!    120 nm in the first 8 hours of its second night: it is at H in the
//!    night pulse of its second day under way, after 32 hours' steaming.
//! 3. **What it burns.** Each destroyer burns 480 x 0.125 = 60 t and arrives
//!    with 440 of her 500. The carrier burns 480 x 0.333333 = 160 t, to the
//!    last place the arithmetic keeps, and arrives with 2,840.
//! 4. **The weighing on leaving.** Out and home is 960 nm. A destroyer needs
//!    960 x 0.125 x 1.2 = 144 t. With one destroyer's fuel set to 150 t, C
//!    sails. With it set to 140 t, C does not sail: it stays at B, and the
//!    staff's reason names that destroyer, the fuel aboard and the fuel
//!    needed. At press the need is 960 x 0.125 = 120 t: at 125 t it sails and
//!    at 115 t it does not.
//! 5. **It is not sent home on arriving.** With the destroyer at 150 t, she
//!    arrives with 90 t. The passage home at cruise times the margin is 480 x
//!    0.125 x 1.2 = 72 t. On the morning after C arrives it is on H, it is
//!    given no route, and it is not sent home for fuel.
//! 6. **A long passage.** H is 30 hexes from B: 1,200 nm. Out and home is
//!    2,400 nm and a destroyer needs 2400 x 0.125 x 1.2 = 360 t, less than
//!    her 500: C sails at cruise. It steams 360 nm in each of three days,
//!    1,080 nm, and the last 120 nm in the first 8 hours of its fourth
//!    night: 80 hours. Each destroyer burns 1200 x 0.125 = 150 t and arrives
//!    with 350. Before this rule C did not sail at all: at full speed out and
//!    home a destroyer needed 2400 x 0.5 x 1.2 = 1,440 t.
//!
//! ## A carrier force at sea
//!
//! 7. **Routed to its hex from the sea, at cruise.** C begins stopped at sea
//!    at (6,0), 6 hexes from B, its home port, with H at (12,0), 6 hexes on:
//!    240 nm, 16 hours at cruise and 8 at full speed. The passage out and
//!    home is 240 + 480 = 720 nm, and a destroyer needs 720 x 0.125 x 1.2 =
//!    108 t. With a destroyer at 115 t, C is routed to H at cruise. Before
//!    this rule it went at full speed, weighed for nothing.
//! 8. **Short, it is routed home.** With that destroyer at 100 t, C is not
//!    routed to H. It is routed to B at cruise, and the reason names the
//!    destroyer. The passage home is 240 nm and she burns 30 t.
//!
//! ## A chase
//!
//! 9. **Closing is at full speed.** C is on H with a contact held as a
//!    carrier at (1,0), 11 hexes (440 nm) from H: beyond the bombers' 250 nm
//!    and within the 360 + 250 = 610 nm of a night at full speed. The first
//!    hex on the row within 250 nm of it is (7,0), 5 hexes from H toward B:
//!    200 nm, 13.3 hours at cruise, more than the night, and 6.7 at full
//!    speed. Out 200 nm and from there home 280 nm: at full speed a
//!    destroyer needs (200 + 280) x 0.5 x 1.2 = 288 t and the carrier (200 +
//!    280) x 1.171875 x 1.2 = 675 t. With every destroyer at 288 t or more C
//!    closes, at full speed, exactly as before this rule: routed to (7,0) at
//!    full speed, arriving at hour 6.7 (D1 00:40).
//! 9a. **A chase the force can make within the night at cruise is made at
//!    cruise:** the contact at (2,0), the closing hex (8,0), 160 nm, 10.7
//!    hours at cruise; routed to (8,0) at cruise with no speed order; a
//!    destroyer needs 480 x 0.125 x 1.2 = 72 t and the carrier 480 x
//!    0.333333 x 1.2 = 192 t.
//! 10. **A force that cannot afford to close does not close.** The same as
//!    statement 9, with one destroyer at 280 t, less than 288: C does not
//!    close, as before this rule, and it is given no route toward the
//!    contact at cruise either, though at cruise she would need only 480 x
//!    0.125 x 1.2 = 72 t.
//! 10a. **A chase by a force with no home port is weighed by rule 4's
//!    measure at the chase's speed** (the architect's ruling of Nov 30,
//!    2026 on decision 0247). A force with no home port and no base that can
//!    fuel it, the contact at (1,0) as in statement 9: the closing hex is
//!    (7,0), 200 nm at full speed. A destroyer needs 200 x 0.5 x 1.2 = 120 t
//!    for the passage and a quarter of her 500 t, 125 t, beyond it: 245 t.
//!    At 245 t she closes at full speed; at 244 t she does not close, the
//!    reason names her, and she is given no route toward the contact. The
//!    carrier's figure is 200 x 1.171875 x 1.2 = 281.25 t plus a quarter of
//!    3,000 t, 750 t: 1,031.25 t by hand; the engine's fixed-point figure is
//!    1,031.249996.
//!
//! ## A force with no home port
//!
//! 11. **Cruise where the night is enough.** X is 4 hexes from G: 160 nm,
//!    10.7 hours at cruise. G is ordered at cruise, as before this rule.
//! 12. **Full speed where only full speed makes the night, and the fuel
//!    covers it.** X is 8 hexes: 320 nm, 21.3 hours at cruise and 10.7 at
//!    full speed. Out and on to B2 at full speed is 520 nm, and a destroyer
//!    needs 520 x 0.5 x 1.2 = 312 t. With full tanks G is ordered at full
//!    speed, as before this rule.
//! 13. **Cruise where the fuel does not cover full speed.** The same, with
//!    one destroyer at 300 t. At cruise she needs 520 x 0.125 x 1.2 = 78 t.
//!    G is ordered at cruise and goes, and the reason says the fuel does not
//!    cover full speed. Before this rule G did not go.
//! 14. **Cruise where neither speed makes the night.** X is 12 hexes: 480
//!    nm, 32 hours at cruise and 16 at full speed. G is ordered at cruise.
//!    Before this rule it was ordered at full speed. Out and on to B2 is 680
//!    nm and a destroyer needs 680 x 0.125 x 1.2 = 102 t.
//! 15. **Short at cruise, it does not go.** The same, with one destroyer at
//!    100 t. G is given no route and stays where it is, and the staff hands
//!    in the notice that the intent cannot be met, whose reason names that
//!    destroyer, the 100 t aboard and the 102 t needed.
//! 16. **No base that can fuel it: a quarter is kept.** B2's fuel is nothing
//!    and X is 12 hexes. The passage out burns 480 x 0.125 = 60 t, times the
//!    margin 72 t, and a quarter of a destroyer's capacity is 125 t: she
//!    needs 72 + 125 = 197 t. With one destroyer at 200 t G goes, at cruise.
//!    With her at 190 t G does not go, and the notice names her. Before this
//!    rule nothing was weighed and G went at full speed.
//!
//! ## The rest
//!
//! 17. **Back from an oiler at cruise.** A force that has fuelled from an
//!    oiler's force and is routed back to its station more than a night's
//!    cruise away is ordered at cruise, and its fuel is weighed at cruise.
//!    Before this rule it was weighed at cruise and ordered at full speed.
//! 18. **A bent way is weighed.** A carrier force with no home port serving
//!    a deny, for which the staff would choose a way that is not the
//!    shortest: where that way's miles at cruise times the margin, and a
//!    quarter of capacity beyond, are more than a destroyer has, that way is
//!    not chosen. Before this rule every way passed for such a force.
//! 19. **At preserve the force, always cruise,** a chase included, as before
//!    this rule.
//! 20. **What is not touched.** A stand's sortie from its home port, a
//!    bombardment and a supply run by night are given, in the scenarios that
//!    hold them today, the orders and reasons they were given before this
//!    rule.
//!
//! # Properties
//!
//! - **More fuel never stops a force or ends its operation sooner.** For C
//!   at B with H at 12 hexes, and for G with X at 12 hexes and B2 fuelling,
//!   with one destroyer's fuel at every 10 t from 0 to 500: once a value
//!   sails, every greater value sails; and wherever the force sails it is on
//!   its hex on the last morning of the game and has not been routed home.
//! - **No full speed but for a chase or a night's run.** In every game of
//!   this file the staff orders full speed only under statements 9 and 12.
//! - **Nothing stops at sea for want of fuel.** In every game of this file
//!   no force of side A records that it ran out of fuel.
//!
//! The tests are written by the build under these statements.

// The architect's statement numbers are list items in the doc comment above,
// which is left as written.
#![allow(clippy::doc_lazy_continuation)]

// ---------------------------------------------------------------- The harness

use std::collections::BTreeMap;
use std::path::PathBuf;

use sim_core::command::{NoticeKind, Reason, StaffDecisions, StaffOrder};
use sim_core::events::{Event, EventKind};
use sim_core::fixed::Fixed;
use sim_core::hex::Hex;
use sim_core::ids::TaskForceId;
use sim_core::orders::{OrderKind, SpeedSetting, TaskForceOrder};
use sim_core::state::{Side, TruthState};
use sim_data::Scenario;
use sim_staff::{as_staffs, staffs};

use crate::common;
use crate::common::replace_once as changed;
use crate::common::values::{at, force, hex, n, ship};

fn path() -> PathBuf {
    common::data_dir().join("scenarios/the-staff-cruises/143_the_staff_cruises.toml")
}

fn text() -> String {
    std::fs::read_to_string(path()).expect("the scenario file reads")
}

/// A game played with the doctrine's staffs: what the Allied staff handed in
/// each day, and the truth at the end of each day (index 0 is the start).
struct Played {
    handed: BTreeMap<u32, StaffDecisions>,
    truth: Vec<TruthState>,
    events: Vec<Event>,
}

fn play(text: &str) -> Played {
    play_with(text, &common::frozen())
}

fn play_with(text: &str, options: &sim_data::LoadOptions) -> Played {
    let mut scenario: Scenario =
        common::from_text_with(text, &path(), options).expect("the scenario loads");
    let held = staffs();
    let mut handed = BTreeMap::new();
    let mut truth = vec![scenario.world.umpire().clone()];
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
        truth.push(scenario.world.umpire().clone());
    }
    Played {
        handed,
        truth,
        events: scenario.world.events().iter().cloned().collect(),
    }
}

/// The task force order of an order of the staff, where it is one (the staff
/// also orders air groups, which these statements do not read).
fn target_of(o: &StaffOrder) -> Option<(TaskForceId, TaskForceOrder)> {
    match &o.kind {
        OrderKind::TaskForce { target, order } => Some((*target, order.clone())),
        _ => None,
    }
}

/// A reason's text: its calculation, its evidence and its bindings.
fn words(reason: &Reason) -> String {
    let evidence: Vec<&str> = reason.evidence.iter().map(|e| e.what.as_str()).collect();
    format!(
        "{} | {} | {}",
        reason.worked,
        evidence.join(" | "),
        reason.binding.join(" | ")
    )
}

impl Played {
    fn decisions(&self, day: u32) -> &StaffDecisions {
        &self.handed[&day]
    }

    /// The orders a day gave force `f`, but for the rules of engagement and
    /// radio silence, which these statements do not touch.
    fn orders_of(&self, day: u32, f: u32) -> Vec<TaskForceOrder> {
        self.decisions(day)
            .orders
            .iter()
            .filter_map(target_of)
            .filter(|(t, _)| *t == force(f))
            .map(|(_, o)| o)
            .filter(|o| {
                !matches!(
                    o,
                    TaskForceOrder::SetRulesOfEngagement { .. }
                        | TaskForceOrder::SetRadioSilence { .. }
                )
            })
            .collect()
    }

    /// The route a day gave `f`, if any, as its waypoints.
    fn route_of(&self, day: u32, f: u32) -> Option<Vec<Hex>> {
        self.orders_of(day, f).into_iter().find_map(|o| match o {
            TaskForceOrder::SetRoute { waypoints, .. } => Some(waypoints),
            _ => None,
        })
    }

    /// The speed a day set for `f`, if it set one.
    fn speed_of(&self, day: u32, f: u32) -> Option<SpeedSetting> {
        self.orders_of(day, f).into_iter().find_map(|o| match o {
            TaskForceOrder::SetSpeed(s) => Some(s),
            _ => None,
        })
    }

    /// Every reason of a day that serves intent `intent`, the orders' and
    /// the decisions to give none, as one text.
    fn said_of(&self, day: u32, intent: u32) -> String {
        let d = self.decisions(day);
        d.orders
            .iter()
            .map(|o| &o.reason)
            .chain(d.no_orders.iter())
            .filter(|r| r.serves.intent == Some(sim_core::ids::IntentId::new(intent)))
            .map(words)
            .collect::<Vec<_>>()
            .join("\n")
    }

    /// Every reason of a day, whatever intent it serves, as one text.
    fn said(&self, day: u32) -> String {
        let d = self.decisions(day);
        d.orders
            .iter()
            .map(|o| &o.reason)
            .chain(d.no_orders.iter())
            .map(words)
            .collect::<Vec<_>>()
            .join("\n")
    }

    fn cannot_meet(&self, day: u32) -> bool {
        self.decisions(day)
            .notices
            .iter()
            .any(|n| n.kind == NoticeKind::CannotMeet)
    }

    /// Where `f` is at the end of `day` (day 0 is the start).
    fn position(&self, day: usize, f: u32) -> Hex {
        self.truth[day].task_forces[&force(f)].position()
    }

    /// A ship's fuel at the end of `day`.
    fn fuel(&self, day: usize, id: u32) -> Fixed {
        self.truth[day].ships[&ship(id)].fuel_t
    }
}

// ------------------------------------------------------------- The variations

/// Destroyer `ship`'s fuel, in tons, instead of 500.
fn destroyer_fuel(text: &str, ship: u32, tons: i64) -> String {
    changed(
        text,
        &format!(
            "name = \"Placeholder destroyer {ship}\"\nclass = 16\nside = \"allied\"\nfuel_t = 500"
        ),
        &format!(
            "name = \"Placeholder destroyer {ship}\"\nclass = 16\nside = \"allied\"\nfuel_t = {tons}"
        ),
    )
}

/// H at `q` hexes east of B on the row r = 0.
fn h_at(text: &str, q: i32) -> String {
    changed(
        text,
        "task_force = 1\nhex = [12, 0]",
        &format!("task_force = 1\nhex = [{q}, 0]"),
    )
}

fn command(body: &str) -> String {
    format!("[[command]]\nday = 1\nside = \"allied\"\n{body}\n\n")
}

fn risk(text: &str, intent: u32, level: &str) -> String {
    at(
        text,
        "commands",
        &command(&format!(
            "kind = \"set_limit\"\nlimit = \"risk\"\nintent = {intent}\nrisk = \"{level}\""
        )),
    )
}

/// The station X of G and base B2 together at `q` hexes east of G.
fn x_at(text: &str, q: i32) -> String {
    let t = changed(text, "hex = [4, 10]", &format!("hex = [{q}, 10]"));
    changed(
        &t,
        "name = \"Placeholder base B2\"\nside = \"allied\"\nq = 4\nr = 5",
        &format!("name = \"Placeholder base B2\"\nside = \"allied\"\nq = {q}\nr = 5"),
    )
}

/// B's fuel stock, in tons, instead of 5,000.
fn b_fuel(text: &str, tons: i64) -> String {
    changed(
        text,
        "supply_t = 1000\nfuel_t = 5000",
        &format!("supply_t = 1000\nfuel_t = {tons}"),
    )
}

/// B2's fuel stock, in tons, instead of 5,000.
fn b2_fuel(text: &str, tons: i64) -> String {
    changed(
        text,
        "supply_t = 500\nfuel_t = 5000",
        &format!("supply_t = 500\nfuel_t = {tons}"),
    )
}

impl Played {
    /// The elapsed hours at which `f` arrived at the last waypoint of its
    /// route, each time it did.
    fn arrivals(&self, f: u32) -> Vec<(Hex, Fixed)> {
        self.events
            .iter()
            .filter_map(|e| match &e.kind {
                EventKind::TaskForceArrived {
                    task_force,
                    hex,
                    elapsed_hours,
                } if *task_force == force(f) => Some((*hex, *elapsed_hours)),
                _ => None,
            })
            .collect()
    }

    /// The tons ship `id` burned on `day`.
    fn burned(&self, day: u32, id: u32) -> Fixed {
        self.events
            .iter()
            .filter(|e| e.day == day)
            .filter_map(|e| match &e.kind {
                EventKind::FuelBurned {
                    ship: s, burned_t, ..
                } if *s == ship(id) => Some(*burned_t),
                _ => None,
            })
            .fold(Fixed::ZERO, |a, b| a + b)
    }

    /// Whether any force of the side ran out of fuel.
    fn ran_dry(&self) -> bool {
        self.events
            .iter()
            .any(|e| matches!(e.kind, EventKind::TaskForceOutOfFuel { .. }))
    }

    /// Whether any day's orders to `f` set full speed.
    fn ordered_full(&self, f: u32) -> bool {
        self.handed
            .keys()
            .any(|d| self.speed_of(*d, f) == Some(SpeedSetting::Full))
    }
}

/// C begins at sea at `(q, r)` instead of at B.
fn c_at(text: &str, q: i32, r: i32) -> String {
    changed(
        text,
        "q = 0\nr = 0\nmission = \"carrier\"",
        &format!("q = {q}\nr = {r}\nmission = \"carrier\""),
    )
}

/// A contact of one Allied-held carrier at `(q, 0)`.
fn contact(q: i32) -> String {
    format!(
        "[[contact]]\nside = \"allied\"\nq = {q}\nr = 0\nship_count = 1\nkind = \"carrier\"\nage_pulses = 0\n\n"
    )
}

// ---------------------------------------------------------------- Statements

#[test]
fn the_file_is_the_setting_the_doc_comment_describes() {
    let played = play(&text());
    let c = &played.truth[0].task_forces[&force(1)];
    assert_eq!(c.position(), hex(0, 0));
    assert_eq!(c.home_port, Some(sim_core::ids::BaseId::new(1)));
    assert_eq!(c.speed, SpeedSetting::Cruise);
    assert_eq!(c.ships.len(), 3);
    let g = &played.truth[0].task_forces[&force(2)];
    assert_eq!(g.position(), hex(0, 10));
    assert_eq!(g.home_port, None);
    assert_eq!(g.ships.len(), 4);
    assert_eq!(played.fuel(0, 1), n(3000));
    assert_eq!(played.fuel(0, 2), n(500));
}

/// Statement 1: C is routed to H, 12 hexes (480 nm), at cruise.
#[test]
fn statement_1_it_sails_at_cruise() {
    let played = play(&text());
    assert_eq!(played.route_of(1, 1), Some(vec![hex(12, 0)]));
    // It is already at cruise: no order for full speed, and none for speed.
    assert_eq!(played.speed_of(1, 1), None);
    assert!(!played.ordered_full(1));
    assert_eq!(
        played.truth[1].task_forces[&force(1)].speed,
        SpeedSetting::Cruise
    );
    let said = played.said_of(1, 1);
    assert!(said.contains("routed back to (12,0) at cruise"), "{said}");
    assert!(!said.contains("full speed"), "{said}");
    assert!(!said.contains("more than the night's 12"), "{said}");
}

/// Statement 2: 180 nm in the night, 90 in each daylight pulse: 360 in the
/// first day, at (9,0); the last 120 nm in the first 8 hours of the second
/// night: at H after 32 hours.
#[test]
fn statement_2_it_arrives_when_cruise_brings_it() {
    let played = play(&text());
    assert_eq!(played.position(1, 1), hex(9, 0));
    assert_eq!(played.position(2, 1), hex(12, 0));
    assert_eq!(played.arrivals(1), vec![(hex(12, 0), n(32))]);
}

/// Statement 3: each destroyer burns 480 x 0.125 = 60 t and arrives with
/// 440; the carrier burns 480 x 0.333333 = 160 t and arrives with 2,840.
#[test]
fn statement_3_what_it_burns() {
    let played = play(&text());
    assert_eq!(played.fuel(2, 2), n(440));
    assert_eq!(played.fuel(2, 3), n(440));
    let carrier = played.fuel(2, 1);
    println!("statement 3: the carrier arrives with {carrier} t");
    let low = "2839.99".parse::<Fixed>().unwrap();
    let high = "2840.01".parse::<Fixed>().unwrap();
    assert!(
        low <= carrier && carrier <= high,
        "the carrier has {carrier} t"
    );
}

/// Statement 4: out and home is 960 nm; a destroyer needs 144 t at balanced.
#[test]
fn statement_4_the_weighing_on_leaving() {
    let sails = |text: String| play(&text).route_of(1, 1).is_some();
    assert!(sails(destroyer_fuel(&text(), 2, 150)));
    let short = play(&destroyer_fuel(&text(), 2, 140));
    assert_eq!(short.route_of(1, 1), None, "C stays at B");
    assert_eq!(short.position(1, 1), hex(0, 0));
    let said = short.said_of(1, 1);
    assert!(
        said.contains("ship:2 has 140 t aboard against 144 t needed"),
        "{said}"
    );
    // At press the need is 120 t.
    let press = |tons: i64| risk(&destroyer_fuel(&text(), 2, tons), 1, "press");
    assert!(sails(press(125)));
    let short = play(&press(115));
    assert_eq!(short.route_of(1, 1), None);
    let said = short.said_of(1, 1);
    // The engine has her run dry short of the passage with 115 t, so its
    // words give "more than 115 t needed" (decision 0130's ruling of Nov 16).
    assert!(said.contains("ship:2 has 115 t aboard against"), "{said}");
}

/// Statement 5: with the destroyer at 150 t she arrives with 90 t; the
/// passage home at cruise times the margin is 72 t. C is on H, is given no
/// route and is not sent home.
#[test]
fn statement_5_it_is_not_sent_home_on_arriving() {
    let played = play(&destroyer_fuel(&text(), 2, 150));
    assert_eq!(played.fuel(2, 2), n(90));
    for day in 3..=6u32 {
        assert_eq!(played.route_of(day, 1), None, "day {day}: no route");
        assert_eq!(played.position(day as usize, 1), hex(12, 0));
    }
    let said = played.said_of(4, 1);
    assert!(
        said.contains("ship:2 has 90 t aboard against 72 t needed"),
        "{said}"
    );
    assert!(!said.contains("routed home"), "{said}");
}

/// Statement 6: H at 30 hexes, 1,200 nm: out and home a destroyer needs 360
/// t; C sails at cruise, 360 nm a day, and the last 120 nm in the first 8
/// hours of its fourth night: 80 hours. Each destroyer arrives with 350.
#[test]
fn statement_6_a_long_passage() {
    let played = play(&h_at(&text(), 30));
    assert_eq!(played.route_of(1, 1), Some(vec![hex(30, 0)]));
    assert!(!played.ordered_full(1));
    assert_eq!(played.position(1, 1), hex(9, 0));
    assert_eq!(played.position(2, 1), hex(18, 0));
    assert_eq!(played.position(3, 1), hex(27, 0));
    assert_eq!(played.position(4, 1), hex(30, 0));
    assert_eq!(played.arrivals(1), vec![(hex(30, 0), n(80))]);
    assert_eq!(played.fuel(4, 2), n(350));
    assert_eq!(played.fuel(4, 3), n(350));
    assert!(!played.ran_dry());
}

/// Statement 7: C at sea at (6,0), H at (12,0): out and home 720 nm; a
/// destroyer needs 108 t. At 115 t, C is routed to H at cruise.
#[test]
fn statement_7_routed_to_its_hex_from_the_sea_at_cruise() {
    let played = play(&destroyer_fuel(&c_at(&text(), 6, 0), 2, 115));
    assert_eq!(played.route_of(1, 1), Some(vec![hex(12, 0)]));
    assert!(!played.ordered_full(1));
    let said = played.said_of(1, 1);
    assert!(said.contains("at cruise"), "{said}");
    assert!(!said.contains("full speed"), "{said}");
}

/// Statement 8: with the destroyer at 100 t, C is routed home to B at
/// cruise, the reason names her, and she burns 30 t.
#[test]
fn statement_8_short_it_is_routed_home() {
    let played = play(&destroyer_fuel(&c_at(&text(), 6, 0), 2, 100));
    assert_eq!(played.route_of(1, 1), Some(vec![hex(0, 0)]));
    assert!(!played.ordered_full(1));
    let said = played.said_of(1, 1);
    assert!(
        said.contains("ship:2 has 100 t aboard against 108 t needed"),
        "{said}"
    );
    assert_eq!(played.position(1, 1), hex(0, 0));
    // She burns 30 t on the way (and is fuelled at B at once on arriving).
    assert_eq!(played.burned(1, 2), n(30));
}

/// C on H, with a contact of a carrier at (1,0): 440 nm from H, beyond the
/// bombers' reach of 250 nm, and the first hex along the row from which they
/// reach it is (7,0), 5 hexes from H toward B: 200 nm out and 280 nm from
/// there home.
fn chase(text: &str) -> String {
    let t = c_at(text, 12, 0);
    at(&t, "contacts", &contact(1))
}

/// Statement 9a's setup: the contact at (2,0), 400 nm from H, and the first
/// hex along the row from which the bombers reach it is (8,0), 160 nm out and
/// 320 nm from there home.
fn near_chase(text: &str) -> String {
    let t = c_at(text, 12, 0);
    at(&t, "contacts", &contact(2))
}

/// The nearest setup of the property below, built to see the chase at full
/// speed: the contact at (-2,0), so that the first hex within the bombers'
/// reach of it is (4,0), 8 hexes (320 nm) from H, 21.3 hours at cruise, and
/// 160 nm from there home: the same 480 nm out and home as statement 9 gives.
fn far_chase(text: &str) -> String {
    let t = c_at(text, 12, 0);
    at(&t, "contacts", &contact(-2))
}

/// Statement 9: with every destroyer at 288 t or more C closes at full
/// speed, to (7,0).
#[test]
fn statement_9_closing_is_at_full_speed() {
    let played = play(&chase(&text()));
    assert_eq!(played.route_of(1, 1), Some(vec![hex(7, 0)]));
    assert_eq!(played.speed_of(1, 1), Some(SpeedSetting::Full));
}

/// Statement 9a: a chase within the night at cruise is made at cruise.
#[test]
fn statement_9a_a_chase_within_the_night_is_made_at_cruise() {
    let played = play(&near_chase(&text()));
    assert_eq!(played.route_of(1, 1), Some(vec![hex(8, 0)]));
    assert_eq!(played.speed_of(1, 1), None);
    assert!(!played.ordered_full(1));
    let said = played.said_of(1, 1);
    assert!(
        said.contains("ship:2 has 500 t aboard against 72 t needed"),
        "{said}"
    );
    assert!(
        said.contains("ship:1 has 3000 t aboard against 192 t needed"),
        "{said}"
    );
}

/// Statement 10: with one destroyer at 280 t C does not close, and is given
/// no route toward the contact at cruise either.
#[test]
fn statement_10_a_force_that_cannot_afford_to_close_does_not_close() {
    let played = play(&destroyer_fuel(&chase(&text()), 2, 280));
    assert_eq!(played.route_of(1, 1), None);
    assert_eq!(played.speed_of(1, 1), None);
    assert!(!played.ordered_full(1));
}

/// The chase of statement 9 by a force with no home port and no base that
/// can fuel it: C's home port taken out, and B and B2 holding no fuel.
fn no_home_chase(text: &str) -> String {
    let t = changed(&chase(text), "home_port = 1\n", "");
    b2_fuel(&b_fuel(&t, 0), 0)
}

/// Statement 10a: with no home port and no base, the passage out and a
/// quarter of each ship's capacity beyond it: 245 t for a destroyer.
#[test]
fn statement_10a_a_chase_with_no_home_port_is_weighed_by_the_one_measure() {
    let closes = play(&destroyer_fuel(&no_home_chase(&text()), 2, 245));
    assert_eq!(closes.route_of(1, 1), Some(vec![hex(7, 0)]));
    assert_eq!(closes.speed_of(1, 1), Some(SpeedSetting::Full));
    let said = closes.said_of(1, 1);
    assert!(
        said.contains("ship:2 has 245 t aboard against 245 t needed"),
        "{said}"
    );
    assert!(
        said.contains("ship:1 has 3000 t aboard against 1031.249996 t needed"),
        "{said}"
    );
    let short = play(&destroyer_fuel(&no_home_chase(&text()), 2, 244));
    assert_eq!(short.route_of(1, 1), None);
    assert_eq!(short.speed_of(1, 1), None);
    let said = short.said_of(1, 1);
    assert!(
        said.contains("ship:2 has 244 t aboard against 245 t needed"),
        "{said}"
    );
}

/// Statement 11: X at 4 hexes, 160 nm, 10.7 hours at cruise: G at cruise.
#[test]
fn statement_11_cruise_where_the_night_is_enough() {
    let played = play(&text());
    assert_eq!(played.route_of(1, 2), Some(vec![hex(4, 10)]));
    assert_eq!(played.speed_of(1, 2), None);
    assert_eq!(
        played.truth[1].task_forces[&force(2)].speed,
        SpeedSetting::Cruise
    );
    assert_eq!(played.position(1, 2), hex(4, 10));
}

/// Statement 12: X at 8 hexes: 21.3 hours at cruise and 10.7 at full; out
/// and on to B2 at full speed is 520 nm and a destroyer needs 312 t: with
/// full tanks G is ordered at full speed.
#[test]
fn statement_12_full_speed_where_only_full_makes_the_night_and_the_fuel_covers_it() {
    let played = play(&x_at(&text(), 8));
    assert_eq!(played.speed_of(1, 2), Some(SpeedSetting::Full));
    assert_eq!(played.route_of(1, 2), Some(vec![hex(8, 10)]));
    assert_eq!(played.position(1, 2), hex(8, 10));
    let said = played.said_of(1, 2);
    assert!(
        said.contains("ship:6 has 500 t aboard against 312 t needed"),
        "{said}"
    );
}

/// Statement 13: the same with one destroyer at 300 t: at cruise she needs
/// 78 t. G is ordered at cruise and goes, and the reason says the fuel does
/// not cover full speed.
#[test]
fn statement_13_cruise_where_the_fuel_does_not_cover_full_speed() {
    let played = play(&destroyer_fuel(&x_at(&text(), 8), 6, 300));
    assert_eq!(played.route_of(1, 2), Some(vec![hex(8, 10)]));
    assert_eq!(played.speed_of(1, 2), None, "G is at cruise already");
    assert!(!played.ordered_full(2));
    let said = played.said_of(1, 2);
    assert!(
        said.contains("ship:6 has 300 t aboard against 78 t needed"),
        "{said}"
    );
    assert!(said.contains("does not cover full speed"), "{said}");
}

/// Statement 14: X at 12 hexes: 32 hours at cruise and 16 at full: G at
/// cruise. Out and on to B2 is 680 nm: a destroyer needs 102 t.
#[test]
fn statement_14_cruise_where_neither_speed_makes_the_night() {
    let played = play(&x_at(&text(), 12));
    assert_eq!(played.route_of(1, 2), Some(vec![hex(12, 10)]));
    assert_eq!(played.speed_of(1, 2), None);
    assert!(!played.ordered_full(2));
    let said = played.said_of(1, 2);
    assert!(
        said.contains("ship:6 has 500 t aboard against 102 t needed"),
        "{said}"
    );
}

/// Statement 15: the same with one destroyer at 100 t: G is given no route,
/// and the notice that the intent cannot be met names her, the 100 t aboard
/// and the 102 t needed.
#[test]
fn statement_15_short_at_cruise_it_does_not_go() {
    let played = play(&destroyer_fuel(&x_at(&text(), 12), 6, 100));
    assert_eq!(played.route_of(1, 2), None);
    assert_eq!(played.position(1, 2), hex(0, 10));
    assert!(played.cannot_meet(1));
    let said = played.said_of(1, 2);
    assert!(
        said.contains("ship:6 has 100 t aboard against 102 t needed"),
        "{said}"
    );
}

/// Statement 16: B2's fuel is nothing and X at 12 hexes: a destroyer needs
/// 72 + 125 = 197 t. At 200 t G goes at cruise; at 190 t it does not, and
/// the notice names her.
#[test]
fn statement_16_no_base_that_can_fuel_it_a_quarter_is_kept() {
    // Nearest setup: the doc comment makes B2 the only base, but the file
    // has B too, for C, and B would fuel G 763 nm away; B's fuel is cut to
    // nothing as well, so that no base can fuel it.
    let base = b_fuel(&b2_fuel(&x_at(&text(), 12), 0), 0);
    let goes = play(&destroyer_fuel(&base, 6, 200));
    assert_eq!(goes.route_of(1, 2), Some(vec![hex(12, 10)]));
    assert!(!goes.ordered_full(2));
    let said = goes.said_of(1, 2);
    assert!(
        said.contains("ship:6 has 200 t aboard against 197 t needed"),
        "{said}"
    );
    let stays = play(&destroyer_fuel(&base, 6, 190));
    assert_eq!(stays.route_of(1, 2), None);
    assert!(stays.cannot_meet(1));
    let said = stays.said_of(1, 2);
    assert!(
        said.contains("ship:6 has 190 t aboard against 197 t needed"),
        "{said}"
    );
}

/// Statement 19: at preserve the force, always cruise, a chase included.
#[test]
fn statement_19_at_preserve_the_force_always_cruise() {
    let t = risk(&chase(&text()), 1, "preserve");
    let played = play(&t);
    assert!(!played.ordered_full(1));
    let long = play(&risk(&h_at(&text(), 30), 1, "preserve"));
    assert_eq!(long.route_of(1, 1), Some(vec![hex(30, 0)]));
    assert!(!long.ordered_full(1));
}

/// Statement 20, in this scenario: a stand's sortie from its home port is
/// chosen as before. G stopped at B2, its home port, with X at 8 hexes (200
/// nm from B2) at press: 13.3 hours at cruise, more than the night, and 6.7
/// at full speed: it sorties at full speed, the station marked to stand at.
/// (A bombardment and a supply run by night are held by their own
/// scenarios, whose tests and baselines are unchanged.)
#[test]
fn statement_20_a_sortie_from_a_home_port_is_as_before() {
    let t = x_at(&text(), 8);
    let t = changed(
        &t,
        "q = 0\nr = 10\nmission = \"surface_combat\"",
        "q = 8\nr = 5\nmission = \"surface_combat\"\nhome_port = 2",
    );
    let played = play(&risk(&t, 2, "press"));
    assert_eq!(played.speed_of(1, 2), Some(SpeedSetting::Full));
    assert_eq!(played.route_of(1, 2), Some(vec![hex(8, 10), hex(8, 5)]));
}

// ---------------------------------------------------------------- Properties

/// More fuel never stops a force or ends its operation sooner: for C at B
/// with H at 12 hexes, and for G with X at 12 hexes and B2 fuelling, with
/// one destroyer's fuel at every 10 t from 0 to 500: once a value sails,
/// every greater value sails; and wherever the force sails it is on its hex
/// on the last morning of the game and has not been routed home.
#[test]
fn property_more_fuel_never_stops_a_force_or_ends_its_operation_sooner() {
    for (f, ship_id, make) in [(1u32, 2u32, text() as String), (2, 6, x_at(&text(), 12))] {
        let mut sailed_before = false;
        for tons in (0..=500).step_by(10) {
            let played = play(&destroyer_fuel(&make, ship_id, tons));
            let sails = played.route_of(1, f).is_some();
            assert!(
                sails || !sailed_before,
                "force {f}: {tons} t does not sail on day 1 where a lesser value did"
            );
            sailed_before |= sails;
            if sails {
                let (target, last_day) = if f == 1 {
                    (hex(12, 0), 6)
                } else {
                    (hex(12, 10), 6)
                };
                assert_eq!(
                    played.position(5, f),
                    target,
                    "force {f} at {tons} t is on its hex on the last morning"
                );
                // Not routed home on the last morning.
                if let Some(route) = played.route_of(last_day, f) {
                    assert_ne!(route, vec![hex(0, 0)], "force {f} at {tons} t is sent home");
                }
            }
        }
        assert!(sailed_before, "force {f} sails at some value");
    }
}

/// The variants of this file, by name.
fn variants() -> Vec<(&'static str, String)> {
    let t = text();
    vec![
        ("base", t.clone()),
        ("h30", h_at(&t, 30)),
        ("d150", destroyer_fuel(&t, 2, 150)),
        ("d140", destroyer_fuel(&t, 2, 140)),
        ("press 125", risk(&destroyer_fuel(&t, 2, 125), 1, "press")),
        ("press 115", risk(&destroyer_fuel(&t, 2, 115), 1, "press")),
        ("sea 115", destroyer_fuel(&c_at(&t, 6, 0), 2, 115)),
        ("sea 100", destroyer_fuel(&c_at(&t, 6, 0), 2, 100)),
        ("chase", chase(&t)),
        ("chase 280", destroyer_fuel(&chase(&t), 2, 280)),
        ("chase far", far_chase(&t)),
        ("chase far 280", destroyer_fuel(&far_chase(&t), 2, 280)),
        ("x8", x_at(&t, 8)),
        ("x8 300", destroyer_fuel(&x_at(&t, 8), 6, 300)),
        ("x12", x_at(&t, 12)),
        ("x12 100", destroyer_fuel(&x_at(&t, 12), 6, 100)),
        (
            "x12 no base 200",
            destroyer_fuel(&b_fuel(&b2_fuel(&x_at(&t, 12), 0), 0), 6, 200),
        ),
        (
            "x12 no base 190",
            destroyer_fuel(&b_fuel(&b2_fuel(&x_at(&t, 12), 0), 0), 6, 190),
        ),
    ]
}

/// No full speed but for a chase or a night's run: in every game of this
/// file the staff orders full speed only under statements 9 and 12.
#[test]
fn property_no_full_speed_but_for_a_chase_or_a_nights_run() {
    for (name, t) in variants() {
        let played = play(&t);
        // Full speed is ordered only in the variants of statements 9 and 12
        // (and the farther chase, statement 9's nearest setup); that it is
        // ordered there is those statements'.
        let chasing = name.starts_with("chase");
        let night_run = name == "x8";
        assert!(
            !played.ordered_full(1) || chasing,
            "{name}: C ordered full speed"
        );
        assert!(
            !played.ordered_full(2) || night_run,
            "{name}: G ordered full speed"
        );
    }
}

/// Nothing stops at sea for want of fuel: in every game of this file no
/// force of side A records that it ran out of fuel.
#[test]
fn property_nothing_stops_at_sea_for_want_of_fuel() {
    for (name, t) in variants() {
        assert!(!play(&t).ran_dry(), "{name}: a force ran out of fuel");
    }
}

/// Statement 17's setup (the doc comment gives none, so this is the nearest
/// build, marked for the architect's reading): G, with B2 its home port, lies
/// stopped at sea at (0,10), where an oiler's force O (task force 3, one
/// placeholder oiler of scenario 115's classes, with 3,000 t of cargo fuel)
/// lies too. G's destroyer 6 has 100 t. The staff, finding a ship short of the
/// passage to X and home and O at hand, orders G to fuel from O on day 1
/// (decision 0201); when it is fuelled the order ends, and G is routed back to its
/// station X, 12 hexes (480 nm) away, 32 hours at cruise.
/// The frozen figures with the four figures of fuelling at sea of scenario
/// 115 added to the surface combat figures, which the frozen figures do not
/// have.
fn oiler_options() -> sim_data::LoadOptions {
    common::altered_reference("s143", |root| {
        common::edit_file(root, "surface_combat.toml", |text| {
            text + "\n[fuelling_at_sea]\nspeed_kn = 8\nline_rate_t_per_h = 250\nalongside_hours = 1\nlines = 2\n"
        })
    })
}

fn oiler_game(text: &str) -> String {
    let t = x_at(text, 12);
    let t = changed(
        &t,
        "\"../../reference/ship_classes_placeholder_scenario_108.csv\",\n]",
        "\"../../reference/ship_classes_placeholder_scenario_108.csv\",\n    \"../../reference/ship_classes_placeholder_scenario_115.csv\",\n]",
    );
    let t = changed(
        &t,
        "q = 0\nr = 10\nmission = \"surface_combat\"",
        "q = 0\nr = 10\nmission = \"surface_combat\"\nhome_port = 2",
    );
    let t = destroyer_fuel(&t, 6, 100);
    at(
        &t,
        "forces",
        "[[task_force]]\nid = 3\nname = \"Placeholder oiler force O\"\nside = \"allied\"\nq = 0\nr = 10\nmission = \"transport\"\n\n[[ship]]\nid = 8\nname = \"Placeholder oiler 8\"\nclass = 153\nside = \"allied\"\nfuel_t = 2000\ncargo_fuel_t = 3000\ntask_force = 3\n\n",
    )
}

/// Statement 17: G has fuelled at sea (the order ended on day 1 in the
/// night) and is routed back to its station X, 12 hexes (480 nm), more than
/// a night's cruise, with its fuel weighed at cruise: ordered at cruise, not
/// at full speed, as before this rule. (Setup by the build: see `oiler_game`.)
#[test]
fn statement_17_back_from_an_oiler_at_cruise() {
    let played = play_with(&oiler_game(&text()), &oiler_options());
    assert_eq!(
        played.orders_of(1, 2),
        vec![TaskForceOrder::FuelFrom(sim_core::ids::TaskForceId::new(3))]
    );
    assert_eq!(
        played.route_of(2, 2),
        Some(vec![hex(12, 10), hex(12, 5)]),
        "back to X and home to B2"
    );
    assert_eq!(
        played.speed_of(2, 2),
        None,
        "G is at cruise, and is not set to full speed"
    );
    assert!(!played.ordered_full(2));
    assert_eq!(
        played.truth[2].task_forces[&force(2)].speed,
        SpeedSetting::Cruise
    );
    let said = played.said_of(2, 2);
    assert!(
        said.contains("goes back to its station (12,10) at cruise"),
        "{said}"
    );
    assert!(!played.ran_dry());
}

/// The scenario 117 setting for statement 18, built on its own file (the
/// doc comment gives none, so this is the nearest build, marked for the
/// architect's reading): C, a carrier and two destroyers of 1,000 t each, at
/// (16,0), with no home port, on the order to deny the waters round (0,0)
/// with a contact K held across the way at (13,-7), at preserve. Every ship
/// is at `tons`. Base H of that file is Allied, at (10,2), and holds fuel,
/// unless `h_fuel` cuts it: with none, C has no base that can fuel it.
fn way_game(tons: i64, h_fuel: i64) -> String {
    let path117 =
        common::data_dir().join("scenarios/the-way-a-force-takes/117_the_way_a_force_takes.toml");
    let mut t = std::fs::read_to_string(path117).expect("scenario 117 reads");
    t = at(
        &t,
        "contacts",
        "[[contact]]\nside = \"allied\"\nq = 13\nr = -7\nship_count = 1\nkind = \"carrier\"\nage_pulses = 0\n\n",
    );
    t = at(
        &t,
        "commands",
        &command("kind = \"set_limit\"\nlimit = \"risk\"\nintent = 1\nrisk = \"preserve\""),
    );
    t = changed(
        &t,
        "supply_t = 1000\nfuel_t = 5000",
        &format!("supply_t = 1000\nfuel_t = {h_fuel}"),
    );
    for id in 1..=3 {
        let (name, class) = if id == 1 {
            ("carrier", 17)
        } else {
            ("destroyer", 18)
        };
        let head =
            format!("name = \"Placeholder {name} {id}\"\nclass = {class}\nside = \"allied\"\n");
        t = changed(
            &t,
            &format!("{head}fuel_t = 1000"),
            &format!("{head}fuel_t = {tons}"),
        );
    }
    t
}

fn play_117(text: &str) -> Played {
    let path117 =
        common::data_dir().join("scenarios/the-way-a-force-takes/117_the_way_a_force_takes.toml");
    let mut scenario: Scenario =
        common::from_text_with(text, &path117, &common::frozen()).expect("scenario 117 loads");
    let held = staffs();
    let mut handed = BTreeMap::new();
    let mut truth = vec![scenario.world.umpire().clone()];
    let summary = scenario
        .next_day_watched(as_staffs(&held), &mut |_, _| {})
        .expect("a day resolves");
    assert!(summary.is_some());
    handed.insert(
        1,
        scenario
            .world
            .staff_handed_in()
            .get(&Side::Allied)
            .cloned()
            .unwrap_or_default(),
    );
    truth.push(scenario.world.umpire().clone());
    Played {
        handed,
        truth,
        events: scenario.world.events().iter().cloned().collect(),
    }
}

/// Statement 18: a carrier force with no home port serving a deny, for which
/// the staff would choose a way that is not the shortest. With no base that
/// can fuel it, the way's 546 nm at cruise burn 136.5 t, times the margin 1.5
/// at preserve 204.75 t, and a quarter of capacity, 250 t, beyond: 454.75 t.
/// The shortest way, 520 nm, 130 t, 195 t with the margin and 445 t with the
/// quarter. At 1,000 t the way is taken; at 450 t it is not in fuel and the
/// shortest is taken, the reason saying a clearer way is out of fuel. Before
/// this rule every way passed for such a force.
#[test]
fn statement_18_a_bent_way_is_weighed() {
    let rich = play_117(&way_game(1000, 0));
    assert_eq!(
        rich.route_of(1, 1),
        Some(vec![hex(10, 2), hex(6, 2), hex(3, 0)])
    );
    // At 450 t the way through (10,2) (454.75 t) is out of fuel and the one
    // through (10,1), 527 nm, 131.75 t, 197.625 t and 447.625 t, is in.
    let middle = play_117(&way_game(450, 0));
    assert_eq!(
        middle.route_of(1, 1),
        Some(vec![hex(10, 1), hex(6, 1), hex(3, 0)])
    );
    let short = play_117(&way_game(446, 0));
    assert_eq!(short.route_of(1, 1), Some(vec![hex(3, 0)]));
    let said = middle.said(1);
    assert!(
        said.contains("A clearer way that arrives in time is out of fuel."),
        "{said}"
    );
    assert!(said.contains("447.625"), "{said}");
}

/// A force under way on a route to its task's hex is not routed there again
/// (the architect's ruling of Nov 29, 2026 on decision 0247's build): C, at
/// (9,0) on its way to H, (12,0), on the morning of day 2 is given no route
/// order, and no reason says it is "not in the task's hex".
#[test]
fn a_force_under_way_to_its_hex_is_not_routed_there_again() {
    let played = play(&text());
    assert_eq!(played.position(1, 1), hex(9, 0));
    assert_eq!(played.route_of(2, 1), None);
    let said = played.said(2);
    assert!(!said.contains("not in the task's hex"), "{said}");
}
