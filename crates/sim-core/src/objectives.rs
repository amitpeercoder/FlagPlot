//! Objectives and results (decision 0054).
//!
//! A scenario may give each side a mission and objectives. An objective is a
//! count of something the engine already records, read at the end of the
//! game, and the points one of it is worth. The result is a function of the
//! final truth and the event log. Nothing here is state: the objectives are
//! the scenario's fixed configuration, held by the world beside the
//! reference data, and are not in the state hash, because no rule reads
//! them or the result (decision 5). A replay gives the same result because
//! it gives the same truth and the same log.
//!
//! The work is in three steps, each a pure function:
//!
//! 1. [`Tally::from_truth`] counts what each side achieved, from the final
//!    truth and the event log.
//! 2. [`score`] turns the two sides' tallies into points by objective, a
//!    margin and a level. It takes plain counts, so the properties of the
//!    scale can be checked on made-up counts.
//! 3. [`known_progress`] counts the same objectives from what one side may
//!    know: its own units and the events it may see (decision 0047). It is
//!    given no truth, only a [`SideView`](crate::view::SideView) feeds it.
//!
//! Fixed point only, ordered collections only, no floats.
//!
//! # What is counted for each kind
//!
//! - `ships_sunk`: enemy ships whose location is sunk, by ship kind.
//! - `ships_crippled`: enemy ships not sunk (afloat, or in port) with
//!   propulsion out or the flight deck out, by ship kind. A degraded system
//!   does not count.
//! - `ships_out_of_action`: enemy ships not sunk, counted by the share of the
//!   scenario's horizon they are away (decision 0088). A ship's days out are
//!   her days of repair at the end (0 if she is at the yard, where the damage
//!   is what she left with) plus the days of repair she left with each time
//!   she left for a yard. Her share is the days out, at most the horizon,
//!   over the horizon; her points are her kind's points times her share.
//! - `submarines_sunk`: enemy submarines whose condition is sunk (decision
//!   0218, 32), points for each. A boat sent home scores nothing. The side
//!   that hunted is told nothing of the result, so its known progress is
//!   not observable.
//! - `aircraft_destroyed`: the aircraft of the enemy's air groups lost for
//!   good, from these events: `AircraftLost` (shot down, in the air),
//!   `AirGroupLost` (lost with a sunk ship, ready and damaged),
//!   `AircraftDestroyedOnGround` (ready), `DamagedAircraftDestroyedOnGround`
//!   (damaged), `AircraftWorn::written_off` and `AircraftDitched::ditched`
//!   (out of fuel on the way home, decision 5 of 0059: counted for the enemy
//!   though no one claims it), `AircraftDitchedNoDeck` (no deck, decision
//!   9 of 0059), `AircraftWrittenOff` (damaged aircraft left behind by a
//!   rebase, decision 0091, 5) and `AirGroupLostWithBase` (lost with a base
//!   that changed side, ready and damaged, decision 0090, 20). Aircraft that land elsewhere are not lost and
//!   are not counted. Not counted: `AircraftWorn`
//!   `worn` (damaged and repaired later, not lost), `PilotsLost` (pilots, not
//!   aircraft; the aircraft's own event counts the aircraft), `AircraftRepaired`
//!   and every event that adds aircraft.
//! - `cargo_landed`: the tons in the `CargoUnloaded` events of the side's
//!   own ships at the named base, less the tons in their `CargoLoaded`
//!   events there, supply and fuel together, never below nothing (decision
//!   0067). Cargo put ashore and taken off again was not landed.
//! - `base_open`: the days on which the named base ended the day with supply
//!   above zero and at least one ready aircraft of an air group at it, from
//!   the `BaseAtDayEnd` event of each day (decision 0067). With
//!   `closed = true`, the days on which it did not. The points are the
//!   objective's points times those days over the days resolved. A base
//!   that changed side is counted whoever held it (decision 0090, 27).
//! - `base_held`: the named base is the side's own at the end (decision
//!   0090, 25).
//! - `men_lost`: enemy men lost, by any cause, from these events:
//!   `MenLostWithShip`, `MenLostUnfed`, `MenLostInFight` (decision 0090,
//!   26), `MenLostToFire` (decision 0092, 20) and `UnitSurrendered`
//!   (decision 7 of 0104). The points are the objective's points for each 100 men, a part of
//!   100 scoring its part.
//! - `men_landed`: the men the side's own ships land in the hex of the named
//!   base and do not take off again (decision 0186). The count is kept unit
//!   by unit: for each land unit a number that starts at 0; reading the
//!   events in order, a `MenLanded` of the unit by a ship of the side in the
//!   base's hex raises it by the men, and a `MenEmbarked` of the unit by a
//!   ship of the side, in any hex, lowers it by the men and not below 0. The
//!   count is the sum over the units. The hex is the base's whoever holds the
//!   base, and men landed and then lost still count. The points are the
//!   objective's points for each 100 men, a part of 100 scoring its part, as
//!   for `men_lost`.

use core::fmt;
use std::collections::{BTreeMap, BTreeSet};

use crate::events::{base_is_open, EventKind, EventLog};
use crate::fixed::Fixed;
use crate::hex::Hex;
use crate::ids::{BaseId, LandUnitId, ShipId};
use crate::refdata::{RefData, ShipKind};
use crate::side_events::SideEvent;
use crate::state::{Ship, ShipLocation, ShipSystem, Side, SystemState, TruthState};

/// The points for each kind of ship. A kind not listed is worth nothing.
#[derive(Clone, PartialEq, Eq, Debug, Default)]
pub struct ShipPoints(pub BTreeMap<ShipKind, Fixed>);

impl ShipPoints {
    pub fn of(&self, kind: ShipKind) -> Fixed {
        self.0.get(&kind).copied().unwrap_or(Fixed::ZERO)
    }
}

/// One objective of one side.
#[derive(Clone, PartialEq, Eq, Debug)]
pub enum Objective {
    /// Enemy ships sunk, points for each kind of ship.
    ShipsSunk(ShipPoints),
    /// Enemy ships afloat at the end with propulsion or the flight deck out,
    /// points for each kind of ship.
    ShipsCrippled(ShipPoints),
    /// Enemy aircraft lost for good, points for one aircraft.
    AircraftDestroyed { points: Fixed },
    /// Tons of supply and fuel the side unloaded at a named base, points for
    /// one ton.
    CargoLanded { base: BaseId, points_per_t: Fixed },
    /// 1 if a named base has supply above zero and an aircraft ready at the
    /// end (`closed` false), or the opposite (`closed` true).
    BaseOpen {
        base: BaseId,
        closed: bool,
        points: Fixed,
    },
    /// Enemy ships not sunk, points for each kind of ship for one away for
    /// the whole horizon, times the share of the horizon she is away
    /// (decision 0088). Added at the end of the enum.
    ShipsOutOfAction(ShipPoints),
    /// The named base is the side's own at the end (decision 0090, 25).
    /// Added at the end of the enum.
    BaseHeld { base: BaseId, points: Fixed },
    /// Enemy men lost by any cause, points for each 100 men (decision 0090,
    /// 26). Added at the end of the enum.
    MenLost { points_per_100_men: Fixed },
    /// Men the side's ships land in the hex of a named base and do not take
    /// off again, points for each 100 men (decision 0186). Added at the end
    /// of the enum.
    MenLanded {
        base: BaseId,
        points_per_100_men: Fixed,
    },
    /// Enemy submarines sunk, points for each (decision 0218, 32). A boat
    /// sent home, damaged or for want of a salvo or on her leave day, scores
    /// nothing. Added at the end of the enum.
    SubmarinesSunk { points: Fixed },
}

impl Objective {
    /// The kind's name as the scenario file and the briefing write it.
    pub const fn name(&self) -> &'static str {
        match self {
            Objective::ShipsSunk(_) => "ships_sunk",
            Objective::ShipsCrippled(_) => "ships_crippled",
            Objective::AircraftDestroyed { .. } => "aircraft_destroyed",
            Objective::CargoLanded { .. } => "cargo_landed",
            Objective::BaseOpen { .. } => "base_open",
            Objective::ShipsOutOfAction(_) => "ships_out_of_action",
            Objective::BaseHeld { .. } => "base_held",
            Objective::MenLost { .. } => "men_lost",
            Objective::MenLanded { .. } => "men_landed",
            Objective::SubmarinesSunk { .. } => "submarines_sunk",
        }
    }

    /// The base the objective names, if it names one. Every kind is named
    /// here, with no catch-all, so that a kind added later is not left out
    /// of the check that its base exists (decision 0186, 19).
    pub const fn base(&self) -> Option<BaseId> {
        match self {
            Objective::CargoLanded { base, .. }
            | Objective::BaseOpen { base, .. }
            | Objective::BaseHeld { base, .. }
            | Objective::MenLanded { base, .. } => Some(*base),
            Objective::ShipsSunk(_)
            | Objective::ShipsCrippled(_)
            | Objective::AircraftDestroyed { .. }
            | Objective::ShipsOutOfAction(_)
            | Objective::MenLost { .. }
            | Objective::SubmarinesSunk { .. } => None,
        }
    }
}

/// A side's mission and objectives.
#[derive(Clone, PartialEq, Eq, Debug)]
pub struct SideObjectives {
    /// One or two sentences.
    pub mission: String,
    pub objectives: Vec<Objective>,
}

/// The margins that make a victory, rising and above zero.
#[derive(Clone, Copy, PartialEq, Eq, Debug)]
pub struct Levels {
    pub minor: Fixed,
    pub major: Fixed,
    pub decisive: Fixed,
}

impl Levels {
    /// `None` if the levels are not above zero and rising.
    pub fn new(minor: Fixed, major: Fixed, decisive: Fixed) -> Option<Levels> {
        (Fixed::ZERO < minor && minor < major && major < decisive).then_some(Levels {
            minor,
            major,
            decisive,
        })
    }
}

/// The scenario's objectives for both sides, with the levels and the note of
/// how the day went in history.
#[derive(Clone, PartialEq, Eq, Debug)]
pub struct Objectives {
    pub allied: SideObjectives,
    pub japanese: SideObjectives,
    pub levels: Levels,
    /// The days a result is judged over, at least 1: the scenario's days
    /// unless the scenario states a longer horizon (decision 0088).
    pub horizon_days: u32,
    /// Words, not a computed score (decision 9). Shown with the result.
    pub history: Option<String>,
    /// The scenario is one for play, with a scale of its own, and not one of
    /// record (decision 0187, 22): `for_play = true` in its `[objectives]`
    /// table. It changes no game; it changes the words over a result, the
    /// batch file's header, and `sim-cli validate` refuses it.
    pub for_play: bool,
    /// The number of the decision whose scale the objectives are, when the
    /// scenario states it (decision 0251, rule 11): `scale_decision = 251`
    /// in its `[objectives]` table. It changes no game and is not state; it
    /// changes the words over a result and, when stated, the batch file's
    /// header. The loader refuses it together with `for_play = true`.
    pub scale_decision: Option<u32>,
    /// The hex of each base an objective of either side names, so that a
    /// side can be told where an objective is when the base is not on its
    /// map (decision 0186, 17). Bases do not move. [`World::set_objectives`]
    /// fills it from the bases of the scenario and replaces what it held.
    ///
    /// [`World::set_objectives`]: crate::World::set_objectives
    pub base_hexes: BTreeMap<BaseId, Hex>,
}

