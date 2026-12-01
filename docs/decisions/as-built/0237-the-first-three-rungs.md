# 0237, as built: The first three rungs

## Planned: rung 1 on the table (Nov 27, 2026)

Written by the architect before any code, as the record's class table says: what the pull request "rung 1 on the table" (class 2, the record's step 3, second half) makes, in words and in values. It is built from `main` once rung 1's game (scenario 138) and the chart of a hand-written map are merged. The statements of its screen check are the doc comments of four functions in `table/check_screen.py`, written with this section; each fails "not built" and none is called from `main()`. The developer fills them and adds the calls. A statement or an expected value that the build cannot meet goes back to the architect; it is not changed to pass.

### Two things found while writing this

1. **The table cannot give rung 1's order today.** The record lists "the supply order with its floor, interval, forces and source" as built and used as it is. That is true of the engine and of the seat's tools, and false of the page: its order paper offers "Keep it supplied, 30 days" and nothing else (`table/index.html`, `ends`), and the page never sends `interval_days`. A floor of 30 days with no interval sends 30 t twice and the source goes unfed, so the rung cannot be won from the page. The designer's first answer makes the floor and the interval his, so the paper learns the two numbers in this pull request ("The order paper", below). It is what the table gives, with the rules as they are: class 2, and no other game's order moves.
2. **Leave to launch is withheld by default, and the hand calculation gives it.** Every case of `tests/scenario_138_one_ship.rs` gives both leaves on day 1. On the table a game begins with leave to prepare given and leave to launch withheld, so the staff readies its plan, the clock stops on "the plan waits for the commander's leave", and he approves it. Tried by the architect on Nov 27, 2026 through the seat's tools (the order previewed and approved, the plan approved at the stop, `run` to the end): 2 and 5 is met and 2 and 6 fails at the source as proved, but the band is not the proved one. 2 and 4 is met, and a floor of 1 day fails by one night at the forward place whatever the interval. A trial is not a hand calculation. The designer settled it ("The designer's answer", below): he gives leave to launch himself on the first evening, by the switch the page has, and the game he plays is the proved one.

### What the player meets

He starts the table, and the new game screen lists "Rung 1: One ship" first. He picks it and reads three lines and the mission. The Allied seat is the only one offered. He presses BEGIN. The directive opens of itself, as every game's first directive does: the challenge. He touches Base T, picks "Keep it supplied", names the ship and Base S, sets two numbers and signs. Under YOUR ORDERS he presses WHEN READY, so that plans launch when ready, and carries on. The clock stops when the staff cannot meet the order, which with a right answer is day 13. When day 14 is fought, "Read how it ended" says whether the mission was met.

### The entry

First in `table/scenarios.json`, before the Eastern Solomons. Every other entry is byte for byte what it was.

```json
{
 "id": "ladder-1-one-ship",
 "map": "data/map/placeholder_ladder.toml",
 "name": "Rung 1: One ship",
 "dates": "An invented sea",
 "days": 14,
 "placeholder": true,
 "lines": [
  "The first rung of the ladder: one ship, one order, no enemy.",
  "You command at Base S, which has the stock, the fuel and the ship. Base T, 200 miles away, is the forward garrison.",
  "A placeholder game: the sea, the bases, the ship and the men are invented."
 ],
 "sides": {
  "allied": "Keep both garrisons fed. Every man, here and forward, is to be fed every night to the end of day 14. The forward garrison holds five days of food. Our own men eat from the stock you ship from, and it holds 5 t more than both need. Your one ship carries six days of the forward garrison's food at a time, and the fuel on hand is enough for two round trips."
 },
 "islands": [],
 "directives": {
  "allied": "table/directives/ladder_1_allied.json"
 },
 "mission": {
  "measure": "every_night_fed",
  "last_day": 14,
  "places": [
   { "q": 0, "r": 0, "name": "Base S" },
   { "q": 5, "r": 0, "name": "Base T" }
  ]
 },
 "pairings": [
  {
   "allied": "person",
   "japanese": "engine",
   "engine": "absent",
   "file": "data/scenarios/ladder/138_one_ship.toml"
  }
 ]
}
```

- **The mission's words** are the record's, as the designer confirmed them, letter for letter. The lines name the two places, because the verdict names them.
- **No `start`.** The page counts days: "Day 1", "DAY 3 OF 14". The screen's small line reads "An invented sea · 14 days".
- **No `japanese` under `sides` or `directives`,** and one pairing: no agent, no game from the other side.
- **`"engine": "absent"`** is a new value. The screen says for it: "There is no enemy in this game: the Japanese side has nothing." (`ENGINE_IS`, one line added; the three it has are unchanged.)
- **The measure is data.** `every_night_fed` is the only measure there is. `places` are the hexes whose nights count, in the order the verdict speaks of them, each with the name the verdict uses, which is the base's name as the page shows it (`cleanName` of the seat's own name for its base in that hex; statement L6 holds the two equal). `last_day` is the last day whose night counts.
- **The note** at the head of the file gains one sentence, after "Each pairing names who holds each side (person, agent or engine) and the file.": "A rung of the ladder (decision 0237) is an invented game with no enemy: its other side is the engine's and has nothing (\"engine\": \"absent\"), it names no date for day 1, and its \"mission\" is the measure its verdict is read by."

The bridge gives the game's page the mission as `config.mission`, the entry's value unchanged, and gives no such key to a game whose entry has none (`table/serve.py`, `open_game`; `web/door.js`, where it builds the same config). What the screen is given of a scenario (`offered`) is unchanged.

### The directive

`table/directives/ladder_1_allied.json`:

```json
{
 "note": "The directive for the Allied seat of rung 1 of the ladder (decision 0237). A placeholder: the command, the places, the ship and the men are invented, and the page shows each name without the word. Written for the game in its own words. The mission is the record's, as the designer confirmed it.",
 "directives": [
  {
   "number": 1,
   "when": "start",
   "from": "Area Commander",
   "to": "Commander, Base S",
   "subject": "Both garrisons fed",
   "parts": [
    {
     "heading": "1. Situation",
     "text": [
      "You command at Base S. It has the stock, the fuel and one ship, Fast transport 1. Base T, 200 miles away, is the forward garrison. Each place has 1,000 men, who eat 5 t a day. There is no enemy within reach."
     ]
    },
    {
     "heading": "2. Mission",
     "text": [
      "Keep both garrisons fed. Every man, here and forward, is to be fed every night to the end of day 14. The forward garrison holds five days of food. Our own men eat from the stock you ship from, and it holds 5 t more than both need. Your one ship carries six days of the forward garrison's food at a time, and the fuel on hand is enough for two round trips."
     ]
    },
    {
     "heading": "3. Guidance",
     "text": [
      "Give the staff one order: keep Base T supplied. Name the ship, and Base S as its source, and set its two numbers: the days of food Base T is never to fall below, and the days more that each run brings. The staff does the rest: it sizes each run from those two numbers, loads the ship and sails her.",
      "Then tell the staff that plans launch when ready, under YOUR ORDERS, and carry on: it will not sail the ship without that leave.",
      "When day 14 is fought you are told whether the mission was met and, if it was not, which garrison went unfed and on which nights."
     ]
    }
   ]
  }
 ]
}
```

The second paragraph of the guidance is the designer's answer ("The designer's answer", below).

### The order paper: the floor and the interval

Where the end chosen is "keep it supplied", the paper shows one more row, as it shows the patrol's distance for a patrol (`o-patrol`):

- The row `o-supply`, hidden for every other end, with two whole numbers. `o-floor`: "Never below" [n] "days of supply", from 1 to 99, starting at 30. `o-interval`: "Each run brings" [n] "days more", from 1 to 99, starting empty; while it is empty the row says "left to the staff: 15 days".
- The end reads "Keep it supplied", with no number in its name.
- **What is sent.** `floor_days` is the number shown: 30 where the field is empty or no number, and held to 1 to 99. `interval_days` is sent where the field holds a number, held to 1 to 99, and is not sent where it is empty. So a paper nobody touched sends what it sends today, key for key: `intent_kind`, `base`, `floor_days` 30.
- A change of either number asks the staff's reading again, as a change of the patrol's distance does.
- A place's card says an order in force with its numbers: "Kept supplied, 2 days, each run 5 days more"; with no interval set it says what it says today.
- Nothing else of the paper changes: the ship and the source are named under LIMITS as today, and no word for any other end moves.

### The verdict

**What it reads.** The seat's `events` tool, once for each day from 1 to `last_day`, through the page's `dayEvents`, and `config.mission`. Nothing else: no briefing, no list of bases, no result, no replay, save or log, and nothing the page kept from earlier in the game. A page loaded again after the end asks again.

**When.** Once, when the game is over, on the paper HOW IT ENDED, which "Read how it ended" opens. Nothing is said of the mission during play beyond what the page says today: the directive stays under Staff, and each evening's summary from the staff says of a night unfed how many men went unfed and where. A game lost on day 7 is told as lost on day 14. The night's meal is the first thing of a day, so the last night is among the events of day `last_day`, and it is read after that day is fought.

**What counts.** An event of kind `men_fed` in the night pulse whose words give a hex of `places` and an unfed count above 0. The words are the engine's: "Allied men ashore at (5,0): 0 of 1000 fed from base:2, 1000 unfed", or, where the side has no base in the hex, "Allied men ashore at (3,3): no base of the side, none of 600 fed, 600 unfed". Two such events of one hex in one night are added. A `men_fed` event whose words fit neither form, or a day that was not answered, makes the mission not judged: the page never says "met" of a game it could not read whole.

**The words.** The page's own function `missionLines(mission, days)`, which draws nothing and asks nothing: `days` holds each day's events, day 1 first, or nothing for a day not answered. It gives the lines, the first of which is one of three.

- **Met:** "Mission met." and then "Every man was fed every night to the end of day 14, at Base S and at Base T." The places are the measure's, in its order, each named: one place is "at A.", two each take their own "at", "at A and at B.", and three or more are joined as English joins a list under one "at", "at A, B and C."
- **Not met:** "Mission not met." and then one sentence for each place that had a night unfed, in the measure's order, and within a place one sentence for each count of men, in the order of its first night:
  - "1,000 men at Base T went unfed on the night of day 14."
  - "1,000 men at Base S went unfed on the nights of days 13 and 14."
  - "1,000 men at Base T went unfed on the nights of days 7, 8, 9, 12, 13 and 14."
  - A count of one is "1 man at". Numbers take their commas.
- **Not judged:** "The mission could not be judged." and then "Day 9 could not be read." for the first day not answered, or "A report of the men fed on day 9 could not be read." for the first event that did not fit.

**On the paper.** Where the game has a mission, HOW IT ENDED opens with the verdict in place of "The game is over. This game set no objectives, so the umpire gives no result.": the first line as a stamp, "MISSION MET" as a victory is stamped and "MISSION NOT MET" as a defeat is, the other lines under it, then "Day 14 of 14 is fought." and the button for the war diary as today. Not judged has no stamp: its two lines are plain. While the days are being asked the paper says "Reading the nights." Nothing is scored, nothing is compared with the staff, and a game with no mission reads as it does today.

### The screen check

Four functions in `table/check_screen.py`, above `main()`, each with its statements in its doc comment:

| Function | Holds |
| --- | --- |
| `rung_one_on_the_list(bridge)` | L1 to L9: the entry, the directive, the screen, the game begun with no date, and the switch for leave to launch |
| `the_supply_orders_two_numbers(bridge)` | O1 to O6: the row, what is sent, and that an untouched paper sends what it sent |
| `the_verdict_in_words()` | W1 to W9: `missionLines` in node on events of the tool's shape |
| `rung_one_played_three_ways(bridge)` | V1 to V4: 2 and 5, 2 and 6, 2 and 4, each with leave to launch given; what the verdict read |

The expected verdicts of V1 to V3 are the nights of statements 3, 5 and 6 of `tests/scenario_138_one_ship.rs` (cases A, B and C), said in the verdict's words:

| Game | The lines |
| --- | --- |
| 2 and 5 | "Mission met." / "Every man was fed every night to the end of day 14, at Base S and at Base T." |
| 2 and 6 | "Mission not met." / "1,000 men at Base S went unfed on the nights of days 13 and 14." |
| 2 and 4 | "Mission not met." / "1,000 men at Base T went unfed on the night of day 14." |

**Three expectations of the checks that stand today move, on the architect's word, and no other:** in `the_screen`, the list of ids gains `ladder-1-one-ship` first and the counts of games gain 1 first; and the loop that asks every side of every entry for a directive at the start with a mission asks it of each side that a person or an agent may hold in some pairing of the entry, since a side only the engine ever holds needs none. `PAGE_LOAD_CALLS` is unchanged: the verdict's reading is at the end and is no part of a page's load.

### The pin of offered files, the browser's check and the pack

- **`crates/sim-cli/tests/pack_from_source.rs`.** `OFFERED` becomes eleven, with `data/scenarios/ladder/138_one_ship.toml` added last, so that `OFFERED[4]`, the file two tests take apart, is still Midway's. The two comments that say "ten" say "eleven". Nothing else in the file changes, and its three tests pass.
- **`web/games/138_one_ship.mjs`:** the plain game, as the ten others are: the file, the seat `allied`, `toTheEnd`. It is statement 10's, whose words in the head of `web/check.mjs` become "Each of the eleven offered files".
- **`web/games/orders-ladder-one-ship.mjs`,** and a statement 17 in the head of `web/check.mjs`, copied word for word, with its number in the table of statements by name: "17. Rung 1, the Allied seat: the reads of a page's load, then the supply order for base 2 at a floor of 2 days and an interval of 5, with ship 1 and base 1 as its forces, previewed and then signed, leave to launch given, then `run` to the end with whatever stops it answered by `run` again, then `events` of each day from 1 to 14 as the verdict asks them. Every answer and the saved game are the native door's, byte for byte." No expected value is written in the game: the check compares the two builds.
- **The pack.** `node web/offered.mjs` prints eleven files, the rung's first. `sh scripts/web/build.sh` packs them, makes the chart of the ladder's map for the site and copies the directive; no line of the script changes. `web/door.js` gives the page `mission` as the bridge does.
- **The equality the architect is shown:** `node web/check.mjs` ends "Every check held", with the lines of statement 17, of statement 10 for `138_one_ship`, and "web/games holds one game of the check for each of the 11 scenario files the list offers, and no other plain one".

### What must not change

- No crate's `src`, no `Cargo.toml`, nothing under `data/`, nothing under `tests/`, no rule, nothing in `docs/rules/` or the glossary. Scenario 138, its map and its test are as merged. Of `crates/`, the one list in `pack_from_source.rs` and its two comments.
- Every other entry of `table/scenarios.json` and every other directive, byte for byte.
- What the page sends for an order to keep a place supplied that nobody touched, and every word the page says for any other end.
- `PAGE_LOAD_CALLS`, `theReadsOfAPageLoad`, and every statement of `web/check.mjs` but the count in statement 10 and the new statement 17.
- Every expectation of `check_screen.py` and `check_watch.py` but the three named above.
- No agent's pairing, no dry run (the seat of this file is not offered `trial`, and the paper shows none), no points, no date.
- `table/README.md` is amended to say what is new: the entry and its keys `mission` and `engine` "absent", a game with no date, the two numbers on the order paper, and the verdict on HOW IT ENDED.

### What the architect is shown

The pull request's diff, and the output of: `python3 table/check_screen.py` (the lines of the four functions, and "all held"); `node web/check.mjs`; `cargo test -p sim-cli --test pack_from_source`; `node web/offered.mjs`; `git diff --stat` against `main`; and the paper HOW IT ENDED of the three games of V1 to V3, as text or as a picture.

### How to start it

From the top of the repository:

```
cargo build --release -p sim-cli
python3 table/serve.py
```

The bridge prints "The table is at" and an address. Opened in a browser, it shows A NEW GAME with "Rung 1: One ship" first on the list: pick it, and BEGIN. The browser's build has it too: `sh scripts/web/build.sh`, then `python3 -m http.server -d target/web/site 8000`.

### The designer's answer (Nov 27, 2026)

**The question put.** On the table every game begins with leave to launch withheld: the staff readies its plan, stops the clock and asks. The answers proved by hand give that leave on day 1. Three courses were offered: (a) he approves the plan at the stop, the directive says so and the architect adds a case H to the hand calculation for that path; (b) the scenario gives leave to launch itself, a class 3 change to scenario 138; (c) the directive tells him to give the leave himself.

**His question back:** "Since the game is now about planning - can the plan be approved before the clock starts running?"

**The reading, from the code and from runs of the engine through the seat's tools that day.**

- The plan exists on the first evening. Once the supply order is signed at 1800, before day 1 is fought, the seat's `plans` lists plan 1 as a draft with no run yet.
- Approving that plan then does not launch it. `approve` of a plan prepares a draft or releases a plan that is preparing; on the first evening it moves plan 1 from draft to preparing, and the clock still stops later on "the plan waits for the commander's leave".
- The switch does. Under YOUR ORDERS on the stop paper the page has the line "Plans launch: on my word" with the button WHEN READY, which sends `set_leave` for the leave to launch. It can be pressed on the first evening. With the order signed and the switch pressed before day 1, the game is the hand calculation's: 2 and 5 met, 2 and 6 the source unfed on the nights of days 13 and 14, 2 and 4 the forward garrison unfed on the night of day 14, and the whole table of the record's "Rung 1 with two sides to fail on", cell for cell.

**Settled: course (c), by the page's own switch, before the clock runs.** No scenario changes and the page needs nothing new for it. The directive's guidance says it in its second paragraph, as written above. V1 to V3 stand as written: they give leave to launch with the order. V5 (the plan approved at the stop) and case H are withdrawn: that path is play, and is not proved or checked. The list check gains L9: the switch is on the page and can be pressed before day 1.

## The card on the new game screen, cut short (Nov 27, 2026)

The designer read rung 1's card on the new game screen and found it too long and too technical for a first game: "We could do with much less, so that users may actually want to try it." The card is cut to this, in `table/scenarios.json`:

