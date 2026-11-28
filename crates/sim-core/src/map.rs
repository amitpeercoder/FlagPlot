//! The hex map: what each hex is and what sites it holds, the shortest sea
//! paths over it (decisions 10 to 15 of
//! `docs/decisions/0017-map-and-pathfinding.md`), and the land links men can
//! march along (decisions 1 and 2 of
//! `docs/decisions/0094-marching-overland.md`).

use std::collections::{BTreeMap, BTreeSet, VecDeque};
use std::sync::{Arc, Mutex, MutexGuard, PoisonError};

use crate::fixed::Fixed;
use crate::hex::{Hex, HEX_NM};

/// What a hex is made of.
#[derive(Clone, Copy, PartialEq, Eq, PartialOrd, Ord, Hash, Debug)]
pub enum HexKind {
    DeepSea,
    ShallowSea,
    Coast,
    Land,
}

impl HexKind {
    /// A stable number for the kind. Part of the state hash.
    pub const fn code(self) -> u8 {
        match self {
            HexKind::DeepSea => 1,
            HexKind::ShallowSea => 2,
            HexKind::Coast => 3,
            HexKind::Land => 4,
        }
    }
}

/// Ground cover on a hex that has land.
#[derive(Clone, Copy, PartialEq, Eq, PartialOrd, Ord, Hash, Debug)]
pub enum Terrain {
    Clear,
    Jungle,
    Mountain,
    Atoll,
}

/// Reference data for one hex.
#[derive(Clone, PartialEq, Eq, Debug)]
pub struct HexData {
    pub kind: HexKind,
    pub terrain: Option<Terrain>,
    /// 0 means no port. Sizes run 1 to 10.
    pub port_size: u8,
    /// 0 means no airfield. Sizes run 1 to 10.
    pub airfield_size: u8,
    pub anchorage: bool,
    /// Latitude of the hex centre in degrees, south negative. Reference data
    /// from the generated map; not hashed, like the rest of the map.
    pub lat: Option<Fixed>,
    /// Longitude of the hex centre in degrees, west negative. Reference data
    /// from the generated map; not hashed.
    pub lon: Option<Fixed>,
    /// Share of the hex that is land, in whole percent, rounded down (0 to
    /// 100). Reference data from the generated map; not hashed.
    pub land_percent: u8,
    /// Sides of the hex that ships cannot cross, indexed like
    /// [`Hex::DIRECTIONS`] (decision 0017, decision 7). Reference data; not
    /// hashed. A side is closed if either hex marks it, so a one-sided file
    /// error cannot open it ([`Map::can_step`]).
    pub closed_sides: [bool; 6],
}

impl HexData {
    pub const fn open_sea() -> HexData {
        HexData {
            kind: HexKind::DeepSea,
            terrain: None,
            port_size: 0,
            airfield_size: 0,
            anchorage: false,
            lat: None,
            lon: None,
            land_percent: 0,
            closed_sides: [false; 6],
        }
    }

    /// Whether ships can enter the hex.
    pub const fn is_navigable(&self) -> bool {
        matches!(
            self.kind,
            HexKind::DeepSea | HexKind::ShallowSea | HexKind::Coast
        )
    }
}

/// The most fields of distances by sea a map keeps (decision 0244, rule 9).
/// A field of the wide map is about a quarter of a megabyte as a sorted map,
/// so 256 of them bound the store near 64 megabytes there and near 10 on the
/// present map. When a field would be the 257th the store is emptied first;
/// which fields are kept can never change a result, so emptying whole is the
/// simplest rule that cannot be wrong. A figure of the engine, not of a game.
const KEPT_FIELDS_MAX: usize = 256;

/// A field of distances by sea, shared (decision 0244).
type Field = Arc<BTreeMap<Hex, u32>>;

/// What a store holds: the fields and the two counts of decision 0244, rule
/// 10. Under threads the counts and the moment the store is emptied depend on
/// timing; nothing that plays a game reads them.
#[derive(Default)]
struct Kept {
    fields: BTreeMap<Hex, Field>,
    worked: u64,
    emptied: u64,
}

/// The fields of distances by sea a map has worked, by target (decision
/// 0244). Not state: a field is a function of the map alone, so the store is
/// never hashed, saved or compared, and is shared by every copy of a map
/// (rule 6). Read only through [`Map::sea_field`] (rule 11).
struct FieldStore {
    /// False for a map that keeps nothing ([`Map::keeping_nothing`]).
    keeps: bool,
    /// The one empty field handed back for a target ships cannot enter or
    /// that is off the map (rule 8a).
    empty: Field,
    kept: Mutex<Kept>,
}

impl FieldStore {
    fn new(keeps: bool) -> FieldStore {
        FieldStore {
            keeps,
            empty: Arc::new(BTreeMap::new()),
            kept: Mutex::new(Kept::default()),
        }
    }

    /// The lock, read through if poisoned: a field goes in whole or not at
    /// all, so a panic elsewhere leaves nothing half-made (rule 5). The guard
    /// is never held across a call out of this file's store code.
    fn lock(&self) -> MutexGuard<'_, Kept> {
        self.kept.lock().unwrap_or_else(PoisonError::into_inner)
    }
}

impl Default for FieldStore {
    fn default() -> FieldStore {
        FieldStore::new(true)
    }
}

/// The whole map. Read-only once a game starts.
///
/// It keeps the fields of distances by sea it has worked (decision 0244): see
/// [`Map::sea_field`]. Every change to a map goes through `Map::changing`
/// (rule 7), so that the store is let go of; a method added later that
/// changes a map must do the same.
#[derive(Clone, Default)]
pub struct Map {
    hexes: BTreeMap<Hex, HexData>,
    /// The land links (decision 1 of 0094), each pair with the lower hex
    /// first. Reference data, like the rest of the map: not hashed. A map
    /// with none allows no march.
    land_links: BTreeSet<(Hex, Hex)>,
    /// The islands a scenario names (decision 0151, 1), by number. Data, on
    /// both sides' maps, as the map is: nothing of it changes in a game, and
    /// it is not hashed (item 2).
    islands: BTreeMap<u32, Island>,
    /// The fields worked by sea (decision 0244). Not part of what a map is:
    /// ignored by `PartialEq` and `Debug`.
    store: Arc<FieldStore>,
}

impl PartialEq for Map {
    fn eq(&self, other: &Map) -> bool {
        self.hexes == other.hexes
            && self.land_links == other.land_links
            && self.islands == other.islands
    }
}

impl Eq for Map {}

impl std::fmt::Debug for Map {
    fn fmt(&self, f: &mut std::fmt::Formatter<'_>) -> std::fmt::Result {
        f.debug_struct("Map")
            .field("hexes", &self.hexes)
            .field("land_links", &self.land_links)
            .field("islands", &self.islands)
            .finish()
    }
}

/// What [`Map::changing`] hands out: the parts of a map a change may write.
struct Changing<'a> {
    hexes: &'a mut BTreeMap<Hex, HexData>,
    land_links: &'a mut BTreeSet<(Hex, Hex)>,
    islands: &'a mut BTreeMap<u32, Island>,
}