impl Objectives {
    pub fn side(&self, side: Side) -> &SideObjectives {
        match side {
            Side::Allied => &self.allied,
            Side::Japanese => &self.japanese,
        }
    }

    /// Names of the bases the objectives refer to, for a loader to check.
    pub fn bases_named(&self) -> Vec<BaseId> {
        Side::ALL
            .into_iter()
            .flat_map(|side| {
                self.side(side)
                    .objectives
                    .iter()
                    .filter_map(Objective::base)
            })
            .collect()
    }
}

/// How far a side won or lost.
#[derive(Clone, Copy, PartialEq, Eq, PartialOrd, Ord, Debug)]
pub enum Level {
    Minor,
    Major,
    Decisive,
}

impl Level {
    pub const fn name(self) -> &'static str {
        match self {
            Level::Minor => "minor",
            Level::Major => "major",
            Level::Decisive => "decisive",
        }
    }
}

/// A side's result.
#[derive(Clone, Copy, PartialEq, Eq, Debug)]
pub enum Outcome {
    Victory(Level),
    Defeat(Level),
    Stalemate,
}

impl Outcome {
    /// The other side's result.
    pub const fn mirror(self) -> Outcome {
        match self {
            Outcome::Victory(level) => Outcome::Defeat(level),
            Outcome::Defeat(level) => Outcome::Victory(level),
            Outcome::Stalemate => Outcome::Stalemate,
        }
    }

    /// `decisive victory`, `minor defeat`, `stalemate` and so on.
    pub fn name(self) -> String {
        match self {
            Outcome::Victory(level) => format!("{} victory", level.name()),
            Outcome::Defeat(level) => format!("{} defeat", level.name()),
            Outcome::Stalemate => "stalemate".to_string(),
        }
    }
}

impl fmt::Display for Outcome {
    fn fmt(&self, f: &mut fmt::Formatter<'_>) -> fmt::Result {
        f.write_str(&self.name())
    }
}

/// The level of a margin (decision 4). A margin of at least a level is that
/// level, so a margin exactly equal to one is it and a margin just below is
/// the level under. A margin strictly between minus `minor` and `minor` is a
/// stalemate. A defeat is the victory of the other side at the same level.
pub fn outcome_of(margin: Fixed, levels: &Levels) -> Outcome {
    let size = if margin.is_negative() {
        Fixed::ZERO - margin
    } else {
        margin
    };
    let level = if size >= levels.decisive {
        Level::Decisive
    } else if size >= levels.major {
        Level::Major
    } else if size >= levels.minor {
        Level::Minor
    } else {
        return Outcome::Stalemate;
    };
    if margin.is_negative() {
        Outcome::Defeat(level)
    } else {
        Outcome::Victory(level)
    }
}

/// What one side achieved, counted from the truth and the event log.
#[derive(Clone, PartialEq, Eq, Debug, Default)]
pub struct Tally {
    /// Enemy ships sunk, by kind.
    pub sunk: BTreeMap<ShipKind, u32>,
    /// Enemy ships not sunk with propulsion or flight deck out, by kind.
    pub crippled: BTreeMap<ShipKind, u32>,
    /// Enemy aircraft lost for good.
    pub aircraft: u32,
    /// Tons unloaded by the side's ships less tons they loaded, by base.
    /// It can be below zero here; the score never is.
    pub cargo_t: BTreeMap<BaseId, Fixed>,
    /// For each base, the days counted and the days it ended open.
    pub base_days: BTreeMap<BaseId, BaseDays>,
    /// Enemy ships not sunk with days out above zero (decision 0088), in
    /// ship number order.
    pub out_of_action: BTreeMap<ShipId, OutOfAction>,
    /// The bases that are the side's own at the end (decision 0090, 25).
    pub bases_held: BTreeSet<BaseId>,
    /// Enemy men lost, by any cause (decision 0090, 26).
    pub men_lost: u32,
    /// Men the side's ships landed in each base's hex and did not take off
    /// again, counted unit by unit (decision 0186), by base.
    pub men_landed: BTreeMap<BaseId, u32>,
    /// Enemy submarines sunk (decision 0218, 32): boats of the other side
    /// with condition Sunk. A boat gone home scores nothing.
    pub submarines_sunk: u32,
}

/// The count of men landed (decision 0186, 15), kept unit by unit: for each
/// land unit and each hex, the men of the unit landed in the hex by the
/// side's ships, lowered by the men of the unit those ships embark in any
/// hex, never below 0. One is kept for each side; the caller gives it only
/// the events of that side's ships.
#[derive(Clone, PartialEq, Eq, Debug, Default)]
pub struct MenLandedCount {
    numbers: BTreeMap<(LandUnitId, Hex), u32>,
}

impl MenLandedCount {
    /// Men of `unit` landed in `hex`.
    pub fn landed(&mut self, unit: LandUnitId, hex: Hex, men: u32) {
        let number = self.numbers.entry((unit, hex)).or_insert(0);
        *number = number.saturating_add(men);
    }

    /// Men of `unit` embarked, in any hex: each of the unit's numbers falls
    /// by the men, and not below 0. A unit that has landed no one loses
    /// nothing.
    pub fn embarked(&mut self, unit: LandUnitId, men: u32) {
        for ((of, _), number) in self.numbers.iter_mut() {
            if *of == unit {
                *number = number.saturating_sub(men);
            }
        }
    }

    /// The count in `hex`: the sum of the units' numbers there.
    pub fn count(&self, hex: Hex) -> u32 {
        self.numbers
            .iter()
            .filter(|((_, at), _)| *at == hex)
            .fold(0u32, |sum, (_, men)| sum.saturating_add(*men))
    }
}

/// One enemy ship's time away (decision 0088).
#[derive(Clone, Copy, PartialEq, Eq, Debug)]
pub struct OutOfAction {
    pub kind: ShipKind,
    /// Her days of repair at the end; 0 if she is at the yard.
    pub at_end: u32,
    /// The days of repair she left for a yard with, summed over every time.
    pub left_with: u32,
}

impl OutOfAction {
    /// The days out: at the end and left with.
    pub const fn days_out(&self) -> u32 {
        self.at_end + self.left_with
    }
}

/// The days a base was counted at their end, and on how many it was open:
/// supply above zero and an aircraft ready (decision 0067).
#[derive(Clone, Copy, PartialEq, Eq, Debug, Default)]
pub struct BaseDays {
    pub days: u32,
    pub open: u32,
}

impl BaseDays {
    /// Adds one day's end.
    pub fn note(&mut self, supply_t: Fixed, aircraft_ready: u32) {
        self.days += 1;
        if base_is_open(supply_t, aircraft_ready) {
            self.open += 1;
        }
    }

    /// The days the base was as the objective wants it: open, or with
    /// `closed`, shut.
    pub fn as_wanted(self, closed: bool) -> u32 {
        if closed {
            self.days - self.open
        } else {
            self.open
        }
    }

    /// The points of a `base_open` objective: its points times the days as
    /// wanted over the days counted. Nothing before a day is counted.
    pub fn points(self, closed: bool, points: Fixed) -> Fixed {
        if self.days == 0 {
            return Fixed::ZERO;
        }
        points * i64::from(self.as_wanted(closed)) / Fixed::from_int(i64::from(self.days))
    }
}

/// The tons that count as landed: never below nothing.
fn landed(net_t: Fixed) -> Fixed {
    if net_t.is_negative() {
        Fixed::ZERO
    } else {
        net_t
    }
}

/// The tallies of both sides, from the final truth and the log.
pub fn tallies(truth: &TruthState, log: &EventLog, ref_data: &RefData) -> BTreeMap<Side, Tally> {
    let mut out: BTreeMap<Side, Tally> = Side::ALL
        .into_iter()
        .map(|side| (side, Tally::default()))
        .collect();

    // The days of repair each ship left for a yard with, over every
    // departure in the log (decision 0088).
    let left_for_yard = left_for_yard_with(log);

    // Men landed, unit by unit, for each side's ships (decision 0186).
    let mut men_landed: BTreeMap<Side, MenLandedCount> = BTreeMap::new();

    // Bases held at the end (decision 0090, 25).
    for base in truth.bases.values() {
        out.get_mut(&base.side)
            .expect("both sides")
            .bases_held
            .insert(base.id);
    }

    // Ships: a side's tally holds the enemy's losses.
    for ship in truth.ships.values() {
        let Some(kind) = ref_data.ship_classes.get(&ship.class).map(|c| c.kind) else {
            continue;
        };
        let taker = other(ship.side);
        let tally = out.get_mut(&taker).expect("both sides");
        if ship.location == ShipLocation::Sunk {
            *tally.sunk.entry(kind).or_insert(0) += 1;
        } else {
            if is_crippled(ship) {
                *tally.crippled.entry(kind).or_insert(0) += 1;
            }
            // Out of action (decision 0088). At the yard her damage is what
            // she left with, which the departure event holds: not twice.
            let at_end = match ship.location {
                ShipLocation::TaskForce(_) | ShipLocation::Port(_) => {
                    crate::repair::days_of_repair(ship, &ref_data.surface_combat)
                }
                _ => 0,
            };
            let left_with = left_for_yard.get(&ship.id).copied().unwrap_or(0);
            let line = OutOfAction {
                kind,
                at_end,
                left_with,
            };
            if line.days_out() > 0 {
                tally.out_of_action.insert(ship.id, line);
            }
        }
    }

    // Submarines: a side's tally holds the enemy boats sunk (decision 0218,
    // 32). A boat gone home is not counted.
    for boat in truth.submarines.values() {
        if boat.condition == crate::state::SubmarineCondition::Sunk {
            out.get_mut(&other(boat.side))
                .expect("both sides")
                .submarines_sunk += 1;
        }
    }

    // Aircraft and cargo, from the log.
    for event in log.iter() {
        match &event.kind {
            EventKind::AircraftLost {
                air_group,
                aircraft,
                ..
            }
            | EventKind::AirGroupLost {
                air_group,
                aircraft,
                ..
            }
            | EventKind::AircraftDestroyedOnGround {
                air_group,
                aircraft,
                ..
            }
            | EventKind::DamagedAircraftDestroyedOnGround {
                air_group,
                aircraft,
                ..
            }
            | EventKind::AircraftWorn {
                air_group,
                written_off: aircraft,
                ..
            }
            | EventKind::AircraftDitched {
                air_group,
                ditched: aircraft,
                ..
            }
            | EventKind::AircraftDitchedNoDeck {
                air_group,
                aircraft,
                ..
            }
            // Damaged aircraft left behind by a rebase (decision 0091, 5),
            // counted as aircraft lost to wear are.
            | EventKind::AircraftWrittenOff {
                air_group,
                aircraft,
                ..
            }
            // Lost with their base when it changed side (decision 0090, 20),
            // counted as a group lost with its ship is.
            | EventKind::AirGroupLostWithBase {
                air_group,
                aircraft,
                ..
            } => {
                if let Some(group) = truth.air_groups.get(air_group) {
                    out.get_mut(&other(group.side))
                        .expect("both sides")
                        .aircraft += *aircraft;
                }
            }
            EventKind::CargoUnloaded {
                ship,
                base,
                unloaded_t,
                ..
            } => {
                if let Some(ship) = truth.ships.get(ship) {
                    let total = out
                        .get_mut(&ship.side)
                        .expect("both sides")
                        .cargo_t
                        .entry(*base)
                        .or_insert(Fixed::ZERO);
                    *total += *unloaded_t;
                }
            }
            // Cargo taken off again at the base was not landed.
            EventKind::CargoLoaded {
                ship,
                base,
                loaded_t,
                ..
            } => {
                if let Some(ship) = truth.ships.get(ship) {
                    let total = out
                        .get_mut(&ship.side)
                        .expect("both sides")
                        .cargo_t
                        .entry(*base)
                        .or_insert(Fixed::ZERO);
                    *total -= *loaded_t;
                }
            }
            // Men lost by any cause (decision 0090, 26): counted for the
            // enemy of the unit's side.
            EventKind::MenLostWithShip { unit, men: lost, .. }
            | EventKind::MenLostUnfed { unit, lost, .. }
            | EventKind::MenLostInFight { unit, lost, .. }
            // Men lost to a bomb or a shell count too (decision 0092, 20).
            | EventKind::MenLostToFire { unit, lost, .. }
            // Men who surrendered are lost (decision 7 of 0104).
            | EventKind::UnitSurrendered { unit, men: lost, .. } => {
                if let Some(unit) = truth.land_units.get(unit) {
                    out.get_mut(&other(unit.side))
                        .expect("both sides")
                        .men_lost += *lost;
                }
            }
            // Men landed and taken off again by the side's own ships
            // (decision 0186): the side is the ship's.
            EventKind::MenLanded {
                unit,
                ship,
                hex,
                men,
                ..
            } => {
                if let Some(ship) = truth.ships.get(ship) {
                    men_landed
                        .entry(ship.side)
                        .or_default()
                        .landed(*unit, *hex, *men);
                }
            }
            EventKind::MenEmbarked {
                unit, ship, men, ..
            } => {
                if let Some(ship) = truth.ships.get(ship) {
                    men_landed
                        .entry(ship.side)
                        .or_default()
                        .embarked(*unit, *men);
                }
            }
            // Bases: each day's end, for both sides, whichever side holds
            // them.
            EventKind::BaseAtDayEnd {
                base,
                supply_t,
                aircraft_ready,
            } => {
                for tally in out.values_mut() {
                    tally
                        .base_days
                        .entry(*base)
                        .or_default()
                        .note(*supply_t, *aircraft_ready);
                }
            }
            _ => {}
        }
    }
    // Each base's count is that of its hex, whoever holds the base.
    for (side, count) in &men_landed {
        let tally = out.get_mut(side).expect("both sides");
        for base in truth.bases.values() {
            let men = count.count(base.hex);
            if men > 0 {
                tally.men_landed.insert(base.id, men);
            }
        }
    }
    out
}

