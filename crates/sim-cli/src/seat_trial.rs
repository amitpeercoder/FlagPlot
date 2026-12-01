//! What plays a seat's trials (decision 0178, rules 5 and 6): a value with,
//! for each side, what the scenario says that side believed, the trial's
//! figures, the reference data and the map. It implements `sim-agent`'s
//! [`TrialRunner`] by playing a trial over `sim-trial` (decisions 0175 and
//! 0177: the standing commands apart from the course, at one date), reading
//! its estimate (decision 0176) and filling the narrow answer a seat may be
//! shown. `serve::open` hands one to the session where the scenario names a
//! file of the trial's figures, as it hands in the staffs.

use std::collections::BTreeMap;

use sim_agent::{
    Answered, AssumedNoteShown, AssumedShown, AssumedThing, BaseShown, BesideOf, BesideShown,
    ChosenShown, CountShown, CourseStep, CoverShown, DateShown, DatesAsked, Described,
    DueDateShown, DueShown, DueThing, EnemyEveShown, ForceShown, LiveIds, MadeFrom, MatchedShown,
    NeedsShown, OtherPlanShown, PartShown, PartingShown, PlanTaskShown, SizeAsked, TaskShown,
    TrialAnswer, TrialAsked, TrialCosts, TrialRefused, TrialRunner, TrialSpread, TrialStep,
    TrialUnderWay, TrialWent, WaitShown, WindowAnswer,
};
use sim_core::believed::Standing;
use sim_core::command::{Awaited, IntentKind, WaitedFor};
use sim_core::hex::Hex;
use sim_core::ids::{BaseId, EntityRef, IntentId, TaskForceId};
use sim_core::map::Map;
use sim_core::refdata::{RefData, ShipKind, TrialFigures, TrialSize};
use sim_core::state::Side;
use sim_core::view::SideView;
use sim_core::world_picture::PictureContact;
use sim_data::Scenario;
use sim_trial::{
    begin_window, estimate, given_dates, window, world_for_world, AssumedNote, AssumedOf, Believed,
    Costs, CourseCommand, Due, DueKind, Estimate, PartSide, PartedBy, Played, PlayedWindow,
    PlayedWorld, Spread, Went, WindowAsked, WindowPlaying, WorldForWorld,
};

/// What plays a seat's trials in one game.
pub struct SeatTrials {
    believed: BTreeMap<Side, Believed>,
    figures: TrialFigures,
    ref_data: RefData,
    map: Map,
}

impl SeatTrials {
    /// The runner of a scenario that names a file of the trial's figures;
    /// `None` for one that names none, whose sessions have no trial.
    pub fn of_scenario(scenario: &Scenario) -> Option<SeatTrials> {
        let figures = scenario.trial_figures()?.clone();
        Some(SeatTrials::with_figures(scenario, figures))
    }

    /// The runner of a scenario with the trial's figures handed in: for
    /// `time`, which may try a scenario that names none.
    pub fn with_figures(scenario: &Scenario, figures: TrialFigures) -> SeatTrials {
        let believed = Side::ALL
            .into_iter()
            .map(|side| {
                (
                    side,
                    Believed {
                        forces: scenario.believed_forces(side).cloned().collect(),
                        intents: scenario.believed_intents(side).cloned().collect(),
                        men: scenario.believed_men(side).cloned().collect(),
                    },
                )
            })
            .collect();
        SeatTrials {
            believed,
            figures,
            ref_data: scenario.world.ref_data().clone(),
            map: scenario.world.map().clone(),
        }
    }

    /// The runner, boxed for the session, where the scenario has a trial.
    pub fn runner_of(scenario: &Scenario) -> Option<Box<dyn TrialRunner>> {
        SeatTrials::of_scenario(scenario).map(|runner| Box::new(runner) as Box<dyn TrialRunner>)
    }
}

/// What the answer is filled with, beside the trial: the live game's own
/// things, as the view gave them when the trial began.
struct Context {
    side: Side,
    live: LiveIds,
    size: TrialSize,
    size_name: Option<String>,
    first_day: u32,
    /// The side's contacts, in the order the pictures number them.
    contacts: Vec<PictureContact>,
    believed: Believed,
}

/// A window being played, or played out.
struct Stage {
    playing: Option<Box<WindowPlaying>>,
    played: Option<PlayedWindow>,
}

