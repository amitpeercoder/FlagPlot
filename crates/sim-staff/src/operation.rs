//! An operation's go (decision 0248, rules 18 and 19). An operation has a
//! plan of its own, drafted when it is stated, and the side's leaves act on
//! it as on any root's. For every plan under it the leaves read are the
//! operation's plan's, not the side's
//! ([`sim_core::command::CommandState::leaves_for`]):
//!
//! - the operation's plan is made ready and released before any order under
//!   it is served that morning, in every doctrine, and a plan just released is
//!   read as released the same morning (ruling 11): [`lead`] moves the plans
//!   of the morning's planned state and [`hand_in`] hands the approvals in,
//!   once, from the supply doctrine's step, which runs first;
//! - while the operation's plan is a draft nothing is made ready under it,
//!   while it is preparing every order is made ready and none released, and
//!   once it is cancelled the staff makes nothing more ready and releases
//!   nothing more under it: each order's reason says so ([`words`]);
//! - no order's plan hands in "waits for leave to launch": the operation's
//!   plan does, once in the game's life, on the first morning an order under
//!   it is ready and nothing but the go keeps it (ruling 12).
//!
//! The doctrine reads the side's own command state and its own events.

use sim_core::command::{
    CommandKind, CommandState, Intent, IntentKind, Leave, NoticeBasis, NoticeKind, Plan, PlanId,
    PlanState,
};
use sim_core::ids::IntentId;
use sim_core::view::SideView;

use crate::handin::Out;
use crate::reasons::{plan_for, serving};
use crate::told::notice_given;

/// One approval the side's leaves give an operation's plan this morning.
#[derive(Clone, Copy, PartialEq, Eq, Debug)]
pub(crate) struct Step {
    pub(crate) intent: IntentId,
    pub(crate) plan: PlanId,
    pub(crate) from: PlanState,
    pub(crate) to: PlanState,
}

/// The approvals the side's own leaves give the plans of the operations in
/// force this morning, in the order of the operations' numbers: a draft made
/// ready on leave to prepare, a plan preparing released on leave to launch,
/// the two in one morning where both are given.
pub(crate) fn steps(state: &CommandState) -> Vec<Step> {
    let mut found = Vec::new();
    for operation in state
        .intents_in_force()
        .filter(|intent| matches!(intent.kind, IntentKind::Operation))
    {
        let Some(plan) = state.plans.get(&operation.plan) else {
            continue;
        };
        let mut now = plan.state;
        if now == PlanState::Draft && state.leaves.prepare {
            found.push(Step {
                intent: operation.id,
                plan: plan.id,
                from: now,
                to: PlanState::Preparing,
            });
            now = PlanState::Preparing;
        }
        if now == PlanState::Preparing && state.leaves.launch {
            found.push(Step {
                intent: operation.id,
                plan: plan.id,
                from: now,
                to: PlanState::Released,
            });
        }
    }
    found
}

/// The command state as the morning plans it: each operation's plan moved
/// by the approvals of [`steps`].
pub(crate) fn lead(state: &mut CommandState) {
    for step in steps(state) {
        if let Some(plan) = state.plans.get_mut(&step.plan) {
            plan.state = step.to;
        }
    }
}