/// The days of repair each ship left for a yard with, summed over every
/// departure in the log.
fn left_for_yard_with(log: &EventLog) -> BTreeMap<ShipId, u32> {
    let mut out: BTreeMap<ShipId, u32> = BTreeMap::new();
    for event in log.iter() {
        if let EventKind::ForceLeftForYard { ships, .. } = &event.kind {
            for (ship, days) in ships {
                *out.entry(*ship).or_insert(0) += *days;
            }
        }
    }
    out
}

fn other(side: Side) -> Side {
    match side {
        Side::Allied => Side::Japanese,
        Side::Japanese => Side::Allied,
    }
}

fn is_crippled(ship: &Ship) -> bool {
    ship.systems.get(ShipSystem::Propulsion) == SystemState::Out
        || ship.systems.get(ShipSystem::FlightDeck) == SystemState::Out
}

/// One objective's count and points.
#[derive(Clone, PartialEq, Eq, Debug)]
pub struct ObjectiveScore {
    /// `ships_sunk`, `ships_crippled`, `ships_out_of_action`,
    /// `aircraft_destroyed`, `cargo_landed`, `base_open`, `base_held`,
    /// `men_lost`, `men_landed` or `submarines_sunk`.
    pub kind: &'static str,
    pub base: Option<BaseId>,
    /// For `base_open`: whether the side wanted the base shut.
    pub closed: bool,
    /// Ships, aircraft, tons, men, or for a base the days it was as wanted.
    pub count: Fixed,
    /// For `base_open`: the days counted, which `count` is out of.
    pub days: Option<u32>,
    /// For the two ship objectives: ships by kind.
    pub by_kind: BTreeMap<ShipKind, u32>,
    pub points: Fixed,
    /// For `ships_out_of_action`: the horizon the shares are of.
    pub horizon_days: Option<u32>,
    /// For `ships_out_of_action`: each ship listed, in ship number order,
    /// so that the result can be checked line by line. Empty for the other
    /// kinds.
    pub ships_out: Vec<ShipOut>,
}

/// One ship's line of a `ships_out_of_action` score (decision 0088).
#[derive(Clone, Copy, PartialEq, Eq, Debug)]
pub struct ShipOut {
    pub ship: ShipId,
    pub kind: ShipKind,
    pub at_end: u32,
    pub left_with: u32,
    pub days_out: u32,
    /// `min(days_out, horizon) / horizon`.
    pub share: Fixed,
    /// The kind's points times the share.
    pub points: Fixed,
}

/// One side's result.
#[derive(Clone, PartialEq, Eq, Debug)]
pub struct SideResult {
    pub objectives: Vec<ObjectiveScore>,
    pub total: Fixed,
    /// This side's points less the enemy's.
    pub margin: Fixed,
    pub outcome: Outcome,
}

/// The umpire's result for both sides.
#[derive(Clone, PartialEq, Eq, Debug)]
pub struct GameResult {
    pub allied: SideResult,
    pub japanese: SideResult,
    pub history: Option<String>,
}

impl GameResult {
    pub fn side(&self, side: Side) -> &SideResult {
        match side {
            Side::Allied => &self.allied,
            Side::Japanese => &self.japanese,
        }
    }
}

fn ship_count(by_kind: &BTreeMap<ShipKind, u32>, points: &ShipPoints) -> (Fixed, Fixed) {
    let mut count = Fixed::ZERO;
    let mut total = Fixed::ZERO;
    for (kind, ships) in by_kind {
        let n = Fixed::from_int(i64::from(*ships));
        count += n;
        total += n * points.of(*kind);
    }
    (count, total)
}

/// The points of `men` enemy men lost at `points_per_100_men` for each 100,
/// a part of 100 scoring its part (decision 0090, 26).
pub fn men_lost_points(men: u32, points_per_100_men: Fixed) -> Fixed {
    points_per_100_men.mul_div(Fixed::from_int(i64::from(men)), Fixed::from_int(100))
}

/// One side's points by objective for one tally.
fn score_side(side: &SideObjectives, tally: &Tally, horizon_days: u32) -> Vec<ObjectiveScore> {
    side.objectives
        .iter()
        .map(|objective| {
            let mut score = ObjectiveScore {
                kind: objective.name(),
                base: objective.base(),
                closed: false,
                count: Fixed::ZERO,
                days: None,
                by_kind: BTreeMap::new(),
                points: Fixed::ZERO,
                horizon_days: None,
                ships_out: Vec::new(),
            };
            match objective {
                Objective::ShipsSunk(points) => {
                    (score.count, score.points) = ship_count(&tally.sunk, points);
                    score.by_kind = tally.sunk.clone();
                }
                Objective::ShipsCrippled(points) => {
                    (score.count, score.points) = ship_count(&tally.crippled, points);
                    score.by_kind = tally.crippled.clone();
                }
                Objective::ShipsOutOfAction(points) => {
                    let horizon = horizon_days.max(1);
                    score.horizon_days = Some(horizon);
                    for (ship, line) in &tally.out_of_action {
                        let days_out = line.days_out();
                        let share = Fixed::from_int(i64::from(days_out.min(horizon)))
                            / Fixed::from_int(i64::from(horizon));
                        let ship_points = points.of(line.kind) * share;
                        score.points += ship_points;
                        *score.by_kind.entry(line.kind).or_insert(0) += 1;
                        score.ships_out.push(ShipOut {
                            ship: *ship,
                            kind: line.kind,
                            at_end: line.at_end,
                            left_with: line.left_with,
                            days_out,
                            share,
                            points: ship_points,
                        });
                    }
                    score.count = Fixed::from_int(
                        i64::try_from(score.ships_out.len()).expect("a count of ships"),
                    );
                }
                Objective::AircraftDestroyed { points } => {
                    score.count = Fixed::from_int(i64::from(tally.aircraft));
                    score.points = score.count * *points;
                }
                Objective::CargoLanded { base, points_per_t } => {
                    score.count = landed(tally.cargo_t.get(base).copied().unwrap_or(Fixed::ZERO));
                    score.points = score.count * *points_per_t;
                }
                Objective::BaseOpen {
                    base,
                    closed,
                    points,
                } => {
                    let days = tally.base_days.get(base).copied().unwrap_or_default();
                    score.closed = *closed;
                    score.count = Fixed::from_int(i64::from(days.as_wanted(*closed)));
                    score.days = Some(days.days);
                    score.points = days.points(*closed, *points);
                }
                Objective::BaseHeld { base, points } => {
                    if tally.bases_held.contains(base) {
                        score.count = Fixed::ONE;
                        score.points = *points;
                    }
                }
                Objective::MenLost { points_per_100_men } => {
                    score.count = Fixed::from_int(i64::from(tally.men_lost));
                    score.points = men_lost_points(tally.men_lost, *points_per_100_men);
                }
                // The sum men lost uses (decision 0186, 6).
                Objective::MenLanded {
                    base,
                    points_per_100_men,
                } => {
                    let men = tally.men_landed.get(base).copied().unwrap_or(0);
                    score.count = Fixed::from_int(i64::from(men));
                    score.points = men_lost_points(men, *points_per_100_men);
                }
                Objective::SubmarinesSunk { points } => {
                    score.count = Fixed::from_int(i64::from(tally.submarines_sunk));
                    score.points = score.count * *points;
                }
            }
            score
        })
        .collect()
}

/// Points, margin and level for both sides from their tallies. Pure: the
/// same objectives and tallies give the same result.
pub fn score(objectives: &Objectives, tallies: &BTreeMap<Side, Tally>) -> GameResult {
    let empty = Tally::default();
    let tally = |side: Side| tallies.get(&side).unwrap_or(&empty);
    let horizon = objectives.horizon_days;
    let allied = score_side(&objectives.allied, tally(Side::Allied), horizon);
    let japanese = score_side(&objectives.japanese, tally(Side::Japanese), horizon);
    let sum =
        |scores: &[ObjectiveScore]| scores.iter().fold(Fixed::ZERO, |total, s| total + s.points);
    let (allied_total, japanese_total) = (sum(&allied), sum(&japanese));
    let allied_margin = allied_total - japanese_total;
    let outcome = outcome_of(allied_margin, &objectives.levels);
    GameResult {
        allied: SideResult {
            objectives: allied,
            total: allied_total,
            margin: allied_margin,
            outcome,
        },
        japanese: SideResult {
            objectives: japanese,
            total: japanese_total,
            margin: Fixed::ZERO - allied_margin,
            outcome: outcome.mirror(),
        },
        history: objectives.history.clone(),
    }
}

