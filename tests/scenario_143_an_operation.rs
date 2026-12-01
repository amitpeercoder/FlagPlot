//! Scenario 143: an operation. One order that holds four others: take the
//! place at B at once; keep base 2 supplied after B is taken; take the place
//! at C after the supply of base 2 has met its floor; keep base 4 supplied
//! after C is taken. The commander lets it go once, and each order begins on
//! the first morning its condition is met.
//!
//! Proves decision 0248, step 2 (rules 12 to 23: the operation), against a
//! hand calculation. The statements are the record's ("Scenario 143, the
//! operation"), as the architect's rulings of Nov 30, 2026 made them exact
//! (`docs/decisions/as-built/0248-an-operation-in-phases.md`, rulings 10 to
//! 17). The data is placeholder data: see
//! `data/scenarios/an-order-told-to-wait/143_an_operation.toml`. It runs on
//! the frozen step 1 figures with scenario 69's ground figures. No Japanese
//! man is ashore anywhere and no estimate is held, so no die is rolled.
//!
//! **Written before the rule is built.** The scenario's file names the kind
//! `operation`, a command's `name` and the table `[operation_names]`, which
//! the loader does not take until step 2 is built, so as the code stood on
//! Nov 30, 2026 every test here fails where it loads a game. Nothing is
//! ignored. What step 2 adds that has no name in the code yet is asserted
//! without naming it: the kind and the refusal "Bad name" by how they print
//! (`Operation`, `BadName`), and the operation's name, the name offered and
//! the operation's plan order through the seat's tools, by the keys ruling
//! 14 gives them.
//!
//! # Hand calculation
//!
//! Written by the architect before the code. Everything is asserted
//! exactly. If the code disagrees, the code or the rule is wrong: do not
//! change a number here to make a test pass. A mismatch goes back to the
//! architect.
//!
//! Every day, hour and weight below was worked by hand from the rules cited
//! and then checked on the engine as it stood on Nov 30, 2026, by playing
//! the same carrying with the commands the code takes today (each landing
//! held by a "not before" of the day its condition is met, each supply
//! stated on the morning it begins).
//!
//! ## The rules read
//!
//! Decision 0248, rules 12 to 23, and rules 1 to 10 as scenario 142 proves
//! them. Chapter 8, The doctrine: keep a base supplied; Taking a place; A
//! run by night. Chapters 1, 2 and 7 as scenario 142's doc comment lists
//! them. The figures and the hours of a day are scenario 142's.
//!
//! ## Inputs
//!
//! | Base | Side | Hex | Supply |
//! | ---- | ---- | --- | ------ |
//! | 1, "Placeholder base A" | Allied | A (0,0) | 1,000 t |
//! | 2, "Placeholder airfield B" | Japanese | B (4,0) | 0 |
//! | 4, "Placeholder anchorage C" | Japanese | C (0,6) | 0 |
//!
//! Stopped at base 1 with nothing aboard, each ship with 1,000 t of fuel:
//! task force 1, ships 1 and 2, troop transports; task force 3, ship 4, a
//! cargo ship; task force 5, ship 5, a troop transport; task force 6, ship
//! 6, a cargo ship. Units 1, 2 and 3, 600 men each, ashore at A. The Allied
//! side's names for its operations: "Placeholder Anvil", "Placeholder
//! Bellows".
//!
//! The commander's commands of day 1, in this order: intent 1, an operation
//! named "Placeholder Anvil"; under it intent 2, take the place at B (task
//! force 1, units 1 and 2, base 1); intent 3, keep base 2 supplied at 3
//! days, a run every 6 (task force 3, base 1), after intent 2; intent 4,
//! take the place at C (task force 5, unit 3, base 1), after intent 3;
//! intent 5, keep base 4 supplied at 20 days, a run every 6 (task force 6,
//! base 1), after intent 4; leave to prepare and leave to launch. The game
//! is 14 days.
//!
//! **The numbers the commands give.** Plans 1 to 5 are intents 1 to 5's,
//! each drafted when its intent is stated (rule 13: an order has a plan of
//! its own). The staff's "ready a landing" under intent 2 is intent 6 and
//! under intent 4 intent 7. The landing at B forms base 5 and the landing at
//! C base 6. With the four orders as roots, the operation's command taken
//! out and no `parent`, the intents keep the numbers 2 to 5, their plans are
//! 1 to 4, and the staff's landings are 6 and 7.
//!
//! ## The first way: let go on day 1
//!
//! Both leaves are given, so on day 1 the staff approves plan 1 to preparing
//! and to released, before it serves any order under it (ruling 11). Every
//! order is then served as a root is, on the operation's leaves (rule 18).
//!
//! | Day | The staff's commands, by plan | Orders | What happens |
//! | --- | --- | --- | --- |
//! | 1 | 1: approve, approve. 2, 3, 4 and 5: approve, to preparing. Forms intent 6 under 2 (units 1 and 2) and intent 7 under 4 (unit 3) | `prepare_landing`: task force 1 at B, task force 5 at C | Loading and rehearsal 100 |
//! | 2 | 2: approve, released | Task force 1 loads to 90 t | Notices: both landings ready. Plan 4 waits: after intent 3 |
//! | 3 | | Unit 1 to attack, aboard task force 1 | |
//! | 4 | | Unit 2 to attack, aboard task force 1 | |
//! | 5 | | Task force 1: a route to B and back, acting at B; unload | Sails at hour 96, halts at B at hour 112. The men land; 10 t into base 5. Base 2 changes side at the end of the day |
//! | 6 | 3: approve, released; `add_run` 50 t, ship 4, days 6, 7, 7, 10; `commit_ships` 6 to 9. 2: complete | Task force 3 loads to 50 t | Ship 1 lands 80 t into base 2, complete at hour 124. Notice: intent 2 is met |
//! | 7 | 4: approve, released | Task force 3: route to B and back; unload. Task force 5 loads to 45 t | Task force 3 sails at hour 144, halts at B at hour 160, lands 50 t, complete at hour 162.5. Task force 1 at A at hour 148 |
//! | 8 | | Unit 3 to attack, aboard task force 5 | Task force 3 at A at hour 184 |
//! | 9 | | Task force 5: a route to C and back, acting at C; unload | Sails at hour 192, halts at C at hour 216 |
//! | 10 | | | In the night: 600 men in 7.5 hours, then 45 t in 2.25 hours, into base 6: complete at hour 225.75. Base 4 changes side at the end of the day |
//! | 11 | 5: approve, released; `add_run` 36 t, ship 6, days 11, 12, 12, 15; `commit_ships` 11 to 14. 4: complete | Task force 6 loads to 36 t | Task force 5 at A at hour 252. Notice: intent 4 is met |
//! | 12 | | Task force 6: a route to C and back; unload | Sails at hour 264, halts at C at hour 288 |
//! | 13 | | | In the night, after the meal: 36 t into base 4, complete at hour 289.8. It steams on at hour 300 |
//! | 14 | | | Task force 6 at A at hour 324 |
//!
//! - **The supply of B** is scenario 142's main game: reading 10 t over 6 t
//!   on the morning of day 6, a run of 50 t. Base 4, Japanese, lies 6 hexes
//!   from B, so the run is weighed for the night: 16 hours at cruising speed
//!   and 13.333333 at full both arrive by day, so at balanced it goes by day
//!   at cruising speed, and its load order names no level.
//! - **The day the supply of B meets its floor** (rule 17; ruling 10): the
//!   morning's days of supply at B against the floor of 3 days. Morning of
//!   day 6: 10 t over 6 t, 1.666666 days: not met. **Morning of day 7:** the
//!   lift's 80 t landed in the night, 84 t over 6 t, 14 days: met. The run
//!   of 50 t has not sailed. So the second landing is released on day 7.
//! - **The landing at C** was ready on day 2. Its supply is 600 x 0.005 x
//!   15 = 45 t. No enemy base is near C once B is the side's, so it goes by
//!   day's reckoning at cruising speed: 24 hours.
//! - **The supply of C.** Morning of day 11: base 4 holds nothing and base 6
//!   45 t, over 3 t a day, 15 days, against a floor of 20. A run ordered on
//!   day 11 sails on day 12 and arrives on day 12; the reading of day 13 is
//!   39 t, below 20 x 3 = 60 t: needed. The reading of day 12 is 42 t: load
//!   = 18 + 6 x 3 = **36 t**. Unloading 1.8 hours, 1 day; free on day 15.
//!
//! **The stocks,** in tons, after each day:
//!
//! | After day | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 | 12 | 13 | 14 |
//! | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
//! | Base 1 | 991 | 892 | 883 | 877 | 874 | 821 | 773 | 770 | 770 | 770 | 734 | 734 | 734 | 734 |
//! | Base 2 | 0 | 0 | 0 | 0 | 0 | 80 | 124 | 118 | 112 | 106 | 100 | 94 | 88 | 82 |
//! | Base 4 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 36 | 33 |
//! | Base 5 | | | | | 10 | 4 | 4 | 4 | 4 | 4 | 4 | 4 | 4 | 4 |
//! | Base 6 | | | | | | | | | | 45 | 42 | 39 | 36 | 36 |
//!
//! Base 1 feeds 1,800 men on the nights of days 1 and 2 and 9 t on day 3,
//! 6 t on day 4, and unit 3's 3 t from day 5 to day 8. At C base 6 pays the
//! nights of days 11 to 13 and base 4 the night of day 14. Nobody is unfed.
//! Ships 1, 2 and 4 end with 968 t of fuel, ships 5 and 6 with 952 t.
//!
//! **The four orders as roots,** with the side's leave to launch given, are
//! this game day for day: the same orders to every force and unit on every
//! day, the same staff commands for each order's plan (its number one
//! less), the same notices, and the same bases, ships and units after every
//! day. The operation's own plan and its two approvals are what differ.
//!
//! ## The second way: let go on day 4
//!
//! Leave to launch withheld, and the commander's `approve` of plan 1 on day
//! 4. On day 1 the staff approves plan 1 to preparing and every order's
//! plan to preparing, and both landings are made ready. On day 2 the
//! landing at B is ready and nothing but the go keeps it: one notice for
//! plan 1, that it waits for leave to launch, on day 2 and on no other day
//! (ruling 12); no order's plan hands one in. From day 4 everything is the
//! first way's two days later:
//!
//! | | Released | Orders | Hours |
//! | --- | --- | --- | --- |
//! | Landing at B | Day 4 | Load 90 t day 4, units days 5 and 6, route day 7 | B at 160, complete at 172, A at 196. Base 2 changes side at the end of day 7 |
//! | Supply of B | Day 8 | `add_run` 50 t, days 8, 9, 9, 12, committed 8 to 11; route day 9 | B at 208, A at 232 |
//! | Landing at C | Day 9, the floor met that morning | Load 45 t day 9, unit day 10, route day 11 | C at 264, complete at 273.75, A at 300. Base 4 changes side at the end of day 12 |
//! | Supply of C | Day 13 | `add_run` 36 t, days 13, 14, 14, 17, committed 13 to 16; route day 14 | C at 336, as the game ends, the 36 t aboard |
//!
//! | After day | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 | 12 | 13 | 14 |
//! | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
//! | Base 1 | 991 | 982 | 973 | 874 | 865 | 859 | 856 | 803 | 755 | 752 | 752 | 752 | 716 | 716 |
//! | Base 2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 80 | 124 | 118 | 112 | 106 | 100 | 94 |
//! | Base 5 | | | | | | | 10 | 4 | 4 | 4 | 4 | 4 | 4 | 4 |
//! | Base 6 | | | | | | | | | | | | 45 | 42 | 39 |
//!
//! Ship 6 ends with 976 t of fuel and 36 t of supply; ship 5 with 952 t.
//!
//! ## The third way: stopped
//!
//! The first way with `cancel_plan` of plan 1 on day 7, the morning after
//! the supply of B was released (rule 19). The supply of B goes on: its run
//! sails on day 7 and lands, as above. The landing at C, ready since day 2,
//! whose wait is met that morning, is not released, on day 7 or after: plan
//! 4 is preparing to the end, task force 5 has its one order of day 1, ship
//! 5 has 1,000 t of fuel and unit 3 is at A. Plan 5 is preparing to the end.
//! The reason of each morning from 7 for intents 4 and 5 says plan 1 is
//! cancelled. Base 4 is Japanese at the end. Base 1 after days 1 to 14: 991,
//! 892, 883, 877, 874, 821, then 3 t less each day to 797. Base 2 as the
//! first way's.
//!
//! # The other statements
//!
//! - **The name** (rule 12a; ruling 14). Through the seat's tools: before
//!   day 1 `command_state` offers "Placeholder Anvil"; after day 1 intent 1
//!   carries the name "Placeholder Anvil" and "Placeholder Bellows" is
//!   offered; a second operation stated by that name is intent 8, and
//!   "Operation 9" is then offered, 9 being the next intent's number. Set
//!   again on day 3 with the name "Placeholder Cobra", intent 1 carries it,
//!   plan 1 has no amendment, and the game carries as the first way's. On
//!   day 2, each alone, refused as "Bad name" and nothing else refused: an
//!   operation with no name, with "", with 25 letters, with a leading space,
//!   with a hyphen; and a "hold" with a name.
//! - **A forces limit on an order.** In the game as given the operation has
//!   none and each order's is taken in as a root's is (rule 16). With task
//!   force 8, one more cargo ship at A: "task forces 6 and 8, base 1" on
//!   intent 5 on day 2 is taken in. With a forces limit on the operation of
//!   task forces 1, 3, 5 and 6, units 1, 2 and 3 and base 1, stated before
//!   its orders, the four orders' limits are taken in and that limit of day
//!   2 is refused as wider than its parent's.
//! - **His own `approve` before the go.** Leave to launch withheld, no go,
//!   and his `approve` of plan 2 on day 2: the landing at B goes as the
//!   first way's. Nothing else is released: on day 6 the supply of B, its
//!   wait met and its base the side's, forms and loads its run of 50 t and
//!   does not sail (rule 2), and that morning plan 1 hands in its one notice
//!   that it waits for leave to launch (ruling 12). Ship 4 ends with 50 t
//!   aboard. Plans 3, 4 and 5 are preparing to the end.
//! - **An order written after the go.** The first way with intent 8, "hold
//!   base 2", written under intent 1 on day 3: taken in, plan 6 drafted, and
//!   approved to preparing and to released by the staff that morning. It
//!   forms no supply of its own (rule 9a), and the runs are the first way's.
//! - **Withdrawn.** The first way with intent 1 withdrawn on day 3, plan 2
//!   released and plans 3, 4 and 5 preparing: plans 1 and 2 end complete and
//!   plans 3, 4 and 5 cancelled, that day; no intent is in force on the
//!   morning of day 4; no run is added and base 2 is Japanese at the end.
//! - **The operation's plan order** (rule 22; ruling 14), on the morning of
//!   day 3 of the first way: its orders in the order they begin, intents 2,
//!   3, 4 and 5, the first released and the rest preparing.
//! - **Properties, in every game above:** scenario 142's three; and no plan
//!   of an order under the operation is released by the staff on a morning
//!   the operation's plan is not released.

