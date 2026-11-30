//! What `batch` counts from one run's event log and end state (decision
//! 0062; `shots_by` was added at version 3, and who sighted first in each
//! fight at version 4, and the strike launches at version 5; `men_lost` and
//! `bombardment_shells` (decision 0092) are left out of a run with none, as
//! `base_changes` is, so the version stays 5; so are `men_lost_by_day`,
//! `airfields_built`, `arrivals_delivered` and `ashore_by_day`, and the
//! header's `daily_supply_t_per_man`, and `men_lost` has a fifth cause,
//! `surrendered`; the header's `for_play`, decision 0187, was added at
//! version 6 with the version unchanged, and a file without it is of record).
//! It only reads: the log, the truth after each day and at the end.
//! Every quantity is a whole number or, for a `Fixed`, a decimal string. A
//! list is empty when there is nothing, and every key is always written, so
//! a reader can tell an old file (key missing) from a run with none.
//!
//! The counts are those of the events the decision names; none of them is
//! read from the world's state except the systems out at the end and the
//! aircraft ready at the end of each day.

use std::collections::{BTreeMap, BTreeSet};

use serde::Serialize;
use sim_core::events::{Cause, EventKind, SupplyUse, Weapon};
use sim_core::fixed::Fixed;
use sim_core::ids::{AirGroupId, BaseId, EventId, ShipId, TaskForceId};
use sim_core::state::{AirGroupLocation, ShipLocation, ShipSystem, Side, SystemState, TruthState};
use sim_core::time::Pulse;
use sim_core::World;

/// The sides in the order the file lists them.
const SIDES: [Side; 2] = [Side::Japanese, Side::Allied];

fn pulse_name(pulse: Option<Pulse>) -> &'static str {
    match pulse {
        Some(Pulse::Night) => "night",
        Some(Pulse::Morning) => "morning",
        Some(Pulse::Afternoon) => "afternoon",
        None => "",
    }
}

/// A system's name in lower snake case, as the file writes it.
fn system_name(system: ShipSystem) -> &'static str {
    match system {
        ShipSystem::Propulsion => "propulsion",
        ShipSystem::FireControl => "fire_control",
        ShipSystem::MainBattery => "main_battery",
        ShipSystem::TorpedoMounts => "torpedo_mounts",
        ShipSystem::FlightDeck => "flight_deck",
    }
}

fn side_name(side: Side) -> String {
    side.name().to_lowercase()
}

// ---------------------------------------------------------------- header

#[derive(Serialize)]
pub struct TaskForceOut {
    id: u32,
    name: String,
    side: String,
}

#[derive(Serialize)]
pub struct AirGroupOut {
    id: u32,
    name: String,
    side: String,
    aircraft_type: String,
}

#[derive(Serialize)]
pub struct BaseOut {
    id: u32,
    name: String,
    /// The side that holds the base as the scenario starts. A base can change
    /// side in play (decision 0090): each run's `base_changes` says when.
    side: String,
}

/// The tables written once, from the state before day 1.
pub struct Header {
    pub task_forces: Vec<TaskForceOut>,
    pub air_groups: Vec<AirGroupOut>,
    pub bases: Vec<BaseOut>,
    /// Supply a man ashore costs his base a day, as a decimal string, from
    /// the ground figures; `None` where the scenario has none.
    pub daily_supply_t_per_man: Option<String>,
    /// True for a scenario for play (decision 0187, 22); false for one of
    /// record and for one with no objectives.
    pub for_play: bool,
    /// The decision whose scale the scenario states (decision 0251, 11);
    /// `None` where it states none.
    pub scale_decision: Option<u32>,
}

/// The initial task force of each ship (none for a ship in port).
pub fn initial_force_of(initial: &TruthState) -> BTreeMap<ShipId, TaskForceId> {
    let mut out = BTreeMap::new();
    for force in initial.task_forces.values() {
        for ship in &force.ships {
            out.insert(*ship, force.id);
        }
    }
    // A force held apart (decision 0195) is found by its ships all the same:
    // a ship that enters is in its force from its entry.
    for entry in initial.entering.values() {
        if let Some(force) = &entry.task_force {
            for ship in &force.ships {
                out.insert(*ship, force.id);
            }
        }
    }
    out
}

/// The ships of the starting state with those held apart in it (decision
/// 0195), in number order: the ships a batch tables. A ship held apart that
/// never enters is in the table and in no count of ships sunk or crippled.
pub fn initial_ships(initial: &TruthState) -> Vec<&sim_core::state::Ship> {
    let mut ships: Vec<&sim_core::state::Ship> = initial
        .ships
        .values()
        .chain(initial.entering.values().flat_map(|e| e.ships.values()))
        .collect();
    ships.sort_by_key(|ship| ship.id);
    ships
}

pub fn header(initial: &TruthState, world: &World) -> Header {
    let types = &world.ref_data().aircraft_types;
    Header {
        task_forces: initial
            .task_forces
            .values()
            .map(|force| TaskForceOut {
                id: force.id.raw(),
                name: force.name.clone(),
                side: side_name(force.side),
            })
            .collect(),
        air_groups: initial
            .air_groups
            .values()
            .map(|group| AirGroupOut {
                id: group.id.raw(),
                name: group.name.clone(),
                side: side_name(group.side),
                aircraft_type: types[&group.aircraft_type].name.clone(),
            })
            .collect(),
        bases: initial
            .bases
            .values()
            .map(|base| BaseOut {
                id: base.id.raw(),
                name: base.name.clone(),
                side: side_name(base.side),
            })
            .collect(),
        daily_supply_t_per_man: world
            .ref_data()
            .ground
            .as_ref()
            .map(|figures| figures.daily_supply_t_per_man.to_string()),
        for_play: world.objectives().is_some_and(|o| o.for_play),
        scale_decision: world.objectives().and_then(|o| o.scale_decision),
    }
}

// --------------------------------------------------------------- per run

#[derive(Serialize)]
pub struct HitsOn {
    ship: u32,
    gun: u64,
    torpedo: u64,
    bomb: u64,
}

/// The shots one ship fired in surface fights over a run, by weapon: exact
/// decimal strings, as `fire` writes them. A ship that fired nothing has no
/// entry.
#[derive(Serialize)]
pub struct ShotsBy {
    ship: u32,
    gun: String,
    torpedo: String,
}

#[derive(Serialize, Default)]
pub struct WeaponFire {
    /// The sum of the salvos' shots, exact, as a decimal string.
    shots: String,
    hits: u64,
}

#[derive(Serialize)]
pub struct SideFire {
    gun: WeaponFire,
    torpedo: WeaponFire,
}

#[derive(Serialize)]
pub struct Fire {
    japanese: SideFire,
    allied: SideFire,
}

#[derive(Serialize)]
pub struct SystemOut {
    ship: u32,
    system: &'static str,
}

#[derive(Serialize, Default)]
pub struct AirLoss {
    air_group: u32,
    shot_down: u64,
    destroyed_on_ground: u64,
    damaged_destroyed_on_ground: u64,
    lost_with_ship: u64,
    worn_out: u64,
    ditched_fuel: u64,
    ditched_no_deck: u64,
    pilots_lost: u64,
}

