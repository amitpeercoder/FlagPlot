//! The stock by day in the staff's reading (decision 0252, rule 6 and stage
//! 8a): `preview` gives, for each side of its answer, the readings the
//! staff's planning of a supply order ends with, the draft's own runs landed
//! in them. Over scenario 36 on the frozen step 1 figures, as
//! `holds_and_preview.rs` plays it: the Allied side keeps base 2, T, supplied
//! from base 1 with ships 1 and 2 (`tests/scenario_36_one_convoy.rs`, whose
//! hand calculation gives the figures and the rules of a run used here and
//! is not said again).
//!
//! # Statements and hand calculation
//!
//! Written by the architect before the code. Everything is asserted
//! exactly. If the code disagrees, the code or a statement is wrong: do not
//! change a number here to make a test pass. A mismatch goes back to the
//! architect.
//!
//! ## What is given
//!
//! S1. Each side of a `preview`, `as_things_stand` and `with_change`, has the
//!     key `stock_by_day`. It is null where the staff has no proposal for
//!     the intent or its planning has no readings (the order is not a supply
//!     order, the place is not a base of the side's, or the order is not
//!     ready to be planned). Otherwise it is an object: `hex` as `{q, r}`,
//!     `floor_days`, and `days`, a list.
//! S2. `days` has one entry for each day from the day the orders are for to
//!     30 days after it, 31 entries, in order: `day`; `stock_t`, the stock
//!     at the start of that day; `use_t`, that day's planned use; `days`,
//!     the stock over the use, or null where the use is 0; `landing_t`, the
//!     tons the staff counts as landed that day, from the runs it proposes,
//!     the runs of plans already approved and the side's own supply lines;
//!     and `below_floor`, true where `days` is below `floor_days`. Tons and
//!     days are decimal strings, as every other figure of the answer is.
//! S3. They are the readings the planning loop holds when it ends
//!     (`crates/sim-staff/src/proposal.rs`), cut to those 31 days: no figure
//!     is worked for this that the staff did not work before. So for every
//!     day but the last, the next day's `stock_t` is this day's `stock_t`
//!     less its `use_t` plus its `landing_t`, and not below 0; and every run
//!     of the same side's `runs` is in `landing_t` on the day after its
//!     `arrive`, which is where the staff counts a run's load as ashore.
//! S4. What the staff decides is what it decided: each side's `orders`,
//!     `commands`, `no_orders`, `runs`, `next_run`, `first_day_below` and
//!     `binds` are what they were before the key was added.
//! S5. A preview of an order that is not a supply order (a hold of base 2
//!     alone) has `stock_by_day` null in `with_change`.
//!
//! ## The game and the draft
//!
//! `holds_and_preview.rs`'s session: scenario 36 with its commands taken
//! out. The player gives the scenario's two commands (`set_intent` of base 2
//! with a floor of 30 days and an interval of 15; the forces limit of ships
//! 1 and 2 with base 1 as the source), holds no ship, and then asks for
//! `preview` of
//! `{"command": "set_intent", "intent": 1, "base": 2, "floor_days": 40, "interval_days": 15}`.
//! The orders are for day 1. `as_things_stand` is the order with its floor
//! at 30 days and `with_change` with its floor at 40.
//!
//! T holds 100 t and its 2000 men use 10 t a day; no supply line gives to
//! it and no plan is approved, so nothing lands but the proposed runs.
//!
//! ## As things stand: a floor of 30 days, a stock of 300 t
//!
//! The runs are scenario 36's own (`the_proposal_is_what_the_staff_would_do_
//! and_the_runs_of_thirty_days`): 360 t in ship 1, loaded on day 1, arriving
//! on day 2; and 150 t, loaded on day 16, arriving on day 17. If `runs` is
//! not those two, stop: the figures below rest on them.
//!
//! The first run is counted ashore on day 3 and the second on day 18.
//!
//! | Day      | `stock_t`                 | `landing_t` | `days`   | `below_floor` |
//! | -------- | ------------------------- | ----------- | -------- | ------------- |
//! | 1        | 100                       | 0           | 10       | true          |
//! | 2        | 90                        | 0           | 9        | true          |
//! | 3        | 80                        | 360         | 8        | true          |
//! | 4        | 80 - 10 + 360 = 430       | 0           | 43       | false         |
//! | 5 to 17  | 420 falling by 10 to 300  | 0           | 42 to 30 | false         |
//! | 18       | 290                       | 150         | 29       | true          |
//! | 19       | 290 - 10 + 150 = 430      | 0           | 43       | false         |
//! | 20 to 31 | 420 falling by 10 to 310  | 0           | 42 to 31 | false         |
//!
//! `use_t` is 10 on every day. `floor_days` is 30. Day 17 reads 300 t, 30
//! days, which is not below the floor. Day 18 is: the staff counts the
//! second run ashore on the day after it arrives, so its own reading of day
//! 18 is 290 t, a day under the floor, as scenario 36's rule of when a run
//! is needed has it. No third run is in the 30 days: the reading first
//! falls below 300 t again on day 33, for which a run would be ordered on
//! day 31.
//!
//! ## With the change: a floor of 40 days, a stock of 400 t
//!
//! Day 1: a run ordered today arrives on day 2; without it the reading of
//! day 3 is 80 t, below 400. Its load is 400 - 90 + 150 = 460 t
//! (`holds_and_preview.rs` has that figure). Counted ashore on day 3, the
//! reading of day 4 is 80 - 10 + 460 = 530 t, and falls by 10 t a day: 400 t
//! on day 17, 390 t on day 18. On day 15 a run would arrive on day 16 and
//! the reading of day 17 is 400 t, not below: no run. On day 16 a run would
//! arrive on day 17 and the reading of day 18 is 390 t, below: a run, of 400
//! less the 400 t projected for day 17 and not below 0, plus 150: 150 t,
//! loaded on day 16, arriving on day 17, counted ashore on day 18. If
//! `runs` is not those two (460 t, load 1, arrive 2; 150 t, load 16, arrive
//! 17), stop.
//!
//! | Day      | `stock_t`                 | `landing_t` | `days`   | `below_floor` |
//! | -------- | ------------------------- | ----------- | -------- | ------------- |
//! | 1        | 100                       | 0           | 10       | true          |
//! | 2        | 90                        | 0           | 9        | true          |
//! | 3        | 80                        | 460         | 8        | true          |
//! | 4        | 530                       | 0           | 53       | false         |
//! | 5 to 17  | 520 falling by 10 to 400  | 0           | 52 to 40 | false         |
//! | 18       | 390                       | 150         | 39       | true          |
//! | 19       | 390 - 10 + 150 = 530      | 0           | 53       | false         |
//! | 20 to 31 | 520 falling by 10 to 410  | 0           | 52 to 41 | false         |
//!
//! `use_t` is 10 on every day. `floor_days` is 40.
//!
//! ## What else is held
//!
//! - The answer is valid by `preview.schema.json`, in which `stock_by_day`
//!   is a required key of both sides.
//! - The preview changes nothing: the state's hash before and after is the
//!   same, as `a_preview_changes_nothing_and_says_what_the_staff_would_do`
//!   holds it.
//! - S3's sum holds of every pair of days of both lists, worked by the test
//!   from the answer's own figures.