use std::collections::{BTreeMap, BTreeSet};
use std::path::PathBuf;
use std::sync::OnceLock;

use serde_json::{json, Value};
use sim_agent::{Seat, Session};
use sim_core::choices::Moment;
use sim_core::command::{
    Awaited, CommandKind, CommandRefusal, CommandState, IntentKind, Leave, Limit, Maker,
    NoticeKind, PlanId, PlanOrder, PlanOutcome, PlanState, Staff, StaffDecisions, StaffOrder,
    Waited, WaitedFor,
};
use sim_core::events::{Event, EventKind};
use sim_core::fixed::Fixed;
use sim_core::hex::Hex;
use sim_core::ids::{BaseId, EntityRef, IntentId, ShipId, TaskForceId};
use sim_core::orders::{Cargo, LandUnitOrder, OrderKind, Posture, TaskForceOrder};
use sim_core::state::{Side, TruthState};
use sim_core::time::Pulse;
use sim_core::view::SideView;
use sim_data::Scenario;
use sim_staff::{as_staffs, staffs, SupplyStaff};

use crate::common;
use crate::common::replace_once as changed;
use crate::common::values::{at, command_table, fx, intent, n, text_of};

const A: Hex = Hex { q: 0, r: 0 };
const B: Hex = Hex { q: 4, r: 0 };
const C: Hex = Hex { q: 0, r: 6 };

// ---------------------------------------------------------------- The texts

fn path() -> PathBuf {
    common::data_dir().join("scenarios/an-order-told-to-wait/143_an_operation.toml")
}

fn text() -> String {
    std::fs::read_to_string(path()).expect("the scenario file reads")
}

fn load(text: &str) -> Scenario {
    common::from_text_with(text, &path(), &common::frozen()).expect("the scenario loads")
}

const LAUNCH_GIVEN: &str = "leave = \"launch\"\ngiven = true\n";
const LAUNCH_WITHHELD: &str = "leave = \"launch\"\ngiven = false\n";
const FORCE_8: &str = "[[task_force]]\nid = 8\nname = \"Placeholder supply force 8\"\nside = \"allied\"\nat_base = 1\nmission = \"transport\"\n\n[[ship]]\nid = 8\nname = \"Placeholder cargo ship 8\"\nclass = 3\nside = \"allied\"\nfuel_t = 1000\ntask_force = 8\n\n";

fn approve(day: u32, plan: u32) -> String {
    command_table(day, &format!("kind = \"approve\"\nplan = {plan}"))
}

/// The four orders as roots: the operation's command taken out, and no
/// `parent`.
fn roots() -> String {
    let t = text();
    let from = "# MARK: the operation\n";
    let to = "# MARK: its orders\n";
    assert_eq!(t.matches(from).count(), 1);
    assert_eq!(t.matches(to).count(), 1);
    assert_eq!(t.matches("parent = 1\n").count(), 4);
    let start = t.find(from).expect("found");
    let end = t.find(to).expect("found");
    format!("{}{}", &t[..start], &t[end..]).replace("parent = 1\n", "")
}

/// The second way: leave to launch withheld, and plan 1 approved on day 4.
fn let_go_on_day_4() -> String {
    at(
        &changed(&text(), LAUNCH_GIVEN, LAUNCH_WITHHELD),
        "orders",
        &approve(4, 1),
    )
}

/// The third way: plan 1 cancelled on day 7.
fn stopped() -> String {
    at(
        &text(),
        "orders",
        &command_table(7, "kind = \"cancel_plan\"\nplan = 1"),
    )
}