impl Stage {
    fn new(playing: WindowPlaying) -> Stage {
        Stage {
            playing: Some(Box::new(playing)),
            played: None,
        }
    }

    /// Plays one world; `true` where one was played.
    fn step(&mut self) -> bool {
        if let Some(playing) = &mut self.playing {
            if playing.step().is_some() {
                return true;
            }
        }
        if let Some(playing) = self.playing.take() {
            self.played = Some(playing.play_out());
        }
        false
    }

    fn played(&self) -> Option<&PlayedWindow> {
        self.played.as_ref()
    }
}

/// A seat's trial under way: the trial asked, then the second trial where
/// one was asked, a world at a time.
struct UnderWay {
    with: Stage,
    without: Option<(BesideOf, Option<IntentId>, Stage)>,
    /// Answered as a window: dates were asked.
    window: bool,
    intent: IntentId,
    context: Context,
    /// The map the trial's worlds are copies of, which shares the store of
    /// fields by sea (decision 0244), and the store's two counts when the
    /// trial began, for [`UnderWay::say_store_counts`].
    map: Map,
    counts_at_begin: (u64, u64),
}

impl UnderWay {
    /// Where the trial ends, if the environment variable
    /// `FLAGPLOT_STORE_COUNTS` is set, one line on standard error with the
    /// fields worked and the times the store was emptied (decision 0244,
    /// rule 12): during the trial, and since the process began. Nothing that
    /// plays the game reads them.
    fn say_store_counts(&self) {
        if std::env::var_os("FLAGPLOT_STORE_COUNTS").is_none() {
            return;
        }
        let (worked, emptied) = (self.map.fields_worked(), self.map.store_emptied());
        eprintln!(
            "store: trial worked {} fields and emptied the store {} times; process {} and {}",
            worked.saturating_sub(self.counts_at_begin.0),
            emptied.saturating_sub(self.counts_at_begin.1),
            worked,
            emptied
        );
    }
}

impl SeatTrials {
    /// The size asked, by its name in the trial's figures or its numbers.
    fn size(&self, asked: &TrialAsked) -> Result<(TrialSize, Option<String>), TrialRefused> {
        match &asked.size {
            SizeAsked::Named(name) => {
                let found = self
                    .figures
                    .sizes()
                    .into_iter()
                    .find(|(n, _)| n == name)
                    .map(|(_, size)| size);
                match found {
                    Some(size) => Ok((size, Some(name.clone()))),
                    None => Err(TrialRefused(format!(
                        "the trial's figures name no size \"{name}\": they name small, standard and full"
                    ))),
                }
            }
            SizeAsked::Numbers { worlds, days } => Ok((
                TrialSize {
                    worlds: *worlds,
                    days: *days,
                },
                None,
            )),
        }
    }
}

/// The course as `sim-trial` takes it.
fn course_of(steps: &[CourseStep]) -> Vec<CourseCommand> {
    steps
        .iter()
        .map(|step| CourseCommand {
            day: step.day,
            command: step.command.clone(),
        })
        .collect()
}

/// The dates as a window is asked them: the coming morning alone, `None`
/// for the window to choose, or those given, each no later than the last
/// day of the first date's play (decision 0181, amended 8).
fn dates_of(
    view: &SideView<'_>,
    size: TrialSize,
    dates: &DatesAsked,
) -> Result<Option<Vec<u32>>, TrialRefused> {
    let last = view.day() + size.days;
    match dates {
        DatesAsked::Coming => Ok(Some(vec![view.day() + 1])),
        DatesAsked::Chosen => Ok(None),
        DatesAsked::Given(days) => match days.iter().find(|d| **d > last) {
            Some(late) => Err(TrialRefused(format!(
                "\"dates\" gives day {late}, after the last day of the first date's play, day {last}: a later date is tried within the days of the size"
            ))),
            None => Ok(Some(days.clone())),
        },
    }
}

