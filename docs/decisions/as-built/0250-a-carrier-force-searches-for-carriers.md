# 0250, as built: A carrier force searches for carriers

Built on Nov 30, 2026 from the plan of `docs/decisions/0250-a-carrier-force-searches-for-carriers.md`, on the designer's word of the same day (the rule, and the second proof's Japanese carriers started from engagement position 414 with the Japanese strike count a named miss). This page says what was built, scenario 142, the second proof's start and its counts, and what the rule moved. The rule is in `docs/rules/08-the-staff/carrier.md`, "Operating a carrier force", item 16, and the glossary's "Search arc (the staff's)". The doctrine version is `supply-66` (decision 0247's is `supply-65`, after decision 0248's `supply-64`). No new state, event or draw; the hash version does not move.

## What was built

- **`air::half_circle(&Arc) -> Option<(Arc, middle)>`** (`crates/sim-staff/src/air.rs`), a pure function. Given today's narrow arc s..e on the ten-degree lines, its width w = (e - s) mod 360; where w + 60 >= 180 (the widened arc is a half circle or more) or there is no narrow arc, it gives `None` and today's widened arc stands (rule 2); otherwise the middle is s plus ((w / 2 + 5) div 10) x 10 and the arc runs from 90 degrees before it to 90 degrees after. A narrow arc is never narrower than 10 (`arc_for`), so the architect's A4 (w = 0) is fed to the function directly in its test.
- **The staff's use of it** (`carrier.rs`, in the carrier doctrine's morning): while the picture of the force's command (`picture_of(view, task.kind.addressee())`, the one its threats are read from) holds no contact whose `estimated_kind` is a carrier, the arc is the half circle; once it holds one, of any age, today's arc stands. The reason of the group that searches adds: "the picture of its command holds no contact believed a carrier, so it searches the half circle about M, the middle of that narrow arc, F to T". The binding of a note that gives no order carries today's working only.
- **Nothing else changes:** which group searches, the radius, the hour, a base's arc and a commander's held arc.

## Scenario 142

`data/scenarios/a-carrier-force-searches-for-carriers/142_a_carrier_force_searches_for_carriers.toml`, its own folder (decision 0072), on `data/map/placeholder_a_carrier_force_searches_for_carriers.toml`, invented whole; the test is `tests/scenario_142_a_carrier_force_searches_for_carriers.rs` with the architect's hand calculation (A1 to A8, B1 to B7) in its doc comment. The layout: the Allied carrier force C at (0,0) with a fighter group and six scouts of 300 nm, no bomber group; the Japanese base J at (0,5), 150 from C; the Japanese carrier force F at (5,0), 090 at 200 nm; the Allied base A at (-6,0). The half circle is 060 to 240 where today's arc is 110 to 180; the scouts' roll on F has the chance 0.190985 and sights F on day 1 at seed 4. A variant gives a contact seen by base A alone (command levels on) which does not end the half circle, a commander's held arc, a cruiser to the west that widens the arc to 180 (it stands), and a cover intent for base A whose arc is as before.

## The second proof's start and its counts

The second proof's Japanese carrier forces start at (9,-13) in all twelve files of `data/scenarios/second-proof/` (05a to 05e, 07a to 07f, 07m; each file holds its own starts, none inherits from scenario 5): engagement position 414 (1625 on 23 August; low confidence, unconfirmed), which is the Ryujo detachment's start too, since she was with the main body until 0200 on 24 August (engagement events 316 and 327; event 147 has 0400). Scenario 5, its frozen copy and the other variants are untouched and their digests still match. Over 1,000 seeds of file 05a: the Allied strike (a launch at a ship) is on in 823 games and the Japanese in 760; the Japanese count was 979 before decision 0247 and is a named miss against decision 0128's mark of 800. The Allied count is the start's doing and not this rule's.

## What it moved

- **Decision 0247's second proof and the games it reads:** scenarios 60 to 63, 103, 106, 130 part f, `sim-agent`'s `seat`, `sim-cli`'s `door`, `events_who_knew` and `pack_from_source`, `sim-web`'s `program`, `refusals` and `stage3`, the recorded game `second_proof_week_sonnet` and `table/scenarios.json` are listed with the architect's restatement of decision 0247, whose "What was remade" they share.
- **Tests restated:** scenario 55 (the arc of day 2, 060 to 240), 73 (000 to 180 on day 2; the cruisers' test holds group 2's arc at 050 to 120 so that its premise stands: the half circle thins the search from a chance of 1 to 0.477464), 83 (000 to 180), 64 (000 to 180 where the contact is a cruiser), 104's statement 19 (a game of the five days: the Allied 38.44 and the Japanese 24.57 and 39.57, "a stalemate" with the landing's 15), `events_who_knew` (seed 1; seeds 1 to 11 for the fate "came first"), `events.rs`'s report number.
- **Remade:** the run baselines, pins and saves listed in decision 0247's note; 77's digest for 73; 103's five digests; 106's four.

## Not done, as the plan says

A part of a group searching (the second proof's 760 still wants it); the Japanese carriers' three to five floatplanes; the half circle about a base the force is not looking at. All are in `docs/open-work.md`.
