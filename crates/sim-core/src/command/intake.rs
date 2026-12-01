//! Taking commands in (decision 0107, items 1, 2 and 4): the commander's at
//! the first step of a day, the staff's after the staff is asked. Each is
//! checked against the side's command state and its own units, and accepted
//! or refused with a reason, every change an event with its causes.
//!
//! The order of the staff's step of a day (decision 0107, step 4): the staff
//! is asked (`ask_staffs`; a hand-in given back by a replay comes first and
//! the notices' bases of the one asked are shifted behind it); the figure of
//! each set interrupt's base is read on that view
//! (`read_interrupt_figures`); the staff's commands are taken in each with its
//! reason, then each of its notices is recorded citing the reason it rests on
//! (`intake_staff_commands`); the interrupts are tested, side by side
//! (`test_interrupts`, in `interrupt.rs`); and only then are the day's orders
//! taken in (`intake_orders`).

use std::borrow::Cow;
use std::collections::BTreeMap;

use crate::belief::Contact;
use crate::command::{
    is_operation_name, report_pulse, Addressee, Amendment, AmendmentChange, Awaited, Baseline,
    Command, CommandKind, CommandRefusal, CommandState, Commitment, FollowNotice, Followed,
    ForcesLimit, Hold, HoldMaker, HoldTarget, Intent, IntentKind, IntentLimits, InterruptCondition,
    InterruptRef, InterruptSetting, InterruptStatus, Knowledge, Leave, Limit, Maker, NoticeBasis,
    NoticeKind, Plan, PlanId, PlanOutcome, PlanState, Pursuit, PursuitBy, Reason, Run,
    SetInterrupt, StaffDecisions, StaffNotice, Staffs, StandingSubject,
};
use crate::events::{Cause, EventKind};
use crate::fixed::Fixed;
use crate::ids::{
    AirGroupId, BaseId, EntityRef, EventId, IntentId, LandUnitId, ShipId, SubmarineId,
};
use crate::orders::{AirGroupOrder, BaseOrder, Issuer, OrderKind, OrderRequest, RejectReason};
use crate::pictures::CommandRef;
use crate::refdata::ShipKind;
use crate::state::{AirGroupLocation, ShipLocation, Side};
use crate::time::Pulse;
use crate::world::{DayInHand, World};

impl World {
    /// Step 1 of the day: takes in the commander's commands handed in for
    /// the day, side by side in a fixed order and each side's in the order
    /// handed in.
    pub(crate) fn intake_commands(&mut self, day: u32) {
        let pending = std::mem::take(&mut self.pending_commands);
        for (side, commands) in pending {
            for kind in commands {
                self.take_in_command(
                    day,
                    side,
                    Command {
                        kind,
                        issuer: Issuer::Player,
                    },
                );
            }
        }
    }

    /// Takes in one command: checks it, applies it if it is sound, and
    /// records `CommandTaken` or `CommandRefused` and the follow-ups. A
    /// refused command changes nothing. `CommandTaken` and `CommandRefused`
    /// have no causes: they are the root record. Each follow-up cites the
    /// `CommandTaken` and is recorded after it.
    pub(crate) fn take_in_command(&mut self, day: u32, side: Side, command: Command) -> EventId {
        let Command { kind, issuer } = command;
        match self.check_command(day, side, issuer, &kind) {
            Err(reason) => self.events.record(
                day,
                None,
                EventKind::CommandRefused {
                    side,
                    issuer,
                    command: kind,
                    reason,
                },
                Vec::new(),
                None,
            ),
            Ok(()) => {
                let follow_ups = self.apply_command(day, side, &kind);
                let answered = match &kind {
                    CommandKind::AnswerPursuit {
                        force, allow: true, ..
                    } => Some(*force),
                    _ => None,
                };
                let taken = self.events.record(
                    day,
                    None,
                    EventKind::CommandTaken {
                        side,
                        issuer,
                        command: kind,
                    },
                    Vec::new(),
                    None,
                );
                // An answer to a pursuit names its own event: set it now it
                // is recorded (decision 0214, rule 8).
                if let Some(force) = answered {
                    if let Some(pursuit) = self
                        .command
                        .get_mut(&side)
                        .and_then(|state| state.pursuits.get_mut(&force))
                    {
                        pursuit.by = PursuitBy::Answer(taken);
                    }
                }
                for follow_up in follow_ups {
                    self.events
                        .record(day, None, follow_up, vec![Cause::Event(taken)], None);
                }
                taken
            }
        }
    }

    /// The contact of that number in the commander's picture of `side`: the
    /// area command's where the side has command levels on, else the side's
    /// own belief (decision 0220, 12). `None` for 0 and for a number not
    /// held.
    pub(crate) fn commander_contact(&self, side: Side, number: u32) -> Option<&Contact> {
        if number == 0 {
            return None;
        }
        self.picture(side, CommandRef::Area)
            .contacts()
            .find(|contact| contact.id.raw() == number)
    }

    /// What an order to destroy a force keeps when it is given, read from the
    /// commander's picture (decision 0220, 5 and R2): the contact, its hex,
    /// the day and pulse of its last report from its age at the pulse next to
    /// be played, and whether it was taken for a carrier.
    fn kept_at_giving(&self, side: Side, number: u32, day: u32) -> Option<Followed> {
        let contact = self.commander_contact(side, number)?;
        let (next_day, next_pulse) = match self.day_in_hand {
            Some(DayInHand {
                day,
                next_pulse: Some(pulse),
                ..
            }) => (day, pulse),
            _ => (day, Pulse::Night),
        };
        let (report_day, report_pulse) = report_pulse(next_day, next_pulse, contact.age_pulses);
        Some(Followed {
            contact: number,
            hex: contact.estimated_hex,
            day: report_day,
            pulse: report_pulse,
            ship_count: contact.estimated_ship_count,
            kind: contact.estimated_kind,
            carrier: contact.estimated_kind == ShipKind::Carrier,
            lost: false,
        })
    }

    /// The side's own ship `ship`: on the map, or held apart for the side
    /// until its day (decision 0195, 14), read from its entry. Never the
    /// enemy's, held or not.
    fn own_ship(&self, side: Side, ship: ShipId) -> Option<&crate::state::Ship> {
        let found = match self.truth.ships.get(&ship) {
            Some(found) => Some(found),
            None => self
                .held_entry(side, EntityRef::Ship(ship))?
                .ships
                .get(&ship),
        };
        found.filter(|found| found.side == side)
    }

    /// The side's own task force `force`, on the map or held apart for it.
    pub(crate) fn own_force(
        &self,
        side: Side,
        force: crate::ids::TaskForceId,
    ) -> Option<&crate::state::TaskForce> {
        let found = match self.truth.task_forces.get(&force) {
            Some(found) => Some(found),
            None => self
                .held_entry(side, EntityRef::TaskForce(force))?
                .task_force
                .as_ref(),
        };
        found.filter(|found| found.side == side)
    }

    /// The side's own air group `group`, on the map or held apart for it.
    fn own_group(&self, side: Side, group: AirGroupId) -> Option<&crate::state::AirGroup> {
        let found = match self.truth.air_groups.get(&group) {
            Some(found) => Some(found),
            None => self
                .held_entry(side, EntityRef::AirGroup(group))?
                .air_groups
                .get(&group),
        };
        found.filter(|found| found.side == side)
    }

    /// The side's own land unit `unit`, on the map or held apart for it.
    fn own_land_unit_struct(
        &self,
        side: Side,
        unit: LandUnitId,
    ) -> Option<&crate::state::LandUnit> {
        let found = match self.truth.land_units.get(&unit) {
            Some(found) => Some(found),
            None => self
                .held_entry(side, EntityRef::LandUnit(unit))?
                .land_units
                .get(&unit),
        };
        found.filter(|found| found.side == side)
    }

    /// The entry that holds `unit` apart for `side` (decision 0195): the
    /// side's own only, so that a command names no enemy's held unit.
    fn held_entry(&self, side: Side, unit: EntityRef) -> Option<&crate::entering::Entering> {
        self.truth.entry_of(unit).filter(|entry| entry.side == side)
    }

    /// Whether `ship` is one of `side`'s own and not sunk (on the map, or
    /// held apart for the side, decision 0195, 14).
    fn own_ship_afloat(&self, side: Side, ship: ShipId) -> bool {
        self.own_ship(side, ship)
            .is_some_and(|ship| ship.location != ShipLocation::Sunk)
    }

    /// Whether `base` is one of `side`'s own.
    fn own_base(&self, side: Side, base: BaseId) -> bool {
        self.truth
            .bases
            .get(&base)
            .is_some_and(|base| base.side == side)
    }

    fn own_land_unit(&self, side: Side, unit: LandUnitId) -> bool {
        self.own_land_unit_struct(side, unit).is_some()
    }

    /// Whether `boat` is one of `side`'s own submarines and not sunk
    /// (decision 0218, 34). Never the enemy's: one reason for a boat that
    /// does not exist and an enemy's.
    fn own_submarine(&self, side: Side, boat: SubmarineId) -> bool {
        self.truth.submarines.get(&boat).is_some_and(|found| {
            found.side == side && found.condition != crate::state::SubmarineCondition::Sunk
        })
    }

    /// Whether intent `intent` may use submarine `boat` (decision 0218, 12
    /// and 34): a "patrol" in force may use a boat of the side when every
    /// forces limit on its chain that names at least one boat names her;
    /// where no limit on the chain names a boat, every boat of the side. A
    /// limit naming only ships or air groups does not bind the boats. No
    /// other kind of intent may use a boat.
    pub(crate) fn may_use_submarine(
        &self,
        side: Side,
        intent: IntentId,
        boat: SubmarineId,
    ) -> bool {
        let state = &self.command[&side];
        let Some(found) = state.intents.get(&intent) else {
            return false;
        };
        if !found.in_force() || !matches!(found.kind, IntentKind::Patrol { .. }) {
            return false;
        }
        if !self.own_submarine(side, boat) {
            return false;
        }
        match state.submarines_on_chain(intent) {
            Some(allowed) => allowed.contains(&boat),
            None => true,
        }
    }

    /// Whether `ship` is in the pool of `forces`: listed in it, or in a task
    /// force it lists (afloat in it, or away from it at the yard).
    pub(crate) fn in_pool(&self, forces: &ForcesLimit, ship: ShipId) -> bool {
        if forces.ships.contains(&ship) {
            return true;
        }
        // A ship held apart is read from its entry (decision 0195, 14).
        let found = self.truth.ships.get(&ship).or_else(|| {
            self.truth
                .entry_of(EntityRef::Ship(ship))
                .and_then(|entry| entry.ships.get(&ship))
        });
        found.is_some_and(|ship| {
            matches!(
                ship.location,
                ShipLocation::TaskForce(force) | ShipLocation::Yard(force)
                    if forces.task_forces.contains(&force)
            )
        })
    }