impl TrialRunner for SeatTrials {
    fn begin(
        &self,
        view: &SideView<'_>,
        asked: &TrialAsked,
    ) -> Result<Box<dyn TrialUnderWay>, TrialRefused> {
        let side = view.side();
        let (size, size_name) = self.size(asked)?;
        let dates = dates_of(view, size, &asked.dates)?;
        let believed = self.believed.get(&side).cloned().unwrap_or_default();
        let window = |standing, course, dates| WindowAsked {
            trial: asked.trial,
            worlds: size.worlds,
            days: size.days,
            intent: asked.intent,
            standing,
            course,
            dates,
        };
        let refused = |refused: sim_trial::Refused| {
            TrialRefused(format!("it cannot be tried: {}", refused.0))
        };
        let with = begin_window(
            view,
            &believed,
            &self.figures,
            &self.ref_data,
            &self.map,
            window(asked.standing.clone(), course_of(&asked.course), dates),
        )
        .map_err(refused)?;
        let without = match &asked.second {
            Some(second) => Some((
                second.of,
                second.order,
                Stage::new(
                    begin_window(
                        view,
                        &believed,
                        &self.figures,
                        &self.ref_data,
                        &self.map,
                        window(
                            second.standing.clone(),
                            course_of(&second.course),
                            Some(vec![view.day() + 1]),
                        ),
                    )
                    .map_err(refused)?,
                ),
            )),
            None => None,
        };
        let contacts = view
            .own_half()
            .map(|half| half.belief.contacts)
            .unwrap_or_default();
        Ok(Box::new(UnderWay {
            with: Stage::new(with),
            without,
            window: !matches!(asked.dates, DatesAsked::Coming),
            intent: asked.intent,
            context: Context {
                side,
                live: LiveIds::of(view),
                size,
                size_name,
                first_day: view.day() + 1,
                contacts,
                believed,
            },
            map: self.map.clone(),
            counts_at_begin: (self.map.fields_worked(), self.map.store_emptied()),
        }))
    }

    fn describe(&self, view: &SideView<'_>, asked: &TrialAsked) -> Result<Described, TrialRefused> {
        let (size, size_name) = self.size(asked)?;
        let given = dates_of(view, size, &asked.dates)?;
        let course = course_of(&asked.course);
        let dates = match &given {
            Some(days) => given_dates(view, &course, asked.intent, size.days, days),
            None => Ok(sim_trial::dates(view, &course, asked.intent, size.days)),
        }
        .map_err(|refused| TrialRefused(format!("it cannot be tried: {}", refused.0)))?;
        let live = LiveIds::of(view);
        Ok(Described {
            worlds: size.worlds,
            days: size.days,
            size: size_name,
            first_day: dates.first_day,
            last_day: dates.last_day,
            dates: dates.dates.iter().map(|d| due_date(&live, d)).collect(),
            given: matches!(asked.dates, DatesAsked::Given(_)),
            not_tried: dates.not_tried.iter().map(|d| due_date(&live, d)).collect(),
        })
    }
}

/// What came due, by the live game's numbers: a thing the live view does
/// not have is not named.
fn due_shown(live: &LiveIds, due: &[Due]) -> Vec<DueShown> {
    due.iter()
        .filter_map(|d| {
            let thing = match (d.unit, d.kind) {
                (EntityRef::TaskForce(id), DueKind::BackFromYard) => {
                    DueThing::BackFromYard(live.force(id)?)
                }
                (EntityRef::TaskForce(id), _) => DueThing::Force(live.force(id)?),
                (EntityRef::LandUnit(id), _) => DueThing::LandUnit(live.land_unit(id)?),
                _ => return None,
            };
            Some(DueShown { thing, day: d.day })
        })
        .collect()
}

fn due_date(live: &LiveIds, date: &sim_trial::Date) -> DueDateShown {
    DueDateShown {
        day: date.day,
        due: due_shown(live, &date.due),
    }
}

fn matched(w: &WorldForWorld) -> MatchedShown {
    MatchedShown {
        both: w.both.clone(),
        first_alone: w.first_alone.clone(),
        later_alone: w.later_alone.clone(),
        neither: w.neither.clone(),
        apart: w.apart.clone(),
    }
}