/// The result of a game from the final truth and the log. For the umpire
/// only.
pub fn result(
    objectives: &Objectives,
    truth: &TruthState,
    log: &EventLog,
    ref_data: &RefData,
) -> GameResult {
    score(objectives, &tallies(truth, log, ref_data))
}

// ---------------------------------------------------------------------
// What a side knows of its progress.
// ---------------------------------------------------------------------

/// How a side's known count was made.
#[derive(Clone, Copy, PartialEq, Eq, Debug)]
pub enum KnownBasis {
    /// From the side's own units and events: as exact as the truth.
    Exact,
    /// From the claims the side received (`ClaimReceived`, decision 0056):
    /// the number of enemy ships it believes sunk, and of enemy aircraft it
    /// believes shot down or destroyed on the ground. The claims can be
    /// wrong, so the count can be above the truth. A claim of ships from the
    /// air has the kind the attackers took the contact for, and gives points
    /// for it; a surface fight's claim has no kind and gives none.
    Claims,
    /// No unit of the side's and no event it may see shows this: the count
    /// is 0 and says nothing. The umpire counts it at the end.
    NotObservable,
}

impl KnownBasis {
    pub const fn name(self) -> &'static str {
        match self {
            KnownBasis::Exact => "exact",
            KnownBasis::Claims => "claims",
            KnownBasis::NotObservable => "not_observable",
        }
    }
}

/// One objective's progress as far as its side can know it.
#[derive(Clone, PartialEq, Eq, Debug)]
pub struct KnownProgress {
    pub kind: &'static str,
    pub base: Option<BaseId>,
    pub closed: bool,
    pub basis: KnownBasis,
    /// Ships, aircraft, tons, or for a base the days it was as wanted. 0
    /// when not observable.
    pub count: Fixed,
    /// For `base_open` at a base of the side's own: the days counted, which
    /// `count` is out of.
    pub days: Option<u32>,
    /// Points of the known count, where the kind of what was counted is
    /// known: for ships claimed sunk, those of the claims that name a kind
    /// (`None` if none does); for aircraft claimed, the count times the
    /// points for one; `None` for what is not observable.
    pub points: Option<Fixed>,
}

/// What a side's claims add up to (decision 0056).
#[derive(Default)]
struct Claimed {
    /// Enemy ships believed sunk, by any claim.
    sunk: u32,
    /// Of those, by the kind of ship the attackers took the contact for, for
    /// the claims that name one.
    sunk_by_kind: BTreeMap<ShipKind, u32>,
    /// A claim says the side attacked ships: it names a kind.
    attacked_ships: bool,
    /// Enemy aircraft believed shot down or destroyed on the ground.
    aircraft: u32,
    /// The side has a claim from the air.
    from_air: bool,
}

impl Claimed {
    fn note(&mut self, sunk: u32, kind: Option<ShipKind>, aircraft: u32, from_air: bool) {
        self.sunk += sunk;
        if let Some(kind) = kind {
            self.attacked_ships = true;
            *self.sunk_by_kind.entry(kind).or_insert(0) += sunk;
        }
        self.aircraft += aircraft;
        self.from_air |= from_air;
    }
}

/// The progress of one side's objectives from the events it may see
/// (`events` is [`SideView::events`](crate::view::SideView::events)), which
/// bases are its own, and the hex of each base an objective names (from the
/// scenario's objectives, [`Objectives::base_hexes`]). Reads no truth.
pub fn known_progress(
    objectives: &SideObjectives,
    own_bases: &[BaseId],
    base_hexes: &BTreeMap<BaseId, Hex>,
    events: &[SideEvent],
) -> Vec<KnownProgress> {
    use crate::side_events::SideEventKind;
    // Men landed and taken off again by the side's own ships, unit by unit
    // (decision 0186): a side sees its own units' men landed and embarked
    // whole, and the enemy's not at all, so every such event it sees is of
    // its own ships.
    let mut men_landed = MenLandedCount::default();
    // Tons unloaded at each base by the side's own ships, less the tons they
    // loaded there: a side sees its own cargo events whole.
    let mut cargo: BTreeMap<BaseId, Fixed> = BTreeMap::new();
    // Each day's end at the side's own bases, which it sees whole.
    let mut base_days: BTreeMap<BaseId, BaseDays> = BTreeMap::new();
    let mut claimed = Claimed::default();
    // Bases the side saw change side (decision 0090, 30).
    let mut changed: BTreeSet<BaseId> = BTreeSet::new();
    for event in events {
        match &event.kind {
            SideEventKind::Whole(EventKind::BaseChangedSide { base, .. })
            | SideEventKind::BaseChangedSide { base, .. } => {
                changed.insert(*base);
            }
            _ => {}
        }
        if let SideEventKind::Whole(kind) = &event.kind {
            match kind {
                EventKind::CargoUnloaded {
                    base, unloaded_t, ..
                } => {
                    *cargo.entry(*base).or_insert(Fixed::ZERO) += *unloaded_t;
                }
                EventKind::CargoLoaded { base, loaded_t, .. } => {
                    *cargo.entry(*base).or_insert(Fixed::ZERO) -= *loaded_t;
                }
                EventKind::MenLanded { unit, hex, men, .. } => {
                    men_landed.landed(*unit, *hex, *men);
                }
                EventKind::MenEmbarked { unit, men, .. } => {
                    men_landed.embarked(*unit, *men);
                }
                EventKind::BaseAtDayEnd {
                    base,
                    supply_t,
                    aircraft_ready,
                } => base_days
                    .entry(*base)
                    .or_default()
                    .note(*supply_t, *aircraft_ready),
                EventKind::ClaimReceived {
                    claimed_sunk,
                    claimed_kind,
                    claimed_shot_down,
                    claimed_on_ground,
                    from_air,
                    ..
                } => claimed.note(
                    *claimed_sunk,
                    *claimed_kind,
                    *claimed_shot_down + *claimed_on_ground,
                    *from_air,
                ),
                _ => {}
            }
        }
    }
    objectives
        .objectives
        .iter()
        .map(|objective| {
            let mut known = KnownProgress {
                kind: objective.name(),
                base: objective.base(),
                closed: false,
                basis: KnownBasis::NotObservable,
                count: Fixed::ZERO,
                days: None,
                points: None,
            };
            match objective {
                Objective::ShipsSunk(points) => {
                    // A side that has been told of ships, even of none sunk
                    // by an attack it knows it made, has a claim count.
                    if claimed.sunk > 0 || claimed.attacked_ships {
                        known.basis = KnownBasis::Claims;
                        known.count = Fixed::from_int(i64::from(claimed.sunk));
                        if !claimed.sunk_by_kind.is_empty() {
                            known.points = Some(
                                claimed
                                    .sunk_by_kind
                                    .iter()
                                    .map(|(kind, n)| points.of(*kind) * i64::from(*n))
                                    .fold(Fixed::ZERO, |sum, value| sum + value),
                            );
                        }
                    }
                }
                // The enemy's damage is not something a side knows.
                Objective::ShipsCrippled(_) | Objective::ShipsOutOfAction(_) => {}
                // The side that hunted is told nothing of the result
                // (decision 0218, 15 and 32): not observable.
                Objective::SubmarinesSunk { .. } => {}
                Objective::AircraftDestroyed { points } => {
                    // Any claim from the air tells the side something of
                    // aircraft, if only that it claims none.
                    if claimed.from_air {
                        known.basis = KnownBasis::Claims;
                        known.count = Fixed::from_int(i64::from(claimed.aircraft));
                        known.points = Some(known.count * *points);
                    }
                }
                Objective::CargoLanded { base, points_per_t } => {
                    known.basis = KnownBasis::Exact;
                    known.count = landed(cargo.get(base).copied().unwrap_or(Fixed::ZERO));
                    known.points = Some(known.count * *points_per_t);
                }
                Objective::BaseOpen {
                    base,
                    closed,
                    points,
                } => {
                    known.closed = *closed;
                    // A base that changed side was counted on days the side
                    // did not hold it, which it cannot see (As built of
                    // 0090).
                    if own_bases.contains(base) && !changed.contains(base) {
                        let days = base_days.get(base).copied().unwrap_or_default();
                        known.basis = KnownBasis::Exact;
                        known.count = Fixed::from_int(i64::from(days.as_wanted(*closed)));
                        known.days = Some(days.days);
                        known.points = Some(days.points(*closed, *points));
                    }
                }
                // A side can always see whose a base on its map is (decision
                // 0090, 25).
                Objective::BaseHeld { base, points } => {
                    known.basis = KnownBasis::Exact;
                    if own_bases.contains(base) {
                        known.count = Fixed::ONE;
                        known.points = Some(*points);
                    } else {
                        known.points = Some(Fixed::ZERO);
                    }
                }
                // The enemy's men are not something a side knows before the
                // end (decision 0090, 26).
                Objective::MenLost { .. } => {}
                // Its own men landed, seen whole (decision 0186, 7).
                Objective::MenLanded {
                    base,
                    points_per_100_men,
                } => {
                    known.basis = KnownBasis::Exact;
                    let men = base_hexes.get(base).map_or(0, |hex| men_landed.count(*hex));
                    known.count = Fixed::from_int(i64::from(men));
                    known.points = Some(men_lost_points(men, *points_per_100_men));
                }
            }
            known
        })
        .collect()
}

#[cfg(test)]
mod tests {
    use super::*;
    use crate::events::EventKind;
    use crate::hex::Hex;
    use crate::ids::{ShipClassId, ShipId, TaskForceId};
    use crate::orders::Cargo;
    use crate::side_events::SideEventKind;
    use crate::state::Base;

    fn fx(text: &str) -> Fixed {
        text.parse().expect("a decimal")
    }

    fn n(value: i64) -> Fixed {
        Fixed::from_int(value)
    }

    fn levels() -> Levels {
        Levels::new(n(3), n(8), n(16)).expect("levels")
    }

    #[test]
    fn levels_must_be_above_zero_and_rising() {
        assert!(Levels::new(n(0), n(8), n(16)).is_none());
        assert!(Levels::new(n(3), n(3), n(16)).is_none());
        assert!(Levels::new(n(3), n(8), n(8)).is_none());
        assert!(Levels::new(n(9), n(8), n(16)).is_none());
        assert!(Levels::new(n(3), n(8), n(16)).is_some());
    }