#[derive(Serialize)]
pub struct ReadyRow {
    air_group: u32,
    /// The day `by_day[0]` is: always 1, so `by_day[i]` is day `i + 1`.
    first_day: u32,
    /// The aircraft ready at the end of each day, day 1 first. 0 for a day
    /// before the group existed.
    by_day: Vec<u32>,
}

#[derive(Serialize, Default)]
pub struct SideClaims {
    sunk: u64,
    hits: u64,
    shot_down: u64,
    on_ground: u64,
}

#[derive(Serialize)]
pub struct Claims {
    japanese: SideClaims,
    allied: SideClaims,
}

#[derive(Serialize)]
pub struct AttackOut {
    day: u32,
    pulse: &'static str,
    air_group: u32,
    /// `ship` or `base`.
    target_kind: &'static str,
    /// The ship attacked, or the base.
    target: u32,
    /// For a ship attack: `gun`, `torpedo` or `bomb`.
    #[serde(skip_serializing_if = "Option::is_none")]
    weapon: Option<&'static str>,
    /// The aircraft that attacked.
    aircraft: u64,
}

#[derive(Serialize)]
pub struct EscortOut {
    day: u32,
    pulse: &'static str,
    air_group: u32,
    with_air_group: u32,
    aircraft: u32,
}

/// One strike launch (version 5): the wave that set out, with the force its
/// raid met where the log names it.
#[derive(Serialize)]
pub struct LaunchOut {
    day: u32,
    pulse: &'static str,
    air_group: u32,
    aircraft: u32,
    hex: [i32; 2],
    /// `ship` or `base`.
    target_kind: &'static str,
    /// The raid found no enemy force at the hex (a ship strike only).
    found_nothing: bool,
    /// For a ship strike that did not find nothing: the enemy task force the
    /// raid met, from the `AntiAircraftFire` of the raid's first group or an
    /// `AirAttack` by a group of the raid; null where neither names it (every
    /// bomber of the raid was shot down before the guns fired).
    task_force: Option<u32>,
    /// For a base strike: the base.
    base: Option<u32>,
}

/// A place an air group launches from: a ship or a base.
#[derive(Clone, Copy, PartialEq, Eq, PartialOrd, Ord)]
enum Place {
    Ship(ShipId),
    Base(BaseId),
}

/// None for a group lost with its base (decision 0090, 20): it launches
/// nothing, so no raid is grouped by its place.
fn place_of(location: AirGroupLocation) -> Option<Place> {
    match location {
        AirGroupLocation::Ship(ship) => Some(Place::Ship(ship)),
        AirGroupLocation::Base(base) => Some(Place::Base(base)),
        AirGroupLocation::Lost => None,
    }
}

#[derive(Serialize)]
pub struct BrokeOff {
    day: u32,
    pulse: &'static str,
    task_force: u32,
    side: String,
    round: u32,
}

#[derive(Serialize)]
pub struct FightForceOut {
    task_force: u32,
    side: String,
    /// The first round in which the force had sighted the enemy (a
    /// successful roll in it or an earlier round, or fire on it in an earlier
    /// round), within the rounds fought; null if there is none.
    first_sighted_round: Option<u32>,
    /// The rounds in which this force had not sighted and the enemy had.
    rounds_surprised: u32,
}

#[derive(Serialize)]
pub struct FightOut {
    day: u32,
    pulse: &'static str,
    /// The rounds fought: the round the fight ended in, whatever the reason.
    rounds: u32,
    /// `allied`, `japanese`, `both` or `neither`: whose force first had
    /// sighted the enemy.
    sighted_first: &'static str,
    /// The two forces, lower task force ID first.
    forces: Vec<FightForceOut>,
}

/// What the log says of one force in one fight, the input of the sighting
/// record.
#[derive(Default, Clone)]
struct ForceFacts {
    /// The round of the force's successful sighting roll, if it made one.
    roll_round: Option<u32>,
    /// The rounds in which a ship of the force was the target of a salvo.
    fired_on: BTreeSet<u32>,
}

impl ForceFacts {
    /// Whether the force has sighted the enemy in `round`: it rolled a
    /// sighting in this round or an earlier one, or it was fired on in an
    /// earlier round (docs/rules/04, Sighting).
    fn has_sighted(&self, round: u32) -> bool {
        self.roll_round.is_some_and(|rolled| rolled <= round)
            || self.fired_on.iter().any(|fired| *fired < round)
    }

    /// The first round, within `rounds`, in which the force has sighted.
    fn first_sighted(&self, rounds: u32) -> Option<u32> {
        let by_fire = self.fired_on.iter().next().map(|fired| fired + 1);
        [self.roll_round, by_fire]
            .into_iter()
            .flatten()
            .min()
            .filter(|round| *round <= rounds)
    }
}

/// The sighting record of one fight of `rounds` rounds from the facts of its
/// two forces: each force's first round of having sighted and the rounds it
/// was surprised, meaning that it had not sighted and the enemy had. It does
/// not depend on whether a `ForceSurprised` event was recorded: that needs
/// the enemy to have shots, and this is a record of who knew.
fn sighting_record(rounds: u32, facts: &[ForceFacts; 2]) -> ([Option<u32>; 2], [u32; 2]) {
    let first = [
        facts[0].first_sighted(rounds),
        facts[1].first_sighted(rounds),
    ];
    let surprised = [0, 1].map(|me| {
        (1..=rounds)
            .filter(|round| !facts[me].has_sighted(*round) && facts[1 - me].has_sighted(*round))
            .count() as u32
    });
    (first, surprised)
}

/// Whose force had sighted first, given the forces' sides and first rounds.
fn sighted_first(sides: [Side; 2], first: [Option<u32>; 2]) -> &'static str {
    match (first[0], first[1]) {
        (None, None) => "neither",
        (Some(a), Some(b)) if a == b => "both",
        (Some(_), None) => side_label(sides[0]),
        (None, Some(_)) => side_label(sides[1]),
        (Some(a), Some(b)) => side_label(sides[usize::from(b < a)]),
    }
}

fn side_label(side: Side) -> &'static str {
    match side {
        Side::Japanese => "japanese",
        Side::Allied => "allied",
    }
}

/// A fight whose `EngagementEnded` has not come yet.
struct OpenFight {
    a: TaskForceId,
    b: TaskForceId,
    facts: BTreeMap<TaskForceId, ForceFacts>,
}

#[derive(Default)]
struct SupplyTotals {
    sortie_aircraft: u64,
    sorties: Fixed,
    upkeep: Fixed,
    repairs: Fixed,
}

#[derive(Serialize)]
pub struct SupplyOut {
    base: u32,
    sortie_aircraft: u64,
    sorties_t: String,
    upkeep_t: String,
    repairs_t: String,
}

#[derive(Serialize)]
pub struct FormedGroup {
    id: u32,
    name: String,
    side: String,
    aircraft_type: String,
    /// The air group whose aircraft landed and formed it.
    from: u32,
}