    /// Whether `group` is one of `side`'s air groups that `intent` may use
    /// (decisions 0115, 2, and 0117, 7 and 8): named in every forces limit on
    /// its chain (the narrowest binds, the architect's ruling after the
    /// build); or, with no forces limit on it or above it, based at the base
    /// it is addressed to. An intent addressed to the area may use no group
    /// without a forces limit. An intent addressed to a task force (decisions
    /// 0124, 6, and 0125, 1) may use the groups aboard the force's ships and
    /// nothing else: a group aboard, where every forces limit on its chain
    /// names the group or holds the force.
    pub(crate) fn may_use_group(&self, side: Side, intent: IntentId, group: AirGroupId) -> bool {
        let state = &self.command[&side];
        let Some(found) = state.intents.get(&intent) else {
            return false;
        };
        let own = self.own_group(side, group);
        let Some(own) = own else {
            return false;
        };
        if let Addressee::TaskForce(force) = found.addressee {
            let aboard = match own.location {
                AirGroupLocation::Ship(ship) => self
                    .own_force(side, force)
                    .is_some_and(|found| found.ships.contains(&ship)),
                _ => false,
            };
            // A limit that binds no ship and no task force leaves the force
            // to the staff, and the groups aboard it go with it (decision
            // 0222, rule 2), outside a take and an island.
            let by_kind = !state.reads_as_bound(intent);
            return aboard
                && state.forces_on_chain(intent).iter().all(|forces| {
                    forces.air_groups.contains(&group)
                        || self.force_in_forces_limit(side, forces, force)
                        || (by_kind && !forces.binds_ships())
                });
        }
        match state.groups_on_chain(intent) {
            Some(allowed) => allowed.contains(&group),
            None => match found.addressee {
                Addressee::Area => false,
                Addressee::Base(base) => own.location == AirGroupLocation::Base(base),
                Addressee::AirGroup(addressed) => addressed == group,
                Addressee::TaskForce(_) => false,
            },
        }
    }

    /// Whether intent `intent` may use land unit `unit` (decision 0141): a
    /// unit of the side named in every forces limit on the intent's chain;
    /// with none on the chain, a working unit of the side with men ashore in
    /// the hex of the base a "build up a base" task is addressed to (item 8).
    /// With no forces limit, no other kind may use a land unit.
    pub(crate) fn may_use_land_unit(&self, side: Side, intent: IntentId, unit: LandUnitId) -> bool {
        let state = &self.command[&side];
        let Some(found) = state.intents.get(&intent) else {
            return false;
        };
        let Some(own) = self.own_land_unit_struct(side, unit) else {
            return false;
        };
        // A hold may use the fighting units with men ashore in its base's
        // hex where no forces limit on its chain names a land unit (decision
        // 0144, 4).
        if let IntentKind::Hold { base } = found.kind {
            // Outside an island a limit that names nothing binds the land
            // units too (decision 0222, rule 3).
            let by_kind = !state.reads_as_bound(intent);
            let named = state.forces_on_chain(intent).iter().any(|forces| {
                !forces.land_units.is_empty() || (by_kind && forces.binds_land_units())
            });
            if !named {
                return !own.working
                    && own.men_ashore > 0
                    && self
                        .truth
                        .bases
                        .get(&base)
                        .is_some_and(|b| Some(b.hex) == own.hex);
            }
        }
        match state.land_units_on_chain(intent) {
            Some(allowed) => allowed.contains(&unit),
            None => match found.kind {
                IntentKind::BuildUp { base, .. } => {
                    own.working
                        && own.men_ashore > 0
                        && self
                            .truth
                            .bases
                            .get(&base)
                            .is_some_and(|b| Some(b.hex) == own.hex)
                }
                _ => false,
            },
        }
    }