    #[test]
    fn a_margin_equal_to_a_level_is_that_level_and_just_below_is_the_one_under() {
        let l = levels();
        let below = |x: Fixed| x - Fixed::from_raw(1);
        let minus = |x: Fixed| Fixed::ZERO - x;
        assert_eq!(outcome_of(n(16), &l), Outcome::Victory(Level::Decisive));
        assert_eq!(outcome_of(below(n(16)), &l), Outcome::Victory(Level::Major));
        assert_eq!(outcome_of(n(8), &l), Outcome::Victory(Level::Major));
        assert_eq!(outcome_of(below(n(8)), &l), Outcome::Victory(Level::Minor));
        assert_eq!(outcome_of(n(3), &l), Outcome::Victory(Level::Minor));
        // Strictly between minus minor and minor: a stalemate, edges not
        // included.
        assert_eq!(outcome_of(below(n(3)), &l), Outcome::Stalemate);
        assert_eq!(outcome_of(Fixed::ZERO, &l), Outcome::Stalemate);
        assert_eq!(outcome_of(minus(below(n(3))), &l), Outcome::Stalemate);
        // The same boundaries for a defeat.
        assert_eq!(outcome_of(minus(n(3)), &l), Outcome::Defeat(Level::Minor));
        assert_eq!(
            outcome_of(minus(below(n(8))), &l),
            Outcome::Defeat(Level::Minor)
        );
        assert_eq!(outcome_of(minus(n(8)), &l), Outcome::Defeat(Level::Major));
        assert_eq!(
            outcome_of(minus(below(n(16))), &l),
            Outcome::Defeat(Level::Major)
        );
        assert_eq!(
            outcome_of(minus(n(16)), &l),
            Outcome::Defeat(Level::Decisive)
        );
        assert_eq!(outcome_of(fx("7.75"), &l), Outcome::Victory(Level::Minor));
        assert_eq!(outcome_of(fx("-7.75"), &l), Outcome::Defeat(Level::Minor));
        assert_eq!(
            Outcome::Victory(Level::Major).mirror(),
            Outcome::Defeat(Level::Major)
        );
        assert_eq!(Outcome::Stalemate.mirror(), Outcome::Stalemate);
    }

    // -----------------------------------------------------------------
    // Made-up worlds for cargo_landed and base_open.
    // -----------------------------------------------------------------

    fn base(id: u32, side: Side, supply: i64) -> Base {
        Base {
            supply_t: n(supply),
            ..Base::new(BaseId::new(id), format!("Base {id}"), side, Hex::new(0, 0))
        }
    }

    fn ship(id: u32, side: Side) -> Ship {
        Ship::new(
            ShipId::new(id),
            format!("Ship {id}"),
            ShipClassId::new(1),
            side,
            ShipLocation::TaskForce(TaskForceId::new(1)),
        )
    }

    fn unloaded(log: &mut EventLog, ship: u32, base: u32, cargo: Cargo, tons: i64) {
        log.record(
            1,
            None,
            EventKind::CargoUnloaded {
                ship: ShipId::new(ship),
                task_force: TaskForceId::new(1),
                base: BaseId::new(base),
                cargo,
                unloaded_t: n(tons),
                aboard_t: Fixed::ZERO,
                base_stock_t: Fixed::ZERO,
            },
            Vec::new(),
            None,
        );
    }

    fn cargo_scenario() -> (TruthState, EventLog) {
        let mut truth = TruthState::default();
        truth.bases.insert(BaseId::new(1), base(1, Side::Allied, 5));
        truth
            .bases
            .insert(BaseId::new(2), base(2, Side::Japanese, 5));
        truth.ships.insert(ShipId::new(1), ship(1, Side::Allied));
        truth.ships.insert(ShipId::new(2), ship(2, Side::Japanese));
        let mut log = EventLog::default();
        // The Allied ship lands 100 t of supply and 40 t of fuel at base 1,
        // and 10 t at base 2. The Japanese ship lands 7 t at base 1.
        unloaded(&mut log, 1, 1, Cargo::Supply, 100);
        unloaded(&mut log, 1, 1, Cargo::Fuel, 40);
        unloaded(&mut log, 1, 2, Cargo::Supply, 10);
        unloaded(&mut log, 2, 1, Cargo::Supply, 7);
        (truth, log)
    }

    fn one_side(objective: Objective) -> Objectives {
        let empty = || SideObjectives {
            mission: "Placeholder mission.".to_string(),
            objectives: Vec::new(),
        };
        let mut allied = empty();
        allied.objectives.push(objective);
        Objectives {
            allied,
            japanese: empty(),
            levels: levels(),
            horizon_days: 1,
            history: None,
            for_play: false,
            scale_decision: None,
            base_hexes: BTreeMap::new(),
        }
    }

    #[test]
    fn cargo_landed_counts_the_tons_of_supply_and_fuel_the_side_unloaded_at_the_named_base() {
        let (truth, log) = cargo_scenario();
        let ref_data = RefData::for_tests();
        let tallies = tallies(&truth, &log, &ref_data);
        assert_eq!(tallies[&Side::Allied].cargo_t[&BaseId::new(1)], n(140));
        assert_eq!(tallies[&Side::Allied].cargo_t[&BaseId::new(2)], n(10));
        assert_eq!(tallies[&Side::Japanese].cargo_t[&BaseId::new(1)], n(7));

        // 140 t at half a point a ton is 70 points; the 10 t at base 2 and
        // the Japanese 7 t are not counted.
        let objectives = one_side(Objective::CargoLanded {
            base: BaseId::new(1),
            points_per_t: fx("0.5"),
        });
        let result = score(&objectives, &tallies);
        let line = &result.allied.objectives[0];
        assert_eq!(
            (line.kind, line.count, line.points),
            ("cargo_landed", n(140), n(70))
        );
        assert_eq!(result.allied.total, n(70));
        assert_eq!(result.allied.margin, n(70));
        assert_eq!(result.japanese.margin, Fixed::ZERO - n(70));
        assert_eq!(result.allied.outcome, Outcome::Victory(Level::Decisive));
        assert_eq!(result.japanese.outcome, Outcome::Defeat(Level::Decisive));
        let other = one_side(Objective::CargoLanded {
            base: BaseId::new(2),
            points_per_t: Fixed::ONE,
        });
        assert_eq!(score(&other, &tallies).allied.total, n(10));
    }

    #[test]
    fn what_a_side_knows_of_cargo_landed_is_its_own_unloading_whole() {
        let (truth, log) = cargo_scenario();
        let owners = crate::side_events::Owners::from_state(&truth, &Default::default(), 0);
        let allied_events = crate::side_events::project(Side::Allied, log.from_index(0), &owners);
        let japanese_events =
            crate::side_events::project(Side::Japanese, log.from_index(0), &owners);
        let objectives = one_side(Objective::CargoLanded {
            base: BaseId::new(1),
            points_per_t: fx("0.5"),
        });
        let known = known_progress(&objectives.allied, &[], &BTreeMap::new(), &allied_events);
        assert_eq!(known.len(), 1);
        assert_eq!(known[0].basis, KnownBasis::Exact);
        assert_eq!(known[0].count, n(140));
        assert_eq!(known[0].points, Some(n(70)));
        // The other side's events hold none of the Allied unloading.
        let known = known_progress(&objectives.allied, &[], &BTreeMap::new(), &japanese_events);
        assert_eq!(known[0].count, n(7), "only what its own ships landed");
    }

    // -----------------------------------------------------------------
    // Decision 0067: cargo net of what was loaded back, and a base open by
    // the share of days.
    //
    // # Hand calculation
    //
    // Written by the architect before the code, from the worked case of
    // decision 0067. A game of four days. Base 1 is Allied. The Allied side
    // holds `cargo_landed` at base 1 at 0.005 points a ton and `base_open`
    // at base 1 for 10 points; the Japanese side holds `base_open` at base 1
    // with `closed = true` for 10 points.
    //
    // | | Day 1 | Day 2 | Day 3 | Day 4 |
    // | --- | --- | --- | --- | --- |
    // | Unloaded at base 1 by Allied ship 1, tons | 1,000 | 0 | 1,000 | 0 |
    // | Loaded at base 1 by Allied ship 1, tons | 0 | 1,000 | 0 | 0 |
    // | Supply at the end of the day, tons | 1,000 | 0 | 1,000 | 1,000 |
    // | Ready aircraft at the end of the day | 3 | 3 | 0 | 2 |
    // | Open | yes | no | no | yes |
    //
    // - Cargo landed: 1,000 + 1,000 unloaded, less 1,000 loaded, is 1,000
    //   tons. 1,000 x 0.005 = 5 points. (Before the decision: 2,000 tons, 10
    //   points.)
    // - Base open: open on days 1 and 4, 2 days of 4. 10 x 2 / 4 = 5 points
    //   for the Allied side. Shut on days 2 and 3, 2 days of 4: 5 points for
    //   the Japanese side. The two sum to the 10 of the objective.
    // - A side that loads more at a base than it unloads there has landed
    //   nothing: 300 unloaded and 500 loaded is 0 tons, not -200.
    // - Three days, open on one: 10 x 1 / 3 = 3.333333 for the side that
    //   wants it open and 10 x 2 / 3 = 6.666666 for the side that wants it
    //   shut (fixed point keeps six places and cuts the rest).
    // - No day resolved: 0 days of 0, and 0 points for either side.
    // -----------------------------------------------------------------

    fn loaded(log: &mut EventLog, day: u32, ship: u32, base: u32, tons: i64) {
        log.record(
            day,
            None,
            EventKind::CargoLoaded {
                ship: ShipId::new(ship),
                task_force: TaskForceId::new(1),
                base: BaseId::new(base),
                cargo: Cargo::Supply,
                loaded_t: n(tons),
                aboard_t: n(tons),
                base_stock_t: Fixed::ZERO,
            },
            Vec::new(),
            None,
        );
    }

    fn day_end(log: &mut EventLog, day: u32, base: u32, supply: i64, ready: u32) {
        log.record(
            day,
            None,
            EventKind::BaseAtDayEnd {
                base: BaseId::new(base),
                supply_t: n(supply),
                aircraft_ready: ready,
            },
            Vec::new(),
            None,
        );
    }

    /// The worked case of decision 0067, as a truth and a log.
    fn worked_case() -> (TruthState, EventLog) {
        let mut truth = TruthState::default();
        truth
            .bases
            .insert(BaseId::new(1), base(1, Side::Allied, 1000));
        truth.ships.insert(ShipId::new(1), ship(1, Side::Allied));
        let mut log = EventLog::default();
        unloaded(&mut log, 1, 1, Cargo::Supply, 1000);
        day_end(&mut log, 1, 1, 1000, 3);
        loaded(&mut log, 2, 1, 1, 1000);
        day_end(&mut log, 2, 1, 0, 3);
        unloaded(&mut log, 1, 1, Cargo::Supply, 1000);
        day_end(&mut log, 3, 1, 1000, 0);
        day_end(&mut log, 4, 1, 1000, 2);
        (truth, log)
    }

