# Two seas, stage A: the facts for the architect's rulings

Status: a working document for stage A of decision 0246, written on Nov 29, 2026. It lays out what the rows on file say and where they are silent. It makes no ruling, chooses no entry hex or day, and adds or changes no row. Every statement names the rows it rests on, or says "gap".

How to read the row ids: `EE` is `data/oob/engagement_events.csv`, `EP` `engagement_positions.csv`, `EF` `engagement_forces.csv`, `EO` `engagement_outcomes.csv`, `SF` `ship_facts.csv`, `SCF` `ship_class_facts.csv`, `PF` `place_facts.csv`, `PP` `place_positions.csv`, `AU` `air_unit_facts.csv`, `AT` `aircraft_type_facts.csv`, `LU` `land_unit_facts.csv`, `PA` `passages.csv`, `FIT` `fits.csv`. A number in `gaps.csv` is a file line, since that file has no id.

Sections 4 and 5 and part of section 3 were gathered by three readers (Sonnet). The claims this document rests on were checked against the files: the hexes and kinds of the bases, the kind and role maps of `oob-derive`, the Tulagi force's rows, and several rows of each table. Where a statement was not checked, the section says so.

## 1. The calendar

### The clocks

`engagements.csv` writes a zone as a zone description: "-11 is eleven hours ahead of Greenwich" (its header). The game's clock, 11 hours east of Greenwich (decision 0246, rule 6), is zone description **-11**, the clock of Bates's Coral Sea analysis.

| Clock as the rows name it | Offset from Greenwich | To reach the game's clock | Rows that keep it |
| --- | --- | --- | --- |
| Bates, Coral Sea, "zone -11" | +11 | nothing | most `coral-sea` positions and events from `bates-coral-sea-1947` |
| ONI, Coral Sea, "zone -10 until 1700 on 7 May, -11 after" | +10, then +11 | add 1 h before 1700 on 7 May, nothing after | `oni-cn-coral-sea` rows (EP 565, 566, 571, 576) |
| Japanese time, "JST", "Tokyo time (zone -9)" | +9 | add 2 h | combinedfleet (EE 2478, 2506, 2507, SF 12853), the Nagumo report (EP 5700, SF 9289 to 9292) |
| Midway local, "zone +12" | -12 | add 23 h | Bates's Midway volume (which converts Japanese times to it, EP 5701 note), the NAS Midway diary, Ramsey's report |
| US carrier time, "zone +10" | -10 | add 21 h | the Enterprise, Hornet and TF 17 reports (EP 5737, 5740, 5743) |
| Pearl Harbor in 1942, as the plan has it, -10:30 | -10.5 | add 21 h 30 min | no row on file names this zone; Pearl dates are mostly date only |
| GCT | 0 | add 11 h | CINCPAC dispatches (SF 14387 to 14390) |
| The `midway` engagement's own zone | -10 (`engagements.csv`, zone "10") | add 21 h | the file says so; most `midway` rows' notes say +12 instead |

Two things the arithmetic shows, for a date given without an hour:

- **A west-longitude date is a day later on the game's calendar** unless the hour was early: before 0100 at Midway (+23 h), before 0300 on carrier time (+21 h), before 0230 at Pearl Harbor (+21 h 30 min). A row with no hour cannot be told apart; the table marks such rows "day + 1 if after 0100" and so on.
- **A Tokyo date is the game's date** unless the hour was 2200 or later.