    /// Whether `ship` is in the pool of every forces limit in `limits`.
    fn in_every_pool(&self, limits: &[Cow<'_, ForcesLimit>], ship: ShipId) -> bool {
        limits.iter().all(|forces| self.in_pool(forces, ship))
    }

    /// Decision 0149, 2: under a "take a place", what a limit above does not
    /// name of the task forces (with the ships), the land units and the
    /// source is the staff's to choose, so the staff's own limit on the task
    /// it formed may name it. Each limit above binds only what it names of
    /// the three; the air groups are read as for any intent.
    fn forces_narrow_under_take(&self, side: Side, parent: IntentId, limit: &ForcesLimit) -> bool {
        let state = &self.command[&side];
        // The limits above as they were set, not as they bind: read as it
        // binds, the end's limit carries the staff's own earlier choice, and
        // that choice must not hold the staff to it when it chooses again on
        // a count or adds a later lift's units (the architect's ruling 5).
        let above: Vec<&ForcesLimit> = state
            .up_the_tree(parent)
            .filter_map(|found| found.limits.forces.as_ref())
            .collect();
        let names_forces =
            |forces: &ForcesLimit| !(forces.task_forces.is_empty() && forces.ships.is_empty());
        let under_operation = matches!(
            state.intents.get(&parent).map(|found| found.kind),
            Some(IntentKind::Operation)
        );
        limit.submarines.iter().all(|boat| {
            state
                .submarines_on_chain(parent)
                .is_none_or(|allowed| allowed.contains(boat))
        }) && limit.air_groups.iter().all(|group| {
            if under_operation {
                // As a root's: a group of the side, inside every limit above
                // that names groups.
                self.own_group(side, *group).is_some()
                    && state
                        .groups_on_chain(parent)
                        .is_none_or(|allowed| allowed.contains(group))
            } else {
                self.may_use_group(side, parent, *group)
            }
        }) && limit.land_units.iter().all(|unit| {
            above
                .iter()
                .filter(|forces| !forces.land_units.is_empty())
                .all(|forces| forces.land_units.contains(unit))
        }) && limit.ships.iter().all(|ship| {
            above
                .iter()
                .filter(|forces| names_forces(forces))
                .all(|forces| self.in_pool(forces, *ship))
        }) && limit.task_forces.iter().all(|force| {
            above
                .iter()
                .filter(|forces| names_forces(forces))
                .all(|forces| self.force_in_forces_limit(side, forces, *force))
        }) && limit.source.is_none_or(|source| {
            above
                .iter()
                .all(|forces| forces.source.is_none_or(|s| s == source))
        })
    }

    /// Whether a forces limit set on `intent`, which has a parent, names
    /// only what the parent may use, read up the tree (decision 0117, 7):
    /// each ship in the pool of every forces limit on the parent's chain,
    /// each task force inside every one, each group one the parent may use,
    /// and a source only where it is the source of every one. With no forces
    /// limit above, the parent may use only what its addressee commands: a
    /// base's air groups, and no ship.
    ///
    /// `intent` is the intent the limit is set on. For a side whose scenario
    /// says its staff chooses its sources of supply, a limit on a "keep
    /// supplied" whose parent is a "hold a place" is checked as under a take
    /// (decision 0228, the architect's ruling on the build): each limit above
    /// binds only what it names, and a source named above still binds.
    pub(crate) fn forces_narrow(
        &self,
        side: Side,
        intent: IntentId,
        parent: IntentId,
        limit: &ForcesLimit,
    ) -> bool {
        let state = &self.command[&side];
        if state.staff_chooses_sources {
            let supply_under_hold = matches!(
                state.intents.get(&intent).map(|found| found.kind),
                Some(IntentKind::KeepSupplied { .. })
            ) && matches!(
                state.intents.get(&parent).map(|found| found.kind),
                Some(IntentKind::Hold { .. })
            );
            if supply_under_hold {
                return self.forces_narrow_under_take(side, parent, limit);
            }
        }
        // Under an operation, an order's limit is checked as a root's is
        // where no limit above binds a kind (decision 0248, rule 16).
        if matches!(
            state.intents.get(&parent).map(|found| found.kind),
            Some(IntentKind::Operation)
        ) {
            return self.forces_narrow_under_take(side, parent, limit);
        }
        // Under "control an island" too, each limit above binds only what it
        // names, kind by kind (decision 0151, 4).
        if state.take_place_on_chain(parent).is_some() || state.island_on_chain(parent).is_some() {
            return self.forces_narrow_under_take(side, parent, limit);
        }
        // Each boat named is named in the parent's limit read up the tree,
        // or the parent has no limit naming any boat (decision 0218, 12).
        let boats_ok = limit.submarines.iter().all(|boat| {
            state
                .submarines_on_chain(parent)
                .is_none_or(|allowed| allowed.contains(boat))
        });
        let groups_ok = boats_ok
            && limit
                .air_groups
                .iter()
                .all(|group| self.may_use_group(side, parent, *group))
            && limit
                .land_units
                .iter()
                .all(|unit| self.may_use_land_unit(side, parent, *unit));
        // Each kind is checked against the limits above that bind it
        // (decision 0222, rule 2); with none binding it, the parent may use
        // of it what its addressee commands: no ship, no task force and no
        // source.
        let above = state.ship_limits_on_chain(parent);
        let sources: Vec<_> = state
            .forces_on_chain(parent)
            .into_iter()
            .filter(|forces| forces.binds_source())
            .collect();
        let ships_ok = if above.is_empty() {
            limit.ships.is_empty() && limit.task_forces.is_empty()
        } else {
            limit
                .ships
                .iter()
                .all(|ship| self.in_every_pool(&above, *ship))
                && limit.task_forces.iter().all(|force| {
                    above
                        .iter()
                        .all(|forces| self.force_in_forces_limit(side, forces, *force))
                })
        };
        let source_ok = limit.source.is_none_or(|source| {
            !sources.is_empty() && sources.iter().all(|forces| forces.source == Some(source))
        });
        groups_ok && ships_ok && source_ok
    }

    /// Checks a command against the side's command state and its own units,
    /// changing nothing. The one place the rules of intake are written.
    fn check_command(
        &self,
        day: u32,
        side: Side,
        issuer: Issuer,
        kind: &CommandKind,
    ) -> Result<(), CommandRefusal> {
        if !kind.allowed_from(issuer) {
            return Err(CommandRefusal::NotYours);
        }
        let state = &self.command[&side];
        // An approved plan of the side, with its intent's forces limit.
        let approved_plan = |plan: PlanId| -> Result<&Plan, CommandRefusal> {
            let plan = state
                .plans
                .get(&plan)
                .ok_or(CommandRefusal::NoSuchPlan(plan))?;
            if !plan.state.approved() {
                return Err(CommandRefusal::WrongPlanState(plan.state));
            }
            Ok(plan)
        };
        // The forces limit a run of the plan draws on: its intent's. A
        // "keep supplied" that owns a plan under an island's hold has none of
        // its own and reads the hold's, set by the staff, up the tree
        // (decision 0151, 8 and 9).
        let forces_of = |plan: &Plan| -> Result<Cow<'_, ForcesLimit>, CommandRefusal> {
            let owner = state.intents.get(&plan.intent);
            // Decision 0228, the architect's ruling on the build: a run of a
            // hold's plan draws on the staff's supply under it, for a side
            // whose staff chooses its sources.
            let supply_limit = state.supply_limit_under_hold(plan.intent);
            let forces = match supply_limit
                .or_else(|| owner.and_then(|intent| intent.limits.forces.as_ref()))
            {
                Some(forces) => Cow::Borrowed(forces),
                None => owner
                    .filter(|i| {
                        i.parent.is_some()
                            && matches!(i.kind, IntentKind::KeepSupplied { .. })
                            && state.island_on_chain(i.id).is_some()
                    })
                    .and_then(|i| state.nearest_forces(i.id))
                    .ok_or(CommandRefusal::NoForcesLimit)?,
            };
            if forces.source.is_none() {
                return Err(CommandRefusal::NoSource);
            }
            Ok(forces)
        };
        match kind {
            CommandKind::SetIntent {
                intent,
                kind,
                parent,
                name,
            } => {
                if intent.raw() == 0
                    || state
                        .intents
                        .get(intent)
                        .is_some_and(|existing| !existing.in_force())
                {
                    return Err(CommandRefusal::IntentNumberNotUsable(*intent));
                }
                // A staff-made intent is the staff's (decision 0117, 5).
                if state
                    .intents
                    .get(intent)
                    .is_some_and(|existing| existing.maker == Maker::Staff)
                {
                    return Err(CommandRefusal::MadeByStaff(*intent));
                }
                // Its figures may change and not its kind (the architect's
                // ruling after the build of decision 0117).
                if state
                    .intents
                    .get(intent)
                    .is_some_and(|existing| existing.kind.code() != kind.code())
                {
                    return Err(CommandRefusal::KindCannotChange(*intent));
                }
                // Decision 0232, 3: a parent for an intent in force is the
                // one it has, left out or given; a root's is none.
                let existing = state.intents.get(intent);
                let effective_parent = match existing {
                    Some(existing) => {
                        if parent.is_some_and(|given| Some(given) != existing.parent) {
                            return Err(CommandRefusal::ParentCannotChange(
                                *intent,
                                existing.parent,
                            ));
                        }
                        existing.parent
                    }
                    None => *parent,
                };
                if let Some(parent_id) = effective_parent {
                    // A commander's sub-intent (decision 0232, 3), the
                    // reasons in the order the record gives them.
                    let found = self.in_force_intent(side, parent_id)?;
                    if existing.is_none() && intent.raw() <= parent_id.raw() {
                        return Err(CommandRefusal::IntentNumberNotUsable(*intent));
                    }
                    if found.maker == Maker::Staff {
                        return Err(CommandRefusal::CannotStandUnder(parent_id));
                    }
                    let served = state.plan_owner(parent_id);
                    let plan_state = state
                        .intents
                        .get(&served)
                        .and_then(|owner| state.plans.get(&owner.plan))
                        .map_or(PlanState::Draft, |plan| plan.state);
                    if plan_state.ended() {
                        return Err(CommandRefusal::WrongPlanState(plan_state));
                    }
                    // Under an island the place is one of its named places;
                    // under an operation, whose four kinds are open to the
                    // commander (decision 0248, rule 13), no more is asked.
                    let place_of_island = match (kind, found.kind) {
                        (
                            IntentKind::TakePlace { hex, .. },
                            IntentKind::ControlIsland { island, .. },
                        ) => self
                            .map
                            .island(island)
                            .is_some_and(|named| named.places.iter().any(|p| p.hex == *hex)),
                        (_, IntentKind::Operation) => true,
                        _ => false,
                    };
                    if !kind.may_be_written_under(found.kind) || !place_of_island {
                        return Err(CommandRefusal::CannotStandUnder(parent_id));
                    }
                    // "Already planned" is the island's: two orders for one
                    // place are taken in under an operation, as two roots are.
                    if let (IntentKind::TakePlace { hex, .. }, IntentKind::ControlIsland { .. }) =
                        (kind, found.kind)
                    {
                        let planned = state.intents_in_force().find(|other| {
                            other.id != *intent
                                && matches!(other.kind, IntentKind::TakePlace { hex: h, .. } if h == *hex)
                                && (state
                                    .plans
                                    .get(&other.plan)
                                    .is_some_and(|plan| !plan.state.ended())
                                    || (other.maker == Maker::Commander
                                        && other.parent == Some(parent_id)))
                        });
                        if let Some(other) = planned {
                            return Err(CommandRefusal::AlreadyPlanned(other.id, *hex));
                        }
                    }
                    self.check_intent_kind_by(side, kind, issuer)?;
                } else {
                    // "Search waters" stands under "deny an area" only
                    // (decision 0123, 11); then the kind itself.
                    self.check_root_intent_by(side, kind, issuer)?;
                }
                // An operation carries a good name, and no other kind a name
                // (decision 0248, rule 12a).
                match (kind, name) {
                    (IntentKind::Operation, Some(given)) if is_operation_name(given) => {}
                    (IntentKind::Operation, _) | (_, Some(_)) => {
                        return Err(CommandRefusal::BadName);
                    }
                    (_, None) => {}
                }
                // An order to destroy a force names a contact the
                // commander's picture holds (decision 0220, R12); one the
                // order already follows may be set again with other figures.
                if let IntentKind::DestroyForce { contact, .. } = kind {
                    let already = state
                        .followed
                        .get(intent)
                        .is_some_and(|kept| kept.contact == *contact);
                    if !already && self.commander_contact(side, *contact).is_none() {
                        return Err(CommandRefusal::ContactNotHeld(*contact));
                    }
                }
                Ok(())
            }
            CommandKind::WithdrawIntent { intent } => {
                let found = self.in_force_intent(side, *intent)?;
                // The staff withdraws only an intent it formed (decision
                // 0151, 8b); the commander only one he made (0117, 5).
                match (issuer, found.maker) {
                    (Issuer::Staff, Maker::Commander) => Err(CommandRefusal::NotYours),
                    (Issuer::Staff, Maker::Staff) => Ok(()),
                    (_, Maker::Staff) => Err(CommandRefusal::MadeByStaff(*intent)),
                    _ => Ok(()),
                }
            }
            CommandKind::FormIntent { parent, kind } => {
                let found = self.in_force_intent(side, *parent)?;
                let plan_state = state
                    .plans
                    .get(&found.plan)
                    .map_or(PlanState::Draft, |plan| plan.state);
                // "Ready a landing" under "take a place" is formed while the
                // plan is preparing as well (decision 0142, 12), and so is
                // "operate the carrier force from a hex", for a force moved to
                // look at the place (decision 0159, 14).
                let preparing_will_do = matches!(
                    (kind, found.kind),
                    (
                        IntentKind::ReadyLanding { .. } | IntentKind::OperateCarriers { .. },
                        IntentKind::TakePlace { .. }
                    )
                ) && plan_state == PlanState::Preparing;
                if plan_state != PlanState::Released && !preparing_will_do {
                    return Err(CommandRefusal::WrongPlanState(plan_state));
                }
                if !kind.may_stand_under(found.kind) {
                    return Err(CommandRefusal::CannotStandUnder(*parent));
                }
                // A stand task under "hold a place" stands at the base's hex
                // (decision 0124, 7).
                // So does one under "keep supplied", at the destination's
                // (decision 0126, 7).
                if let (
                    IntentKind::StandAt { hex, .. },
                    IntentKind::Hold { base } | IntentKind::KeepSupplied { base, .. },
                ) = (kind, found.kind)
                {
                    if self.truth.bases.get(&base).map(|b| b.hex) != Some(*hex) {
                        return Err(CommandRefusal::CannotStandUnder(*parent));
                    }
                }
                // "Keep supplied" under "hold a place" is of the held base,
                // or of a base of the side in the held base's hex, through
                // which the side's men there are fed while the held base is
                // not the side's (decisions 0144, 7, and 0159, A).
                if let (IntentKind::KeepSupplied { base, .. }, IntentKind::Hold { base: held }) =
                    (kind, found.kind)
                {
                    if *base != held {
                        let held_hex = self.truth.bases.get(&held).map(|b| b.hex);
                        let fits = self
                            .truth
                            .bases
                            .get(base)
                            .is_some_and(|b| b.side == side && Some(b.hex) == held_hex);
                        if !fits {
                            return Err(CommandRefusal::CannotStandUnder(*parent));
                        }
                    }
                }
                // A bombardment under "take a place" is of a base in the
                // place's hex (decision 0146, 2).
                if let (IntentKind::Bombard { target, .. }, IntentKind::TakePlace { hex, .. }) =
                    (kind, found.kind)
                {
                    if self.truth.bases.get(target).map(|b| b.hex) != Some(hex) {
                        return Err(CommandRefusal::CannotStandUnder(*parent));
                    }
                }
                // "Keep supplied" under "control an island" is of a base of
                // the side's; a base of the enemy's or of no one's is refused
                // (decision 0231, amended 1). Whether the base is on the
                // island's land is the staff's reading, not intake's.
                if let (IntentKind::KeepSupplied { base, .. }, IntentKind::ControlIsland { .. }) =
                    (kind, found.kind)
                {
                    if !self.truth.bases.get(base).is_some_and(|b| b.side == side) {
                        return Err(CommandRefusal::CannotStandUnder(*parent));
                    }
                }
                // "Keep supplied" formed under "hold a place" takes the
                // hold's margin as its floor, which is 0 at press (decision
                // 0144, 7 and 10), and so does one under "control an island"
                // (decision 0231, amended 1): its floor is checked as at
                // least 0.
                if let (
                    IntentKind::KeepSupplied {
                        base,
                        floor_days: 0,
                        interval_days,
                    },
                    IntentKind::Hold { .. } | IntentKind::ControlIsland { .. },
                ) = (kind, found.kind)
                {
                    return self.check_intent_kind(
                        side,
                        &IntentKind::KeepSupplied {
                            base: *base,
                            floor_days: 1,
                            interval_days: *interval_days,
                        },
                    );
                }
                self.check_intent_kind(side, kind)
            }
            CommandKind::SetLimit(limit) => {
                let mut parent = None;
                if let Some(intent) = limit.intent() {
                    let found = self.in_force_intent(side, intent)?;
                    parent = found.parent;
                    // The staff sets a forces limit only on an intent it
                    // formed (decision 0142, 12).
                    if issuer == Issuer::Staff && found.maker != Maker::Staff {
                        return Err(CommandRefusal::NotYours);
                    }
                    // Decision 0159, 9: the limits that tell a plan to wait
                    // stand only on a "take a place" or a "control an
                    // island" of the commander's, and, since decision 0248,
                    // rules 1 and 17, on a "keep supplied", a "hold a place"
                    // and an operation of his.
                    if limit.is_wait()
                        && (found.maker != Maker::Commander
                            || !matches!(
                                found.kind,
                                IntentKind::TakePlace { .. }
                                    | IntentKind::ControlIsland { .. }
                                    | IntentKind::KeepSupplied { .. }
                                    | IntentKind::Hold { .. }
                                    | IntentKind::Operation
                            ))
                    {
                        return Err(CommandRefusal::NoWaitLimitOn(intent));
                    }
                    // Decision 0159, 12: so does "knowledge", and a recent
                    // count is at least 1 day.
                    if let Limit::Knowledge { knowledge, .. } = limit {
                        if found.maker != Maker::Commander
                            || !matches!(
                                found.kind,
                                IntentKind::TakePlace { .. } | IntentKind::ControlIsland { .. }
                            )
                        {
                            return Err(CommandRefusal::NoKnowledgeLimitOn(intent));
                        }
                        if *knowledge == Some(Knowledge::RecentCount(0)) {
                            return Err(CommandRefusal::RecentCountOfNoDays(intent));
                        }
                    }
                    // Decision 0190: one to six kinds, each once; the waters
                    // first only on a deny or beneath one.
                    if let Limit::Targets {
                        targets: Some(targets),
                        ..
                    } = limit
                    {
                        let mut seen = std::collections::BTreeSet::new();
                        if targets.kinds.is_empty()
                            || !targets.kinds.iter().all(|kind| seen.insert(*kind))
                        {
                            return Err(CommandRefusal::BadTargetKinds(intent));
                        }
                        if targets.waters_first && !state.is_or_under_deny(intent) {
                            return Err(CommandRefusal::NoWatersFirstOn(intent));
                        }
                    }
                    if let Limit::Forces { limit, .. } = limit {
                        // Keeping a base supplied needs a source. Taking a
                        // place does not: the staff chooses what the
                        // commander leaves out (decision 0149, 1).
                        if matches!(found.kind, IntentKind::KeepSupplied { .. })
                            && limit.source.is_none()
                        {
                            return Err(CommandRefusal::NoSource);
                        }
                    }
                } else if issuer == Issuer::Staff {
                    return Err(CommandRefusal::NotYours);
                }
                match limit {
                    Limit::Forces { limit, .. } => {
                        // Decision 0222, the architect's ruling A.
                        if let Some(kind) = limit.named_and_none_of() {
                            return Err(CommandRefusal::NamedAndNoneOf(kind));
                        }
                        // Decision 0222, the architect's ruling I.
                        if limit.in_place && limit.task_forces.is_empty() {
                            return Err(CommandRefusal::InPlaceWithNoTaskForce);
                        }
                        for ship in &limit.ships {
                            if !self.own_ship_afloat(side, *ship) {
                                return Err(CommandRefusal::NotYourShip(*ship));
                            }
                        }
                        for force in &limit.task_forces {
                            if self.own_force(side, *force).is_none() {
                                return Err(CommandRefusal::NotYourForce(*force));
                            }
                        }
                        for group in &limit.air_groups {
                            if self.own_group(side, *group).is_none() {
                                return Err(CommandRefusal::NotYourGroup(*group));
                            }
                        }
                        if let Some(source) = limit.source {
                            if !self.own_base(side, source) {
                                return Err(CommandRefusal::NotYourBase(source));
                            }
                        }
                        for unit in &limit.land_units {
                            if !self.own_land_unit(side, *unit) {
                                return Err(CommandRefusal::NotYourLandUnit(*unit));
                            }
                        }
                        for boat in &limit.submarines {
                            if !self.own_submarine(side, *boat) {
                                return Err(CommandRefusal::NotYourSubmarine(*boat));
                            }
                        }
                    }
                    Limit::Area { hexes, .. } => {
                        if hexes.is_empty() || hexes.iter().any(|hex| !self.map.contains(*hex)) {
                            return Err(CommandRefusal::BadArea);
                        }
                    }
                    Limit::Protected { ships, .. } => {
                        for ship in ships {
                            if !self.own_ship_afloat(side, *ship) {
                                return Err(CommandRefusal::NotYourShip(*ship));
                            }
                        }
                    }
                    Limit::Priority { .. }
                    | Limit::Risk { .. }
                    | Limit::NotBefore { .. }
                    | Limit::Knowledge { .. }
                    | Limit::Targets { .. }
                    // Decision 0222, rule 3: clearing a limit, set or not,
                    // names nothing to check.
                    | Limit::ForcesCleared { .. }
                    | Limit::AreaCleared { .. } => {}
                    // A force or unit not the side's is refused as a forces
                    // limit naming it is, so that a refusal tells nothing of
                    // the enemy (decision 0159, 9).
                    Limit::WaitFor { awaited, .. } => match awaited {
                        Some(Awaited::TaskForce(force)) => {
                            if self.own_force(side, *force).is_none() {
                                return Err(CommandRefusal::NotYourForce(*force));
                            }
                        }
                        Some(Awaited::LandUnit(unit)) if !self.own_land_unit(side, *unit) => {
                            return Err(CommandRefusal::NotYourLandUnit(*unit));
                        }
                        Some(Awaited::LandUnit(_)) | None => {}
                    },
                    Limit::After { intent, other } => {
                        if let Some(other) = other {
                            let named = self.in_force_intent(side, *other)?;
                            let fits = *other != *intent
                                && named.maker == Maker::Commander
                                && matches!(
                                    named.kind,
                                    IntentKind::TakePlace { .. }
                                        | IntentKind::ControlIsland { .. }
                                        | IntentKind::Hold { .. }
                                        | IntentKind::KeepSupplied { .. }
                                );
                            // No ring of waits (the architect's ruling on
                            // decision 0159, step 3): walking the "after"
                            // limits from the intent named, each read up
                            // the tree, must not come back to this one.
                            if !fits || closes_ring(state, *intent, *other) {
                                return Err(CommandRefusal::NotAnEndToWaitFor(*other));
                            }
                        }
                    }
                    Limit::Reserve {
                        base,
                        supply_t,
                        fuel_t,
                    } => {
                        if !self.own_base(side, *base) {
                            return Err(CommandRefusal::NotYourBase(*base));
                        }
                        for weight in [*supply_t, *fuel_t] {
                            if weight < Fixed::ZERO {
                                return Err(CommandRefusal::BadWeight(weight));
                            }
                        }
                    }
                }
                // On an intent with a parent, a limit must narrow (decision
                // 0117, 7): forces only what the parent may use, a risk no
                // bolder than the parent's, an area inside the parent's.
                if let Some(parent) = parent {
                    let narrows = match limit {
                        Limit::Forces { limit, intent } => {
                            self.forces_narrow(side, *intent, parent, limit)
                        }
                        Limit::Risk { risk, .. } => *risk <= state.risk_read_up(parent),
                        Limit::Area { hexes, .. } => state
                            .area_read_up(parent)
                            .is_none_or(|above| hexes.is_subset(&above)),
                        Limit::Priority { .. }
                        | Limit::Protected { .. }
                        | Limit::Reserve { .. }
                        | Limit::NotBefore { .. }
                        | Limit::WaitFor { .. }
                        | Limit::After { .. }
                        | Limit::Knowledge { .. }
                        // A child's targets limit replaces its parent's and
                        // is never wider (decision 0190, 19).
                        | Limit::Targets { .. }
                        // A limit cleared leaves the parent's to bind, which
                        // is never wider than itself (decision 0222, rule 3).
                        | Limit::ForcesCleared { .. }
                        | Limit::AreaCleared { .. } => true,
                    };
                    if !narrows {
                        return Err(CommandRefusal::WiderThanParent(parent));
                    }
                }
                Ok(())
            }
            CommandKind::SetLeave { .. } => Ok(()),
            // Decision 0214, rule 4: the intent must be in force. Not an
            // amendment of a plan.
            CommandKind::SetPursuit { intent, .. } => {
                self.in_force_intent(side, *intent).map(|_| ())
            }
            // Decision 0214, rule 8: the force is the side's own, as any
            // command checks it (an enemy force is refused as one that does
            // not exist).
            CommandKind::AnswerPursuit { force, .. } => {
                if self.own_force(side, *force).is_none() {
                    return Err(CommandRefusal::NotYourForce(*force));
                }
                Ok(())
            }
            CommandKind::Approve { plan } => {
                let found = state
                    .plans
                    .get(plan)
                    .ok_or(CommandRefusal::NoSuchPlan(*plan))?;
                let leave = match found.state {
                    PlanState::Draft => Leave::Prepare,
                    PlanState::Preparing => Leave::Launch,
                    other => return Err(CommandRefusal::WrongPlanState(other)),
                };
                // The leaves an order under an operation is served by are
                // the operation's plan's (decision 0248, rule 18).
                let leaves = state.leaves_for(found.intent);
                let given = match leave {
                    Leave::Prepare => leaves.prepare,
                    Leave::Launch => leaves.launch,
                };
                if issuer == Issuer::Staff && !given {
                    return Err(CommandRefusal::NoLeave(leave));
                }
                Ok(())
            }
            CommandKind::CancelPlan { plan } => {
                let found = state
                    .plans
                    .get(plan)
                    .ok_or(CommandRefusal::NoSuchPlan(*plan))?;
                if found.state.ended() {
                    return Err(CommandRefusal::WrongPlanState(found.state));
                }
                Ok(())
            }
            CommandKind::CommitShips {
                plan,
                run,
                ships,
                from_day,
                to_day,
            } => {
                let found = approved_plan(*plan)?;
                let forces = forces_of(found)?;
                if !(day <= *from_day && from_day <= to_day) {
                    return Err(CommandRefusal::BadDays);
                }
                if let Some(run) = run {
                    if !found.runs.contains_key(run) {
                        return Err(CommandRefusal::NoSuchRun(*run));
                    }
                }
                for ship in ships {
                    if !self.own_ship_afloat(side, *ship) {
                        return Err(CommandRefusal::NotYourShip(*ship));
                    }
                    if !self.in_pool(&forces, *ship) {
                        return Err(CommandRefusal::NotInPool(*ship));
                    }
                    if let Some(target) = self.hold_on_ship_of(side, *ship) {
                        return Err(CommandRefusal::Held(target));
                    }
                    let overlaps = state.commitments.get(ship).is_some_and(|list| {
                        list.iter()
                            .any(|c| c.from_day <= *to_day && *from_day <= c.to_day)
                    });
                    if overlaps {
                        return Err(CommandRefusal::AlreadyCommitted(*ship));
                    }
                }
                Ok(())
            }
            CommandKind::FreeShips { plan, ships } => {
                if !state.plans.contains_key(plan) {
                    return Err(CommandRefusal::NoSuchPlan(*plan));
                }
                for ship in ships {
                    let committed = state
                        .commitments
                        .get(ship)
                        .is_some_and(|list| list.iter().any(|c| c.plan == *plan));
                    if !committed {
                        return Err(CommandRefusal::NotCommitted(*ship));
                    }
                }
                Ok(())
            }
            CommandKind::AddRun { plan, run } => {
                let found = approved_plan(*plan)?;
                let forces = forces_of(found)?;
                if run.ships.is_empty() {
                    return Err(CommandRefusal::NoShips);
                }
                for ship in &run.ships {
                    if !self.own_ship_afloat(side, *ship) {
                        return Err(CommandRefusal::NotYourShip(*ship));
                    }
                    if !self.in_pool(&forces, *ship) {
                        return Err(CommandRefusal::NotInPool(*ship));
                    }
                    if let Some(target) = self.hold_on_ship_of(side, *ship) {
                        return Err(CommandRefusal::Held(target));
                    }
                }
                if run.load_t <= Fixed::ZERO {
                    return Err(CommandRefusal::BadWeight(run.load_t));
                }
                let days = run.days;
                if !(day <= days.load
                    && days.load <= days.sail
                    && days.sail <= days.arrive
                    && days.arrive <= days.free)
                {
                    return Err(CommandRefusal::BadDays);
                }
                Ok(())
            }
            CommandKind::TimeRun { plan, run, days } => {
                let found = approved_plan(*plan)?;
                if !found.runs.contains_key(run) {
                    return Err(CommandRefusal::NoSuchRun(*run));
                }
                if !(days.load <= days.sail
                    && days.sail <= days.arrive
                    && days.arrive <= days.free
                    && days.free >= day)
                {
                    return Err(CommandRefusal::BadDays);
                }
                Ok(())
            }
            CommandKind::MarkPlan { plan, .. } => {
                approved_plan(*plan)?;
                Ok(())
            }
            CommandKind::Hold { target } => {
                match target {
                    HoldTarget::Ship(ship) => {
                        if !self.own_ship_afloat(side, *ship) {
                            return Err(CommandRefusal::NotYourShip(*ship));
                        }
                    }
                    HoldTarget::TaskForce(force) => {
                        if self.own_force(side, *force).is_none() {
                            return Err(CommandRefusal::NotYourForce(*force));
                        }
                    }
                    HoldTarget::Setting { group, .. } | HoldTarget::AirGroup(group) => {
                        if self.own_group(side, *group).is_none() {
                            return Err(CommandRefusal::NotYourGroup(*group));
                        }
                    }
                    HoldTarget::LandUnit(unit) => {
                        if !self.own_land_unit(side, *unit) {
                            return Err(CommandRefusal::NotYourLandUnit(*unit));
                        }
                    }
                    HoldTarget::Submarine(boat) => {
                        if !self.own_submarine(side, *boat) {
                            return Err(CommandRefusal::NotYourSubmarine(*boat));
                        }
                    }
                }
                if state.holds.contains_key(target) {
                    return Err(CommandRefusal::AlreadyHeld(*target));
                }
                Ok(())
            }
            CommandKind::Release { target } => {
                if !state.holds.contains_key(target) {
                    return Err(CommandRefusal::NotHeld(*target));
                }
                Ok(())
            }
            CommandKind::EndRun { plan, run } => {
                let found = approved_plan(*plan)?;
                let found = found.runs.get(run).ok_or(CommandRefusal::NoSuchRun(*run))?;
                if found.ended.is_some() {
                    return Err(CommandRefusal::RunEnded(*run));
                }
                Ok(())
            }
            CommandKind::SetInterrupt(setting) => match setting {
                InterruptSetting::Set {
                    interrupt,
                    condition,
                } => {
                    if interrupt.raw() == 0 {
                        return Err(CommandRefusal::InterruptNumberNotUsable(*interrupt));
                    }
                    let InterruptCondition::SupplyBelow { base, days } = condition;
                    if !self.own_base(side, *base) {
                        return Err(CommandRefusal::NotYourBase(*base));
                    }
                    if *days == 0 {
                        return Err(CommandRefusal::NoDays);
                    }
                    Ok(())
                }
                InterruptSetting::Standing { .. } => Ok(()),
            },
            CommandKind::Acknowledge { interrupt } => {
                let status = match interrupt {
                    InterruptRef::Set(id) => {
                        state
                            .interrupts
                            .get(id)
                            .ok_or(CommandRefusal::NoSuchInterrupt(*id))?
                            .status
                    }
                    InterruptRef::Standing { kind, subject } => {
                        // A refusal never says that an enemy unit exists: a
                        // ship that is not the side's is refused as any
                        // other command refuses it, whether or not it exists.
                        match subject {
                            StandingSubject::Plan(plan) => {
                                if !state.plans.contains_key(plan) {
                                    return Err(CommandRefusal::NoSuchPlan(*plan));
                                }
                            }
                            StandingSubject::Ship(ship) => {
                                let own = self
                                    .truth
                                    .ships
                                    .get(ship)
                                    .is_some_and(|found| found.side == side);
                                if !own {
                                    return Err(CommandRefusal::NotYourShip(*ship));
                                }
                            }
                            StandingSubject::TaskForce(force) => {
                                if self.own_force(side, *force).is_none() {
                                    return Err(CommandRefusal::NotYourForce(*force));
                                }
                            }
                        }
                        match state.standing.get(&(*kind, *subject)) {
                            Some(status) => *status,
                            None => return Err(CommandRefusal::NotFired(*interrupt)),
                        }
                    }
                };
                if status.last_fired.is_none() {
                    return Err(CommandRefusal::NotFired(*interrupt));
                }
                if status.acknowledged {
                    return Err(CommandRefusal::AlreadyAcknowledged(*interrupt));
                }
                Ok(())
            }
        }
    }

