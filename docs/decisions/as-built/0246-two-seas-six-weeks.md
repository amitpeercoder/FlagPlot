# 0246 as built: two seas, six weeks

What was built for decision 0246 and the rulings made on it, stage by stage (decision 0233). The plan is in the record; this file does not restate it.

## Stage A: the architect's rulings on the data (Nov 30, 2026)

Made by the architect on the facts of `docs/research/two-seas-stage-a.md` and of the two-seas pass of outside research (`docs/research/oob/outside-research-nov-28.md`, "The two-seas pass"), brought together on Nov 30, 2026. Data is the architect's to settle; each ruling has its reason. Row ids: SF ship facts, PF place facts, AU air unit facts, LU land unit facts, EE engagement events, EP engagement positions, PP place positions. Hexes are the wide map's (`data/map/papua_to_midway.csv`). Dates are the game's, zone 11 hours east of Greenwich, as the plan's rule 6 fixes: a Tokyo hour plus 2; a zone -10 hour plus 1; a Midway (+12) hour plus 23; a Pearl Harbor hour plus 21 and a half.

Nothing here invents a figure. A start that no row gives is a placeholder at the force's base, marked, as the plan's rule 11 has it. A ship or an aircraft type that cannot be derived is left out and named, as its rule 18 has it.

### Where the plan is amended by what the rows say