impl TrialUnderWay for UnderWay {
    fn step(&mut self) -> TrialStep {
        if self.with.step() {
            return TrialStep::Going;
        }
        if let Some((_, _, without)) = &mut self.without {
            if without.step() {
                return TrialStep::Going;
            }
        }
        let with = self.with.played().expect("played out");
        if self.window {
            self.say_store_counts();
            return TrialStep::Done(Box::new(Answered::Window(fill_window(&self.context, with))));
        }
        let first = &with.played[0].played;
        let without = self.without.as_ref().and_then(|(of, order, stage)| {
            stage.played().map(|p| (*of, *order, &p.played[0].played))
        });
        let estimate = estimate(first, self.intent, without.map(|(_, _, p)| p));
        let mut answer = fill(&self.context, &estimate, first);
        answer.beside = without.map(|(of, order, second)| {
            if of.is_the_staffs_plan() {
                // Decision 0232, rule 25: the order the written part stands
                // under is in both trials; its end is read in each and the
                // two are counted world for world. Where the order is the
                // intent tried the first is the estimate already made.
                let order = order.unwrap_or(self.intent);
                let kept = |played: &Played| sim_trial::estimate(played, order, None);
                let yours = if order == self.intent {
                    estimate.clone()
                } else {
                    kept(first)
                };
                let staffs = kept(second);
                return BesideShown {
                    of,
                    order: Some(order),
                    with_your_plan: Some(went(&yours.went)),
                    went: Some(went(&staffs.went)),
                    last_day: staffs.last_day,
                    could_not: staffs.could_not.iter().map(|f| f.world).collect(),
                    side_costs: staffs.side_costs.as_ref().map(costs),
                    enemy_costs: staffs.enemy_costs.as_ref().map(costs),
                    matched: Some(matched(&world_for_world(&yours, &staffs))),
                };
            }
            let beside = sim_trial::estimate(second, self.intent, None);
            let shown_went = of == BesideOf::AsItStands;
            BesideShown {
                of,
                order: None,
                with_your_plan: None,
                went: shown_went.then(|| went(&beside.went)),
                last_day: beside.last_day,
                could_not: beside.could_not.iter().map(|f| f.world).collect(),
                side_costs: beside.side_costs.as_ref().map(costs),
                enemy_costs: beside.enemy_costs.as_ref().map(costs),
                matched: shown_went.then(|| matched(&world_for_world(&estimate, &beside))),
            }
        });
        self.say_store_counts();
        TrialStep::Done(Box::new(Answered::Trial(Box::new(answer))))
    }
}

/// A window's answer, filled from its play (decision 0181, rule 13).
fn fill_window(context: &Context, played: &PlayedWindow) -> WindowAnswer {
    let read = window(played);
    let dates = read
        .dates
        .iter()
        .zip(&played.played)
        .map(|(date, date_played)| DateShown {
            day: date.day,
            after_first: date.after_first,
            taken_in: date.taken_in,
            due: due_shown(&context.live, &date.due),
            chosen: date.chosen.as_ref().map(|c| ChosenShown {
                world: c.world,
                units: c
                    .units
                    .iter()
                    .filter_map(|(unit, men)| context.live.land_unit(*unit).map(|u| (u, *men)))
                    .collect(),
                men: c.men,
                differs_in: c.differs_in.clone(),
            }),
            expected_ashore: date.expected_ashore,
            enemy: date
                .enemy
                .iter()
                .map(|e| EnemyEveShown {
                    place: e.hex,
                    eve: e.eve,
                    men: e.men.map(spread),
                    least_cover: e.least_cover.map(|c| CoverShown {
                        lowest: c.lowest,
                        middle: c.middle,
                        highest: c.highest,
                    }),
                })
                .collect(),
            against_first: read
                .against_first
                .iter()
                .find(|(day, _)| *day == date.day)
                .map(|(_, w)| matched(w)),
            trial: fill(context, &date.estimate, &date_played.played),
        })
        .collect();
    WindowAnswer {
        worlds: context.size.worlds,
        days: context.size.days,
        size: context.size_name.clone(),
        given: read.given,
        first_day: read.first_day,
        last_day: read.last_day,
        dates,
        not_tried: read
            .not_tried
            .iter()
            .map(|d| due_date(&context.live, d))
            .collect(),
    }
}

// ------------------------------------------------------------ The answer

fn spread(s: Spread) -> TrialSpread {
    TrialSpread {
        lowest: s.lowest,
        middle: s.middle,
        highest: s.highest,
    }
}

fn costs(c: &Costs) -> TrialCosts {
    TrialCosts {
        men_to_enemy: spread(c.men_to_enemy),
        men_unfed: spread(c.men_unfed),
        ships_sunk: spread(c.ships_sunk),
        ships_out_of_action: spread(c.ships_out_of_action),
        aircraft: spread(c.aircraft),
    }
}