    /// Checks an intent of `kind` as a commander's `set_intent` of a new
    /// number would be checked for `side` at the start of the game, changing
    /// nothing: the kind may be a root (a kind the staff alone may give is
    /// refused), and its bases, force, hexes and island pass the same check
    /// as the command's. The loader checks a believed intent with it, for the
    /// believing side's enemy (decision 0173, 7).
    pub fn check_root_intent(&self, side: Side, kind: &IntentKind) -> Result<(), CommandRefusal> {
        self.check_root_intent_by(side, kind, Issuer::Staff)
    }

    /// As [`World::check_root_intent`], for an intent stated by `issuer`.
    fn check_root_intent_by(
        &self,
        side: Side,
        kind: &IntentKind,
        issuer: Issuer,
    ) -> Result<(), CommandRefusal> {
        if !kind.may_be_root() {
            return Err(CommandRefusal::NotARoot);
        }
        self.check_intent_kind_by(side, kind, issuer)
    }

    /// Checks the kind of an intent set or formed: its own base is the
    /// side's, its target (decision 0120, 5 and 9) is a base on the side's
    /// map that is not the side's, the hex of its waters (decision 0123, 1)
    /// is on the map, and a supply intent's days are at least 1.
    fn check_intent_kind(&self, side: Side, kind: &IntentKind) -> Result<(), CommandRefusal> {
        self.check_intent_kind_by(side, kind, Issuer::Staff)
    }