/// No go, and his own approval of plan 2 on day 2.
fn his_own_approve() -> String {
    at(
        &changed(&text(), LAUNCH_GIVEN, LAUNCH_WITHHELD),
        "orders",
        &approve(2, 2),
    )
}

/// Intent 8, hold base 2, written under the operation on day 3.
fn an_order_written_later() -> String {
    at(
        &text(),
        "orders",
        &command_table(
            3,
            "kind = \"set_intent\"\nintent = 8\nparent = 1\nintent_kind = \"hold\"\nbase = 2",
        ),
    )
}

fn withdrawn() -> String {
    at(
        &text(),
        "orders",
        &command_table(3, "kind = \"withdraw_intent\"\nintent = 1"),
    )
}

fn renamed() -> String {
    at(
        &text(),
        "orders",
        &command_table(
            3,
            "kind = \"set_intent\"\nintent = 1\nintent_kind = \"operation\"\nname = \"Placeholder Cobra\"",
        ),
    )
}

/// Task force 8 added, and on day 2 a forces limit of task forces 6 and 8 on
/// intent 5; with `pool`, a forces limit on the operation that names no
/// task force 8.
fn a_limit_on_an_order(pool: bool) -> String {
    let t = changed(&at(&text(), "forces", FORCE_8), "days = 14\n", "days = 2\n");
    let t = if pool {
        at(
            &t,
            "its orders",
            &command_table(
                1,
                "kind = \"set_limit\"\nlimit = \"forces\"\nintent = 1\ntask_forces = [1, 3, 5, 6]\nland_units = [1, 2, 3]\nsource = 1",
            ),
        )
    } else {
        t
    };
    at(
        &t,
        "orders",
        &command_table(
            2,
            "kind = \"set_limit\"\nlimit = \"forces\"\nintent = 5\ntask_forces = [6, 8]\nsource = 1",
        ),
    )
}

// ---------------------------------------------------------------- The harness

/// What the Allied side's morning holds at the staff's moment
/// (`Moment::Orders`: the commander's commands taken in, before the staff
/// is asked).
#[derive(Clone, PartialEq, Debug)]
struct Morning {
    state: CommandState,
    orders: Vec<PlanOrder>,
    /// The stock and the planned use of the side at B and at C, where it
    /// holds a base there.
    reading: BTreeMap<(i32, i32), (Fixed, Fixed)>,
    /// For each intent of the commander's in force, the waits read up its
    /// tree that are unmet, worked here from the side's view.
    unmet: BTreeMap<u32, Vec<String>>,
    /// The seat's `plan_order` of intent 1, the operation, where it answers.
    operation: Option<Value>,
}

/// The waits read up the tree of `id` that are unmet this morning, worked
/// by the test from the side's view (decision 0248, rules 3 and 17).
fn unmet_waits(view: &SideView<'_>, id: IntentId) -> Vec<String> {
    let state = view.command_state();
    let today = view.day() + 1;
    let waits = state.waits_read_up(id);
    let source = state
        .intents
        .get(&id)
        .and_then(|i| i.limits.forces.as_ref())
        .and_then(|f| f.source)
        .and_then(|s| view.bases().find(|b| b.id == s))
        .map(|b| b.hex);
    let mut out = Vec::new();
    if let Some((day, _)) = waits.not_before {
        if today < day {
            out.push(format!("not before day {day}"));
        }
    }
    for (awaited, _) in &waits.wait_for {
        let met = match awaited {
            Awaited::TaskForce(force) => {
                view.may_use(EntityRef::TaskForce(*force))
                    && view.task_forces().any(|f| {
                        f.id == *force && Some(f.from_hex) == source && f.toward_hex.is_none()
                    })
            }
            Awaited::LandUnit(unit) => {
                view.may_use(EntityRef::LandUnit(*unit))
                    && view
                        .land_units()
                        .any(|u| u.id == *unit && u.men_ashore > 0 && u.hex == source)
            }
        };
        if !met {
            out.push(format!("wait for {awaited}"));
        }
    }
    for (other, _) in &waits.after {
        let ours = match state.intents.get(other).map(|i| i.kind) {
            Some(IntentKind::TakePlace { hex, .. }) => {
                view.bases().any(|b| b.hex == hex) && !view.enemy_bases().any(|b| b.hex == hex)
            }
            // Decision 0248, rule 17: a hold's end is its base the side's; a
            // supply's is its base the side's and the morning's days of
            // supply at or above its floor (ruling 10).
            Some(IntentKind::Hold { base }) => view.bases().any(|b| b.id == base),
            Some(IntentKind::KeepSupplied {
                base, floor_days, ..
            }) => view.bases().find(|b| b.id == base).is_some_and(|b| {
                view.days_of_supply(b.hex)
                    .and_then(|d| d.days)
                    .is_none_or(|days| days >= n(i64::from(floor_days)))
            }),
            _ => false,
        };
        if !ours {
            out.push(format!("after {other}"));
        }
    }
    out
}

fn morning_of(view: SideView<'_>) -> Morning {
    let state = view.command_state().clone();
    let reading = [B, C]
        .into_iter()
        .filter_map(|hex| {
            view.days_of_supply(hex)
                .map(|d| ((hex.q, hex.r), (d.stock_t, d.planned_use.total_t())))
        })
        .collect();
    let unmet = state
        .intents_in_force()
        .filter(|i| i.maker == Maker::Commander)
        .map(|i| (i.id.raw(), unmet_waits(&view, i.id)))
        .collect();
    Morning {
        orders: SupplyStaff.plan_orders(view),
        state,
        reading,
        unmet,
        operation: sim_agent::plan_order(&view, &SupplyStaff, 1).ok(),
    }
}

/// A game played to its end with both sides' staffs.
struct Game {
    /// What each side's staff handed in, by day, in the form
    /// `common::played::rebuilt` reads.
    handed: BTreeMap<Side, BTreeMap<u32, StaffDecisions>>,
    /// `[0]` the start, `[d]` after day `d`.
    truth: Vec<TruthState>,
    mornings: BTreeMap<u32, Morning>,
    events: Vec<Event>,
    hashes: Vec<u64>,
}

fn play(text: &str) -> Game {
    play_on(load(text), BTreeMap::new(), Vec::new(), BTreeMap::new())
}

/// Plays `scenario` on from where it stands, with what went before.
fn play_on(
    mut scenario: Scenario,
    mut handed: BTreeMap<Side, BTreeMap<u32, StaffDecisions>>,
    mut truth: Vec<TruthState>,
    mut mornings: BTreeMap<u32, Morning>,
) -> Game {
    let held = staffs();
    if truth.is_empty() {
        truth.push(scenario.world.umpire().clone());
    }
    loop {
        let day = scenario.world.day() + 1;
        let mut morning = None;
        let summary = scenario
            .next_day_watched(as_staffs(&held), &mut |world, moment| {
                if let Moment::Orders { .. } = moment {
                    morning = Some(morning_of(world.side_view(Side::Allied)));
                }
            })
            .expect("a day resolves");
        if summary.is_none() {
            break;
        }
        for side in Side::ALL {
            let of = scenario
                .world
                .staff_handed_in()
                .get(&side)
                .cloned()
                .unwrap_or_default();
            handed.entry(side).or_default().insert(day, of);
        }
        mornings.insert(day, morning.expect("the staff's moment was passed"));
        truth.push(scenario.world.umpire().clone());
    }
    Game {
        handed,
        truth,
        mornings,
        events: scenario.world.events().iter().cloned().collect(),
        hashes: scenario.world.day_hashes().to_vec(),
    }
}

/// An order of the staff, plainly, with the task force or unit it is for.
#[derive(Clone, PartialEq, Eq, Debug)]
enum Given {
    Landing(u32, Hex, Vec<u32>),
    /// The force, the weight and the level.
    LoadTo(u32, Fixed, Option<Fixed>),
    Attack(u32),
    Defend(u32),
    LoadUnit(u32, u32),
    Route(u32, Vec<Hex>, Vec<Hex>),
    Unload(u32),
    Other(String),
}

fn given(o: &StaffOrder) -> Given {
    match &o.kind {
        OrderKind::TaskForce {
            target,
            order: TaskForceOrder::PrepareLanding { hex, roster },
        } => Given::Landing(target.raw(), *hex, roster.iter().map(|u| u.raw()).collect()),
        OrderKind::TaskForce {
            target,
            order:
                TaskForceOrder::LoadTo {
                    cargo: Cargo::Supply,
                    weight_t,
                    each_t,
                },
        } => Given::LoadTo(target.raw(), *weight_t, *each_t),
        OrderKind::LandUnit {
            target,
            order:
                LandUnitOrder::SetPosture {
                    posture,
                    when_spent: None,
                },
        } if *posture == Posture::Attack => Given::Attack(target.raw()),
        OrderKind::LandUnit {
            target,
            order:
                LandUnitOrder::SetPosture {
                    posture,
                    when_spent: None,
                },
        } if *posture == Posture::Defend => Given::Defend(target.raw()),
        OrderKind::TaskForce {
            target,
            order: TaskForceOrder::LoadUnit { unit, cargo: None },
        } => Given::LoadUnit(target.raw(), unit.raw()),
        OrderKind::TaskForce {
            target,
            order:
                TaskForceOrder::SetRoute {
                    waypoints,
                    act_at,
                    stand_at,
                },
        } if stand_at.is_empty() => Given::Route(
            target.raw(),
            waypoints.clone(),
            act_at.iter().copied().collect(),
        ),
        OrderKind::TaskForce {
            target,
            order: TaskForceOrder::Unload,
        } => Given::Unload(target.raw()),
        other => Given::Other(format!("{other:?}")),
    }
}

