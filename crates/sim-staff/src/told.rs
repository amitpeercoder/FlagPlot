//! A plan told to wait (decision 0159, rule C, items 9 to 11): the limits
//! "not before" a day, "wait for" a task force or a land unit, and "after"
//! another "take a place" or "control an island", read up the tree from a
//! "take a place" ([`sim_core::command::CommandState::waits_read_up`]).
//!
//! - **Unmet** (item 9): "not before" on a morning before its day; "wait
//!   for" until the side may use the force or unit and it lies at the source
//!   the take's forces limit names, a force stopped there or a unit with men
//!   ashore in its hex; "after" until, on a morning, the named intent's place
//!   is the side's (for an island, every place of it), read from the side's
//!   own view.
//! - **Not released** (item 10): while any is unmet the staff readies the
//!   landing as it does without them and does not release the plan; it does
//!   not ask leave to launch, and the morning's reason names what is waited
//!   for, with the day where there is one. The gate sits beside the need to
//!   know of decision 0147 ([`Day::need_to_know`]) and is read after it, in
//!   [`Day::launch_place`](crate::take): all must hold before a release.
//! - **Never** (item 11): a limit that can never be met as it stands (an
//!   "after" naming an intent that is withdrawn, a "wait for" naming a force
//!   or unit the side no longer has) is said once, with the notice that the
//!   intent cannot be met; the reason names the limit and the plan stays
//!   preparing.
//!
//! A "keep supplied" the commander made reads the same limits (decision 0248,
//! step 1, rules 1 to 6) through the same function: the supply doctrine holds
//! its release and the plan order lists them. A supply the staff formed reads
//! none, its own or one above it.
//!
//! The doctrine reads the side's own view and its planned command state and
//! nothing else.

use sim_core::command::{
    Awaited, CommandState, Intent, IntentKind, LimitKind, Maker, NoticeKind, Plan, PlanId,
    PlanState, WaitedFor,
};
use sim_core::fixed::Fixed;
use sim_core::hex::Hex;
use sim_core::ids::{EntityRef, IntentId};
use sim_core::view::SideView;

use crate::air::Day;
use crate::available;
use crate::fleet::force_stopped_at;
use crate::reasons::{base_words, serving, ReasonBuilder};

/// One limit that tells a take to wait, as the morning reads it: what it
/// waits for, whether it is met, whether it can never be met as it stands,
/// the day it is expected to be met where there is one, and, where it is
/// unmet, its words for the reason.
pub(crate) struct Told {
    pub(crate) thing: WaitedFor,
    pub(crate) met: bool,
    pub(crate) never: bool,
    pub(crate) expected_day: Option<u32>,
    pub(crate) words: Option<String>,
    /// The kind of limit it is and the order it is set on, for the reason's
    /// list of the limits it speaks of (decision 0222, rule 5).
    pub(crate) limit: (LimitKind, IntentId),
}

/// Whether the place at `place` is the side's: it has a base of its own
/// there and the enemy holds none there. Read from the side's own view.
pub(crate) fn place_is_ours(view: &SideView<'_>, place: Hex) -> bool {
    let side = view.side();
    view.bases().any(|b| b.hex == place)
        && !view.enemy_bases().any(|b| b.hex == place && b.side != side)
}

/// Whether a notice of `kind` was handed in for `plan` on an earlier morning,
/// read from the side's own events: what makes a notice handed in once, for
/// the take's doctrine and the supply's alike (decision 0248, rule 4).
pub(crate) fn notice_given(
    events: &[sim_core::side_events::SideEvent],
    kind: NoticeKind,
    plan: PlanId,
) -> bool {
    use sim_core::events::EventKind;
    use sim_core::side_events::SideEventKind;
    events.iter().any(|event| {
        matches!(
            &event.kind,
            SideEventKind::Whole(EventKind::StaffNotice { kind: k, plan: p, .. })
                if *k == kind && *p == plan
        )
    })
}