    /// As [`World::check_intent_kind`], for an intent stated by `issuer`: the
    /// commander's "keep supplied" may name a base on the side's map that is
    /// not the side's, as a hold may, and the staff's may not.
    fn check_intent_kind_by(
        &self,
        side: Side,
        kind: &IntentKind,
        issuer: Issuer,
    ) -> Result<(), CommandRefusal> {
        // A hold may name a base on the side's map that is not the side's:
        // it waits for the base to be the side's (decision 0144, 1). So may a
        // supply the commander states, which waits for it (decision 0248,
        // rule 7); the exception is not made for a supply the staff forms. A
        // base that is not on the map and one that does not exist are refused
        // alike, as one that is not the side's.
        let may_wait_for_it = match kind {
            IntentKind::Hold { .. } => true,
            IntentKind::KeepSupplied { .. } => issuer == Issuer::Player,
            _ => false,
        };
        let enemy_hold = may_wait_for_it
            && kind.own_base().is_some_and(|base| {
                self.truth
                    .bases
                    .get(&base)
                    .is_some_and(|found| found.side != side && found.on_map)
            });
        if let Some(base) = kind.own_base().filter(|_| !enemy_hold) {
            if !self.own_base(side, base) {
                return Err(CommandRefusal::NotYourBase(base));
            }
        }
        if let Some(target) = kind.target() {
            let enemy = self
                .truth
                .bases
                .get(&target)
                .is_some_and(|found| found.side != side && found.on_map);
            if !enemy {
                return Err(CommandRefusal::NotAnEnemyBase(target));
            }
        }
        // The waters of a "deny an area" intent are about a hex on the map
        // (decision 0123, 1).
        if let Some((hex, _)) = kind.waters().or_else(|| kind.patrol_waters()) {
            if !self.map.contains(hex) {
                return Err(CommandRefusal::NotOnMap(hex));
            }
        }
        // A task of a task force names a force of the side and a hex on the
        // map (decisions 0124, 7, and 0125, 1).
        if let Some(force) = kind.force() {
            if self.own_force(side, force).is_none() {
                return Err(CommandRefusal::NotYourForce(force));
            }
        }
        if let Some(hex) = kind.station() {
            if !self.map.contains(hex) {
                return Err(CommandRefusal::NotOnMap(hex));
            }
        }
        // A landing is readied at a coast hex on the map (decision 0141, 1),
        // as the order it gives is (decision 0095, 1).
        if let Some(hex) = kind.landing() {
            let coast = self
                .map
                .get(hex)
                .is_some_and(|data| data.kind == crate::map::HexKind::Coast);
            if !coast {
                return Err(CommandRefusal::NotACoastHex(hex));
            }
        }
        // The place of "take a place" is a hex of land on the map (decision
        // 0142, 1): a coast hex or a hex inland.
        if let Some(hex) = kind.place() {
            let land = self.map.get(hex).is_some_and(|data| {
                matches!(
                    data.kind,
                    crate::map::HexKind::Coast | crate::map::HexKind::Land
                )
            });
            if !land {
                return Err(CommandRefusal::NotLand(hex));
            }
        }
        if let IntentKind::KeepSupplied {
            floor_days,
            interval_days,
            ..
        } = kind
        {
            if *floor_days < 1 || *interval_days == Some(0) {
                return Err(CommandRefusal::NoDays);
            }
        }
        // The island of "control an island" is one the scenario names
        // (decision 0151, 1 and 3).
        if let Some(island) = kind.island() {
            if self.map.island(island).is_none() {
                return Err(CommandRefusal::NoSuchIsland(island));
            }
        }
        Ok(())
    }

    /// The hold that keeps `ship` from the staff (ruling 18), reading the
    /// ship's force from the truth.
    pub(crate) fn hold_on_ship_of(&self, side: Side, ship: ShipId) -> Option<HoldTarget> {
        let state = &self.command[&side];
        if state.holds.is_empty() {
            return None;
        }
        let found = self.truth.ships.get(&ship).or_else(|| {
            self.held_entry(side, EntityRef::Ship(ship))
                .and_then(|entry| entry.ships.get(&ship))
        });
        let force = found.and_then(|found| match found.location {
            ShipLocation::TaskForce(force) => self
                .own_force(side, force)
                .map(|found| (force, &found.ships)),
            _ => None,
        });
        state.hold_on_ship(ship, force)
    }

    /// The hold that keeps task force `force` from the staff, if any.
    fn hold_on_force_of(&self, side: Side, force: crate::ids::TaskForceId) -> Option<HoldTarget> {
        let state = &self.command[&side];
        if state.holds.is_empty() {
            return None;
        }
        let ships = &self.own_force(side, force)?.ships;
        state.hold_on_force(force, ships)
    }