fn went(w: &Went) -> TrialWent {
    TrialWent {
        played: w.worlds.clone(),
        met_kept: w.met_kept.clone(),
        met_days: w.met_days.map(spread),
        lost_again: w.lost_again.clone(),
        not_met: w.not_met.clone(),
    }
}

/// The world a task's things are read from, where the staff formed them
/// inside the trial: the world whose plan order it is, as its play left it.
fn world_of(played: &Played, number: Option<u32>) -> Option<&PlayedWorld> {
    let number = number?;
    played.worlds.iter().find(|w| w.number == number)
}

impl Context {
    fn force(&self, id: TaskForceId, world: Option<&PlayedWorld>) -> ForceShown {
        if let Some(own) = self.live.force(id) {
            return ForceShown::Live(own);
        }
        // A force the staff would form: its ships, as the trial's world has
        // them, each a ship of the side's the live game has.
        let ships = world
            .and_then(|w| w.world.as_ref())
            .and_then(|built| {
                built
                    .side_view(self.side)
                    .task_forces()
                    .find(|f| f.id == id)
                    .map(|f| f.ships.iter().filter_map(|s| self.live.ship(*s)).collect())
            })
            .unwrap_or_default();
        ForceShown::Formed { ships }
    }

    fn base(&self, id: BaseId, world: Option<&PlayedWorld>) -> BaseShown {
        if let Some(base) = self.live.base(id) {
            return BaseShown::Live(base);
        }
        let place = world.and_then(|w| w.world.as_ref()).and_then(|built| {
            built
                .side_view(self.side)
                .bases()
                .find(|b| b.id == id)
                .map(|b| b.hex)
        });
        BaseShown::Formed { place }
    }

    fn task(&self, kind: IntentKind, world: Option<&PlayedWorld>) -> TaskShown {
        let base = |id| self.base(id, world);
        let force = |id| self.force(id, world);
        match kind {
            IntentKind::KeepSupplied {
                base: b,
                floor_days,
                ..
            } => TaskShown::KeepSupplied {
                base: base(b),
                floor_days,
            },
            IntentKind::Cover { base: b } => TaskShown::Cover { base: base(b) },
            IntentKind::Hold { base: b } => TaskShown::Hold { base: base(b) },
            IntentKind::Neutralise { target } => TaskShown::Neutralise {
                target: base(target),
            },
            IntentKind::Raid { base: b, target } => TaskShown::Raid {
                base: base(b),
                target: base(target),
            },
            IntentKind::Deny { hex, distance } => TaskShown::Deny { hex, distance },
            IntentKind::Patrol { hex, distance } => TaskShown::Patrol { hex, distance },
            // Decision 0220: shown as the waters round the contact's place as
            // the seat holds it, the trial having no task of its own for it.
            IntentKind::DestroyForce {
                contact, distance, ..
            } => TaskShown::Deny {
                hex: self.contact_hex(contact).unwrap_or(Hex { q: 0, r: 0 }),
                distance,
            },
            IntentKind::StrikeShips { base: b } => TaskShown::StrikeShips { base: base(b) },
            IntentKind::SearchWaters { base: b } => TaskShown::SearchWaters { base: base(b) },
            IntentKind::StandAt { force: f, hex } => TaskShown::StandAt {
                force: force(f),
                hex,
            },
            IntentKind::OperateCarriers { force: f, hex } => TaskShown::OperateCarriers {
                force: force(f),
                hex,
            },
            IntentKind::ReadyLanding {
                force: f,
                hex,
                by_day,
            } => TaskShown::ReadyLanding {
                force: force(f),
                hex,
                by_day,
            },
            IntentKind::BuildUp { base: b, wants } => TaskShown::BuildUp {
                base: base(b),
                wants: wants.iter().collect(),
            },
            IntentKind::TakePlace { hex, by_day } => TaskShown::TakePlace { hex, by_day },
            IntentKind::Bombard { force: f, target } => TaskShown::Bombard {
                force: force(f),
                target: base(target),
            },
            IntentKind::ControlIsland { island, by_day } => {
                TaskShown::ControlIsland { island, by_day }
            }
            IntentKind::Operation => TaskShown::Operation,
        }
    }

