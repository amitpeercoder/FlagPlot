# 0246: Two seas, six weeks: the Coral Sea and Midway as one game

Status: a plan by the architect, written on Nov 28, 2026 on the designer's answers of that day (`docs/design/one-map-1942.md`, "The designer's answers"). Class 3 (decision 0233): a scenario. Read by an independent review on Nov 28, 2026 and rewritten from its findings ("Amended on review", at the end). The designer answered its four questions the same day ("The designer's answers to this plan"). The designer approved it, with the four changes the review made, on Nov 28, 2026. Nothing is built.

Summary: The first game on the map from Papua to Midway is stage 2 of the design note: one game of 43 days, 1 May to 12 June 1942, on the Allied seat, with the game playing the Japanese on a fixed timetable of dated orders. It is made of what is built and adds no rule of its own. One rule must come first, in a record of its own: the staff steams a long passage at cruising speed, without which no force can cross this map. Each Japanese force comes onto the map a short passage from where it fought, on a day worked from its track. Three directives reach the player on their days, true to the enemy's orders and incomplete, and the table gives a verdict on each.

Standing: A plan by the architect, Nov 28, 2026; rewritten on an independent review and answered by the designer the same day; approved by the designer with the review's four changes, Nov 28, 2026; nothing built

## Why

The designer asked for one game of 1942 on one map, with history kept as inputs: when forces arrive, and what each side is told to do and by when. Decision 0242 built the map and decision 0244 made a game on it as quick as on the present one. The two battles this game joins are each built as a scenario for play of five days on its own map (decisions 0188 and 0198). Joined, they ask the question neither asks alone: where do four carriers go, across four thousand miles, when the enemy will come twice and only the first place is known on day 1.

## What binds the plan

The designer's answers to the design note: a reinforcement joins at once at its rear base on its historical date; a directive's date holds; intelligence from above is right but incomplete; the Allied seat first; the first morning is 1 May 1942.

The designer's answers to this plan, Nov 28, 2026:

1. **The calendar is the Coral Sea's.** Midway's own date is given beside it in a directive.
2. **The enemy's timetable is fixed.** His two operations come on their days whatever happens to the first.
3. **Being told when the enemy comes, and judged on whether each place is held on its day, is enough of "directives with timelines" for this game.** A deadline the commander must meet comes with the first game where the player attacks.
4. **One continuous game.** The quiet weeks are played by letting the days carry on.

## Before this game: the staff steams a long passage at cruise

1. **No force can cross this map under a staff today.** The staff steams at cruising speed only where cruise arrives within the night's 12 hours, and at full speed otherwise (`docs/rules/08-the-staff/carrier.md`, item 11). Fuel burns as the square of speed over cruise, and a force goes no further than its shortest-legged ship. Worked from the derived classes: the destroyers that screen the Japanese carriers have about 710 miles at the force's full speed, and the Sims class with the American carriers about 1,070. Pearl Harbor to Midway is 1,133. A route is refused for fuel only once the force is already dry, so a force sets out and stops in mid-ocean. On the two battles' own maps no passage was long enough to show it.
2. **This is mended by a rule of the staff, in a record of its own, before stage B:** on a passage that cannot be made within the night, the staff steams at cruise unless what it is doing asks for speed, and says so. That record has its own plan, review and the designer's word. It is the one piece of this game that is a rule.
3. **Until it is built** a player can route a long passage himself by a direct order at cruise, which is built. The game is not offered for play before the rule is.

## The game

### What it is

4. **One scenario for play, of 43 days,** from 1800 on 30 April to the evening of 12 June 1942, on `data/map/papua_to_midway.csv`. A person sits on the Allied seat. The Japanese side is the staff, on orders dated in the scenario's file. It is laid out as decision 0187 has a scenario for play: a base file, four pairing files, its own levels and history, and its own folder, `data/scenarios/two-seas/`, which keeps it out of the loops that walk `data/scenarios/*.toml` (decision 0072).
5. **It ends on 12 June,** two days later than the design note's "about 10 June". A staff begins no attack ashore with fewer than three days left (`take.md`). A landing at Midway on 7 June with the game ending on the 10th would be left with men ashore who do nothing. Five days after the landing lets it be decided.
6. **The calendar is the Coral Sea's and the zone is its zone, 11 hours east of Greenwich,** fixed here. Darkness then falls rightly at Midway, 23 hours away. Every date taken from a record kept at Pearl Harbor or Midway is a day later on this calendar: the carrier battle of 4 June is 5 June; Task Force 16's sailing on 28 May is 29 May; the aircraft that reached Midway on 26 May reach it on 27 May. Japanese dates are already this calendar's. The plan's dates below are the game's, and stage A converts each row and shows the working.