use crate::support;

use std::collections::BTreeMap;

use serde_json::{json, Value};
use sim_agent::{Seat, Session};
use sim_core::state::Side;
use support::{load, schemas};

/// Scenario 36 with its commands taken out, played as `holds_and_preview.rs`
/// plays it, the scenario's two commands given.
fn player_with_scenario_36_commands() -> (Session, support::validator::Schemas) {
    let mut scenario = load("36_one_convoy.toml", 1942);
    scenario.replace_commands(BTreeMap::new());
    let name = scenario.name.clone();
    let session = Session::new(
        scenario.world,
        &name,
        scenario.days,
        Seat::Player,
        Seat::Script(BTreeMap::new()),
    )
    .with_staffs(sim_staff::staffs());
    (session, schemas())
}

fn call(
    session: &mut Session,
    schemas: &support::validator::Schemas,
    tool: &str,
    args: Value,
) -> Value {
    let answer = session
        .call(Side::Allied, tool, &args)
        .unwrap_or_else(|e| panic!("{tool}: {e}"));
    let kind = answer["kind"].as_str().expect("an answer has a kind");
    let errors = schemas.check(&format!("{kind}.schema.json"), &answer);
    assert!(errors.is_empty(), "{tool} {args}: {errors:?}\n{answer}");
    answer
}