    fn contact_hex(&self, place: u32) -> Option<Hex> {
        let index = usize::try_from(place).ok()?.checked_sub(1)?;
        self.contacts.get(index).map(|c| c.hex)
    }

    fn contact_kind(&self, place: u32) -> Option<(ShipKind, u32)> {
        let index = usize::try_from(place).ok()?.checked_sub(1)?;
        self.contacts.get(index).map(|c| (c.kind, c.ship_count))
    }

    /// What a thing assumed was, and what it was made from (rule 16).
    fn thing(&self, of: &AssumedOf) -> (AssumedThing, MadeFrom) {
        match of {
            AssumedOf::EnemyBase {
                base,
                hex,
                supply_t,
                fuel_t,
            } => match self.live.base(*base) {
                Some(base) => (
                    AssumedThing::EnemyBase {
                        base,
                        place: *hex,
                        supply_t: *supply_t,
                        fuel_t: *fuel_t,
                    },
                    MadeFrom::Map,
                ),
                None => (
                    AssumedThing::Force {
                        kind: None,
                        ships: None,
                        place: Some(*hex),
                    },
                    MadeFrom::Map,
                ),
            },
            AssumedOf::MenAshore { hex, men } => (
                AssumedThing::Men {
                    place: *hex,
                    men: *men,
                },
                MadeFrom::Estimate,
            ),
            AssumedOf::BelievedForce { place, name } => self.believed_force(*place, name),
            AssumedOf::BelievedMen {
                name,
                hex,
                men,
                standing,
                ..
            } => (
                AssumedThing::Men {
                    place: *hex,
                    men: *men,
                },
                MadeFrom::Believed {
                    name: name.clone(),
                    standing: *standing,
                },
            ),
            AssumedOf::Contact { place } => {
                let kind = self.contact_kind(*place);
                let at = self.contact_hex(*place);
                (
                    AssumedThing::Force {
                        kind: kind.map(|(k, _)| k),
                        ships: kind.map(|(_, n)| n),
                        place: at,
                    },
                    match at {
                        Some(at) => MadeFrom::Contact { at },
                        None => MadeFrom::Trial,
                    },
                )
            }
            AssumedOf::Pair { first, second } => {
                let kind = self.contact_kind(*first);
                let (a, b) = (self.contact_hex(*first), self.contact_hex(*second));
                (
                    AssumedThing::Force {
                        kind: kind.map(|(k, _)| k),
                        ships: None,
                        place: a,
                    },
                    match (a, b) {
                        (Some(first), Some(second)) => MadeFrom::Pair { first, second },
                        _ => MadeFrom::Trial,
                    },
                )
            }
            AssumedOf::EnemyGivenNoBelief => (AssumedThing::NoBelief, MadeFrom::Trial),
            AssumedOf::EnemyIntent { kind } => {
                let (words, place, base) = enemy_intent(*kind);
                (
                    AssumedThing::EnemyIntent {
                        words: words.to_string(),
                        place,
                        base: base.and_then(|b| self.live.base(b)),
                    },
                    MadeFrom::Trial,
                )
            }
            AssumedOf::EnemyGivenNoIntent => (AssumedThing::NoIntent, MadeFrom::Trial),
            AssumedOf::EnemySupplied => (AssumedThing::Supplied, MadeFrom::Trial),
        }
    }

    fn believed_force(&self, place: u32, name: &str) -> (AssumedThing, MadeFrom) {
        let found = usize::try_from(place)
            .ok()
            .and_then(|p| p.checked_sub(1))
            .and_then(|i| self.believed.forces.get(i));
        let (kind, ships, at, standing) = match found {
            Some(force) => (
                Some(force.kind),
                Some(force.ships),
                match force.last_known {
                    sim_core::believed::LastKnown::NotKnown => None,
                    sim_core::believed::LastKnown::AtBase { hex, .. }
                    | sim_core::believed::LastKnown::AtHex { hex, .. } => Some(hex),
                },
                force.standing,
            ),
            None => (None, None, None, Standing::Unknown),
        };
        (
            AssumedThing::Force {
                kind,
                ships,
                place: at,
            },
            MadeFrom::Believed {
                name: name.to_string(),
                standing,
            },
        )
    }