    /// The intent of that number if it is in force.
    fn in_force_intent(&self, side: Side, intent: IntentId) -> Result<&Intent, CommandRefusal> {
        self.command[&side]
            .intents
            .get(&intent)
            .filter(|intent| intent.in_force())
            .ok_or(CommandRefusal::NoSuchIntent(intent))
    }

    /// Applies a command `check_command` passed and returns its follow-up
    /// events, to be recorded after `CommandTaken`.
    fn apply_command(&mut self, day: u32, side: Side, kind: &CommandKind) -> Vec<EventKind> {
        let mut follow_ups = Vec::new();
        match kind {
            CommandKind::SetIntent {
                intent,
                kind,
                parent,
                name,
            } => {
                // An order to destroy a force keeps its report from the
                // commander's picture at the giving, or where the contact
                // named changed (decision 0220, 5).
                let kept = match kind {
                    IntentKind::DestroyForce { contact, .. }
                        if self.command[&side]
                            .followed
                            .get(intent)
                            .is_none_or(|kept| kept.contact != *contact) =>
                    {
                        self.kept_at_giving(side, *contact, day)
                    }
                    _ => None,
                };
                let state = self.command.get_mut(&side).expect("side has command state");
                if let Some(kept) = kept {
                    state.followed.insert(*intent, kept);
                }
                // An operation's name, set again as often as he likes: it is
                // no amendment of the plan (decision 0248, rule 12a).
                if let (IntentKind::Operation, Some(given)) = (kind, name) {
                    state.operation_names.insert(*intent, given.clone());
                }
                // The plan the change falls on, if the intent exists.
                let existing_plan = state.intents.get(intent).map(|existing| existing.plan);
                match existing_plan {
                    None => {
                        let plan = draft_plan(state, *intent);
                        state.intents.insert(
                            *intent,
                            Intent {
                                id: *intent,
                                kind: *kind,
                                parent: *parent,
                                maker: Maker::Commander,
                                addressee: kind.addressee(),
                                limits: IntentLimits::default(),
                                set_day: day,
                                plan,
                                withdrawn_day: None,
                            },
                        );
                        follow_ups.push(EventKind::PlanDrafted {
                            side,
                            plan,
                            intent: *intent,
                        });
                    }
                    Some(plan_id) => {
                        let found = state.intents.get_mut(intent).expect("intent exists");
                        found.kind = *kind;
                        found.addressee = kind.addressee();
                        let plan_state = state.plans[&plan_id].state;
                        if plan_state.approved() && matches!(kind, IntentKind::Operation) {
                            // Only its name can change, and that amends
                            // nothing (decision 0248, rule 12a).
                        } else if plan_state.approved() {
                            let plan = state.plans.get_mut(&plan_id).expect("plan exists");
                            let number = amend(plan, day, AmendmentChange::Intent(*kind));
                            follow_ups.push(EventKind::PlanAmended {
                                side,
                                plan: plan_id,
                                number,
                            });
                        } else if plan_state.ended() {
                            let plan = draft_plan(state, *intent);
                            state.intents.get_mut(intent).expect("intent exists").plan = plan;
                            // Every intent in force beneath it that served the
                            // plan that ended serves the new one; one that owns
                            // a plan of its own keeps it (decision 0117, 9;
                            // decision 0248, ruling 7).
                            for below in state.descendants_in_force(*intent) {
                                let found = state.intents.get_mut(&below).expect("intent exists");
                                if found.plan == plan_id {
                                    found.plan = plan;
                                }
                            }
                            follow_ups.push(EventKind::PlanDrafted {
                                side,
                                plan,
                                intent: *intent,
                            });
                        }
                    }
                }
            }
            CommandKind::WithdrawIntent { intent } => {
                let state = self.command.get_mut(&side).expect("side has command state");
                follow_ups.extend(withdraw_tree(state, day, side, *intent));
            }
            CommandKind::SetLimit(limit) => {
                if let Limit::Reserve {
                    base,
                    supply_t,
                    fuel_t,
                } = limit
                {
                    let base = self.truth.bases.get_mut(base).expect("base exists");
                    base.supply_reserve_t = *supply_t;
                    base.fuel_reserve_t = *fuel_t;
                } else if let Some(intent_id) = limit.intent() {
                    let state = self.command.get_mut(&side).expect("side has command state");
                    let intent = state.intents.get_mut(&intent_id).expect("intent exists");
                    match limit {
                        Limit::Forces { limit, .. } => intent.limits.forces = Some(limit.clone()),
                        Limit::Area { hexes, .. } => intent.limits.area = Some(hexes.clone()),
                        Limit::Priority { rank, .. } => intent.limits.priority = *rank,
                        Limit::Protected { ships, .. } => {
                            intent.limits.protected = ships.clone();
                        }
                        Limit::Risk { risk, .. } => intent.limits.risk = Some(*risk),
                        Limit::NotBefore { day, .. } => intent.limits.not_before = *day,
                        Limit::WaitFor { awaited, .. } => intent.limits.wait_for = *awaited,
                        Limit::After { other, .. } => intent.limits.after = *other,
                        Limit::Knowledge { knowledge, .. } => {
                            intent.limits.knowledge = *knowledge;
                        }
                        Limit::Targets { targets, .. } => {
                            intent.limits.targets.clone_from(targets);
                        }
                        // Decision 0222, rule 3.
                        Limit::ForcesCleared { .. } => intent.limits.forces = None,
                        Limit::AreaCleared { .. } => intent.limits.area = None,
                        Limit::Reserve { .. } => {}
                    }
                    let plan_id = intent.plan;
                    let plan = state.plans.get_mut(&plan_id).expect("plan exists");
                    if plan.state.approved() {
                        let number = amend(plan, day, AmendmentChange::Limit(limit.clone()));
                        follow_ups.push(EventKind::PlanAmended {
                            side,
                            plan: plan_id,
                            number,
                        });
                    }
                }
            }
            CommandKind::SetLeave { leave, given } => {
                let state = self.command.get_mut(&side).expect("side has command state");
                match leave {
                    Leave::Prepare => state.leaves.prepare = *given,
                    Leave::Launch => state.leaves.launch = *given,
                }
            }
            CommandKind::SetPursuit { intent, leave } => {
                let state = self.command.get_mut(&side).expect("side has command state");
                match leave {
                    Some(leave) => {
                        state.pursue_leaves.insert(*intent, *leave);
                    }
                    None => {
                        state.pursue_leaves.remove(intent);
                    }
                }
            }
            CommandKind::AnswerPursuit {
                force,
                contact,
                allow,
            } => {
                let state = self.command.get_mut(&side).expect("side has command state");
                if *allow {
                    // The event of the answer is filled in once the
                    // `CommandTaken` is recorded (`take_in_command`).
                    state.pursuits.insert(
                        *force,
                        Pursuit {
                            by: PursuitBy::Taken,
                            contact: *contact,
                            since_day: day,
                        },
                    );
                    state.pursuit_refusals.remove(&(*force, *contact));
                } else {
                    state.pursuit_refusals.insert((*force, *contact));
                    state.pursuits.remove(force);
                }
            }
            CommandKind::Approve { plan } => {
                let state = self.command.get_mut(&side).expect("side has command state");
                let intent = state.plans[plan].intent;
                let baseline = {
                    let intent = &state.intents[&intent];
                    Baseline {
                        day,
                        kind: intent.kind,
                        limits: intent.limits.clone(),
                    }
                };
                let found = state.plans.get_mut(plan).expect("plan exists");
                let from = found.state;
                let to = match from {
                    PlanState::Draft => {
                        if found.baseline.is_none() {
                            found.baseline = Some(baseline);
                        }
                        PlanState::Preparing
                    }
                    _ => PlanState::Released,
                };
                found.state = to;
                follow_ups.push(EventKind::PlanStateChanged {
                    side,
                    plan: *plan,
                    from,
                    to,
                });
            }
            CommandKind::CancelPlan { plan } => {
                let state = self.command.get_mut(&side).expect("side has command state");
                let found = state.plans.get_mut(plan).expect("plan exists");
                let from = found.state;
                found.state = PlanState::Cancelled;
                follow_ups.push(EventKind::PlanStateChanged {
                    side,
                    plan: *plan,
                    from,
                    to: PlanState::Cancelled,
                });
            }
            CommandKind::CommitShips {
                plan,
                run,
                ships,
                from_day,
                to_day,
            } => {
                let state = self.command.get_mut(&side).expect("side has command state");
                for ship in ships {
                    let list = state.commitments.entry(*ship).or_default();
                    list.push(Commitment {
                        plan: *plan,
                        run: *run,
                        from_day: *from_day,
                        to_day: *to_day,
                    });
                    list.sort_by_key(|c| c.from_day);
                }
            }
            CommandKind::FreeShips { plan, ships } => {
                let state = self.command.get_mut(&side).expect("side has command state");
                for ship in ships {
                    if let Some(list) = state.commitments.get_mut(ship) {
                        list.retain(|c| c.plan != *plan);
                        if list.is_empty() {
                            state.commitments.remove(ship);
                        }
                    }
                }
            }
            CommandKind::AddRun { plan, run } => {
                let intent = self.command[&side].plans[plan].intent;
                // The source is the intent's, read up the tree for a "keep
                // supplied" under an island's hold (decision 0151, 8).
                let source = {
                    let state = &self.command[&side];
                    state
                        .supply_limit_under_hold(intent)
                        .and_then(|forces| forces.source)
                        .or_else(|| {
                            state.intents[&intent]
                                .limits
                                .forces
                                .as_ref()
                                .and_then(|forces| forces.source)
                        })
                        .or_else(|| state.nearest_forces(intent).and_then(|f| f.source))
                        .expect("the forces limit and its source were checked")
                };
                let state = self.command.get_mut(&side).expect("side has command state");
                let found = state.plans.get_mut(plan).expect("plan exists");
                let number = found.runs.keys().next_back().map_or(1, |last| last + 1);
                found.runs.insert(
                    number,
                    Run {
                        number,
                        ships: run.ships.clone(),
                        load_t: run.load_t,
                        source,
                        days: run.days,
                        ended: None,
                    },
                );
            }
            CommandKind::TimeRun { plan, run, days } => {
                let state = self.command.get_mut(&side).expect("side has command state");
                let found = state.plans.get_mut(plan).expect("plan exists");
                found.runs.get_mut(run).expect("run exists").days = *days;
            }
            CommandKind::MarkPlan { plan, outcome } => {
                let state = self.command.get_mut(&side).expect("side has command state");
                let found = state.plans.get_mut(plan).expect("plan exists");
                let from = found.state;
                let to = match outcome {
                    PlanOutcome::Complete => PlanState::Complete,
                    PlanOutcome::Failed => PlanState::Failed,
                };
                found.state = to;
                follow_ups.push(EventKind::PlanStateChanged {
                    side,
                    plan: *plan,
                    from,
                    to,
                });
            }
            CommandKind::Hold { target } => {
                let state = self.command.get_mut(&side).expect("side has command state");
                state.holds.insert(
                    *target,
                    Hold {
                        day,
                        by: HoldMaker::Command,
                    },
                );
            }
            CommandKind::Release { target } => {
                let state = self.command.get_mut(&side).expect("side has command state");
                state.holds.remove(target);
            }
            CommandKind::EndRun { plan, run } => {
                let state = self.command.get_mut(&side).expect("side has command state");
                let found = state.plans.get_mut(plan).expect("plan exists");
                found.runs.get_mut(run).expect("run exists").ended = Some(day);
            }
            CommandKind::SetInterrupt(setting) => {
                let state = self.command.get_mut(&side).expect("side has command state");
                match setting {
                    InterruptSetting::Set {
                        interrupt,
                        condition,
                    } => {
                        state.interrupts.insert(
                            *interrupt,
                            SetInterrupt {
                                id: *interrupt,
                                condition: *condition,
                                set_day: day,
                                status: InterruptStatus::default(),
                            },
                        );
                    }
                    InterruptSetting::Standing { kind, on } => {
                        if *on {
                            state.standing_off.remove(kind);
                        } else {
                            state.standing_off.insert(*kind);
                        }
                    }
                }
            }
            CommandKind::Acknowledge { interrupt } => {
                let state = self.command.get_mut(&side).expect("side has command state");
                let status = match interrupt {
                    InterruptRef::Set(id) => {
                        &mut state
                            .interrupts
                            .get_mut(id)
                            .expect("interrupt exists")
                            .status
                    }
                    InterruptRef::Standing { kind, subject } => state
                        .standing
                        .get_mut(&(*kind, *subject))
                        .expect("standing record exists"),
                };
                status.acknowledged = true;
            }
            CommandKind::FormIntent { parent, kind } => {
                let state = self.command.get_mut(&side).expect("side has command state");
                let id = state.next_intent_number();
                // A "take a place" formed under "control an island" has a plan
                // of its own, drafted at its forming (decision 0151, 9, the
                // architect's addition on the build's finding): it is
                // prepared, released and marked complete as a root take's.
                let own_plan = state.forms_own_plan(*kind, *parent);
                let plan = if own_plan {
                    draft_plan(state, id)
                } else {
                    state.intents[parent].plan
                };
                state.intents.insert(
                    id,
                    Intent {
                        id,
                        kind: *kind,
                        parent: Some(*parent),
                        maker: Maker::Staff,
                        addressee: kind.addressee(),
                        limits: IntentLimits::default(),
                        set_day: day,
                        plan,
                        withdrawn_day: None,
                    },
                );
                follow_ups.push(EventKind::IntentFormed {
                    side,
                    intent: id,
                    parent: *parent,
                });
                if own_plan {
                    follow_ups.push(EventKind::PlanDrafted {
                        side,
                        plan,
                        intent: id,
                    });
                }
            }
        }
        follow_ups
    }