```json
"lines": [
 "Welcome, Commander. Your first command is a quiet one: one ship, one order, no enemy.",
 "Thornwick, 200 miles away, depends on you for its food.",
 "A placeholder game: everything in it is invented."
],
"sides": {
 "allied": "Keep both garrisons fed."
}
```

The entry above in this file shows the card as first built. The directive opens when the game begins and carries the mission in full, as the designer confirmed it, with every figure: its mission paragraph is unchanged.

The designer then asked that the directive be "a bit more friendly and welcoming, after all, this is the commander's onboarding mission". Three places of it changed, still in the Area Commander's voice. The situation opens "Welcome to your first command. Saltmere is yours, with its stock, its fuel and one ship, the fast transport Merrowdale." and ends "There is no enemy within reach, so take your time and learn the work." The guidance opens "You need give only one order. Tell your staff to keep Thornwick supplied: name the ship, and Saltmere as its source, and set its two numbers:" and goes on as it did. Its last paragraph ends "If it goes badly, begin again: that is how this work is learned. Good luck." The directive shown earlier in this file is the one first built. The entry's `mission`, its pairing and the scenario are unchanged. The card still has three lines, the last beginning "A placeholder game", and the header still says 14 days.

One check changed with it. `table/check_screen.py`, statement L3, held the directive's mission to be the entry's `sides.allied`, letter for letter. It now holds that `sides.allied` is "Keep both garrisons fed." and that the directive's mission begins with it: the card says the mission in brief and the directive says it in full.

## Islands on the ladder's chart, and where a rung opens (Nov 27, 2026)

The designer, of the same first look: "The map has what it needs other than proper islands. We need to make a good impression on the new player. Also, maybe have these islands more towards the middle of the map rather where it currently is, at the top-left?"

- **The islands.** `table/chart/placeholder_ladder_coast.json` is new: six invented outlines, one island under each of the map's four coast hexes, S (0,0), T (5,0), U (0,14) and E (3,3), and an islet off S and off T. Each lies inside its own hex. It is for the eye only, as every map's coast file is: the page draws it and the game reads none of it. The map, `data/map/placeholder_ladder.toml`, and the scenario are unchanged.
- **Where a rung opens.** The page has `openOnMission`: a game whose entry has a `mission` opens looking at the middle of the mission's places, leant in (zoom 0.3), where every other game opens on the whole table. Sat right back, the table is whole as before. So rung 1 opens on its two places in the middle of the view.
- **Not done: the map itself.** S and T still lie in the map's north-west, since the one map holds the far place of rungs 2 and 3 fourteen rows south. Moving them toward the middle of the table means changing the map's extent, which is data shared by three rungs, and is left for the designer's word.
- **The check.** `table/check_screen.py`, statement L3a: the coast file's note, its six closed rings, each inside the hex of one of the four places, and `openOnMission` defined once and called once.

## Rung 1's things renamed (decision 0241, Nov 27, 2026)

Under decision 0241 rung 1, a game invented whole, names its things without the word "Placeholder": base S is Saltmere, base T is Thornwick, their garrisons are the Saltmere garrison and the Thornwick garrison, and the ship is Merrowdale. Changed with it: the five names in `data/scenarios/ladder/138_one_ship.toml`; the mission's two place names in `table/scenarios.json` and the card's second line; the directive, which is to "Commander, Saltmere" and names the places and the ship; and in `table/check_screen.py` the mission, the verdict's words (W1 to W8, V1 to V3) and statement L3, all restated with the new names and nothing else. Statement L1a is new: the scenario's five names, and none of them in `data/oob`. Wherever this file above says "Base S", "Base T" or "Fast transport 1" of the game as first built, the game now says the new name.


## Rung 3 before rung 2: the ruling, and rung 3's game as planned (Nov 28, 2026)

### The ruling on the order

The manager asked whether rung 3 may be built before rung 2, since it does not wait for rung 1's play as rung 2's figures do. Ruled by the architect, in two parts.

1. **Rung 3 before rung 2: yes.** The record's steps 5 and 6 are the architect's order and no rule. Rung 3 reads nothing of rung 2's: its file names neither the far place nor the freighter, its measure is its own, and the floor and the interval it uses are rung 1's. Rung 2's figures still wait for the designer's account of rung 1 (the record, "Not yet tried widely"). The numbers stand: rung 2 is scenario 139 and rung 3 is scenario 140.
2. **Before the designer's account of rung 1: his to say, not the architect's.** The record's step 4 reads "The designer plays rung 1. His account decides whether 5 and 6 go on as planned", and "What was weighed" keeps `levels.md`'s suggestion that rung 1 is built and played first. That is his gate, and it stands before both rungs. He has played rung 1 (decision 0241 opens on his words after playing it, and this file records three of his remarks on its card, its chart and its names); none of them speaks against a rung, and none says to go on. So what is the architect's own is written now, and is at risk if his account moves rung 3: the scenario file and the hand calculation, on a branch. **No developer is briefed, nothing is merged and nothing goes on the table's list until he says to go on.**
3. **The designer's answer (Nov 28, 2026): go on.** The manager put both things of this section to him: whether rung 3 goes on now, and which course its mission takes ("A question for the designer", below). His words in reply were "Go with a". That is taken as both: rung 3 goes on, before rung 2, and its mission is course (a). So the gate of part 2 is open for rung 3: its game is briefed to a developer (the brief below, class 3) and its table is planned in full ("What rung 3 on the table needs", below, class 2). He has given no fuller account of playing rung 1. Rung 2's figures still wait for that account, as the record has it, and nothing of rung 2 is written.

### What is written

- `data/scenarios/ladder/140_men_then_food.toml`, placeholder data by the architect, on the ladder's map. Its things are named under decision 0241: Saltmere and Merrowdale as in rung 1; Emberholt, the empty place E; the transports Farrowby, Gadwell and Hestercombe; the Saltmere battalion. None is a name in `data/oob`.
- `tests/scenario_140_men_then_food.rs`: the hand calculation, seven cases and eleven statements, filled by a developer to the brief below and read by the architect on Nov 28, 2026 (pull request 787): eleven tests pass, and the last day's hash of each of the seven games is pinned as `scenario_140_a` to `scenario_140_g`. No number, statement or case was changed. It is declared in `tests/all.rs`. On the live figures, by question 8.

**The figures settled,** beyond the record's: the source holds 200 t of supply and no fuel; each transport holds 200 t of fuel and the supply ship 300 t (a round trip to E burns 52 t in a ship), so fuel decides nothing on this rung; the unit has the standard experience, so it needs no training.

**The cases,** each checked on the engine on Nov 28, 2026:

| Case | The orders | Nights unfed at E | The place |
| --- | --- | --- | --- |
| A | Press; supply at 2 and 5 on day 13 | None; runs of 15 t on days 13 and 18 | Ours from day 12 |
| B | Press; supply on day 14 | None; runs of 18 t on day 14 and 15 t on day 19 | Ours |
| C | Press; supply on day 15 | 1 (day 16); the run lands that morning, after the meal | Ours |
| D | Press; supply on day 12 | 6 (days 16 to 21); the order is refused, the base is the enemy's | Ours |
| E | Press; a hold of base 2 on day 1, with the supply ship and the source | None; the staff forms the supply on day 13, runs of 30 t on days 14 and 20 | Ours |
| F | Balanced | None: no man is ever ashore there | The enemy's at the end; the men are aboard at S |
| G | Balanced, then press on day 17; no supply | None; landed on day 18 and fed by the rations on the nights of days 19 to 21 | Ours from day 18 |

**The directives changed on Dec 1, 2026, by the designer's ruling of Nov 30, 2026, "Teach the waiting order"** (decision 0248's as-built page, ruling 37): the first directive's fourth paragraph of guidance and the second's first are as written below, and what they were is in that ruling. No figure, measure or expected number moved.

**Case D changed on Nov 30, 2026, by decision 0248, rule 7.** A supply order for a base that is not yet the side's is no longer refused: it is taken in, waits for the base and is served from the morning the base is the side's. Case D is now case A in everything carried (runs of 15 t on days 13 and 18, nobody unfed), its pin `scenario_140_d` moved, and what it was is kept as "press with no supply order". Wherever this page says below that the order is refused before the place is his, read this; the ruling and what it means for the rung are in `docs/decisions/as-built/0248-an-operation-in-phases.md`, "The architect's rulings on step 1's build".

### Three things found while writing it

1. **A ship is charged 208 nm from S to E, not 240.** The map's comment and the record count six hex steps of 40 nm. On open water a step is charged the miles it brings the force closer in a straight line (chapter 2), so the passage is 40 times the square root of 27: 208 nm, 13 hours at 16 kn. Nothing of the rung turns on it: a passage is one day either way. The map file is not changed, since its bytes are in rung 1's pins; the scenario file and the test give the 208.
2. **A hold may be given on any day up to day 13, and a supply order only on day 13 or 14.** Tried and not proved: a hold given on day 2, 12 or 13 feeds every night as case E does; one given on day 14 has the supply formed that day and the run ordered on day 15, and the men go unfed on the night of day 16. A hold at press forms the supply at a floor of 1 day and feeds every night too. Tried at press with the supply order on day 13 and on day 14, for floors of 1, 2, 3, 5, 8 and 10 days and intervals of 1, 2, 3, 4, 5, 6, 10 and 15: every pair feeds every night but the smallest (1 and 1, three nights unfed; 1 and 2, and 2 and 1, two; 1 and 3, 2 and 2, and 3 and 1, one). The source has stock to spare, so nothing fails on too much. Given on day 15, every pair has at least the night of day 16 unfed.
3. **The rung can be won with no food sent: case G.** The mission as the record has it says the place is to be ours and no man ashore there unfed "to the end of day 21", and names no day by which it is to be taken. The landing is ready at press from day 11 on, whenever press is given. Press given on day 17, 18, 19 or 20 lands the men on day 18 to 21, the place is ours that day, and the three nights of rations reach the end of the game. Tried on each of those days: mission met by its words, with no supply order and no hold. So the second half of "men, then food" can be skipped by landing late, and a player who starts at balanced, sees "ready on day 21" and presses late is rewarded for it. Press given on any day up to day 11 lands on day 12, as proved; on day 12 to 16 it lands the day after, and food is needed for the nights after the rations.

### A question for the designer

**Should rung 3's mission name the day by which the place is to be taken?** Courses:

- **(a) It names day 14.** "Seize the place, reported empty, by the end of day 14, and hold it with its men fed: it is to be ours by then, and no man ashore there is to go a night unfed, to the end of day 21. Men land with three nights of rations." Press given by day 13 meets it; the rations then end by the night of day 17 at the latest, so food must follow in every game that meets it. The verdict gains one reading: the first night the seat's own events show men of his fed or unfed in the hex is the day after the landing, so "taken by day 14" is "a report of his men ashore there on the night of day 15", read from the same events it reads already. No scenario figure, test or rule changes; case G stays as proof of what a late landing does, and the verdict calls it not met.
- **(b) It stands as it is.** Landing late is an answer he is let find, as the hold is. The rung then teaches the risk and may not teach the food.
- **(c) The game is made longer or the rations fewer.** Not offered: a longer game moves the late days and does not close them, and the rations are a figure of the ground file that every game on the table reads.

**The architect recommends (a).** The rung's name and the record's "Why it is a decision" both say the food is part of it, and a day in a mission is what a mission from above has. The game is built the same under (a) and (b); the answer is needed before rung 3 goes on the table, since it is in the mission's words and in the verdict.

**Answered on Nov 28, 2026: course (a).** The designer's words were "Go with a". The mission names day 14: the place is to be ours by the end of day 14. Its words, with the place named as decision 0241 has it, are in the section on the table below, and so is how the verdict reads the day, which is settled there and is not the reading sketched under (a) above: the day is read from the seat's own report that the base changed sides, which says it directly, and not from the first night its men are reported ashore. Nothing of scenario 140, its test or a rule changes. Case G stays in the hand calculation as proof of what a late landing does, and the verdict calls it not met.

### The brief for rung 3's game (class 3)

For one developer. The designer said to go on, on Nov 28, 2026. Work in a worktree on a branch from `main` with the architect's commit merged; one pull request.

- **Read first:** `docs/engineering/roles-and-tests.md`; `tests/scenario_140_men_then_food.rs`, whole; `tests/scenario_138_one_ship.rs`, which is the model for every helper; `data/scenarios/ladder/140_men_then_food.toml`; this section.
- **Fill the eleven tests** of `tests/scenario_140_men_then_food.rs`, each asserting its statement exactly, and remove each `#[ignore]` as it is filled. Load as scenario 138's test does: the file's text with the case's commands added at the mark `# orders`, through `common::from_text_with` and `LoadOptions::default()`, played by `common::played::play`. Read runs from what the staff handed in, stocks and sides of bases from the truth after each day, the men fed from `MenFed`, refusals from `CommandRefused`, notices from the hand-ins.
- **The commands of each case** are in the hand calculation: both leaves on day 1; "take the place at (3,3)" as intent 1 with the forces limit of task force 1, land unit 1 and source base 1; the risk limit of intent 1; the supply order as intent 3 with a floor of 2 and an interval of 5, ship 4 and source base 1; the hold as intent 2 with the same ship and source. Scenario 67's file shows a take's commands and scenario 138's test a supply order's and a hold's.
- **Pin** the last day's hash of each game played in statement 11 in `tests/golden/pinned_hashes.txt`, as `scenario_140_a` to `scenario_140_g`, the way scenario 138's are pinned.
- **Change the doc comment's "Not built" paragraph** to "Built", in scenario 138's words. Change nothing else in the doc comment.
- **Not to be changed:** any expected number, statement or case; the scenario file; the map; any crate's `src`; any figure; any other test; `docs/rules/` and the glossary (no rule changes). Nothing under `table/` or `web/`, and no entry on the list: that is the table's pull request.
- **If a number does not come out,** stop and send the architect the case, the day, what the engine gave and the events of that day. Do not change the number, the file or the commands to pass.
- **Before the commit:** `cargo fmt --all -- --check`, `cargo clippy --workspace --all-targets -- -D warnings`, `cargo test --workspace`.
- **The architect is shown:** the diff; the output of `cargo test --test all scenario_140`; the seven pins; and `git diff --stat` against `main`, which names the test file and the pins file and nothing else.

### What rung 3 on the table needs beyond rung 1's (class 2)

Written by the architect on Nov 28, 2026, before any code, as rung 1's section was, and after the designer's answer above: what the pull request "rung 3 on the table" makes, in words and in values. It is built from `main` once rung 3's game (scenario 140, the brief above) is merged. Everything of rung 1's section that is not said again here holds for rung 3 as it stands: the keys of an entry, `"engine": "absent"`, a game with no date, what the bridge and `web/door.js` give the page, the stamp on HOW IT ENDED, and that nothing is scored. The statements of its screen check are the doc comments of five functions in `table/check_screen.py`, written with this section; each fails "not built" and none is called from `main()`. The developer fills them and adds the calls. A statement or an expected value that the build cannot meet goes back to the architect; it is not changed to pass.

The page as it stands is the page after decision 0240's stages A to C and the reading's mends (pull requests 782 to 784): an order's paper has no list of ends, a supply order's days, ships and source stand on its face and all three must be given before the staff is asked or the order signed, and every other order keeps its limits in the fold LIMITS, the risk first. This section is fitted to that page, and every order below was given on it.

#### What was tried on the page

By the architect on Nov 28, 2026, on a local table with rung 3 on a list of its own: through the seat's tools in the shape the paper sends, and then on the page itself in a browser. A trial is not a hand calculation; where a result below is not one of the proved cases it is said so.

1. **The order to capture.** Emberholt's card, an enemy base's, offers "Capture Emberholt only" and "Neutralise Emberholt". The paper's fold LIMITS has the risk, "Ships and forces" (the Landing force), "Land units" (the Saltmere battalion) and "Supplied from" (Saltmere). With the three named and the risk pressed it signs, and SIGNED reads "Order: Capture Emberholt · Ships and forces: Landing force · Land units: Saltmere battalion · Supplied from: Saltmere · Risk: press". The engine takes the base as its hex, (3,3): the commands are the hand calculation's. Tried and not proved: the order with nothing named and only its risk set gives the same game, since the staff chooses the same force, unit and source.
2. **What he is told of the days.** The staff's reading on the paper does not say when the landing would be ready. Once a day has been fought, the order's plan (YOUR ORDERS, "Capture Emberholt") says "It expects to be ashore on day 22." at balanced, with "Before it lands, the staff wants a count of the enemy at Emberholt. It holds none, and no one is looking for one.", and "It expects to be ashore on day 12." at press. The plan's line "Risk" has CHANGE, which opens the paper "CHANGE OF LIMITS · DRAFT"; pressed and signed there on the evening after day 1, the plan then says day 12. So the risk can be found in the game, from the second evening, and the directive says where.
3. **A hold of a place that is not yet his cannot be given from the page.** The card of an enemy base offers no hold. The seat's tools take one (case E is proved through them), and the record's "decision he owns" and the designer's answer to question 6 both speak of a hold "given with the landing". On the table the hold is found later: from the evening the place is his, its card offers "Hold Emberholt" first, with "Keep it supplied" and "Cover it from the air" under "OR ONLY". Tried and not proved: that hold given on the first evening the place is his, with Merrowdale and Saltmere named in its fold, has the staff form the supply that day and ends with the stocks of case E; given an evening later the men go unfed on one night; given with nothing named, with the landing or on that first evening, it forms no supply and the men go unfed on the six nights from day 16. So the page's first button, alone, loses the game, and the second directive says so in one sentence. This is put to the designer below ("A second question for the designer").
4. **The supply order, once the place is his.** On the evening after day 12 the hex holds three cards: Emberholt, "Landing at (3,3)" (the base the landing formed, which holds the 9 t of rations) and the battalion. Both bases' cards offer the three orders. From Emberholt's card "Keep it supplied" opens the paper of stage C: the days blank empty, "Ships" with the Landing force and "Merrowdale, at Saltmere", "From" with Saltmere and "Landing at (3,3)". The line "Emberholt holds N days of supply." is absent that evening, since the seat has no figure for a place whose men landed that day. With 2 and 5, Merrowdale and Saltmere the reading is "Saltmere · form a force of 1 ship" and "The new force · load 15 t of supply", it signs, and Carry on runs to the end with the mission met. Tried and not proved: the same order given from the landing place's card, for base 3, plays the same game to the same stocks, on the first evening and on the second.
5. **SIGNED does not read a supply order. Found on `main`, on rung 1 as well.** After the supply order is signed, SIGNED says "NOT READ Could not read what is signed. READ AGAIN", on rung 3 and on rung 1's one order alike. The order itself goes: the game plays. The cause: the seat's `queued` gives a supply order's command with no `intent_kind`, since that kind is the default, and the page's `signedLine` reads the kind from that key alone, so `sayIntent` fails on a kind of nothing. It is older than the ladder and was not seen because no check signs a supply order on the page. It is mended in this pull request (statements P6 and P7), or sooner in one of its own if the manager wants rung 1 right first: one line, class 2.
6. **Nothing stops the clock when the place becomes his.** With the capture pressed and leave to launch given, Carry on on the page runs from day 1 to the end of day 21 without a stop, and HOW IT ENDED reads "600 men at Emberholt went unfed on the nights of days 16, 17, 18, 19, 20 and 21." The words "Emberholt is taken. Captured: 0 t of supply and 0 t of fuel." pass among the reports while the clock runs. "How he is told the place is his", below, settles it.
7. **Leave to launch.** With it withheld, as a game on the table begins, the clock stops after day 11 on "A plan waits for your leave"; approved that evening, the men land on day 13 and the place is his that day, a day later than proved and inside the mission. The leave is still withheld, so the supply order's plan stops the clock for it too, two evenings after the order; answered that evening every night was fed in the games tried, and left unanswered the men go unfed from the night of day 17. With the switch WHEN READY pressed on the first evening the game is the proved one. That path is play: it is not proved and not checked, as on rung 1.