    fn note(&self, note: &AssumedNote) -> AssumedNoteShown {
        match note {
            AssumedNote::PlacedByReach { worlds } => {
                AssumedNoteShown::PlacedByReach { worlds: *worlds }
            }
            AssumedNote::AtEnemyBase { worlds } => {
                AssumedNoteShown::AtEnemyBase { worlds: *worlds }
            }
            AssumedNote::TakenForContact { contact, worlds } => AssumedNoteShown::TakenForContact {
                at: self.contact_hex(*contact),
                worlds: *worlds,
            },
            AssumedNote::NotMade { worlds, .. } => AssumedNoteShown::NotMade { worlds: *worlds },
            AssumedNote::KindRaised {
                from, to, worlds, ..
            } => AssumedNoteShown::KindRaised {
                from: *from,
                to: *to,
                worlds: *worlds,
            },
            AssumedNote::ShipsLeftOut {
                kind,
                count,
                worlds,
            } => AssumedNoteShown::ShipsLeftOut {
                kind: *kind,
                count: *count,
                worlds: *worlds,
            },
            AssumedNote::GroupLeftOut {
                aircraft, worlds, ..
            } => AssumedNoteShown::GroupLeftOut {
                aircraft: *aircraft,
                worlds: *worlds,
            },
            AssumedNote::RuledOut { worlds } => AssumedNoteShown::RuledOut { worlds: *worlds },
            AssumedNote::SetAside { why, worlds } => match why {
                sim_trial::SetAside::CountSince { day } => AssumedNoteShown::SetAsideForACount {
                    day: *day,
                    worlds: *worlds,
                },
                sim_trial::SetAside::PlaceIsTheSides => {
                    AssumedNoteShown::SetAsideThePlaceIsYours { worlds: *worlds }
                }
            },
        }
    }

    fn part(&self, part: &PartSide) -> PartShown {
        PartShown {
            went: went(&part.went),
            side: part.side.as_ref().map(costs),
            enemy: part.enemy.as_ref().map(costs),
        }
    }

    fn parted_by(&self, by: &PartedBy) -> (AssumedThing, MadeFrom) {
        match by {
            PartedBy::BelievedForce { place, name } => self.believed_force(*place, name),
            PartedBy::BelievedMen { place, name } => {
                let found = usize::try_from(*place)
                    .ok()
                    .and_then(|p| p.checked_sub(1))
                    .and_then(|i| self.believed.men.get(i));
                match found {
                    Some(men) => (
                        AssumedThing::Men {
                            place: men.hex,
                            men: men.men,
                        },
                        MadeFrom::Believed {
                            name: name.clone(),
                            standing: men.standing,
                        },
                    ),
                    None => (
                        AssumedThing::NoBelief,
                        MadeFrom::Believed {
                            name: name.clone(),
                            standing: Standing::Unknown,
                        },
                    ),
                }
            }
            PartedBy::Pair { first, second } => self.thing(&AssumedOf::Pair {
                first: *first,
                second: *second,
            }),
        }
    }
}

/// An intent the enemy is taken to hold, in a commander's words, with its
/// place or base; never a force of his by number.
fn enemy_intent(kind: IntentKind) -> (&'static str, Option<Hex>, Option<BaseId>) {
    match kind {
        IntentKind::TakePlace { hex, .. } => ("take the place", Some(hex), None),
        IntentKind::Hold { base } => ("hold", None, Some(base)),
        IntentKind::Neutralise { target } => ("neutralise", None, Some(target)),
        IntentKind::Raid { target, .. } => ("raid", None, Some(target)),
        IntentKind::KeepSupplied { base, .. } => ("keep supplied", None, Some(base)),
        IntentKind::Cover { base } => ("cover from the air", None, Some(base)),
        IntentKind::Deny { hex, .. } => ("deny the waters", Some(hex), None),
        IntentKind::Patrol { hex, .. } => ("patrol the waters", Some(hex), None),
        // Decision 0220: an enemy's order is never shown by a force of his.
        IntentKind::DestroyForce { .. } => ("destroy a force", None, None),
        IntentKind::ControlIsland { .. } => ("control an island", None, None),
        IntentKind::Operation => ("run an operation", None, None),
        IntentKind::Bombard { target, .. } => ("bombard", None, Some(target)),
        IntentKind::StandAt { hex, .. } | IntentKind::OperateCarriers { hex, .. } => {
            ("put ships at sea", Some(hex), None)
        }
        IntentKind::ReadyLanding { hex, .. } => ("land", Some(hex), None),
        IntentKind::StrikeShips { base } | IntentKind::SearchWaters { base } => {
            ("strike ships", None, Some(base))
        }
        IntentKind::BuildUp { base, .. } => ("build up", None, Some(base)),
    }
}