    /// Step 4 of the day: asks each side's staff, if it has one, on its view
    /// as it now stands, and adds what it hands in to what was given back
    /// for it (`World::submit_staff`). Returns each side's hand-in for the
    /// day; a side with no staff and nothing given back is not in it.
    pub(crate) fn ask_staffs(&mut self, staffs: &Staffs<'_>) -> BTreeMap<Side, StaffDecisions> {
        let mut handed_in = std::mem::take(&mut self.pending_staff);
        for side in Side::ALL {
            if let Some(staff) = staffs.get(side) {
                let decisions = staff.decide(self.side_view(side));
                // After one given back, its notices' bases shifted to still
                // point at their own reasons.
                handed_in.entry(side).or_default().append(decisions);
            }
        }
        handed_in
    }

    /// Step 5 of the day, its first part: takes in each side's staff
    /// commands in the order handed in, and records each decision to give
    /// no order with its reason; then records each notice the staff handed
    /// in, in the order handed in, citing the `StaffReason` event of the
    /// reason it rests on (decision 0107, ruling 34). A basis that points at
    /// nothing is recorded with no cause. The engine never reads a reason's
    /// words. The staff's orders are taken in with the commander's, by
    /// `intake_orders`. Returns each side's notices with the events that
    /// recorded them, for the test of the standing interrupts.
    pub(crate) fn intake_staff_commands(
        &mut self,
        day: u32,
        handed_in: &BTreeMap<Side, StaffDecisions>,
    ) -> BTreeMap<Side, Vec<(StaffNotice, EventId)>> {
        let mut recorded = BTreeMap::new();
        for (side, decisions) in handed_in {
            let mut command_reasons = Vec::new();
            for staff_command in &decisions.commands {
                let answer = self.take_in_command(
                    day,
                    *side,
                    Command {
                        kind: staff_command.kind.clone(),
                        issuer: Issuer::Staff,
                    },
                );
                // The command's reason, after the command and its
                // follow-ups, citing the command's event.
                command_reasons.push(self.events.record(
                    day,
                    None,
                    EventKind::StaffReason {
                        side: *side,
                        order: None,
                        command: Some(Box::new(staff_command.kind.clone())),
                        reason: Box::new(staff_command.reason.clone()),
                    },
                    vec![Cause::Event(answer)],
                    None,
                ));
            }
            // A decision to give no order is a reason with no order and no
            // causes (decision 0107).
            let mut no_order_reasons = Vec::new();
            for reason in &decisions.no_orders {
                no_order_reasons.push(self.events.record(
                    day,
                    None,
                    EventKind::StaffReason {
                        side: *side,
                        order: None,
                        command: None,
                        reason: Box::new(reason.clone()),
                    },
                    Vec::new(),
                    None,
                ));
            }
            let mut notices = Vec::new();
            for notice in &decisions.notices {
                let reason = match notice.rests_on {
                    NoticeBasis::Command(i) => command_reasons.get(i),
                    NoticeBasis::NoOrder(i) => no_order_reasons.get(i),
                };
                // The notice that a "take a place" is met says the
                // intent's words (the ruling on decision 0142's reading 4).
                let intent = (notice.kind == NoticeKind::Met)
                    .then(|| {
                        let state = self.command.get(side)?;
                        let intent = state.plans.get(&notice.plan)?.intent;
                        state
                            .intents
                            .get(&intent)
                            .filter(|found| matches!(found.kind, IntentKind::TakePlace { .. }))
                            .map(|found| found.id)
                    })
                    .flatten();
                let event = self.events.record(
                    day,
                    None,
                    EventKind::StaffNotice {
                        side: *side,
                        kind: notice.kind,
                        plan: notice.plan,
                        run: notice.run,
                        intent,
                        pursuit: notice.pursuit,
                        follow: notice.follow,
                    },
                    reason.map(|id| Cause::Event(*id)).into_iter().collect(),
                    None,
                );
                // A pursuit the staff took, or one it ended (decision 0214,
                // rules 10 and 12). The notice's event is the event of the
                // change; asking leave changes nothing.
                if let Some(pursuit) = notice.pursuit {
                    if let Some(state) = self.command.get_mut(side) {
                        match (notice.kind, pursuit.find) {
                            (NoticeKind::Pursues, Some(find)) => {
                                state.pursuits.entry(pursuit.force).or_insert(Pursuit {
                                    by: PursuitBy::Taken,
                                    contact: find.contact,
                                    since_day: day,
                                });
                            }
                            (NoticeKind::PursuitEnded, _) => {
                                state.pursuits.remove(&pursuit.force);
                            }
                            _ => {}
                        }
                    }
                }
                // What an order to destroy a force keeps, written on its
                // notice (decision 0220, 8 and R3), and its end (R8). The
                // notice's event is the cause of what the end withdraws.
                if let Some(follow) = notice.follow {
                    self.apply_follow_notice(day, *side, notice.kind, follow, event);
                }
                notices.push((*notice, event));
            }
            if !notices.is_empty() {
                recorded.insert(*side, notices);
            }
        }
        recorded
    }

    /// Writes what a notice of following says on the order's kept state
    /// (decision 0220, 8 and R3): "follows" keeps the report, and at a taking
    /// (the number changed) the sort too and clears lost; "contact lost" sets
    /// lost; "force not found" withdraws the order and everything beneath it,
    /// each event caused by the notice's, and removes what was kept (R8).
    fn apply_follow_notice(
        &mut self,
        day: u32,
        side: Side,
        kind: NoticeKind,
        follow: FollowNotice,
        notice_event: EventId,
    ) {
        let Some(state) = self.command.get_mut(&side) else {
            return;
        };
        match kind {
            NoticeKind::Follows => {
                if let Some(kept) = state.followed.get_mut(&follow.intent) {
                    kept.contact = follow.contact;
                    kept.hex = follow.hex;
                    kept.day = follow.day;
                    kept.pulse = follow.pulse;
                    kept.ship_count = follow.ship_count;
                    kept.kind = follow.kind;
                    if follow.taken_from.is_some() {
                        kept.carrier = follow.carrier;
                        kept.lost = false;
                    }
                }
            }
            NoticeKind::ContactLost => {
                if let Some(kept) = state.followed.get_mut(&follow.intent) {
                    kept.lost = true;
                }
            }
            NoticeKind::ForceNotFound => {
                let in_force = state.intents.get(&follow.intent).is_some_and(|found| {
                    found.in_force() && matches!(found.kind, IntentKind::DestroyForce { .. })
                });
                if !in_force {
                    return;
                }
                let follow_ups = withdraw_tree(state, day, side, follow.intent);
                for follow_up in follow_ups {
                    self.events.record(
                        day,
                        None,
                        follow_up,
                        vec![Cause::Event(notice_event)],
                        None,
                    );
                }
            }
            _ => {}
        }
    }

    /// Takes in one order a staff handed in, with its reason: refused
    /// `OutsideForcesLimit` if its intent is not in force or its unit is not
    /// in that intent's forces limit, else checked as any order is; then its
    /// reason is recorded (`StaffReason`), citing the order and its
    /// acceptance or refusal.
    pub(crate) fn take_in_staff_order(
        &mut self,
        day: u32,
        side: Side,
        request: OrderRequest,
        reason: &Reason,
    ) {
        // The guard of a hold comes first (decision 0107, rulings 18 and 30).
        let forced = if let Some(target) = self.held_order_target(side, &request.kind) {
            Some(RejectReason::Held(target))
        } else if let Some(refused) = self.not_yet_entered(side, &request.kind, day) {
            // A unit of its own not on the map yet (decision 0195, 8): the
            // refusal gives the day it enters.
            Some(refused)
        } else if let Some(refused) = self.not_yet_available(side, &request.kind, day) {
            // Before its day a unit is in no forces limit (decision 0140, 3):
            // the refusal gives the day.
            Some(refused)
        } else if self.staff_order_in_forces_limit(side, &request) {
            None
        } else {
            Some(RejectReason::OutsideForcesLimit)
        };
        // The commander's answer a decision rests on (decision 0214, rule
        // 10), read from the side's state, is a cause of the order and of
        // its reason.
        let cites: Vec<Cause> = reason
            .answer_of
            .and_then(|force| self.command.get(&side)?.pursuits.get(&force))
            .and_then(|pursuit| match pursuit.by {
                PursuitBy::Answer(event) => Some(Cause::Event(event)),
                PursuitBy::Taken => None,
            })
            .into_iter()
            .collect();
        let (order, answer, _accepted) =
            self.take_in_order_checked(day, None, side, request, cites.clone(), forced);
        let mut causes = vec![Cause::Order(order), Cause::Event(answer)];
        causes.extend(cites);
        self.events.record(
            day,
            None,
            EventKind::StaffReason {
                side,
                order: Some(order),
                command: None,
                reason: Box::new(reason.clone()),
            },
            causes,
            None,
        );
    }