/// Item 9: each limit "not before", "wait for" and "after" read up the tree
/// of the order `end`, in that order, as this morning (`today`) finds it, from
/// the side's own view and its planned command state. Of a "take a place"
/// (the commander's, or the staff's under an island) and of a "keep supplied"
/// the commander made (decision 0248, rule 1); empty for any other intent, for
/// a supply whose maker is the staff, and where no such limit is set. Read by
/// the take's doctrine, the supply's and the plan order (decision 0159, 15).
pub(crate) fn told_limits(
    view: &SideView<'_>,
    state: &CommandState,
    today: u32,
    end: &Intent,
) -> Vec<Told> {
    let limits = state.waits_read_up(end.id);
    let mut found: Vec<Told> = Vec::new();
    if limits.is_empty() {
        return found;
    }
    let applies = match end.kind {
        IntentKind::TakePlace { .. } => true,
        // Decision 0248, rules 1 and 17: a supply and a hold the commander
        // made.
        IntentKind::KeepSupplied { .. } | IntentKind::Hold { .. } => end.maker == Maker::Commander,
        _ => false,
    };
    if !applies {
        return found;
    }
    let set_on = |on: sim_core::ids::IntentId| {
        if on == end.id {
            String::new()
        } else {
            format!(", set on {on}")
        }
    };

    if let Some((day, on)) = limits.not_before {
        let met = today >= day;
        found.push(Told {
                thing: WaitedFor::Day(day),
                met,
                never: false,
                expected_day: (!met).then_some(day),
                words: (!met).then(|| {
                    format!(
                        "the commander's limit not before day {day}{}: it is not to go before day {day}",
                        set_on(on)
                    )
                }),
                limit: (LimitKind::NotBefore, on),
            });
    }

    let source = state
        .forces_as_bound(end)
        .and_then(|f| f.source)
        .and_then(|s| view.bases().find(|b| b.id == s).map(|b| (s, b.hex)));
    let never = |thing: WaitedFor, words: String, limit: (LimitKind, IntentId)| Told {
        thing,
        met: false,
        never: true,
        expected_day: None,
        words: Some(words),
        limit,
    };
    let waiting = |thing: WaitedFor,
                   words: Option<String>,
                   from: Option<u32>,
                   at: bool,
                   limit: (LimitKind, IntentId)| {
        let met = words.is_none();
        Told {
            thing,
            met,
            never: false,
            expected_day: if met || !at { None } else { from },
            words,
            limit,
        }
    };
    for (awaited, on) in &limits.wait_for {
        let limit = (LimitKind::WaitFor, *on);
        let limit_words = format!("the commander's limit wait for {awaited}{}", set_on(*on));
        let thing = WaitedFor::Force(*awaited);
        match *awaited {
            Awaited::TaskForce(id) => {
                // A force held apart until its day (decision 0195, 13) is
                // awaited, not gone: it is not yet on the map.
                if let Some(day) = available::entering_on(view, EntityRef::TaskForce(id)) {
                    found.push(waiting(
                        thing,
                        Some(format!(
                            "{limit_words}: {}",
                            available::enters_words(awaited, day)
                        )),
                        Some(day),
                        false,
                        limit,
                    ));
                    continue;
                }
                let Some(force) = view
                    .task_forces()
                    .find(|f| f.id == id && !f.ships.is_empty())
                else {
                    found.push(never(
                        thing,
                        format!("{limit_words}: the side no longer has {awaited}"),
                        limit,
                    ));
                    continue;
                };
                let from = available::force_waiting(view, id);
                let at = source.is_some_and(|(_, hex)| force_stopped_at(force, hex));
                let words = awaited_words(&limit_words, *awaited, from, at, source);
                found.push(waiting(thing, words, from, at, limit));
            }
            Awaited::LandUnit(id) => {
                if let Some(day) = available::entering_on(view, EntityRef::LandUnit(id)) {
                    found.push(waiting(
                        thing,
                        Some(format!(
                            "{limit_words}: {}",
                            available::enters_words(awaited, day)
                        )),
                        Some(day),
                        false,
                        limit,
                    ));
                    continue;
                }
                let Some(unit) = view.land_units().find(|u| u.id == id) else {
                    found.push(never(
                        thing,
                        format!("{limit_words}: the side no longer has {awaited}"),
                        limit,
                    ));
                    continue;
                };
                let aboard = view
                    .ships()
                    .any(|s| s.troops.as_ref().is_some_and(|t| t.unit == id && t.men > 0));
                if unit.men_ashore == 0 && !aboard {
                    found.push(never(
                        thing,
                        format!("{limit_words}: the side no longer has a man of {awaited}"),
                        limit,
                    ));
                    continue;
                }
                let from = available::not_before(view, EntityRef::LandUnit(id));
                let at =
                    source.is_some_and(|(_, hex)| unit.men_ashore > 0 && unit.hex == Some(hex));
                let words = awaited_words(&limit_words, *awaited, from, at, source);
                found.push(waiting(thing, words, from, at, limit));
            }
        }
    }

    for (other, on) in &limits.after {
        let limit = (LimitKind::After, *on);
        let limit_words = format!("the commander's limit after {other}{}", set_on(*on));
        let thing = WaitedFor::Intent(*other);
        let named = state.intents.get(other).cloned();
        let places: Vec<Hex> = match named.as_ref().map(|i| i.kind) {
            Some(IntentKind::TakePlace { hex, .. }) => vec![hex],
            Some(IntentKind::ControlIsland { island, .. }) => view
                .island(island)
                .map(|found| found.places.iter().map(|p| p.hex).collect())
                .unwrap_or_default(),
            _ => Vec::new(),
        };
        // Decision 0248, rule 17: the end of each kind, read from the side's
        // own view. A hold's is its base the side's; a supply's is its base
        // the side's with the morning's days of supply at or above its floor
        // (ruling 10: no figure, where the hex has no planned use, is met).
        let (met, not_yet) = match named.as_ref().map(|i| i.kind) {
            Some(IntentKind::Hold { base }) => {
                let ours = view.bases().any(|b| b.id == base);
                (
                    ours,
                    format!(
                        "the base {} of {other} is not yet the side's",
                        base_words(view, base)
                    ),
                )
            }
            Some(IntentKind::KeepSupplied {
                base, floor_days, ..
            }) => match view.bases().find(|b| b.id == base) {
                None => (
                    false,
                    format!(
                        "the base {} of {other} is not yet the side's",
                        base_words(view, base)
                    ),
                ),
                Some(found) => {
                    let days = view.days_of_supply(found.hex).and_then(|d| d.days);
                    let floor = Fixed::from_int(i64::from(floor_days));
                    (
                        days.is_none_or(|days| days >= floor),
                        format!(
                            "the supply of {other} at {} has {} days of supply against its floor of {floor_days}",
                            base_words(view, base),
                            days.map_or_else(|| "no figure for".to_string(), |d| d.to_string())
                        ),
                    )
                }
            },
            _ => {
                let met = !places.is_empty() && places.iter().all(|hex| place_is_ours(view, *hex));
                let words: Vec<String> = places
                    .iter()
                    .filter(|hex| !place_is_ours(view, **hex))
                    .map(ToString::to_string)
                    .collect();
                (
                    met,
                    format!(
                        "the place of {other} at {} is not yet the side's",
                        words.join(" and ")
                    ),
                )
            }
        };
        if met {
            found.push(waiting(thing, None, None, false, limit));
            continue;
        }
        match named {
            // Decision 0248, rule 4: an "after" whose intent is in force
            // with its plan failed or cancelled and its place not the
            // side's is never, as one whose intent is withdrawn is.
            Some(found_intent)
                if found_intent.in_force()
                    && state.plans.get(&found_intent.plan).is_some_and(|plan| {
                        matches!(plan.state, PlanState::Failed | PlanState::Cancelled)
                    }) =>
            {
                let ended = state
                    .plans
                    .get(&found_intent.plan)
                    .map_or("ended", |plan| plan.state.name());
                // A hold's and a supply's end is not always a place not the
                // side's (a supply's base may be the side's and below its
                // floor), so their words say the end and not the place (the
                // architect's reading of pull request 874).
                let words = match found_intent.kind {
                    IntentKind::Hold { .. } | IntentKind::KeepSupplied { .. } => format!(
                        "{limit_words}: the plan of {other} is {ended} and its end is not met ({not_yet}), so it will not be met for it as it stands"
                    ),
                    _ => format!(
                        "{limit_words}: the plan of {other} is {ended} and its place is not the side's, so its place will not be taken for it as it stands"
                    ),
                };
                found.push(never(thing, words, limit));
            }
            Some(found_intent) if found_intent.in_force() => {
                found.push(waiting(
                    thing,
                    Some(format!("{limit_words}: {not_yet}")),
                    None,
                    false,
                    limit,
                ));
            }
            _ => found.push(never(
                thing,
                format!(
                    "{limit_words}: {other} is withdrawn, so its place will not be taken for it"
                ),
                limit,
            )),
        }
    }
    found
}