fn given_game() -> (Session, support::validator::Schemas) {
    let (mut session, schemas) = player_with_scenario_36_commands();
    let a = call(
        &mut session,
        &schemas,
        "set_intent",
        json!({"base": 2, "floor_days": 30, "interval_days": 15}),
    );
    assert_eq!(a["status"], "queued", "{a}");
    let a = call(
        &mut session,
        &schemas,
        "set_limit",
        json!({"limit": "forces", "intent": 1, "ships": [1, 2], "source": 1}),
    );
    assert_eq!(a["status"], "queued", "{a}");
    (session, schemas)
}

fn dec_of(value: &Value) -> i64 {
    value
        .as_str()
        .unwrap_or_else(|| panic!("a decimal string, not {value}"))
        .parse::<i64>()
        .unwrap_or_else(|_| panic!("a whole number of tons or days, not {value}"))
}

/// The runs of a side as (load, arrive, ship numbers) of the answer.
fn runs_of(side: &Value) -> Vec<(String, u64, u64, Vec<u64>)> {
    side["runs"]
        .as_array()
        .unwrap()
        .iter()
        .map(|r| {
            (
                r["load_t"].as_str().unwrap().to_string(),
                r["days"]["load"].as_u64().unwrap(),
                r["days"]["arrive"].as_u64().unwrap(),
                r["ships"]
                    .as_array()
                    .unwrap()
                    .iter()
                    .map(|s| s.as_u64().unwrap())
                    .collect(),
            )
        })
        .collect()
}

/// One row of a hand calculation's table: the days it covers, the stock at
/// the start of the first of them and the step it falls by (0 for one day),
/// the landing, the days of supply at the first and last of them, and
/// whether they are below the floor.
struct Row {
    first: u64,
    last: u64,
    stock_first: i64,
    landing: i64,
    below: bool,
}

/// Every cell of a table of the doc comment, asserted: `days` of 31 entries,
/// `use_t` 10 on each, the stock falling by 10 t a day inside a row, the
/// figure the stock over 10.
fn assert_table(side: &Value, floor: i64, rows: &[Row]) {
    let sbd = &side["stock_by_day"];
    assert!(
        sbd["hex"]["q"].is_i64() && sbd["hex"]["r"].is_i64(),
        "{sbd}"
    );
    assert_eq!(sbd["floor_days"], floor, "{sbd}");
    let days = sbd["days"].as_array().expect("a list of days");
    assert_eq!(days.len(), 31, "{sbd}");
    let mut seen = 0;
    for row in rows {
        for day in row.first..=row.last {
            let cell = &days[(day - 1) as usize];
            let stock = row.stock_first - 10 * (day - row.first) as i64;
            let landing = if day == row.first { row.landing } else { 0 };
            assert_eq!(cell["day"], day, "{cell}");
            assert_eq!(dec_of(&cell["stock_t"]), stock, "day {day}: {cell}");
            assert_eq!(dec_of(&cell["use_t"]), 10, "day {day}: {cell}");
            assert_eq!(dec_of(&cell["days"]), stock / 10, "day {day}: {cell}");
            assert_eq!(dec_of(&cell["landing_t"]), landing, "day {day}: {cell}");
            assert_eq!(cell["below_floor"], row.below, "day {day}: {cell}");
            seen += 1;
        }
    }
    assert_eq!(seen, 31);
}