#### What the player meets

He starts the table, and the new game screen lists "Rung 3: Men, then food" second, under rung 1. He picks it, reads three lines and the mission, and presses BEGIN. The chart opens on Saltmere and Emberholt together, and the directive opens of itself. He touches Emberholt, picks "Capture Emberholt only", opens LIMITS, names the Landing force, the battalion and Saltmere, sets the risk and signs. Under YOUR ORDERS he presses WHEN READY and carries on. If he left the risk balanced, the order's plan tells him from the second evening that the men are expected ashore on day 22, and he changes the risk. On the evening the place becomes his the clock stops: a second directive has come, "Emberholt is ours". He touches Emberholt, picks "Keep it supplied", gives the days, the ship and the source, signs and carries on. When day 21 is fought, "Read how it ended" says whether the mission was met.

#### The entry

Second in `table/scenarios.json`, after rung 1's and before the Eastern Solomons. Every other entry is byte for byte what it was, rung 1's among them. While rung 2 is not built the list goes from rung 1 to rung 3, and no line says a rung is missing.

```json
{
 "id": "ladder-3-men-then-food",
 "map": "data/map/placeholder_ladder.toml",
 "name": "Rung 3: Men, then food",
 "dates": "An invented sea",
 "days": 21,
 "placeholder": true,
 "lines": [
  "A new task, Commander: a place to take, and then to feed.",
  "Emberholt, about 200 miles away, is reported empty.",
  "A placeholder game: everything in it is invented."
 ],
 "sides": {
  "allied": "Seize Emberholt and keep its men fed."
 },
 "islands": [],
 "directives": {
  "allied": "table/directives/ladder_3_allied.json"
 },
 "mission": {
  "measure": "held_and_fed",
  "last_day": 21,
  "places": [
   { "q": 3, "r": 3, "name": "Emberholt" }
  ],
  "held": { "base": 2, "name": "Emberholt", "by_day": 14 },
  "look": [
   { "q": 0, "r": 0 },
   { "q": 3, "r": 3 }
  ]
 },
 "pairings": [
  {
   "allied": "person",
   "japanese": "engine",
   "engine": "absent",
   "file": "data/scenarios/ladder/140_men_then_food.toml"
  }
 ]
}
```

- **The card is short,** as the designer cut rung 1's: three lines and a mission in brief. The directive carries the mission in full.
- **The measure `held_and_fed`** is new, and `every_night_fed` reads as it did. `places` and `last_day` mean what they mean on rung 1: the hexes whose nights count and the last day. Only Emberholt's nights count: the mission speaks of the men ashore there, and the men at Saltmere are never short.
- **`held`** names the base to be held, by the seat's own number for it, the name the verdict uses for it, and the last day by whose end it is to be the seat's. The base is base 2, the one that was the enemy's, as the record rules ("The two bases in the hex"); the base the landing forms beside it is not read.
- **`look`** is new and for the eye only: the hexes the game opens looking at. `openOnMission` looks at the middle of `look` where a mission has one and of `places` where it has none, so rung 1 opens as it did. Without it rung 3 would open on Emberholt alone, with Saltmere at the edge.
- **"About 200 miles":** a ship is charged 208 nm from Saltmere to Emberholt (finding 1 of "Three things found while writing it", above).
- **The note** at the head of the file is unchanged: what it says of a rung holds for this one.

#### The directives

`table/directives/ladder_3_allied.json`. Two directives: the challenge, and the word that the place is his.

```json
{
 "note": "The directives for the Allied seat of rung 3 of the ladder (decision 0237). A placeholder: the command, the places, the ships and the men are invented, and every name in it is invented (decision 0241). Written for the game in its own words. The mission is the record's with the day the designer gave it on Nov 28, 2026. The second is received when Emberholt is the seat's.",
 "directives": [
  {
   "number": 1,
   "when": "start",
   "from": "Area Commander",
   "to": "Commander, Saltmere",
   "subject": "Emberholt",
   "parts": [
    {
     "heading": "1. Situation",
     "text": [
      "You command at Saltmere. Emberholt, about 200 miles away, is the enemy's on our chart and is reported empty. You have the Saltmere battalion, 600 men, who eat 3 t a day; the Landing force, three fast transports that carry the battalion between them and no cargo; and the supply ship Merrowdale, which carries 30 t, ten days of the battalion's food. Saltmere has stock to spare, and every ship has the fuel she needs. There is no enemy within reach."
     ]
    },
    {
     "heading": "2. Mission",
     "text": [
      "Seize Emberholt, reported empty, by the end of day 14, and hold it with its men fed: it is to be ours by then, and no man ashore there is to go a night unfed, to the end of day 21. Men land with three nights of rations."
     ]
    },
    {
     "heading": "3. Guidance",
     "text": [
      "Two things are yours to decide: the risk of the landing, and the food that follows it.",
      "Order your staff to capture Emberholt. Under LIMITS name the Landing force, the Saltmere battalion, and Saltmere as its source, and set the risk. At a balanced risk the staff rehearses the landing for longer, and wants a count of the enemy before it goes; pressed, it goes sooner and on what it knows. Once a day has been fought the order's plan, under YOUR ORDERS, says when it expects the men ashore, and you may change the risk there.",
      "Then tell the staff that plans launch when ready, under YOUR ORDERS, and carry on: it sails nothing without that leave, neither the men nor the food.",
      "The staff lands the men with their rations and sends no food after them unless you order it. Plan the food now, with the landing: order Emberholt kept supplied from its card on the chart, name Merrowdale, and Saltmere as her source, and set the days of food it is never to fall below and the days more that each run brings. Tell that order to wait, After the capture: it lies ready and acts when Emberholt is ours. You will have word from me then.",
      "When day 21 is fought you are told whether the mission was met and, if it was not, why. If it goes badly, begin again. Good luck."
     ]
    }
   ]
  },
  {
   "number": 2,
   "when": {
    "base_is_yours": 2
   },
   "from": "Area Commander",
   "to": "Commander, Saltmere",
   "subject": "Emberholt is ours",
   "parts": [
    {
     "heading": "1. Situation",
     "text": [
      "Emberholt is ours. The battalion is ashore with its three nights of rations, which lie at its landing place: the chart shows that as a base of its own beside Emberholt. No food follows the men unless you order it."
     ]
    },
    {
     "heading": "2. Mission",
     "text": [
      "As before: no man ashore at Emberholt is to go a night unfed, to the end of day 21."
     ]
    },
    {
     "heading": "3. Guidance",
     "text": [
      "Your order to keep Emberholt supplied, if you gave it to wait for this, acts from now: read it under YOUR ORDERS, and see that Merrowdale, Saltmere as her source and the two numbers, the days of food it is never to fall below and the days more that each run brings, are as you mean them. If you gave none, give it now. The card of Emberholt and the card of the landing place both take the order, and it feeds the same men.",
      "A run ordered this evening is loaded tomorrow and lands the morning after, when that night's meal is already eaten. Count the rations, and do not leave it late.",
      "An order only to hold Emberholt sends no food, unless its limits name a ship and a source."
     ]
    }
   ]
  }
 ]
}
```

- **The mission** is course (a) as it was put to the designer, letter for letter but for the place's name, which decision 0241 gives it. The card's "Seize Emberholt and keep its men fed." is the mission in brief; rung 1's check that the directive's mission begins with the card's words is not asked of rung 3.
- **The guidance names the two things that are his and gives no day away.** It says where the game tells him the day of the landing (finding 2 above), and the second directive gives the two facts the food turns on: a run is loaded the day after it is ordered and lands the morning after that, and the night's meal comes first. With the three nights of rations in the mission, the two evenings on which the order can be given follow, and he is left to count them.
- **Leave to launch** is settled as on rung 1, course (c) of that answer: he gives it himself on the first evening by the page's switch, the directive's third paragraph says so, and the game he then plays is the proved one. Finding 7 above is the other path.
- **The second directive's last sentence** is there because of finding 3: the place's card offers "Hold Emberholt" before "Keep it supplied", and a bare hold sends no food. It names the hold as an answer and leaves him to find that it takes fewer numbers.

#### How he is told the place is his

The record asks that the two days in which the order can be given do not pass unseen: "The screen check must show the clock stopping, or the page saying plainly, when the place is his." Finding 6 is what happens today. Settled: **the clock stops when a directive is received,** and the word that the place is his is a directive.

- **The directive** is number 2 above, received when base 2 is among the seat's bases: `"when": {"base_is_yours": 2}`, the condition the 39 days' Allied directive 2 already uses. That is first true on the evening after the day the place is taken, which is the first evening the supply order can be given. On the proved path it is the evening after day 12, with the orders for day 13 to give.
- **The stop** is a stop of the table's own, and so a tick, as decision 0221's stage 4 has every stop: "a directive from above", in the fold WHAT STOPS THE CLOCK, set by default. Where a directive is received while the clock runs and the tick is set, the clock rests at that evening (in a game that stops between pulses, at that pulse), as it rests for reinforcements where that is ticked. WHY THE CLOCK STOPPED says it in a slip, "FROM AREA COMMANDER" and "Directive 2: Emberholt is ours". The directive opens of itself and stays under Staff, as every directive does today.
- **It is the page's for every game.** In the 39 days the clock now stops when Lunga is taken and directive 2 is received, where today the directive opens over a clock that runs on. No other game on the list has a directive that is not received at the start. No rule changes, no tool of the seat is called, and nothing the bridge or a door answers changes.
- **Not chosen.** The staff's notice that the take is met comes a day later, on day 13, and is no standing interrupt; making it one is a rule. Telling him to tick "each evening" stops the clock twenty-one times. The tick "men ashore" stops only a game that is fought pulse by pulse, which this is not, and men ashore is the morning before the place is his.
- **What the check holds:** S1 to S8 of `a_directive_stops_the_clock`: the tick, where the stop is asked, the slip, the page's own `directiveDue` false after day 11 and true after day 12 on what the seat's `list_bases` answered, that no `run` of those twelve days is stopped by the engine, and that the supply order can be given at that stop.

#### The verdict

Rung 1's section, "The verdict", stands for when it is read, on which paper, and the stamp. What is new is the measure `held_and_fed`.

**What it reads.** The seat's `events` tool, once for each day from 1 to `last_day`, through the page's `dayEvents`; the seat's `list_bases`, once; and `config.mission`. Nothing else, and both are asked each time the paper is opened. The list is the record's reading of a place held ("A place held is the seat's own list of its bases at the end").

**What counts.**

- **A night unfed** is rung 1's: an event of kind `men_fed` in the night pulse whose words give a hex of `places` and an unfed count above 0. The words name the base that paid first, "fed from base:3" on the nights the rations feed and "from base:2" after; the verdict reads the hex and the count and never the base (statement X8).
- **Held at the end** is the base `held.base` being among the seat's bases in the list.
- **The day it was taken** is the day of the last event of kind `base_changed_side` whose words begin with that base, among the days read. The words are the engine's: "base:2 at (3,3) changed from the Japanese side to the Allied side: 0 t of supply and 0 t of fuel kept, 0 t and 0 t lost". The base changes side at the end of the day the men land, so on the proved path the day is 12. The mission's "by the end of day 14" is that day being no later than `held.by_day`.
- **A game with no man ever ashore there** (case F) has no report of the hex and no base of the seat's in it. That is not held. It is never "met" and never "not judged".

**The words.** `missionLines(mission, days, bases)`: `bases` holds the numbers of the seat's bases at the end, or nothing where the list was not answered. For the measure `every_night_fed` it is not read, and rung 1's lines are what they were.

- **Met:** held, taken by the day, and no night unfed. Three lines: "Mission met.", "Emberholt was taken on day 12 and held to the end of day 21.", "No man ashore there went a night unfed."
- **Not met:** "Mission not met." and then what failed, the place first and the nights after:
  - not held at the end: "Emberholt was not ours at the end of day 21."
  - held, and taken after the day: "Emberholt was taken on day 18, after the end of day 14."
  - a night unfed, in rung 1's sentence: "600 men at Emberholt went unfed on the night of day 16." or "600 men at Emberholt went unfed on the nights of days 16, 17, 18, 19, 20 and 21."
  - What was done right is not said: a game that took the place in time and starved it reads the nights alone.
- **Not judged:** "The mission could not be judged." and then one line. The days are read first, in order: "Day 9 could not be read.", "A report of the men fed on day 9 could not be read." or "A report of a base changing sides on day 12 could not be read." Then the list: "The list of our bases could not be read." Then, where the base is held and no report of its changing sides was found: "The day Emberholt was taken could not be read." The page never says "met" of a game it could not read whole.

**Every case of the hand calculation, in the verdict's words.**

| Case | The orders | The lines |
| --- | --- | --- |
| A | Press; supply on day 13 | "Mission met." / "Emberholt was taken on day 12 and held to the end of day 21." / "No man ashore there went a night unfed." |
| B | Press; supply on day 14 | The same three |
| C | Press; supply on day 15 | "Mission not met." / "600 men at Emberholt went unfed on the night of day 16." |
| D | Press; supply on day 12, refused | "Mission not met." / "600 men at Emberholt went unfed on the nights of days 16, 17, 18, 19, 20 and 21." |
| E | Press; a hold given with the landing | The three lines of A |
| F | Balanced | "Mission not met." / "Emberholt was not ours at the end of day 21." |
| G | Balanced, then press on day 17 | "Mission not met." / "Emberholt was taken on day 18, after the end of day 14." |

A day in this table is the day the command is taken; on the table he gives it the evening before, when the page's head reads "ORDERS FOR DAY 13 OF 21".

#### What the page learns

Five things, each what the table gives and none a rule. No end is added to a card, no word of an order's paper changes, and what any order sends is as it was.

1. `missionLines` takes the measure `held_and_fed` and a third argument, the seat's bases; `readEnd` asks `list_bases` for a mission of that measure.
2. `openOnMission` looks at the mission's `look` where it has one.
3. The tick "a directive from above" and its stop.
4. `signedLine` reads a queued `set_intent` with no `intent_kind` as a supply order, so SIGNED reads "Order: Keep Emberholt supplied" with its limits where it now fails.
5. `table/README.md` says what is new: the entry, the measure and its keys `held` and `look`, the second directive, the stop for a directive in every game, and SIGNED mended.

#### The screen check

Five functions in `table/check_screen.py`, above `main()`, each with its statements in its doc comment:

| Function | Holds |
| --- | --- |
| `rung_three_on_the_list(bridge)` | K1 to K8: the entry, the two directives, the scenario's names, where the game opens, the game begun |
| `the_orders_of_rung_three(bridge)` | P1 to P7: what the cards offer, what the capture's paper sends, the supply order refused while the place is the enemy's, and SIGNED mended |
| `a_directive_stops_the_clock(bridge)` | S1 to S8: the tick, the stop, the slip, and the evening the place is his read from the seat |
| `the_verdict_of_a_place_held()` | X1 to X12: `missionLines` in node for the new measure, and rung 1's untouched |
| `rung_three_played_five_ways(bridge)` | Y1 to Y6: cases A, C, D without its refused order, F and G, each to its end |

The expected verdicts of Y1 to Y5 are the table above, which is statements 4, 6, 7, 9 and 10 of `tests/scenario_140_men_then_food.rs` said in the verdict's words. **Case E is not played,** though this file's first sketch of the section asked for it: the page cannot give a hold of a place that is not yet the seat's (finding 3), and the check plays what the player can do. Case E stays proved by its test. Case B is the same verdict as A by one evening and is left to its test.

**Four expectations of the checks that stand today move, on the architect's word, and no other:** in `the_screen`, the list of ids gains `ladder-3-men-then-food` second and the counts of games gain 1 second; L2 of `rung_one_on_the_list` holds of every entry but the first two (K2 restates it); and W9 of `the_verdict_in_words`, which holds that the mission's reading makes no call of the seat but `dayEvents`, holds that of the measure `every_night_fed` and allows the one `list_bases` of `held_and_fed` (X12 restates it). `PAGE_LOAD_CALLS` is unchanged: the verdict's reading is at the end.