### The forces

7. **The ships and aircraft are those the two battles already derive,** each ship once. Fourteen ships are in both lists, each with two class ids: Yorktown, Astoria, Portland, New Orleans, Minneapolis, Phelps, Monaghan, Aylwin, Anderson, Hammann, Russell and Morris, and the Japanese cruisers Myoko and Haguro. A new derivation list for this game, of 1 May 1942, derives each ship for that date under class ids of its own, as Midway's list did. Where a ship changed between May and June the architect rules in stage A which state stands for the whole game and writes the reason. Enterprise's and Hornet's air groups are on figures of 3 June; the record says so.
8. **Added, because the game cannot do without them:**
   - **The Tulagi force** and its men. Its minelayer has no class on file; her class is derived in stage A or she stands as a placeholder, marked, as decision 0188 did the transports.
   - **Enterprise and Hornet from 1 May.**
   - **The aircraft and men sent to Midway in late May,** as arrivals at Midway on their days (rule 12).
9. **Left out, and what each absence does, is under "What it leaves out".** Saratoga is cut: by the game's calendar she reaches Pearl Harbor on 7 June, too late to matter, and she has no derivation.
10. **Men ashore are placeholders where the two battles have them so,** and are marked.

### Where things start, and what arrives

11. **An Allied force is on the map on the first morning where a fact row puts it on 1 May:** the carriers at their rendezvous south of San Cristobal, the cruisers' formations, the submarines out of Brisbane. Enterprise and Hornet start at sea out of Pearl Harbor. Where no row gives a position, the start is a placeholder, marked, at the force's base. Every Allied force has a home port (Pearl Harbor or Noumea), which is what the staff weighs fuel against.
12. **An Allied reinforcement arrives at its rear base on its day** (decision 0195), by the designer's first answer: at Pearl Harbor, or at Midway for what was sent there. The wide map gives every hex a port of size 0, lighters only, so what reached Midway in late May comes as an arrival and is not the player's to carry.
13. **A Japanese force comes onto the map a short passage from where it fought, on a day worked from its track.** The long passages from Japan, Saipan and Guam are not played: the staff could not be trusted with them even at cruise, the transports' speed rests on two positions (decision 0198, rule 65), and nothing the player can do reaches a force a thousand miles west of Wake. Stage A works each hex and day from the rows: the day the force sailed, its speed, and the day it was where the rows put it. The forces of the first operation that the rows put at Truk and Rabaul on 1 May start there. Every Japanese force has a home port (Truk or Rabaul).
14. **The ships of the first operation that went home go to the yard at Truk and do not come back.** Truk is given a yard whose passage is longer than the days left. The scenario's file routes each such force to Truk on its day and sends it to the yard once there, by scripted orders, which is built (`data/scenarios/20a_ship_repair.toml`). A force due back after the last day "never returns" (the rulebook's chapter 4). Shokaku's damage is then counted as days out of action for the Allied side, which is right, and an undamaged ship counts for nothing, which is right. The cost: Truk mends no light damage in this game, and the record says so. Myoko and Haguro went home and came out again for Midway in a covering force that never fought; here they go to the yard with the rest and the force at Midway is two heavy cruisers fewer. No row dates the carriers' passage home; the days are worked from the escorts' rows and marked as worked.
15. **Damage on the Allied side is mended by the yard at Pearl Harbor as built** (decision 0069). The yard's figures are placeholders: two days for each point of flotation lost, five for a system degraded, thirty for a system out. One system out keeps a carrier away for the game. Stage A works what the hits Yorktown took in the Coral Sea give on those figures and the architect rules whether the figures stand for this game. A carrier at the yard takes her air group with her and it gets no replacements while she is away; the record says so, because a player will meet it.

