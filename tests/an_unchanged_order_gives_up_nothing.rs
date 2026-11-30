//! A preview of a `set_intent` that changes nothing lists nothing in
//! `other_plans_give_up` (found on pull request 765's reading, open since).
//!
//! # Hand calculation
//!
//! Scenario 137's game on the evening of day 1 after day 1 has been played,
//! with draft W of scenario 137b (the order to control island 1 and two
//! landings written under it) approved on the evening before: intent 1 is
//! in force, intents 2 and 3 are the commander's landings under it and the
//! staff has formed intents 4 to 8 under them (the readiness tasks and the
//! neutralising tasks).
//!
//! The preview `set_intent` of intent 1, `control_island` island 1, is the
//! order as it stands. The staff does for every other intent on day 2 what
//! it does with the order as it is: the decisions of intents 4 to 8 are
//! one decision to give no order each, with the same words, as things stand
//! and with the change. So `other_plans_give_up` is the empty list.
//!
//! What differed before was one number and no act of the staff: the
//! amendment a reason is made under, which the change itself raises (2 as
//! things stand, 3 with it). The lists named intents 4 to 8, each "(0 orders,
//! 0 commands and 1 decisions to give no order as things stand; 0, 0 and 1
//! with it)", the same counts on both sides.

use crate::scenario_137b_the_draft_as_one::{draft_w, game_text, load};

use serde_json::{json, Value};
use sim_agent::{Seat, Session};
use sim_core::state::Side;
use sim_staff::staffs;
use std::collections::BTreeMap;

const ALLIED: Side = Side::Allied;

fn evening_of_day_one() -> Session {
    let mut scenario = load(&game_text());
    let commands = scenario.scripted_commands().clone();
    scenario.replace_commands(BTreeMap::new());
    let inside = scenario.orders_inside_a_day();
    let script_inside = scenario.scripted_orders_inside_day().clone();
    let name = scenario.name.clone();
    let mut session = Session::new(
        scenario.world,
        &name,
        scenario.days,
        Seat::Player,
        Seat::Script(BTreeMap::new()),
    )
    .with_staffs(staffs())
    .with_commands(commands)
    .with_orders_inside_a_day(inside, script_inside);
    let leave = json!({"leave": "launch", "given": true});
    let a = call(&mut session, "set_leave", &leave);
    assert_eq!(a["status"], "queued", "{a}");
    let p = call(&mut session, "preview", &draft_w());
    assert_eq!(p["preview"], 1, "{p}");
    let a = call(&mut session, "approve", &json!({"preview": 1}));
    assert_eq!(a["status"], "queued", "{a}");
    call(&mut session, "end_day", &json!({}));
    session
}

fn call(session: &mut Session, tool: &str, args: &Value) -> Value {
    session
        .call(ALLIED, tool, args)
        .unwrap_or_else(|e| panic!("{tool} {args}: {}", e.message))
}

#[test]
fn a_preview_of_the_order_as_it_stands_gives_up_nothing() {
    let mut session = evening_of_day_one();
    let intents = call(&mut session, "command_state", &json!({}));
    let staffs_own = intents["intents"]
        .as_array()
        .expect("intents")
        .iter()
        .filter(|i| i["maker"] == "staff")
        .count();
    assert!(
        staffs_own >= 5,
        "the staff has formed intents under the order: {intents}"
    );
    let p = call(
        &mut session,
        "preview",
        &json!({"command": "set_intent", "intent": 1,
                "intent_kind": "control_island", "island": 1}),
    );
    assert_eq!(p["valid"], true, "{p}");
    assert_eq!(p["other_plans_give_up"], json!([]), "{p}");
}