#### The pin of offered files, the browser's check and the pack

As rung 1's entry moved them.

- **`crates/sim-cli/tests/pack_from_source.rs`.** `OFFERED` becomes twelve, with `data/scenarios/ladder/140_men_then_food.toml` added last. The comments that say "eleven" say "twelve". Nothing else in the file changes, and its three tests pass.
- **`web/games/140_men_then_food.mjs`:** the plain game: the file, the seat `allied`, `toTheEnd`. Statement 10's words in the head of `web/check.mjs` become "Each of the twelve offered files".
- **`web/games/orders-ladder-men-then-food.mjs`,** and a statement 18 in the head of `web/check.mjs`, copied word for word, with its number in the table of statements by name: "18. Rung 3, the Allied seat: the reads of a page's load, then the order to take base 2 with task force 1, land unit 1 and base 1 as its forces and the risk press, previewed and then signed, leave to launch given, then `run` until twelve days are resolved, then the supply order for base 2 at a floor of 2 days and an interval of 5, with ship 4 and base 1 as its forces, previewed and then signed, then `run` to the end with whatever stops it answered by `run` again, then `events` of each day from 1 to 21 and `list_bases` as the verdict asks them. Every answer and the saved game are the native door's, byte for byte." No expected value is written in the game: the check compares the two builds.
- **The pack.** `node web/offered.mjs` prints twelve files. `sh scripts/web/build.sh` packs them and copies the directive; no line of the script changes.
- **The equality the architect is shown:** `node web/check.mjs` ends "Every check held", with the lines of statement 18, of statement 10 for `140_men_then_food`, and "web/games holds one game of the check for each of the 12 scenario files the list offers, and no other plain one".

#### What must not change

- No crate's `src`, no `Cargo.toml`, nothing under `data/`, nothing under `tests/`, no rule, nothing in `docs/rules/` or the glossary. Scenario 140, the map and the test are as merged. Of `crates/`, the one list in `pack_from_source.rs` and its comments.
- Every other entry of `table/scenarios.json`, rung 1's among them, and every other directive, byte for byte.
- What the page sends for any order, and every word of any order's paper. No end is added to or taken from a card.
- Rung 1's verdict: every line `missionLines` gives for the measure `every_night_fed`.
- `PAGE_LOAD_CALLS`, `theReadsOfAPageLoad`, and every statement of `web/check.mjs` but the count in statement 10 and the new statement 18.
- Every expectation of `check_screen.py` and `check_watch.py` but the four named above.
- No agent's pairing, no dry run, no points, no date. No `japanese` under `sides` or `directives`.

#### What the architect is shown

The pull request's diff, and the output of: `python3 table/check_screen.py` (the lines of the five functions, and "all held"); `node web/check.mjs`; `cargo test -p sim-cli --test pack_from_source`; `node web/offered.mjs`; `git diff --stat` against `main`. And, from the page in a browser, as text or as pictures: the page stopped on the evening after day 12 of case A with the slip in WHY THE CLOCK STOPPED and directive 2 open; SIGNED after the supply order is signed there; and HOW IT ENDED of the five games of Y1 to Y5.

#### The brief for rung 3 on the table (class 2)

For one developer, once rung 3's game is merged. Work in a worktree on a branch from `main`; one pull request, "rung 3 on the table".

- **Read first:** `docs/engineering/roles-and-tests.md`; this section, whole, and rung 1's ("Planned: rung 1 on the table"), which it builds on; `table/README.md`; the five functions under "Rung 3 on the table" in `table/check_screen.py` and the four of rung 1 above them, which are the model for every helper; `docs/decisions/as-built/0240-the-order-paper-reads-as-the-order.md` for the paper as it stands.
- **Make the files:** the entry, second in `table/scenarios.json`, and `table/directives/ladder_3_allied.json`, each as written above, letter for letter.
- **Change the page** in the five ways of "What the page learns", and in no other. `missionLines` stays pure: it draws nothing and asks nothing. The stop for a directive is asked wherever the stop for evening is asked.
- **Fill the five functions,** each asserting its statements exactly, call them from `main()` after rung 1's (`the_verdict_of_a_place_held` with `the_verdict_in_words`, the four that take the bridge after `rung_one_played_three_ways`), and move the four expectations named above and no other.
- **The pin, the two games of the browser's check and statement 18,** as written above.
- **Try it on the page in a browser** before the pull request: case A from the new game screen to HOW IT ENDED, by Carry on, and say in the pull request what was seen at the stop on the evening after day 12.
- **Not to be changed:** everything under "What must not change"; any statement, expected value or word of a directive, a verdict or the entry. A sentence that reads badly on the page goes back to the architect with the picture.
- **If a statement cannot be met,** stop and send the architect the statement, what the build gave and why. Do not change the statement, the words or the game to pass.
- **Before the commit:** `cargo fmt --all -- --check`, `cargo clippy --workspace --all-targets -- -D warnings`, `cargo test --workspace`, `python3 table/check_screen.py`, `sh scripts/web/build.sh` and `node web/check.mjs`. CI runs neither of the table's two scripts: the developer's run of them is what holds them.
- **The architect is shown** what "What the architect is shown" lists.

#### A second question for the designer: the hold

**Should the page offer a hold of a place that is not yet his?** His answer to question 6 let a hold given with the landing stand as a plan the player may find on rung 3, with "nothing hidden on the order form and nothing new built". On the page as it stands that order cannot be given: an enemy base's card offers its capture and its neutralising, and no hold (finding 3). Courses:

- **(a) The page stays as it is.** The hold is found from the evening the place is his, where its card offers "Hold Emberholt" first; with the ship and the source named it feeds every night if it is given that evening. The second directive says in one sentence that a hold with nothing named sends no food. Case E stays proved by its test and is not played on the screen check. Nothing is built for it. This section is written to this course.
- **(b) The card of an enemy base gains "Hold" beside "Capture".** One more button on every enemy base in every game on the list, for an order that waits until the place is taken. The screen check then plays case E, and the second directive's last sentence stays.

**The architect recommends (a).** The hold is still his to find, at the moment the place's own card first names it, and a button that orders the holding of the enemy's base on every card of every game is a change to the whole table made for one rung. The pull request is built the same but for that one button and one game of the check, so it does not wait for the answer.

**Answered on Nov 28, 2026: course (a).** The manager put the question to the designer and brought back his answer, course (a): the page stays as it is. His words were "Go ahead as per Fable's recommendations". An enemy base's card offers no hold, the hold is found from the evening the place is his, case E stays proved by its test and is not played on the screen check, and nothing is built for it. Finding 3 above and the second directive's last sentence stand as written.

#### How to start it

As rung 1: `cargo build --release -p sim-cli`, then `python3 table/serve.py`. The new game screen lists "Rung 3: Men, then food" second: pick it, and BEGIN. The browser's build has it too: `sh scripts/web/build.sh`, then `python3 -m http.server -d target/web/site 8000`.

#### The architect's reading of pull request 790 (Nov 28, 2026)

Rung 3 on the table as built, read at commit d102463f, with main's step D of decision 0234 merged in.

- **What was run.** `python3 table/check_screen.py`: all held, 1431 checks. `sh scripts/web/build.sh` and `node web/check.mjs`: every check held, with the lines of statement 18 (36 calls), of statement 10 for `140_men_then_food` (43 calls) and "one game of the check for each of the 12 scenario files". `node web/offered.mjs` prints twelve files. The entry and the two directives are the ones written above, letter for letter, compared by a script. No doc comment of the five functions was changed by the build.
- **The trial on the page, which the developer had no browser for.** Case A in a browser, from the new game screen. The game opens on Saltmere and Emberholt together with directive 1 open. The capture, with the three named and the risk pressed, signs and reads as finding 1 has it. With WHEN READY pressed, Carry on runs twelve days and rests with the head "ORDERS FOR DAY 13 OF 21 · THE CLOCK IS STOPPED"; WHY THE CLOCK STOPPED holds the one slip, "FROM AREA COMMANDER", "Directive 2: Emberholt is ours", above the day's reports ("Emberholt is taken. Captured: 0 t of supply and 0 t of fuel."); and directive 2 is open over the chart. The fold shows the tick "a directive from above" set. After a reload at that stop the slip is still there and the directive does not open a second time. The supply order from Emberholt's card, 2 and 5 with Merrowdale and Saltmere, reads as finding 4 has it and signs; Carry on then runs to the end with no stop, and HOW IT ENDED is stamped MISSION MET with "Emberholt was taken on day 12 and held to the end of day 21." and "No man ashore there went a night unfed." A second game, the capture with only its risk pressed and no supply order, stops the same way after day 12, runs on to the end and reads "600 men at Emberholt went unfed on the nights of days 16, 17, 18, 19, 20 and 21."
- **The 39 days.** Tried on the page as the Allied commander against the engine: "Capture Lunga only" pressed and leave given, Carry on rests after day 1, 7 August, with the slip "FROM COMMANDER IN CHIEF, U.S. PACIFIC FLEET", "Directive 2: Lunga Point" and the directive open. As planned.
- **Nothing reads the umpire's data.** The verdict asks the seat's `events` and, for `held_and_fed` alone, the seat's `list_bases` once; the stop asks no tool at all.
- **The two things the developer noted** stand: the days read from `days_resolved.last`, as `orders-guadalcanal-staff.mjs` reads them, and `word` before `evening` in the three conditions.
- **Three statements were filled short of their words,** and the fill is mended before the merge; no expected value moves. X5's days 19 to 21 are said "from base:3", as the statement has them. X11 calls `missionLines` with two arguments as well as with a null third, on W1's days and on W2's. P7 reads the first entry of `queued` itself.
- **Found, and not this pull request's: SIGNED names a ship in port as "ship".** With the mend, SIGNED reads "Order: Keep Emberholt supplied · Ships and forces: ship · Supplied from: Saltmere" where the page has not yet learned Merrowdale's name: `limitsLine` names a ship by `nm`, which knows a ship only once a card that lists her has been read. It is older than the ladder and holds of any order whose limits name a ship in port. A mend of its own, class 2.

## SIGNED and THE ORDERS name a ship in port (Nov 28, 2026)

A mend of its own, planned by the architect on Amit's word, for the defect his reading of pull request 790 found. It is recorded here because the ladder is where it shows: on rungs 1 and 3 every supply order names a ship that lies in port. It is older than the ladder and holds of any order in any game whose limits name a ship in port in no force.

### The class

**Class 2.** It changes what the table says, with the rules as they are: no rule, state, event, order or tool, nothing a seat may know, no scenario and no figure. It touches `table/index.html` beyond wording, `table/check_screen.py` and `table/README.md`, and nothing under `crates/`, `data/` or `tests/`. No independent review and no confirmation by Amit; the architect reads the pull request before it is merged.

### The cause, as read in the page and tried through the bridge