### The bases

16. **Bases:** for the Allies, Pearl Harbor, Midway, Port Moresby, Noumea, Efate and Townsville; for Japan, Rabaul, Truk, Lae, Wake and Kwajalein. Tulagi begins with no base and the Japanese take it. Lae and Townsville fall in land hexes and take the nearest coast hex, named with its reason (decision 0242, rule 9). Kwajalein falls in a deep-sea hex and takes a land mark from its row of position.
17. **A supply line** (decision 0196) is given only to Pearl Harbor, Noumea and Truk, as rear bases, each with the reason it could not be cut written in the record. Stock elsewhere is a fact row or a marked placeholder.
18. **Aircraft ashore.** Neither battle's list derives an Allied type that flew from Port Moresby or Townsville, or the Japanese flying boat that made Tulagi worth taking. Stage A derives them where fact rows allow and sends research for the rest. Where a type cannot be derived in time its groups are left out and named; none is given an invented rating.

### What the enemy does

19. **The Japanese side follows a timetable written in the scenario's file as dated commands,** which the staff carries out. The dates are those the research keyed from the Japanese orders:

| Day | Date | Command |
| --- | --- | --- |
| 1 | 1 May | Take Tulagi by 3 May, with the Tulagi force and its men. |
| 1 | 1 May | Take Port Moresby by 10 May, with the invasion force, its men, and the carriers of the Striking Force and the Main Force named in the take. Sailing from Rabaul on 4 May. |
| 1 | 1 May | Deny the northern Coral Sea with Rabaul's air groups, with a limit that bars it from taking ships. Withdrawn on day 14. |
| 11 to 15 | 11 to 15 May | The ships of the first operation that went home are routed to Truk and sent to the yard (rule 14). |
| the entry day | late May | Take Midway by 7 June, stated on the day its forces enter, with the four carriers, the invasion force and the landing force all named in the take, as decision 0198's rule 38 has it: a carrier force raids a place only under a take that names it. |

20. **The carriers and the landing at Midway are timed by their days of entry,** not by an order. Under one take the staff releases the carriers and the lift together. The architect's hand calculation in stage B gives, from each force's hex and day of entry and its speed, the day the carriers are in reach of Midway (5 June) and the day the lift lands (7 June).
21. **What each Japanese force does when its order ends is written in the file.** A carrier force with no order is not idle: its groups fly their missions, and a deny that binds no ship takes any free carrier force (decision 0202). So every force is under an order or at the yard on every day, and stage B's reading checks it.
22. **The timetable does not bend,** by the designer's answer. What the staff does inside an order is the staff's as built: it readies, loads, sails, turns a convoy back from a threat (decision 0191), waits for twice the garrison before attacking ashore, and may hand an order back as beyond its means. So the enemy's orders are fixed and what comes of them is not.

### What the player is told, and when

23. **Three directives, each coming on its day,** and the clock stops for each:
   - **Directive 1, on 1 May:** the enemy will move on Port Moresby by sea within about ten days, with carriers in support, and will seize a seaplane base in the southern Solomons first. Hold Port Moresby. Your carriers are yours to place.
   - **Directive 2, on 15 May:** the enemy's next blow falls in the Central Pacific in the first week of June, with Midway as its object and four or more carriers from the north-west. Hold Midway. What you bring north, and when you start, is yours to decide. It has two versions, chosen by whether Port Moresby is still the seat's, so that the second directive is not the same whatever happened to the first.
   - **Directive 3, on 29 May:** his forces have sailed. The carrier attack is expected on about 5 June (4 June at Midway) and the landing two days after.