impl Given {
    /// The task force the order is to, if it is to one.
    fn force(&self) -> Option<u32> {
        match self {
            Given::Landing(f, ..)
            | Given::LoadTo(f, ..)
            | Given::LoadUnit(f, _)
            | Given::Route(f, ..)
            | Given::Unload(f) => Some(*f),
            _ => None,
        }
    }
}

/// A staff command, plainly.
#[derive(Clone, PartialEq, Eq, Debug)]
enum Cmd {
    Approve(u32),
    /// The plan, the load, the ships, and the days: load, sail, arrive, free.
    AddRun(u32, Fixed, Vec<u32>, [u32; 4]),
    /// The plan, the ships, and the days from and to.
    Commit(u32, Vec<u32>, u32, u32),
    Free(u32, Vec<u32>),
    /// The plan, the run, and the days: load, sail, arrive, free.
    Time(u32, u32, [u32; 4]),
    Failed(u32),
    Complete(u32),
    /// The parent and the kind.
    Form(u32, IntentKind),
    /// A forces limit of the staff's on an intent, with its land units.
    Limit(u32, Vec<u32>),
    Other(String),
}

fn raw(ships: &BTreeSet<ShipId>) -> Vec<u32> {
    ships.iter().map(|s| s.raw()).collect()
}

fn cmd(c: &CommandKind) -> Cmd {
    match c {
        CommandKind::Approve { plan } => Cmd::Approve(plan.raw()),
        CommandKind::AddRun { plan, run } => Cmd::AddRun(
            plan.raw(),
            run.load_t,
            raw(&run.ships),
            [run.days.load, run.days.sail, run.days.arrive, run.days.free],
        ),
        CommandKind::CommitShips {
            plan,
            ships,
            from_day,
            to_day,
            ..
        } => Cmd::Commit(plan.raw(), raw(ships), *from_day, *to_day),
        CommandKind::FreeShips { plan, ships } => Cmd::Free(plan.raw(), raw(ships)),
        CommandKind::TimeRun { plan, run, days } => Cmd::Time(
            plan.raw(),
            *run,
            [days.load, days.sail, days.arrive, days.free],
        ),
        CommandKind::MarkPlan { plan, outcome } => match outcome {
            PlanOutcome::Failed => Cmd::Failed(plan.raw()),
            PlanOutcome::Complete => Cmd::Complete(plan.raw()),
        },
        CommandKind::FormIntent { parent, kind } => Cmd::Form(parent.raw(), *kind),
        CommandKind::SetLimit(Limit::Forces { intent, limit }) => Cmd::Limit(
            intent.raw(),
            limit.land_units.iter().map(|u| u.raw()).collect(),
        ),
        other => Cmd::Other(format!("{other:?}")),
    }
}

impl Cmd {
    /// The plan the command names, if it names one.
    fn plan(&self) -> Option<u32> {
        match self {
            Cmd::Approve(p)
            | Cmd::AddRun(p, ..)
            | Cmd::Commit(p, ..)
            | Cmd::Free(p, _)
            | Cmd::Time(p, ..)
            | Cmd::Failed(p)
            | Cmd::Complete(p) => Some(*p),
            _ => None,
        }
    }
}

fn not_met(thing: WaitedFor, expected_day: Option<u32>) -> Waited {
    Waited {
        thing,
        met: false,
        expected_day,
    }
}

impl Game {
    fn days(&self) -> u32 {
        self.truth.len() as u32 - 1
    }

    fn allied(&self, day: u32) -> &StaffDecisions {
        &self.handed[&Side::Allied][&day]
    }

    fn orders(&self, day: u32) -> Vec<Given> {
        self.allied(day).orders.iter().map(given).collect()
    }

    /// The orders of `day` to task force `force`.
    fn orders_to(&self, day: u32, force: u32) -> Vec<Given> {
        self.orders(day)
            .into_iter()
            .filter(|g| g.force() == Some(force))
            .collect()
    }

    /// Every order to task force `force`, with its day.
    fn all_orders_to(&self, force: u32) -> Vec<(u32, Given)> {
        (1..=self.days())
            .flat_map(|d| self.orders_to(d, force).into_iter().map(move |g| (d, g)))
            .collect()
    }

    fn commands(&self, day: u32) -> Vec<Cmd> {
        self.allied(day)
            .commands
            .iter()
            .map(|c| cmd(&c.kind))
            .collect()
    }

    /// The staff's commands of `day` that name `plan`.
    fn commands_of(&self, day: u32, plan: u32) -> Vec<Cmd> {
        self.commands(day)
            .into_iter()
            .filter(|c| c.plan() == Some(plan))
            .collect()
    }

    /// Every staff command that names `plan`, with its day.
    fn all_commands_of(&self, plan: u32) -> Vec<(u32, Cmd)> {
        (1..=self.days())
            .flat_map(|d| self.commands_of(d, plan).into_iter().map(move |c| (d, c)))
            .collect()
    }

    /// Every `add_run` of the game, with its day.
    fn runs_added(&self) -> Vec<(u32, Cmd)> {
        (1..=self.days())
            .flat_map(|d| {
                self.commands(d)
                    .into_iter()
                    .filter(|c| matches!(c, Cmd::AddRun(..)))
                    .map(move |c| (d, c))
            })
            .collect()
    }

    /// Every sub-intent the staff formed, with its day, parent and kind.
    fn formed(&self) -> Vec<(u32, u32, IntentKind)> {
        (1..=self.days())
            .flat_map(|d| {
                self.commands(d).into_iter().filter_map(move |c| match c {
                    Cmd::Form(parent, kind) => Some((d, parent, kind)),
                    _ => None,
                })
            })
            .collect()
    }

    /// The number the engine gave the `nth` intent the staff formed on
    /// `day`, in the order of its `form_intent` commands.
    fn formed_number(&self, day: u32, nth: usize) -> u32 {
        self.events
            .iter()
            .filter_map(|e| match &e.kind {
                EventKind::IntentFormed {
                    side: Side::Allied,
                    intent,
                    ..
                } if e.day == day => Some(intent.raw()),
                _ => None,
            })
            .nth(nth)
            .expect("an intent formed")
    }

    /// The notices for `plan`, each with its day.
    fn notices(&self, plan: u32) -> Vec<(u32, NoticeKind)> {
        (1..=self.days())
            .flat_map(|d| {
                self.allied(d)
                    .notices
                    .iter()
                    .filter(move |nt| nt.plan.raw() == plan)
                    .map(move |nt| (d, nt.kind))
            })
            .collect()
    }

    /// The no-order reasons of `day` serving intent `of`.
    fn reasons(&self, day: u32, of: u32) -> Vec<String> {
        self.allied(day)
            .no_orders
            .iter()
            .filter(|r| r.serves.intent == Some(intent(of)))
            .map(text_of)
            .collect()
    }

    /// The plan's state as the morning of `day` finds it.
    fn plan_state(&self, day: u32, plan: u32) -> PlanState {
        self.mornings[&day].state.plans[&PlanId::new(plan)].state
    }

    /// The changes of the plan's state, each with its day.
    fn plan_changes(&self, plan: u32) -> Vec<(u32, PlanState)> {
        self.events
            .iter()
            .filter_map(|e| match &e.kind {
                EventKind::PlanStateChanged {
                    side: Side::Allied,
                    plan: p,
                    to,
                    ..
                } if p.raw() == plan => Some((e.day, *to)),
                _ => None,
            })
            .collect()
    }

    fn plan_order(&self, day: u32, of: u32) -> &PlanOrder {
        self.mornings[&day]
            .orders
            .iter()
            .find(|o| o.intent.raw() == of)
            .unwrap_or_else(|| panic!("an order for intent {of} on morning {day}"))
    }

    fn supply(&self, day: u32, b: u32) -> Fixed {
        self.truth[day as usize].bases[&BaseId::new(b)].supply_t
    }

    /// The supply of base `b` after each day from `from` to the end.
    fn supply_from(&self, from: u32, b: u32) -> Vec<Fixed> {
        (from..=self.days()).map(|d| self.supply(d, b)).collect()
    }

    fn side_of(&self, day: u32, b: u32) -> Side {
        self.truth[day as usize].bases[&BaseId::new(b)].side
    }

    fn ship(&self, day: u32, s: u32) -> &sim_core::state::Ship {
        &self.truth[day as usize].ships[&ShipId::new(s)]
    }

    fn changed_side_day(&self, b: u32) -> Option<u32> {
        self.events.iter().find_map(|e| match &e.kind {
            EventKind::BaseChangedSide { base, .. } if base.raw() == b => Some(e.day),
            _ => None,
        })
    }

    /// Where the force arrived or halted, with the hour.
    fn arrivals(&self, force: u32) -> Vec<(Hex, Fixed)> {
        self.events
            .iter()
            .filter_map(|e| match &e.kind {
                EventKind::TaskForceArrived {
                    task_force,
                    hex,
                    elapsed_hours,
                }
                | EventKind::TaskForceHalted {
                    task_force,
                    hex,
                    elapsed_hours,
                    ..
                } if task_force.raw() == force => Some((*hex, *elapsed_hours)),
                _ => None,
            })
            .collect()
    }