1. **One bomb hit does not keep a carrier away for the game** (the plan's rule 15 said one system out does; that takes two hits on one system). On the yard's figures one hit costs 0, 5, 11 or 16 days. Yorktown's record is a day and a half in Dry Dock No. 1 and a sortie on the morning of 30 May by Pearl Harbor's clock (SF 18178 to 18181), with an estimate of 90 days for a full repair in the same source. The yard's placeholder figures stand for this game: the record lies inside their range and nothing on file supports others. Pearl Harbor's yard is at the port, so its passage is 0 days. In May and June 1942 only Dry Dock No. 1 was complete (PF 18125 to 18129); the game does not limit how many ships the yard holds, and that is named.
2. **Myoko and Haguro did not go home on 11 May.** They covered the Ocean and Nauru force from 13 to 16 May, were at Truk on 17 May and at Kure on 22 May (SF 12851, 12852, 3403, 3404, 18176, 18177), and sailed again with the Second Fleet on 29 May. The game cannot take a ship off the map and bring her back. The plan's rule 14 stands as written: they go to the yard at Truk with the rest and the force at Midway is two heavy cruisers fewer. Their day is moved to 17 May, the day the row has Myoko at Truk.
3. **Shokaku went to Kure, not to Truk** (SF 18169: Kure on the evening of 17 May; EE 2517 has her leave "for Truk" at 1300 on 8 May). Kure is off the map. She is routed to Truk and to its yard, as rule 14 has it, from the day after she is damaged or from 11 May, whichever comes first. Zuikaku has no row of arrival anywhere; she goes with the Striking Force on 11 May, the day it left the Coral Sea (SF 3401), and that day is marked as worked from the escorts' rows.
4. **Saipan and Guam are on the map** ((-30,-20) and (-33,-18)), which the plan did not know. The plan's rule 13 still stands: the Midway forces enter a short passage from where they fought. A passage of 2,147 miles by transports whose speed rests on two positions is not played in the first game.
5. **No row puts Enterprise and Hornet at sea on 1 May.** Task Force 16 "sailed for the South Pacific" on 30 April by Pearl Harbor's date, with no hour (EE 18203), which is 30 April or 1 May on the game's calendar. It starts in port at Pearl Harbor at 1800 on 30 April, which the row allows, and is the player's from the first morning.

### The ships

6. **A new derivation list, `data/derivation/two_seas.toml`, of 1 May 1942,** holds every ship of the Coral Sea's and Midway's lists and their oilers' lists once, under class ids of its own in the next free block. The fourteen ships in both lists take one state for the whole game. The two lists already give every one of them the same figures, but for the Myoko class's surface weapons, which the Coral Sea's list did not model (decision 0188, ruling 5) and Midway's did.
7. **Surface weapons are modelled wherever the rows allow,** as Midway's list has them, and a class whose rows do not allow it stands with none and is named in the list's header. Reason: over six weeks and four thousand miles a force will meet another by night, and a cruiser with no guns is a worse error than a rate of fire that is a placeholder.
8. **The TBD-1 takes Midway's reading, 175 miles** (aircraft type fact 12210, Bates, of 4 June) and not the Coral Sea's 180 (row 648). One type has one figure in one game; the reading dated to the battle the game is likeliest to turn on is taken, and the difference is five miles.
9. **Left out, with what each absence does:**
   - Salt Lake City and Monssen, with Task Force 16 on 16 May (SF 18150 to 18161), are derived only for later months. Task Force 16 is a heavy cruiser and a destroyer short.
   - Cimarron and Platte, its oilers from 18 May, are derived only for August. Task Force 16 fuels in port.
   - Tippecanoe has no class. The Allied fuelling group is Neosho, Sims and Worden.
   - The Support Force of the first operation: the two seaplane tenders have no class and their floatplanes no figures; Tatsuta has no derivation. The whole force is left out, and Tenryu with it. The seaplane base it made at Deboyne is not in the game.
   - The submarines I-22 and I-24, whose class is not derived.
   - Saratoga, as the plan has it.
10. **The Tulagi force.** Okinoshima is a placeholder ship, marked, as decision 0188 made the transports: her class is a minelayer, which the tool cannot derive, and her fuel, mounts and rounds are not on file (SF 18171 to 18173 are a recognition manual's). Kikuzuki and Yuzuki join the list under the Mutsuki class. The lift is two placeholder transports. The minesweepers and subchasers of Bates's list (engagement forces 14314 to 14318) are left out: none has a class. The men are 400 of the Kure 3rd Special Naval Landing Force (LU 18106 and 1831, which are one source).
11. **No change to `oob-derive` in stage A.** A kind for a minelayer and roles for the medium bomber, the light bomber, the patrol bomber, the observation floatplane and the floatplane fighter wait until figures for those ships and types are on file; a role with nothing to derive is not built.

### Where each force is at 1800 on 30 April

12. **Allied.**

| Force | Ships | Start | Home port | From |
| --- | --- | --- | --- | --- |
| Task Force 17 | Yorktown and Lexington with the screens the Coral Sea's scenario gives them | (-34,34), at sea | Noumea | EP 558 (high) and 559: the two carrier forces met at 16-16 S 162-20 E on 1 May, no hour. The evening before is not on file; the row's place stands for it and is marked |
| The fuelling group | Neosho, Sims, Worden | (-34,34), at sea | Noumea | SF 14378: Neosho met the carriers there; the order of 1 May (SF 18004 to 18007) |
| The support group | Australia, Chicago, Hobart, Perkins, Walke | Noumea (-33,44), in port: placeholder | Noumea | Chicago "at Noumea" on 1 May (SF 18129), disputed by the Phelps diary (SF 18138); Australia and Hobart left Sydney on 1 May (SF 18145, 18147), which is off the map; Walke has no row. No one hex fits; the force's base stands |
| Task Force 16 | Enterprise, Hornet and the ships Midway's list gives it that are not with Task Force 17 on 1 May | Pearl Harbor (53,-31), in port | Pearl Harbor | Ruling 5. Atlanta joined on 19 May (SF 18166) and starts with it, marked |
| Hughes and Gwin | | Pearl Harbor, in port: placeholder | Pearl Harbor | No row of 1 May; Gwin sailed from Pearl Harbor on 23 May (SF 8887) |
| Submarines | the boats the two battles' submarine files hold | as those files place them, their positions carried to this map | | stage B lists them |

   A ship is in one force. New Orleans, Minneapolis, Astoria, Portland, Phelps, Monaghan, Aylwin and the four Sims class destroyers are with Task Force 17, where 1 May has them, though in June most sailed with Task Force 16 or screened Yorktown. How the player moves a ship from one force to another is stage B's to state.

13. **Japanese, the first operation.**

| Force | Start | Home port | From |
| --- | --- | --- | --- |
| The Striking Force and its oiler | Truk (-29,-7), in port | Truk | Sailed from Truk on 1 May, the date only (EE 18206 to 18208; SF 3503) |
| The Main Force | Truk, in port: placeholder for the hour | Truk | Sailed from Truk on 30 April, the date only (EE 18116, 18210) |
| The Port Moresby invasion force | Rabaul (-39,14), in port | Rabaul | Embarking from 2 May (EE 18051); sailed at 1800 on 4 May (EE 2478) |
| The Tulagi force | Rabaul, in port: placeholder | Rabaul | From Rabaul on 29 to 30 April (EE 18211, Bates) against from Truk on 28 April (EE 18212; SF 18175). Bates's is taken, as the nearer to the landing it made at about 0820 on 3 May (EE 2469, 18214): 520 miles by sea in the 62 hours from the opening is 8.4 knots |
| Rabaul's and Lae's air groups | as the Coral Sea's scenario has them | | decision 0188 |
| Submarines | as the Coral Sea's submarine file has them, less I-22 and I-24 | | |

14. **The Midway operation's forces enter on the track the rows give,** and stage B's hand calculation picks the hex and the day of each so that, at the staff's cruise, the carriers are in reach of Midway on 5 June and the lift lands on 7 June. The rows of each track, with their hexes, are the table of the facts brought together on Nov 30 (the carrier force from (23,-55) at 1530 on 3 June, EP 5700, to (29,-45) at 0330 on 5 June, EP 5703; the transports from (20,-37) at 2300 on 2 June, EP 17283, to (16,-37) at 2300 on 4 June, EP 17284; the Second Fleet's main body at (17,-38) at 2300 on 4 June, EP 17285; the Close Support Group 50 to 75 miles ahead of the transports, SF 9296 and EP 17287). The Main Body, the Aleutian forces, the minesweeping group and the submarine cordons stay out.

15. **Midway.** On the first morning the island holds what the rows give it before 21 May: 21 F2A-3 and 21 SB2U-3, of which 17 can fly (AU 18062 to 18064), and the men decision 0198's scenario gives it, a placeholder. What reached it after comes as arrivals on its days, converted: the patrol amphibians on 23 and 24 May (AU 12666, 12667); the dive bombers and fighters of 26 May on the 27th (AU 5790 to 5792, taken as 19 SBD-2 and 7 F4F-3, which the count of 29 May bears out, AU 12652 to 12655); the flying boats of 29 May on the 30th (AU 5793, 5794); the heavy bombers of 30 and 31 May on 31 May and 1 June (AU 5809 to 5814, 12688, 12689). By 4 June the island holds exactly what decision 0198's scenario gives it; where the arrivals on file do not add up to that, the developer says so and the architect rules. The B-26 and the TBF-1 are left out as that scenario leaves them.

### The bases

16. **Hexes.**

| Base | Hex | Note |
| --- | --- | --- |
| Pearl Harbor | (53,-31) | two rows of three (PP 5130, 5138); the third falls in deep sea |
| Midway | (31,-41) | marked land |
| Port Moresby | (-51,23) | |
| Noumea | (-33,44) | |
| Efate | (-27,36) | no airfield in this game: it was in use only from late May (PF 18021, 18076, against PF 9) and no group in the game flies from it |
| Townsville | (-58,39) | PP 98 and 5172 fall in a land hex, (-59,40). The nearest coast hex, 24 miles from the row, stands for it (decision 0242, rule 9) |
| Rabaul | (-39,14) | |
| Truk | (-29,-7) | |
| Lae | (-48,18) | PP 44 and 5171 fall in a land hex, (-49,18). The nearest coast hex, 29 miles from the row |
| Wake | (2,-26) | marked land |
| Kwajalein | (-6,-8) | deep sea today. It takes a land mark in the map's frame file citing PP 5120, as decision 0242's rule 7 has it: five rows of position fall in this hex (PP 5120, 5143, 5146, and the anchorages 5173, 5174) against two in (-6,-9) (5175, 5176, Roi and the atoll's centre). A change of class 2 to the map, as the six atolls were |
| Tulagi | (-32,22) | no base at the start |

17. **Stock.** No row gives any of these bases a stock in tons on any day of the six weeks. Every figure of stock is a placeholder, marked, set in stage B by a written rule from what the two battles' scenarios give the same places, scaled to the game's length. Pearl Harbor, Noumea and Truk have supply lines, as the plan's rule 17 has it. Truk's 50,000 tons of oil (PF 18130) is an undated planning figure for another operation and is not a stock.
18. **Yards.** Pearl Harbor: a yard with a passage of 0 days (ruling 1). Truk: a yard whose passage is longer than the days left (the plan's rule 14).
19. **Aircraft ashore.** Derived today and in the game: at Midway, ruling 15; at Rabaul and Lae, the Coral Sea's groups; at Wake and Kwajalein, the fighters and land attack planes of 31 May (AU 18041 to 18046), from their day, 1 June, if stage B finds their types on file, and left out if not. Left out and named, because no figure of theirs is on file or the tool has no role for them: every Allied group at Port Moresby and Townsville (the P-39, the Kittyhawk, the A-24, the Hudson, the B-25 and B-26; the B-17s of Townsville are not named by mark); the Japanese flying boats of Tulagi, Rabaul and Shortland; the floatplanes. Port Moresby therefore has no air defence of its own in the first game, and Tulagi, once taken, flies nothing. That is the largest thing this game lacks, and research for it is sent (`docs/research/prompts-two-seas-aircraft.md`).

### What stage A builds

20. **Two pieces, each its own pull request:** the derivation list of ruling 6 with the files it generates, and Kwajalein's land mark with the map's files remade. No scenario is written or run. Everything else here is read by stage B.

### Still gaps, kept open

The sailing hour of every force on 30 April and 1 May; every position of Task Force 16 before 16 May, and its recall; Zuikaku's passage home; the marks and figures of the land-based aircraft; stock in tons at every base; Midway's garrison on 1 May. `data/oob/gaps.csv` keeps them.

## Stage B: the architect's design and hand calculation (Nov 30, 2026)

Written before any code, on a worksheet of the forces' figures and the engine's own measure of every passage. The scenario is number 143, in `data/scenarios/two-seas/`; its test is `tests/scenario_143_two_seas.rs`, whose doc comment carries the statements below. Nothing here is a rule.

### The calendar

The game opens at 1800 on 30 April 1942, zone 11 hours east of Greenwich, and runs 43 days. Day d begins at 1800 on the evening before its date: the night is 12 hours, the morning 6, the afternoon 6. Day 1 is 1 May, day 36 is 5 June, day 38 is 7 June, and day 43 ends at 1800 on 12 June.

### Where the plan could not be met as written, and what stands instead

1. **One take cannot sail the carriers before the convoy.** A take gives its carriers their task on the morning its plan is released, which is the morning the lift sails. So each carrier force of the first operation has an order of its own from the day it sailed, withdrawn on a day; from then the take, already released, gives it its task near Port Moresby.
2. **The staff is asked once a day, at dusk,** so a carrier force raids on the day after it is in reach at a dusk. For the carriers to raid Midway on 5 June and the lift to land on 7 June at the 8.8 knots of decision 0198, each enters about a day ahead of its row: the carriers at (28,-47), the hex of engagement position 5701, on day 35, and the transports at (12,-36), the hex of engagement event 7699, on day 35. The plan's rule 13 has them enter "on a day worked from its track"; these are the days worked.
3. **A take orders only its lift and its carriers.** The Second Fleet's main body and the Close Support Group each have a route of their own.
4. **Okinoshima is left out,** amending ruling 10: neither battle's decision wrote her as a placeholder, and a placeholder transport of 6.5 knots cannot land at Tulagi on 3 May. The Tulagi lift is two placeholder transports of decision 0198's class, 8.8 knots, with Kikuzuki and Yuzuki.
5. **Pearl Harbor's yard has a passage of one day,** the least the loader takes (ruling 1 said none).
6. **The Midway forces' home port is Kwajalein.** Saipan is not a base of this game and nothing leaves the map.
7. **A force cannot be sent from Noumea to Pearl Harbor by the staff while Noumea is its home port:** the staff weighs the passage out and home. The pairing file changes Task Force 17's home port to Pearl Harbor by an order when it turns north, and a player does the same.

### The enemy's timetable

| Day | Command |
| --- | --- |
| 1 | Take Tulagi (-32,22) by day 3, with the Tulagi force and its 400 men. |
| 1 | Take Port Moresby (-51,23) by day 10, not before day 5, with the invasion force and its men, the Striking Force and the Main Force. |
| 1 | Deny the waters about the Jomard passage, 2 hexes of (-45,26), with Rabaul's air groups and no ship. Withdrawn on day 14. |
| 1 | The Main Force operates from (-36,22), where engagement position 604 has it "over 150 miles to the westward of Tulagi" on 3 May. Withdrawn on day 5, when the convoy sails. |
| 2 | The Striking Force operates from (-28,27), south-east of San Cristobal, the hex nearest 11 S 163 E in open water. Withdrawn on day 6. |
| 11 | The take of Port Moresby is withdrawn. By the commander's own orders the Striking Force is routed to Truk at cruise, and the Main Force and the invasion force to Rabaul. |
| 17 | The Striking Force is sent to the yard at Truk, whose passage is 43 days: it does not return. |
| 35 | The Midway forces enter. Take Midway (31,-41) by day 38, with the carrier force, the transports with their screen and the landing force; no count of the enemy is asked. The Close Support Group is routed to (29,-41) and the Second Fleet's main body to (27,-40), by the commander's own orders. |

The Main Force stays at Rabaul from day 11: its cruisers did not go home (the plan's rule 14 sends home only what went). Shoho's groups fly their standing missions from there.

### The Allied orders of the pairing file

Day 1: Task Force 17 denies the waters within 2 hexes of (-45,26); the support group and the fuelling group as the Coral Sea's file has them, their hexes carried to this map. Day 11: the deny is withdrawn and Task Force 17 is routed to Noumea. Day 15: its home port is made Pearl Harbor and it is routed there. Day 32: both carrier forces are released and operate from (40,-47), 325 miles north-east of Midway. Task Force 16 lies at Pearl Harbor until then: its sortie to the South Pacific in May reached nothing.

### The statements

1. **The game.** 43 days from 1800 on 30 April 1942; day 1 is 1 May; for play.
2. **Each ship is in one force,** and the forces are those of rulings 12 to 14 as amended above.
3. **Starts.** Task Force 17 and the fuelling group at (-34,34); the support group at Noumea (-33,44); Task Force 16 and the two destroyers at Pearl Harbor (53,-31); the Striking Force and the Main Force at Truk (-29,-7); the invasion force and the Tulagi force at Rabaul (-39,14). The Midway forces enter on day 35: the carriers at (28,-47), the transports at (12,-36), the Close Support Group at (14,-36), two hexes ahead of them, and the Second Fleet's main body at (12,-38).
4. **Bases** as ruling 16; Truk's yard passage 43 days, Pearl Harbor's 1; supply lines at Pearl Harbor, Noumea and Truk.
5. **Tulagi.** Rabaul to Tulagi is 520 miles: at 8.8 knots 59.09 hours. Sailing at the opening it arrives at 0505 on 3 May, in the night of day 3.
6. **The convoy.** Rabaul to Port Moresby is 652 miles: at 6.5 knots 100.31 hours. Sailing at the start of day 5 it arrives at 2218 on 8 May, in the night of day 9.
7. **The Striking Force.** Truk to (-28,27) is 1,380 miles: at 14 knots 98.57 hours. Sailing at the start of day 2 it arrives at 2034 on 5 May, in the night of day 6. Out and home is 2,760 miles; with the margin of 1.2, 3,312 miles of its shortest-legged ship's 4,000: at 0.123 tons a mile, 407.4 tons of 492.
8. **The Main Force.** Truk to (-36,22) is 1,048 miles: at 14 knots 74.86 hours. Sailing at the opening it arrives at 2051 on 3 May, in the night of day 4.
9. **To Port Moresby's waters.** From (-28,27) the first hex within its bombers' reach of Port Moresby is (-48,25), 843 miles: 60.21 hours at 14 knots.
10. **Home to the yard.** From (-48,25) Truk is 1,151 miles, 82.21 hours: routed at the start of day 11 it is at Truk at 0412 on 14 May. From (-28,27) it is 1,380 miles and it is there at 2034 on 14 May. Day 17 is past both.
11. **Task Force 17 to the Jomard waters.** (-34,34) to (-45,26) is 661 miles: 44.07 hours at 15 knots, 1404 on 2 May. Out and home to Noumea is 661 and 1,046 miles; with the margin, 2,048 of the Sims class's 5,010.
12. **North.** (-45,26) to Noumea is 1,046 miles, 69.73 hours: routed at the start of day 11 it arrives at 1544 on 13 May. Noumea to Pearl Harbor is 3,242 miles, 216.13 hours: routed at the start of day 15 it arrives at 1808 on 23 May. With Pearl Harbor its home port the need is 3,242 with the margin, 3,890 of 5,010; with Noumea its home port it is 7,781 and the staff does not send it.
13. **To Midway.** Pearl Harbor to (40,-47) is 1,006 miles, 67.07 hours: sent at the start of day 32 a force is there at 1304 on 3 June. Day 33 is the last day that has it there before the morning of 5 June.
14. **The carriers at Midway.** From (28,-47) the first hex within 175 miles of Midway, the reach of the B5N2, is (31,-45), 160 miles from the island and 174 miles off: 11.6 hours at 15 knots, 0536 on 4 June. They are in reach at the dusk that begins day 36 and raid on the morning of 5 June.
15. **The lift at Midway.** (12,-36) to Midway is 682 miles: at 8.8 knots 77.5 hours, 2330 on 6 June, in the night of day 38.
16. **Home ports.** With Kwajalein, the carriers' need is 174 out and 1,480 on, with the margin 1,985 of 5,000; the transports' 682 and 1,407, 2,507 of 5,000.
17. **Midway's aircraft.** On day 1: 21 F2A-3; 21 SB2U-3, 17 of them able to fly. Arriving: day 23, 6 PBY-5A; day 24, 6 PBY-5A; day 27, 19 SBD-2 and 7 F4F-3; day 31, 7 B-17E; day 32, 9 B-17E; day 34, 4 PBY-5A and 1 B-17E, which the count of 3 June holds (air unit facts 5754, 5755) and no row of arrival gives.
18. **Objectives.** Ships sunk, ships out of action, aircraft destroyed and men lost at the two battles' figures. Port Moresby held, 30 points, and Midway held, 30 points, to the side that holds each at the end: 30 is the decisive level of Midway's own game, and a place the directive names is its operation's decisive result. Men landed, 1 point for each 1,000: a tenth of the battles' figure, so that the landing is little beside the place (5.4 at Port Moresby, 4.5 at Midway). The horizon is 99 days, from the opening to the landings of 7 August, the next carrier operation. Levels: minor 10, a carrier sunk; major 30, a place; decisive 60, both. Every figure is a placeholder.
19. **Stock,** each a placeholder by this rule: a garrison's 0.005 tons a man a day for 43 days (Port Moresby 645 tons); for Midway decision 0198's 4,000 tons for its battle and 38 days of upkeep before it at the first day's strength, 19.29 tons a day: 4,733 tons; Rabaul as the 39 days have it; Wake 860 tons, its 100 for five days scaled.
20. **The last day an attack ashore may begin is day 41.**

Properties: each pairing file loads and plays 43 days, the same twice on one seed; in the file where both sides are given orders no order is refused.

### What one game read through must show before any run of many

Every Japanese force under an order or in the yard on every day; no force dry at sea; each landing's course; the three commands no scenario has used before (`withdraw_intent`, `by_day`, a deny with no ship); what a withdrawn take leaves its convoy doing; and each directive's sentences against what happened.

### Stage B amended on review (Nov 30, 2026)

An independent review recomputed every mile, hour and ton of statements 5 to 16 with the engine's measure and found them right, with the force speeds and the covering hexes. It found the design unsound in nine places. The architect accepts them; where a line below differs from the design above, the line below stands.

1. **The table cannot yet give the two orders the design leans on.** A person on the Allied seat has no order to change a force's home port and none to send a force to the yard. Without the first, Task Force 17 can never be sent north by the staff and Task Force 16 never south; without the second the plan's rule 15 is empty. Both orders exist in the engine. The table's force card gains them, as a change of class 2, before the game is offered.
2. **The pairing file releases nothing.** Commands are taken in before the commander's orders. On day 11 the Allied deny is withdrawn first, so the route given to Task Force 17 that morning holds it from nothing, and Task Force 16 is never held. The releases of day 32 are dropped.
3. **The take of Port Moresby is not withdrawn.** Withdrawing it on day 11 would leave men who landed on day 9 with no staff and 15 days of supply. It stands to the end. On day 11 the Striking Force alone is taken from it, by the commander's own orders, which hold it while the take names it. The Main Force and the invasion force stay the take's.
4. **The yard order is given on day 21, not day 17,** and every scripted route has an order for cruising speed before it. A carrier with her propulsion degraded makes half speed and the force keeps its stragglers: at 7 knots the 1,380 miles from (-28,27) take 197 hours, to 2307 on 18 May. Day 21 is two days past that. A force whose slowest ship has no propulsion at all never arrives, the order is refused, and it lies where it stopped to the end; that is named and not mended.
5. **Fuel.** No base was given any. By this rule, each figure a placeholder: Pearl Harbor, Noumea, Truk and Rabaul each hold 50,000 tons of fuel, the figure the 39 days give Rabaul, and the three with a supply line are brought fuel and supply at the rate that game's line brings; Kwajalein holds 20,000 tons. Task Force 17 takes about 6,700 tons at Noumea and 12,700 at Pearl Harbor (1,707 and 3,242 miles at 3.914 tons a mile for the force).
6. **Objectives.** Men lost and men landed are set by one rule, a tenth of the battles' figure, 1 point for each 1,000: the place is the stake, not the men, on either side of the beach. The levels are minor 20, two carriers; major 60, both places held; decisive 80, both places and two carriers' worth of ships beside. A side that holds both and does nothing else has a major victory and not a decisive one. The horizon is 43 days, the game's own length: a ship out of action counts for the share of the game she missed. (The 99 days first written made a carrier out for a month worth a point and a half.)
7. **Stock.** Port Moresby holds 1,290 tons, twice its garrison's 43 days, for a fight's cost. Midway holds 5,604 tons: the 4,733 of statement 19 and 871 for sixteen patrol searches a day of 4.19 tons each over the 13 days from 23 May. Lae holds 103 tons, twice the upkeep of its six fighters for 43 days.
8. **The raids' days are stated.** The Main Force's order is withdrawn on day 5; from (-36,22) its covering hex is 478 miles, 34.1 hours at 14 knots, and it is there at 0407 on 6 May and raids Port Moresby on 7 May. The Striking Force's order is withdrawn on day 6, when it is some 36 miles short of (-28,27); it is at (-48,25) early on 8 May and raids on 9 May, the day the convoy lands.
9. **Named, and why each is harmless or left:**
   - The oiler Toho Maru lies at Truk with no order: a deny that takes no ship cannot take her, and the staff does not place oilers.
   - The Wake and Kwajalein air groups stay out: the rows of 31 May count "fighters" and "land attack planes" and name no type.
   - The PBY-5s that reached Midway on 30 May are not among statement 17's arrivals: the type is not in the game's list.
   - Port Moresby's garrison is under the hold the Coral Sea's file gives it, carried into the pairing file.
   - The submarines are the boats of the two battles' submarine files, less I-22 and I-24, each on the day and hex those files give, carried to this map; the developer lists them and the architect reads the list.
   - Nine ships of Task Force 17's screen have no guns in the game's list, because the one row of their main battery or tubes is unconfirmed. The rows are being read again; until they are settled the Coral Sea at night is lopsided, and the designer is told.