24. **A directive is true of the enemy's orders when it is written, and leaves things out** (the designer's answer: "it says what was true when it was written; the enemy's plan may move after"). It is written from the timetable in the file. It never gives his strength in ships, his exact day, or his route. What the staff then does may differ: a convoy may turn back, a force may be late. Stage B's one game checks each sentence of each directive against what happened, and a sentence the game makes false more often than not is rewritten.
25. **The directives know more than Pearl Harbor knew on their days.** The estimates the research keyed for 12 and 17 May named a date of 21 May, two to four carriers, and Oahu or the West Coast as possible objects. The directives give Midway and the first week of June, which the code-breakers had by the last days of May. This is the designer's "right but incomplete", chosen over a game that reproduces the confusion of mid-May, and the record says which rows each directive's day and each sentence rest on.
26. **A directive coming on a day is new to the table.** Today one comes at the start or when a base becomes the seat's. The page gains a third condition, a day. It is the table's alone; the engine holds no directive.

### How it is judged

27. **The result is the engine's objectives, counted once at the end,** from kinds that exist: Port Moresby held, Midway held, ships sunk and out of action, aircraft destroyed, men landed. Stage B sets the points and levels with the reason for each written before any run (decision 0187), and settles there: the horizon for out of action over 43 days; that the stakes of the two operations are comparable, so that neither sea is worth abandoning; and that men landed is worth little beside a base held, since on decision 0188's figures the landings alone would be some fifty points each.
28. **Beside the result the table gives a verdict on each directive, in words:** Port Moresby was the seat's at the end of 10 May or was not; Midway was the seat's at the end of 12 June or was not. A day in mid-game is read from the seat's own events of a base changing sides, which is new to the page; the ladder's measure reads only the end.
29. **The verdict and the result can differ, and the game says which is which.** Port Moresby may be held on 10 May and fall on the 25th to men who stayed ashore. The verdict says the directive was met; the result counts who holds the place at the end. Both are shown, the verdict first.
30. **For a defender the dates are the enemy's.** A deadline of the commander's own, held and judged by the engine, and dates that move earlier for a quick commander, come with the first game where the player attacks, by the designer's answer.

### The pairing files

31. **The file in which both sides are given orders needs Allied orders for 43 days,** for the band and the games between agents (decision 0187, rule 6). The architect writes them in stage B: the carriers deny the Coral Sea until the first operation is over, go to Pearl Harbor, and operate north-east of Midway from a day in the first days of June. The day they turn north is the one the directives would give a commander who believed them.

## Rule card

This plan adds no rule. It reads and writes what the rules it uses read and write. The rule it waits for, the staff's cruise on a long passage, has its card in its own record.

## The stages

Each stage is one branch and one pull request unless it says otherwise, and each ends with the architect's reading.

**Before the stages:** the record for the staff's cruise on a long passage, planned, reviewed, put to the designer and built. And one measure: Midway's band of decision 0198 run again on today's engine, because strikes now spread over ships and fire spreads among aircraft (decisions 0211 and 0212), and the band of 867 to 132 was read before them.

**Stage A: the data.** No scenario is run.
- The derivation list of 1 May, the ruling on each of the fourteen ships both battles hold, the Tulagi force's classes, and the land-based types of rule 18.
- A table of every force: where it is on 1 May, or the hex and day it enters with the working, and for the ships of rule 14 the day they go; each with its fact rows or the word placeholder; every date converted to the game's calendar.
- The bases: hexes, the three that need the map's help, stock, home ports, yards, supply lines with their reasons.
- What the hits of the Coral Sea give at the yard on today's figures (rule 15).
- Research for the outside model, sent while stage A is read: the Japanese positions on 1 May beyond the Truk sorties; Allied aircraft ashore at Port Moresby and Townsville and Japanese flying boats; Midway's garrison and aircraft on 1 May; the carriers' passage home in May.

**Stage B: the scenario.**
- The table's two changes, the day condition and the verdict on a day, as their own pull request of class 2, as decision 0237's were.
- The base file and its pairings, the enemy's timetable, the Allied orders of rule 31, the objectives with their reasons, the directives.
- The architect's hand calculation before any code: for each entering force, the day it reaches its station from its hex of entry; for each landing, the last day it can sail and still land by its date; how the carriers and the lift at Midway fall on 5 and 7 June; the miles and fuel of the carriers' passage from the Coral Sea to Pearl Harbor and on to Midway at cruise.
- One game read through before any run of many: every force under an order every day, no force dry at sea, each landing's course, and each directive's sentences against what happened. This reading is the scenario of record the design note asks for before a scenario for play; decision 0188 did the same.