    fn unloading_complete(&self, force: u32) -> Vec<(u32, Fixed)> {
        self.events
            .iter()
            .filter_map(|e| match &e.kind {
                EventKind::UnloadingComplete {
                    task_force,
                    base,
                    elapsed_hours,
                } if task_force.raw() == force => Some((base.raw(), *elapsed_hours)),
                _ => None,
            })
            .collect()
    }

    fn landed(&self, units: &[u32]) -> Vec<(u32, Pulse, u32, u32)> {
        self.events
            .iter()
            .filter_map(|e| match &e.kind {
                EventKind::MenLanded { unit, men, .. } if units.contains(&unit.raw()) => {
                    Some((e.day, e.pulse?, unit.raw(), *men))
                }
                _ => None,
            })
            .collect()
    }

    /// The nights the side's men at `hex` were charged: the day, the men,
    /// the men fed and the men unfed.
    fn fed_at(&self, hex: Hex) -> Vec<(u32, u32, u32, u32)> {
        self.events
            .iter()
            .filter_map(|e| match &e.kind {
                EventKind::MenFed {
                    side: Side::Allied,
                    hex: at,
                    men,
                    fed,
                    unfed,
                    ..
                } if *at == hex => Some((e.day, *men, *fed, *unfed)),
                _ => None,
            })
            .collect()
    }

    fn nobody_unfed(&self) -> bool {
        !self.events.iter().any(|e| {
            matches!(
                &e.kind,
                EventKind::MenFed { unfed, .. } if *unfed > 0
            )
        })
    }

    /// The commands refused, each with its day, the command and the reason.
    fn refusals(&self) -> Vec<(u32, CommandKind, CommandRefusal)> {
        self.events
            .iter()
            .filter_map(|e| match &e.kind {
                EventKind::CommandRefused {
                    command, reason, ..
                } => Some((e.day, command.clone(), *reason)),
                _ => None,
            })
            .collect()
    }

    /// Nothing the commander or the staff said was refused.
    fn nothing_refused(&self) {
        let refused: Vec<&Event> = self
            .events
            .iter()
            .filter(|e| {
                matches!(
                    e.kind,
                    EventKind::OrderRejected { .. } | EventKind::CommandRefused { .. }
                )
            })
            .collect();
        assert!(refused.is_empty(), "{refused:?}");
    }
}

fn first_way() -> &'static Game {
    static GAME: OnceLock<Game> = OnceLock::new();
    GAME.get_or_init(|| play(&text()))
}

fn stocks(v: &[i64]) -> Vec<Fixed> {
    v.iter().map(|t| n(*t)).collect()
}

fn landing(force: u32, hex: Hex) -> IntentKind {
    IntentKind::ReadyLanding {
        force: TaskForceId::new(force),
        hex,
        by_day: None,
    }
}

/// A landing's orders to its force, the first on day 1 and the rest from
/// the day it is released.
fn lift(force: u32, place: Hex, roster: &[u32], load_t: i64, released: u32) -> Vec<(u32, Given)> {
    let mut orders = vec![
        (1, Given::Landing(force, place, roster.to_vec())),
        (released, Given::LoadTo(force, n(load_t), None)),
    ];
    let mut day = released;
    for unit in roster {
        day += 1;
        orders.push((day, Given::LoadUnit(force, *unit)));
    }
    orders.push((day + 1, Given::Route(force, vec![place, A], vec![place])));
    orders.push((day + 1, Given::Unload(force)));
    orders
}

/// A supply run's orders to its force: loaded on `day`, sent the next.
fn run(force: u32, place: Hex, load_t: i64, day: u32) -> Vec<(u32, Given)> {
    vec![
        (day, Given::LoadTo(force, n(load_t), None)),
        (day + 1, Given::Route(force, vec![place, A], vec![place])),
        (day + 1, Given::Unload(force)),
    ]
}

/// The staff's commands for a supply's plan on the morning it begins.
fn begins(plan: u32, load_t: i64, ship: u32, day: u32) -> Vec<Cmd> {
    vec![
        Cmd::Approve(plan),
        Cmd::AddRun(
            plan,
            n(load_t),
            vec![ship],
            [day, day + 1, day + 1, day + 4],
        ),
        Cmd::Commit(plan, vec![ship], day, day + 3),
    ]
}

/// The same command with its plan's number `by` higher.
fn shifted(c: Cmd, by: u32) -> Cmd {
    match c {
        Cmd::Approve(p) => Cmd::Approve(p + by),
        Cmd::AddRun(p, load, ships, days) => Cmd::AddRun(p + by, load, ships, days),
        Cmd::Commit(p, ships, from, to) => Cmd::Commit(p + by, ships, from, to),
        Cmd::Free(p, ships) => Cmd::Free(p + by, ships),
        Cmd::Time(p, run, days) => Cmd::Time(p + by, run, days),
        Cmd::Failed(p) => Cmd::Failed(p + by),
        Cmd::Complete(p) => Cmd::Complete(p + by),
        other => other,
    }
}

fn released_on(g: &Game, plan: u32) -> Option<u32> {
    g.plan_changes(plan)
        .into_iter()
        .find(|(_, to)| *to == PlanState::Released)
        .map(|(day, _)| day)
}

fn waits_to_launch(g: &Game, plan: u32) -> Vec<u32> {
    g.notices(plan)
        .into_iter()
        .filter(|(_, kind)| *kind == NoticeKind::WaitsForLeave(Leave::Launch))
        .map(|(day, _)| day)
        .collect()
}

/// The orders that set a unit to attack, each with its day.
fn attacks(g: &Game) -> Vec<(u32, u32)> {
    (1..=g.days())
        .flat_map(|d| {
            g.orders(d).into_iter().filter_map(move |o| match o {
                Given::Attack(unit) => Some((d, unit)),
                _ => None,
            })
        })
        .collect()
}

// ---------------------------------------------------------------- The first way

#[test]
fn the_operation_and_its_four_orders_are_taken_in() {
    let g = first_way();
    g.nothing_refused();
    let state = &g.mornings[&1].state;
    let operation = &state.intents[&intent(1)];
    assert!(operation.in_force());
    assert_eq!(operation.maker, Maker::Commander);
    assert_eq!(operation.parent, None);
    assert!(format!("{:?}", operation.kind).starts_with("Operation"));
    for number in 2..=5 {
        let order = &state.intents[&intent(number)];
        assert!(order.in_force(), "intent {number}");
        assert_eq!(order.maker, Maker::Commander, "intent {number}");
        assert_eq!(order.parent, Some(intent(1)), "intent {number}");
        assert_eq!(order.plan, PlanId::new(number), "intent {number}");
        assert_eq!(
            order.limits.after,
            (number > 2).then(|| intent(number - 1)),
            "intent {number}"
        );
    }
    assert_eq!(
        state.intents[&intent(2)].kind,
        IntentKind::TakePlace {
            hex: B,
            by_day: None
        }
    );
    assert_eq!(
        state.intents[&intent(5)].kind,
        IntentKind::KeepSupplied {
            base: BaseId::new(4),
            floor_days: 20,
            interval_days: Some(6),
        }
    );
    let drafted: Vec<(u32, u32, u32)> = g
        .events
        .iter()
        .filter_map(|e| match &e.kind {
            EventKind::PlanDrafted {
                side: Side::Allied,
                plan,
                intent,
            } => Some((e.day, plan.raw(), intent.raw())),
            _ => None,
        })
        .collect();
    assert_eq!(
        drafted,
        vec![(1, 1, 1), (1, 2, 2), (1, 3, 3), (1, 4, 4), (1, 5, 5)]
    );
}

#[test]
fn let_go_on_day_1_the_staffs_commands_by_plan() {
    let g = first_way();
    assert_eq!(g.days(), 14);
    assert_eq!(
        g.all_commands_of(1),
        vec![(1, Cmd::Approve(1)), (1, Cmd::Approve(1))]
    );
    // The operation's plan is let go before any order under it is served
    // (ruling 11).
    assert_eq!(g.commands(1)[..2], [Cmd::Approve(1), Cmd::Approve(1)]);
    assert_eq!(
        g.all_commands_of(2),
        vec![
            (1, Cmd::Approve(2)),
            (2, Cmd::Approve(2)),
            (6, Cmd::Complete(2)),
        ]
    );
    let mut supply_of_b = vec![(1, Cmd::Approve(3))];
    supply_of_b.extend(begins(3, 50, 4, 6).into_iter().map(|c| (6, c)));
    assert_eq!(g.all_commands_of(3), supply_of_b);
    assert_eq!(
        g.all_commands_of(4),
        vec![
            (1, Cmd::Approve(4)),
            (7, Cmd::Approve(4)),
            (11, Cmd::Complete(4)),
        ]
    );
    let mut supply_of_c = vec![(1, Cmd::Approve(5))];
    supply_of_c.extend(begins(5, 36, 6, 11).into_iter().map(|c| (11, c)));
    assert_eq!(g.all_commands_of(5), supply_of_c);
    assert_eq!(
        g.formed(),
        vec![(1, 2, landing(1, B)), (1, 4, landing(5, C))]
    );
    assert_eq!(g.formed_number(1, 0), 6);
    assert_eq!(g.formed_number(1, 1), 7);
    assert_eq!(
        g.notices(2),
        vec![(2, NoticeKind::Ready), (6, NoticeKind::Met)]
    );
    assert_eq!(
        g.notices(4),
        vec![(2, NoticeKind::Ready), (11, NoticeKind::Met)]
    );
    for plan in [1, 3, 5] {
        assert!(g.notices(plan).is_empty(), "plan {plan}");
    }
}