#[test]
fn the_stock_by_day_is_the_staffs_reading_cell_for_cell() {
    let (mut session, schemas) = given_game();
    let hash = session.state_hash();
    let v = call(
        &mut session,
        &schemas,
        "preview",
        json!({"command": "set_intent", "intent": 1, "base": 2, "floor_days": 40, "interval_days": 15}),
    );
    assert_eq!(v["day"], 1, "the orders are for day 1");
    let now = &v["as_things_stand"];
    let with = &v["with_change"];

    // S4 and the runs the figures rest on: stop if they are not these.
    let load_of = |side: &Value| -> Vec<(String, u64, u64)> {
        runs_of(side)
            .into_iter()
            .map(|(load, from, to, _)| (load, from, to))
            .collect()
    };
    assert_eq!(
        load_of(now),
        vec![("360".to_string(), 1, 2), ("150".to_string(), 16, 17)],
        "{now}"
    );
    assert_eq!(
        load_of(with),
        vec![("460".to_string(), 1, 2), ("150".to_string(), 16, 17)],
        "{with}"
    );
    assert_eq!(now["runs"].as_array().unwrap().len(), 2);
    assert_eq!(with["runs"].as_array().unwrap().len(), 2);
    assert_eq!(with["first_day_below"], 1);

    // S1, S2: the key, 31 days, the two tables cell for cell.
    // As things stand: a floor of 30 days.
    assert_table(
        now,
        30,
        &[
            Row {
                first: 1,
                last: 2,
                stock_first: 100,
                landing: 0,
                below: true,
            },
            Row {
                first: 3,
                last: 3,
                stock_first: 80,
                landing: 360,
                below: true,
            },
            Row {
                first: 4,
                last: 17,
                stock_first: 430,
                landing: 0,
                below: false,
            },
            Row {
                first: 18,
                last: 18,
                stock_first: 290,
                landing: 150,
                below: true,
            },
            Row {
                first: 19,
                last: 31,
                stock_first: 430,
                landing: 0,
                below: false,
            },
        ],
    );
    // With the change: a floor of 40 days.
    assert_table(
        with,
        40,
        &[
            Row {
                first: 1,
                last: 2,
                stock_first: 100,
                landing: 0,
                below: true,
            },
            Row {
                first: 3,
                last: 3,
                stock_first: 80,
                landing: 460,
                below: true,
            },
            Row {
                first: 4,
                last: 17,
                stock_first: 530,
                landing: 0,
                below: false,
            },
            Row {
                first: 18,
                last: 18,
                stock_first: 390,
                landing: 150,
                below: true,
            },
            Row {
                first: 19,
                last: 31,
                stock_first: 530,
                landing: 0,
                below: false,
            },
        ],
    );

    // The hex is base 2's, the same in both.
    assert_eq!(now["stock_by_day"]["hex"], with["stock_by_day"]["hex"]);

    // S3: the next day's stock is this day's less its use plus its landing,
    // not below 0, for every pair of days of both lists; and each run is in
    // `landing_t` on the day after its arrival.
    for side in [now, with] {
        let days = side["stock_by_day"]["days"].as_array().unwrap();
        for pair in days.windows(2) {
            let (a, b) = (&pair[0], &pair[1]);
            let next =
                (dec_of(&a["stock_t"]) - dec_of(&a["use_t"]) + dec_of(&a["landing_t"])).max(0);
            assert_eq!(dec_of(&b["stock_t"]), next, "{a} then {b}");
        }
        for (load, _, arrive, _) in runs_of(side) {
            let cell = &days[arrive as usize]; // the day after arrival, day n at index n - 1
            assert_eq!(cell["day"], arrive + 1);
            assert_eq!(cell["landing_t"].as_str().unwrap(), load, "{cell}");
        }
    }

    // The answer's own other keys are as before the key was added (S4 is
    // held by the runs above and by `holds_and_preview.rs`); nothing changed.
    assert_eq!(session.state_hash(), hash);
}

#[test]
fn a_preview_of_an_order_that_is_not_a_supply_order_has_the_key_null() {
    // S5: a hold of base 2 alone.
    let (mut session, schemas) = player_with_scenario_36_commands();
    let v = call(
        &mut session,
        &schemas,
        "preview",
        json!({"command": "set_intent", "intent_kind": "hold", "base": 2}),
    );
    assert!(v["with_change"]["stock_by_day"].is_null(), "{v}");
    assert!(
        v["with_change"]
            .as_object()
            .unwrap()
            .contains_key("stock_by_day"),
        "the key is there, and null: {v}"
    );
    assert!(
        v["as_things_stand"]
            .as_object()
            .unwrap()
            .contains_key("stock_by_day"),
        "{v}"
    );
}