    fn worked_objectives() -> Objectives {
        Objectives {
            allied: SideObjectives {
                mission: "Placeholder mission.".to_string(),
                objectives: vec![
                    Objective::CargoLanded {
                        base: BaseId::new(1),
                        points_per_t: fx("0.005"),
                    },
                    Objective::BaseOpen {
                        base: BaseId::new(1),
                        closed: false,
                        points: n(10),
                    },
                ],
            },
            japanese: SideObjectives {
                mission: "Placeholder mission.".to_string(),
                objectives: vec![Objective::BaseOpen {
                    base: BaseId::new(1),
                    closed: true,
                    points: n(10),
                }],
            },
            levels: levels(),
            horizon_days: 1,
            history: None,
            for_play: false,
            scale_decision: None,
            base_hexes: BTreeMap::new(),
        }
    }

    #[test]
    fn the_worked_case_of_decision_0067_scores_net_cargo_and_the_share_of_days() {
        let (truth, log) = worked_case();
        let result = score(
            &worked_objectives(),
            &tallies(&truth, &log, &RefData::for_tests()),
        );
        let cargo = &result.allied.objectives[0];
        assert_eq!(
            (cargo.kind, cargo.count, cargo.points, cargo.days),
            ("cargo_landed", n(1000), n(5), None)
        );
        let open = &result.allied.objectives[1];
        assert_eq!(
            (open.kind, open.count, open.points, open.days),
            ("base_open", n(2), n(5), Some(4))
        );
        let shut = &result.japanese.objectives[0];
        assert!(shut.closed);
        assert_eq!((shut.count, shut.points, shut.days), (n(2), n(5), Some(4)));
        // The two sides' objectives on the one base sum to the whole.
        assert_eq!(open.points + shut.points, n(10));
        assert_eq!(result.allied.total, n(10));
        assert_eq!(result.allied.margin, n(5));
    }

    #[test]
    fn cargo_loaded_back_beyond_what_was_landed_is_nothing_landed_and_never_less() {
        let (truth, _) = worked_case();
        let mut log = EventLog::default();
        unloaded(&mut log, 1, 1, Cargo::Supply, 300);
        loaded(&mut log, 1, 1, 1, 500);
        let tallies = tallies(&truth, &log, &RefData::for_tests());
        let result = score(&worked_objectives(), &tallies);
        let cargo = &result.allied.objectives[0];
        assert_eq!((cargo.count, cargo.points), (Fixed::ZERO, Fixed::ZERO));
        // Loading at another base takes nothing from this one.
        let mut log = EventLog::default();
        unloaded(&mut log, 1, 1, Cargo::Supply, 300);
        loaded(&mut log, 1, 1, 2, 500);
        let tallies = self::tallies(&truth, &log, &RefData::for_tests());
        assert_eq!(
            score(&worked_objectives(), &tallies).allied.objectives[0].count,
            n(300)
        );
    }

    #[test]
    fn a_base_is_open_on_a_day_with_supply_and_a_ready_aircraft_and_on_no_other() {
        // Day by day: both, no supply, no ready aircraft, neither.
        let mut days = BaseDays::default();
        for (supply, ready) in [(5, 3), (0, 3), (5, 0), (0, 0)] {
            days.note(n(supply), ready);
        }
        assert_eq!(days, BaseDays { days: 4, open: 1 });
        assert_eq!((days.as_wanted(false), days.as_wanted(true)), (1, 3));
        // One day of three, in fixed point.
        let thirds = BaseDays { days: 3, open: 1 };
        assert_eq!(thirds.points(false, n(10)), fx("3.333333"));
        assert_eq!(thirds.points(true, n(10)), fx("6.666666"));
        // No day resolved: nothing for either side.
        let none = BaseDays::default();
        assert_eq!(none.points(false, n(10)), Fixed::ZERO);
        assert_eq!(none.points(true, n(10)), Fixed::ZERO);
    }

    #[test]
    fn either_sides_tally_says_the_same_of_a_base_whoever_holds_it() {
        let (truth, log) = worked_case();
        let tallies = tallies(&truth, &log, &RefData::for_tests());
        assert_eq!(
            tallies[&Side::Allied].base_days,
            tallies[&Side::Japanese].base_days
        );
        assert_eq!(
            tallies[&Side::Allied].base_days[&BaseId::new(1)],
            BaseDays { days: 4, open: 2 }
        );
        // A base with no day counted scores nothing, open or shut.
        let other = one_side(Objective::BaseOpen {
            base: BaseId::new(9),
            closed: true,
            points: n(7),
        });
        let line = &score(&other, &tallies).allied.objectives[0];
        assert_eq!((line.count, line.points, line.days), (n(0), n(0), Some(0)));
    }

    #[test]
    fn a_side_knows_the_days_of_its_own_base_and_its_net_cargo_and_nothing_of_the_enemys() {
        let (truth, log) = worked_case();
        let owners = crate::side_events::Owners::from_state(&truth, &Default::default(), 0);
        let allied = crate::side_events::project(Side::Allied, log.from_index(0), &owners);
        let japanese = crate::side_events::project(Side::Japanese, log.from_index(0), &owners);
        let objectives = worked_objectives();
        // The Allied side: exact, and the umpire's own numbers.
        let known = known_progress(
            &objectives.allied,
            &[BaseId::new(1)],
            &BTreeMap::new(),
            &allied,
        );
        assert_eq!(
            known
                .iter()
                .map(|k| (k.basis, k.count, k.days, k.points))
                .collect::<Vec<_>>(),
            vec![
                (KnownBasis::Exact, n(1000), None, Some(n(5))),
                (KnownBasis::Exact, n(2), Some(4), Some(n(5))),
            ]
        );
        // The Japanese side is given none of base 1's days: it is not its
        // base.
        assert!(japanese.is_empty());
        let known = known_progress(&objectives.japanese, &[], &BTreeMap::new(), &japanese);
        assert_eq!(
            (
                known[0].basis,
                known[0].count,
                known[0].days,
                known[0].points
            ),
            (KnownBasis::NotObservable, Fixed::ZERO, None, None)
        );
        // Before any day is resolved a side's own base has 0 days of 0.
        let known = known_progress(&objectives.allied, &[BaseId::new(1)], &BTreeMap::new(), &[]);
        assert_eq!(
            (
                known[1].basis,
                known[1].count,
                known[1].days,
                known[1].points
            ),
            (KnownBasis::Exact, Fixed::ZERO, Some(0), Some(Fixed::ZERO))
        );
    }

    #[test]
    fn claims_count_ships_of_no_known_kind_and_nothing_else_of_the_enemys_losses_is_seen() {
        let objectives = SideObjectives {
            mission: "Placeholder mission.".to_string(),
            objectives: vec![
                Objective::ShipsSunk(ShipPoints::default()),
                Objective::ShipsCrippled(ShipPoints::default()),
                Objective::AircraftDestroyed { points: Fixed::ONE },
            ],
        };
        let claim = SideEvent {
            id: crate::ids::EventId::new(1),
            number: 1,
            order_number: None,
            day: 1,
            pulse: None,
            kind: SideEventKind::Whole(EventKind::ClaimReceived {
                side: Side::Allied,
                hex: Hex::new(0, 0),
                claimed_sunk: 2,
                claimed_hits: 0,
                claimed_kind: None,
                claimed_shot_down: 0,
                claimed_on_ground: 0,
                from_air: false,
                from_bombardment: false,
                from_submarine: false,
                ground_types: Vec::new(),
                by_unit: Vec::new(),
                air_types: Vec::new(),
            }),
            causes: Vec::new(),
            hidden_causes: false,
            breakdown: None,
        };
        let known = known_progress(&objectives, &[], &BTreeMap::new(), &[claim]);
        assert_eq!(
            (known[0].basis, known[0].count, known[0].points),
            (KnownBasis::Claims, n(2), None)
        );
        assert_eq!(known[1].basis, KnownBasis::NotObservable);
        assert_eq!(known[2].basis, KnownBasis::NotObservable);
        assert_eq!(known[2].count, Fixed::ZERO);
    }

    fn air_claim(
        id: u32,
        sunk: u32,
        kind: Option<ShipKind>,
        shot_down: u32,
        on_ground: u32,
    ) -> SideEvent {
        SideEvent {
            id: crate::ids::EventId::new(id),
            number: id,
            order_number: None,
            day: 1,
            pulse: None,
            kind: SideEventKind::Whole(EventKind::ClaimReceived {
                side: Side::Allied,
                hex: Hex::new(0, 0),
                claimed_sunk: sunk,
                claimed_hits: if kind.is_some() { 3 } else { 0 },
                claimed_kind: kind,
                claimed_shot_down: shot_down,
                claimed_on_ground: on_ground,
                from_air: true,
                from_bombardment: false,
                from_submarine: false,
                ground_types: Vec::new(),
                by_unit: Vec::new(),
                air_types: Vec::new(),
            }),
            causes: Vec::new(),
            hidden_causes: false,
            breakdown: None,
        }
    }

    #[test]
    fn claims_from_the_air_count_ships_with_points_for_their_kind_and_aircraft_shot_down_or_destroyed(
    ) {
        let ships = ShipPoints(BTreeMap::from([
            (ShipKind::Carrier, n(10)),
            (ShipKind::Cruiser, n(4)),
        ]));
        let objectives = SideObjectives {
            mission: "Placeholder mission.".to_string(),
            objectives: vec![
                Objective::ShipsSunk(ships),
                Objective::ShipsCrippled(ShipPoints::default()),
                Objective::AircraftDestroyed {
                    points: "0.05".parse().expect("a decimal"),
                },
            ],
        };
        // A raid on a carrier claims one sunk, one on a cruiser claims none,
        // and a raid on a base claims aircraft on the ground.
        let events = [
            air_claim(1, 1, Some(ShipKind::Carrier), 4, 0),
            air_claim(2, 0, Some(ShipKind::Cruiser), 0, 0),
            air_claim(3, 0, None, 2, 20),
        ];
        let known = known_progress(&objectives, &[], &BTreeMap::new(), &events);
        assert_eq!(
            (known[0].basis, known[0].count, known[0].points),
            (KnownBasis::Claims, n(1), Some(n(10)))
        );
        assert_eq!(known[1].basis, KnownBasis::NotObservable);
        // 4 + 0 + 2 shot down and 20 on the ground.
        assert_eq!(
            (known[2].basis, known[2].count, known[2].points),
            (
                KnownBasis::Claims,
                n(26),
                Some("1.3".parse().expect("a decimal"))
            )
        );
    }

    #[test]
    fn a_claim_that_names_a_kind_makes_a_count_even_of_no_ship_sunk_and_one_that_does_not_makes_none(
    ) {
        let objectives = SideObjectives {
            mission: "Placeholder mission.".to_string(),
            objectives: vec![
                Objective::ShipsSunk(ShipPoints::default()),
                Objective::AircraftDestroyed { points: Fixed::ONE },
            ],
        };
        // Aircraft only: nothing is known of ships; no ship was attacked.
        let known = known_progress(
            &objectives,
            &[],
            &BTreeMap::new(),
            &[air_claim(1, 0, None, 3, 0)],
        );
        assert_eq!(known[0].basis, KnownBasis::NotObservable);
        assert_eq!((known[1].basis, known[1].count), (KnownBasis::Claims, n(3)));
        // A raid on ships that claims none sunk: a count of 0, from claims.
        let known = known_progress(
            &objectives,
            &[],
            &BTreeMap::new(),
            &[air_claim(1, 0, Some(ShipKind::Carrier), 0, 0)],
        );
        assert_eq!(
            (known[0].basis, known[0].count, known[0].points),
            (KnownBasis::Claims, Fixed::ZERO, Some(Fixed::ZERO))
        );
        // A claim from the air of no aircraft is still a claim of none.
        assert_eq!(
            (known[1].basis, known[1].count),
            (KnownBasis::Claims, Fixed::ZERO)
        );
    }