#[test]
fn let_go_on_day_1_the_orders_and_the_hours() {
    let g = first_way();
    assert_eq!(g.all_orders_to(1), lift(1, B, &[1, 2], 90, 2));
    assert_eq!(g.all_orders_to(3), run(3, B, 50, 6));
    assert_eq!(g.all_orders_to(5), lift(5, C, &[3], 45, 7));
    assert_eq!(g.all_orders_to(6), run(6, C, 36, 11));
    assert_eq!(attacks(g), vec![(3, 1), (4, 2), (8, 3)]);
    assert_eq!(g.arrivals(1), vec![(B, n(112)), (A, n(148))]);
    assert_eq!(g.arrivals(3), vec![(B, n(160)), (A, n(184))]);
    assert_eq!(g.arrivals(5), vec![(C, n(216)), (A, n(252))]);
    assert_eq!(g.arrivals(6), vec![(C, n(288)), (A, n(324))]);
    assert_eq!(g.unloading_complete(1), vec![(2, n(124))]);
    assert_eq!(g.unloading_complete(3), vec![(2, fx("162.5"))]);
    assert_eq!(g.unloading_complete(5), vec![(6, fx("225.75"))]);
    assert_eq!(g.unloading_complete(6), vec![(4, fx("289.8"))]);
    assert_eq!(g.changed_side_day(2), Some(5));
    assert_eq!(g.changed_side_day(4), Some(10));
    assert_eq!(g.landed(&[3]), vec![(10, Pulse::Night, 3, 600)]);
}

#[test]
fn let_go_on_day_1_the_weights() {
    let g = first_way();
    assert_eq!(
        g.supply_from(1, 1),
        stocks(&[991, 892, 883, 877, 874, 821, 773, 770, 770, 770, 734, 734, 734, 734])
    );
    assert_eq!(
        g.supply_from(1, 2),
        stocks(&[0, 0, 0, 0, 0, 80, 124, 118, 112, 106, 100, 94, 88, 82])
    );
    assert_eq!(
        g.supply_from(1, 4),
        stocks(&[0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 36, 33])
    );
    assert_eq!(
        g.supply_from(5, 5),
        stocks(&[10, 4, 4, 4, 4, 4, 4, 4, 4, 4])
    );
    assert_eq!(g.supply_from(10, 6), stocks(&[45, 42, 39, 36, 36]));
    for (ship, fuel) in [(1, 968), (2, 968), (4, 968), (5, 952), (6, 952)] {
        assert_eq!(g.ship(14, ship).fuel_t, n(fuel), "ship {ship}");
        assert_eq!(g.ship(14, ship).supply_t, n(0), "ship {ship}");
    }
    assert!(g.nobody_unfed());
    assert_eq!(
        g.fed_at(C),
        vec![
            (11, 600, 600, 0),
            (12, 600, 600, 0),
            (13, 600, 600, 0),
            (14, 600, 600, 0),
        ]
    );
    assert_eq!(g.mornings[&11].reading[&(0, 6)], (n(45), n(3)));
}

#[test]
fn the_supply_of_b_meets_its_floor_on_the_morning_of_day_7() {
    let g = first_way();
    assert_eq!(g.mornings[&6].reading[&(4, 0)], (n(10), n(6)));
    assert_eq!(g.mornings[&7].reading[&(4, 0)], (n(84), n(6)));
    assert_eq!(g.mornings[&5].unmet[&3], vec!["after intent:2".to_string()]);
    assert!(g.mornings[&6].unmet[&3].is_empty());
    assert_eq!(g.mornings[&6].unmet[&4], vec!["after intent:3".to_string()]);
    assert!(g.mornings[&7].unmet[&4].is_empty());
    assert_eq!(released_on(g, 3), Some(6));
    assert_eq!(released_on(g, 4), Some(7));
    assert_eq!(released_on(g, 5), Some(11));
    // The run of 50 t has not sailed when the floor is met.
    assert_eq!(g.ship(6, 4).supply_t, n(50));
    for day in 2..=6 {
        assert_eq!(g.plan_state(day, 4), PlanState::Preparing, "day {day}");
        assert_eq!(
            g.plan_order(day, 4).waits_for,
            vec![not_met(WaitedFor::Intent(intent(3)), None)],
            "morning {day}"
        );
        assert!(
            g.reasons(day, 4)
                .iter()
                .any(|r| r.contains("after intent:3")),
            "day {day}: {:?}",
            g.reasons(day, 4)
        );
    }
}

#[test]
fn the_four_orders_as_roots_are_the_first_way_day_for_day() {
    let with = first_way();
    let roots = play(&roots());
    roots.nothing_refused();
    assert_eq!(roots.hashes.len(), 14);
    for day in 1..=14u32 {
        assert_eq!(roots.orders(day), with.orders(day), "day {day}");
        let of_the_orders: Vec<Cmd> = with
            .commands(day)
            .into_iter()
            .filter(|c| c.plan() != Some(1))
            .collect();
        let as_orders: Vec<Cmd> = roots
            .commands(day)
            .into_iter()
            .map(|c| shifted(c, 1))
            .collect();
        assert_eq!(as_orders, of_the_orders, "day {day}");
        let after = |g: &Game| {
            let t = &g.truth[day as usize];
            (t.bases.clone(), t.ships.clone(), t.land_units.clone())
        };
        assert_eq!(after(&roots), after(with), "day {day}");
    }
    for plan in 2..=5 {
        assert_eq!(roots.notices(plan - 1), with.notices(plan), "plan {plan}");
        assert_eq!(
            roots.plan_changes(plan - 1),
            with.plan_changes(plan),
            "plan {plan}"
        );
    }
}

#[test]
fn the_operations_plan_order_lists_its_orders_as_they_begin() {
    let g = first_way();
    let order = g.mornings[&3]
        .operation
        .as_ref()
        .expect("the tool answers for the operation");
    let orders = order["orders"].as_array().expect("its orders");
    let listed: Vec<(u64, &str)> = orders
        .iter()
        .map(|o| {
            (
                o["intent"].as_u64().expect("a number"),
                o["plan_state"].as_str().expect("a state"),
            )
        })
        .collect();
    assert_eq!(
        listed,
        vec![
            (2, "released"),
            (3, "preparing"),
            (4, "preparing"),
            (5, "preparing"),
        ]
    );
}

// ---------------------------------------------------------------- The second way

#[test]
fn let_go_on_day_4_everything_is_two_days_later() {
    let g = play(&let_go_on_day_4());
    g.nothing_refused();
    assert_eq!(g.all_commands_of(1), vec![(1, Cmd::Approve(1))]);
    assert_eq!(
        g.plan_changes(1),
        vec![(1, PlanState::Preparing), (4, PlanState::Released)]
    );
    assert_eq!(waits_to_launch(&g, 1), vec![2]);
    for plan in 2..=5 {
        assert!(waits_to_launch(&g, plan).is_empty(), "plan {plan}");
        assert_eq!(
            g.plan_changes(plan).first(),
            Some(&(1, PlanState::Preparing)),
            "plan {plan}"
        );
    }
    for day in 2..=3 {
        assert!(
            g.reasons(day, 2).iter().any(|r| r.contains("plan:1")),
            "day {day}: {:?}",
            g.reasons(day, 2)
        );
    }
    assert_eq!(
        g.all_commands_of(2),
        vec![
            (1, Cmd::Approve(2)),
            (4, Cmd::Approve(2)),
            (8, Cmd::Complete(2)),
        ]
    );
    let mut supply_of_b = vec![(1, Cmd::Approve(3))];
    supply_of_b.extend(begins(3, 50, 4, 8).into_iter().map(|c| (8, c)));
    assert_eq!(g.all_commands_of(3), supply_of_b);
    assert_eq!(
        g.all_commands_of(4),
        vec![
            (1, Cmd::Approve(4)),
            (9, Cmd::Approve(4)),
            (13, Cmd::Complete(4)),
        ]
    );
    let mut supply_of_c = vec![(1, Cmd::Approve(5))];
    supply_of_c.extend(begins(5, 36, 6, 13).into_iter().map(|c| (13, c)));
    assert_eq!(g.all_commands_of(5), supply_of_c);
    assert_eq!(g.all_orders_to(1), lift(1, B, &[1, 2], 90, 4));
    assert_eq!(g.all_orders_to(3), run(3, B, 50, 8));
    assert_eq!(g.all_orders_to(5), lift(5, C, &[3], 45, 9));
    assert_eq!(g.all_orders_to(6), run(6, C, 36, 13));
    assert_eq!(g.arrivals(1), vec![(B, n(160)), (A, n(196))]);
    assert_eq!(g.arrivals(3), vec![(B, n(208)), (A, n(232))]);
    assert_eq!(g.arrivals(5), vec![(C, n(264)), (A, n(300))]);
    assert_eq!(g.arrivals(6), vec![(C, n(336))]);
    assert_eq!(g.unloading_complete(1), vec![(2, n(172))]);
    assert_eq!(g.unloading_complete(5), vec![(6, fx("273.75"))]);
    assert_eq!(g.changed_side_day(2), Some(7));
    assert_eq!(g.changed_side_day(4), Some(12));
    assert_eq!(g.mornings[&8].reading[&(4, 0)], (n(10), n(6)));
    assert_eq!(g.mornings[&9].reading[&(4, 0)], (n(84), n(6)));
    assert_eq!(
        g.supply_from(1, 1),
        stocks(&[991, 982, 973, 874, 865, 859, 856, 803, 755, 752, 752, 752, 716, 716])
    );
    assert_eq!(
        g.supply_from(1, 2),
        stocks(&[0, 0, 0, 0, 0, 0, 0, 80, 124, 118, 112, 106, 100, 94])
    );
    assert_eq!(g.supply_from(7, 5), stocks(&[10, 4, 4, 4, 4, 4, 4, 4]));
    assert_eq!(g.supply_from(12, 6), stocks(&[45, 42, 39]));
    assert_eq!(g.ship(14, 6).fuel_t, n(976));
    assert_eq!(g.ship(14, 6).supply_t, n(36));
    assert_eq!(g.ship(14, 5).fuel_t, n(952));
    assert!(g.nobody_unfed());
}