- `limitsLine` names a unit through `nm(h)`, which says `M.names[h]` and, where there is none, the kind of the handle: "ship".
- `refresh` builds `M.names` again on every read: from `SHIP_NAMES`, which `learnShips` fills from `get_entity` of each task force, and from the lists of forces, land units, boats, air groups and bases. A ship in port in no force is in none of them.
- The order paper learns such a ship from the base's `ships_in_port` (`limPortShips`) and writes her name into `M.names` only, so the paper's ticks read "Merrowdale, at Saltmere". Signing calls `signedRefresh`, which is `refresh`: the name is dropped, and SIGNED is drawn without it.
- `queued` and `command_state` give a ship by her number alone (decision 0086: every unit in the side's numbers).
- Tried on rung 1 through the bridge on Nov 28, 2026: `list_forces` has no task force before day 1 and after it; `get_entity` of `ship:1` gives her name, "Merrowdale", with `task_force` null; the signed limit is `{intent 1, kind "set_limit", limit "forces", ships [1], source 1, task_forces []}`; after day 1 the order in force has `limits.forces.ships` `[1]`. The page's own `signedLine`, run in node on those answers, reads "Order: Keep Thornwick supplied · Ships and forces: ship · Supplied from: Saltmere", and with her name in `M.names` reads "… Ships and forces: Merrowdale …".
- So it is not SIGNED alone. The order in force reads the same in THE ORDERS, opened from YOUR ORDERS, and in "Set by us" on a plan's paper for as long as the ship lies in port, and a page loaded again never learns her at all.

### What is built

Two functions beside `learnShips`, and one call. The statements are N1 to N8 of `a_ship_in_port_is_named` in `table/check_screen.py`, written before the code.

1. **`shipsNamed(state, queue)`,** pure: the handles of the ships that a limit names in the command state and in what is queued (N1).
2. **`learnNamed(state, queue)`:** asks `get_entity` for each of those that `SHIP_NAMES` does not hold and keeps her name there, for the game, as `learnShips` keeps a force's ships (N2). A read that fails keeps nothing and stops nothing.
3. **`refresh` waits for it** before it builds `M.names` again (N4).

**It reads the seat's own tools and nothing else:** `get_entity` of a ship of the side's own, by the handle the side's own order gave. No answer of the umpire's, no file, and no new call of the bridge.

**Weighed and not chosen.** Keeping in `SHIP_NAMES` what the paper learned: it mends the evening the order is signed and not a page loaded again, nor an order signed by another hand. Asking every base of the side for its `ships_in_port` on each read: more calls on every read in every game, for names most games never say. Changing what `nm` says of a ship it cannot name: that is a change of wording across the table, and the mend is that the name can be read.

### What must not change

- `nm`, `limitsLine`, `limFromBodies`, `limFromState`, `signedLine` and every word any of them says. What the page sends for any order.
- `PAGE_LOAD_CALLS` and `web/check.mjs`: a page with no ship named in a limit asks nothing more than it did.
- Every statement and expected value of `check_screen.py` and `check_watch.py`. The one line `run_in_node` writes after the code may be changed to wait for a promise, as the function's doc comment says, with every standing check giving what it gave.
- Nothing under `crates/`, `data/`, `tests/` or `docs/rules/`.

### What the architect is shown

The pull request's diff; the output of `python3 table/check_screen.py`, with the lines of N1 to N8 and "all held"; `git diff --stat` against `main`; and from the page in a browser, as text or a picture, rung 1 on the first evening: SIGNED after the supply order (2 and 5, Merrowdale, Saltmere) is signed, the same after the page is loaded again, and THE ORDERS on the evening after day 1.

### The brief (class 2)

For one developer. Work in a worktree on the branch `claude/signed-ship-name`, which holds this section and the statements; one pull request, "a ship in port named under SIGNED".

- **Read first:** `docs/engineering/roles-and-tests.md`; this section; `a_ship_in_port_is_named` in `table/check_screen.py`, and `the_orders_of_rung_three` above it, whose P6 is the model for running `signedLine` in node; in `table/index.html`, `learnShips`, `refresh`, `nm` and `limitsLine`.
- **Add the two functions and the one call,** as "What is built" has them, and nothing else in the page.
- **Fill `a_ship_in_port_is_named`,** asserting N1 to N8 exactly, and call it from `main()` after `rung_three_played_five_ways`.
- **`table/README.md`:** one sentence where it speaks of an order's limits under SIGNED, that a ship a limit names is said by her name wherever she lies, read from `get_entity`.
- **Try it on the page in a browser** before the pull request, as "What the architect is shown" lists; where there is no browser, say so in the pull request.
- **Not to be changed:** everything under "What must not change"; any statement, expected value or quoted word.
- **If a statement cannot be met,** stop and send the architect the statement, what the build gave and why. Do not change the statement to pass.
- **Before the commit:** `cargo fmt --all -- --check`, `cargo clippy --workspace --all-targets -- -D warnings`, `cargo test --workspace`, and `python3 table/check_screen.py` with `sim-cli` built for release (CI runs it too, as "The table's screen check").
- **The pull request's description** says: class 2, given by the architect; what he asked to be shown; this section as its record.

### Built, and the architect's reading of pull request 794 (Nov 28, 2026)

Built as planned, read at commit cc43426a: `shipsNamed` and `learnNamed` beside `learnShips`, and `refresh` waiting for `learnNamed` of the command state and the queue before it builds `M.names`. `a_ship_in_port_is_named` is filled to N1 to N8 with no statement changed and is called from `main()` after `rung_three_played_five_ways`; the one line `run_in_node` writes now waits for what `main` gives. `table/README.md` gains one sentence. Nothing else changed.

- **Reported by the developer:** `python3 table/check_screen.py` ends "all held (1454 checks)".
- **Seen on the page, in pictures, on rung 1:** SIGNED after the supply order is signed, and again on a page loaded fresh, reads "Order: Keep Thornwick supplied · Ships and forces: Merrowdale · Supplied from: Saltmere"; THE ORDERS on the evening after day 1 reads "Ships and forces: Merrowdale · Supplied from: Saltmere".
- **Not tried:** rung 3's supply order on the page, and a protected ship.

## Rung 3's second directive, its timing in the page's days (Nov 29, 2026)

The independent review of rung 2's table plan found that its directive's sentence on a run's timing was not literally true, and the architect, mending it there, noted the same words in rung 3's second directive, which was built. The manager asked the designer "Mend rung 3's directive wording next?" and his words were "Yes, mend it". Class 2: the words of one directive, with no rule, scenario or figure. It is one sentence and its check, so the architect made the edit himself and no developer was briefed.

- **As built:** "A run ordered this evening is loaded tomorrow and lands the morning after, when that night's meal is already eaten. Count the rations, and do not leave it late."
- **As mended:** "The orders you give this evening are for the day now beginning. A run ordered now is loaded during that day, sails at the start of the next and lands in its morning, when that night's meal is already eaten: a day begins in the evening, with the night's meal. Count the rations, and do not leave it late."
- **Why.** A day on the table begins at 1800, with the orders for that day, and its first pulse is the night, in which the men eat. By the hand calculation (`tests/scenario_140_men_then_food.rs`, "What every case shares"), a run ordered on day d loads on day d, sails at the start of day d + 1 and halts at Emberholt 13 hours into it, in the morning pulse, after that day's meal in the night pulse. So she is loaded that same night and not "tomorrow"; "the morning after" was near enough and is now said by the page's days. The sum he does is what it was.
- **No day is given away.** The paragraph names no day by its number, as before: the directive is received on whatever evening the place becomes his.
- **The check.** `table/check_screen.py`, statement K3, held nothing of this paragraph. It now holds that directive 2's guidance has three paragraphs, that the second is the mended one letter for letter (`RUNG_THREE_RUN_WORDS`), that it names no day by its number, and that neither directive says "tomorrow". No other expectation moves.
- **No pin moves.** The directive's bytes are in no pin: `web/check.mjs` holds only that each game's directives are in the site, `pack_from_source.rs` reads scenario files, and no game of the browser's check reads a directive.
- The directive shown in rung 3's section above is the one first built, and where that section says the second directive tells him that "a run is loaded the day after it is ordered and lands the morning after that", the directive now says it as above.

## Rung 2: the figures settled, and its game as planned (Nov 28, 2026)

### The designer's account of rung 1

The record's step 4 reads "The designer plays rung 1. His account decides whether 5 and 6 go on as planned", and rung 2's figures waited for it ("Rung 3 before rung 2", above). On Nov 28, 2026 the manager asked him "Did playing rung 1 show anything that should change rung 2?" and his words in reply were "No, go on". That is his account, and the gate is open for rung 2. What is the architect's own is written here: the figures, the scenario file and the hand calculation. Three things found in settling them are his to answer ("Three questions for the designer", below), and the first is in the mission's words. The section was amended on an independent review the same day ("Amended on review", below), and he answered all three that day, each as recommended ("Answered", under the questions): the figures are settled and no longer at risk, and the game may be briefed to a developer. Nothing is merged and nothing goes on the table's list by this section: the manager briefs the developer and opens the pull request.

### The problem, and the choice

The record's "Not yet tried widely": with the right ships, a floor of 1 day and an interval of 5 on both orders leaves the far garrison unfed on the night of day 9, so a right answer of rung 1 fails rung 2 for a reason its verdict does not name. The record gives two ways out: move the figures until the ships alone decide for every pair that passes rung 1, or have the directive say in days what each ship carries to each place.

**The cause.** The fast transport's round trip to the far place takes six days: a day to load, two out, a day to unload and two back, in whole days as the staff reckons them (chapter 8, The doctrine, A new run). A run feeds the place for the floor's days and the interval's less one, so an order whose two numbers sum to 6 has food for five nights after each landing and a ship that comes every six. Run 1 lands on day 3 and feeds the nights of days 4 to 8; run 2 lands on day 9, after that night's meal. Of rung 1's nine right answers only 1 and 5 sums to 6.

**Chosen: the figures are moved, and the one that moves is the game's length, 8 days in place of 14.** Over 8 days the second run is never the one that matters, and the ships alone decide for every pair of the band on each order.

**Why not another figure.** The six days come from the map's 560 nm and the class's 16 kn. The map's bytes are in rung 1's pins and the class is reference data that the 39 days read, so neither moves for a rung. The far garrison's stock, its men and the ship's room change the first landing and not the six days. A second fast ship would close it and make the rung a choice among three ships.

**Why not the directive.** Telling him that the round trip takes six days hands him a second sum to do, on a rung whose one decision is the ships, and a game lost on it reads "400 men at Dunmarrow went unfed on the night of day 9", which the verdict gives no reason for. That is the fault the record names, said aloud and not removed.

**What 8 days costs.** The mission's words change, "to the end of day 8", which is the designer's to confirm (question 1 below). The game is decided by the night of day 4 and runs four days more. Nothing else of the record's rung 2 moves.

### The figures as settled

`data/scenarios/ladder/139_two_mouths.toml`, placeholder data by the architect, on the ladder's map, whose file is untouched. The hand calculation is in `tests/scenario_139_two_mouths.rs` and nowhere else.

| | As the record tried it | As settled | Why |
| --- | --- | --- | --- |
| The game | 14 days | **8 days** | Above |
| The near place, T | 1,000 men, 25 t, five days | The same | "Rung 1's near garrison as it was" |
| The far place, U | 400 men, 2 t a day, 6 t, three days | The same | Three days is the one stock at which the fast ship is in time and the slow one is not: she lands on day 3 and the freighter on day 4 |
| Ship 1 | Placeholder cargo ship, class 3: 3,000 t, 10 kn | The same, tanks full (1,000 t) | |
| Ship 2 | The fast transport of rung 1, class 12: 30 t, 16 kn | The same, tanks full (500 t) | |
| The source, S | "Supply and fuel to spare" | 500 t of supply, no fuel, no men | The largest loads of the band are 30 t and 18 t. The fuel is in the ships, as on rung 3, so no ship fuels in the game. No garrison at S: the mission's "both" are T and U |

**The names** (decision 0241): Saltmere, Thornwick and Merrowdale as in rung 1; the far place is Dunmarrow, its men the Dunmarrow garrison, and the freighter is Halberry. None is in `data/oob`.

**One reading of the record made.** "Rung 1 with two sides to fail on" ends "rung 2 is cut again on the same source when it is planned in detail". It is read as leave to cut rung 2 again on Saltmere, and not as an instruction that Saltmere keep rung 1's 1,000 men and its scarcity: with a source that can run short, too much sent fails again and the ships would not decide alone, which is the opposite of what "Not yet tried widely" asks. If the designer meant the garrison to stay, it can stand at Saltmere with the stock to spare and change nothing below.

### What was tried, and what is proved

Runs of `sim-cli run` on the file as written, on `origin/main` at `c73a84b9`, with both leaves given on day 1. "Proved" is worked by hand in the test's doc comment and checked on the engine; "tried" is a run of the engine and no more. The band is rung 1's nine right answers: 1 and 5, 2 and 5, 3 and 5, 4 and 5, 5 and 4, 6 and 3, 6 and 4, 8 and 1, 8 and 2.

| Ships named | The pairs | Nights unfed | Standing |
| --- | --- | --- | --- |
| Right: Halberry to Thornwick, Merrowdale to Dunmarrow | Each of the nine on each order, 81 games | None | Proved (case F, by a general argument; cases A, B and C in full: 2 and 5, 1 and 5, 8 and 2) |
| Exchanged | The same 81 | Dunmarrow, the night of day 4, and no other; Thornwick none | Proved (case F; case D in full, 2 and 5) |
| Both ships to both orders, Thornwick's order given first | 2 and 5 | Dunmarrow day 4; Thornwick days 6, 7 and 8 | Proved (case E1) |
| The same | 4 and 5 | None | Proved (case E2) |
| Both to both, Dunmarrow's order given first | 4 and 5 | Dunmarrow day 4 | Proved (case E3) |
| Both to both, Thornwick's first | The 81 | None in 54 (Thornwick's floor 4 or more); Dunmarrow day 4 in 9 (its floor 3); Dunmarrow day 4 and Thornwick days 6 to 8 in 18 (its floor 1 or 2) | Tried |
| Both to both, Dunmarrow's first | The 81 | Dunmarrow day 4 in all; Thornwick days 6 to 8 as well in 27 (its floor 1 to 3) | Tried |
| Right ships, both orders given on day 2 | 2 and 5 | Dunmarrow day 4 | Proved (case I) |
| Right ships, Thornwick's order on day 1 and Dunmarrow's on day 2 | 2 and 5 | Dunmarrow day 4 | Tried |
| Exchanged on day 1, the limits set right on day 2 | 2 and 5 | Dunmarrow day 4; Thornwick days 6 to 8 | Tried |
| Merrowdale named to both orders, Halberry to neither | The nine, the same pair on both | Dunmarrow's order first: Thornwick days 6 to 8, in all nine. Thornwick's first: the same at a floor of 1 to 3; at 4 or more Thornwick takes her and Dunmarrow goes unfed from day 4 to day 7 or to the end | Tried |
| Two holds, with the right ships | No number | Dunmarrow day 4 | Proved (case H) |
| No command | | Dunmarrow days 4 to 8; Thornwick days 6 to 8 | Proved (case G) |
| Right ships, over 14 days | The nine, the same pair on both | None, but 1 and 5: Dunmarrow day 9 | Tried: the record's finding, on these figures |
| Right ships, 8 days, wider | Floors 1 to 14 by intervals 1 to 14, the same pair on both | None wherever the two numbers sum to 6 or more; below that Dunmarrow first, then Thornwick | Tried |
| Exchanged, wider | The same | Dunmarrow day 4 in every game, and more nights where the two numbers sum to less than 5 | Tried |
| Leave to launch given on day 2 | The nine, right ships and exchanged | As with leave on day 1 | Tried |
| Leave to launch given on day 3 | The nine | Right ships: Dunmarrow day 4. Exchanged: days 4 and 5 | Tried |
| Leave to launch withheld, right ships; plan 2 approved on day 2 and plan 1 on day 2 or day 4 | 2 and 5 | None; the game is case A's | Tried, by commands in the file and not through the seat's tools |
| The same, plan 2 approved on day 3 | 2 and 5 | Dunmarrow day 4 | Tried, the same way |
| The same, nothing approved | 2 and 5 | Dunmarrow days 4 to 8; Thornwick days 6 to 8. The notice "waits for leave to launch" is first handed in on day 2 | Tried, the same way |
| Each of the nine ways to name one or both ships to each order, either order first | The nine pairs, the same on both | Met in every game where Merrowdale alone is named to Dunmarrow and Halberry is among Thornwick's. Otherwise met only where Dunmarrow's order names both ships and Thornwick's is given first, names Halberry and has a floor of 4 days or more | Tried |

### Seven things found

1. **Both ships named to both orders is not a choice of ships: the outcome turns on which order he gave first.** The staff takes a pool's free ships in number order, for whichever order needs a run first that morning, and serves the orders in number order. Dunmarrow needs a run on day 1 whatever its floor. Thornwick needs one on day 1 only at a floor of 4 days or more. So with Thornwick's order first and its floor at 4 or more, Thornwick takes the freighter, Dunmarrow is left the fast ship, and the mission is met with no decision made; in every other game Dunmarrow takes the freighter and its men go unfed, and at a low floor the staff then sends the fast ship to Dunmarrow as well and Thornwick starves too. **No figure of the scenario closes it.** With the ships numbered the other way the corner turns inside out: it fails only where Thornwick's order is first with a floor of 4 or more, and is met everywhere else, which is worse. For the outcome not to turn on the order of the orders, the two must never both need a run on day 1, and that takes ten days of food at Thornwick, which then needs nothing in 8 days. It is put to the designer (question 2).
2. **The staff says "cannot meet" in a game that is won.** The fast ship comes to Dunmarrow every six days and the order asks for more, so with the right ships the staff hands in the notice from the first morning a second run is wanted and she is not free: day 6 with 2 and 5 (proved, case A), and from day 3 with 8 and 2, at both places (tried). The clock stops on it. The mission is safe each time. The table's section must have the directive say so, as rung 1's does of day 13.
3. **A hold is no answer, by one day.** Two holds with the right ships have the staff form the supply on day 1 and order the runs on day 2, and the fast ship lands on day 4 (case H). It reads as the exchanged ships read, "400 men at Dunmarrow went unfed on the night of day 4". That is the designer's answer to question 6 of the record, a hold counts on rung 3 only; the directive must tell him to order the places kept supplied.
4. **Leave to launch has one evening to spare in the engine, and by reading none on the table.** The first run loads on day 1 and sails on day 2, so leave given on day 1 or on day 2 plays the same game; given on day 3 the far garrison goes unfed with the right ships. With the leave withheld, as a game on the table begins, the staff first hands in "plan 2 waits for leave to launch" on day 2, the morning the run would have sailed. On rung 3 a stop answered that evening acted a day later than proved ("What was tried on the page", 7). If that holds here, his approval at the stop is a command of day 3 and the game is lost with the right ships. So the switch WHEN READY on the first evening is not a convenience on this rung. **A condition of the table's pull request:** the path through the stop is tried through the seat's tools, and the directive is written to what it shows.
5. **Either ship feeds Thornwick.** The fast transport's 30 t cover every load the band asks for there. So the decision is which ship goes far. Of the two ways to name one ship to each order, the wrong one always reads the night of day 4 at Dunmarrow. A ship named to both orders reads otherwise: Merrowdale to both starves Thornwick on the nights of days 6 to 8, or Dunmarrow to the end, by which order was given first (the table above).
6. **Dunmarrow has no day to spare, and no figure gives it one.** The right ships ordered on day 2 fail as the wrong ships do: 400 unfed at Dunmarrow on the night of day 4 (case I). The two ships are one day apart there, the fast one landing on the second day after she is ordered and the slow one on the third. With three days of food the fast ship is in time on day 1 alone and the slow one never. With four the fast ship has a day to spare, and the slow one ordered on day 1 is in time, so there is no decision. With more than that the staff, which times each run to its ship, orders either in time. The choice of ships decides only where there is no slack: it is the rung's idea and not a figure of it. So both orders, the right ships and leave to launch must all be given on the first evening, and any one of them a day late reads the same line as the wrong ships. Rung 1's directive says "take your time"; this one must say the opposite. It is put to the designer (question 3).
7. **A wrong choice cannot be mended in the game.** After the ships exchanged, the limits set right on day 2 leave Halberry at sea for Dunmarrow, committed to day 8; the staff sends Merrowdale there too, still a day late, and Thornwick has no ship: Dunmarrow unfed on the night of day 4 and Thornwick on the nights of days 6 to 8. Nothing stops the clock before the loss in the exchanged game: the staff's reason of day 1 says the run is due on day 4 and no notice is handed in. The directive's "if it goes badly, begin again" is the way out. In that game the staff also hands in, each morning from day 3, a commitment of ship 1 that the engine refuses ("ship:1 is not in the intent's pool"): no outcome turns on it, and it is noted for a mend of its own.

### The mission's words

For the directive's second part, and for the card in brief "Keep both garrisons fed.":

"Keep both garrisons fed. Every man at Thornwick and at Dunmarrow is to be fed every night to the end of day 8. Thornwick holds five days of food and Dunmarrow three. The freighter Halberry carries all that either place can need and is slow; the fast transport Merrowdale is quick and small, and carries fifteen days of Dunmarrow's food or six of Thornwick's. Saltmere has stock to spare and both ships have the fuel they need."

They are the record's with the day, the names and the two loads in days. For the table's section, which is not written here, the directive must carry these, in its own words:

- **The miles and the knots, and the two facts that make them come out right.** Thornwick is 200 miles and Dunmarrow 560; Halberry makes 10 knots and Merrowdale 16. Miles and knots alone mislead: Halberry is 56 hours from Dunmarrow, less than its three days of food. She is late because a run ordered this evening is loaded tomorrow and sails the morning after, and because a night's meal is eaten before anything is landed that day. With those two facts, as rung 3's second directive gives its two, Merrowdale lands on day 3 for the night of day 4 and Halberry on day 4, after it. The landing days themselves are the answer and are left for him to count.
- **Two orders, each to keep a place supplied and not to hold it, each naming one ship, and not the same ship** (findings 1, 3 and 5).
- **All of it this evening, before the clock runs:** both orders and the word that plans launch when ready. Dunmarrow cannot wait a day (findings 4 and 6).
- **The staff will say that it cannot meet the order while the mission is safe** (finding 2), and a game that goes wrong is begun again and not mended (finding 7).

### Three questions for the designer

**1. Is rung 2 a game of 8 days?** Courses:

- **(a) 8 days,** as written. Every right answer of rung 1 is a right answer here with the right ships, and a wrong choice of ships always fails the same way.
- **(b) 14 days, and the directive says that the fast ship's round trip to Dunmarrow takes six days.** One right answer of rung 1, 1 and 5, then fails on the night of day 9 with the right ships. The file changes in one figure; the hand calculation is written again for the longer game.

**The architect recommends (a),** for the reasons under "The problem, and the choice".

**2. What of both ships named to both orders?** By finding 1 it is met or failed by which order he gave first. Courses:

- **(a) The directive says to name one ship to each order, and not the same ship to both, and nothing is built.** A player who names two ships to an order, or one ship to both, gets the staff's choice, and is told so by the staff's reasons; cases E1 to E3 prove what it does with both ships on both orders.
- **(b) On the ladder's rungs the order paper lets a ship be named to one order only.** A change to the table, for these games alone; class 2, planned with the table's section.

**The architect recommends (a).** The game is built the same under either; the answer is needed before rung 2 goes on the table.

**3. Is a rung with no day to spare what he wants?** By finding 6 the right ships win only if both orders and leave to launch are given on the first evening, and a day's delay in any of them reads as the wrong ships read. No figure changes that. Courses:

- **(a) The directive says it plainly, and nothing else changes.** "All of it this evening": the urgency is part of the mission he is given, as a mission from above would have it.
- **(b) As (a), and the scenario file gives leave to launch itself,** one command in the file, so that of the three things only the two orders are left to be late. The file and the hand calculation's words on the leaves change; no number does. It is the course rung 1 declined, where the switch was the lesson.
- **(c) The rung is cut again so that the wrong ship fails by her room and not by her speed:** a near mouth too big for the small ship. A failure by room has days to spare. It is a new plan with new figures, and the far place and the slow ship then decide nothing.

**The architect recommends (a),** and asks that the path through the stop be tried through the seat's tools before the table is built (finding 4): if approving at the stop loses the game, (b) is the mend.

**Answered on Nov 28, 2026, each as the architect recommended.** The manager put the three to the designer with the recommended course first, and he chose it each time.

1. **The length:** "8 days (Recommended)". Course (a): the game is 8 days and the mission reads "to the end of day 8".
2. **Naming ships:** "Directive says it (Recommended)". Course (a): the directive tells him to name one ship to each order and not the same ship to both, and nothing is built.
3. **No day to spare:** "Directive says it (Recommended)". Course (a): the directive says plainly that both orders and the leave are given this evening, and nothing else changes. If the trial through the seat's tools shows that approving at the stop loses the game, the scenario giving leave to launch itself, course (b), is the mend.