/// Everything one run adds to its record.
#[derive(Serialize)]
pub struct RunCounts {
    pub hits_on: Vec<HitsOn>,
    pub fire: Fire,
    pub shots_by: Vec<ShotsBy>,
    pub systems_out: Vec<SystemOut>,
    pub air_losses: Vec<AirLoss>,
    pub ready: Vec<ReadyRow>,
    pub claims: Claims,
    pub attacks: Vec<AttackOut>,
    pub escorts: Vec<EscortOut>,
    pub launches: Vec<LaunchOut>,
    pub broke_off: Vec<BrokeOff>,
    pub fights: Vec<FightOut>,
    pub supply: Vec<SupplyOut>,
    pub formed_groups: Vec<FormedGroup>,
    /// Each time a base changed side in the run, in the order it happened
    /// (decision 0090). The header gives each base's side as the scenario
    /// starts; a base's holder at the end of the run is its header side
    /// changed by these, in order. Left out of a run where no base changed
    /// side.
    #[serde(skip_serializing_if = "Vec::is_empty")]
    pub base_changes: Vec<BaseChangeOut>,
    /// Men lost by side and by cause (decision 0092): in a fight ashore,
    /// unfed, with a ship sunk, and to the fire of shells and bombs. Left
    /// out of a run where no man was lost, so a file made before it is
    /// unchanged.
    #[serde(skip_serializing_if = "Option::is_none")]
    pub men_lost: Option<MenLostBySide>,
    /// Shells fired in shore bombardments by side, whole shells as a decimal
    /// string (decision 0092). Left out of a run with no bombardment.
    #[serde(skip_serializing_if = "Option::is_none")]
    pub bombardment_shells: Option<BombardmentShells>,
    /// For each day with a man lost, the men of each side lost that day by
    /// every cause: in a fight, unfed, with a ship, to fire and by surrender.
    /// Left out of a run where no man was lost.
    #[serde(skip_serializing_if = "Vec::is_empty")]
    pub men_lost_by_day: Vec<MenLostDay>,
    /// The same by day and hex, for the men lost ashore: in a fight, unfed,
    /// to fire and by surrender, not those lost with a ship. Left out of a
    /// run with none.
    #[serde(skip_serializing_if = "Vec::is_empty")]
    pub men_lost_ashore_by_day: Vec<MenLostAshoreDay>,
    /// Each airfield built in the run, from `AirfieldBuilt`. Left out of a
    /// run that builds none.
    #[serde(skip_serializing_if = "Vec::is_empty")]
    pub airfields_built: Vec<AirfieldBuiltOut>,
    /// Each delivery of aircraft to an air group, from `AircraftArrived`.
    /// Left out of a run with none.
    #[serde(skip_serializing_if = "Vec::is_empty")]
    pub arrivals_delivered: Vec<ArrivalOut>,
    /// The men ashore at the end of each day, by side and hex, with the
    /// supply of the side's bases in the hex. Left out of a run in which no
    /// day ended with a man ashore.
    #[serde(skip_serializing_if = "Vec::is_empty")]
    pub ashore_by_day: Vec<AshoreOut>,
    /// Refusals over the run by side and cause, from the log (decision
    /// 0138, 4; batch version 6). Always present, so a script reads zeros.
    pub refusals: RefusalsBySide,
}

/// The refusals of each side in a run.
#[derive(Serialize)]
pub struct RefusalsBySide {
    pub japanese: Refusals,
    pub allied: Refusals,
}

/// The refusals of one side in a run: staff orders refused because a unit
/// was not as the area command held it (decision 0136, 14), staff orders
/// refused for any other cause, and commands refused.
#[derive(Serialize, Default, Clone, Copy, PartialEq, Eq, Debug)]
pub struct Refusals {
    pub staff_orders_not_as_held: u64,
    pub staff_orders_other: u64,
    pub commands: u64,
}

/// Counts a run's refusals by side, from the log: an `OrderRejected` of an
/// order whose origin issuer is `Staff` (by the side of the order), split by
/// `RejectReason::is_not_as_held`, and a `CommandRefused` (by its side).
pub fn refusals(world: &World) -> RefusalsBySide {
    let mut counts = [Refusals::default(); 2];
    let slot = |side: Side| SIDES.iter().position(|s| *s == side).expect("a side");
    for event in world.events().iter() {
        match &event.kind {
            EventKind::OrderRejected { order, reason, .. } => {
                let Some(order) = world.order(*order) else {
                    continue;
                };
                if order.origin.issuer != sim_core::orders::Issuer::Staff {
                    continue;
                }
                let row = &mut counts[slot(order.side)];
                if reason.is_not_as_held() {
                    row.staff_orders_not_as_held += 1;
                } else {
                    row.staff_orders_other += 1;
                }
            }
            EventKind::CommandRefused { side, .. } => counts[slot(*side)].commands += 1,
            _ => {}
        }
    }
    RefusalsBySide {
        japanese: counts[0],
        allied: counts[1],
    }
}

/// The men each side lost on one day, by every cause.
#[derive(Serialize)]
pub struct MenLostDay {
    day: u32,
    japanese: u64,
    allied: u64,
}

/// The men each side lost ashore in one hex on one day.
#[derive(Serialize)]
pub struct MenLostAshoreDay {
    day: u32,
    q: i32,
    r: i32,
    japanese: u64,
    allied: u64,
}

#[derive(Serialize)]
pub struct AirfieldBuiltOut {
    day: u32,
    base: u32,
}

#[derive(Serialize)]
pub struct ArrivalOut {
    day: u32,
    air_group: u32,
    aircraft: u32,
}

/// The men of a side ashore in a hex at the end of a day, and the supply (in
/// tons, a decimal string) of the side's bases in the hex.
#[derive(Serialize)]
pub struct AshoreOut {
    day: u32,
    side: String,
    q: i32,
    r: i32,
    men: u64,
    supply_t: String,
}

/// The same, before it is given its day.
pub struct AshoreNow {
    side: Side,
    hex: (i32, i32),
    men: u64,
    supply_t: Fixed,
}

/// The men ashore by side and hex and the supply of the side's bases there,
/// taken after a day is resolved.
pub fn ashore_now(truth: &TruthState) -> Vec<AshoreNow> {
    let mut men: BTreeMap<(usize, i32, i32), u64> = BTreeMap::new();
    for unit in truth.land_units.values() {
        if let (Some(hex), true) = (unit.hex, unit.men_ashore > 0) {
            let side = SIDES.iter().position(|s| *s == unit.side).expect("a side");
            *men.entry((side, hex.q, hex.r)).or_default() += u64::from(unit.men_ashore);
        }
    }
    men.into_iter()
        .map(|((side, q, r), men)| AshoreNow {
            side: SIDES[side],
            hex: (q, r),
            men,
            supply_t: truth
                .bases
                .values()
                .filter(|base| base.side == SIDES[side] && (base.hex.q, base.hex.r) == (q, r))
                .fold(Fixed::ZERO, |sum, base| sum + base.supply_t),
        })
        .collect()
}

/// The men a side lost, by cause. A side's own men: the side of the unit.
#[derive(Serialize)]
pub struct MenLostBySide {
    japanese: MenLostByCause,
    allied: MenLostByCause,
}

#[derive(Default, Serialize)]
pub struct MenLostByCause {
    /// In a fight ashore.
    fight: u64,
    /// Unfed.
    unfed: u64,
    /// With a ship that sank.
    lost_with_ship: u64,
    /// To a bomb or a shell on a base.
    fire: u64,
    /// Surrendered: the men ashore of a unit beaten with nowhere to fall
    /// back to (decision 0104).
    surrendered: u64,
}