    // -----------------------------------------------------------------
    // The scale, on made-up counts.
    // -----------------------------------------------------------------

    fn scale() -> Objectives {
        let ships = || {
            ShipPoints(BTreeMap::from([
                (ShipKind::Carrier, n(10)),
                (ShipKind::Battleship, n(8)),
                (ShipKind::Cruiser, n(4)),
                (ShipKind::Destroyer, n(1)),
                (ShipKind::Transport, n(2)),
                (ShipKind::Auxiliary, n(1)),
            ]))
        };
        let side = || SideObjectives {
            mission: "Placeholder mission.".to_string(),
            objectives: vec![
                Objective::ShipsSunk(ships()),
                Objective::ShipsCrippled(ships()),
                Objective::AircraftDestroyed { points: fx("0.05") },
            ],
        };
        Objectives {
            allied: side(),
            japanese: side(),
            levels: levels(),
            horizon_days: 1,
            history: None,
            for_play: false,
            scale_decision: None,
            base_hexes: BTreeMap::new(),
        }
    }

    fn tally(carriers: u32, destroyers: u32, crippled: u32, aircraft: u32) -> Tally {
        Tally {
            sunk: BTreeMap::from([
                (ShipKind::Carrier, carriers),
                (ShipKind::Destroyer, destroyers),
            ]),
            crippled: BTreeMap::from([(ShipKind::Carrier, crippled)]),
            aircraft,
            ..Tally::default()
        }
    }

    fn pair(allied: Tally, japanese: Tally) -> BTreeMap<Side, Tally> {
        BTreeMap::from([(Side::Allied, allied), (Side::Japanese, japanese)])
    }

    #[test]
    fn the_margins_of_the_two_sides_sum_to_zero_and_their_levels_mirror() {
        let objectives = scale();
        for a in 0..4 {
            for b in 0..4 {
                for (c, d) in [(0, 0), (3, 60), (1, 5)] {
                    let result = score(&objectives, &pair(tally(a, b, 1, c), tally(b, a, 0, d)));
                    assert_eq!(result.allied.margin + result.japanese.margin, Fixed::ZERO);
                    assert_eq!(result.allied.outcome.mirror(), result.japanese.outcome);
                    assert_eq!(
                        result.allied.margin,
                        result.allied.total - result.japanese.total
                    );
                }
            }
        }
    }

    #[test]
    fn sinking_one_more_enemy_ship_or_losing_one_fewer_never_lowers_a_margin() {
        let objectives = scale();
        for a in 0..4 {
            for b in 0..4 {
                for aircraft in [0, 7, 60] {
                    let margin = |allied: Tally, japanese: Tally| {
                        score(&objectives, &pair(allied, japanese)).allied.margin
                    };
                    let before = margin(tally(a, 0, 0, aircraft), tally(b, 0, 0, 0));
                    // One more enemy carrier sunk by the Allied side.
                    assert!(margin(tally(a + 1, 0, 0, aircraft), tally(b, 0, 0, 0)) >= before);
                    // One of the Allied side's own carriers fewer lost (the
                    // Japanese tally holds the Allied losses).
                    if b > 0 {
                        assert!(margin(tally(a, 0, 0, aircraft), tally(b - 1, 0, 0, 0)) >= before);
                    }
                    // One more enemy aircraft destroyed, one more crippled.
                    assert!(margin(tally(a, 0, 0, aircraft + 1), tally(b, 0, 0, 0)) >= before);
                    assert!(margin(tally(a, 0, 1, aircraft), tally(b, 0, 0, 0)) >= before);
                }
            }
        }
    }

    #[test]
    fn a_ship_at_the_yard_is_afloat_and_counts_as_crippled_by_the_damage_she_left_with() {
        use crate::refdata::{ShipClass, ShipKind};
        let class = ShipClass {
            id: ShipClassId::new(1),
            name: "Cruiser".to_string(),
            kind: ShipKind::Cruiser,
            cruise_speed_kn: n(16),
            max_speed_kn: n(20),
            fuel_capacity_t: n(2000),
            endurance_nm: n(8000),
            cargo_capacity_t: Fixed::ZERO,
            main_guns: 0,
            gun_rounds_per_min: Fixed::ZERO,
            gun_rounds_per_gun: 0,
            gun_damage: Fixed::ZERO,
            torpedo_tubes: 0,
            torpedo_tubes_one_side: 0,
            torpedo_damage: Fixed::ZERO,
            toughness: n(100),
            radar: false,
            aircraft_capacity: 0,
            anti_aircraft: 0,
            troop_capacity_men: 0,
            fuels_at_sea: false,
        };
        let mut ref_data = RefData::for_tests();
        ref_data.ship_classes.insert(class.id, class);
        let mut truth = TruthState::default();
        // Ship 1 is at the yard with her propulsion out; ship 2 is at the
        // yard with nothing out; ship 3 is sunk.
        let mut crippled = ship(1, Side::Japanese);
        crippled.location = ShipLocation::Yard(TaskForceId::new(1));
        crippled.systems.propulsion = SystemState::Out;
        let mut whole = ship(2, Side::Japanese);
        whole.location = ShipLocation::Yard(TaskForceId::new(1));
        let mut sunk = ship(3, Side::Japanese);
        sunk.location = ShipLocation::Sunk;
        for ship in [crippled, whole, sunk] {
            truth.ships.insert(ship.id, ship);
        }
        let tallies = tallies(&truth, &EventLog::default(), &ref_data);
        let taken = &tallies[&Side::Allied];
        assert_eq!(taken.sunk.get(&ShipKind::Cruiser), Some(&1));
        assert_eq!(taken.crippled.get(&ShipKind::Cruiser), Some(&1));
    }

    // -----------------------------------------------------------------
    // Decision 0088: ships out of action. The scenario's hand calculation
    // is in `tests/scenario_20b_out_of_action.rs`; these are the cases it
    // cannot reach. The yard figures are 2, 5 and 30 days.
    // -----------------------------------------------------------------

    fn yard_ref_data() -> RefData {
        use crate::refdata::{ShipClass, SurfaceCombatFigures};
        let class = ShipClass {
            id: ShipClassId::new(1),
            name: "Cruiser".to_string(),
            kind: ShipKind::Cruiser,
            cruise_speed_kn: n(16),
            max_speed_kn: n(20),
            fuel_capacity_t: n(2000),
            endurance_nm: n(8000),
            cargo_capacity_t: Fixed::ZERO,
            main_guns: 0,
            gun_rounds_per_min: Fixed::ZERO,
            gun_rounds_per_gun: 0,
            gun_damage: Fixed::ZERO,
            torpedo_tubes: 0,
            torpedo_tubes_one_side: 0,
            torpedo_damage: Fixed::ZERO,
            toughness: n(100),
            radar: false,
            aircraft_capacity: 0,
            anti_aircraft: 0,
            troop_capacity_men: 0,
            fuels_at_sea: false,
        };
        let mut ref_data = RefData::for_tests();
        ref_data.ship_classes.insert(class.id, class);
        let mut figures = SurfaceCombatFigures::from_surface_combat_toml();
        figures.yard_days_per_flotation_point = n(2);
        figures.yard_days_per_system_degraded = n(5);
        figures.yard_days_per_system_out = n(30);
        ref_data.surface_combat = figures;
        ref_data
    }

    fn left_for_yard(log: &mut EventLog, day: u32, ship: u32, days: u32) {
        log.record(
            day,
            None,
            EventKind::ForceLeftForYard {
                task_force: TaskForceId::new(1),
                base: BaseId::new(1),
                passage_days: 1,
                ships: vec![(ShipId::new(ship), days)],
                days_away: 1 + days,
                return_day: day + 1 + days,
            },
            Vec::new(),
            None,
        );
    }

    fn out_of_action_objectives(horizon_days: u32) -> Objectives {
        let mut objectives = one_side(Objective::ShipsOutOfAction(ShipPoints(BTreeMap::from([(
            ShipKind::Cruiser,
            n(2),
        )]))));
        objectives.horizon_days = horizon_days;
        objectives
    }

    #[test]
    fn a_ship_sunk_after_a_yard_trip_is_counted_as_sunk_and_not_out_of_action() {
        let ref_data = yard_ref_data();
        let mut truth = TruthState::default();
        let mut lost = ship(1, Side::Japanese);
        lost.location = ShipLocation::Sunk;
        truth.ships.insert(lost.id, lost);
        let mut log = EventLog::default();
        left_for_yard(&mut log, 2, 1, 45);
        let tallies = tallies(&truth, &log, &ref_data);
        let taken = &tallies[&Side::Allied];
        assert_eq!(taken.sunk.get(&ShipKind::Cruiser), Some(&1));
        assert!(taken.out_of_action.is_empty());
        let result = score(&out_of_action_objectives(60), &tallies);
        let line = &result.allied.objectives[0];
        assert_eq!((line.count, line.points), (Fixed::ZERO, Fixed::ZERO));
        assert!(line.ships_out.is_empty());
    }

    #[test]
    fn a_ship_that_left_with_45_days_and_came_back_damaged_has_51_days_out() {
        let ref_data = yard_ref_data();
        let mut truth = TruthState::default();
        let mut back = ship(1, Side::Japanese);
        back.flotation_damage = n(3);
        truth.ships.insert(back.id, back);
        let mut log = EventLog::default();
        left_for_yard(&mut log, 3, 1, 45);
        let tallies = tallies(&truth, &log, &ref_data);
        let line = tallies[&Side::Allied].out_of_action[&ShipId::new(1)];
        assert_eq!((line.at_end, line.left_with, line.days_out()), (6, 45, 51));
        let result = score(&out_of_action_objectives(60), &tallies);
        let score = &result.allied.objectives[0];
        assert_eq!(score.horizon_days, Some(60));
        assert_eq!(score.ships_out.len(), 1);
        let out = score.ships_out[0];
        assert_eq!(
            (out.ship, out.kind, out.days_out, out.share, out.points),
            (ShipId::new(1), ShipKind::Cruiser, 51, fx("0.85"), fx("1.7"))
        );
        assert_eq!(
            (
                score.count,
                score.points,
                score.by_kind.get(&ShipKind::Cruiser)
            ),
            (n(1), fx("1.7"), Some(&1))
        );
    }

    #[test]
    fn a_ship_that_left_twice_has_both_trips_counted_and_a_share_of_at_most_1() {
        let ref_data = yard_ref_data();
        let mut truth = TruthState::default();
        let twice = ship(1, Side::Japanese);
        truth.ships.insert(twice.id, twice);
        let mut log = EventLog::default();
        left_for_yard(&mut log, 2, 1, 20);
        left_for_yard(&mut log, 30, 1, 50);
        let tallies = tallies(&truth, &log, &ref_data);
        let line = tallies[&Side::Allied].out_of_action[&ShipId::new(1)];
        assert_eq!((line.at_end, line.left_with, line.days_out()), (0, 70, 70));
        let result = score(&out_of_action_objectives(60), &tallies);
        let out = result.allied.objectives[0].ships_out[0];
        assert_eq!((out.share, out.points), (Fixed::ONE, n(2)));
    }

