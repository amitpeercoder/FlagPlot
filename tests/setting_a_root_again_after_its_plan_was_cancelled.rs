//! Setting a root again after its plan was cancelled, with an intent the
//! staff formed beneath it in force (decision 0248, ruling 7; decision
//! 0117, item 9).
//!
//! Scenario 81's file, with a `cancel_plan` of plan 1 on day 2 and the
//! `set_intent` of intent 1 again on day 4. Setting the take again drafts it
//! a new plan; the "ready a landing" the staff formed beneath it on day 1
//! served the plan that ended and serves the new one, so the day's check of
//! the state passes. Before the mend the game stopped on day 4 with "has a
//! place in the intent tree its rules do not allow".

use std::path::PathBuf;

use sim_core::ids::IntentId;
use sim_core::state::Side;
use sim_staff::{as_staffs, staffs};

use crate::common;

const AGAIN: &str = "\n[[command]]\nday = 2\nside = \"allied\"\nkind = \"cancel_plan\"\nplan = 1\n\n[[command]]\nday = 4\nside = \"allied\"\nkind = \"set_intent\"\nintent = 1\nintent_kind = \"take_place\"\nhex = [4, 0]\n";

#[test]
fn the_staffs_intent_beneath_serves_the_new_plan() {
    let path: PathBuf = common::data_dir().join("scenarios/81_told_to_wait.toml");
    let text = std::fs::read_to_string(&path).expect("the scenario file reads") + AGAIN;
    let mut scenario = common::from_text_with(&text, &path, &common::frozen()).expect("it loads");
    let held = staffs();
    while scenario
        .next_day_watched(as_staffs(&held), &mut |_, _| {})
        .expect("every day resolves and its check of the state passes")
        .is_some()
    {}
    let state = scenario.world.command_state(Side::Allied);
    let root = &state.intents[&IntentId::new(1)];
    assert_ne!(root.plan.raw(), 1, "the take was drafted a new plan");
    let below = &state.intents[&IntentId::new(2)];
    assert_eq!(
        below.plan, root.plan,
        "the landing beneath serves the new plan"
    );
}