// ---------------------------------------------------------------- The third way

#[test]
fn stopped_what_has_begun_goes_on_and_nothing_more_begins() {
    let g = play(&stopped());
    g.nothing_refused();
    assert_eq!(
        g.plan_changes(1),
        vec![
            (1, PlanState::Preparing),
            (1, PlanState::Released),
            (7, PlanState::Cancelled),
        ]
    );
    // The supply of B, released on day 6, goes on.
    assert_eq!(released_on(&g, 3), Some(6));
    assert_eq!(g.all_orders_to(3), run(3, B, 50, 6));
    assert_eq!(g.arrivals(3), vec![(B, n(160)), (A, n(184))]);
    assert_eq!(
        g.supply_from(1, 2),
        stocks(&[0, 0, 0, 0, 0, 80, 124, 118, 112, 106, 100, 94, 88, 82])
    );
    // The second landing is made ready and never sails.
    assert_eq!(g.notices(4), vec![(2, NoticeKind::Ready)]);
    assert_eq!(g.all_commands_of(4), vec![(1, Cmd::Approve(4))]);
    assert_eq!(g.all_commands_of(5), vec![(1, Cmd::Approve(5))]);
    assert_eq!(g.all_orders_to(5), vec![(1, Given::Landing(5, C, vec![3]))]);
    assert!(g.all_orders_to(6).is_empty());
    assert!(g.mornings[&7].unmet[&4].is_empty());
    for day in 7..=14 {
        assert_eq!(g.plan_state(day, 4), PlanState::Preparing, "day {day}");
        assert_eq!(g.plan_state(day, 5), PlanState::Preparing, "day {day}");
        for order in [4, 5] {
            assert!(
                g.reasons(day, order)
                    .iter()
                    .any(|r| r.contains("plan:1") && r.contains("cancelled")),
                "day {day}, intent {order}: {:?}",
                g.reasons(day, order)
            );
        }
    }
    assert_eq!(g.side_of(14, 4), Side::Japanese);
    assert_eq!(g.ship(14, 5).fuel_t, n(1000));
    assert_eq!(g.ship(14, 6).fuel_t, n(1000));
    assert_eq!(
        g.truth[14].land_units[&crate::common::values::unit(3)].hex,
        Some(A)
    );
    assert_eq!(
        g.supply_from(1, 1),
        stocks(&[991, 892, 883, 877, 874, 821, 818, 815, 812, 809, 806, 803, 800, 797])
    );
    assert_eq!(g.runs_added().len(), 1);
}

// ---------------------------------------------------------------- The name

/// A session as `sim-cli` opens one, the Allied seat played, with the
/// scenario's own commands taken in on their days.
fn session_of(text: &str) -> Session {
    let mut scenario = load(text);
    let commands = scenario.scripted_commands().clone();
    scenario.replace_commands(BTreeMap::new());
    let inside = scenario.orders_inside_a_day();
    let script_inside = scenario.scripted_orders_inside_day().clone();
    let name = scenario.name.clone();
    Session::new(
        scenario.world,
        &name,
        scenario.days,
        Seat::Player,
        Seat::Script(BTreeMap::new()),
    )
    .with_staffs(staffs())
    .with_commands(commands)
    .with_orders_inside_a_day(inside, script_inside)
}

fn ask(s: &mut Session, tool: &str, args: Value) -> Value {
    s.call(Side::Allied, tool, &args)
        .unwrap_or_else(|e| panic!("{tool} {args}: {}", e.message))
}

/// The name `command_state` gives intent `number`.
fn name_of(state: &Value, number: u64) -> Value {
    state["intents"]
        .as_array()
        .expect("the intents")
        .iter()
        .find(|i| i["intent"] == number || i["number"] == number)
        .unwrap_or_else(|| panic!("intent {number} in {state}"))["name"]
        .clone()
}

#[test]
fn the_name_is_taken_in_and_offered_from_the_list_and_then_by_number() {
    let mut s = session_of(&text());
    let before = ask(&mut s, "command_state", json!({}));
    assert_eq!(before["operation_name_offered"], "Placeholder Anvil");
    ask(&mut s, "end_day", json!({}));
    let after = ask(&mut s, "command_state", json!({}));
    assert_eq!(name_of(&after, 1), "Placeholder Anvil");
    assert_eq!(after["operation_name_offered"], "Placeholder Bellows");
    let a = ask(
        &mut s,
        "set_intent",
        json!({"intent_kind": "operation", "name": "Placeholder Bellows"}),
    );
    assert_eq!(a["status"], "queued", "{a}");
    ask(&mut s, "end_day", json!({}));
    let last = ask(&mut s, "command_state", json!({}));
    assert_eq!(name_of(&last, 8), "Placeholder Bellows");
    assert_eq!(last["operation_name_offered"], "Operation 9");
}

#[test]
fn the_name_is_changed_by_setting_the_operation_again() {
    let g = play(&renamed());
    g.nothing_refused();
    let amended = g.events.iter().any(|e| {
        matches!(
            &e.kind,
            EventKind::PlanAmended { plan, .. } if plan.raw() == 1
        )
    });
    assert!(!amended, "a new name is no amendment");
    let main = first_way();
    for day in 1..=14 {
        assert_eq!(g.orders(day), main.orders(day), "day {day}");
        assert_eq!(g.commands(day), main.commands(day), "day {day}");
    }
    let mut s = session_of(&renamed());
    for _ in 0..3 {
        ask(&mut s, "end_day", json!({}));
    }
    let state = ask(&mut s, "command_state", json!({}));
    assert_eq!(name_of(&state, 1), "Placeholder Cobra");
}

#[test]
fn a_bad_name_is_refused() {
    let operation = |number: u32, name: Option<&str>| {
        let name = name.map_or(String::new(), |name| format!("\nname = \"{name}\""));
        command_table(
            2,
            &format!("kind = \"set_intent\"\nintent = {number}\nintent_kind = \"operation\"{name}"),
        )
    };
    let long = "A".repeat(25);
    let more = [
        operation(10, None),
        operation(11, Some("")),
        operation(12, Some(&long)),
        operation(13, Some(" Anvil")),
        operation(14, Some("An-vil")),
        command_table(
            2,
            "kind = \"set_intent\"\nintent = 15\nintent_kind = \"hold\"\nbase = 1\nname = \"Placeholder Cobra\"",
        ),
    ]
    .join("");
    let t = changed(&text(), "days = 14\n", "days = 2\n");
    let g = play(&at(&t, "orders", &more));
    let refused: Vec<(u32, String)> = g
        .refusals()
        .into_iter()
        .map(|(day, _, reason)| {
            let printed = format!("{reason:?}");
            let kind = printed.split(['(', ' ', '{']).next().unwrap_or("");
            (day, kind.to_string())
        })
        .collect();
    assert_eq!(refused, vec![(2, "BadName".to_string()); 6]);
    // A name of 24 letters and digits with a space inside is taken.
    let fits = operation(10, Some("Placeholder Anvil 2 3456"));
    let g = play(&at(&t, "orders", &fits));
    g.nothing_refused();
}

// ---------------------------------------------------------------- The other statements

#[test]
fn a_forces_limit_on_an_order_is_checked_as_a_roots_where_the_operation_has_none() {
    let g = play(&a_limit_on_an_order(false));
    g.nothing_refused();
    let limit = g.mornings[&2].state.intents[&intent(5)]
        .limits
        .forces
        .clone()
        .expect("a forces limit");
    assert_eq!(
        limit.task_forces,
        [TaskForceId::new(6), TaskForceId::new(8)]
            .into_iter()
            .collect()
    );
}

#[test]
fn a_forces_limit_wider_than_the_operations_is_refused() {
    let g = play(&a_limit_on_an_order(true));
    let refused: Vec<(u32, CommandRefusal)> = g
        .refusals()
        .into_iter()
        .map(|(day, _, reason)| (day, reason))
        .collect();
    assert_eq!(
        refused,
        vec![(2, CommandRefusal::WiderThanParent(intent(1)))]
    );
}