/// One named place of an island (decision 0151, 1): a base, which means its
/// hex, or a coast hex. The loader writes the hex of a base's place, so that
/// both sides read the same hex whoever holds the base.
#[derive(Clone, Copy, PartialEq, Eq, Debug)]
pub struct IslandPlace {
    /// The base the scenario names, or `None` for a bare coast hex.
    pub base: Option<crate::ids::BaseId>,
    pub hex: Hex,
}

/// An island a scenario names (decision 0151, 1): a number, a name and its
/// places in order. The loader refuses one with no place, a place off the
/// map and a number used twice.
#[derive(Clone, PartialEq, Eq, Debug)]
pub struct Island {
    pub number: u32,
    pub name: String,
    pub places: Vec<IslandPlace>,
}

/// Whether a hex has land men can stand on: land or coast.
const fn holds_land(kind: HexKind) -> bool {
    matches!(kind, HexKind::Land | HexKind::Coast)
}

impl Map {
    pub fn new() -> Map {
        Map::default()
    }

    /// Adds an island (decision 0151, 1), replacing any earlier one of its
    /// number. The loader checks it.
    pub fn add_island(&mut self, island: Island) {
        self.changing().islands.insert(island.number, island);
    }

    /// The island of that number, if the scenario names one.
    pub fn island(&self, number: u32) -> Option<&Island> {
        self.islands.get(&number)
    }