impl Day<'_, '_> {
    /// [`told_limits`] on this morning's planned state.
    pub(crate) fn told_limits(&self, end: &Intent) -> Vec<Told> {
        told_limits(self.view, &self.state, self.today, end)
    }

    /// Items 9 to 11, for a "take a place" whose landing is ready and whose
    /// plan is preparing: `true` where a limit that tells it to wait is unmet
    /// and the reason (or the notice) is handed in, so that the plan is not
    /// released this morning; `false` where none is set or every one is met.
    pub(crate) fn told_to_wait(&mut self, end: &Intent, plan: &Plan, ready_words: &str) -> bool {
        let IntentKind::TakePlace { hex: place, .. } = end.kind else {
            return false;
        };
        let in_scope = self.in_scope(end.id);
        let today = self.today;
        // What is waited for, and what can never come, each in words.
        let mut unmet: Vec<String> = Vec::new();
        let mut never: Vec<String> = Vec::new();
        // The limits whose words the reason carries (decision 0222, rule 5).
        let mut limits: Vec<(LimitKind, IntentId)> = Vec::new();
        for told in self.told_limits(end) {
            match (told.never, told.words) {
                (true, Some(words)) => never.push(words),
                (false, Some(words)) => unmet.push(words),
                (_, None) => continue,
            }
            limits.push(told.limit);
        }

        if unmet.is_empty() && never.is_empty() {
            return false;
        }
        let mut reason = serving(end, plan).evidence(ready_words.to_string(), today);
        for words in never.iter().chain(unmet.iter()) {
            reason = reason.binding(words.clone());
        }
        for (kind, on) in limits {
            reason = reason.speaks_of_on(kind, on);
        }
        if never.is_empty() {
            let reason = reason
                .worked(format!(
                    "The landing at {place} is ready ({ready_words}), but the commander has told the staff to wait: {}. It does not ask leave to launch and does not release {} until then.",
                    unmet.join("; "),
                    plan.id
                ))
                .would_change("the limit met, or the commander clearing it")
                .done();
            self.target(in_scope).no_orders.push(reason);
            return true;
        }
        let noticed = self.noticed(NoticeKind::CannotMeet, plan.id);
        let also = if unmet.is_empty() {
            String::new()
        } else {
            format!(" It also waits for this: {}.", unmet.join("; "))
        };
        let reason = reason
            .worked(format!(
                "The landing at {place} is ready ({ready_words}), but a limit the commander set can never be met as it stands: {}.{also} The staff does not ask leave to launch and does not release {}{}.",
                never.join("; "),
                plan.id,
                if noticed {
                    ""
                } else {
                    ", and hands in the notice that it cannot meet the intent"
                }
            ))
            .would_change("the commander clearing or changing the limit")
            .done();
        if noticed {
            self.target(in_scope).no_orders.push(reason);
        } else {
            self.notice(in_scope, reason, NoticeKind::CannotMeet, plan);
        }
        true
    }
}