`EE 18060` (the plan's attack on Midway at 0130 on 5 June) states no zone; its note says the order of 5 May names "Central Pacific time" as the time to be used. No row gives that time's offset: gap. Read as Tokyo time, 0130 on 5 June is 0330 on 5 June on the game's clock, the same moment as Bates's launch at 0430 on 4 June, Midway time (EP 5703). That agreement is arithmetic, not a row.

### The dated rows this game uses

Times are written as the row writes them. "n/s" is "clock not stated".

**The Midway operation, Japanese forces**

| Row | As stated | Clock | Game's date and time | Arithmetic |
| --- | --- | --- | --- | --- |
| SF 9289 to 9292 | Carriers left Hashirajima 0600, 27 May | Tokyo | 0800, 27 May | +2 h |
| SF 12853 | Carrier force rejoins its supply group 1430, 28 May; 14 kn | JST | 1630, 28 May | +2 h |
| EP 5700 | Mobile Force at 37-01.5 N 171-07 E, 1330, "3 June" | Tokyo | 1530, 3 June | +2 h. The same moment as 1630 on 2 June at Midway (decision 0198, rule 32) |
| EP 5702 | Run-in begins, course 130, 24 kn, 1500, 3 June | Midway | 1400, 4 June | +23 h |
| EP 5701 | 315 deg, 350 nm from Midway, 2400, 3 June | Midway | 2300, 4 June | +23 h |
| EP 5703 | 314 deg, 240 nm from Midway, 0430, 4 June | Midway | 0330, 5 June | +23 h |
| EE 18057, 18058 | Plan: carriers leave the Inland Sea early 27 May; main unit 29 May | n/s (Japanese monograph) | 27 May, 29 May | as Tokyo, unchanged |
| EE 18060 | Plan: attack Midway 0130, 5 June | n/s ("Central Pacific time", offset gap) | 0330, 5 June if Tokyo | +2 h |
| EE 18056 | Plan: landing 7 June | n/s | 7 June if Tokyo | unchanged |
| EE 18063 | Escort squadron concentrated at Saipan, 24 May | n/s | 24 May | Japanese date |
| EE 18064, 18065, 18066 | Left Kure 19 May; Yokosuka 20 May; Jintsu from Kure 21 May | n/s | 19, 20, 21 May | Japanese dates |
| EE 18055 | Plan: landing force leaves Saipan evening, 28 May | n/s | evening, 28 May if Tokyo | unchanged |
| EE 18062 | Escort squadron left Saipan evening, 28 May | n/s | evening, 28 May if Tokyo | unchanged |
| EE 18090 | Occupation Force sails from Saipan, 28 May (Heinl) | n/s | 28 May if a Japanese date; 29 May if a Midway date | either |
| SF 9296, 9297, 9300 to 9324 | Transports and Mogami, Mikuma left the Saipan-Guam area about 2040, 27 May (Bates) | n/s; Bates's Midway volume keeps Midway time | 1940, 28 May if Midway; 2240, 27 May if Tokyo | +23 h or +2 h. Read as Midway time it is 1740 on 28 May in Tokyo, which is the "evening of 28 May" of EE 18062 |
| EE 7698 | First surface contact, 470 nm, 0904, 3 June | Midway | 0804, 4 June | +23 h |
| EE 7699 | Transports bearing 261, 700 nm, 0925, 3 June | Midway | 0825, 4 June | +23 h |
| EE 7706 | Night attack, 560 nm, 0120, 4 June | Midway (Bates's time) | 0020, 5 June | +23 h |
| EP 5716, 5717 | Second Fleet at 28 N 175 E, course 050, 28 kn, 1200, 4 June | Midway | 1100, 5 June | +23 h |
| EP 5715 | Second Fleet 324 deg, 200 nm, 2400, 4 June | Midway | 2300, 5 June | +23 h |
| EP 5718 | Second Fleet at 30-40 N 179-43 W, 0100, 5 June | Midway | 0000, 6 June | +23 h |
| EP 5719 | Transport Group at 28-40 N 174-15 E, 2400, 4 June | Midway | 2300, 5 June | +23 h |

**The Midway operation, Allied forces, Pearl Harbor and Midway**

| Row | As stated | Clock | Game's date and time | Arithmetic |
| --- | --- | --- | --- | --- |
| PA 18001 (note) | Doolittle raid force returned to Pearl Harbor, 25 April | n/s, date only | 26 April (if after 0230) | day + 1 |
| SF 18001 | Nashville left Pearl Harbor, 3 May | n/s | 4 May | day + 1 |
| PF 6017 | Nashville fuelled at Midway, 0744, 8 May | Midway | 0644, 9 May | +23 h |
| EE 18174 | HYPO's estimate, 8 May | n/s | 9 May | day + 1 |
| EE 18167 | CINCPAC estimate "May 21 ... Oahu", 12 May | n/s (Pearl Harbor) | 13 May | day + 1 |
| EE 18177 | King's assessment, 12 May | n/s (Washington) | 12 or 13 May | Washington's offset is not on file: gap |
| EE 18171 | Army intelligence's forecast, 17 May | n/s (Washington) | 17 or 18 May | as above |
| AU 12666, 12667 | VP-44: 6 PBY-5A arrived 22 May; 6 more 23 May | n/s (MAG-22 report, Midway) | 23 May; 24 May | day + 1 |
| PF 6011 | Avgas lost in the demolition explosion, 0900, 22 May | Midway | 0800, 23 May | +23 h |
| EE 18086, PF 6019 | Raider companies and 37 mm battery arrive (St. Louis, 0800), 25 May | Midway | 0700, 26 May | +23 h |
| EE 18092 | Enterprise and Hornet arrived at Pearl Harbor, 26 May | n/s | 27 May | day + 1 |
| EE 18087, AU 5790 to 5792 | Kitty Hawk and Gwin arrive at Midway, 1815, 26 May | Midway | 1715, 27 May | +23 h |
| PF 14387 | Kitty Hawk arrived 1918, 26 May | n/s | 1818, 27 May if Midway | +23 h |
| LU 6933 | General Tinker arrived by B-17, 26 May | Midway | 27 May | day + 1 |
| LU 6901 to 6907 | CINCPAC's estimate of the garrison, a document of 26 May | n/s (Pearl Harbor) | 27 May | day + 1 |
| EE 18089 (note) | Yorktown arrived at Pearl Harbor, 27 May | n/s | 28 May | day + 1 |
| SF 8869 | Hornet under way from Pearl Harbor 1130, 28 May | n/s (later paragraphs of the report are zone +10) | 0830, 29 May on zone +10; 0900, 29 May on -10:30 | +21 h or +21 h 30 min |
| EE 18088; SF 8876, 8902, 8905, 8906, 8913 | Task Force 16 sailed, 28 May | n/s | 29 May | day + 1 |
| SF 8898 | Vincennes "got underway again on the 29th" | n/s | 30 May | day + 1; disputes the 28 May rows |
| AU 5793, 5794 | PBY-5s of VP-23 (1430) and VP-11 (1400), 29 May | Midway | 1330 and 1300, 30 May | +23 h |
| PF 6022 | PT boats arrive, 1000, 29 May | Midway | 0900, 30 May | +23 h |
| AU 5815, 5817 | Four B-26 arrive, 29 May | Midway | 30 May | day + 1 |
| EE 2299, 2300; AU 12688, 12689 | B-17s fly in, 30 and 31 May | n/s | 31 May and 1 June | day + 1 |
| EE 18089 | Yorktown sailed after repairs, 30 May | n/s | 31 May | day + 1 |
| AU 5758 | Midway's aircraft, 0000, 31 May | Midway | 2300, 31 May | +23 h: midnight stays on the same date |
| EE 16197 | TF 16 crossed the submarine line night of 29 to 30 May | n/s | night of 30 to 31 May | day + 1 |
| EP 5741 | TF 16 at Point Luck, 1 June | zone +10 report | 2 June | day + 1 |
| EP 5737 | TF 16 sighted at 32-04 N 172-45 W, 1730, 2 June | zone +10 | 1430, 3 June | +21 h |
| EP 5739 | Rendezvous, 1600, 2 June | Midway | 1500, 3 June | +23 h. 5737 and 5739 are half an hour apart in Greenwich time; 5738 (1530, n/s) and 5740 (1630, +10) dispute both |
| EP 5743 | Enterprise at 33-16 N 175-46 W, 2000, 3 June | zone +10 | 1700, 4 June | +21 h |
| EP 5745 | Planned position 202 nm 013 from Midway, 0430, 4 June | Midway | 0330, 5 June | +23 h |
| AU 5748 to 5757 | Midway's aircraft by type, 2400, 3 June | Midway | 2300, 4 June | +23 h |
| SF 18032 | Saratoga arrives at Pearl Harbor, 6 June | n/s | 7 June | day + 1 (as decision 0246, rule 9 says) |

**The Coral Sea, both sides**

| Row | As stated | Clock | Game's date and time | Arithmetic |
| --- | --- | --- | --- | --- |
| EP 558, 559 | TF 11 and TF 17 met at 16-16 S 162-20 E, 1 May | ONI and Bates; no hour | 1 May | unchanged (no hour; at most 1 h) |
| SF 18129 | Chicago at Noumea, to meet TF 17 at 1300, 1 May | n/s (Australian appreciation) | 1 May | Australian clock not stated |
| EP 563, 564 | TF 17 and TF 11 positions, 0820, 3 May | Bates, -11 | 0820, 3 May | none |
| EE 2469 | Tulagi occupied about 0820, 3 May | Bates, -11 | 0820, 3 May | none |
| EP 565 | TF 17 at 11-10 S 158-49 E, 0700, 4 May | ONI, -10 | 0800, 4 May | +1 h |
| EE 2478, 2531 | Invasion force leaves Rabaul 1600, 4 May; 6.5 kn | combinedfleet; JST (2478 note) | 1800, 4 May | +2 h (decision 0188's hand calculation also converts it) |
| EE 18052 | Transports left the harbour, 4 May | Milner, n/s | 4 May | unchanged |
| EP 566 / EP 567 | Rendezvous at 15 S 160 E, 0846 (ONI) / 0816 (Bates), 5 May | -10 / -11 | 0946 / 0816, 5 May | +1 h / none: they disagree by 1 h 30 min |
| EE 2480 | Striking Force rounds San Cristobal, 1900, 5 May | Bates, -11 | 1900, 5 May | none |
| EP 570 | Striking Force at 12-25 S 157-35 E, 2400, 6 May | Bates, -11 | 2400, 6 May | none |
| EE 2517 | Shokaku left for Truk at 30 kn, about 1300, 8 May | Bates, -11 | 1300, 8 May | none. Its note: combinedfleet has her turn north-east at 1010 on its clock, which as JST is 1210 |
| SF 3503 | Toho Maru sortied from Truk with the Striking Force, 1 May; refuelled it from 0500, 4 May | n/s (combinedfleet) | 1 May; 0700, 4 May if JST | +2 h |
| EE 18116 | Main Force sortied from Truk, 30 April | n/s | 30 April | Japanese date |
| SF 14389, 14390 | Platte, Cimarron ordered to leave Noumea about 2100 GCT, 16 May | GCT | 0800, 17 May | +11 h |
| EE 16915 | A flying boat sees Enterprise and Hornet off the Solomons, 15 May | Japanese account, n/s | 15 May | Japanese date |
| SF 12851, 12852 | Myoko and Haguro fuelled at 01-50 S 156-40 E from 1400, 14 May | n/s (combinedfleet) | 1600, 14 May if JST | +2 h |

## 2. The fourteen ships in both battle lists

**The count.** The `ships` lists of `data/derivation/coral_sea.toml` and `midway.toml` have exactly fourteen ships in common, by a set intersection of the two lists: `ca-32-new-orleans`, `ca-33-portland`, `ca-34-astoria`, `ca-36-minneapolis`, `cv-5-yorktown`, `dd-354-monaghan`, `dd-355-aylwin`, `dd-360-phelps`, `dd-411-anderson`, `dd-412-hammann`, `dd-414-russell`, `dd-417-morris`, `myoko`, `haguro`. The two oiler lists (`coral_sea_oilers.toml`, `coral_sea_japanese_oilers.toml`) hold oilers only and add no ship to the count. Rule 7's list is right.

**Every derived figure is the same in both lists except those a scenario's assumption sets.** Compared column by column (`data/reference/ship_classes_coral_sea.csv` against `ship_classes_midway.csv`) and row by row in the two sources files:

| Ships | Coral Sea class | Midway class | What differs | The rows behind it |
| --- | --- | --- | --- | --- |
| Yorktown | 4001 Yorktown class | 5006 Yorktown class | The class name only ("anti_aircraft 18 (Yorktown)" at Midway). Every figure is equal: cruise 15, top speed 32.5, fuel 4,360 t, 12,000 nm, toughness 792, 96 aircraft, anti-aircraft 18 | Both read the same rows: anti-aircraft from FIT 277, 512, 1221 (by exception) and 1323 |
| New Orleans, Minneapolis | 4002 | 5010 | Nothing | The same rows |
| Astoria | 4003 | 5012 | The class name only | The same rows |
| Portland | 4005 | 5013 | Nothing | The same rows |
| Monaghan, Aylwin | 4006 Farragut class | 5015 Farragut class | Nothing. The class's other ships differ (Dewey and Farragut at the Coral Sea, Worden at Midway) | Anti-aircraft from FIT 536, 538, 539 in both. Midway's sources add that FIT 639 (unconfirmed) may hold and was not read |
| Phelps | 4007 Porter class | 5016 Porter class | Nothing (Balch shares the class at Midway) | The same rows |
| Anderson, Hammann, Russell, Morris | 4008 Sims class | 5020 Sims class | The class name only (Hughes shares it at Midway) | The same rows |
| Myoko, Haguro | 4016 Myoko class | 5030 Myoko class | Surface weapons. Coral Sea: 0 for all seven figures, "surface weapons not modelled" (decision 0188, ruling 5). Midway: 10 guns (FIT 172), 1.128571 rounds a minute (rate in action, decision 0070), 120 rounds a gun (SCF 13101), gun damage 20.975, 16 tubes and 16 to one side (FIT 13006, by exception), torpedo damage 196 | The difference is the scenario's assumption, not a refit: decision 0198, rule 68 models the Second Fleet's main body on the surface. Endurance 7,500 nm at 14 kn is the same (decision 0188, ruling 10) |

**Rows that do differ by date, and which list reads them.**

- **Yorktown's own report of 8 May** (FIT 1215 to 1219: eight 5-inch/38, four 1.1-inch mounts, 24 of 20 mm, 18 of .50 calibre, CXAM) is dated 8 May only; neither list can read it on its date (decision 0188, "Readings where a ruling did not reach", 2). Navypedia's "mid-1942" line (FIT 1221, 1222, 1223) is dated to the year only and stands disputed. Both lists read 1221 by the same exception.
- **Yorktown in June:** SF 3601 (displacement 20,000, the war damage report, dated 4 June) and SF 3609 (five 20 mm mounts jettisoned, 6 June). Neither is read by either list.
- **No row on file records a change of fit or figure to any of the fourteen between 6 May and 3 June 1942.** A search of `fits.csv` and `ship_facts.csv` for rows of these ships dated May or June 1942 found only the rows above, movement notes and fuellings (SF 3335 to 3380, 8877 to 8913, 12851, 12852, 12911 to 12913, 18002, 18051, 18052).
- **What a list of 1 May 1942 would change** cannot be said without running `oob-derive` on such a list; it is not run here. Rows dated between 1 and 6 May that one list reads and the other does not: none was found.

The Coral Sea and Midway lists also share six aircraft types. Their figures are equal (`aircraft_types_coral_sea.csv` against `aircraft_types_midway.csv`) except the TBD-1: 180 nm search and strike at the Coral Sea (4109, row AT 648) against 175 nm at Midway (5106, row 12210, Bates's "about 175 miles" of 4 June).

## 3. The forces

Positions are as the rows give them. "Arithmetic only" is distance over speed; it chooses nothing. Distances between places are great-circle distances on a sphere of 60 nm to the degree, between the `place_positions.csv` rows named, worked for this document: Truk (PP 46) to Rabaul (PP 1) 701 nm; Rabaul to Tulagi (PP 4) 559; Rabaul to Port Moresby (PP 39) 434; Truk to Tulagi 1,112; Saipan (PP 5108) to Midway (PP 5100) 2,189; Guam (PP 5109) to Midway 2,290; Wake (PP 5107) to Midway 1,028; Pearl Harbor (PP 5130) to Midway 1,132 (the Graybook's 1,149, PF 14389). The game's route is longer than a great circle where land is in the way: the Coral Sea's map routes Rabaul to Port Moresby at 652 nm (decision 0188, amended 36); the wide map's route has not been measured here.

### Allied

| Force | Ships (keys on file) | 1 May 1942 | Speed as rows give it | Next placed |
| --- | --- | --- | --- | --- |
| Task Force 17 (Fletcher): Yorktown and her screen, the attack group | `cv-5-yorktown`, `ca-36-minneapolis`, `ca-32-new-orleans`, `ca-34-astoria`, `ca-27-chester`, `ca-33-portland`, `dd-360-phelps`, `dd-349-dewey`, `dd-348-farragut`, `dd-355-aylwin`, `dd-354-monaghan` (the Coral Sea list; formations EF 376 to 534) | Met TF 11 at 16-16 S 162-20 E (EP 558 ONI high, EP 559 Bates). "375 miles south of San Cristobal" (EE 18119, Craven and Cate; no zone). Task Unit 17.5.1 of Fletcher's order of 1 May (SF 18002) | No passage speed for May. Class cruise 15 kn (derived) | 16-43 S 159-24 E at 0820, 3 May (EP 563); 11-10 S 158-49 E at 0700, 4 May (EP 565); rendezvous at 15 S 160 E, 5 May (EP 566, 567) |
| Task Force 11 (Fitch): Lexington and her screen | `cv-2-lexington`, `dd-417-morris`, `dd-411-anderson`, `dd-412-hammann`, `dd-414-russell` | The same meeting (EP 558, 559); "rejoined TF 17 on 1 May" (SF 3328). TF 11 directed to fuel at 16 S 161-45 E with Chicago, Perkins and Tippecanoe (EP 560) | gap | 16-26 S 161-50 E at 0820, 3 May (EP 564) |
| Task Force 44 (Crace): the support group | `hmas-australia`, `ca-29-chicago`, `hmas-hobart`, `dd-377-perkins`, `dd-416-walke` | Australia and Hobart: gap. Chicago: "At Noumea, to rendezvous with Task Force 17 at 1300 on 1 May" (SF 18129), beside EP 560's fuelling point with TF 11 | gap | Planned to rejoin TF 17 at 15 S 157 E at daylight, 4 May (EP 561); joined at 15 S 160 E, 5 May (EP 566, 567) |
| Fuelling group, TG 17.6 | `ao-23-neosho`, `ao-21-tippecanoe`, `dd-409-sims`, `dd-352-worden` (SF 18004 to 18007) | With the carriers by the order of 1 May (SF 18004 to 18007); no position | gap | Tippecanoe at Efate 7 to 11 May, Noumea 11 May (SF 3392) |
| Task Force 16 (Halsey): Enterprise and Hornet | the Midway list's TF 16: `cv-6-enterprise`, `cv-8-hornet`, `ca-24-pensacola`, `ca-26-northampton`, `ca-32-new-orleans`, `ca-36-minneapolis`, `ca-44-vincennes`, `cl-51-atlanta`, and the destroyers of decision 0198's list. Which of these were with Halsey in May: gap | **gap.** The Doolittle force returned to Pearl Harbor on 25 April (PA 18001, in a note). The Australian appreciation of 1 May lists Enterprise and Hornet as "Effective" in the Central Pacific Area, with no position (note to SF 18128) | gap | Off the Solomons on 15 May, by a Japanese flying boat (EE 16915). King's concern for TF 16 within reach of Inouye's patrols, 12 May (EE 18177). Monaghan rejoined TF 16 at Noumea (SF 3342). Pearl Harbor 26 May (EE 18092); sailed 28 May (SF 8869 and others above); Point Luck 1 June (EP 5741) |
| Task Force 17 at Midway | `cv-5-yorktown`, `ca-33-portland`, `ca-34-astoria`, `dd-410-hughes`, `dd-411-anderson`, `dd-412-hammann`, `dd-414-russell`, `dd-417-morris`, `dd-433-gwin` | see Coral Sea | 13.5 kn on 3 June (EP 5745, 5747) | Arrived Pearl Harbor 27 May and sailed 30 May (EE 18089, low); crossed the submarine line night of 31 May to 1 June (EE 16197) |
| Submarines, Task Force 42 | Tambor, S-47, S-38, S-42, S-44 on patrol; S-37, S-39, S-40, S-41, S-43, S-45, S-46 at Brisbane (SF 18064 to 18087) | "Six United States submarines (Task Force 42) operating out of BRISBANE are patrolling" (EE 18112) | gap | S-42 against a tender off Cape St. George two days after 3 May (EE 16103) |
| Others on 1 May | Tangier at Noumea with twelve patrol planes (SF 18008, 18093); Leander, Achilles, Flusser, Henley, Helm escorting a convoy to Vila (SF 18088 to 18092); Nashville at Pearl Harbor, left 3 May (SF 18001); Saratoga refitting (SF 18128), at Pearl Harbor 6 June (SF 18032) | | | |

### Japanese, the Coral Sea

| Force | Ships | 1 May 1942 | Speed | Next placed |
| --- | --- | --- | --- | --- |
| Striking Force (Takagi) | `shokaku`, `zuikaku`, `myoko`, `haguro`, `akebono`, `ushio`, `ariake`, `yugure`, `shigure`, `shiratsuyu`; oiler `toho-maru` | "1 May sortied from Truk with the Carrier Striking Force" (SF 3503, the oiler's record, combinedfleet, medium). No other row dates the sortie | 25 kn on the night of 5 May (EE 2480, note); Shokaku 30 kn on 8 May (EE 2517, disputed). No passage speed | Ferrying 18 Zeros to Rabaul, 9 on 3 May and 9 on 4 May (EE 2472, Bates) or frustrated by weather (EE 2473, combinedfleet); about 630 nm north-west of Tulagi on a south-easterly course at 0820, 3 May (EP 605); refuelled from 0500, 4 May (SF 3503); round San Cristobal 1900, 5 May (EE 2480); 12-25 S 157-35 E at 2400, 6 May (EP 570) |
| Main Force (Goto) | `shoho`, `aoba`, `kinugasa`, `kako`, `furutaka`, `sazanami` | Sortied from Truk 30 April (EE 18116); Kako's refit at Truk ended 30 April (SF 18029) | gap | CruDiv 6 at Queen Carola anchorage near Buka, 3 May (EE 18117); Shoho about 120 nm of Tulagi, 3 May (EP 603); "over 150 miles to the westward of TULAGI" at 0820, 3 May (EP 604); refuelled at Shortland, 5 May (EE 2479, SF 3496) |
| Port Moresby invasion force | `yubari`, the destroyers Oite, Asanagi, Mutsuki, Mochizuki, Uzuki, Yayoi (placeholder destroyers in decision 0188), `tsugaru`, the transports (SF 3510 to 3519 name ten), oiler `hoyo-maru` | At Rabaul: embarkation began 2 May (EE 18051); Tsugaru arrived 4 May (SF 3775); Hoyo Maru arrived 2 May (SF 3509) | 6.5 kn (EE 2478, SF 3515 to 3519) | Left Rabaul 1600, 4 May, JST (EE 2478, 2531; SF 3776); met the Shoho force off Buin, undated (EE 18054); 2400, 7 May, 250 nm 165 deg from Rabaul, retiring (EP 589, estimated) |
| Tulagi force (Shima) | `okinoshima`, `kikuzuki`, `yuzuki`, `tama-maru`, `azumayama-maru` (EF 376 to 380, Bates). No other ship of it is on file | At sea: "2 May Invasion Force off Tulagi" (SF 3406). Its sailing from Rabaul: gap. The oiler Iro was "with Operation MO from Rabaul on 30 April" (SF 14599) | gap | Landed about 0820, 3 May (EE 2469); Gavutu 4 May (EE 2470); attacked at 0615, 4 May (SF 3406); Okinoshima to Rabaul for repairs (SF 3484) |
| Support Force (Marumo) | `kamikawa-maru`, `hijirikawa-maru` (EF 402, 403), Tenryu, Tatsuta | gap | gap | Kamikawa Maru covered landings on Santa Isabel 2 May, at Rekata Bay 3 May, left for Deboyne 5 May (SF 3491); Tenryu and Tatsuta estimated at 7-52 S 152-38 E at 2400, 7 May (EP 587) |
| Submarines | I-22, I-24, I-28, I-29 (left Truk 30 April, SF 18011 to 18013, EE 16238); I-27 (Truk 27 April, off Brisbane 3 May, SF 18014, 18022); RO-33, RO-34 (left Rabaul 1 May, EE 16242; off Port Moresby 5 May, EP 17205, 17206); I-21 (off Noumea 5 to 7 May, EP 17201 to 17203) | | | |

**Arithmetic only, the Coral Sea.** The convoy alone has a row speed and a row start.

| Force | Start (game's clock) | Speed | 700 nm from Port Moresby | 500 nm | 300 nm | 0 nm |
| --- | --- | --- | --- | --- | --- | --- |
| Invasion force, by the Coral Sea map's route of 652 nm | Rabaul, 1800, 4 May | 6.5 kn | already inside at Rabaul | 1724, 5 May (152 nm, 23.4 h) | 0010, 7 May (352 nm, 54.2 h) | 2218, 8 May (100.3 h) |
| Invasion force, by the great circle of 434 nm | the same | 6.5 kn | already inside | already inside | 1436, 5 May (134 nm, 20.6 h) | 1246, 7 May (66.8 h) |

The planned landing was dawn on 10 May (EE 18050, 2530; decision 0188, ruling 19). For the Tulagi force no sailing or speed is on file: the 559 nm from Rabaul cannot be turned into days. For the Striking Force and the Main Force the rows give no passage speed: from Truk the Striking Force covered at least the 1,112 less 630 = 482 nm between some hour of 1 May and 0820 on 3 May (EP 605), which is at least 8.6 kn made good if it sailed at 0000 on 1 May; a later sailing means a higher speed. That is arithmetic on one row's date.

### Japanese, the Midway operation

| Force | Ships | Sailing | Speed | Placed |
| --- | --- | --- | --- | --- |
| First Carrier Striking Force (Nagumo) | the Midway list's carriers, Tone, Chikuma, Haruna, Kirishima, Nagara and twelve destroyers | Hashirajima 0600, 27 May, Tokyo (SF 9289 to 9292; plan EE 18057). Hashirajima's position: gap | 14 kn from 28 May (SF 12853); 24 kn on the run-in from 1500, 3 June, Midway (EP 5702) | 37-01.5 N 171-07 E at 1330, 3 June, Tokyo (EP 5700), 784 nm from Midway; 350 nm at 2400, 3 June, Midway (EP 5701); 240 nm at 0430, 4 June (EP 5703) |
| Transports and their close screen (Jintsu, Destroyer Squadron 2) | the thirteen transports (decision 0198, rule 88), Jintsu and the destroyers of the Midway list's screen | Escort squadron at Saipan by 24 May (EE 18063); left Saipan the evening of 28 May (EE 18062); "about 2040 May 27th" from the Saipan-Guam area (SF 9300 to 9324, Bates, clock not stated); Saipan 28 May (EE 18090) | 8.8 kn, from two positions (EE 7699, 7706; decision 0198, rule 65) | 700 nm bearing 261 at 0925, 3 June (EE 7699); 560 nm at 0120, 4 June (EE 7706); 28-40 N 174-15 E at 2400, 4 June (EP 5719) |
| Close Support Group (Kurita) | `kumano`, `suzuya`, `mikuma`, `mogami`, Destroyer Division 8 (`asashio`, `arashio`, `michishio`, `oshio`) | "Left the Marianas (Saipan-Guam area) with the Transport Group, about 2040 on 27 May" (SF 9296, 9297). No row has it sail from Guam alone | "about 50-75 miles ahead" of the transports (SF 9296) | No other row before 4 June |
| Second Fleet main body (Kondo) | `atago`, `chokai`, `myoko`, `haguro`, `kongo`, `hiei`, `yura`, Destroyer Divisions 4 and 9, `zuiho`, `mikazuki` (EF 5858, 5859 and the Midway list) | **Not keyed.** EE 18058's note: the same page has "1D/4S, 2D/3A, 5S, 4Sd and ZUIHO" leaving at 0500 on 29 May, a sentence that was not keyed | 28 kn, course 050, at 1200, 4 June (EP 5717) | 28 N 175 E at 1200, 4 June (EP 5716), 404 nm from Midway; 200 nm 324 deg at 2400, 4 June (EP 5715); 30-40 N 179-43 W at 0100, 5 June (EP 5718). No row places it before noon on 4 June (decision 0198, rule 86) |
| Main Body (Yamamoto), Aleutians | left out by decision 0246; positions EP 5709 to 5711 on file | | | |

**Arithmetic only, Midway**, on the game's clock, toward Midway (PP 5100).

| Force | 700 nm | 500 nm | 300 nm | Rows and working |
| --- | --- | --- | --- | --- |
| Carrier force | between 2130, 3 June and 0010, 4 June | 1645, 4 June | 0105, 5 June | 784 nm at 1530, 3 June (EP 5700). At 14 kn (SF 12853) the 84 nm to 700 take 6.0 h; at the 9.7 kn made good between EP 5700 and the start of the run-in (218 nm in 22.5 h) they take 8.7 h. At 1400, 4 June the run-in began at 350 + 9 x 24 = 566 nm (EP 5701, 5702); 66 nm at 24 kn is 2.75 h. 50 nm at 24 kn after 2300, 4 June is 2.1 h |
| Transports | 0825, 4 June (the row) | 0707, 5 June | 0552, 6 June | 700 nm at 0825, 4 June (EE 7699); 200 nm at 8.8 kn is 22.7 h; 400 nm is 45.5 h. Arrival, 700 nm at 8.8 kn: 1555, 7 June. Planned landing 7 June (EE 18056) |
| Transports, back to Saipan | | | | 2,189 less 700 is 1,489 nm. At 8.8 kn that is 169.2 h, a sailing at 0713, 28 May on the game's clock. Bates's "2040, 27 May", read as Midway time, is 1940, 28 May: 156.75 h to the row of 3 June, 9.5 kn made good on a great circle |
| Close Support Group | 50 to 75 nm ahead of the transports' figures (SF 9296) | | | |
| Second Fleet main body | 0026, 5 June if at 28 kn before noon (no row) | 0734, 5 June, the same reading | about 1707, 5 June | 404 nm at 1100, 5 June (EP 5716, 5717); 200 at 2300, 5 June (EP 5715). Before 1100, 5 June the speed is not on file: the two earlier figures assume its 28 kn of noon held, which no row says |

### The ships that went home after the Coral Sea, May 1942

| Ship | Rows | What they say |
| --- | --- | --- |
| Shokaku | EE 2517 (Bates, disputed), EE 16537 (CINCPAC staff, 8 May), EE 16259 (9 May) | Left for Truk at 30 kn about 1300, 8 May; "route to TRUK for repairs"; CINCPAC sent four boats against her "before she reaches her repair yard". Her arrival anywhere in May: gap. Escorted to the rear by Ushio and Yugure (SF 3399) |
| Zuikaku | SF 3399, 3401; EE 2520 (note) | The Striking Force came south again on 9 to 10 May, joined at 1200 by CruDiv 6's first section, Yubari and Oite, retired at 1245, 10 May, and left the Coral Sea round San Cristobal on 11 May. Akebono and Ushio escorted Zuikaku 9 to 15 May. Her destination and arrival: gap |
| Myoko, Haguro | SF 12851, 12852; SF 3403, 3404 | Fuelled at sea at 01-50 S 156-40 E from 1400, 14 May; with Shigure, Shiratsuyu and Ariake covered the Ocean-Nauru force 13 to 16 May. Their return to Japan: gap. In the Second Fleet's main body at Midway (EF 5858, 5859, undated). Added to the Northern Force 13 June (SF 18051, 18052) |
| Shigure, Shiratsuyu, Ariake | SF 3403, 3404, 14471 | As above; Ariake and Shigure escorted Toho Maru back to Truk, 15 May |
| Akebono, Ushio, Yugure | SF 3399, 3401 | As above; after 15 May: gap |
| Toho Maru | SF 14471, 14472 | Took 8,200 t of oil from Nisshin Maru at Shortland 12 to 13 May; left Shortland 13 May; Truk 15 May |
| Sazanami | SF 3397 | Rescued 255 of Shoho's men; reached Yokosuka 18 May |
| Aoba, Kinugasa, Kako, Furutaka | PF 266, SF 3496 | First section refuelled at Shortland 9 May. Their diary for 13 to 31 May is missing (notes to SF 1112 to 1115). After 9 May: gap |
| Yubari | SF 3776 (note) | At Kieta, 13 May |
| Okinoshima | SF 3484; EE 16005, 2521, 16104 to 16107 | Left Rabaul 10 May leading the Ocean-Nauru force; sunk 11 May (JANAC, Bates) or 12 May (combinedfleet) |
| Tsugaru | SF 3775, 14600, PF 282 | Convoy dissolved 9 May, Rabaul 1459; took 401 t from Iro at Rabaul, 11 May |
| Hoyo Maru, Iro | SF 3509, 14600 | Hoyo Maru left Shortland 11 May; Iro left Shortland 10 May, at Rabaul 11 May |
| Asanagi | SF 3426 | Escorted Kashima from Rabaul via Kavieng to Truk, 13 to 16 May |

No row on file gives a day of docking, repair or return to service in May or June for Shokaku or Zuikaku, nor the replenishment of Zuikaku's air group (the only rows, AU 367 to 389, are of the losses, from 7 May, low).

### Enterprise and Hornet, 25 April to 30 May

Every row found (one reader's sweep, spot-checked against the files):

| Date as stated | Row | What |
| --- | --- | --- |
| 25 April | PA 18001 (note) | The Doolittle raid force returned to Pearl Harbor |
| 25 April | EE 16525 | CINCPAC summary on sampans as lookouts, relating to TF 16's approach |
| 25 April to 2 May | SF 18103, 18104 (Fanning), 18135 (Salt Lake City), 18118, 18098, 18107 (Pensacola) | Yard work at Pearl Harbor: Fanning left the yard 27 April, Pensacola 2 May |
| 29 April | PF 248 | Salt Lake City took 452,802 gal of fuel oil at Pearl Harbor |
| 1 May | note to SF 18128 | Enterprise and Hornet "Effective", Central Pacific Area, no position |
| 8 May | SF 3342 | Monaghan "went on to Noumea, rejoined TF 16, Pearl Harbor 26 May" |
| 8 to 11 May | SF 3392 | Tippecanoe "joined TF 16 for a time"; Noumea 11 May |
| 12 May | EE 18177 | King's concern for TF 16, then within reach of Inouye's air patrols (low) |
| 15 May | EE 16915 | A Japanese flying boat "spots ENTERPRISE and HORNET off the Solomon Islands" |
| 16 May | SF 14389, 14390 | Platte, Cimarron with Monaghan and Hughes ordered from Noumea toward "Point Acorn", undefined in the text |
| 19 May | PF 241 | Salt Lake City fuelled from HMS Bishop Dale at Noumea; the force is not named |
| 26 May | EE 18092 | The two carriers arrived at Pearl Harbor (low) |
| 28 May | SF 8869, 8876, 8902, 8905, 8906, 8913; EE 18088 | TF 16 sailed. Vincennes "on the 29th" (SF 8898) disputes it |
| 28 May to 4 June | AU 12638 to 12641 | Hornet's group: 27 VF, 35 VSB, 15 VTB |
| night of 29 to 30 May | EE 16197 | TF 16 crossed the OTSU line |

Not found: the sailing from Pearl Harbor at the end of April, any position of TF 16 from 25 April to 28 May beside the Japanese sighting of 15 May, the recall to Pearl Harbor, and the movements of Northampton, Balch, Benham, Conyngham, Worden and Sabine in the window.

### Midway's garrison and aircraft, 1 May to 4 June

By date as stated; Midway local unless said. One reader's sweep, spot-checked.

| Date | Rows | What |
| --- | --- | --- |
| 1 May to 3 June | LU 6904 | Mines laid in May: 380 controlled mines off Sand Island, anti-personnel mines, 1,500 anti-tank mines |
| 2 May | locator of LU 6911, notes to LU 18098 and 6910 | Nimitz's inspection; no row of its own |
| 5 May | LU 6910, 6912 | CINCPAC asks for twelve 90 mm guns and 455 Marines; twelve 20 mm planned (Bates) |
| 7 May | PF 14392 | The island's list of supplies submitted |
| 12 to 26 May | LU 6911 | Three 3-inch batteries (12 guns), a 37 mm battery (8), a 20 mm battery: 18 guns (Heinl) against 12 (Bates) |
| 12 May to 3 June | LU 6925 | Two raider companies and five light tanks to join the reserve (a plan) |
| 16 May | LU 6932 | 54 men arrived on Sirius and Chandler (low) |
| 22, 23 May | AU 12666, 12667 | VP-44: 6 PBY-5A, then 6 more |
| 22 May, 0900 | PF 6011 (low, disputed), 14379 to 14381 | Demolition explosion destroyed about 375,000 gal (diary) or almost 400,000 (Graybook) of avgas |
| 23 May | EE 1183, 2287, 2288 | Search plan, 24 PBY recommended |
| 25 May, 0800 | EE 18086; LU 6914, 6917, 6922, 6923; PF 6019 | Raider companies C and D and the 37 mm battery by St. Louis; 9 officers and 270 men (LU 6919, 6920) |
| 26 May, 1815 | EE 18087; AU 5790 to 5792; LU 6915, 6926; PF 14387 | Kitty Hawk and Gwin: the 3-inch group, five tanks, and 19 SBD and 7 F4F (diary) or 16 SBD-2 and 7 F4F-3 (Heinl), disputed |
| 26 May | LU 6901, 6902, 6907; PF 6024 to 6026 | CINCPAC's estimate: 2,178 Marines (1,899 of the defence battalion, 279 raiders); 16 PBY and 54 Marine aircraft |
| 26 May | PF 6029 | Nimitz: Midway could support an air force "about the size of a carrier group" |
| 26 May | LU 6933 | General Tinker by B-17 |
| 25 May to 3 June | PF 12800 (disputed), 12801; LU 12812 to 12815 (low) | 2,138 Marines and 1,494 airmen and service troops, a blog |
| 29 May | AU 12652 to 12655 | VMSB-241: 19 SBD-2, 11 SB2U-3; VMF-221: 21 F2A-3, 6 F4F-3 and one out of commission |
| 29 May, 1430 and 1400 | AU 5793, 5794 | Eight PBY-5 of VP-23; four of VP-11 |
| 29 May | AU 5815, 5817 | Four B-26 |
| 29 May, 1000 | PF 6022, 6023 | Eleven PT boats |
| 30 and 31 May | EE 2299, 2300; AU 5809 to 5814; AU 12688, 12689 | B-17s: 6 then 9 (Craven and Cate) or 7 then 9 (MAG-22), not reconciled |
| 31 May, 0000 | AU 5758 | 109 aircraft (12 PBY-5, 12 PBY-5A, 17 B-17, 4 B-26, 19 SBD-2, 17 SB2U-3, 21 F2A-3, 7 F4F-3); 111 at 2400 |
| 31 May | AU 12656 to 12661; PF 18058 | 17 B-17, 16 PBY-5A, 19 SBD-2, 12 SB2U-3 (+5 out), 21 F2A-3, 6 F4F-3 (+1 out); "107 aircraft" (Hough) |
| 3 June, 2400 | AU 5748 to 5757 | 21 F2A-3, 7 F4F-3, 19 SBD-2, 17 SB2U-3, 14 PBY-5, 16 PBY-5A, 17 B-17, 4 B-26, 6 TBF-1; 121 in all |
| 4 June | AU 5801 to 5803 | VT-8's six TBF-1 |

Not found: the 6th Defense Battalion's own arrival, any arrival of VMF-221 or VMSB-241 before 26 May, Midway's aircraft on 1 May, and VP-24 and VP-51 before 4 June (AU 12675 to 12683, low).

## 4. The bases

Hexes from `data/map/papua_to_midway_located.csv`, kinds from `data/map/papua_to_midway.csv` (land 80 per cent or more; coast 1 to 79, or a hex with a land point rounded to 0, or a marked place; deep sea none). Checked against both files.

| Base | Rows of position and their hexes | Kind |
| --- | --- | --- |
| Pearl Harbor | PP 5128 (H.O. 184, the seaplane anchorage) in (52,-31); PP 5130 and 5138 in (53,-31) | (52,-31) deep sea; (53,-31) coast, 32 per cent. The three rows are disagreement 18 of the outside pass |
| Midway | PP 5100 to 5105 and 5114, all (31,-41) | coast, 0 per cent, marked land |
| Port Moresby | PP 39, 40: (-51,23) | coast, 10 |
| Noumea | PP 16, 17, 5156, 5167: (-33,44) | coast, 43 |
| Efate | PP 36 to 38, 5158, 5168: (-27,36) | coast, 13 |
| Townsville | PP 98 (Wikidata, low): (-59,40) | **land, 95** |
| Rabaul | PP 1, 2, 49, 50: (-39,14); PP 3: (-39,13) | (-39,14) coast, 46, Rabaul's anchorage hex; (-39,13) coast, 2 |
| Truk | PP 46, 5119, 5148: (-29,-7); PP 47 (low, alternative): (-30,-6) | coast, 0 (land points, rounded down) |
| Lae | PP 44 (Wikidata, low): (-49,18) | **land, 87** |
| Wake | PP 5107, 5116: (2,-26) | coast, 0, marked land |
| Kwajalein | PP 5120, 5143, 5146: (-6,-8) | **deep sea**, not marked. Every hex within two is deep sea |
| Tulagi | PP 4, 5, 71: (-32,22) | coast, 21 |

**Lae and Townsville, the coast hexes beside them** (distance from the row's position to the hex's centre, worked by a reader with the map's projection and checked to reproduce every line of the located file):

| Place | Coast hexes in the first ring | In the second ring | Nearest deep sea |
| --- | --- | --- | --- |
| Lae, PP 44 | (-48,18) 34 per cent, 29.3 nm; (-49,19) 65, 41.2 | (-48,16) 27, 64.7; (-47,17) 30, 56.8; (-47,16) 6, 69.9; (-47,18) 0, 69.0; (-49,16) 75, 81.7; (-51,20) 73, 90.7 | (-48,19), 63.2 |
| Townsville, PP 98 | (-58,39) 2 per cent, 24.0 nm; (-59,39) 54, 34.1; (-58,40) 58, 35.6 | (-59,38) 69, 72.6; (-57,40) 1, 74.0 | (-58,38), 55.6 |

For Kwajalein no coast or land hex lies within two of (-6,-8). For Pearl Harbor's row 5128, the coast hexes nearest are (51,-31) 2 per cent at 29.3 nm, (52,-32) 5 per cent at 45.0 and (53,-31) 32 per cent at 53.3.

**What decision 0242 says of it** (read by the reader): rule 9, "A port whose hex is land (Brisbane, on the trial) is not settled here. The record that plans the first scenario on the map says which coast hex stands for it." Rule 7, a place too small for the sampling is marked by "a line of the frame file citing the place's row of `data/oob/place_positions.csv`". The marks on the map today are Midway, Wake, Eniwetok, Johnston, Palmyra, Canton, Wotje and Maloelap (the map's header); Kwajalein is not among them, so a mark for it is a change to the map.

**Facts of stock, airfield and port, April to June 1942.** The reader found 167 rows of `place_facts.csv` for these places in the window or undated; the ones that bear on a base's figures:

| Base | Rows |
| --- | --- |
| Pearl Harbor | Storage and issue point for most Pacific stores and fuel (PF 14396, unconfirmed); Navy yard repair takes a ship out "for a considerable period" (PF 117); Salt Lake City fuelled from the dock 29 April (PF 248); tankers on the West Coast run (PF 14397). No stock in tons, no runway, no drydock row in the window |
| Midway | No stock in tons. Heavily stocked with bombs (PF 6008) and drummed avgas (PF 6007); avgas on hand 543,000 gal, 6 to 7 days, on 3 June (PF 14379); 65,000 gal a day on 31 May (PF 14378); the explosion of 22 May (above). Eastern Island: three runways of 990.6, 1,371.6 and 1,615.44 m (PF 6000 to 6005). Sand Island seaplane base (PF 6009). Port: Brooks Channel the only entrance in use (PF 6020); ships up to a heavy cruiser can enter "with extreme caution" (PF 14390); few ships could unload heavy cargo there (PF 14388). Nimitz's "about the size of a carrier group" (PF 6029) |
| Port Moresby | Fields small, insufficient dispersal (PF 953); three fields (PF 955, low); B-17 and B-26 could take off with full load but it was unsafe except as a staging base (PF 954); 50 aircraft on 1 May (PF 958, Bates), 19 on 7 May (959, 960), 2 (961). Supply across the Gulf of Papua, port facilities inadequate (PF 14357); convoy ZK.8 with 4,735 men of the 14th Brigade, 18 to 31 May (PF 14371); raids (PF 14374). No stock in tons |
| Noumea | Airfield 27 February (PF 90, low); one runway (PF 109, low, disputed) or two (PF 110); 1,524 m (PF 111); ARD-2 floating dock, 3,500 t, destroyers and smaller (PF 93, dated 1942 on); developed slowly, Auckland preferred until early summer 1942 (PF 14412, 14413); fuel depot of 370,000 bbl only by late 1942 (PF 258). No stock in tons in the window |
| Efate | Airfield 8 May (PF 9) or in use from 28 May (PF 18021, 18076), disagreement 10 of the outside pass; runway 609.6 m on 4 to 5 May, 1,828.8 m from 8 May (PF 13, 14); seaplane ramps and PBYs from 1 June (PF 18); 947 men on 30 April to 1 May (PF 12); cargo lightered, no storage (PF 223, 14442) |
| Townsville | Principal transshipment point to New Guinea (PF 14358, 14361). No runway, port, stock or fuel row |
| Rabaul | Lakunai, 1,432.6 m (PF 135, 136); Vunakanau opened 23 January (PF 149); aircraft fuelled from drums (PF 14345, low); Tsugaru fuelled alongside Iro 11 May (PF 282); headquarters for air operations (PF 14349). No stock row |
| Truk | Akashi, the repair ship, at Truk from 4 June (PF 177); her capacity "40% of the Combined Fleet's repairs" (PF 171); a fleet base from July 1942 (PF 18049). No runway, fuel or stock row |
| Lae | Taijun Maru sunk at Lae 11 April (PF 14326). No base row |
| Wake | One runway, seaplane handling, no ship base (PF 14100, 14101, Bates); Chitose Air Group's land attack planes on 31 May (PF 14102); supplied from Kwajalein (PF 14399, 14401); food for six months (PF 14402, low). Undated runways of 1,676.4, 1,484.4, 512.1 m (PF 14109 to 14111) |
| Kwajalein | Headquarters of the 6th Base Force and 6th Fleet, Roi the base of the 22nd Air Flotilla (PF 14410); a 40 t crane at Roi (PF 14400) |
| Tulagi | Japanese seaplane base from 3 May (PF 187). Everything else is from August on |

**What the battle scenarios give these bases today** (the reader's reading of the files, lines as cited): `base_coral_sea.toml` lines 98 to 121: Port Moresby, Allied, `supply_t = 450`, a placeholder (30 days for 3,000 men); Rabaul, Japanese, `supply_t = 10000`, `fuel_t = 50000`, `aircraft_repairs_per_day = 4`, the 39 days' placeholders. `base_midway.toml` lines 201 to 232: Midway, `supply_t = 4000` (placeholder, decision 0198, rule 94) and 4 aircraft repaired a day (placeholder); Wake, `supply_t = 100`, `airfield = false`. The two oiler files add no base. No file gives any base a port size (the map gives every hex 0 and a scenario cannot set one: `docs/rules/02-movement-fuel-and-cargo.md`, "Port size"), an anti-aircraft figure, a supply line, a yard passage, ship repair points or a home port. These hexes are of the other two maps and do not carry over.

**Yards and supply lines in the rules:** a base with `yard_passage_days` is a port for the yard (`docs/rules/04-surface-combat-and-damage.md`, "The yard"); a `[[supply_line]]` brings supply and fuel from off the map that nothing can find or cut (`docs/rules/02-movement-fuel-and-cargo.md`, decision 0196).

## 5. What is not derived and would be needed

**What `oob-derive` requires** (checked in `crates/oob-derive/src`): a ship's class must be of a type in `KIND_FOR_TYPE` (`derive.rs`): heavy cruiser, light cruiser, destroyer, battleship, carrier, light carrier, oiler. An aircraft type's role must be one of eight in `ROLE_FOR_FACTS_ROLE` (`aircraft.rs`): fighter, dive bomber, torpedo bomber, heavy bomber, land attack bomber, patrol flying boat, floatplane reconnaissance, patrol amphibian. Beyond those, per the reader: a warship needs readable `endurance_speed_kn`, `max_speed_kn`, `fuel_capacity_lt`, `endurance_nm`, `displacement_standard_lt`, its fits for guns and tubes unless its surface weapons are not modelled; an aircraft type needs a strike radius (a `combat_radius_nm` row, a third of `range_normal_nm`, or a named row), a load fit for a bomber, and a readable yes or no for `pilot_armour` and `self_sealing_tanks`.

### The Tulagi force (EF 376 to 380)

| Ship | Class on file | Verdict, mechanical |
| --- | --- | --- |
| Okinoshima | `jp-okinoshima-class` (ship_classes 1069), type **minelayer** | **No.** The type has no kind in `oob-derive` (a change to the tool, not only to data). Rows present: top speed 20 (SCF 2506), endurance 9,000 nm at 10 kn (2507, 2508), all preferred; displacement 4,400, 4,290, 4,331 all disputed (2498 to 2500). Missing: fuel, every fit (no gun or tube row for class or ship), rounds. No `gaps.csv` line names her |
| Kikuzuki, Yuzuki | Mutsuki class, derived as 5036 in the Midway list | Yes with surface weapons not modelled; with them modelled, no: rounds a gun (gaps.csv 1538, 1634, 1960) and a practical rate of fire are missing |
| Tama Maru | none | No: no class and no figure rows; SF 3485, 3486 (her fate) only |
| Azumayama Maru | none | No: no class; SF 3760 only. She is also listed with the Port Moresby transports (EF 395, disputed) |

The men: the 3rd Kure SNLF landed at Tulagi from Okinoshima (LU 46); its Tulagi group 400 men, Wikipedia, "a lead only" (LU 1831, low). The number embarked from a good source is gaps.csv 1610.

### Allied aircraft on land in May 1942

The table of 1 May (Bates, and others; AU 600 to 689):

| Unit | Where, 1 May | Type as the row names it | Rows |
| --- | --- | --- | --- |
| 8th Fighter Group | Townsville 50, Port Moresby 50 | 100 P-39; `p-39d` is the lead's reading | AU 676 to 678 |
| 75 Squadron RAAF | Port Moresby from 21 March | Kittyhawk; `p-40e` is Pacific Wrecks' (low) | AU 650 to 657, 18000; 2 serviceable 9 May (18004, low) |
| 32 Squadron RAAF | Port Moresby | Hudson: 1 on 31 March; 4 "Hudsons on armed reconnaissance" 7 May (low) | AU 658 to 660 |
| 8th Bombardment Squadron | Port Moresby | 19 A-24 on stand-by 7 to 8 May | AU 663 to 666, 18002 |
| 3rd Bombardment Group | Charters Towers | 19 B-25, 19 A-24 (disputed), 14 A-20 | AU 667 to 669 |
| 22nd Bombardment Group | Townsville area | 80 B-26, 12 B-25 | AU 670, 671, 18003 |
| 19th Bombardment Group | Cloncurry | 48 B-17; 6 operational 2 April, 17 at most in May to June | AU 672 to 674 |
| 435th Bombardment Squadron | Townsville | B-17s staged to Kavieng | AU 675, 18001 |
| 35th Fighter Group | Sydney | 100 P-39 | AU 679 |
| 49th Fighter Group | Darwin | 90 P-40 | AU 620 |
| 11 and 20 Squadrons RAAF | | `pby-5` (low) | AU 661, 662 |
| RAAF Catalinas at Tulagi | Tulagi, withdrawn 2 May | 6 PBY-5 (low) or 3 (disputed) | AU 621, 622 |

| Type | Derived where | Verdict for a list of May, mechanical |
| --- | --- | --- |
| B-17E | 5107 (Midway list) | derivable; whether the 19th Group's B-17s were the E is not stated by AU 672 (gap) |
| PBY-5, PBY-5A | 5114, 5113 (Midway list) | derived, each by exceptions |
| F2A-3, SB2U-3, SBD-2, F4F-3 | 5102, 5105, 5104, 5101 | derived |
| TBF-1 | 2002 (Eastern Solomons list) | its torpedo cannot be read on a Midway date without changing that list's sources (header of `midway.toml`) |
| P-39D | none | No: `range_normal_nm` 304 only (AT 196, low); no armour or tank row |
| P-400 | none | No: no row of radius, armour or tanks (gaps.csv 36) |
| P-40E | none | No: no figure rows |
| A-24 | none | No: no figure rows and no bomb fit |
| B-26 | none | No: role `medium_bomber` has no role in the tool (decision 0029); radius rows disputed (AT 12016, 12017); armour and tanks low (5756, 5757, 12014, 12015) |
| B-25, A-20, Hudson | none | No: roles `medium_bomber`, `light_bomber`, `patrol_bomber` have no role in the tool, and no figure rows |

### Japanese flying boats and floatplanes, May 1942

| Unit | Where and when | Type | Rows |
| --- | --- | --- | --- |
| Yokohama Air Group | Rabaul 3, Shortland 3, Tulagi 6 on 4 May (Bates); "at least 12 flying boats at Lae" (disputed); 12 H6K (Wikipedia, low) | `h6k4`, sub-type not stated (AU 507, low); also 12 A6M2-N from 1 April (AU 189, low) | AU 501 to 507, 684, 685, 188 |
| 25th Air Flotilla | Rabaul, 25 April | 14 flying boats among 70 | AU 509 |
| Support Force seaplanes (Kamikawa Maru, Hijirikawa Maru) | Deboyne 5 to 6 May, Tulagi | 12, types not given; `f1m2` and `e8n2` are the lead's readings (low) | AU 680 to 682, 686 to 689 |

| Type | Verdict, mechanical |
| --- | --- |
| H6K4 | No, unless by exceptions: range 2,590 (AT 425), armour "no" (480, 481), tanks "no" (482, 483) are all low and unconfirmed; no radius row. A patrol needs no load |
| F1M2 | No: role `floatplane_observation` has no role in the tool; ranges disputed (AT 133, 506, 505, 513); armour and tanks "no" preferred (510, 511) |
| E8N2 | No: ranges disputed and low (5819, 12217 to 12219); no armour or tank row (gaps.csv 536, 1892, 1917, 1918) |
| E7K2 | No: no figure rows; no May unit row |
| A6M2-N | No: role `floatplane_fighter` has no role; ranges low (AT 44, 45); no armour or tank row |
| E13A1 | derived (2006, 5111); no unit row places one at Tulagi, Deboyne, Rabaul or Shortland in May |

The tenders Kamikawa Maru and Hijirikawa Maru have no class on file (ships.csv 1216, 1217), and the type `seaplane_carrier` of other classes has no kind in the tool.

## 6. Yorktown at the yard

### What the rows say she took on 8 May 1942

- **One bomb hit** (EO 4256, ONI, high): it struck the flight deck forward of No. 2 elevator and burst in the aviation store room; 37 killed outright (EO 4257). Bates's summary of Allied damage does not list Yorktown as damaged (note to EO 4256).
- **Fires:** minor fires in the aviation store room and a small paint fire in the hangar, put out by hoses and sprinklers (EO 15347, unconfirmed); her captain's praise of damage control (EO 15371).
- **Speed:** "Damage had reduced the Yorktown's maximum speed to 30 knots" (EO 4250, ONI high; Bates agrees).
- **Radar:** the CXAM out of action from about 1131 (FIT 1219).
- **Near misses on Yorktown on 8 May: gap.** No row on file counts them; near-miss rows exist for Shokaku (EO 4219), Lexington (SF 3603) and Neosho (EO 4258).
- **At Pearl Harbor:** arrived 27 May and sailed 30 May "after repairs" (EE 18089, low, a photograph caption and the page's narrative); TF 16 left on 28 May while "the damaged Yorktown was receiving urgent repairs" (EE 18088, low).

### In the engine's terms

A bomb hit is worked by `docs/rules/05-air-operations.md`, "The attack on a ship", and chapter 4, "Where a hit lands":

- **Damage points:** 100 x the attacking type's `attack_damage` / the target's toughness, cut to the engine's six decimal places (`damage_per_hit`, `crates/sim-core/src/damage.rs`). The D3A1's is 41.666666 (type 4103), Yorktown's toughness 792 (class 4001): **5.260942 points.** A B5N2 torpedo (81.64) would be 10.308080.
- **Track:** flotation with chance 0.75, fire otherwise (`surface_combat.toml: gun_hit_flotation`). A torpedo is always flotation.
- **System:** chance min(1, 5.260942 x 0.06) = 0.315656 (`system_hit_chance_per_point`), shared by `air_combat.toml`'s `[bomb_system_hit]`: flight deck 0.5, propulsion 0.2, fire control 0.1, main battery 0.2. Yorktown's class has no main guns in either list (surface weapons not modelled), so fire control and main battery are systems she lacks: a hit there changes nothing. So per bomb hit: flight deck degraded 0.157828, propulsion degraded 0.063131, no change 0.779041. One hit can only degrade a system; out needs a second hit on the same system.
- **What the engine cannot hold of the record:** a top speed of 30 kn. Degraded propulsion is half speed (`degraded_factor` 0.5), 16.25 kn of her 32.5; working propulsion is her full 32.5. Radar is never damaged (chapter 4, "What damage does afterwards"). A fire among her aircraft (decision 0212) adds no repair days and is out or has lost her by the time she reaches a yard.

### What the yard's figures make of each state

Days of repair = 2 x flotation + 5 x each system degraded + 30 x each system out, rounded up (`surface_combat.toml`, `docs/rules/04`, "The yard"); fire adds nothing. Days away = the port's `yard_passage_days`, which no scenario sets for Pearl Harbor today, plus the largest days of repair.

| State | Flotation | Systems | Days of repair |
| --- | --- | --- | --- |
| One bomb, fire track, no system | 0 | none | 0 (fire is mended forward where a base has repair points; the yard is not needed) |
| One bomb, fire track, a system degraded | 0 | 1 degraded | 5 |
| One bomb, flotation, no system | 5.260942 | none | 10.521884, so 11 |
| One bomb, flotation, deck or propulsion degraded | 5.260942 | 1 degraded | 15.521884, so 16 |
| Two bombs, both flotation | 10.521884 | none | 21.043768, so 22 |
| Two bombs, flotation, the same system hit twice | 10.521884 | 1 out | 51.043768, so 52 |
| One torpedo, no system | 10.308080 | none | 20.616160, so 21 |
| One torpedo, propulsion degraded | 10.308080 | 1 degraded | 25.616160, so 26 |

Forward repair mends flotation only below 10 points (`forward_repair_max_flotation`), so a single bomb on flotation (5.26) can be mended forward where a base has `ship_repair_points_per_day`; a torpedo hit (10.31) cannot.

Beside the record's three days at Pearl Harbor (EE 18089), each state with flotation damage gives more. One system out, which rule 15 names as keeping a carrier away for the game, cannot follow from one hit.

**What cannot be worked without a game:** how many hits of which weapon Yorktown takes in the Coral Sea scenario, their draws, and whether a fire among her aircraft is set. The Coral Sea's runs are on its own map and orders; their counts of hits on Yorktown are not in the reports read here. The table above is the range of states, not their odds in play.

## 7. Gaps, as questions for a researcher

Each is to be answered from primary or official sources, with page and clock. What is on file is said beside it.

1. **Task Force 16, 25 April to 26 May 1942.** On what date and hour, and on which clock, did Enterprise and Hornet sail from Pearl Harbor after the Doolittle raid, with which cruisers, destroyers and oilers? Where were they, by latitude and longitude, on each day from 1 to 26 May (war diaries, Halsey's report, CINCPAC Graybook)? When were they recalled, by which dispatch? On file: the return of 25 April in a note (PA 18001), a Japanese sighting off the Solomons on 15 May (EE 16915), the arrival at Pearl Harbor 26 May (EE 18092, low).
2. **Crace's Task Force 44 on 1 May.** Where were Australia and Hobart on 1 May 1942, and when and where did they join Chicago and Perkins? On file: the planned rejoin of 4 May (EP 561) and the junction of 5 May (EP 566, 567); Chicago at Noumea on 1 May (SF 18129).
3. **The Japanese positions on 1 May.** Where, by latitude and longitude, were the Striking Force, the Main Force, the Tulagi force and the Support Force on 1 May 1942 (JM-93 and the MO monographs, the Japanese tabular records, Bates's track chart)? On which date and hour, by which clock, did the Striking Force leave Truk and the Tulagi force leave Rabaul, and at what speed? On file: SF 3503 (Striking Force sortie 1 May, an oiler's record), EE 18116 (Main Force 30 April), SF 3406 (Tulagi force off Tulagi 2 May), EP 605 (630 nm north-west of Tulagi on 3 May).
4. **The carriers' passage home.** On what dates did Shokaku and Zuikaku reach Truk and Japan in May 1942, by which route, and when did each enter and leave a yard? When was Zuikaku's air group made up again, and to what strength? The same for Myoko and Haguro after 16 May, and when they sailed with the Second Fleet. On file: EE 2517, 16537, SF 3399, 3401, 12851, 12852; nothing of arrivals.
5. **The Second Fleet's main body before 4 June.** When and from where did Atago, Chokai, Myoko, Haguro, Kongo, Hiei, Zuiho and their destroyers sail for Midway, by which clock, and where were they each noon from 29 May to 3 June? On file: a sentence of JM-93 (0500, 29 May) seen and not keyed (note to EE 18058); positions from noon on 4 June (EP 5715 to 5718).
6. **The transports' sailing.** Did the Midway transports and the Close Support Group leave Saipan, Guam or both, at what hour and by which clock (Bates's "about 2040 May 27th" against JM-93's evening of 28 May)? Where were they each noon to 3 June? On file: SF 9296 to 9324, EE 18055, 18062, 18090; positions from 3 June.
7. **The clock of JM-93.** What offset is the "Central Pacific time" named in Imperial General Headquarters' order of 5 May 1942, and on which clock are the monograph's dated movements written? On file: the note to EE 18060.
8. **Hashirajima's position.** A latitude and longitude for the anchorage the carriers left on 27 May. On file: none.
9. **The Tulagi force.** Which ships made up the Tulagi invasion force (Okinoshima, Kikuzuki, Yuzuki, Koei Maru, minesweepers and subchasers by name), how many men it landed, and the classes, displacements, speeds, fuel and guns of Okinoshima, Tama Maru, Azumayama Maru and any others? On file: EF 376 to 380; Okinoshima's speed and endurance (SCF 2506 to 2508), disputed displacements (2498 to 2500), no fuel or fit; 400 men from a low row (LU 1831).
10. **Okinoshima's guns and fuel.** Her guns by mount and calibre in May 1942, her mines, and her fuel in tons (the Japanese ship records, ONI 222-J). On file: none.
11. **Allied aircraft types at Port Moresby and Townsville.** Which marks flew there in May 1942 (P-39D or P-400; P-40E; A-24; B-26 or B-26A; B-25; B-17E or F; Hudson Mk), from the unit histories or Craven and Cate? On file: types inside `as_stated` only (AU 667 to 679).
12. **Their figures.** For each such mark, from the Army Air Forces' or the Navy's characteristics sheets of 1942: radius or range with a stated load, cruising speed, bomb load, pilot armour and self-sealing tanks. On file: the P-39D's range from one low row (AT 196); the B-26's disputed radius and low armour rows (AT 12014 to 12017); nothing for the P-40E, P-400, A-24, B-25, A-20 and Hudson.
13. **The H6K4 and the floatplanes.** The H6K4's range with its load, armour and tanks from an official or primary source (the Technical Air Intelligence reports, the Japanese manuals). Which floatplane types the Support Force's tenders carried at Deboyne and Tulagi in May 1942, how many of each, and their figures. On file: low rows of the H6K4 (AT 425, 480 to 483); 12 seaplanes "types not given" (AU 680).
14. **Midway on 1 May.** Midway's garrison, guns and aircraft on 1 May 1942 by unit, and the dates the 6th Defense Battalion, VMF-221 and VMSB-241 and their aircraft arrived. On file: rows from 5 May (LU 6910) and aircraft from 22 May (AU 12666).
15. **Midway's stock.** Tons of supply, ammunition and aviation fuel at Midway on 1 May and 3 June 1942. On file: gallons of avgas only (PF 14378, 14379), no tons.
16. **Yorktown's damage on 8 May.** Her war damage report or the Bureau of Ships' summary for the Coral Sea: near misses, flooding, fuel leaks, what reduced her to 30 kn, and the work done at Pearl Harbor from 27 to 30 May, with the dates she entered and left dry dock. On file: EO 4250, 4256, 4257, 15347, FIT 1219; EE 18089 (low).
17. **Pearl Harbor's yard.** What the Navy Yard could do in May and June 1942: dry docks, how many carriers at once, and the days a carrier's repair took (Lexington's and Saratoga's cases). On file: PF 117 only.
18. **Bases on 1 May.** Stock of fuel and supply in tons at Noumea, Efate, Port Moresby, Townsville, Rabaul, Truk, Lae, Wake and Kwajalein in May 1942; Truk's role as a fleet base in May (PF 18049 has July). On file: no tons for any of them.
19. **Japanese aircraft at Lae, Wake and Kwajalein in May 1942**, by unit, type and number. On file: Wake from 31 May (PF 14102 to 14107); Lae, the Tainan group's six fighters (the Coral Sea's header).
20. **Positions of three places.** An official position of Lae and Townsville harbours (the rows are Wikidata, low: PP 44, 98) and of Kwajalein's anchorage and Roi (PP 5120, 5143, 5146 differ).
</content>
</invoke>

## 8. Where the rows bear on the plan's rules 6 to 18

Facts only; the rulings are the architect's.

- **Rule 6.** Tokyo dates are the game's dates (2 h apart). But Bates's Midway volume converts Japanese times to Midway time, so a Japanese movement taken from it is a west-longitude date: the transports' "2040, 27 May" (SF 9300 to 9324) is 1940 on 28 May on the game's clock if read so, which agrees with JM-93's "evening of 28 May" (EE 18062). The `midway` engagement's zone in `engagements.csv` is 10 while most of its rows say +12; no row names Pearl Harbor's -10:30, and the carrier reports keep +10.
- **Rule 7.** The fourteen ships are confirmed, and their derived figures are the same in both lists. The one difference, the Myoko class's surface weapons, is each scenario's assumption, not a change between May and June.
- **Rule 11.** The carriers' rendezvous of 1 May is a row (EP 558, 559). Australia's and Hobart's position on 1 May is a gap. No row puts Enterprise and Hornet at sea out of Pearl Harbor on 1 May, or anywhere then.
- **Rule 13.** On 1 May the rows put only the invasion convoy at Rabaul. The Main Force left Truk on 30 April (EE 18116); the Tulagi force was off Tulagi on 2 May (SF 3406); the Striking Force's sortie from Truk on 1 May rests on one oiler's record (SF 3503). The Midway forces sailed from the Inland Sea and the Marianas; no row ties them to Truk.
- **Rule 14.** Shokaku was routed to Truk (EE 2517, 16537). Myoko and Haguro were covering the Ocean-Nauru force from 13 to 16 May and fuelled at sea on 14 May (SF 3403, 3404, 12851, 12852), so they were not homebound from 11 May. Sazanami went to Yokosuka (SF 3397). No row gives an arrival at Truk or in Japan for either carrier.
- **Rule 15.** On the yard's figures one bomb hit gives 0, 5, 11 or 16 days of repair; one system out needs two hits on one system. The record has Yorktown three days at Pearl Harbor (EE 18089, low). No scenario sets a yard passage for Pearl Harbor yet.
- **Rule 16.** Lae and Townsville are land hexes, as the plan says; their nearest coast hexes are (-48,18) at 29.3 nm and (-58,39) at 24.0 nm. Kwajalein is deep sea and not marked, so a land mark for it is a change to the map (decision 0242, rule 7). One of Pearl Harbor's three rows (PP 5128) falls in a deep-sea hex, the other two in coast hex (53,-31).
- **Rule 17.** Rows of base role exist for Pearl Harbor (PF 14396) and Noumea (PF 14412, 14413, the second saying Auckland was preferred until early summer 1942). Truk's row as a fleet base is from July 1942 (PF 18049).
- **Rule 8 and rule 18.** Okinoshima's class is of type minelayer, which `oob-derive` cannot derive; nor can it derive the medium bomber, light bomber, patrol bomber, observation floatplane or floatplane fighter roles. Those are changes to the tool, not only research. Every Allied type at Port Moresby and Townsville but the B-17 lacks figure rows; the H6K4 has only low rows.