    /// Every island the scenario names, by number.
    pub fn islands(&self) -> impl Iterator<Item = &Island> + '_ {
        self.islands.values()
    }

    /// Adds a hex, replacing any earlier data for it.
    pub fn insert(&mut self, hex: Hex, data: HexData) {
        self.changing().hexes.insert(hex, data);
    }

    /// The one way into the parts of a map for writing (decision 0244, rule
    /// 7). It first gives the map a new empty store of its own, if the
    /// present one is shared or holds something, so that no copy's change
    /// disturbs the map it was copied from and no field outlives the map it
    /// was worked on. A map that keeps nothing keeps nothing still. The
    /// loader, which builds a map hex by hex, pays nothing: its store is its
    /// own and empty.
    fn changing(&mut self) -> Changing<'_> {
        let keeps = self.store.keeps;
        let letting_go = match Arc::get_mut(&mut self.store) {
            Some(store) => {
                let kept = store.kept.get_mut().unwrap_or_else(PoisonError::into_inner);
                !kept.fields.is_empty()
            }
            None => true,
        };
        if letting_go {
            self.store = Arc::new(FieldStore::new(keeps));
        }
        Changing {
            hexes: &mut self.hexes,
            land_links: &mut self.land_links,
            islands: &mut self.islands,
        }
    }

    /// This map, made to keep no fields: every [`Map::sea_field`] is worked
    /// afresh. For a test that holds a game the same with and without the
    /// store (decision 0244, rule 17).
    #[doc(hidden)]
    pub fn keeping_nothing(mut self) -> Map {
        self.store = Arc::new(FieldStore::new(false));
        self
    }

    /// How many fields this map's store has worked and kept, for a test and
    /// `sim-cli` only (decision 0244, rules 10 and 11a). Under threads the
    /// count depends on timing.
    #[doc(hidden)]
    pub fn fields_worked(&self) -> u64 {
        self.store.lock().worked
    }

    /// How many times the bound emptied the store ([`KEPT_FIELDS_MAX`]); an
    /// emptying by [`Map::empty_the_store`] is not counted. For a test and
    /// `sim-cli` only.
    #[doc(hidden)]
    pub fn store_emptied(&self) -> u64 {
        self.store.lock().emptied
    }

    /// Lets go of every field kept. Costs time and changes nothing else.
    #[doc(hidden)]
    pub fn empty_the_store(&self) {
        self.store.lock().fields.clear();
    }

    pub fn get(&self, hex: Hex) -> Option<&HexData> {
        self.hexes.get(&hex)
    }

    pub fn contains(&self, hex: Hex) -> bool {
        self.hexes.contains_key(&hex)
    }

    /// True when the hex is on the map and ships can enter it.
    pub fn is_navigable(&self, hex: Hex) -> bool {
        self.get(hex).is_some_and(HexData::is_navigable)
    }

    /// The one rule for a ship's step (decision 0017, decisions 7 and 10):
    /// true when `from` and its neighbour in `direction` (an index into
    /// [`Hex::DIRECTIONS`]) are both on the map and navigable, and neither
    /// hex marks the side between them closed. Checking both marks means a
    /// one-sided error in a file cannot open a side. The relation is
    /// symmetric: `can_step(a, d)` equals `can_step(neighbour, (d + 3) % 6)`,
    /// because the opposite of direction `d` is `(d + 3) % 6`. A `direction`
    /// above 5 is false.
    pub fn can_step(&self, from: Hex, direction: usize) -> bool {
        let Some((dq, dr)) = Hex::DIRECTIONS.get(direction) else {
            return false;
        };
        let neighbor = Hex::new(from.q + dq, from.r + dr);
        let (Some(here), Some(there)) = (self.get(from), self.get(neighbor)) else {
            return false;
        };
        here.is_navigable()
            && there.is_navigable()
            && !here.closed_sides[direction]
            && !there.closed_sides[(direction + 3) % 6]
    }

    /// The fewest steps from every reachable hex to `target`, over hexes that
    /// are on the map and that ships can enter (decision 0017, decision 10).
    ///
    /// A breadth-first search from the target, taking neighbours in
    /// [`Hex::DIRECTIONS`] order, never crossing a closed side
    /// ([`Map::can_step`]). A hex missing from the result cannot reach
    /// the target. If the target is off the map or ships cannot enter it, the
    /// result is empty: a land or off-map target is unreachable from
    /// everywhere. The target itself is at distance 0.
    ///
    /// A copy of the kept field ([`Map::sea_field`], decision 0244); a caller
    /// that only reads should take the shared field and save the copy.
    pub fn sea_distances_to(&self, target: Hex) -> BTreeMap<Hex, u32> {
        self.sea_field(target).as_ref().clone()
    }

    /// The field [`Map::sea_distances_to`] gives, shared and kept (decision
    /// 0244). Worked by [`Map::sea_distances_fresh`] the first time it is
    /// asked for and handed back as it was every time after, until the map is
    /// changed. A target ships cannot enter, or that is off the map, is not
    /// kept: one shared empty field is handed back (rule 8a). The store holds
    /// at most [`KEPT_FIELDS_MAX`] fields and is emptied whole when a field
    /// would be one more (rule 9).
    ///
    /// The search runs with the lock let go, so two threads may both search
    /// for one target; both get the same field and one is kept (rule 5).
    pub fn sea_field(&self, target: Hex) -> Field {
        if !self.is_navigable(target) {
            return Arc::clone(&self.store.empty);
        }
        let store = &self.store;
        if !store.keeps {
            return Arc::new(self.sea_distances_fresh(target));
        }
        if let Some(field) = store.lock().fields.get(&target) {
            return Arc::clone(field);
        }
        let worked: Field = Arc::new(self.sea_distances_fresh(target));
        let mut kept = store.lock();
        if let Some(field) = kept.fields.get(&target) {
            return Arc::clone(field);
        }
        if kept.fields.len() >= KEPT_FIELDS_MAX {
            kept.fields.clear();
            kept.emptied += 1;
        }
        kept.fields.insert(target, Arc::clone(&worked));
        kept.worked += 1;
        worked
    }

    /// The search itself, worked afresh and never reading or filling the
    /// store (decision 0244, rule 2): what [`Map::sea_field`] must always
    /// equal. For a test; code that plays a game asks [`Map::sea_field`].
    #[doc(hidden)]
    pub fn sea_distances_fresh(&self, target: Hex) -> BTreeMap<Hex, u32> {
        let mut distances = BTreeMap::new();
        if !self.is_navigable(target) {
            return distances;
        }
        distances.insert(target, 0);
        let mut queue = VecDeque::new();
        queue.push_back(target);
        while let Some(hex) = queue.pop_front() {
            let next = distances[&hex] + 1;
            for (direction, neighbor) in hex.neighbors().into_iter().enumerate() {
                // The ship would move from `neighbor` to `hex`. `can_step`
                // is symmetric, so testing the step out of `hex` is the same
                // test as the step into it.
                if !distances.contains_key(&neighbor) && self.can_step(hex, direction) {
                    distances.insert(neighbor, next);
                    queue.push_back(neighbor);
                }
            }
        }
        distances
    }

    /// The fewest steps by sea from `from` to `to`, or `None` when ships
    /// cannot get from one to the other.
    pub fn sea_distance(&self, from: Hex, to: Hex) -> Option<u32> {
        self.sea_field(to).get(&from).copied()
    }

    /// The next hex on the path from `from` to `target`: the first neighbour
    /// of `from`, in [`Hex::DIRECTIONS`] order, whose sea distance to the
    /// target is one less than `from`'s (decision 0017, decision 10).
    ///
    /// `None` when `from` is the target, or the target cannot be reached
    /// from `from`. On open water this is [`Hex::step_toward`] (decision 11).
    pub fn next_step(&self, from: Hex, target: Hex) -> Option<Hex> {
        self.next_step_in(&self.sea_field(target), from)
    }

    /// The step rule on a distance field already computed by
    /// [`Map::sea_distances_to`]. The one implementation of the rule:
    /// movement uses it with a field it keeps for the whole waypoint. The
    /// step must also be open ([`Map::can_step`]): a neighbour across a
    /// closed side is never chosen, even if its distance happens to be one
    /// less by another route.
    pub fn next_step_in(&self, distances: &BTreeMap<Hex, u32>, from: Hex) -> Option<Hex> {
        let here = *distances.get(&from)?;
        let wanted = here.checked_sub(1)?;
        from.neighbors()
            .into_iter()
            .enumerate()
            .find(|(direction, neighbor)| {
                distances.get(neighbor) == Some(&wanted) && self.can_step(from, *direction)
            })
            .map(|(_, neighbor)| neighbor)
    }

    /// The path [`Map::next_step_in`] gives from `from` to `target`: every hex
    /// entered, in order, ending with `target` (nothing when `from` is
    /// `target`). `None` when ships cannot get from one to the other. It is
    /// the path a force takes along a leg of its route (decision 0017).
    pub fn sea_path(&self, from: Hex, target: Hex) -> Option<Vec<Hex>> {
        let distances = self.sea_field(target);
        distances.get(&from)?;
        let mut hexes = Vec::new();
        let mut here = from;
        while let Some(next) = self.next_step_in(&distances, here) {
            hexes.push(next);
            here = next;
        }
        Some(hexes)
    }

    /// What the step from `from` to its neighbour `next` is charged, in
    /// miles, for a force steaming for `waypoint` (decision 0058, decisions
    /// 1 to 3). `field` is [`Map::sea_distances_to`] of `waypoint`.
    ///
    /// Where the way is clear, that is where the sea path from `from` to the
    /// waypoint has as many steps as there are hexes between them
    /// ([`Hex::distance`]), the step is charged the miles it brings the force
    /// closer in a straight line, `air(from, waypoint) - air(next,
    /// waypoint)` ([`Hex::air_distance_nm`]), and never less than 1. Where
    /// land forces a detour the step is charged [`HEX_NM`] as before. This is
    /// the one place a ship's step is priced; movement, the passage forecast,
    /// `measure` and the briefing all come here.
    pub fn step_charge_nm(
        &self,
        field: &BTreeMap<Hex, u32>,
        from: Hex,
        next: Hex,
        waypoint: Hex,
    ) -> u32 {
        let clear = field.get(&from) == Some(&from.distance(waypoint));
        if clear {
            from.air_distance_nm(waypoint)
                .saturating_sub(next.air_distance_nm(waypoint))
                .max(1)
        } else {
            HEX_NM as u32
        }
    }

    /// The charged miles of the sea path from `from` to `waypoint`: the sum
    /// of the charges of its steps ([`Map::step_charge_nm`]), which is
    /// `air(from, waypoint)` when the way is clear from the start. `field` is
    /// [`Map::sea_distances_to`] of `waypoint`. `None` when ships cannot get
    /// from one to the other, 0 when they are the same hex.
    pub fn sea_charged_nm_in(
        &self,
        field: &BTreeMap<Hex, u32>,
        from: Hex,
        waypoint: Hex,
    ) -> Option<u32> {
        field.get(&from)?;
        let mut miles = 0;
        let mut here = from;
        while let Some(next) = self.next_step_in(field, here) {
            miles += self.step_charge_nm(field, here, next, waypoint);
            here = next;
        }
        Some(miles)
    }

    /// [`Map::sea_charged_nm_in`] for one pair of hexes.
    pub fn sea_charged_nm(&self, from: Hex, to: Hex) -> Option<u32> {
        self.sea_charged_nm_in(&self.sea_field(to), from, to)
    }

    /// Adds a land link between two hexes (decision 1 of 0094). Refused, and
    /// nothing changed, unless the two are neighbours, both are on the map
    /// and both are land or coast, and the link is not already there. The
    /// link runs both ways.
    pub fn add_land_link(&mut self, a: Hex, b: Hex) -> Result<(), String> {
        if !a.neighbors().contains(&b) {
            return Err(format!(
                "land link {a} to {b}: the hexes are not neighbours"
            ));
        }
        for hex in [a, b] {
            match self.get(hex) {
                None => return Err(format!("land link {a} to {b}: {hex} is not on the map")),
                Some(data) if !holds_land(data.kind) => {
                    return Err(format!(
                        "land link {a} to {b}: {hex} is neither land nor coast"
                    ))
                }
                Some(_) => {}
            }
        }
        if self.land_links.contains(&(a.min(b), a.max(b))) {
            return Err(format!("land link {a} to {b} is listed twice"));
        }
        self.changing().land_links.insert((a.min(b), a.max(b)));
        Ok(())
    }

    /// Whether men can march from `from` to `to` (decision 3 of 0094): a land
    /// link joins them. Never true of a hex and itself.
    pub fn has_land_link(&self, from: Hex, to: Hex) -> bool {
        self.land_links.contains(&(from.min(to), from.max(to)))
    }

    /// The hexes joined to `hex` by a land link, in hex order.
    pub fn land_neighbours(&self, hex: Hex) -> Vec<Hex> {
        let mut out: Vec<Hex> = hex
            .neighbors()
            .into_iter()
            .filter(|other| self.has_land_link(hex, *other))
            .collect();
        out.sort();
        out
    }

    /// Every land link, each with the lower hex first, in order.
    pub fn land_links(&self) -> impl Iterator<Item = (Hex, Hex)> + '_ {
        self.land_links.iter().copied()
    }

    pub fn len(&self) -> usize {
        self.hexes.len()
    }

    pub fn is_empty(&self) -> bool {
        self.hexes.is_empty()
    }

    /// All hexes in sorted order.
    pub fn iter(&self) -> impl Iterator<Item = (&Hex, &HexData)> {
        self.hexes.iter()
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    fn hx(q: i32, r: i32) -> Hex {
        Hex::new(q, r)
    }

    /// Open sea over the box `q_range` x `r_range`.
    fn sea(
        q_range: core::ops::RangeInclusive<i32>,
        r_range: core::ops::RangeInclusive<i32>,
    ) -> Map {
        let mut map = Map::new();
        for q in q_range {
            for r in r_range.clone() {
                map.insert(hx(q, r), HexData::open_sea());
            }
        }
        map
    }

    fn make_land(map: &mut Map, hexes: &[(i32, i32)]) {
        for (q, r) in hexes {
            map.insert(
                hx(*q, *r),
                HexData {
                    kind: HexKind::Land,
                    ..HexData::open_sea()
                },
            );
        }
    }

    /// Marks the side of `hex` in `direction` closed in `hex`'s own data
    /// only. The neighbour's data is left alone.
    fn close_one_side(map: &mut Map, hex: Hex, direction: usize) {
        let mut data = map.get(hex).expect("hex is on the map").clone();
        data.closed_sides[direction] = true;
        map.insert(hex, data);
    }

    /// Marks the side between `hex` and its neighbour closed in both.
    fn close_both_sides(map: &mut Map, hex: Hex, direction: usize) {
        close_one_side(map, hex, direction);
        let (dq, dr) = Hex::DIRECTIONS[direction];
        close_one_side(map, hx(hex.q + dq, hex.r + dr), (direction + 3) % 6);
    }

    /// The path `next_step` gives from `from` to `target`, from `from` (not
    /// included) to `target`.
    fn path(map: &Map, from: Hex, target: Hex) -> Vec<Hex> {
        let distances = map.sea_distances_to(target);
        let mut hexes = Vec::new();
        let mut here = from;
        while let Some(next) = map.next_step_in(&distances, here) {
            hexes.push(next);
            here = next;
        }
        assert_eq!(here, target, "the path ends at the target");
        hexes
    }

    fn coast(map: &mut Map, hexes: &[(i32, i32)]) {
        for (q, r) in hexes {
            map.insert(
                hx(*q, *r),
                HexData {
                    kind: HexKind::Coast,
                    ..HexData::open_sea()
                },
            );
        }
    }

    #[test]
    fn a_land_link_joins_two_neighbouring_land_or_coast_hexes_both_ways() {
        let mut map = sea(0..=3, 0..=1);
        coast(&mut map, &[(0, 0), (1, 0)]);
        make_land(&mut map, &[(2, 0)]);
        assert!(map.land_neighbours(hx(0, 0)).is_empty());
        map.add_land_link(hx(1, 0), hx(0, 0))
            .expect("coast to coast");
        map.add_land_link(hx(1, 0), hx(2, 0))
            .expect("coast to land");
        assert!(map.has_land_link(hx(0, 0), hx(1, 0)));
        assert!(map.has_land_link(hx(1, 0), hx(0, 0)));
        assert!(!map.has_land_link(hx(0, 0), hx(0, 0)));
        assert!(!map.has_land_link(hx(0, 0), hx(2, 0)));
        assert_eq!(map.land_neighbours(hx(1, 0)), vec![hx(0, 0), hx(2, 0)]);
        assert_eq!(
            map.land_links().collect::<Vec<_>>(),
            vec![(hx(0, 0), hx(1, 0)), (hx(1, 0), hx(2, 0))]
        );
    }

    #[test]
    fn a_land_link_is_refused_off_the_map_at_sea_between_strangers_or_twice() {
        let mut map = sea(0..=3, 0..=1);
        coast(&mut map, &[(0, 0), (1, 0), (3, 0)]);
        let refused = |map: &mut Map, a: (i32, i32), b: (i32, i32)| {
            let before = map.clone();
            let error = map
                .add_land_link(hx(a.0, a.1), hx(b.0, b.1))
                .expect_err("refused");
            assert_eq!(*map, before, "a refused link changes nothing");
            error
        };
        assert!(refused(&mut map, (0, 0), (3, 0)).contains("not neighbours"));
        assert!(refused(&mut map, (0, 0), (0, 0)).contains("not neighbours"));
        assert!(refused(&mut map, (1, 0), (2, 0)).contains("neither land nor coast"));
        assert!(refused(&mut map, (0, 0), (-1, 0)).contains("not on the map"));
        map.add_land_link(hx(0, 0), hx(1, 0)).expect("sound");
        assert!(refused(&mut map, (1, 0), (0, 0)).contains("twice"));
    }

    #[test]
    fn distances_go_round_a_wall() {
        // q across, r down, north at the top. # is land, T the target.
        //
        //   r=0:   .  .  #  T  .      (0,0) (1,0) (2,0) (3,0) (4,0)
        //   r=1:    .  .  #  .  .     (0,1) (1,1) (2,1) (3,1) (4,1)
        //   r=2:     .  .  .  .  .    (0,2) (1,2) (2,2) (3,2) (4,2)
        //
        // From the target (3,0): (3,1) and (4,0) are 1; (3,2) and (4,1) are
        // 2 ((3,1) -> (3,2), (4,0) -> (4,1)); (2,2) is 2 ((2,2) -> (3,1));
        // (4,2) is 3; (1,2) is 3; (1,1) and (0,2) are 4; (1,0) and (0,1)
        // are 5; (0,0) is 6. The wall hexes are not in the field.
        // The straight line from (1,0) to (3,0) is 2.
        let mut map = sea(0..=4, 0..=2);
        make_land(&mut map, &[(2, 0), (2, 1)]);
        let distances = map.sea_distances_to(hx(3, 0));
        let expected = [
            ((3, 0), 0),
            ((3, 1), 1),
            ((4, 0), 1),
            ((3, 2), 2),
            ((4, 1), 2),
            ((2, 2), 2),
            ((4, 2), 3),
            ((1, 2), 3),
            ((1, 1), 4),
            ((0, 2), 4),
            ((1, 0), 5),
            ((0, 1), 5),
            ((0, 0), 6),
        ];
        assert_eq!(distances.len(), expected.len());
        for ((q, r), steps) in expected {
            assert_eq!(distances.get(&hx(q, r)), Some(&steps), "({q},{r})");
        }
        assert_eq!(map.sea_distance(hx(1, 0), hx(3, 0)), Some(5));
        assert_eq!(hx(1, 0).distance(hx(3, 0)), 2);
        // From (1,0) the directions in order lead to (2,0) land, (2,-1) off
        // the map, (1,-1) off the map, (0,0) at 6, (0,1) at 5, and (1,1) at
        // 4: that is one less than 5, so (1,1).
        assert_eq!(map.next_step(hx(1, 0), hx(3, 0)), Some(hx(1, 1)));
        assert_eq!(map.next_step(hx(3, 0), hx(3, 0)), None);
    }

    /// The map of Part 1 of `tests/scenario_04b_pathfinding.rs`.
    ///
    /// ```text
    ///   q:    -1 0 1 2 3 4 5 6 7 8 9
    ///   r=-3:  . . . . . . . . . . .
    ///   r=-2:  . . . . . . . . . . .
    ///   r=-1:  . . . . . # . . . . .
    ///   r= 0:  . S . . . # . . . T .
    ///   r= 1:  . . . . . # . . . . .
    ///   r= 2:  . . . . . . . . . . .
    ///   r= 3:  . . . . . . . . . . .
    /// ```
    fn island_map() -> Map {
        let mut map = sea(-1..=9, -3..=3);
        make_land(&mut map, &[(4, -1), (4, 0), (4, 1)]);
        map
    }

    #[test]
    fn the_tie_break_table_of_the_architects_hand_calculation() {
        // Target (8,0). Every row is checked against the table in Part 1 of
        // the scenario test: steps left, then the first direction in the
        // order (+1,0) (+1,-1) (0,-1) (-1,0) (-1,+1) (0,+1) that leads to a
        // hex one step nearer.
        let map = island_map();
        let target = hx(8, 0);
        let rows = [
            // (from, steps left, next)
            ((0, 0), 10, (1, 0)),
            ((1, 0), 9, (2, 0)),
            ((2, 0), 8, (3, 0)),
            // (4,0) and (4,-1) are land; (3,-1) is 7 from the target, (2,0)
            // is 8, (2,1) is 7, and (3,1) is 6: the first with 6.
            ((3, 0), 7, (3, 1)),
            // (4,1) and (4,0) are land; (3,0) is 7 and (2,1) is 7; (2,2) is
            // 6, no nearer than (3,1) itself; (0,+1) leads to (3,2), 5.
            ((3, 1), 6, (3, 2)),
            ((3, 2), 5, (4, 2)),
            ((4, 2), 4, (5, 2)),
            ((5, 2), 3, (6, 2)),
            // (7,2) is 2 from the target, not 1: (+1,0) fails and (+1,-1)
            // leads to (7,1), which is 1.
            ((6, 2), 2, (7, 1)),
            // (8,1) is 1 from the target; (+1,-1) leads to (8,0) itself.
            ((7, 1), 1, (8, 0)),
        ];
        for ((fq, fr), steps, (nq, nr)) in rows {
            assert_eq!(
                map.sea_distance(hx(fq, fr), target),
                Some(steps),
                "distance from ({fq},{fr})"
            );
            assert_eq!(
                map.next_step(hx(fq, fr), target),
                Some(hx(nq, nr)),
                "next step from ({fq},{fr})"
            );
        }
        // Ten steps, 400 nm; the straight line is 8 through land.
        assert_eq!(hx(0, 0).distance(target), 8);
        assert_eq!(
            path(&map, hx(0, 0), target),
            vec![
                hx(1, 0),
                hx(2, 0),
                hx(3, 0),
                hx(3, 1),
                hx(3, 2),
                hx(4, 2),
                hx(5, 2),
                hx(6, 2),
                hx(7, 1),
                hx(8, 0),
            ]
        );
    }

    #[test]
    fn a_target_ringed_by_land_is_unreachable() {
        // (2,2) is sea; its six neighbours (3,2) (3,1) (2,1) (1,2) (1,3)
        // (2,3) are land.
        //
        //   r=1:     .  .  #  #  .       (2,1) (3,1) land
        //   r=2:    .  #  T  #  .        (1,2) (3,2) land
        //   r=3:   .  #  #  .  .         (1,3) (2,3) land
        let mut map = sea(0..=4, 0..=4);
        make_land(&mut map, &[(3, 2), (3, 1), (2, 1), (1, 2), (1, 3), (2, 3)]);
        let target = hx(2, 2);
        // Only the target is in the field.
        assert_eq!(map.sea_distances_to(target).len(), 1);
        assert_eq!(map.sea_distance(hx(0, 0), target), None);
        assert_eq!(map.next_step(hx(0, 0), target), None);
        // And the sea inside the ring cannot get out.
        assert_eq!(map.sea_distance(target, hx(0, 0)), None);
        assert_eq!(map.next_step(target, hx(0, 0)), None);
    }

    #[test]
    fn a_land_or_off_map_target_is_unreachable_from_everywhere() {
        let mut map = sea(0..=4, 0..=2);
        make_land(&mut map, &[(2, 1)]);
        assert!(map.sea_distances_to(hx(2, 1)).is_empty());
        assert_eq!(map.sea_distance(hx(0, 0), hx(2, 1)), None);
        assert_eq!(map.next_step(hx(0, 0), hx(2, 1)), None);
        // Off the map.
        assert!(map.sea_distances_to(hx(9, 9)).is_empty());
        assert_eq!(map.sea_distance(hx(0, 0), hx(9, 9)), None);
        assert_eq!(map.next_step(hx(0, 0), hx(9, 9)), None);
        // A start on land or off the map reaches nothing.
        assert_eq!(map.sea_distance(hx(2, 1), hx(0, 0)), None);
        assert_eq!(map.sea_distance(hx(9, 9), hx(0, 0)), None);
    }

    #[test]
    fn on_open_water_the_step_is_the_straight_line_step() {
        // All sea, q 0 to 8 and r 0 to 6: 63 hexes, 63 x 62 ordered pairs.
        // Decision 0017, decision 11: the shortest-path step and the greedy
        // step are the same hex, and the distance is the hex distance.
        let map = sea(0..=8, 0..=6);
        let hexes: Vec<Hex> = map.iter().map(|(hex, _)| *hex).collect();
        assert_eq!(hexes.len(), 63);
        for target in &hexes {
            let distances = map.sea_distances_to(*target);
            for from in &hexes {
                assert_eq!(distances.get(from), Some(&from.distance(*target)));
                if from == target {
                    assert_eq!(map.next_step_in(&distances, *from), None);
                } else {
                    assert_eq!(
                        map.next_step(*from, *target),
                        Some(from.step_toward(*target)),
                        "{from} to {target}"
                    );
                }
            }
        }
    }

    #[test]
    fn a_one_hex_strait_forces_the_path_through_it() {
        // Land across q = 2 except the strait at (2,1).
        //
        //   r=0:   S  .  #  .  T        (0,0) (1,0) (2,0) (3,0) (4,0)
        //   r=1:    .  .  =  .  .      (0,1) (1,1) (2,1) (3,1) (4,1)
        //   r=2:     .  .  #  .  .     (0,2) (1,2) (2,2) (3,2) (4,2)
        //
        // (= is the strait.) Steps change q by one at most, so every path
        // visits q = 2, and only (2,1) is open. (0,0) to (2,1) is 3 steps
        // (dq 2, dr 1: (2 + 1 + 3) / 2), and (2,1) to (4,0) is 2 (dq 2, dr
        // -1: (2 + 1 + 1) / 2): 5 in all, against 4 in a straight line.
        // Steps: (1,0) [first direction, and 2 from (2,1)], (1,1) [(2,0) is
        // land, (2,-1), (1,-1) are off the map, (0,0) and (0,1) are no
        // nearer], (2,1), then (3,1) [(+1,0) is 1 from the target], then
        // (4,0) [(+1,0) leads to (4,1), still 1 away; (+1,-1) reaches it].
        let mut map = sea(0..=4, 0..=2);
        make_land(&mut map, &[(2, 0), (2, 2)]);
        let target = hx(4, 0);
        assert_eq!(map.sea_distance(hx(0, 0), target), Some(5));
        assert_eq!(hx(0, 0).distance(target), 4);
        let route = path(&map, hx(0, 0), target);
        assert_eq!(
            route,
            vec![hx(1, 0), hx(1, 1), hx(2, 1), hx(3, 1), hx(4, 0)]
        );
        assert!(route.contains(&hx(2, 1)));
        // Close the strait and the far side is cut off.
        make_land(&mut map, &[(2, 1)]);
        assert_eq!(map.sea_distance(hx(0, 0), target), None);
    }

    #[test]
    fn opposite_directions_are_three_apart() {
        for (d, (dq, dr)) in Hex::DIRECTIONS.iter().enumerate() {
            assert_eq!(Hex::DIRECTIONS[(d + 3) % 6], (-dq, -dr), "direction {d}");
        }
    }

    #[test]
    fn a_closed_side_blocks_a_step_both_ways() {
        // Two hexes side by side; the side between them is direction 0 of
        // (0,0) and direction 3 of (1,0).
        //
        //   r=0:   A  B        A = (0,0), B = (1,0)
        //
        // Open: one step each way. Then three ways to close it: the mark on
        // A alone, on B alone, and on both. Each closes the side both ways.
        let (a, b) = (hx(0, 0), hx(1, 0));
        let open = sea(0..=1, 0..=0);
        assert!(open.can_step(a, 0) && open.can_step(b, 3));
        assert_eq!(open.sea_distance(a, b), Some(1));
        assert_eq!(open.next_step(a, b), Some(b));
        assert_eq!(open.next_step(b, a), Some(a));

        let mut only_a = sea(0..=1, 0..=0);
        close_one_side(&mut only_a, a, 0);
        let mut only_b = sea(0..=1, 0..=0);
        close_one_side(&mut only_b, b, 3);
        let mut both = sea(0..=1, 0..=0);
        close_both_sides(&mut both, a, 0);
        for (name, map) in [("only A", only_a), ("only B", only_b), ("both", both)] {
            assert!(!map.can_step(a, 0), "{name}: A to B");
            assert!(!map.can_step(b, 3), "{name}: B to A");
            assert_eq!(map.sea_distance(a, b), None, "{name}");
            assert_eq!(map.sea_distance(b, a), None, "{name}");
            assert_eq!(map.next_step(a, b), None, "{name}");
            assert_eq!(map.next_step(b, a), None, "{name}");
            // Each hex still reaches itself, and only itself.
            assert_eq!(map.sea_distances_to(a).len(), 1, "{name}");
            assert_eq!(map.sea_distances_to(b).len(), 1, "{name}");
        }
    }

    #[test]
    fn can_step_needs_both_hexes_on_the_map_and_navigable() {
        let mut map = sea(0..=1, 0..=0);
        make_land(&mut map, &[(1, 0)]);
        assert!(!map.can_step(hx(0, 0), 0), "into land");
        assert!(!map.can_step(hx(1, 0), 3), "out of land");
        assert!(!map.can_step(hx(0, 0), 3), "off the map");
        assert!(!map.can_step(hx(5, 5), 0), "from off the map");
        assert!(!map.can_step(hx(0, 0), 6), "no such direction");
    }

    #[test]
    fn can_step_is_symmetric_whatever_is_closed() {
        // A 4 x 3 box with some sides closed in one hex only, some in both,
        // and a land hex.
        let mut map = sea(0..=3, 0..=2);
        close_one_side(&mut map, hx(1, 1), 0);
        close_one_side(&mut map, hx(1, 1), 5);
        close_one_side(&mut map, hx(2, 0), 4);
        close_both_sides(&mut map, hx(0, 1), 1);
        close_one_side(&mut map, hx(3, 2), 3);
        make_land(&mut map, &[(2, 2)]);
        let hexes: Vec<Hex> = map.iter().map(|(hex, _)| *hex).collect();
        let mut closed = 0;
        for hex in hexes {
            for (direction, neighbor) in hex.neighbors().into_iter().enumerate() {
                let step = map.can_step(hex, direction);
                assert_eq!(
                    step,
                    map.can_step(neighbor, (direction + 3) % 6),
                    "{hex} direction {direction}"
                );
                closed += usize::from(!step);
            }
        }
        assert!(closed > 0);
    }

    #[test]
    fn a_ring_of_closed_sides_cuts_off_a_sea_hex() {
        // Every hex is sea, but the six sides of (2,2) are closed: three
        // marked on (2,2) itself and three marked only on the neighbours.
        //
        //   r=1:     .  .  .  .  .       (2,1) (3,1) are its upper neighbours
        //   r=2:    .  .  O  .  .        (1,2) (3,2) its east and west
        //   r=3:   .  .  .  .  .         (1,3) (2,3) its lower neighbours
        let mut map = sea(0..=4, 0..=4);
        let centre = hx(2, 2);
        for direction in 0..3 {
            close_one_side(&mut map, centre, direction);
        }
        for direction in 3..6 {
            let (dq, dr) = Hex::DIRECTIONS[direction];
            let neighbor = hx(centre.q + dq, centre.r + dr);
            close_one_side(&mut map, neighbor, (direction + 3) % 6);
        }
        // Every other hex is sea, so the rest of the map is one piece of 24.
        let outside = map.sea_distances_to(hx(0, 0));
        assert_eq!(outside.len(), 24);
        assert!(!outside.contains_key(&centre));
        assert_eq!(map.sea_distance(centre, hx(0, 0)), None);
        assert_eq!(map.next_step(centre, hx(0, 0)), None);
        // And nothing gets in or out: the field from the ringed hex is
        // itself alone, and each neighbour cannot reach it.
        assert_eq!(map.sea_distances_to(centre).len(), 1);
        for neighbor in centre.neighbors() {
            assert_eq!(map.sea_distance(neighbor, centre), None);
            assert_eq!(map.sea_distance(centre, neighbor), None);
        }
    }

    #[test]
    fn a_strait_is_the_one_open_side_in_a_closed_line() {
        // Two rows, every hex sea. The line between row 0 and row 1 is
        // closed: for each (q,0), direction 5 (to (q,1)) and direction 4
        // (to (q-1,1)). The one exception is direction 5 of (2,0), the
        // strait between (2,0) and (2,1). The marks are on row 0 only.
        //
        //   r=0:   S  .  .  .  .      (0,0) (1,0) (2,0) (3,0) (4,0)
        //   r=1:    T  .  .  .  .     (0,1) (1,1) (2,1) (3,1) (4,1)
        //          wall everywhere between the rows except (2,0)-(2,1)
        //
        // S = (0,0) and T = (0,1) are neighbours, one step apart in a
        // straight line. Every path from row 0 to row 1 crosses at (2,0) to
        // (2,1). (0,0) to (2,0) is 2 steps along the row, the strait is 1,
        // and (2,1) to (0,1) is 2 steps along row 1: 5 in all. The path,
        // taking the first direction that is one nearer at each hex:
        // (1,0), (2,0), (2,1), (1,1), (0,1).
        let mut map = sea(0..=4, 0..=1);
        for q in 0..=4 {
            if q != 2 {
                close_one_side(&mut map, hx(q, 0), 5);
            }
            close_one_side(&mut map, hx(q, 0), 4);
        }
        let (start, target) = (hx(0, 0), hx(0, 1));
        assert_eq!(start.distance(target), 1);
        assert_eq!(map.sea_distance(start, target), Some(5));
        assert_eq!(map.sea_distance(target, start), Some(5));
        assert_eq!(
            path(&map, start, target),
            vec![hx(1, 0), hx(2, 0), hx(2, 1), hx(1, 1), hx(0, 1)]
        );
        // The strait is the only open crossing.
        let crossings = (0..=4)
            .flat_map(|q| [(q, 5usize), (q, 4usize)])
            .filter(|(q, direction)| map.can_step(hx(*q, 0), *direction))
            .count();
        assert_eq!(crossings, 1);
        assert!(map.can_step(hx(2, 0), 5) && map.can_step(hx(2, 1), 2));
        // Without the wall the two are a step apart.
        assert_eq!(sea(0..=4, 0..=1).sea_distance(start, target), Some(1));
    }

    #[test]
    fn next_step_never_crosses_a_closed_side() {
        // A = (0,0), B = (1,0), C = (0,1), T = (1,1). B and C are both
        // neighbours of A and of T.
        //
        //   r=0:   A  B
        //   r=1:    C  T
        //
        // A's neighbours in direction order: (1,0) = B first, then (0,1) = C
        // (direction 5). Both are 1 from T, so the step from A goes to B,
        // the first in order.
        let (a, b, c, t) = (hx(0, 0), hx(1, 0), hx(0, 1), hx(1, 1));
        let open = sea(0..=1, 0..=1);
        let open_field = open.sea_distances_to(t);
        assert_eq!(open_field.get(&a), Some(&2));
        assert_eq!(open_field.get(&b), Some(&1));
        assert_eq!(open_field.get(&c), Some(&1));
        assert_eq!(open.next_step_in(&open_field, a), Some(b));

        // Close the side A-B. B is still 1 from T, and A is still 2 by way
        // of C, so B has distance one less than A and is across a closed
        // side: the step must be C.
        let mut map = sea(0..=1, 0..=1);
        close_one_side(&mut map, a, 0);
        let field = map.sea_distances_to(t);
        assert_eq!(field.get(&a), Some(&2));
        assert_eq!(field.get(&b), Some(&1));
        assert_eq!(map.next_step_in(&field, a), Some(c));
        assert_eq!(map.next_step(a, t), Some(c));

        // The same with the field of the open map, which says B is one
        // nearer: the closed side still stops the step.
        assert_eq!(map.next_step_in(&open_field, a), Some(c));
        // Close A-C as well: both nearer neighbours are across closed
        // sides, so there is no step even on the stale field.
        close_one_side(&mut map, a, 5);
        assert_eq!(map.next_step_in(&open_field, a), None);
        // And the fresh field says A cannot reach T at all.
        assert_eq!(map.sea_distance(a, t), None);
    }

    #[test]
    fn a_clear_way_is_charged_the_air_distance_and_a_step_from_one_to_forty_miles() {
        // The hand calculation of scenario 1: (0,0) to (8,3), 394 miles.
        let map = sea(-1..=9, -1..=4);
        let target = hx(8, 3);
        let field = map.sea_distances_to(target);
        let path = map.sea_path(hx(0, 0), target).unwrap();
        let mut here = hx(0, 0);
        let mut charges = Vec::new();
        for next in &path {
            charges.push(map.step_charge_nm(&field, here, *next, target));
            here = *next;
        }
        assert_eq!(charges, [38, 39, 37, 37, 35, 34, 30, 24, 40, 40, 40]);
        assert_eq!(charges.iter().sum::<u32>(), 394);
        assert_eq!(map.sea_charged_nm(hx(0, 0), target), Some(394));
        assert_eq!(map.sea_charged_nm(target, target), Some(0));
        assert_eq!(map.sea_charged_nm(hx(0, 0), hx(20, 20)), None);
    }

    #[test]
    fn a_detour_round_land_is_charged_a_hex_a_step_until_the_way_is_clear() {
        // A wall at q = 2 from r = -3 to r = 1, open at r = 2.
        let mut map = sea(-1..=6, -3..=3);
        make_land(&mut map, &[(2, -3), (2, -2), (2, -1), (2, 0), (2, 1)]);
        let (from, target) = (hx(0, 0), hx(4, 0));
        let field = map.sea_distances_to(target);
        let steps = field[&from];
        assert!(steps > from.distance(target));
        let path = map.sea_path(from, target).unwrap();
        assert_eq!(path.len() as u32, steps);
        // Not clear from the start: the first step is a hex.
        assert_eq!(map.step_charge_nm(&field, from, path[0], target), 40);
        let charged = map.sea_charged_nm(from, target).unwrap();
        assert!(charged > from.air_distance_nm(target));
        assert!(charged <= 40 * steps);
        // Once past the wall the rest is the straight line.
        let mut here = from;
        let mut clear_from = None;
        for (i, next) in path.iter().enumerate() {
            if field[&here] == here.distance(target) {
                clear_from = Some(i);
                break;
            }
            here = *next;
        }
        // `path[i - 1]` is the first hex from which the way is clear.
        let i = clear_from.expect("the path becomes clear before the target");
        assert!(i > 1);
        let first_clear = path[i - 1];
        // The step into it is a detour step: a hex.
        assert_eq!(
            map.step_charge_nm(&field, path[i - 2], first_clear, target),
            40
        );
        // From there the rest is the straight line.
        assert_eq!(
            map.sea_charged_nm_in(&field, first_clear, target),
            Some(first_clear.air_distance_nm(target))
        );
    }

    // Decision 0244, rule 15: a kept field is the field a fresh search
    // gives. Properties only; no number is worked by hand.

    /// A map with open sea, land, a coast, closed sides (one-sided and
    /// both) and a wall of land that cuts the sea in two.
    fn varied() -> Map {
        let mut map = sea(0..=11, 0..=9);
        make_land(&mut map, &[(3, 3), (4, 3), (4, 2)]);
        coast(&mut map, &[(8, 8), (9, 8)]);
        // A wall down q = 6 cuts the sea in two.
        make_land(&mut map, &(0..=9).map(|r| (6, r)).collect::<Vec<_>>());
        close_both_sides(&mut map, hx(1, 1), 0);
        close_one_side(&mut map, hx(2, 6), 2);
        map
    }

    /// Every hex on the map and a ring of hexes round it.
    fn targets_of(map: &Map) -> Vec<Hex> {
        let mut targets: Vec<Hex> = map.iter().map(|(hex, _)| *hex).collect();
        targets.extend([hx(-1, -1), hx(12, 10), hx(100, 100), hx(0, -1), hx(12, 0)]);
        targets
    }

    #[test]
    fn a_kept_field_is_the_fresh_search_for_every_target_asked_once_and_again() {
        let map = varied();
        for target in targets_of(&map) {
            let fresh = map.sea_distances_fresh(target);
            assert_eq!(*map.sea_field(target), fresh, "first ask, {target}");
            assert_eq!(*map.sea_field(target), fresh, "asked again, {target}");
            assert_eq!(map.sea_distances_to(target), fresh, "the copy, {target}");
            if !map.is_navigable(target) {
                assert!(map.sea_field(target).is_empty(), "{target}");
                assert!(fresh.is_empty(), "{target}");
            }
        }
        // The sea is cut in two: a hex on one side has no way to the other.
        assert_eq!(map.sea_distance(hx(0, 0), hx(11, 0)), None);
    }

    #[test]
    fn a_field_asked_twice_is_worked_once_and_handed_back_shared() {
        let map = varied();
        assert_eq!(map.fields_worked(), 0);
        let first = map.sea_field(hx(1, 1));
        let second = map.sea_field(hx(1, 1));
        assert_eq!(map.fields_worked(), 1);
        assert!(Arc::ptr_eq(&first, &second));
        // The map's own readings go through the same kept field.
        map.sea_distance(hx(0, 0), hx(1, 1));
        map.next_step(hx(0, 0), hx(1, 1));
        map.sea_path(hx(0, 0), hx(1, 1));
        map.sea_charged_nm(hx(0, 0), hx(1, 1));
        assert_eq!(map.fields_worked(), 1);
        // A target ships cannot enter or off the map is never kept.
        map.sea_field(hx(3, 3));
        map.sea_field(hx(100, 100));
        assert_eq!(map.fields_worked(), 1);
    }

    #[test]
    fn a_change_to_a_map_gives_the_field_of_the_changed_map() {
        let mut map = varied();
        let target = hx(0, 0);
        let before = map.sea_field(target);
        assert!(!before.is_empty());
        // A hex turned to land.
        make_land(&mut map, &[(1, 0), (0, 1)]);
        assert_eq!(*map.sea_field(target), map.sea_distances_fresh(target));
        assert_ne!(*map.sea_field(target), *before);
        // A side closed.
        let kept = map.sea_field(hx(5, 5));
        for direction in 0..6 {
            close_both_sides(&mut map, hx(5, 5), direction);
        }
        assert_eq!(*map.sea_field(hx(5, 5)), map.sea_distances_fresh(hx(5, 5)));
        assert_ne!(*map.sea_field(hx(5, 5)), *kept);
        // An island and a land link also let go of what was kept.
        coast(&mut map, &[(0, 5), (1, 5)]);
        map.sea_field(hx(2, 2));
        let worked = map.fields_worked();
        map.add_island(Island {
            number: 1,
            name: "Placeholder".into(),
            places: vec![IslandPlace {
                base: None,
                hex: hx(0, 5),
            }],
        });
        assert_eq!(map.fields_worked(), 0, "a new store, empty");
        assert!(worked > 0);
        map.sea_field(hx(2, 2));
        map.add_land_link(hx(0, 5), hx(1, 5)).expect("sound");
        assert_eq!(map.fields_worked(), 0);
        // A refused link changes nothing, the store included.
        map.sea_field(hx(2, 2));
        map.add_land_link(hx(0, 5), hx(1, 5)).expect_err("twice");
        assert_eq!(map.fields_worked(), 1);
    }

    #[test]
    fn a_copy_shares_the_store_and_a_changed_copy_leaves_the_first_alone() {
        let first = varied();
        let target = hx(0, 0);
        let kept = first.sea_field(target);
        let mut copy = first.clone();
        assert_eq!(copy.fields_worked(), 1, "the copy shares the store");
        assert!(Arc::ptr_eq(&kept, &copy.sea_field(target)));
        make_land(&mut copy, &[(1, 0), (0, 1)]);
        assert_eq!(*copy.sea_field(target), copy.sea_distances_fresh(target));
        assert_ne!(*copy.sea_field(target), *kept);
        // The first map's fields are still its own.
        assert!(Arc::ptr_eq(&kept, &first.sea_field(target)));
        assert_eq!(*first.sea_field(target), first.sea_distances_fresh(target));
        assert_eq!(first.fields_worked(), 1);
    }

    #[test]
    fn past_the_bound_the_store_is_emptied_and_every_answer_is_still_fresh() {
        let map = sea(0..=19, 0..=19);
        let targets: Vec<Hex> = map
            .iter()
            .map(|(hex, _)| *hex)
            .take(KEPT_FIELDS_MAX + 1)
            .collect();
        assert_eq!(targets.len(), 257);
        for target in &targets {
            assert_eq!(*map.sea_field(*target), map.sea_distances_fresh(*target));
        }
        assert_eq!(map.store_emptied(), 1);
        assert_eq!(
            *map.sea_field(targets[0]),
            map.sea_distances_fresh(targets[0])
        );
        assert_eq!(map.store_emptied(), 1);
        map.empty_the_store();
        assert_eq!(
            *map.sea_field(targets[1]),
            map.sea_distances_fresh(targets[1])
        );
    }

    #[test]
    fn maps_built_alike_are_equal_whatever_each_has_kept_and_debug_shows_none_of_it() {
        let kept = varied();
        let none = varied();
        for target in targets_of(&kept) {
            kept.sea_field(target);
        }
        assert_eq!(kept, none);
        assert_eq!(format!("{kept:?}"), format!("{none:?}"));
        assert!(format!("{none:?}").starts_with("Map { hexes: {"));
        assert_eq!(kept, varied().keeping_nothing());
        // A map that keeps nothing works every field afresh.
        let nothing = varied().keeping_nothing();
        nothing.sea_field(hx(0, 0));
        nothing.sea_field(hx(0, 0));
        assert_eq!(nothing.fields_worked(), 0);
        assert_eq!(
            *nothing.sea_field(hx(0, 0)),
            nothing.sea_distances_fresh(hx(0, 0))
        );
    }

    #[test]
    fn copies_on_several_threads_fill_one_store_and_read_the_fresh_field() {
        let map = varied();
        let targets = targets_of(&map);
        std::thread::scope(|scope| {
            for _ in 0..4 {
                let copy = map.clone();
                let targets = &targets;
                scope.spawn(move || {
                    for target in targets {
                        assert_eq!(*copy.sea_field(*target), copy.sea_distances_fresh(*target));
                    }
                });
            }
        });
    }
}