**Stage C: is it a contest.**
- One game between agents first, to measure what a game of 43 days costs.
- The band over a thousand seeds and four games between agents (decision 0187).
- The entry in the table's list, and the designer plays it.

## What it leaves out, and what that does

- **The Aleutians and the Main Body.** Two light carriers and the battle line that history sent elsewhere are not there to be found or feared.
- **The submarine cordons and the flying-boat scouting of Pearl Harbor.** The enemy does not learn that the American carriers have left.
- **The Japanese passages across the western half of the map** (rule 13). A force cannot be found before it is near.
- **Weather.** The front that hid the Japanese carriers is not there.
- **The carrier caught rearming.** Not modelled, as decision 0198 found.
- **How searches are aimed.** A carrier force's search is aimed at the enemy's bases, and under a take at the place. On this map the Japanese bases lie south-west of Midway and their carriers come from the north-west. Stage B's reading will show what that does; mending it is not this record's.
- **Hunger at Port Moresby.** Men ashore for a month meet the rules of supply, new to this battle.
- **Fuel planned by the staff, and oilers at Midway.** With cruise on a long passage and a home port for every force the staff weighs fuel as built. It does not plan a fuelling at sea across an ocean.
- **A release of reinforcements, a request for more time, a plan that bends, a deadline of the commander's own:** by the designer's answers.

## What it costs

The cruise rule is a record and a build of its own. Stage A is research, derivations and rulings. Stage B is the largest: a file of some hundred and fifty ships, two sets of orders for 43 days, and the table's two changes. Stage C is runs and reading.

## Amended on review

An independent review on Nov 28, 2026 found the plan's facts mostly right and its main assumption wrong: that the staff as built could carry a fixed timetable across this map. The plan was rewritten. **Four changes are of substance and are put to the designer:**

1. **A rule of the staff comes first** (rules 1 to 3): at full speed no force crosses this map, the player's own included. The first draft left this to stage A to discover.
2. **The Japanese forces come onto the map near where they fought** (rule 13). The first draft had them enter at the map's edge and cross it.
3. **The game ends on 12 June, not 10 June** (rule 5), so that a landing on 7 June can be decided.
4. **No new rule for a force that leaves the map** (rule 14). The first draft planned one; the yard at Truk does it, and scores Shokaku's damage rightly where the drafted rule would have thrown that credit away.

Also taken:

- The Midway command is one take naming the carriers (rule 19); an order of their own would never have struck Midway (decision 0198, rule 38).
- The deny is barred from taking ships and is withdrawn, and every force is under an order every day (rules 19 and 21): a free carrier force is otherwise taken by the deny and sent to the Coral Sea.
- Fourteen ships are in both lists, not "Yorktown and her escorts", and Myoko and Haguro were in both operations (rules 7 and 14).
- The zone is fixed and the dates of Pearl Harbor's records converted (rule 6).
- "True of the game being played" became "true of the enemy's orders when written" (rule 24), and the directives are said plainly to know more than the record did on their days (rule 25).
- The second directive has two versions (rule 23). The verdict on a day is read from events, and the plan says what happens when verdict and result differ (rules 28 and 29).
- Saratoga is cut; reinforcements enter at their rear base and not the map's edge; home ports are named; the yard's figures and what happens to a carrier's group there are said (rules 9, 11, 12 and 15).
- Land-based types and the Tulagi force's classes are derivations stage A owes (rules 8 and 18).
- The scoring's three questions and the Allied orders for the pairing file are named for stage B (rules 27 and 31).
- The table's changes are split into their own pull request; one agent game is measured first; Midway's band is run again before stage C; what the plan said of strikes falling on one ship was out of date and is struck.

Not taken: the review proposed giving the Allied commander a date of his own that the table could judge, such as carriers within reach of a point north-east of Midway by 3 June. It tells the player the answer to the game's question. The designer's answer 3 stands.

## Confirmed

The designer approved the plan on Nov 28, 2026 with the four changes at the head of "Amended on review". The first of them, the staff's cruise on a long passage, is a rule and has a record of its own for him to approve before stage B.