/// What a morning found the limits of an order that tell it to wait to say,
/// for a reason: what is waited for, what can never be met as it stands, and
/// the limits the reason speaks of (decision 0222, rule 5).
#[derive(Default)]
pub(crate) struct Waiting {
    pub(crate) unmet: Vec<String>,
    pub(crate) never: Vec<String>,
    limits: Vec<(LimitKind, IntentId)>,
}

impl Waiting {
    pub(crate) fn of(told: Vec<Told>) -> Self {
        let mut found = Self::default();
        for told in told {
            match (told.never, told.words) {
                (true, Some(words)) => found.never.push(words),
                (false, Some(words)) => found.unmet.push(words),
                (_, None) => continue,
            }
            found.limits.push(told.limit);
        }
        found
    }

    /// Whether any limit is unmet or can never be met: the plan is not
    /// released this morning.
    pub(crate) fn holds(&self) -> bool {
        !self.unmet.is_empty() || !self.never.is_empty()
    }

    /// Whether a limit can never be met as it stands.
    pub(crate) fn never_met(&self) -> bool {
        !self.never.is_empty()
    }

    /// The words that say what the plan waits for, for the reason's working;
    /// empty where nothing holds it. `noticed` says whether the notice that
    /// it cannot meet the intent was handed in on an earlier morning.
    pub(crate) fn sentence(&self, plan: PlanId, noticed: bool) -> String {
        if self.never.is_empty() {
            if self.unmet.is_empty() {
                return String::new();
            }
            return format!(
                "The commander has told the staff to wait: {}. It does not release {plan} until then.",
                self.unmet.join("; ")
            );
        }
        let also = if self.unmet.is_empty() {
            String::new()
        } else {
            format!(" It also waits for this: {}.", self.unmet.join("; "))
        };
        format!(
            "A limit the commander set can never be met as it stands: {}.{also} The staff does not release {plan}{}.",
            self.never.join("; "),
            if noticed {
                ""
            } else {
                ", and hands in the notice that it cannot meet the intent"
            }
        )
    }