    /// Whether task force `target` is inside `forces`: listed in it, or a
    /// force of the side with at least one ship, every ship of it in the
    /// limit's ships.
    pub(crate) fn force_in_forces_limit(
        &self,
        side: Side,
        forces: &ForcesLimit,
        target: crate::ids::TaskForceId,
    ) -> bool {
        if forces.task_forces.contains(&target) {
            return true;
        }
        self.own_force(side, target).is_some_and(|force| {
            !force.ships.is_empty() && force.ships.iter().all(|ship| forces.ships.contains(ship))
        })
    }

    /// What the commander holds that an order is for, if anything: a task
    /// force held or with a held ship; a forming order naming a held ship (or
    /// a ship in a held force); a search arc or air mission order to a group
    /// whose search arc is held; a land unit held (decision 0141, 14). The
    /// guard binds orders a staff hands in only.
    fn held_order_target(&self, side: Side, kind: &OrderKind) -> Option<HoldTarget> {
        let state = &self.command[&side];
        if state.holds.is_empty() {
            return None;
        }
        match kind {
            OrderKind::TaskForce { target, .. } => self.hold_on_force_of(side, *target),
            OrderKind::Base {
                order: BaseOrder::FormTaskForce { ships },
                ..
            } => ships
                .iter()
                .find_map(|ship| self.hold_on_ship_of(side, *ship)),
            OrderKind::AirGroup { target, order } => {
                let whole = HoldTarget::AirGroup(*target);
                if state.holds.contains_key(&whole) {
                    return Some(whole);
                }
                let arc_or_mission = matches!(
                    order,
                    AirGroupOrder::SetSearchArc { .. } | AirGroupOrder::SetAirMission(_)
                );
                let setting = HoldTarget::Setting {
                    group: *target,
                    setting: crate::command::HeldSetting::SearchArc,
                };
                (arc_or_mission && state.holds.contains_key(&setting)).then_some(setting)
            }
            // Decision 0141, 14.
            OrderKind::LandUnit { target, .. } => {
                let whole = HoldTarget::LandUnit(*target);
                state.holds.contains_key(&whole).then_some(whole)
            }
            // Decision 0218, 34.
            OrderKind::Submarine { target, .. } => {
                let whole = HoldTarget::Submarine(*target);
                state.holds.contains_key(&whole).then_some(whole)
            }
        }
    }

    /// Whether a staff's order is for a unit inside the forces limit of the
    /// intent it serves (decision 0107, "A staff's order"), read up the tree
    /// (decision 0117, 7): the intent is in force, and the unit is a task
    /// force the limit lists or one whose every ship (and at least one) is in
    /// the pool, or the limit's source base forming a force from ships in the
    /// pool, or an air group the intent may use (decision 0115, 2: named in
    /// the limit, or with no limit at or above the intent, based at the base
    /// it is addressed to), or a land unit the intent may use (decision
    /// 0141). Any other base order is in no forces limit.
    fn staff_order_in_forces_limit(&self, side: Side, request: &OrderRequest) -> bool {
        let Some(intent) = request.origin.intent else {
            return false;
        };
        let state = &self.command[&side];
        if !state.intents.get(&intent).is_some_and(Intent::in_force) {
            return false;
        }
        if let OrderKind::AirGroup { target, .. } = &request.kind {
            return self.may_use_group(side, intent, *target);
        }
        // A land unit the intent may use (decision 0141).
        if let OrderKind::LandUnit { target, .. } = &request.kind {
            return self.may_use_land_unit(side, intent, *target);
        }
        // A boat a patrol in force may use (decision 0218, 12 and 34).
        if let OrderKind::Submarine { target, .. } = &request.kind {
            return self.may_use_submarine(side, intent, *target);
        }
        // An intent addressed to a task force commands that force (decision
        // 0124, 6): an order to it is inside, whatever the limits above.
        if let (OrderKind::TaskForce { target, .. }, Addressee::TaskForce(force)) =
            (&request.kind, state.intents[&intent].addressee)
        {
            return *target == force;
        }
        // Every forces limit on the chain that binds the ships binds (the
        // architect's ruling after the build; decision 0222, rule 2). A root
        // has its own alone.
        let limits = state.ship_limits_on_chain(intent);
        if limits.is_empty() {
            return false;
        }
        match &request.kind {
            OrderKind::TaskForce { target, .. } => limits
                .iter()
                .all(|forces| self.force_in_forces_limit(side, forces, *target)),
            OrderKind::Base {
                target,
                order: BaseOrder::FormTaskForce { ships },
            } => {
                let by_kind = !state.reads_as_bound(intent);
                let sources: Vec<_> = state
                    .forces_on_chain(intent)
                    .into_iter()
                    .filter(|forces| !by_kind || forces.binds_source())
                    .collect();
                !sources.is_empty()
                    && sources.iter().all(|forces| Some(*target) == forces.source)
                    && ships.iter().all(|ship| self.in_every_pool(&limits, *ship))
            }
            // Land units and any other base order are in no forces limit.
            _ => false,
        }
    }
}

/// Ends the plan `plan` of `intent`, withdrawn beneath another, where the
/// plan is its own (a take under an island, decision 0151, 9) and has not
/// ended: complete where released, else cancelled, as a root's.
/// Withdraws `intent` and everything beneath it in force the same day, each
/// with its own event, and ends the plan a root owns (decision 0117, 6); what
/// an order to destroy a force kept is removed with it (decision 0220, 5).
/// One function for a commander's withdrawal and for the engine's, when the
/// staff hands in that a force was not found (decision 0220, R8).
fn withdraw_tree(
    state: &mut CommandState,
    day: u32,
    side: Side,
    intent: IntentId,
) -> Vec<EventKind> {
    let mut follow_ups = Vec::new();
    // Everything beneath it is withdrawn the same day, each with its own
    // event, caused by this command's (decision 0117, 6).
    for below in state.descendants_in_force(intent) {
        let found = state.intents.get_mut(&below).expect("intent exists");
        found.withdrawn_day = Some(day);
        let parent = found.parent.unwrap_or(intent);
        let below_plan = found.plan;
        follow_ups.push(EventKind::IntentWithdrawn {
            side,
            intent: below,
            parent,
        });
        // A take under an island owns its plan (decision 0151, 9): it ends
        // with the take, as a root's does.
        if let Some(event) = end_own_plan(state, side, below, below_plan) {
            follow_ups.push(event);
        }
        state.followed.remove(&below);
    }
    let found = state.intents.get_mut(&intent).expect("intent exists");
    found.withdrawn_day = Some(day);
    let plan_id = found.plan;
    let is_root = found.parent.is_none()
        || state
            .plans
            .get(&plan_id)
            .is_some_and(|p| p.intent == intent);
    let plan = state.plans.get_mut(&plan_id).expect("plan exists");
    if is_root && !plan.state.ended() {
        let from = plan.state;
        let to = if from == PlanState::Released {
            PlanState::Complete
        } else {
            PlanState::Cancelled
        };
        plan.state = to;
        follow_ups.push(EventKind::PlanStateChanged {
            side,
            plan: plan_id,
            from,
            to,
        });
    }
    state.followed.remove(&intent);
    follow_ups
}

fn end_own_plan(
    state: &mut CommandState,
    side: Side,
    intent: IntentId,
    plan: PlanId,
) -> Option<EventKind> {
    let found = state.plans.get_mut(&plan)?;
    if found.intent != intent || found.state.ended() {
        return None;
    }
    let from = found.state;
    let to = if from == PlanState::Released {
        PlanState::Complete
    } else {
        PlanState::Cancelled
    };
    found.state = to;
    Some(EventKind::PlanStateChanged {
        side,
        plan,
        from,
        to,
    })
}

/// Drafts a plan for `intent` in the side's own numbering and returns its
/// number.
fn draft_plan(state: &mut CommandState, intent: IntentId) -> PlanId {
    let id = PlanId::new(state.next_plan);
    state.next_plan += 1;
    state.plans.insert(
        id,
        Plan {
            id,
            intent,
            state: PlanState::Draft,
            baseline: None,
            amendments: Vec::new(),
            runs: BTreeMap::new(),
        },
    );
    id
}

/// Adds the next numbered amendment to an approved plan and returns its
/// number.
fn amend(plan: &mut Plan, day: u32, change: AmendmentChange) -> u32 {
    let number = u32::try_from(plan.amendments.len()).expect("few amendments") + 1;
    plan.amendments.push(Amendment {
        number,
        day,
        change,
    });
    number
}

/// Whether an "after" set on `intent` naming `other` would close a ring of
/// waits (the architect's ruling on decision 0159, step 3, made exact by
/// decision 0232, 7). The walk is made on the command state with the new
/// limit in place, from the intent it is set on and from each intent beneath
/// it, since each of them reads it. From each start it follows every "after"
/// read up the tree and, for an island named, goes down to each take in force
/// beneath it, an island being met when its places are. It closes a ring
/// where a walk comes back to the intent it started from. Each intent is
/// visited once per start.
fn closes_ring(state: &CommandState, intent: IntentId, other: IntentId) -> bool {
    // The intents `at` waits for, read up its tree, with the new limit in
    // place of the one `intent` has.
    let awaited_by = |at: IntentId| -> Vec<IntentId> {
        let mut waited: Vec<IntentId> = state
            .waits_read_up(at)
            .after
            .into_iter()
            .filter(|(_, set_on)| *set_on != intent)
            .map(|(waited, _)| waited)
            .collect();
        if state.up_the_tree(at).any(|found| found.id == intent) {
            waited.push(other);
        }
        waited
    };
    let starts: Vec<IntentId> = state
        .intents_in_force()
        .filter(|found| state.up_the_tree(found.id).any(|above| above.id == intent))
        .map(|found| found.id)
        .chain(std::iter::once(intent))
        .collect();
    for start in starts {
        let mut seen: std::collections::BTreeSet<IntentId> = std::collections::BTreeSet::new();
        let mut next = awaited_by(start);
        while let Some(at) = next.pop() {
            if at == start {
                return true;
            }
            if !seen.insert(at) {
                continue;
            }
            let Some(found) = state.intents.get(&at) else {
                continue;
            };
            next.extend(awaited_by(at));
            if matches!(found.kind, IntentKind::ControlIsland { .. }) {
                next.extend(
                    state
                        .intents_in_force()
                        .filter(|beneath| {
                            matches!(beneath.kind, IntentKind::TakePlace { .. })
                                && state.up_the_tree(beneath.id).any(|above| above.id == at)
                        })
                        .map(|beneath| beneath.id),
                );
            }
        }
    }
    false
}