/// Hands in the approvals of [`steps`] and, for an operation whose plan is a
/// draft with leave to prepare withheld, the reason and the notice that it
/// waits for him, as any draft does.
pub(crate) fn hand_in(view: &SideView<'_>, state: &CommandState, out: &mut Out) {
    let today = view.day() + 1;
    for step in steps(state) {
        let (Some(intent), Some(plan)) =
            (state.intents.get(&step.intent), state.plans.get(&step.plan))
        else {
            continue;
        };
        let reason = if step.to == PlanState::Preparing {
            serving(intent, plan)
                .evidence(format!("{} is a draft", plan.id), today)
                .evidence("leave to prepare is given", today)
                .worked(format!(
                    "{} is a draft and leave to prepare is given: the staff makes it ready (preparing).",
                    plan_for(view, intent, plan)
                ))
                .would_change("leave to prepare withheld")
                .done()
        } else {
            serving(intent, plan)
                .evidence(format!("{} is preparing", plan.id), today)
                .evidence("leave to launch is given", today)
                .worked(format!(
                    "{} is ready and leave to launch is given: the staff releases it, and every order under it that is ready and waits for nothing begins.",
                    plan_for(view, intent, plan)
                ))
                .would_change("leave to launch withheld")
                .done()
        };
        out.command(CommandKind::Approve { plan: plan.id }, reason);
    }
    if state.leaves.prepare {
        return;
    }
    for operation in state
        .intents_in_force()
        .filter(|intent| matches!(intent.kind, IntentKind::Operation))
    {
        let Some(plan) = state.plans.get(&operation.plan) else {
            continue;
        };
        if plan.state != PlanState::Draft {
            continue;
        }
        let index = out.no_order(
            serving(operation, plan)
                .evidence(format!("{} is a draft", plan.id), today)
                .binding("leave to prepare is withheld")
                .worked(format!(
                    "{} is a draft and the commander has not given leave to prepare, so it waits for him.",
                    plan_for(view, operation, plan)
                ))
                .would_change("leave to prepare given, or the commander approving the plan")
                .done(),
        );
        out.notice(
            NoticeKind::WaitsForLeave(Leave::Prepare),
            plan.id,
            None,
            NoticeBasis::NoOrder(index),
        );
    }
}

/// The operation `intent` stands under and its plan, where it stands under
/// one.
pub(crate) fn of(state: &CommandState, intent: IntentId) -> Option<(&Intent, &Plan)> {
    let operation = state.operation_of(intent)?;
    let plan = state.plans.get(&operation.plan)?;
    Some((operation, plan))
}

/// What the operation's plan says of the order `intent` under it, in words
/// for the order's reason, where the operation's plan is not released (rules
/// 18 and 19): that the order waits for the operation's plan, or that the
/// plan is cancelled. `None` where the order stands under no operation or
/// the operation's plan is released.
pub(crate) fn words(state: &CommandState, intent: IntentId) -> Option<String> {
    let (operation, plan) = of(state, intent)?;
    let id = plan.id;
    match plan.state {
        PlanState::Released => None,
        PlanState::Draft => Some(format!(
            "the plan of the operation {} is a draft, so nothing is made ready under it: the order waits for {id}",
            operation.id
        )),
        PlanState::Preparing => Some(format!(
            "the plan of the operation {} is preparing, so every order under it is made ready and none is released: the order waits for the go, {id} released",
            operation.id
        )),
        ended => Some(format!(
            "{id}, the plan of the operation {}, is {}, so the staff makes nothing more ready and releases nothing more under it",
            operation.id,
            ended.name()
        )),
    }
}

/// Whether the operation's plan under which `intent` stands has ended: it was
/// cancelled, and the staff makes nothing more ready and releases nothing
/// more under it (rule 19).
pub(crate) fn stopped(state: &CommandState, intent: IntentId) -> bool {
    of(state, intent).is_some_and(|(_, plan)| plan.state.ended())
}

/// Whether the notice that the operation's plan waits for leave to launch
/// has been handed in: it is handed in once in the game's life (ruling 12).
pub(crate) fn go_noticed(view: &SideView<'_>, plan: PlanId) -> bool {
    notice_given(
        &view.events(),
        NoticeKind::WaitsForLeave(Leave::Launch),
        plan,
    )
}

impl crate::air::Day<'_, '_> {
    /// An order under an operation is ready and waits for the operation's go
    /// (ruling 12): its reason, and the one notice of the operation's plan, in
    /// the game's life, unless the plan is cancelled (rule 19). No notice of
    /// the order's own.
    pub(crate) fn waits_for_go(
        &mut self,
        in_scope: bool,
        reason: sim_core::command::Reason,
        order: IntentId,
    ) {
        let Some((_, plan)) = of(&self.state, order) else {
            self.target(in_scope).no_orders.push(reason);
            return;
        };
        let (plan_id, ended) = (plan.id, plan.state.ended());
        if ended || self.noticed(NoticeKind::WaitsForLeave(Leave::Launch), plan_id) {
            self.target(in_scope).no_orders.push(reason);
        } else {
            self.waits(
                in_scope,
                reason,
                NoticeKind::WaitsForLeave(Leave::Launch),
                plan_id,
            );
        }
    }
}