So the figures, the file and the hand calculation stand as written, and rung 2's game goes to a developer on the brief below. The trial through the seat's tools stays a condition of the table's pull request (finding 4).

**The trial showed that approving at the stop loses, and the file was given the leave** (the same day; "Rung 2 on the table: the trial of the stop", below). That is the third answer's own term, so course (b) of question 3 is now what is built: one command in the file, and no expected number moved (one pin did, case G's).

### The brief for rung 2's game (class 3)

For one developer, briefed by the manager. The designer's answers are in: the file, the thirteen statements and the ten pins are final. Work in a worktree on a branch from `main` with the architect's commit merged; one pull request.

- **Read first:** `docs/engineering/roles-and-tests.md`; `tests/scenario_139_two_mouths.rs`, whole; `tests/scenario_138_one_ship.rs`, which is the model for every helper, and `tests/scenario_140_men_then_food.rs` for a test with more than two bases; `data/scenarios/ladder/139_two_mouths.toml`; this section.
- **Fill the thirteen tests** of `tests/scenario_139_two_mouths.rs`, each asserting its statement exactly, and remove each `#[ignore]` as it is filled. Load as scenario 138's test does: the file's text with the case's commands added at the mark `# orders`, through `common::from_text_with` and `LoadOptions::default()`, played by `common::played::play`. Read runs, their days, their plans and the ships committed from what the staff handed in (`AddRun`, `CommitShips`), stocks and fuel from the truth after each day, the men fed from `MenFed` by hex, intents formed from `FormIntent`, notices from the hand-ins. The two hexes whose nights are read are T's, (5,0), and U's, (0,14): scenario 138's helper `fed` reads S and T and is not to be copied as it stands.
- **The commands of each case** are in the hand calculation: both leaves on day 1 in every case but G, which is the file as given with no command at all, not even a leave; "keep base 2 supplied" as intent 1 and "keep base 3 supplied" as intent 2, each with its floor and interval and a forces limit of its ships and source base 1; in case E3 the two the other way round; in case H "hold base 2" as intent 1 and "hold base 3" as intent 2 with the same limits; in case I case A's two orders and their limits as commands of day 2, the leaves still on day 1. Scenario 138's test shows a supply order's commands and a hold's.
- **Case F** is 162 games of 8 days: play each and read the nights unfed, in one test.
- **Pin** the last day's hash of each game of statement 12 in `tests/golden/pinned_hashes.txt`, as `scenario_139_a`, `_b`, `_c`, `_d`, `_e1`, `_e2`, `_e3`, `_g`, `_h` and `_i`, the way scenario 138's are pinned.
- **Change the doc comment's "Not built" paragraph** to "Built", in scenario 138's words. Change nothing else in the doc comment.
- **Not to be changed:** any expected number, statement or case; the scenario file; the map; any crate's `src`; any figure; any other test; `docs/rules/` and the glossary (no rule changes). Nothing under `table/` or `web/`, and no entry on the list: that is the table's pull request.
- **If a number does not come out,** stop and send the architect the case, the day, what the engine gave and the events of that day. Do not change the number, the file or the commands to pass.
- **Before the commit:** `cargo fmt --all -- --check`, `cargo clippy --workspace --all-targets -- -D warnings`, `cargo test --workspace`.
- **The architect is shown:** the diff; the output of `cargo test -p scenario-tests -- scenario_139`; the ten pins; and `git diff --stat` against `main`, which names the test file and the pins file and nothing else.

### Not written

Rung 2 on the table (class 2): the entry, the directive, the screen check, the pin of offered files, the browser's check and the pack. It is planned in a section of its own, to the designer's three answers and to the list of what the directive must carry under "The mission's words"; its first step is the trial of the stop through the seat's tools.

**The trial is made, and it changed two things of that list** ("Rung 2 on the table: the trial of the stop", below). The file now gives leave to launch itself, so the directive does not send him to the switch: it says that the staff has leave to launch its plans when they are ready. It still says that both orders are given on the first evening. And of the staff's "cannot meet" it says only that the notice does not by itself mean the mission is lost, since the notice comes in a lost game too.

### Amended on review (Nov 28, 2026)

An independent review ran the engine on the file at commit `d37bb378`. It reproduced every expected value of cases A to H, the 81 and 81 games of case F and the rows marked tried; it disputed no number and found no rule of `CLAUDE.md` broken. Each finding was checked by the architect against the rulebook and by runs of his own.

| | The finding | Ruling | What changed here |
| --- | --- | --- | --- |
| 1 | The right ships given a day late fail exactly as the wrong ships do; rung 1 said "take your time" | Accepted; run again and so. No figure gives Dunmarrow a day to spare and keeps the slow ship late: the two are one day apart. The directive carries it, and whether a rung with no slack is wanted is the designer's | Finding 6; case I and statement 13 of the hand calculation; the table of what was tried; what the directive must carry; question 3 |
| 2 | Miles and knots point to the wrong answer: 56 hours against three days of food | Accepted. The directive gives, with them, the two facts that make the sum come out: a run is loaded the day after it is ordered and sails the morning after, and a night's meal comes before anything is landed. Declined in one part: the landing days are not given outright, since they are the answer | What the directive must carry |
| 3 | Mending the ships on day 2 makes the loss worse, and nothing stops the clock before it | Accepted; run again and so. Nothing is built for it: a lost game is begun again, and the directive says so | Finding 7; the table of what was tried |
| 4 | "A wrong answer always reads the night of day 4 at Dunmarrow" is false where one ship is named to both orders or both to one | Accepted. The sentence was true of the two ways to name one ship to each order and was written of all | Finding 5 restated; the table of what was tried; question 2's course (a) |
| 5 | Leave to launch approved at the stop is untried, and there is no slack | Accepted, and made sharper: tried by commands in the file, approval on day 2 wins and on day 3 loses, and the notice is first handed in on day 2. It is a condition of the table's pull request that the path is tried through the seat's tools | Finding 4; the table of what was tried; question 3 |
| 6 | The staff's reasons say "fuelled by hour 107.7 (0.7 hours at 200 t an hour)" though Saltmere has no fuel and nothing is fuelled | Accepted as a fact and declined as this plan's. The staff reckons a ship's free day from the hours of fuelling at the port's rate (chapter 8, A new run, Its days) and does not read the source's fuel; rung 3's game says the same of the same source. No day and no outcome turns on it here. A wording or a rule of the staff's, for a mend of its own if the manager wants one | Nothing |
| 7 | The brief says every case gives both leaves, and case G gives none; scenario 138's `fed` reads S and T | Accepted | The hand calculation's words on the commands and on case G; the brief |

**No expected value moved.** Case I and statement 13 are new, with a tenth pin. Not changed: the figures, the choice of 8 days, cases A to H and their statements.

### The architect's reading of pull request 801 (Nov 28, 2026)

Rung 2's game as built, read at commit `eb83d61b`: the developer's commit `e8df3f13` on the architect's three, with `main` merged in.

- **What the developer changed.** `tests/scenario_139_two_mouths.rs` and `tests/golden/pinned_hashes.txt`, and nothing else. In the doc comment only the paragraph "Not built" changed, to "Built" in scenario 138's words: no case, statement or expected number moved, compared line by line against commit `3fee1b29`. The scenario file and the map are as written.
- **Each test against its statement.** All thirteen were read against their words and none is filled short. Where a statement says "and no other" of runs, the test holds the whole list of runs or their count; where it says so of nights, it holds the whole list of unfed nights, on one `MenFed` record a night at each of (5,0) and (0,14). Runs are read with their plan, ships, load and four days, and commitments with their ships and days, from what the staff handed in. Statement 1 holds two things more than its words ask, the hex of base 3 and that no task force exists; statement 12 holds every day's hash of each of the ten games played twice. Case G is played on the file as given, with no leave, as the brief says.
- **What was run.** `cargo test -p scenario-tests -- scenario_139`: 13 passed, none ignored, with no golden file rewritten, so the ten pins are the engine's after the merge of `main`. Eight of them (A, B, C, D, E1, E2, E3 and H) are the last-day hashes the architect's own trial runs gave on Nov 28, 2026 before any test was filled; G and I were not noted then and rest on the test. `cargo fmt --all -- --check` and `cargo clippy --workspace --all-targets -- -D warnings` are clean. The merge of `main` touched nothing under `data/scenarios/ladder`, `data/map`, `data/reference`, `crates/sim-core` or `crates/sim-staff`.
- **Not run by the architect:** the whole of `cargo test --workspace` after the merge; CI runs it on the pushed commit. On the architect's first commit two tests that this change does not touch failed and then passed when run alone, `scenario_36_one_convoy::a_game_saved_in_the_middle_replays_and_the_staff_checks` and `scenario_42_interrupts_and_runs::d_a_save_under_another_doctrine_version_still_replays`; both write saves and call `sim-cli`. If CI shows either, it is theirs and not rung 2's.
- **Nothing to mend.** Sound to merge once CI reports success on the pushed commit. Still open, and not this pull request's: rung 2 on the table, whose first step is the trial of the stop through the seat's tools.

## Rung 2 on the table: the trial of the stop, and the plan stopped on it (Nov 28, 2026)

The first step of rung 2's table section, and the condition the architect set (finding 4 of "Seven things found", and the designer's third answer): the path through the clock's stop, tried through the seat's tools as the table plays. **Approving at the stop loses the game with the right ships.** So nothing of the table's section is written: not the entry, the directive, the screen check or the pins. The mend the designer named goes back to the manager first.

### What was tried

By the architect on Nov 28, 2026, on `claude/ladder-rung2-game` at `2dad3a8e`, with `sim-cli` built for release: a local bridge (`table/serve.py`) given a list of its own with rung 2 on it, scenario 139 as it stands, a person Allied against the engine absent. Each game: both supply orders previewed and approved on the first evening in the shape the paper sends (Thornwick's first, base 2, then Dunmarrow's, base 3; a floor of 2 days and an interval of 5; one ship and Saltmere as the source of each), then the clock run, then `events` of each day from 1 to 8 read by the page's own `missionLines` in node, with the measure `every_night_fed` and the places Thornwick and Dunmarrow. A trial is not a hand calculation.

| The ships | Leave to launch | What happened | The verdict |
| --- | --- | --- | --- |
| Right | The switch WHEN READY on the first evening (`set_leave` before day 1) | No stop for leave. The clock stops after day 6 on "cannot meet", plan 2, as case A proves | "Mission met." / "Every man was fed every night to the end of day 8, at Thornwick and at Dunmarrow." |
| Right | Withheld; both waiting plans approved at the clock's stop | Day 1 is fought with nothing fired, both plans preparing. The clock stops after day 2 on "plan 2 waits for the commander's leave". The approvals are taken for day 3. The staff's "cannot meet" comes after day 7 | "Mission not met." / "400 men at Dunmarrow went unfed on the night of day 4." |
| Right | Withheld; the switch pressed at that stop | The same: the leave is taken for day 3 | The same line |
| Right | Withheld; every stop answered by carrying on | Stops after day 2 (plan 2) and after day 4 (plan 1); nothing sails | "1,000 men at Thornwick went unfed on the nights of days 6, 7 and 8." / "400 men at Dunmarrow went unfed on the nights of days 4, 5, 6, 7 and 8." |
| Right | Withheld; the clock stopped by hand after day 1 and both plans approved that evening | The approvals are taken for day 2. Nothing stops the clock that evening of itself | "Mission met." |
| Exchanged | The switch on the first evening | The clock stops after day 7 on "cannot meet", plan 2 | "Mission not met." / "400 men at Dunmarrow went unfed on the night of day 4." |

The game approved at the stop was run both ways: one `run` of 8 days, and a day at a time, as the page's Carry on asks it (`run` of 1 day, again and again). The stop and the verdict are the same.

**The cause** is what finding 4 read ahead. The staff first hands in "waits for leave to launch" on day 2, the morning the far run would have sailed. A stop is answered on the evening after the day it fired, so the answer is a command of day 3, and leave given on day 3 is a day too late for Dunmarrow (the table of what was tried, "Leave to launch given on day 3"). On rung 3 the same day's delay cost nothing, since the mission there had days to spare.

**So on the table as it stands** a player who names the right ships and forgets the switch is stopped after day 2, is asked for his leave, gives it, and reads the line the wrong ships read. The game's own question to him comes when the answer no longer counts. The directive saying "this evening" in plain words does not mend that: the page still asks.

Two things more were seen, for the directive when it is written:

- **The staff says "cannot meet" in a lost game too.** With the ships exchanged it stops the clock after day 7, three days after the night that lost it. The directive may say that this notice does not by itself mean the mission is lost; it may not say that the mission is safe whenever the notice comes.
- **`every_night_fed` serves two places as it stands.** `missionLines` reads the hexes of `places` whatever they are and joins two as "at A and at B". Rung 2 needs no new measure and no change to the verdict.

### The mend, and what it would change

Course (b) of the third question, as the designer's answer has it: **scenario 139 gives leave to launch itself.** Written here as it was tried before it was made: a copy of the file with one command added, and the tests run on it in a worktree and the file put back. "The mend made", below, says what was built and corrects one thing of this list: one pin moves, not ten.

