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

#[test]
fn the_stock_by_day_is_stated_and_not_yet_built() {
    panic!("decision 0252, stage 8a: the statements above are written and the test is the developer's to write; this one test is replaced by theirs");
}