    #[test]
    fn a_ship_at_the_yard_at_the_end_counts_nothing_at_the_end_and_what_she_left_with() {
        let ref_data = yard_ref_data();
        let mut truth = TruthState::default();
        let mut at_yard = ship(1, Side::Japanese);
        at_yard.location = ShipLocation::Yard(TaskForceId::new(1));
        at_yard.flotation_damage = n(12);
        truth.ships.insert(at_yard.id, at_yard);
        let mut log = EventLog::default();
        left_for_yard(&mut log, 2, 1, 24);
        let tallies = tallies(&truth, &log, &ref_data);
        let line = tallies[&Side::Allied].out_of_action[&ShipId::new(1)];
        assert_eq!((line.at_end, line.left_with, line.days_out()), (0, 24, 24));
    }

    #[test]
    fn a_whole_ship_that_never_left_is_not_listed_and_a_kind_without_points_scores_nothing() {
        let ref_data = yard_ref_data();
        let mut truth = TruthState::default();
        truth.ships.insert(ShipId::new(1), ship(1, Side::Japanese));
        let mut hurt = ship(2, Side::Japanese);
        hurt.flotation_damage = n(5);
        truth.ships.insert(hurt.id, hurt);
        let tallies = tallies(&truth, &EventLog::default(), &ref_data);
        assert_eq!(
            tallies[&Side::Allied]
                .out_of_action
                .keys()
                .copied()
                .collect::<Vec<_>>(),
            vec![ShipId::new(2)]
        );
        let mut objectives = out_of_action_objectives(60);
        objectives.allied.objectives = vec![Objective::ShipsOutOfAction(ShipPoints::default())];
        let result = score(&objectives, &tallies);
        let line = &result.allied.objectives[0];
        assert_eq!((line.count, line.points), (n(1), Fixed::ZERO));
        assert_eq!(line.ships_out[0].days_out, 10);
        assert_eq!(line.ships_out[0].points, Fixed::ZERO);
    }

    #[test]
    fn known_progress_gives_nothing_for_ships_out_of_action() {
        let objectives = out_of_action_objectives(60);
        let known = known_progress(&objectives.allied, &[], &BTreeMap::new(), &[]);
        assert_eq!(known.len(), 1);
        assert_eq!(
            (
                known[0].kind,
                known[0].basis,
                known[0].count,
                known[0].points
            ),
            (
                "ships_out_of_action",
                KnownBasis::NotObservable,
                Fixed::ZERO,
                None
            )
        );
    }

    // -----------------------------------------------------------------
    // Submarines sunk (decision 0218, 32).
    // -----------------------------------------------------------------

    fn boat_of(
        id: u32,
        side: Side,
        condition: crate::state::SubmarineCondition,
    ) -> crate::state::Submarine {
        crate::state::Submarine {
            id: crate::ids::SubmarineId::new(id),
            name: format!("Boat {id}"),
            side,
            class: crate::ids::SubmarineClassId::new(1),
            hex: Hex::new(0, 0),
            station: Hex::new(0, 0),
            passage: None,
            salvoes: 0,
            held_down_until: None,
            condition,
            home: BaseId::new(1),
            leave_day: None,
            enters_day: None,
            available_from: None,
            station_order: None,
        }
    }

    #[test]
    fn submarines_sunk_counts_the_enemy_boats_sunk_and_a_boat_sent_home_scores_nothing() {
        use crate::state::SubmarineCondition::{Damaged, Home, Sound, Sunk};
        let mut truth = TruthState::default();
        for (id, side, condition) in [
            (1, Side::Japanese, Sunk),
            (2, Side::Japanese, Sunk),
            (3, Side::Japanese, Home),
            (4, Side::Japanese, Damaged),
            (5, Side::Japanese, Sound),
            (6, Side::Allied, Sunk),
            (7, Side::Allied, Home),
        ] {
            truth.submarines.insert(
                crate::ids::SubmarineId::new(id),
                boat_of(id, side, condition),
            );
        }
        let log = EventLog::default();
        let tallies = tallies(&truth, &log, &RefData::for_tests());
        // A side's tally holds the enemy's boats it sank.
        assert_eq!(tallies[&Side::Allied].submarines_sunk, 2);
        assert_eq!(tallies[&Side::Japanese].submarines_sunk, 1);
        let objectives = one_side(Objective::SubmarinesSunk { points: fx("2.5") });
        let result = score(&objectives, &tallies);
        let line = &result.allied.objectives[0];
        assert_eq!(line.kind, "submarines_sunk");
        assert_eq!((line.count, line.points), (n(2), n(5)));
        assert_eq!(result.japanese.total, Fixed::ZERO);
        // The side that hunted is told nothing of the result.
        let known = known_progress(&objectives.allied, &[], &BTreeMap::new(), &[]);
        assert_eq!(
            (
                known[0].kind,
                known[0].basis,
                known[0].count,
                known[0].points
            ),
            (
                "submarines_sunk",
                KnownBasis::NotObservable,
                Fixed::ZERO,
                None
            )
        );
    }

    // -----------------------------------------------------------------
    // Men landed (decision 0186), on made-up logs read by `tallies`.
    // -----------------------------------------------------------------

    fn men_event(landing: bool, unit: u32, ship: u32, hex: Hex, men: u32) -> EventKind {
        let (unit, ship, task_force) = (
            LandUnitId::new(unit),
            ShipId::new(ship),
            TaskForceId::new(1),
        );
        if landing {
            EventKind::MenLanded {
                unit,
                ship,
                task_force,
                hex,
                men,
                aboard: 0,
                ashore: men,
            }
        } else {
            EventKind::MenEmbarked {
                unit,
                ship,
                task_force,
                hex,
                men,
                aboard: men,
                ashore: 0,
            }
        }
    }

    /// Base 1 in hex (2,0), held by the Allied side; ship 1 Allied, ships 2
    /// and 3 Japanese. Each event is (landing, unit, ship, hex, men).
    fn men_landed_tallies(events: &[(bool, u32, u32, Hex, u32)]) -> BTreeMap<Side, Tally> {
        let mut truth = TruthState::default();
        let mut taivu = base(1, Side::Allied, 0);
        taivu.hex = Hex::new(2, 0);
        truth.bases.insert(BaseId::new(1), taivu);
        truth.ships.insert(ShipId::new(1), ship(1, Side::Allied));
        truth.ships.insert(ShipId::new(2), ship(2, Side::Japanese));
        truth.ships.insert(ShipId::new(3), ship(3, Side::Japanese));
        let mut log = EventLog::default();
        for (landing, unit, ship, hex, men) in events {
            log.record(
                1,
                None,
                men_event(*landing, *unit, *ship, *hex, *men),
                Vec::new(),
                None,
            );
        }
        tallies(&truth, &log, &RefData::for_tests())
    }

    fn men_landed_at(tallies: &BTreeMap<Side, Tally>, side: Side) -> u32 {
        tallies[&side]
            .men_landed
            .get(&BaseId::new(1))
            .copied()
            .unwrap_or(0)
    }

    #[test]
    fn men_landed_are_counted_for_the_side_of_the_ship_in_the_base_hex_alone() {
        let (h, k) = (Hex::new(2, 0), Hex::new(3, 0));
        let t = men_landed_tallies(&[
            (true, 1, 2, h, 350),
            (true, 2, 3, h, 152),
            (true, 3, 2, k, 600),
            (true, 4, 1, h, 200),
            (false, 4, 1, h, 50),
        ]);
        // The Japanese ships: 350 + 152 in the base's hex, not the 600 in K.
        assert_eq!(men_landed_at(&t, Side::Japanese), 502);
        // The Allied ship: 200 landed, 50 taken off.
        assert_eq!(men_landed_at(&t, Side::Allied), 150);
    }

    #[test]
    fn men_taken_off_lower_the_count_unit_by_unit_and_never_below_nothing() {
        let (h, k) = (Hex::new(2, 0), Hex::new(3, 0));
        // Landed, marched off, embarked at K, landed again: 350, not 700.
        let t = men_landed_tallies(&[
            (true, 1, 2, h, 350),
            (false, 1, 2, k, 350),
            (true, 1, 2, h, 350),
        ]);
        assert_eq!(men_landed_at(&t, Side::Japanese), 350);
        // Embarked before any landing lowers nothing; another unit's men
        // embarked lower nothing; more embarked than landed stops at 0.
        let t = men_landed_tallies(&[
            (false, 1, 2, h, 100),
            (true, 1, 2, h, 350),
            (true, 2, 2, h, 600),
            (false, 3, 3, h, 120),
            (false, 1, 3, k, 400),
        ]);
        assert_eq!(men_landed_at(&t, Side::Japanese), 600);
        // The other side's ship embarking these men changes nothing.
        let t = men_landed_tallies(&[(true, 1, 2, h, 350), (false, 1, 1, h, 350)]);
        assert_eq!(men_landed_at(&t, Side::Japanese), 350);
        assert_eq!(men_landed_at(&t, Side::Allied), 0);
    }

    #[test]
    fn men_landed_score_for_each_hundred_men_and_are_known_exactly() {
        let h = Hex::new(2, 0);
        let objective = Objective::MenLanded {
            base: BaseId::new(1),
            points_per_100_men: n(1),
        };
        let mut objectives = one_side(objective.clone());
        objectives.japanese.objectives.push(objective);
        let events = [
            (true, 1, 2, h, 350),
            (false, 1, 2, h, 120),
            (true, 2, 3, h, 48),
        ];
        let result = score(&objectives, &men_landed_tallies(&events));
        let line = &result.japanese.objectives[0];
        assert_eq!((line.kind, line.base), ("men_landed", Some(BaseId::new(1))));
        assert_eq!((line.count, line.points), (n(278), fx("2.78")));
        // What the Japanese side sees of its own men, whole.
        let seen: Vec<SideEvent> = events
            .iter()
            .enumerate()
            .map(|(i, (landing, unit, ship, hex, men))| SideEvent {
                id: crate::ids::EventId::new(i as u32 + 1),
                number: i as u32 + 1,
                order_number: None,
                day: 1,
                pulse: None,
                kind: SideEventKind::Whole(men_event(*landing, *unit, *ship, *hex, *men)),
                causes: Vec::new(),
                hidden_causes: false,
                breakdown: None,
            })
            .collect();
        let hexes = BTreeMap::from([(BaseId::new(1), h)]);
        let known = known_progress(&objectives.japanese, &[], &hexes, &seen);
        assert_eq!(
            (known[0].basis, known[0].count, known[0].points),
            (KnownBasis::Exact, n(278), Some(fx("2.78")))
        );
        // A part of 100 scores its part, at another worth.
        assert_eq!(men_lost_points(48, fx("0.5")), fx("0.24"));
    }
}