#[test]
fn his_own_approve_releases_one_order_before_the_go() {
    let g = play(&his_own_approve());
    g.nothing_refused();
    assert_eq!(g.plan_changes(1), vec![(1, PlanState::Preparing)]);
    assert_eq!(released_on(&g, 2), Some(2));
    assert_eq!(
        g.all_commands_of(2),
        vec![(1, Cmd::Approve(2)), (6, Cmd::Complete(2))]
    );
    assert_eq!(g.all_orders_to(1), lift(1, B, &[1, 2], 90, 2));
    assert_eq!(g.changed_side_day(2), Some(5));
    // Nothing else is released: the supply of B forms and loads its run and
    // does not sail.
    assert_eq!(
        g.all_commands_of(3),
        vec![
            (1, Cmd::Approve(3)),
            (6, Cmd::AddRun(3, n(50), vec![4], [6, 7, 7, 10])),
            (6, Cmd::Commit(3, vec![4], 6, 9)),
        ]
    );
    assert_eq!(g.all_orders_to(3), vec![(6, Given::LoadTo(3, n(50), None))]);
    assert_eq!(g.ship(14, 4).supply_t, n(50));
    assert_eq!(waits_to_launch(&g, 1), vec![6]);
    for plan in 2..=5 {
        assert!(waits_to_launch(&g, plan).is_empty(), "plan {plan}");
    }
    for plan in 3..=5 {
        assert_eq!(
            g.plan_changes(plan),
            vec![(1, PlanState::Preparing)],
            "plan {plan}"
        );
    }
    assert_eq!(g.side_of(14, 4), Side::Japanese);
}

#[test]
fn an_order_written_under_the_operation_after_it_is_let_go() {
    let g = play(&an_order_written_later());
    g.nothing_refused();
    let hold = &g.mornings[&3].state.intents[&intent(8)];
    assert_eq!(hold.parent, Some(intent(1)));
    assert_eq!(hold.maker, Maker::Commander);
    assert_eq!(hold.plan, PlanId::new(6));
    assert_eq!(
        g.all_commands_of(6),
        vec![(3, Cmd::Approve(6)), (3, Cmd::Approve(6))]
    );
    // His supply of base 2 stands for the place: the hold forms none.
    assert_eq!(
        g.formed(),
        vec![(1, 2, landing(1, B)), (1, 4, landing(5, C))]
    );
    assert_eq!(g.runs_added(), first_way().runs_added());
    assert_eq!(g.changed_side_day(4), Some(10));
}

#[test]
fn the_operation_withdrawn_with_one_order_released_and_the_rest_preparing() {
    let g = play(&withdrawn());
    g.nothing_refused();
    assert_eq!(g.plan_changes(1).last(), Some(&(3, PlanState::Complete)));
    assert_eq!(g.plan_changes(2).last(), Some(&(3, PlanState::Complete)));
    for plan in 3..=5 {
        assert_eq!(
            g.plan_changes(plan),
            vec![(1, PlanState::Preparing), (3, PlanState::Cancelled)],
            "plan {plan}"
        );
    }
    assert_eq!(g.mornings[&4].state.intents_in_force().count(), 0);
    assert!(g.runs_added().is_empty());
    assert_eq!(g.side_of(14, 2), Side::Japanese);
    assert_eq!(g.side_of(14, 4), Side::Japanese);
    for day in 4..=14 {
        assert!(g.commands(day).is_empty(), "day {day}");
    }
}

#[test]
fn the_same_start_gives_the_same_game() {
    let again = play(&text());
    let main = first_way();
    assert_eq!(again.hashes, main.hashes);
    assert_eq!(again.handed, main.handed);
    assert_eq!(again.mornings, main.mornings);
}

// ---------------------------------------------------------------- The properties

fn every_game() -> Vec<(&'static str, String)> {
    vec![
        ("let go on day 1", text()),
        ("the four roots", roots()),
        ("let go on day 4", let_go_on_day_4()),
        ("stopped", stopped()),
        ("his own approve", his_own_approve()),
        ("an order written later", an_order_written_later()),
        ("withdrawn", withdrawn()),
        ("renamed", renamed()),
    ]
}

/// The supply in every base and aboard every ship.
fn tons(truth: &TruthState) -> Fixed {
    let ashore = truth
        .bases
        .values()
        .fold(Fixed::ZERO, |sum, b| sum + b.supply_t);
    truth.ships.values().fold(ashore, |sum, s| sum + s.supply_t)
}

/// The men of the Allied side, ashore and aboard.
fn men(truth: &TruthState) -> u32 {
    let ashore: u32 = truth.land_units.values().map(|u| u.men_ashore).sum();
    let aboard: u32 = truth
        .ships
        .values()
        .filter_map(|s| s.troops.map(|t| t.men))
        .sum();
    ashore + aboard
}

/// The plans the staff releases on `day`: a plan it approves that the
/// morning found preparing, or found a draft and that it approves twice.
fn released_by_the_staff(g: &Game, day: u32) -> Vec<u32> {
    let state = &g.mornings[&day].state;
    let mut approvals: BTreeMap<u32, u32> = BTreeMap::new();
    for c in g.commands(day) {
        if let Cmd::Approve(plan) = c {
            *approvals.entry(plan).or_default() += 1;
        }
    }
    approvals
        .into_iter()
        .filter(
            |(plan, times)| match state.plans.get(&PlanId::new(*plan)).map(|p| p.state) {
                Some(PlanState::Draft) => *times >= 2,
                Some(PlanState::Preparing) => *times >= 1,
                _ => false,
            },
        )
        .map(|(plan, _)| plan)
        .collect()
}

#[test]
fn in_every_game_scenario_142s_properties_hold() {
    for (name, text) in every_game() {
        let g = play(&text);
        for day in 1..=g.days() {
            let state = &g.mornings[&day].state;
            let before = &g.truth[(day - 1) as usize];
            let after = &g.truth[day as usize];
            // No run is added for a base that is not the side's.
            for c in g.commands(day) {
                let Cmd::AddRun(plan, ..) = c else {
                    continue;
                };
                let base = state
                    .intents_in_force()
                    .filter(|i| i.plan.raw() == plan)
                    .find_map(|i| match i.kind {
                        IntentKind::KeepSupplied { base, .. } => Some(base),
                        _ => None,
                    })
                    .unwrap_or_else(|| panic!("{name}, day {day}: plan {plan} has a supply"));
                assert_eq!(before.bases[&base].side, Side::Allied, "{name}, day {day}");
            }
            // Nothing of his that is told to wait is released by the staff.
            for plan in released_by_the_staff(&g, day) {
                let owner = &state.intents[&state.plans[&PlanId::new(plan)].intent];
                let his = owner.maker == Maker::Commander
                    && matches!(
                        owner.kind,
                        IntentKind::TakePlace { .. } | IntentKind::KeepSupplied { .. }
                    );
                if his {
                    let unmet = &g.mornings[&day].unmet[&owner.id.raw()];
                    assert!(
                        unmet.is_empty(),
                        "{name}, day {day}, plan {plan}: {unmet:?}"
                    );
                }
            }
            // The men, the ships and the tons are conserved.
            assert_eq!(men(after), men(before), "{name}, day {day}");
            for ship in before.ships.keys() {
                assert!(after.ships.contains_key(ship), "{name}, day {day}: {ship}");
            }
            let gone =
                g.events
                    .iter()
                    .filter(|e| e.day == day)
                    .fold(Fixed::ZERO, |sum, e| match &e.kind {
                        EventKind::BaseSupplySpent { paid_t, .. } => sum + *paid_t,
                        EventKind::BaseChangedSide { supply_lost_t, .. } => sum + *supply_lost_t,
                        _ => sum,
                    });
            assert_eq!(tons(before) - tons(after), gone, "{name}, day {day}");
        }
    }
}

#[test]
fn in_every_game_no_order_of_the_operation_is_released_by_the_staff_before_the_go() {
    for (name, text) in every_game() {
        let g = play(&text);
        for day in 1..=g.days() {
            let state = &g.mornings[&day].state;
            let released = released_by_the_staff(&g, day);
            let gone = state
                .plans
                .get(&PlanId::new(1))
                .is_some_and(|p| p.state == PlanState::Released)
                || released.contains(&1);
            for plan in &released {
                let owner = &state.intents[&state.plans[&PlanId::new(*plan)].intent];
                if owner.parent == Some(intent(1)) && owner.maker == Maker::Commander {
                    assert!(gone, "{name}, day {day}: plan {plan}");
                }
            }
        }
    }
}

/// The architect's ruling 29 on step 2's build (rule 22): `propose` of an
/// operation gives no proposal, and says why in words that are true; of an
/// order of the operation it answers as of a root, its chain naming the
/// operation.
#[test]
fn propose_of_an_operation_says_it_proposes_for_its_orders() {
    let mut s = session_of(&text());
    ask(&mut s, "end_day", json!({}));
    let refused = s
        .call(Side::Allied, "propose", &json!({"intent": 1}))
        .expect_err("no proposal for an operation");
    assert_eq!(
        refused.message,
        "intent:1 is an operation: the staff proposes for each of its orders and not for the operation (plan_order of intent:1 lists them)"
    );
    let order = ask(&mut s, "propose", json!({"intent": 3}));
    assert_eq!(order["kind"], "propose", "{order}");
    assert_eq!(
        order["reason"]["serves"]["chain"][0]["intent"], 1,
        "{order}"
    );
    assert_eq!(
        order["reason"]["serves"]["chain"][0]["statement"], "the operation Placeholder Anvil",
        "{order}"
    );
}
