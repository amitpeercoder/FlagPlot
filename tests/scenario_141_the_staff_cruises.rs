//! Scenario 141: the staff cruises unless it chases.
//!
//! Proves decision 0247. The statements and every number here are the
//! architect's, written on Nov 29, 2026 before any code. A mismatch goes back
//! to the architect, and nobody else changes a statement or a number here.
//!
//! # The setting
//!
//! A placeholder scenario made for the test, on a placeholder map of open
//! sea with no real ship: `data/scenarios/the-staff-cruises/
//! 141_the_staff_cruises.toml`, in a folder of its own (decision 0072). The
//! test builds its variants from the text of that file. It runs on the
//! frozen step 1 figures, with the fuelling figures and the two classes of
//! scenario 108.
//!
//! Hexes are 40 nm, and on open water every step is charged 40 nm. The night
//! is 12 hours and each daylight pulse 6, so a force under way all day steams
//! 24 hours. An order of the staff given on a morning acts from the night
//! that begins the next day.
//!
//! The ships:
//!
//! | Class | Cruise | Full | Fuel | Endurance at cruise | Burn at cruise |
//! | --- | --- | --- | --- | --- | --- |
//! | 4, placeholder carrier | 16 kn | 30 kn | 3,000 t | 9,000 nm | 3000 / 9000 = 0.333333 t a mile |
//! | 15, placeholder cruiser | 15 kn | 30 kn | 2,000 t | 8,000 nm | 2000 / 8000 = 0.25 t a mile |
//! | 16, placeholder destroyer | 15 kn | 30 kn | 500 t | 4,000 nm | 500 / 4000 = 0.125 t a mile |
//!
//! A force cruises at its slowest ship's cruise, 15 kn, and a ship in a slow
//! force burns at her own cruise rate a mile, never less. At full speed the
//! force makes 30 kn and a destroyer burns (30 / 15) squared = 4 times as
//! much, 0.5 t a mile: 1,000 nm on full tanks.
//!
//! The margins are the stand's: 1.5 at preserve the force, 1.2 at balanced,
//! 1 at press. Every statement is at balanced unless it says otherwise. The
//! destroyer is the ship that is short in every case, so only her fuel is
//! varied; the carrier's and the cruisers' tanks are full.
//!
//! Side A has:
//!
//! - **C, a carrier force:** one carrier of class 4 with an air group, and
//!   two destroyers of class 16. Its home port is base B at (0,0), a coast
//!   hex that fuels, where it begins stopped. It is ordered to operate at the
//!   hex H.
//! - **G, a surface force:** two cruisers of class 15 and two destroyers of
//!   class 16, stopped at sea at (0,10) with no home port, ordered to stand
//!   at a station X on the row r = 10. A base B2 that fuels lies 5 hexes
//!   (200 nm) by sea from X in every variant.
//!
//! There is no enemy and no contact unless a statement gives one.
//!
//! # Statements
//!
//! ## A carrier force goes to its hex at cruise
//!
//! 1. **It sails at cruise.** H is 12 hexes from B: 480 nm, 480 / 15 = 32
//!    hours at cruise, more than the night, and 480 / 30 = 16 hours at full
//!    speed. On the first morning the staff routes C to H with the speed
//!    cruise, and its line says cruise. Before this rule it ordered full
//!    speed and said "full speed, cruise taking 32 hours, more than the
//!    night's 12".
//! 2. **It arrives when cruise brings it.** C steams 180 nm in its first
//!    night, 90 in each daylight pulse, 360 in its first day, and the last
//!    120 nm in the first 8 hours of its second night: it is at H in the
//!    night pulse of its second day under way, after 32 hours' steaming.
//! 3. **What it burns.** Each destroyer burns 480 x 0.125 = 60 t and arrives
//!    with 440 of her 500. The carrier burns 480 x 0.333333 = 160 t, to the
//!    last place the arithmetic keeps, and arrives with 2,840.
//! 4. **The weighing on leaving.** Out and home is 960 nm. A destroyer needs
//!    960 x 0.125 x 1.2 = 144 t. With one destroyer's fuel set to 150 t, C
//!    sails. With it set to 140 t, C does not sail: it stays at B, and the
//!    staff's reason names that destroyer, the fuel aboard and the fuel
//!    needed. At press the need is 960 x 0.125 = 120 t: at 125 t it sails and
//!    at 115 t it does not.
//! 5. **It is not sent home on arriving.** With the destroyer at 150 t, she
//!    arrives with 90 t. The passage home at cruise times the margin is 480 x
//!    0.125 x 1.2 = 72 t. On the morning after C arrives it is on H, it is
//!    given no route, and it is not sent home for fuel.
//! 6. **A long passage.** H is 30 hexes from B: 1,200 nm. Out and home is
//!    2,400 nm and a destroyer needs 2400 x 0.125 x 1.2 = 360 t, less than
//!    her 500: C sails at cruise. It steams 360 nm in each of three days,
//!    1,080 nm, and the last 120 nm in the first 8 hours of its fourth
//!    night: 80 hours. Each destroyer burns 1200 x 0.125 = 150 t and arrives
//!    with 350. Before this rule C did not sail at all: at full speed out and
//!    home a destroyer needed 2400 x 0.5 x 1.2 = 1,440 t.
//!
//! ## A carrier force at sea
//!
//! 7. **Routed to its hex from the sea, at cruise.** C begins stopped at sea
//!    at (6,0), 6 hexes from B, its home port, with H at (12,0), 6 hexes on:
//!    240 nm, 16 hours at cruise and 8 at full speed. The passage out and
//!    home is 240 + 480 = 720 nm, and a destroyer needs 720 x 0.125 x 1.2 =
//!    108 t. With a destroyer at 115 t, C is routed to H at cruise. Before
//!    this rule it went at full speed, weighed for nothing.
//! 8. **Short, it is routed home.** With that destroyer at 100 t, C is not
//!    routed to H. It is routed to B at cruise, and the reason names the
//!    destroyer. The passage home is 240 nm and she burns 30 t.
//!
//! ## A chase
//!
//! 9. **Closing is at full speed.** C is on H with a contact held as a
//!    carrier force at a hex it would close to today, 4 hexes from H toward
//!    B: 160 nm out and 320 nm from there home. At full speed a destroyer
//!    needs (160 + 320) x 0.5 x 1.2 = 288 t. With every destroyer above 288 t
//!    C closes, at full speed, exactly as before this rule: the same route,
//!    the same speed and the same reason.
//! 10. **A force that cannot afford to close does not close.** With one
//!    destroyer at 280 t, C does not close, as before this rule, and it is
//!    given no route toward the contact at cruise either.
//!
//! ## A force with no home port
//!
//! 11. **Cruise where the night is enough.** X is 4 hexes from G: 160 nm,
//!    10.7 hours at cruise. G is ordered at cruise, as before this rule.
//! 12. **Full speed where only full speed makes the night, and the fuel
//!    covers it.** X is 8 hexes: 320 nm, 21.3 hours at cruise and 10.7 at
//!    full speed. Out and on to B2 at full speed is 520 nm, and a destroyer
//!    needs 520 x 0.5 x 1.2 = 312 t. With full tanks G is ordered at full
//!    speed, as before this rule.
//! 13. **Cruise where the fuel does not cover full speed.** The same, with
//!    one destroyer at 300 t. At cruise she needs 520 x 0.125 x 1.2 = 78 t.
//!    G is ordered at cruise and goes, and the reason says the fuel does not
//!    cover full speed. Before this rule G did not go.
//! 14. **Cruise where neither speed makes the night.** X is 12 hexes: 480
//!    nm, 32 hours at cruise and 16 at full speed. G is ordered at cruise.
//!    Before this rule it was ordered at full speed. Out and on to B2 is 680
//!    nm and a destroyer needs 680 x 0.125 x 1.2 = 102 t.
//! 15. **Short at cruise, it does not go.** The same, with one destroyer at
//!    100 t. G is given no route and stays where it is, and the staff hands
//!    in the notice that the intent cannot be met, whose reason names that
//!    destroyer, the 100 t aboard and the 102 t needed.
//! 16. **No base that can fuel it: a quarter is kept.** B2's fuel is nothing
//!    and X is 12 hexes. The passage out burns 480 x 0.125 = 60 t, times the
//!    margin 72 t, and a quarter of a destroyer's capacity is 125 t: she
//!    needs 72 + 125 = 197 t. With one destroyer at 200 t G goes, at cruise.
//!    With her at 190 t G does not go, and the notice names her. Before this
//!    rule nothing was weighed and G went at full speed.
//!
//! ## The rest
//!
//! 17. **Back from an oiler at cruise.** A force that has fuelled from an
//!    oiler's force and is routed back to its station more than a night's
//!    cruise away is ordered at cruise, and its fuel is weighed at cruise.
//!    Before this rule it was weighed at cruise and ordered at full speed.
//! 18. **A bent way is weighed.** A carrier force with no home port serving
//!    a deny, for which the staff would choose a way that is not the
//!    shortest: where that way's miles at cruise times the margin, and a
//!    quarter of capacity beyond, are more than a destroyer has, that way is
//!    not chosen. Before this rule every way passed for such a force.
//! 19. **At preserve the force, always cruise,** a chase included, as before
//!    this rule.
//! 20. **What is not touched.** A stand's sortie from its home port, a
//!    bombardment and a supply run by night are given, in the scenarios that
//!    hold them today, the orders and reasons they were given before this
//!    rule.
//!
//! # Properties
//!
//! - **More fuel never stops a force or ends its operation sooner.** For C
//!   at B with H at 12 hexes, and for G with X at 12 hexes and B2 fuelling,
//!   with one destroyer's fuel at every 10 t from 0 to 500: once a value
//!   sails, every greater value sails; and wherever the force sails it is on
//!   its hex on the last morning of the game and has not been routed home.
//! - **No full speed but for a chase or a night's run.** In every game of
//!   this file the staff orders full speed only under statements 9 and 12.
//! - **Nothing stops at sea for want of fuel.** In every game of this file
//!   no force of side A records that it ran out of fuel.
//!
//! The tests are written by the build under these statements.