#[derive(Serialize)]
pub struct BombardmentShells {
    japanese: String,
    allied: String,
}

/// A base that changed side, from the `BaseChangedSide` event.
#[derive(Serialize)]
pub struct BaseChangeOut {
    day: u32,
    pulse: &'static str,
    base: u32,
    from: String,
    to: String,
}

/// The aircraft ready in each air group, taken after a day is resolved.
pub fn ready_now(truth: &TruthState) -> BTreeMap<AirGroupId, u32> {
    truth
        .air_groups
        .values()
        .map(|group| (group.id, group.ready))
        .collect()
}

pub fn count(
    world: &World,
    initial: &TruthState,
    ready_by_day: &[BTreeMap<AirGroupId, u32>],
    ashore_by_day: &[Vec<AshoreNow>],
) -> RunCounts {
    let truth = world.umpire();
    let side_of_ship = |ship: &ShipId| truth.ships.get(ship).map(|s| s.side);
    let types = &world.ref_data().aircraft_types;

    let mut hits_on: BTreeMap<ShipId, [u64; 3]> = BTreeMap::new();
    // [side][gun, torpedo] -> (shots, hits)
    let mut fire = [[(Fixed::ZERO, 0u64); 2]; 2];
    // The shots each ship fired in surface fights: [gun, torpedo].
    let mut shots_by: BTreeMap<ShipId, [Fixed; 2]> = BTreeMap::new();
    let mut losses: BTreeMap<AirGroupId, AirLoss> = BTreeMap::new();
    let mut claims = [[0u64; 4]; 2];
    // Men lost by side (Japanese, Allied) and cause: fight, unfed, with a
    // ship, to fire. Shells fired in bombardments by side.
    let mut men_lost = [[0u64; 5]; 2];
    // The same by day: [Japanese, Allied].
    let mut men_lost_day: BTreeMap<u32, [u64; 2]> = BTreeMap::new();
    let mut men_lost_hex: BTreeMap<(u32, i32, i32), [u64; 2]> = BTreeMap::new();
    let mut airfields_built = Vec::new();
    let mut arrivals_delivered = Vec::new();
    let mut shells = [Fixed::ZERO; 2];
    let mut attacks = Vec::new();
    let mut escorts = Vec::new();
    // The strike launches, each with its place (a ship or a base) for the
    // grouping into raids, and what the log later says of the raid.
    let mut launches: Vec<(LaunchOut, Place)> = Vec::new();
    let mut found_nothing: BTreeSet<(u32, &'static str, u32)> = BTreeSet::new();
    // The force named by an `AntiAircraftFire`, by (day, pulse, raid's first group).
    let mut fire_on: BTreeMap<(u32, &'static str, u32), u32> = BTreeMap::new();
    // The force named by an `AirAttack`, by (day, pulse, attacking group).
    let mut attacked: BTreeMap<(u32, &'static str, u32), u32> = BTreeMap::new();
    // Where each group is: where it started, or where it formed.
    let mut place_of_group: BTreeMap<AirGroupId, Place> = initial
        .air_groups
        .values()
        .filter_map(|group| place_of(group.location).map(|place| (group.id, place)))
        .collect();
    let mut base_changes = Vec::new();
    let mut broke_off = Vec::new();
    let mut fights = Vec::new();
    let mut supply: BTreeMap<BaseId, SupplyTotals> = BTreeMap::new();
    let mut formed_from: BTreeMap<AirGroupId, AirGroupId> = BTreeMap::new();
    // Fights not yet ended, by the `EngagementBegun` event that the fight's
    // sighting rolls and salvos cite as a cause. The force a ship is in is
    // taken from the start and from `ShipsDetached`; a ship that sinks stays
    // in the map, so a salvo at it is still tied to its force.
    let mut open_fights: BTreeMap<EventId, OpenFight> = BTreeMap::new();
    let mut force_of = initial_force_of(initial);

    fn loss(losses: &mut BTreeMap<AirGroupId, AirLoss>, group: AirGroupId) -> &mut AirLoss {
        losses.entry(group).or_insert_with(|| AirLoss {
            air_group: group.raw(),
            ..AirLoss::default()
        })
    }
    let slot = |side: Side| SIDES.iter().position(|s| *s == side).expect("a side");

    // The fight an event belongs to: the open one it cites as a cause.
    fn fight_of<'a>(
        open: &'a mut BTreeMap<EventId, OpenFight>,
        causes: &[Cause],
    ) -> Option<&'a mut OpenFight> {
        let id = causes.iter().find_map(|cause| match cause {
            Cause::Event(id) if open.contains_key(id) => Some(*id),
            _ => None,
        })?;
        open.get_mut(&id)
    }

    for event in world.events().iter() {
        match &event.kind {
            EventKind::EngagementBegun { a, b, .. } => {
                open_fights.insert(
                    event.id,
                    OpenFight {
                        a: *a,
                        b: *b,
                        facts: BTreeMap::new(),
                    },
                );
            }
            EventKind::SightingRoll {
                round,
                task_force,
                sighted: true,
                ..
            } => {
                if let Some(fight) = fight_of(&mut open_fights, &event.causes) {
                    let facts = fight.facts.entry(*task_force).or_default();
                    facts.roll_round = Some(facts.roll_round.map_or(*round, |old| old.min(*round)));
                }
            }
            EventKind::ShipsDetached {
                new_force,
                ships,
                escorts,
                ..
            } => {
                for ship in ships.iter().chain(escorts) {
                    force_of.insert(*ship, *new_force);
                }
            }
            // Decision 0111: a force formed from ships in port, joined to
            // another, or stood down, so that its ships are in no force.
            EventKind::TaskForceFormed {
                task_force, ships, ..
            } => {
                for ship in ships {
                    force_of.insert(*ship, *task_force);
                }
            }
            EventKind::TaskForceJoined { into, ships, .. } => {
                for ship in ships {
                    force_of.insert(*ship, *into);
                }
            }
            EventKind::TaskForceStoodDownInPort { ships, .. } => {
                for ship in ships {
                    force_of.remove(ship);
                }
            }
            EventKind::Salvo {
                firer,
                target,
                weapon,
                shots,
                hits,
                round,
                ..
            } => {
                if let (Some(fight), Some(force)) = (
                    fight_of(&mut open_fights, &event.causes),
                    force_of.get(target),
                ) {
                    fight
                        .facts
                        .entry(*force)
                        .or_default()
                        .fired_on
                        .insert(*round);
                }
                let hits = u64::from(*hits);
                let column = match weapon {
                    Weapon::Torpedo => 1,
                    _ => 0,
                };
                if hits > 0 {
                    hits_on.entry(*target).or_default()[column] += hits;
                }
                shots_by.entry(*firer).or_insert([Fixed::ZERO; 2])[column] += *shots;
                if let Some(side) = side_of_ship(firer) {
                    let cell = &mut fire[slot(side)][column];
                    cell.0 += *shots;
                    cell.1 += hits;
                }
            }
            EventKind::StrikeLaunched {
                air_group,
                hex,
                aircraft,
                ..
            } => launches.push((
                LaunchOut {
                    day: event.day,
                    pulse: pulse_name(event.pulse),
                    air_group: air_group.raw(),
                    aircraft: *aircraft,
                    hex: [hex.q, hex.r],
                    target_kind: "ship",
                    found_nothing: false,
                    task_force: None,
                    base: None,
                },
                place_of_group
                    .get(air_group)
                    .copied()
                    .expect("a group that launches has a place"),
            )),
            EventKind::BaseStrikeLaunched {
                air_group,
                base,
                hex,
                aircraft,
                ..
            } => launches.push((
                LaunchOut {
                    day: event.day,
                    pulse: pulse_name(event.pulse),
                    air_group: air_group.raw(),
                    aircraft: *aircraft,
                    hex: [hex.q, hex.r],
                    target_kind: "base",
                    found_nothing: false,
                    task_force: None,
                    base: Some(base.raw()),
                },
                place_of_group
                    .get(air_group)
                    .copied()
                    .expect("a group that launches has a place"),
            )),
            EventKind::StrikeFoundNothing { air_group, .. } => {
                found_nothing.insert((event.day, pulse_name(event.pulse), air_group.raw()));
            }
            EventKind::AntiAircraftFire {
                task_force,
                air_group,
                ..
            } => {
                fire_on.insert(
                    (event.day, pulse_name(event.pulse), air_group.raw()),
                    task_force.raw(),
                );
            }
            EventKind::AirAttack {
                air_group,
                task_force,
                ship,
                weapon,
                shots,
                hits,
                ..
            } => {
                attacked.insert(
                    (event.day, pulse_name(event.pulse), air_group.raw()),
                    task_force.raw(),
                );
                let hits = u64::from(*hits);
                let (column, name) = match weapon {
                    Weapon::Gun => (0, "gun"),
                    Weapon::Torpedo => (1, "torpedo"),
                    Weapon::Bomb => (2, "bomb"),
                };
                if hits > 0 {
                    hits_on.entry(*ship).or_default()[column] += hits;
                }
                attacks.push(AttackOut {
                    day: event.day,
                    pulse: pulse_name(event.pulse),
                    air_group: air_group.raw(),
                    target_kind: "ship",
                    target: ship.raw(),
                    weapon: Some(name),
                    aircraft: shots.trunc().unsigned_abs(),
                });
            }
            EventKind::BaseAttacked {
                air_group,
                base,
                shots,
                ..
            } => attacks.push(AttackOut {
                day: event.day,
                pulse: pulse_name(event.pulse),
                air_group: air_group.raw(),
                target_kind: "base",
                target: base.raw(),
                weapon: None,
                aircraft: shots.trunc().unsigned_abs(),
            }),
            EventKind::EscortsSent {
                air_group,
                with_air_group,
                aircraft,
            } => escorts.push(EscortOut {
                day: event.day,
                pulse: pulse_name(event.pulse),
                air_group: air_group.raw(),
                with_air_group: with_air_group.raw(),
                aircraft: *aircraft,
            }),
            EventKind::AircraftLost {
                air_group,
                aircraft,
                ..
            } => loss(&mut losses, *air_group).shot_down += u64::from(*aircraft),
            EventKind::AircraftDestroyedOnGround {
                air_group,
                aircraft,
                ..
            } => loss(&mut losses, *air_group).destroyed_on_ground += u64::from(*aircraft),
            EventKind::DamagedAircraftDestroyedOnGround {
                air_group,
                aircraft,
                ..
            } => loss(&mut losses, *air_group).damaged_destroyed_on_ground += u64::from(*aircraft),
            EventKind::AirGroupLost {
                air_group,
                aircraft,
                ..
            } => loss(&mut losses, *air_group).lost_with_ship += u64::from(*aircraft),
            EventKind::AircraftWorn {
                air_group,
                written_off,
                ..
            } => loss(&mut losses, *air_group).worn_out += u64::from(*written_off),
            // Damaged aircraft left behind by a rebase are lost for good as
            // aircraft written off by wear are, and counted with them
            // (decision 0091, 5).
            EventKind::AircraftWrittenOff {
                air_group,
                aircraft,
                ..
            } => loss(&mut losses, *air_group).worn_out += u64::from(*aircraft),
            EventKind::AircraftDitched {
                air_group, ditched, ..
            } => loss(&mut losses, *air_group).ditched_fuel += u64::from(*ditched),
            EventKind::AircraftDitchedNoDeck {
                air_group,
                aircraft,
                ..
            } => loss(&mut losses, *air_group).ditched_no_deck += u64::from(*aircraft),
            EventKind::PilotsLost {
                air_group, lost, ..
            } => loss(&mut losses, *air_group).pilots_lost += u64::from(*lost),
            EventKind::AircraftLandedElsewhere {
                from,
                to,
                at,
                formed,
                ..
            } if *formed => {
                formed_from.insert(*to, *from);
                if let Some(place) = place_of(*at) {
                    place_of_group.insert(*to, place);
                }
            }
            EventKind::MenLostInFight {
                unit, lost, hex, ..
            } => {
                if let Some(u) = truth.land_units.get(unit) {
                    men_lost_hex.entry((event.day, hex.q, hex.r)).or_default()[slot(u.side)] +=
                        u64::from(*lost);
                    men_lost[slot(u.side)][0] += u64::from(*lost);
                    men_lost_day.entry(event.day).or_default()[slot(u.side)] += u64::from(*lost);
                }
            }
            EventKind::MenLostUnfed {
                unit, lost, hex, ..
            } => {
                if let Some(u) = truth.land_units.get(unit) {
                    men_lost_hex.entry((event.day, hex.q, hex.r)).or_default()[slot(u.side)] +=
                        u64::from(*lost);
                    men_lost[slot(u.side)][1] += u64::from(*lost);
                    men_lost_day.entry(event.day).or_default()[slot(u.side)] += u64::from(*lost);
                }
            }
            EventKind::MenLostWithShip { unit, men, .. } => {
                if let Some(u) = truth.land_units.get(unit) {
                    men_lost[slot(u.side)][2] += u64::from(*men);
                    men_lost_day.entry(event.day).or_default()[slot(u.side)] += u64::from(*men);
                }
            }
            EventKind::MenLostToFire {
                unit, lost, hex, ..
            } => {
                if let Some(u) = truth.land_units.get(unit) {
                    men_lost_hex.entry((event.day, hex.q, hex.r)).or_default()[slot(u.side)] +=
                        u64::from(*lost);
                    men_lost[slot(u.side)][3] += u64::from(*lost);
                    men_lost_day.entry(event.day).or_default()[slot(u.side)] += u64::from(*lost);
                }
            }
            EventKind::UnitSurrendered { side, men, hex, .. } => {
                men_lost_hex.entry((event.day, hex.q, hex.r)).or_default()[slot(*side)] +=
                    u64::from(*men);
                men_lost[slot(*side)][4] += u64::from(*men);
                men_lost_day.entry(event.day).or_default()[slot(*side)] += u64::from(*men);
            }
            EventKind::AirfieldBuilt { base, .. } => airfields_built.push(AirfieldBuiltOut {
                day: event.day,
                base: base.raw(),
            }),
            EventKind::AircraftArrived {
                air_group,
                aircraft,
                ..
            } => arrivals_delivered.push(ArrivalOut {
                day: event.day,
                air_group: air_group.raw(),
                aircraft: *aircraft,
            }),
            EventKind::BombardmentFire {
                ship,
                shells: fired,
                ..
            } => {
                if let Some(side) = side_of_ship(ship) {
                    shells[slot(side)] += *fired;
                }
            }
            EventKind::BaseChangedSide { base, from, to, .. } => base_changes.push(BaseChangeOut {
                day: event.day,
                pulse: pulse_name(event.pulse),
                base: base.raw(),
                from: side_name(*from),
                to: side_name(*to),
            }),
            EventKind::ClaimReceived {
                side,
                claimed_sunk,
                claimed_hits,
                claimed_shot_down,
                claimed_on_ground,
                ..
            } => {
                let cell = &mut claims[slot(*side)];
                cell[0] += u64::from(*claimed_sunk);
                cell[1] += u64::from(*claimed_hits);
                cell[2] += u64::from(*claimed_shot_down);
                cell[3] += u64::from(*claimed_on_ground);
            }
            EventKind::ForceBrokeOff {
                round, task_force, ..
            } => {
                let side = truth
                    .task_forces
                    .get(task_force)
                    .or_else(|| initial.task_forces.get(task_force))
                    .map(|force| side_name(force.side))
                    .unwrap_or_default();
                broke_off.push(BrokeOff {
                    day: event.day,
                    pulse: pulse_name(event.pulse),
                    task_force: task_force.raw(),
                    side,
                    round: *round,
                });
            }
            EventKind::EngagementEnded { round, a, b, .. } => {
                // The fights of a pulse are held one after another, so one
                // open fight has this pair.
                let begun = open_fights
                    .iter()
                    .rev()
                    .find(|(_, fight)| fight.a == *a && fight.b == *b)
                    .map(|(id, _)| *id);
                let fight = begun
                    .and_then(|id| open_fights.remove(&id))
                    .expect("an engagement ends a fight that began");
                let [low, high] = if a <= b { [*a, *b] } else { [*b, *a] };
                let facts = [low, high].map(|id| fight.facts.get(&id).cloned().unwrap_or_default());
                let (first, surprised) = sighting_record(*round, &facts);
                let sides = [low, high].map(|id| truth.task_forces[&id].side);
                fights.push(FightOut {
                    day: event.day,
                    pulse: pulse_name(event.pulse),
                    rounds: *round,
                    sighted_first: sighted_first(sides, first),
                    forces: [low, high]
                        .iter()
                        .enumerate()
                        .map(|(index, id)| FightForceOut {
                            task_force: id.raw(),
                            side: side_name(sides[index]),
                            first_sighted_round: first[index],
                            rounds_surprised: surprised[index],
                        })
                        .collect(),
                });
            }
            EventKind::BaseSupplySpent {
                base,
                reason,
                aircraft,
                paid_t,
                ..
            } => {
                let totals = supply.entry(*base).or_default();
                match reason {
                    SupplyUse::Sorties => {
                        totals.sortie_aircraft += u64::from(*aircraft);
                        totals.sorties += *paid_t;
                    }
                    SupplyUse::Upkeep => totals.upkeep += *paid_t,
                    SupplyUse::Repairs => totals.repairs += *paid_t,
                    // The men's supply is its own thing, not aircraft
                    // upkeep, and no batch records it (decision 0066).
                    SupplyUse::Men => {}
                    // What a marching unit took with it (decision 0094) is
                    // not aircraft upkeep either.
                    SupplyUse::March => {}
                    // What a fight ashore cost (decision 0209) is not
                    // aircraft upkeep either.
                    SupplyUse::Fight => {}
                }
            }
            // Nothing is meant for each of these kinds, and none is taken by default:
            // a new kind of event must be decided here, in an arm above or in this one.
            EventKind::OrderAccepted { .. }
            | EventKind::OrderRejected { .. }
            | EventKind::TaskForceSteamed { .. }
            | EventKind::FuelBurned { .. }
            | EventKind::TaskForceArrived { .. }
            | EventKind::TaskForceOutOfFuel { .. }
            | EventKind::CargoLoaded { .. }
            | EventKind::CargoUnloaded { .. }
            | EventKind::LoadingComplete { .. }
            | EventKind::UnloadingComplete { .. }
            | EventKind::SearchFlown { .. }
            | EventKind::ReconnaissanceFlown { .. }
            | EventKind::SearchAttempt { .. }
            | EventKind::ReportReceived { .. }
            | EventKind::ReportSent { .. }
            | EventKind::StateReportLate { .. }
            | EventKind::StateReportLost { .. }
            | EventKind::BuiltFromPicture { .. }
            | EventKind::ContactAged { .. }
            | EventKind::ContactDropped { .. }
            | EventKind::SightingRoll { .. }
            | EventKind::ForceSurprised { .. }
            | EventKind::ShipDamaged { .. }
            | EventKind::ShipSunk { .. }
            | EventKind::AircraftFireRoll { .. }
            | EventKind::AircraftFireFought { .. }
            | EventKind::ForceBecameAlert { .. }
            | EventKind::ForceSlippedAway { .. }
            | EventKind::ForcesPassedUnseen { .. }
            | EventKind::SystemHit { .. }
            | EventKind::ForceRetired { .. }
            | EventKind::ForceAlertedByContact { .. }
            | EventKind::ForceStoodDown { .. }
            | EventKind::AlarmRoll { .. }
            | EventKind::AircraftRepaired { .. }
            | EventKind::AirFight { .. }
            | EventKind::ReplacementsReceived { .. }
            | EventKind::ContactNotThere { .. }
            | EventKind::BaseAntiAircraftFire { .. }
            | EventKind::BaseSupplyDestroyed { .. }
            | EventKind::AirGroupFatigue { .. }
            | EventKind::AirGroupStoodDown { .. }
            | EventKind::AirGroupReturned { .. }
            | EventKind::TaskForceFatigue { .. }
            | EventKind::TaskForceTurnedBack { .. }
            | EventKind::ShipRefuelled { .. }
            | EventKind::AircraftLandedElsewhere { .. }
            | EventKind::BaseAtDayEnd { .. }
            | EventKind::ShipRepaired { .. }
            | EventKind::ForceLeftForYard { .. }
            | EventKind::ForceReturnedFromYard { .. }
            | EventKind::MenEmbarked { .. }
            | EventKind::MenLanded { .. }
            | EventKind::BaseFormed { .. }
            | EventKind::UnitDivided { .. }
            | EventKind::MenFed { .. }
            | EventKind::LandUnitDestroyed { .. }
            | EventKind::UnitLoadingComplete { .. }
            | EventKind::AirGroupRebased { .. }
            | EventKind::FedShareRestored { .. }
            | EventKind::GroundFight { .. }
            | EventKind::GroundFire { .. }
            | EventKind::LandUnitFatigue { .. }
            | EventKind::LandUnitBackToDefend { .. }
            | EventKind::SideBeatenAshore { .. }
            | EventKind::AirGroupLostWithBase { .. }
            | EventKind::ShipLostWithBase { .. }
            | EventKind::HomePortLost { .. }
            | EventKind::StrikeMissionCleared { .. }
            | EventKind::ShoreBombardment { .. }
            | EventKind::GroundReportReceived { .. }
            | EventKind::GroundFoundEmpty { .. }
            | EventKind::BaseFound { .. }
            | EventKind::MarchDay { .. }
            | EventKind::MarchBaseFormed { .. }
            | EventKind::MarchArrived { .. }
            | EventKind::MarchStopped { .. }
            | EventKind::TaskForceHalted { .. }
            | EventKind::TaskForceSteamedOn { .. }
            | EventKind::LoadingGained { .. }
            | EventKind::LoadingLost { .. }
            | EventKind::RehearsalGained { .. }
            | EventKind::RehearsalLost { .. }
            | EventKind::LeftRoster { .. }
            | EventKind::PreparationShared { .. }
            | EventKind::TrainingDay { .. }
            | EventKind::FightDayCounted { .. }
            | EventKind::ExperienceRaised { .. }
            | EventKind::UnitWorked { .. }
            | EventKind::AirfieldDamaged { .. }
            | EventKind::ArrivalWaiting { .. }
            | EventKind::ForceEntered { .. }
            | EventKind::UnitEntered { .. }
            | EventKind::SubmarineEntered { .. }
            | EventKind::SubmarineSteamed { .. }
            | EventKind::SubmarineOnStation { .. }
            | EventKind::SubmarineLeftForHome { .. }
            | EventKind::SubmarineReachedHome { .. }
            | EventKind::SubmarineAttackChance { .. }
            | EventKind::SubmarineSalvo { .. }
            | EventKind::SubmarineHunted { .. }
            | EventKind::SubmarineSearchAttempt { .. }
            | EventKind::SubmarineAttackedFromAir { .. }
            | EventKind::SubmarineSunk { .. }
            | EventKind::SubmarineReported { .. }
            | EventKind::SubmarineReportDropped { .. }
            | EventKind::SubmarineOrderedToStation { .. }
            | EventKind::SuspectedWatersTold { .. }
            | EventKind::EntryWaiting { .. }
            | EventKind::StockReceived { .. }
            | EventKind::MenJoined { .. }
            | EventKind::AirfieldMended { .. }
            | EventKind::UnitFellBack { .. }
            | EventKind::MenSurrenderedAshore { .. }
            | EventKind::GroundAttackFailed { .. }
            | EventKind::SpentUnitFellBack { .. }
            | EventKind::FieldworksChanged { .. }
            | EventKind::DefencesWorn { .. }
            | EventKind::LoadBelowReserve { .. }
            | EventKind::RefuellingHeldAtReserve { .. }
            | EventKind::LoadHeldAtReserve { .. }
            | EventKind::CommandTaken { .. }
            | EventKind::CommandRefused { .. }
            | EventKind::PlanDrafted { .. }
            | EventKind::PlanStateChanged { .. }
            | EventKind::PlanAmended { .. }
            | EventKind::StaffReason { .. }
            | EventKind::HeldByOrder { .. }
            | EventKind::StaffNotice { .. }
            | EventKind::InterruptFired { .. }
            | EventKind::IntentFormed { .. }
            | EventKind::IntentWithdrawn { .. }
            | EventKind::StationKept { .. }
            | EventKind::ChargeLost { .. }
            | EventKind::MeetingNotHeld { .. }
            | EventKind::ShipRearmed { .. }
            | EventKind::ShipFuelledAtSea { .. }
            | EventKind::FuellingBrokenOff { .. }
            | EventKind::FuelOrderEnded { .. }
            | EventKind::RationsLanded { .. }
            | EventKind::HungerNightsChanged { .. }
            | EventKind::FightSupplyCharged { .. }
            | EventKind::BaseAmmunitionSpent { .. }
            | EventKind::AmmunitionLanded { .. } => {}
        }
    }

    // The raids: the ship strikes launched in one pulse from one place at one
    // hex (docs/rules/05, Raids). A raid that found nothing meets no force. A
    // raid that did is named by the guns that fired at its first (lowest)
    // group, or else by an attack of any group in it; if every bomber was
    // shot down before the guns fired, no event names it and it stays null.
    let mut raid_first: BTreeMap<(u32, &'static str, Place, [i32; 2]), u32> = BTreeMap::new();
    for (launch, place) in &launches {
        if launch.target_kind == "ship" {
            let first = raid_first
                .entry((launch.day, launch.pulse, *place, launch.hex))
                .or_insert(launch.air_group);
            *first = (*first).min(launch.air_group);
        }
    }
    let mut raid_force: BTreeMap<(u32, &'static str, Place, [i32; 2]), u32> = BTreeMap::new();
    for (launch, place) in &launches {
        let key = (launch.day, launch.pulse, *place, launch.hex);
        if launch.target_kind != "ship" || raid_force.contains_key(&key) {
            continue;
        }
        let first = raid_first[&key];
        let named = fire_on
            .get(&(launch.day, launch.pulse, first))
            .copied()
            .or_else(|| {
                launches
                    .iter()
                    .filter(|(other, other_place)| {
                        other.target_kind == "ship"
                            && (other.day, other.pulse, *other_place, other.hex) == key
                    })
                    .find_map(|(other, _)| {
                        attacked
                            .get(&(other.day, other.pulse, other.air_group))
                            .copied()
                    })
            });
        if let Some(force) = named {
            raid_force.insert(key, force);
        }
    }
    let launches: Vec<LaunchOut> = launches
        .into_iter()
        .map(|(mut launch, place)| {
            if launch.target_kind == "ship" {
                launch.found_nothing =
                    found_nothing.contains(&(launch.day, launch.pulse, launch.air_group));
                if !launch.found_nothing {
                    launch.task_force = raid_force
                        .get(&(launch.day, launch.pulse, place, launch.hex))
                        .copied();
                }
            }
            launch
        })
        .collect();

    // Systems out, for ships afloat or in port at the end.
    let mut systems_out = Vec::new();
    for ship in truth.ships.values() {
        if ship.location == ShipLocation::Sunk {
            continue;
        }
        for system in ShipSystem::ALL {
            if ship.systems.get(system) == SystemState::Out {
                systems_out.push(SystemOut {
                    ship: ship.id.raw(),
                    system: system_name(system),
                });
            }
        }
    }

    // Aircraft ready at the end of each day, for every group that ever
    // existed in the run.
    let mut ready = Vec::new();
    for id in truth.air_groups.keys() {
        ready.push(ReadyRow {
            air_group: id.raw(),
            first_day: 1,
            by_day: ready_by_day
                .iter()
                .map(|day| day.get(id).copied().unwrap_or(0))
                .collect(),
        });
    }

    let formed_groups = truth
        .air_groups
        .values()
        // Formed in play: neither in the state at the start nor held apart at
        // the start (decision 0195): a group that enters was not formed.
        .filter(|group| {
            !initial.air_groups.contains_key(&group.id)
                && !initial
                    .entering
                    .values()
                    .any(|entry| entry.air_groups.contains_key(&group.id))
        })
        .map(|group| FormedGroup {
            id: group.id.raw(),
            name: group.name.clone(),
            side: side_name(group.side),
            aircraft_type: types[&group.aircraft_type].name.clone(),
            from: formed_from.get(&group.id).map_or(0, |from| from.raw()),
        })
        .collect();

    let weapon_fire = |cell: (Fixed, u64)| WeaponFire {
        shots: cell.0.to_string(),
        hits: cell.1,
    };
    let side_fire = |index: usize| SideFire {
        gun: weapon_fire(fire[index][0]),
        torpedo: weapon_fire(fire[index][1]),
    };
    let side_claims = |index: usize| SideClaims {
        sunk: claims[index][0],
        hits: claims[index][1],
        shot_down: claims[index][2],
        on_ground: claims[index][3],
    };

    RunCounts {
        hits_on: hits_on
            .into_iter()
            .map(|(ship, [gun, torpedo, bomb])| HitsOn {
                ship: ship.raw(),
                gun,
                torpedo,
                bomb,
            })
            .collect(),
        fire: Fire {
            japanese: side_fire(0),
            allied: side_fire(1),
        },
        shots_by: shots_by
            .into_iter()
            .map(|(ship, [gun, torpedo])| ShotsBy {
                ship: ship.raw(),
                gun: gun.to_string(),
                torpedo: torpedo.to_string(),
            })
            .collect(),
        systems_out,
        // A group that lost nothing has no row. An event can count nothing
        // (a fuel roll in which no aircraft ditched), and makes no row.
        air_losses: losses
            .into_values()
            .filter(|row| {
                row.shot_down
                    + row.destroyed_on_ground
                    + row.damaged_destroyed_on_ground
                    + row.lost_with_ship
                    + row.worn_out
                    + row.ditched_fuel
                    + row.ditched_no_deck
                    + row.pilots_lost
                    > 0
            })
            .collect(),
        ready,
        claims: Claims {
            japanese: side_claims(0),
            allied: side_claims(1),
        },
        attacks,
        escorts,
        launches,
        broke_off,
        fights,
        supply: supply
            .into_iter()
            .map(|(base, totals)| SupplyOut {
                base: base.raw(),
                sortie_aircraft: totals.sortie_aircraft,
                sorties_t: totals.sorties.to_string(),
                upkeep_t: totals.upkeep.to_string(),
                repairs_t: totals.repairs.to_string(),
            })
            .collect(),
        formed_groups,
        base_changes,
        men_lost: men_lost.iter().flatten().any(|n| *n > 0).then(|| {
            let by_cause = |index: usize| MenLostByCause {
                fight: men_lost[index][0],
                unfed: men_lost[index][1],
                lost_with_ship: men_lost[index][2],
                fire: men_lost[index][3],
                surrendered: men_lost[index][4],
            };
            MenLostBySide {
                japanese: by_cause(0),
                allied: by_cause(1),
            }
        }),
        bombardment_shells: shells
            .iter()
            .any(|n| !n.is_zero())
            .then(|| BombardmentShells {
                japanese: shells[0].to_string(),
                allied: shells[1].to_string(),
            }),
        men_lost_by_day: men_lost_day
            .into_iter()
            .filter(|(_, lost)| lost.iter().any(|n| *n > 0))
            .map(|(day, lost)| MenLostDay {
                day,
                japanese: lost[0],
                allied: lost[1],
            })
            .collect(),
        men_lost_ashore_by_day: men_lost_hex
            .into_iter()
            .filter(|(_, lost)| lost.iter().any(|n| *n > 0))
            .map(|((day, q, r), lost)| MenLostAshoreDay {
                day,
                q,
                r,
                japanese: lost[0],
                allied: lost[1],
            })
            .collect(),
        airfields_built,
        arrivals_delivered,
        ashore_by_day: ashore_by_day
            .iter()
            .enumerate()
            .flat_map(|(index, day)| {
                day.iter().map(move |row| AshoreOut {
                    day: index as u32 + 1,
                    side: side_name(row.side),
                    q: row.hex.0,
                    r: row.hex.1,
                    men: row.men,
                    supply_t: row.supply_t.to_string(),
                })
            })
            .collect(),
        refusals: refusals(world),
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    /// The sighting record of a fight, from its facts (the architect's made
    /// cases, A to F; the same text is in `tests/batch.rs`). X is task force
    /// 1, Japanese; Y is task force 2, Allied.
    ///
    /// A. Both roll and sight in round 1; 3 rounds. "both"; X first 1,
    ///    surprised 0; Y first 1, surprised 0.
    /// B. Neither sights by roll and nobody fires; 6 rounds. "neither"; both
    ///    first null, surprised 0.
    /// C. X sights by roll in round 2 and fires on Y in rounds 2, 3 and 4; Y
    ///    never sights by roll; 4 rounds. X first 2, Y first 3. "japanese".
    ///    Y surprised 1 (round 2); X surprised 0. In round 1 neither had
    ///    sighted, so nobody was surprised.
    /// D. X sights by roll in round 1 and never fires (it has no shots); Y
    ///    fails in rounds 1 and 2 and sights by roll in round 3; 3 rounds.
    ///    "japanese"; X first 1, surprised 0; Y first 3, surprised 2.
    /// E. Y sights by roll in round 1 and never fires; X sights by roll in
    ///    round 3; 4 rounds. "allied"; Y first 1, surprised 0; X first 3,
    ///    surprised 2.
    /// F. X sights by roll in round 1 and fires on Y in round 1; the fight
    ///    ends in round 1. "japanese"; X first 1, surprised 0; Y first null,
    ///    surprised 1.
    #[test]
    fn the_sighting_record_of_the_architects_six_cases() {
        let roll = |round: u32| ForceFacts {
            roll_round: Some(round),
            fired_on: BTreeSet::new(),
        };
        let none = ForceFacts::default;
        let fired = |rounds: &[u32]| ForceFacts {
            roll_round: None,
            fired_on: rounds.iter().copied().collect(),
        };
        let sides = [Side::Japanese, Side::Allied];
        // (rounds, [X, Y], who, first, surprised)
        type Case = (
            u32,
            [ForceFacts; 2],
            &'static str,
            [Option<u32>; 2],
            [u32; 2],
        );
        let cases: [Case; 6] = [
            (3, [roll(1), roll(1)], "both", [Some(1), Some(1)], [0, 0]),
            (6, [none(), none()], "neither", [None, None], [0, 0]),
            (
                4,
                [roll(2), fired(&[2, 3, 4])],
                "japanese",
                [Some(2), Some(3)],
                [0, 1],
            ),
            (
                3,
                [roll(1), roll(3)],
                "japanese",
                [Some(1), Some(3)],
                [0, 2],
            ),
            (4, [roll(3), roll(1)], "allied", [Some(3), Some(1)], [2, 0]),
            (
                1,
                [
                    roll(1),
                    ForceFacts {
                        roll_round: None,
                        fired_on: BTreeSet::from([1]),
                    },
                ],
                "japanese",
                [Some(1), None],
                [0, 1],
            ),
        ];
        for (index, (rounds, facts, who, first, surprised)) in cases.into_iter().enumerate() {
            let (got_first, got_surprised) = sighting_record(rounds, &facts);
            assert_eq!(got_first, first, "case {index}: first rounds");
            assert_eq!(got_surprised, surprised, "case {index}: rounds surprised");
            assert_eq!(sighted_first(sides, got_first), who, "case {index}: who");
        }
    }
}