- **The file.** One command before the mark `# orders`: day 1, the Allied side, `set_leave`, leave "launch", given true. Its head comment, "No command is in force: the commander gives the orders", says instead that the one command in force is the leave to launch and why. Class 3: a scenario changes.
- **On the table, tried on the copy.** The game begins with `leaves.launch` true, so YOUR ORDERS reads "Plans launch: when ready" from the first evening. The right ships with nothing else given: no stop for leave, "cannot meet" after day 6, mission met; the same with 1 and 5, 4 and 5 and 8 and 2 on both orders (8 and 2 stops after day 3 at both places and after day 7 at Thornwick). Exchanged: Dunmarrow unfed on the night of day 4. No order at all: case G's nights. He can still take the leave back by the switch; that is his own doing.
- **The hand calculation.** `cargo test -p scenario-tests -- scenario_139` on the copy: eleven of the thirteen pass as they stand, with every night, run, load and day unchanged. Two fail, and both are expected: statement 1, which holds that the file has no command, and statement 12, the pins. The hash of the last day moves in every game, since the commands taken are in what is hashed (case A: `0312aa90ef1cf01b` becomes `ca70600927a1b1ed` with the test's own leave given as well). So: statement 1's words and its assertion change to "one command, the leave to launch"; the words on the commands and on case G change ("no order" in place of "no order and no leave"; its nights stand); all ten pins are made again; no expected number of a night, a run, a load, a day or a stock moves. The architect writes those words; a developer fills them.
- **This record.** In "What was tried, and what is proved", the rows on leave given on day 2 or 3 and on leave withheld stay as what the engine does and no longer describe the table. Finding 4 and question 3 gain the answer.
- **The table's section, when it is written.** The directive drops the paragraph on the switch and says in its place that the staff has leave to launch its plans when they are ready. It still says that both orders are given on the first evening, since the right ships ordered a day late lose as before (case I): the mend takes the leave out of the three things that can be late and leaves the two orders. The screen check holds that the game begins with leave to launch given.
- **Pull request 801** holds the file as it is, with ten pins that the mend makes again. It is not unsound: it is the game with the leave left to him. The mend is either put into 801 before it merges or follows it as a pull request of its own; that is the manager's.

**Weighed, and not the designer's named mend.** The table giving the leave itself when a rung begins (a key on the entry that the bridge and `web/door.js` act on): no scenario and no pin moves, but the browser's door and the bridge must both do it, the game on the table is then not the game the file plays, and rung 1 keeps its switch by an exception. Stopping the clock on the first evening until the leave is given: new on the page, for one rung. Leaving it to the directive: above.

### The mend made (Nov 28, 2026)

**The ruling.** The manager ruled the same day that the mend goes ahead, on the designer's answer of Nov 28, 2026 to question 3. He chose "Directive says it (Recommended)", whose terms were that if the trial through the seat's tools shows that approving at the stop loses the game, the scenario giving leave to launch itself is the mend. The trial above is that trial. It is a pull request of its own, following pull request 801, made by the architect. Class 3: a scenario and a pin change; no rule, no figure and no expected number.

**What changed.**

- **`data/scenarios/ladder/139_two_mouths.toml`.** One command, before the mark `# orders`: day 1, the Allied side, `set_leave`, leave "launch", given true. The head comment says so and why, in place of "No command is in force".
- **`tests/scenario_139_two_mouths.rs`, the words.** The paragraph on the commands: the file gives leave to launch in every case, and every case but G adds leave to prepare and no leave to launch of its own. Case G is "no order": the file as given, its leave to launch and no order. Case I keeps leave to prepare on day 1. Statement 1 reads "one command, the Allied side's leave to launch given on day 1, and no other" where it read "no command".
- **The same file, the code that follows those words.** The helper `leaves()` gives leave to prepare alone. Statement 1's test holds that the file has one `[[command]]` and that it is that leave. Nothing else of the code changed: no case, no other statement and no expected night, run, load, day or stock.
- **`tests/golden/pinned_hashes.txt`: one pin moves, on the architect's word.** Nine games are given the same commands as before, leave to prepare by the case and leave to launch now by the file where the case gave it, and their last-day hashes are what they were. The commands are the same and their order within day 1 is not: the file's leave to launch now comes before the case's leave to prepare. The pins agree, so that order does not reach the hash. Case G alone is given a command it did not have.

| Pin | Before | After |
| --- | --- | --- |
| `scenario_139_a` | `0312aa90ef1cf01b` | the same |
| `scenario_139_b` | `cd6d8ced745763b9` | the same |
| `scenario_139_c` | `e01bde3fac69a8cc` | the same |
| `scenario_139_d` | `c7bdc24f1c29e038` | the same |
| `scenario_139_e1` | `dc92863955945544` | the same |
| `scenario_139_e2` | `a15bdf03d4006e52` | the same |
| `scenario_139_e3` | `40f84c9fa050f898` | the same |
| `scenario_139_g` | `309b564d980897bf` | `6924b04a87474593` |
| `scenario_139_h` | `72aefe3ebe55f0db` | the same |
| `scenario_139_i` | `d3011919cbd2629d` | the same |

The trial's list above said that all ten would be made again. That was read from a copy on which the cases still gave leave to launch themselves, so the leave was given twice; with the cases giving leave to prepare alone, the nine games are the games they were. Case G's new pin is the hash `sim-cli hash` gave for the copy with the one command and nothing else.

**What was run.** `cargo fmt --all -- --check` and `cargo clippy --workspace --all-targets -- -D warnings`: clean. `cargo test -p scenario-tests -- scenario_139 scenario_138 scenario_140`: 35 passed, none failed, none ignored. **The whole suite was not run to a clean end by the architect.** `cargo test --workspace` was started twice and hung both times: a `sim-cli` child started by a save-and-replay test (scenario 36's in the first run, scenario 40's in the second) sat idle for hours in the system's program loader before its own code ran, and the manager stopped the runs. The first ended at 3,137 passed and 2 failed in the scenario tests once the stuck child was killed, the two being `scenario_36_one_convoy::a_game_saved_in_the_middle_replays_and_the_staff_checks` and `scenario_40_one_pool_two_hexes::a_game_saved_in_the_middle_replays_and_the_staff_checks`; run again afterwards as a pair, scenario 40's passed and scenario 36's failed once more, and scenario 36's then passed when run by itself. Neither reads scenario 139. CI's run of the whole suite on the pushed commit is the check of record.

**What else reads scenario 139.** Nothing. Its file is read by its test alone. It is named, and not read, by `tests/all.rs`, which declares the test, by the plan record `docs/decisions/0237-the-first-three-rungs.md` and by this record: it is not on the table's list, not among the offered files of `crates/sim-cli/tests/pack_from_source.rs`, not in `web/games` and in no pack, and it lies in a folder of its own that no loop over `data/scenarios/*.toml` walks. Its pins are read by its test alone.

**What the table's section is now written to.** The game begins with leave to launch given, and YOUR ORDERS reads "Plans launch: when ready". The directive says that the staff has leave to launch its plans when they are ready, and does not send him to the switch. It still says that both orders are given on the first evening: the right ships ordered a day late lose as before (case I). Of "cannot meet" it says only that the notice does not by itself mean the mission is lost. He can still take the leave back by the switch, and that is his own doing. In "What was tried, and what is proved", the rows on leave given on day 2 or 3 and on leave withheld stay as what the engine does with the leave withheld, and no longer describe a game on the table.

### Where it stands

The mend is made on the branch `claude/ladder-rung2-leave` (pull request 814, read independently as sound, with three points of wording that are mended above). Rung 2's table section follows, on the branch `claude/ladder-rung2-on-table`.

## Rung 2 on the table, as planned (Nov 28, 2026)

Written by the architect before any code, as rung 1's and rung 3's sections were: what the pull request "rung 2 on the table" (class 2) makes, in words and in values. It is built from `main` once the mend above (pull request 814) is merged, to the game as mended. Everything of rung 1's and rung 3's sections that is not said again here holds for rung 2 as it stands: the keys of an entry, `"engine": "absent"`, a game with no date, what the bridge and `web/door.js` give the page, `look`, the verdict's paper and its stamp, and that nothing is scored. The statements of its screen check are the doc comments of two functions in `table/check_screen.py`, written with this section; each fails "not built" and neither is called from `main()`. The developer fills them and adds the calls. A statement or an expected value that the build cannot meet goes back to the architect; it is not changed to pass.

**The page does not change.** Rung 2 needs an entry, a directive, the checks, the pin of offered files and the browser's two games, and no line of `table/index.html`, `table/serve.py`, `web/door.js` or `web/worker.js`. It was played on the page as it stands, from the new game screen to HOW IT ENDED, before this was written.

### The leave on the table, tried first

The manager's condition for this section: that scenario 139's own command really leaves a game on the table begun with leave to launch given, in the bridge's build and in the browser's, and that nothing the page does at the start withholds it again.

- **From the code.** Rung 1's section says that a game on the table "begins with leave to prepare given and leave to launch withheld". That is the engine's default for a seat and not something the table does: `table/serve.py`, `web/door.js` and `web/worker.js` do not hold the word `set_leave`, and `table/index.html` sends it in one place only, the click of the switch under YOUR ORDERS. Nothing gives or withholds a leave when a game begins (statement T6 holds it).
- **Through the bridge.** On `claude/ladder-rung2-leave` at `a487ed39`, with `sim-cli` built for release and a list of its own with rung 2 second: the game begun, and before any day is fought `command_state` gives `leaves.launch` true and `leaves.prepare` true, and `queued` is empty. Both orders signed and no leave given: the clock stops once, after day 6, on "cannot meet", plan 2, and the mission is met. `leaves.launch` is still true at the end.
- **The browser's build.** `wasm-bindgen` is not installed on this machine, so the module itself was not built or run. What was run is the native `door` of `crates/sim-web`, the same `Door` the module is and the thing `web/check.mjs` holds the module to, byte for byte: begun on a pack of scenario 139 made by `sim-cli pack`, its `command_state` before any day gives `leaves.launch` true and `leaves.prepare` true. The developer's run of `node web/check.mjs` with statement 19 is what holds the module to it.
- **On the page, in a browser.** YOUR ORDERS reads "Plans launch: when ready", with the button ON MY WORD, on the first evening before anything is signed.

### What was tried on the page

By the architect on Nov 28, 2026, on a local table, through the seat's tools in the shape the paper sends and then on the page itself in a browser. A trial is not a hand calculation; each verdict below is one of the proved cases.

1. **The new game screen** lists the rung second, "An invented sea · 8 days". The game opens with the directive open over the chart and the head "ORDERS FOR DAY 1 OF 8 · THE CLOCK IS STOPPED".
2. **Where it opens.** With `look` at Saltmere, Thornwick and Dunmarrow the three are in view and Dunmarrow sits at the bottom edge, half under the chart's buttons. With the third hex of `look` three rows further south, (0,17), open sea at the map's southern edge, all three stand clear. So `look` names that hex in place of Dunmarrow's: it is for the eye only.
3. **A place's card** offers "Hold Thornwick" first and "Keep it supplied" under "OR ONLY", and says "Days of supply 5 days at 5 t a day" (Dunmarrow's, 3 days). The directive says which order to give and that a hold will not do (case H).
4. **The order's paper.** "Keep Thornwick supplied", "Thornwick holds 5 days of supply.", the two blanks, and under Ships "Halberry, at Saltmere · carries 3,000 t" and "Merrowdale, at Saltmere · carries 30 t". "From" offers Saltmere and the other forward place. With 2 and 5, Halberry and Saltmere the staff's reading is "No run is needed yet. The first, of 25 t, would load on day 3 and be due on day 4." For Dunmarrow, with either ship, it is "Saltmere · form a force of 1 ship" and "The new force · load 14 t of supply" (Halberry) or "load 12 t" (Merrowdale): the face of the reading gives no day of landing, so the paper does not hand him the answer, and the directive's two facts are what he counts with.
5. **Nothing keeps a ship to one order.** Halberry, signed to Thornwick's order, is still offered on Dunmarrow's paper. That is the designer's second answer: the directive says it and nothing is built.
6. **SIGNED** reads "Order: Keep Thornwick supplied · Ships and forces: Halberry · Supplied from: Saltmere".
7. **Carry on,** with Merrowdale signed to Dunmarrow: the clock runs to the evening after day 6 and rests with the slip "FROM STAFF · DAY 6", "Plan 2 cannot meet its order". Carried on, it runs to the end, and HOW IT ENDED is stamped MISSION MET with "Every man was fed every night to the end of day 8, at Thornwick and at Dunmarrow."
8. **Through the bridge, a day at a time as the page asks it, with no leave given:**

| The orders | The stops | The verdict | The case |
| --- | --- | --- | --- |
| Right ships, 2 and 5 | After day 6, "cannot meet", plan 2 | Met | A |
| The same, Dunmarrow's order given first | After day 6, plan 1 (Dunmarrow's is then plan 1) | Met | Tried |
| Right ships, 1 and 5 | After day 6, plan 2 | Met | B |
| Right ships, 8 and 2 | After day 3, plans 1 and 2; after day 7, plan 1 | Met | C |
| Exchanged, 2 and 5 | After day 7, plan 2 | "400 men at Dunmarrow went unfed on the night of day 4." | D |
| Both ships to both, Thornwick's first, 2 and 5 | After day 3, plan 1 | "1,000 men at Thornwick went unfed on the nights of days 6, 7 and 8." / "400 men at Dunmarrow went unfed on the night of day 4." | E1 |
| Right ships, both orders given on the evening after day 1 | None | "400 men at Dunmarrow went unfed on the night of day 4." | I |
| No order | None | "1,000 men at Thornwick went unfed on the nights of days 6, 7 and 8." / "400 men at Dunmarrow went unfed on the nights of days 4, 5, 6, 7 and 8." | G |

### What the player meets

He starts the table, and the new game screen lists "Rung 2: Two mouths, two ships" second, between rung 1 and rung 3. He picks it, reads three lines and the mission, and presses BEGIN. The chart opens on Saltmere, Thornwick and Dunmarrow together, and the directive opens of itself. He touches Thornwick, picks "Keep it supplied", gives the two numbers, names a ship and Saltmere, and signs; he does the same at Dunmarrow with the other ship. He carries on. With the right ships the clock stops once or twice when the staff cannot meet an order, and he carries on. When day 8 is fought, "Read how it ended" says whether the mission was met.

### The entry

Second in `table/scenarios.json`, after rung 1's and before rung 3's. Every other entry is byte for byte what it was. The list then reads rung 1, rung 2, rung 3, and then the battles.

```json
{
 "id": "ladder-2-two-mouths",
 "map": "data/map/placeholder_ladder.toml",
 "name": "Rung 2: Two mouths, two ships",
 "dates": "An invented sea",
 "days": 8,
 "placeholder": true,
 "lines": [
  "Two garrisons to feed now, Commander, and two ships to do it with.",
  "Thornwick is 200 miles away and Dunmarrow 560; one ship is slow and roomy, the other quick and small.",
  "A fictional scenario: every place, ship and name in it is invented."
 ],
 "sides": {
  "allied": "Keep both garrisons fed."
 },
 "islands": [],
 "directives": {
  "allied": "table/directives/ladder_2_allied.json"
 },
 "mission": {
  "measure": "every_night_fed",
  "last_day": 8,
  "places": [
   { "q": 5, "r": 0, "name": "Thornwick" },
   { "q": 0, "r": 14, "name": "Dunmarrow" }
  ],
  "look": [
   { "q": 0, "r": 0 },
   { "q": 5, "r": 0 },
   { "q": 0, "r": 17 }
  ]
 },
 "pairings": [
  {
   "allied": "person",
   "japanese": "engine",
   "engine": "absent",
   "file": "data/scenarios/ladder/139_two_mouths.toml"
  }
 ]
}
```

- **The card is short,** as the designer cut rung 1's. Its third line is the line rungs 1 and 3 now carry, letter for letter. `sides.allied` is rung 1's "Keep both garrisons fed.", the mission in brief, and the directive's mission begins with it.
- **The measure is `every_night_fed`, as it stands.** `missionLines` reads the hexes of `places` whatever they are, and joins two as "at A and at B": "Every man was fed every night to the end of day 8, at Thornwick and at Dunmarrow." No new measure, and no change to the verdict or to `readEnd`. Saltmere is not a place of the mission: it has no men.
- **`places`** are Thornwick and then Dunmarrow, the order the mission's words name them in, and so the order a verdict with both unfed speaks of them.
- **`look`** is rung 3's key, for the eye only: Saltmere, Thornwick, and a hex of open sea three rows south of Dunmarrow, so that all three places stand clear of the chart's buttons (trial 2). `openOnMission` reads it as it stands.
- **The note** at the head of the file is unchanged.

### The directive

`table/directives/ladder_2_allied.json`:

```json
{
 "note": "The directive for the Allied seat of rung 2 of the ladder (decision 0237). A placeholder: the command, the places, the ships and the men are invented, and every name in it is invented (decision 0241). Written for the game in its own words. The mission is the record's, with the day the designer gave it on Nov 28, 2026.",
 "directives": [
  {
   "number": 1,
   "when": "start",
   "from": "Area Commander",
   "to": "Commander, Saltmere",
   "subject": "Two garrisons, two ships",
   "parts": [
    {
     "heading": "1. Situation",
     "text": [
      "Welcome, Commander. This command has two garrisons forward, and two ships that are not alike. Saltmere is yours, with its stock and both ships, and has no garrison of its own. Thornwick, 200 miles away, has 1,000 men, who eat 5 t a day. Dunmarrow, 560 miles away, has 400 men, who eat 2 t a day. The freighter Halberry makes 10 knots and the fast transport Merrowdale 16. There is no enemy within reach."
     ]
    },
    {
     "heading": "2. Mission",
     "text": [
      "Keep both garrisons fed. Every man at Thornwick and at Dunmarrow is to be fed every night to the end of day 8. Thornwick holds five days of food and Dunmarrow three. The freighter Halberry carries all that either place can need and is slow; the fast transport Merrowdale is quick and small, and carries fifteen days of Dunmarrow's food or six of Thornwick's. Saltmere has stock to spare and both ships have the fuel they need."
     ]
    },
    {
     "heading": "3. Guidance",
     "text": [
      "One thing is yours to decide: which ship feeds which place.",
      "Give your staff two orders: keep Thornwick supplied, and keep Dunmarrow supplied. On each, name one ship, and Saltmere as its source, and set its two numbers: the days of food the place is never to fall below, and the days more that each run brings. Be generous with them: on each order the two together should come to six days or more, for a ship takes days to come again. Name one ship to each order, and not the same ship to both: name them otherwise and the choice is the staff's and no longer yours. An order only to hold a place will not do here.",
      "Count before you choose. The orders you give this evening are for day 1: a run ordered now is loaded during day 1 and sails at the start of day 2. A day begins in the evening, and its first act is the night's meal, which is eaten before anything is landed that day.",
      "Give both orders this evening, before the clock runs: Dunmarrow has no day to spare, and the right ship ordered a day late is too late. Your staff has my leave to launch its plans as soon as they are ready, so sign the two orders and carry on.",
      "The staff may stop the clock to say that it cannot meet an order, for a ship cannot always come as often as an order asks. That notice does not by itself mean the mission is lost: carry on.",
      "When day 8 is fought you are told whether the mission was met and, if it was not, which garrison went unfed and on which nights. A choice of ships cannot be mended once they have sailed, so if it goes badly, begin again. Good luck."
     ]
    }
   ]
  }
 ]
}
```

- **The mission** is "The mission's words" of rung 2's section above, letter for letter.
- **The situation** gives the miles and the knots, and the guidance's third paragraph gives the two facts that make the sum come out, in the page's own days: the orders of the first evening are for day 1, a run ordered then is loaded during day 1 and sails at the start of day 2, and a day begins in the evening with the night's meal, eaten before anything is landed that day. The landing days are the answer and are not given: the directive names day 1, day 2 and day 8 and no other.
- **The fourth paragraph** is the designer's third answer as the trial left it. Both orders are given on the first evening, in plain words, since the right ships a day late lose (case I). The staff has leave to launch, since the file gives it; the directive does not send him to the switch and does not name it.
- **The second paragraph** is his second answer: one ship to each order, and not the same ship to both, with the reason in a clause. It also says what the two numbers should come to, six days or more on each order, so that a player who has not won rung 1 is not lost on the numbers with the right ships: by the wider trial of rung 2's section the right ships feed every night wherever the two sum to 6 or more and fail below it. That sentence rests on a trial and not on the hand calculation, which proves the nine pairs of rung 1's band. Its last sentence is finding 3: a place's card offers the hold first, and two holds lose by a day (case H).
- **The fifth paragraph** says of "cannot meet" only that the notice does not by itself mean the mission is lost. It comes in a lost game too (the exchanged ships, after day 7), so the directive does not say the mission is safe.
- **The last paragraph** is finding 7: a wrong choice cannot be mended in the game, and a lost game is begun again.
- **The voice** is the Area Commander's, friendly as rung 1's became at the designer's asking. It does not assume that rung 1 was played: the list lets him open any rung.

### The verdict

Rung 1's, unchanged: the same measure, the same reading of the seat's `events` for days 1 to 8, the same paper and stamp. The cases of the hand calculation in its words:

| Case | The lines |
| --- | --- |
| A, B, C, E2 | "Mission met." / "Every man was fed every night to the end of day 8, at Thornwick and at Dunmarrow." |
| D, E3, H, I | "Mission not met." / "400 men at Dunmarrow went unfed on the night of day 4." |
| E1 | "Mission not met." / "1,000 men at Thornwick went unfed on the nights of days 6, 7 and 8." / "400 men at Dunmarrow went unfed on the night of day 4." |
| G | "Mission not met." / "1,000 men at Thornwick went unfed on the nights of days 6, 7 and 8." / "400 men at Dunmarrow went unfed on the nights of days 4, 5, 6, 7 and 8." |

### The screen check

Two functions in `table/check_screen.py`, above `main()`, each with its statements in its doc comment, and the constants `RUNG_TWO`, `RUNG_TWO_MISSION`, `RUNG_TWO_MISSION_WORDS`, `RUNG_TWO_LEAVE_WORDS`, `RUNG_TWO_MET`, `RUNG_TWO_FAR_UNFED` and the helper `rung_two_order`, which are written:

| Function | Holds |
| --- | --- |
| `rung_two_on_the_list(bridge)` | T1 to T9: the entry, the directive, the scenario's names and its one command, where the game opens, that nothing at the start gives or withholds a leave, the game begun with leave to launch given, and rungs 1 and 3 with theirs withheld |
| `rung_two_played_six_ways(bridge)` | Z1 to Z8: cases A, D, C, E1, G and I, each to its end with no leave sent, the stops, and SIGNED for the two orders |