    /// The words as bindings of the reason, each limit as one it speaks of.
    pub(crate) fn bind(&self, mut reason: ReasonBuilder) -> ReasonBuilder {
        for words in self.never.iter().chain(self.unmet.iter()) {
            reason = reason.binding(words.clone());
        }
        for (kind, on) in &self.limits {
            reason = reason.speaks_of_on(*kind, *on);
        }
        reason
    }
}

/// What a "wait for" still waits for, in words, or `None` where it is met:
/// the day the side may use the force or unit, and whether it lies at the
/// source.
fn awaited_words(
    limit_words: &str,
    awaited: Awaited,
    from: Option<u32>,
    at: bool,
    source: Option<(sim_core::ids::BaseId, Hex)>,
) -> Option<String> {
    let mut parts: Vec<String> = Vec::new();
    if let Some(day) = from {
        parts.push(available::named_with_day(awaited, day));
    }
    if !at {
        let lies = match awaited {
            Awaited::TaskForce(_) => "is not stopped at",
            Awaited::LandUnit(_) => "has no men ashore at",
        };
        match source {
            Some((base, hex)) => {
                parts.push(format!("{awaited} {lies} the source, {base} at {hex}"))
            }
            None => parts.push(format!(
                "the order's forces limit names no source of the side for {awaited} to lie at"
            )),
        }
    }
    if parts.is_empty() {
        None
    } else {
        Some(format!("{limit_words}: {}", parts.join(", and ")))
    }
}