/// The answer, filled from the estimate and the trial as played.
fn fill(context: &Context, estimate: &Estimate, played: &Played) -> TrialAnswer {
    let world = world_of(played, estimate.plan_order_world);
    let needs = match (
        &estimate.plan_order,
        estimate.plan_order_world,
        estimate.plan_order_day,
    ) {
        (Some(order), Some(number), Some(day)) => Some(NeedsShown {
            world: number,
            day,
            men: order.men.map(|m| (m.wanted, m.to_hand)),
            waits_for: order
                .waits_for
                .iter()
                .filter(|w| !w.met)
                .filter_map(|w| match w.thing {
                    WaitedFor::Men { wanted, to_hand } => Some(WaitShown::Men { wanted, to_hand }),
                    WaitedFor::Leave(leave) => Some(WaitShown::Leave(leave)),
                    WaitedFor::Day(day) => Some(WaitShown::Day(day)),
                    WaitedFor::Force(Awaited::TaskForce(id)) => {
                        Some(WaitShown::Force(context.force(id, world)))
                    }
                    WaitedFor::Force(Awaited::LandUnit(id)) => {
                        context.live.land_unit(id).map(WaitShown::LandUnit)
                    }
                    WaitedFor::Intent(intent) => Some(WaitShown::Intent(intent)),
                    WaitedFor::Knowledge(knowledge) => Some(WaitShown::Knowledge(knowledge)),
                })
                .collect(),
            expected_ashore: order.expected_ashore,
            count: order.need_to_know.as_ref().map(|need| CountShown {
                place: need.place,
                asked: need.asked,
                held: need.held.map(|h| (h.men, h.grade, h.day)),
                met: need.met,
            }),
            tasks: order
                .tasks
                .iter()
                .map(|task| PlanTaskShown {
                    task: context.task(task.kind, world),
                    phase: task.phase,
                })
                .collect(),
            differs_in: estimate.plan_order_differs_in.clone(),
        }),
        _ => None,
    };
    let other_plans = estimate.other_plans.as_ref().map(|plans| {
        plans
            .iter()
            .map(|plan| OtherPlanShown {
                intent: plan.intent,
                task: context.task(plan.kind, world),
                with: (plan.with_course.worlds.clone(), plan.with_course.middle_day),
                without: (plan.without.worlds.clone(), plan.without.middle_day),
                fewer: plan.displaced == Some(sim_trial::Displaced::InFewerWorlds),
                later: plan.displaced == Some(sim_trial::Displaced::Later),
            })
            .collect()
    });
    let assumed = estimate
        .assumed
        .iter()
        .map(|line| {
            let (thing, from) = context.thing(&line.of);
            AssumedShown {
                thing,
                from,
                made_in: line.made_in.clone(),
                not_in: line.not_in.clone(),
                notes: line.notes.iter().map(|n| context.note(n)).collect(),
            }
        })
        .collect();
    let partings = estimate
        .partings
        .iter()
        .map(|parting| {
            let (by, from) = context.parted_by(&parting.by);
            PartingShown {
                by,
                from,
                with: context.part(&parting.with),
                without: context.part(&parting.without),
            }
        })
        .collect();
    TrialAnswer {
        worlds: context.size.worlds,
        days: context.size.days,
        size: context.size_name.clone(),
        first_day: context.first_day,
        last_day: estimate.last_day,
        has_end: estimate.end.is_some(),
        went: went(&estimate.went),
        could_not: estimate.could_not.iter().map(|f| f.world).collect(),
        side_costs: estimate.side_costs.as_ref().map(costs),
        enemy_costs: estimate.enemy_costs.as_ref().map(costs),
        needs,
        other_plans,
        assumed,
        leaves_given: estimate.leaves_given.clone(),
        uneven: estimate.uneven,
        partings,
        beside: None,
    }
}