The expected verdicts of Z1 to Z6 are statements 2 to 4, 7, 6, 8, 11 and 13 of `tests/scenario_139_two_mouths.rs`, said in the verdict's words. Cases B, E2, E3 and H are left to their tests: B and E2 read as A, E3 and H as D. No statement runs `missionLines` on made-up events: rung 1's W1 to W9 hold the measure, and it is not changed.

**Five expectations of the checks that stand today move, on the architect's word, and no other:**

1. In `the_screen`, the list of ids gains `ladder-2-two-mouths` second.
2. In `the_screen`, the counts of games gain 1 second: 1, 1, 1, 4, 7, 7, 7, 7.
3. L2 of `rung_one_on_the_list` holds of every entry but the first three (`entries[3:]`).
4. K1 and K2 of `rung_three_on_the_list`: rung 3's entry is the third (`entries[2]`), the Eastern Solomons' the fourth (`entries[3]`), and "every entry but the first two" is every entry but the first three. T2 restates them.
5. K6 of the same: the screen's list has rung 3 third (`listed[2]`).

The words of those doc comments and of those checks' own messages change with them ("second" to "third", "first two" to "first three", the list of names in `the_screen`'s two messages) and nothing else of them does. `PAGE_LOAD_CALLS` is unchanged. `check_watch.py` reads no list and does not change.

### The pin of offered files, the browser's check and the pack

As rungs 1 and 3 moved them.

- **`crates/sim-cli/tests/pack_from_source.rs`.** `OFFERED` becomes thirteen (its type `[&str; 13]`), with `data/scenarios/ladder/139_two_mouths.toml` added last, so that `OFFERED[4]` is still Midway's. The comments that say "twelve" say "thirteen". Nothing else in the file changes, and its three tests pass.
- **`web/games/139_two_mouths.mjs`:** the plain game: the file, the seat `allied`, `toTheEnd`. Statement 10's words in the head of `web/check.mjs` become "Each of the thirteen offered files".
- **`web/games/orders-ladder-two-mouths.mjs`,** and a statement 19 in the head of `web/check.mjs`, copied word for word, with its number in the table of statements by name: "19. Rung 2, the Allied seat: the reads of a page's load, then the supply order for base 2 at a floor of 2 days and an interval of 5, with ship 1 and base 1 as its forces, previewed and then signed, then the supply order for base 3 at the same floor and interval, with ship 2 and base 1 as its forces, previewed and then signed, no leave given, then `run` to the end with whatever stops it answered by `run` again, then `events` of each day from 1 to 8 as the verdict asks them. Every answer and the saved game are the native door's, byte for byte." Its `run` asks 8 days (`run` {days 8}), as rung 1's asks 14, and its name is added to the map of statements by name in `web/check.mjs` (`'orders-ladder-two-mouths': '19'`): a name missing from that map is reported as statement 10 and nothing fails. No expected value is written in the game: the check compares the two builds. The fourth of the reads of a page's load is `command_state`, so the module's answer on the leave is held to the native door's by this statement.
- **The pack.** `node web/offered.mjs` prints thirteen files, with `139_two_mouths.toml` second, after rung 1's. `sh scripts/web/build.sh` packs them and copies the directive; no line of the script changes.
- **The equality the architect is shown:** `node web/check.mjs` ends "Every check held", with the lines of statement 19, of statement 10 for `139_two_mouths`, and "web/games holds one game of the check for each of the 13 scenario files the list offers, and no other plain one".

### What must not change

- `table/index.html`, `table/serve.py`, `web/door.js`, `web/worker.js`, `web/support.mjs`, `scripts/web/build.sh`: no line.
- No crate's `src`, no `Cargo.toml`, nothing under `data/`, nothing under `tests/`, no rule, nothing in `docs/rules/` or the glossary. Scenario 139, the map and the test are as merged with the mend. Of `crates/`, the one list in `pack_from_source.rs` and its comments.
- Every other entry of `table/scenarios.json`, rungs 1 and 3 among them, and every other directive, byte for byte.
- Every expectation of `check_screen.py` and `check_watch.py` but the five named above, and every statement of `web/check.mjs` but the count in statement 10 and the new statement 19.
- No agent's pairing, no dry run, no points, no date. No `japanese` under `sides` or `directives`.
- `table/README.md` is amended in three places that become untrue, and gains a paragraph. The paragraph "Rung 1 of the ladder", where it says a game begins with leave to launch withheld: that is so unless the scenario's own file gives it, as rung 2's does. The paragraph "Rung 3 of the ladder", which calls rung 3 "the second entry of the list": it is the third. The paragraph "The wide sea", which says the list's checks hold for "every entry after the two rungs" and names `L1`, `L2`, `K1` and `K2`: three rungs, and `T1` and `T2` with them. The new paragraph, "Rung 2 of the ladder", between the other two: the entry, that its measure and `look` are the keys rungs 1 and 3 brought, and that its file gives leave to launch, so its game begins with "Plans launch: when ready".

### What the architect is shown

The pull request's diff, and the output of: `python3 table/check_screen.py` (the lines of the two functions, and "all held"); `node web/check.mjs`; `cargo test -p sim-cli --test pack_from_source`; `node web/offered.mjs`; `git diff --stat` against `main`, which names `table/scenarios.json`, `table/directives/ladder_2_allied.json`, `table/check_screen.py`, `table/README.md`, `crates/sim-cli/tests/pack_from_source.rs`, `web/check.mjs` and the two new games, and nothing else. And, from the page in a browser, as text or as pictures: the first evening with YOUR ORDERS reading "Plans launch: when ready"; SIGNED after both orders are signed; the game as it opens, with the three places in view (T5 holds `openOnMission`'s arithmetic with a stand-in for `placeOf`, as K5 does, and not the view); a place's card, which offers the hold first; the stop on the evening after day 6 of case A, with its slip (the check holds `fired` and not the slip's words); and HOW IT ENDED of the games of Z1 and Z2.

### The brief for rung 2 on the table (class 2)

For one developer, once pull request 814 is merged. Work in a worktree on a branch from `main` with this section merged in; one pull request, "rung 2 on the table".

- **Read first:** `docs/engineering/roles-and-tests.md`; this section, whole, and rung 1's and rung 3's table sections, which it builds on; "Rung 2 on the table: the trial of the stop" above, for why no leave is sent; `table/README.md`; the two functions under "Rung 2 on the table" in `table/check_screen.py`, and `rung_one_on_the_list`, `rung_three_on_the_list`, `rung_one_played_three_ways` and `a_ship_in_port_is_named`, which are the model for every helper.
- **Make the files:** the entry, second in `table/scenarios.json`, in the file's own layout, and `table/directives/ladder_2_allied.json`, each as written above, letter for letter.
- **Change nothing in the page, the bridge or the door.** If something seems to need it, stop and ask.
- **Fill the two functions,** each asserting its statements exactly, call them from `main()` after `rung_one_played_three_ways` and before `rung_three_on_the_list` (`rung_two_on_the_list`, then `rung_two_played_six_ways`), and move the five expectations named above and no other.
- **The pin, the two games of the browser's check and statement 19,** as written above, with the game's name in the map of statements by name. `sh scripts/web/build.sh` needs `wasm-bindgen-cli` at the version `crates/sim-web/Cargo.toml` pins; on the designer's machine it is installed in `~/.cargo/bin`, which is not on the shell's path there, so the build is run as `PATH="$HOME/.cargo/bin:$PATH" sh scripts/web/build.sh`.
- **Amend `table/README.md`** as "What must not change" says.
- **Try it on the page in a browser** before the pull request: case A from the new game screen to HOW IT ENDED, by Carry on, and say in the pull request what was seen. Where there is no browser, say so.
- **Not to be changed:** everything under "What must not change"; any statement, expected value or word of the directive, the verdict or the entry. A sentence that reads badly on the page goes back to the architect with the picture.
- **If a statement cannot be met,** stop and send the architect the statement, what the build gave and why. Do not change the statement, the words or the game to pass.
- **Before the commit:** `cargo fmt --all -- --check`, `cargo clippy --workspace --all-targets -- -D warnings`, `cargo test -p sim-cli --test pack_from_source`, `cargo test -p scenario-tests -- scenario_139`, `python3 table/check_screen.py` with `sim-cli` built for release, `sh scripts/web/build.sh` and `node web/check.mjs`. CI runs the whole suite on the pushed commit and is its check of record.
- **Not renamed here:** the test function `no_command_and_two_holds` in `tests/scenario_139_two_mouths.rs` keeps a name its words outgrew ("no order"), as the independent reading of pull request 814 noted. This pull request touches nothing under `tests/`; the name is left for a clean-up.
- **The architect is shown** what "What the architect is shown" lists.

### Amended on review (Nov 29, 2026)

An independent review read the plan at commit `3329aac3` and found it sound to build. It ran cases A, D, E1, G and I, and Merrowdale named to both orders, through the bridge with no leave sent: each matched its statement, `leaves.launch` was true before day 1 and at the end, and no stop was for leave. Its findings, each ruled by the architect:

| | The finding | Ruling | What changed |
| --- | --- | --- | --- |
| 1 | "A run ordered this evening is loaded tomorrow and sails the morning after" is not literally true: a day begins at 1800, so a run ordered for day 1 loads in day 1's night and sails at the start of day 2, the next evening | Accepted, from the hand calculation: a day is the night pulse, the morning and the afternoon, a run loads on day d and sails at the start of day d + 1, and the ships halt at Dunmarrow 11 and 8 hours into days 3 and 4 (`tests/scenario_139_two_mouths.rs`, "What every case shares" and cases D and I). The days he counts came out right before and the words were wrong. The paragraph now speaks in the page's days | The guidance's third paragraph; T3; the constant `RUNG_TWO_COUNT_WORDS`. Rung 3's second directive has the same words ("loaded tomorrow and lands the morning after") and is built: a mend of its own if the manager wants one |
| 2 | "Set its two numbers as you did on your first command" gives no numbers, and the right ships fail where the two sum to less than 6; the list lets him open rung 2 first; "Welcome back. You have fed one garrison with one ship" assumes rung 1, where he fed two | Accepted. The directive stands by itself: it says the two numbers of each order should come to six days or more, and its opening assumes nothing. No pair is given outright, since 2 and 5 is an answer of rung 1. No part is the designer's to answer; the words are his to read when he plays | The situation's first sentences; the guidance's second paragraph; T3 |
| 3 | T4 reads "any file of `data/oob`", which has a `README.md`; no check reads Markdown | Accepted: the `.csv` and `.toml` files, as K4 reads | T4 |
| 4 | The brief should name the three places of `table/README.md` that become untrue | Accepted | "What must not change", and the brief |
| 5 | The browser's game gives no `days`; a game missing from the map of statements by name reports as statement 10; `[&str; 12]`; the checks' messages move as well as their doc comments; T5 holds arithmetic and not the view | Accepted, all five | The pin and the browser's check; the expectations that move; T5; what the architect is shown |
| 6 | No statement holds the card offering the hold first, or the stop slip's words; in E1 and with Merrowdale named to both the clock stops after day 3 in a game already lost, and the directive says "carry on" | Noted. The card and the slip are shown to the architect as pictures. "Carry on" stands: the directive says the notice does not by itself mean the mission is lost, which is true of a lost game as well, and nothing in the game mends it | What the architect is shown |

### The architect's reading of pull request 818 (Nov 29, 2026)

Rung 2 on the table as built, read at commit `cab0d4ae`: the developer's commit `3422efd9` on the plan, with `main` merged in.

- **The entry and the directive** are the ones written above, letter for letter, compared by a script: the second entry of `table/scenarios.json` and the whole of `table/directives/ladder_2_allied.json` equal the two blocks of this section as data. No other entry changed.
- **Each check against its statement.** T1 to T9 and Z1 to Z8 were read against their words and none is filled short. No doc comment of the two functions was changed by the build. T3 holds the third and fourth paragraphs letter for letter, the days named in the guidance, and that "day 3" and "day 4" are nowhere in the directive; T4 reads the `.csv` and `.toml` files of `data/oob` and the six lines of the file's one command; T7 reads the hex (0,17) from the bridge's own map; T9 begins rung 1 and rung 3 and reads each one's leave. Z1 and Z2 hold the eight runs and the one stop of each, by its day, its standing and its plan; Z6 holds the day fought first and `for_day` 2 on both approvals; Z7's six things are held in every game; Z8 reads `queued` and runs the page's own `signedLine` with the names learned through `learnNamed` from what the seat's `get_entity` answered. No `set_leave` is sent in either function.
- **The expectations that moved** are the five named and no other: every line the build took out of `check_screen.py` is one of them or one of the two stubs. The two functions are called from `main()` after `rung_one_played_three_ways` and before `rung_three_on_the_list`.
- **K2's message, ruled and mended by the architect.** The developer noted that K2's message still said "no other entry has a mission", untrue now of rung 2, and left it, since the brief let only "second", "third" and "first two" move. Right to leave and right to say. It now reads "no entry after the first three has a mission, a placeholder or an absent engine", which is what the check holds. No expectation moves.
- **The rest of the build:** `OFFERED` is `[&str; 13]` with scenario 139 last; the two games of the browser's check, statement 19 word for word, its entry in the map of statements by name, and `run` {days 8}; `table/README.md`'s three paragraphs mended and the new one between them. Nothing outside the brief's list is touched: the page, the bridge, the door, the worker, `data/`, `tests/` and every crate's `src` are as they were.
- **What was run by the architect.** `python3.12 table/check_screen.py`: all held, 1676 checks, with the 124 lines of T and Z and K2's new message. `node web/check.mjs`, on the developer's build of the site: every check held, with statement 19 (21 calls) and statement 10 for `139_two_mouths` (17 calls) the native door's byte for byte, and "one game of the check for each of the 13 scenario files". `node web/offered.mjs` prints thirteen files, rung 2's second. `cargo test -p sim-cli --test integration pack_from_source`: 4 passed. The brief's `--test pack_from_source` names no test target: the file is a module of `integration`, here as in rung 1's and rung 3's briefs. Not run: the whole suite, which CI runs on the pushed commit, and `sh scripts/web/build.sh`, which the developer ran.
- **Case A on the page, in a browser, which the developer had not seen.** From the new game screen, where the rung is second, "An invented sea · 8 days", with its three lines and "Keep both garrisons fed."
  - **The opening.** The directive opens of itself, every paragraph as written. Closed, the chart shows Saltmere and Thornwick across the upper part and Dunmarrow lower right, all three clear of the buttons. YOUR ORDERS reads "Plans launch: when ready", with ON MY WORD.
  - **The card.** Thornwick's card says "Days of supply 5 days at 5 t a day" and offers "Hold Thornwick" first, with "Keep it supplied" and "Cover it from the air" under "OR ONLY".
  - **The papers.** Thornwick's, with 2 and 5, Halberry and Saltmere, reads "No run is needed yet. The first, of 25 t, would load on day 3 and be due on day 4." Dunmarrow's, with Merrowdale, reads "Saltmere · form a force of 1 ship" and "The new force · load 12 t of supply", and Halberry is still offered on it.
  - **SIGNED** reads "Order: Keep Thornwick supplied · Ships and forces: Halberry · Supplied from: Saltmere" and "Order: Keep Dunmarrow supplied · Ships and forces: Merrowdale · Supplied from: Saltmere".
  - **The stop.** Carry on runs to "ORDERS FOR DAY 7 OF 8 · THE CLOCK IS STOPPED", with the slip "FROM STAFF · DAY 6", "Plan 2 cannot meet its order", and the buttons WHY and DO NOT STOP ME FOR THIS. No stop was for leave.
  - **The end.** Carried on, it runs to the end. HOW IT ENDED is stamped MISSION MET, with "Every man was fed every night to the end of day 8, at Thornwick and at Dunmarrow." and "Day 8 of 8 is fought."
- **Noted, and not this pull request's:** the Thornwick paper's reading names a day for a run of the staff's own, "would load on day 3 and be due on day 4", which is Thornwick's own first run and not Dunmarrow's landing; it gives no answer away. The slip names the plan by its number and not by its place; that is the table's wording in every game.
- **Sound to merge** once CI reports success on the pushed commit. Nothing to mend by the developer.

### Nothing for the designer to answer

Nothing new is put to him. His three answers bind this section as written: 8 days; one ship to each order, said by the directive and nothing built; both orders on the first evening said plainly, with the leave given by the file as his third answer's own term had it. Two things are his to read when he plays it, and neither holds the build: the card's two lines and the directive's words, which are the architect's; and where the game opens.

### How to start it

As rung 1: `cargo build --release -p sim-cli`, then `python3 table/serve.py`. The new game screen lists "Rung 2: Two mouths, two ships" second: pick it, and BEGIN.

## The designer's account of the three rungs (Nov 29, 2026)

All three rungs are built, each its game and its place on the table's list: rung 1 (scenario 138, pull requests 771 and 772), rung 3 (scenario 140, pull requests 787 and 790) and rung 2 (scenario 139, pull requests 801, 814 and 818).

On Nov 29, 2026 the designer said, in his words: "Rung 1 works well." and "Rung 2 and 3 are already in. I don't think they need more work."

- **That is his account of rung 1,** the one step 4 of the record's order of pull requests asks for and `docs/open-work.md` listed as waited on. His earlier "No, go on" of Nov 28, 2026 ("The designer's account of rung 1", above) opened the gate for rung 2; this one says what he found in playing it.
- **Rungs 2 and 3 stand as built.** No mend of either is asked for or owed by this record.
- **Decision 0237 is done.** Its six steps are built and nothing of it waits on him.
- **No rung after the third is planned, and he asked for none.** `docs/design/levels.md` stays what it was, a note for discussion: its fourth rung ("The first level": two landings, on decision 0232's screen) and the rows of its ladder are neither planned nor ranked. A fourth rung begins on his word, with a record of its own.
