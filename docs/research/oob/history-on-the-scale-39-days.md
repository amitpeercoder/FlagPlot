# History on the objectives scale: the 39 days, 7 August to 14 September 1942

Status: a fact sheet for decision 0251, rule 8a ("History's line comes before the freeze"), and its "Research wanted", item 1. Gathered Nov 30, 2026, from the rows on file in `data/oob/`. It proposes no weight, level or figure and judges nothing. A dispute is shown as a range with each row. A missing fact is a named gap. No row was added and no data file changed. Nothing from `references/` was read, and no game, batch or baseline was read or cited: this is the record only. The scenario's ship list was read with `sim-cli resolve data/scenarios/07_full_slice.toml`, which prints the file and runs no game. Read against the rows by the architect on Nov 30, 2026, who worked section 7 again on the scale as the designer's second word of that day left it (every weight but men's doubled), added section 7e, and ruled on the three notes at the end; the rulings are in decision 0251, "History's line, read".

The scale is the one in decision 0251: rule 5 with rule 5a, the horizon of rule 4 (184 days), and rule 3 (a damaged ship is counted by the days she is away). The weights used below, as that record states them:

| Objective | Weight |
| --- | --- |
| `ships_sunk` | carrier 20, battleship 16, cruiser 8, destroyer 2, transport 4, auxiliary 2 |
| `ships_out_of_action` | half of sunk for a ship away the whole horizon: carrier 10, battleship 8, cruiser 4, destroyer 1, transport 2, auxiliary 1, times the days away (never more than 184) over 184 |
| `aircraft_destroyed` | 0.1 for one aircraft |
| `men_lost` | 1 for each 100 men |
| `base_held` | Lunga 20, Tulagi 10, for each side |
| `base_open` | Lunga 20, to the Allied side for the share of the 39 days it is open, to the Japanese side for the share it is shut |
| `cargo_landed` | 0.01 a ton at Lunga, the Allied side only |

How to read the citations, as in `history-on-the-scale.md`:

- `SF n` is `ship_facts.csv` row id n. `EO n` is `engagement_outcomes.csv`. `LUF n` is `land_unit_facts.csv`. `TLF n` is `troop_lift_facts.csv`. `PF n` is `place_facts.csv`. A gaps row is `gaps.csv` line n (the file has no ids).
- Each row's source, locator, confidence and standing are on the row. Where a row is weak (`low`, `unconfirmed`, `disputed`) this sheet says so.
- "Days away" is the date she was damaged to the date the rows give for her return, counted as `history-on-the-scale.md` counts them (the end date minus the start date), and cut at 184. Every count of days is mine unless a row's note gives it, and is marked.
- The window is 7 August to 14 September 1942, both days in: 39 days, game day 1 to game day 39. A night action is dated by the sources' own date.
- Where a row's measure runs past 14 September (the Rabaul air measures run to 17 September, the 1st Marine Division's Phase IV runs to 18 September) it is said, because the rows are not split at the 14th.

## 1. Every ship of the scenario's own list

The scenario holds 133 ships (36 real ships by id 1 to 36 and four destroyer-transport runners, 106, 107, 111 and 112, that carry real names; 93 invented). The kind is the engine's, from the class files the scenario loads. A real ship is read from her rows. The 93 invented ships have a "Placeholder" name and no historical counterpart is named for any of them, so no row can be set against them: each is "neither" and none can be counted sunk or damaged.

### 1a. Sunk in the window

| Id | Ship | Side | Kind | Date | Cause | Rows |
| --- | --- | --- | --- | --- | --- | --- |
| 33 | Ryujo | Japanese | carrier | 24 Aug 1942, about 1755 to 1800 Tokyo time | Bombs of Saratoga's air group and one torpedo. Hits are disputed: 4 bombs (EO 258, 259), 10 (EO 260, 668), or near misses only (EO 1176, 1177), and one torpedo (EO 262, 263, 967, 1177) | SF 524, 527; EO 273, 274, 666, 667, 969, 1175 |

No other ship of the scenario's own list is sunk in the window. The Allied ships of the list that were sunk were sunk later: Atlanta, Benham and Monssen on 13 to 15 November 1942 (SF 146, 149, 301, 303, 335, 339), Saratoga in 1946 (SF 163, 166). The Japanese ships of the list that were sunk were sunk later, from 11 October 1942 (Fubuki, SF 865, 866, 891, 892) to 1945.

### 1b. Damaged in the window

| Id | Ship | Side | Kind | Date damaged | Date the rows give for her return | Days away | Rows |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | USS Enterprise | Allied | carrier | 24 Aug (three bomb hits) | 16 Oct (left Pearl Harbor; she operated aircraft at reduced efficiency throughout) | **53** (24 Aug to 16 Oct, mine; no row disputes the two dates). The yard stay was 36 days by DANFS against "three weeks" by BuShips (EO 209, 210, both disputed; a different scope) | SF 613, 614, 615, 616, 617; EO 181 to 184, 206, 208, 209, 210 |
| 11 | USS Saratoga | Allied | carrier | 31 Aug (one torpedo from I-26; engines dead 0753) | 10 Nov (sailed from Pearl Harbor, SF 633, high). SF 1418 gives the month only (Nov). SF 1423 dates the damage 28 Aug, disagreeing with every other source | **71 to 74** (31 Aug to 10 Nov is 71; 28 Aug to 10 Nov is 74, mine). SF 633's own note says she reached Noumea on 5 Dec, 96 days from the torpedo (arrival in the theatre, not a return-to-service row; not used) | SF 163, 628, 629, 630, 631, 632, 633, 1410, 1411, 1416, 1417, 1418, 1423, 4024; EO 866 to 869, 15361, 16004 to 16031 |
| 19 | Shokaku | Japanese | carrier | 24 Aug (two near misses; "slight damage to the starboard side", six killed) | **Gap.** No repair row, no out-of-action row for August or September 1942 | **Gap** (see 8, item 1) | EO 280 (US claim, low), 281, 282, 283; SF 708 to 711 are Santa Cruz in October |
| 24 | Kumano | Japanese | cruiser | 24 Aug (port after propeller damaged, "cause unknown, not an enemy hit as written", best speed 31 kn). Again on 14 Sep (Tokyo clock): attacked by ten B-17s, "slight damage to a 25-mm AA mount" | **Gap.** No repair row | **Gap** (see 8, item 2) | EO 1187, 1188; SF 5511 |

Of these, Shokaku is the only ship with a later row that bounds her away time from above: she flew at Santa Cruz on 26 Oct (EO 1448, 1449), 63 days after 24 Aug (mine). It is a ceiling, not a count: no row says she was away at all. Kumano has no later row in the window's neighbourhood.

A ship damaged before the window and still away on 7 August: none of the scenario's real ships has such a row. Shokaku's repair at Kure from 16 June 1942 after the Coral Sea runs "over the next eleven days" (SF 18170, medium), so she is back before the window.

A ship damaged after the window and named so that she is not mistaken for one in it: North Carolina, torpedoed 15 Sep (SF 634, 1412, 1419; EO 874, 875, 5105 to 5107), away 63 days to 17 Nov (SF 637). One day outside the 39. Wasp was sunk the same day (SF 171, 174). Neither is counted.

### 1c. The 40 real ships, by id

Each is "neither" in the window unless 1a or 1b names her. A later fate is given only so that the row can be found.

| Id | Ship | Side | Kind | In the window | Rows |
| --- | --- | --- | --- | --- | --- |
| 1 | USS Enterprise | Allied | carrier | damaged, 53 days (1b) | above |
| 2 | USS North Carolina | Allied | battleship | neither. 24 Aug: no hits, near misses only, "undamaged". Torpedoed 15 Sep, outside | EO 245, 246, 662, 663; SF 634 |
| 3 | USS Portland | Allied | cruiser | neither (no damage row in the window; damaged 13 Nov) | SF 654 |
| 4 | USS Atlanta | Allied | cruiser | neither (sunk 13 Nov) | SF 146, 149 |
| 5 | USS Balch | Allied | destroyer | neither | SF 225 |
| 6 | USS Benham | Allied | destroyer | neither (sunk 15 Nov) | SF 301, 303 |
| 7 | USS Ellet | Allied | destroyer | neither | SF 307 to 309 |
| 8 | USS Maury | Allied | destroyer | neither | SF 319 |
| 9 | USS Grayson | Allied | destroyer | neither. Strafed 24 Aug, "undamaged" | EO 660, 661 |
| 10 | USS Monssen | Allied | destroyer | neither (lost 13 Nov) | SF 334, 335, 338, 339, 4702 |
| 11 | USS Saratoga | Allied | carrier | damaged, 71 to 74 days (1b) | above |
| 12 | USS New Orleans | Allied | cruiser | neither (damaged 30 Nov) | SF 697 |
| 13 | USS Minneapolis | Allied | cruiser | neither (damaged 30 Nov). She towed Saratoga on 31 Aug | SF 703; EO 868 |
| 14 | USS Farragut | Allied | destroyer | neither. No fate row on file under her key | none |
| 15 | USS Macdonough | Allied | destroyer | neither | SF 199 |
| 16 | USS Worden | Allied | destroyer | neither (wrecked 12 Jan 1943) | SF 203, 204 |
| 17 | USS Dale | Allied | destroyer | neither | SF 206 |
| 18 | USS Phelps | Allied | destroyer | neither | SF 221 |
| 19 | Shokaku | Japanese | carrier | damaged, days a gap (1b) | above |
| 20 | Zuikaku | Japanese | carrier | neither (no damage row in the window) | SF 591, 594 |
| 21 | Chikuma | Japanese | cruiser | neither (damaged 26 Oct) | SF 716 |
| 22 | Hiei | Japanese | battleship | neither (sunk 14 Nov) | SF 412, 415 |
| 23 | Kirishima | Japanese | battleship | neither. 24 Aug "neither damaged" | EO 1186; SF 466, 469 |
| 24 | Kumano | Japanese | cruiser | damaged, days a gap (1b) | above |
| 25 | Suzuya | Japanese | cruiser | neither. 14 Sep: ten B-17s, "no damage stated" | SF 5521 |
| 26 | Nagara | Japanese | cruiser | neither | SF 507, 510 |
| 27 | Akigumo | Japanese | destroyer | neither | SF 1, 2 |
| 28 | Kazagumo | Japanese | destroyer | neither | SF 448, 449 |
| 29 | Makigumo | Japanese | destroyer | neither (damaged 29 Nov) | SF 480, 481, 6329 |
| 30 | Yugumo | Japanese | destroyer | neither | SF 578, 581 |
| 31 | Akizuki | Japanese | destroyer | neither (damaged 25 Oct) | SF 742 to 744 |
| 32 | Hatsukaze | Japanese | destroyer | neither | SF 404, 405 |
| 33 | Ryujo | Japanese | carrier | sunk 24 Aug (1a) | above |
| 34 | Tone | Japanese | cruiser | neither. 24 Aug "undamaged" | EO 1178 |
| 35 | Amatsukaze | Japanese | destroyer | neither (damaged 13 Nov) | SF 5942, 5943 |
| 36 | Tokitsukaze | Japanese | destroyer | neither | SF 556, 557 |
| 106 | Fubuki (class of troop capacity 225) | Japanese | destroyer | neither (sunk 11 Oct) | SF 865, 866, 891, 892 |
| 107 | Shirayuki (225) | Japanese | destroyer | neither (damaged 2 Nov; sunk 3 Mar 1943) | SF 889, 890, 895, 6174 |
| 111 | Hatsuyuki (class of 150) | Japanese | destroyer | neither (damaged 1 Oct; sunk 17 Jul 1943) | SF 873, 874, 893, 6153 |
| 112 | Amagiri (150) | Japanese | destroyer | neither. No sunk or damage row on file under her key | none |

### 1d. The 93 invented ships, by id (all "neither", none can be set against a row)

| Ids | Name | Side | Engine kind |
| --- | --- | --- | --- |
| 37, 38 | Placeholder cargo ship 1, 2 | Allied | transport |
| 39 | Placeholder destroyer 1 | Allied | destroyer |
| 40, 41 | Placeholder cruiser A1, A2 | Japanese | cruiser |
| 42, 43 | Placeholder cruiser B1, B2 | Allied | cruiser |
| 44, 45 | Placeholder destroyer bystander; Placeholder dry destroyer | Allied | destroyer |
| 46, 47 | Placeholder cruiser C1, C2 | Japanese | cruiser |
| 48, 49 | Placeholder cruiser D1, D2 | Allied | cruiser |
| 50 | Placeholder cruiser E1 | Japanese | cruiser |
| 51 | Placeholder cruiser F1 | Allied | cruiser |
| 52 to 72 | Placeholder troop transport, Guadalcanal 1 to 21 | Allied | transport |
| 73 to 84 | Placeholder troop transport, Tulagi 1 to 12 | Allied | transport |
| 85 to 88 | Placeholder fast transport with cargo 1 to 4 | Allied | destroyer |
| 89, 90 | Placeholder cargo ship, run of 21 August 1, 2 | Allied | transport |
| 91 to 96 | Placeholder fast transport, crossings 1 to 6 | Allied | destroyer |
| 97, 98 | Placeholder fast transport, Parachutists 1, 2 | Allied | destroyer |
| 99 | Placeholder troop transport, Seabees 1 | Allied | transport |
| 100 to 105 | Placeholder fast transport with cargo, task force 30 (1) and 31 (1 to 5) | Japanese | destroyer |
| 108 to 110 | Placeholder fast transport with cargo, task force 32, 1 to 3 | Japanese | destroyer |
| 113 to 133 | Placeholder fast transport with cargo, task forces 33 (1 to 5), 34 (1), 35 (1 to 5), 36 (1, 2), 37 (1, 2), 38 (1 to 4), 39 (1, 2) | Japanese | destroyer |

### 1e. Ships sunk or damaged in the window that the scenario does not hold

These are not in any sum. The kind is the type the rows give; the scenario holds no ship of her name. Days away are counted as above and are mine.

Sunk:

| Ship | Side | Type | Date | Cause | Rows |
| --- | --- | --- | --- | --- | --- |
| HMAS Canberra | Allied | heavy cruiser | 9 Aug | Gunfire and disputed torpedo hits at Savo; scuttled | SF 424, 609, 421; EO 19 to 25, 33, 35 |
| USS Vincennes | Allied | heavy cruiser | 9 Aug | Gunfire and torpedoes at Savo | SF 118, 119, 124, 125; EO 58 to 68 |
| USS Quincy | Allied | heavy cruiser | 9 Aug | Gunfire and torpedoes at Savo | SF 108, 109, 114, 115; EO 69 to 81 |
| USS Astoria | Allied | heavy cruiser | 9 Aug | Gunfire at Savo, fires | SF 92, 97; EO 82 to 92 |
| USS Jarvis | Allied | destroyer | 9 Aug | Torpedo-damaged 8 Aug, sunk by aircraft (fate disputed) | SF 292, 293, 298, 299 |
| USS George F. Elliott | Allied | transport | 8 Aug (disputed) | A crashing aircraft; fires. DANFS says sunk the same day, the Combat Narrative says afloat after the torpedoes | SF 1929 to 1932, 1940 |
| USS Blue | Allied | destroyer | 23 Aug | Torpedoed 22 Aug by a destroyer; scuttled | SF 239, 240, 244, 245, 2094, 2095 |
| USS Colhoun | Allied | destroyer-transport | 30 Aug | Eighteen bombers | SF 19, 22, 2129, 2130 |
| USS Gregory | Allied | destroyer-transport | 5 Sep | Japanese destroyers | SF 27, 31, 2153 |
| USS Little | Allied | destroyer-transport | 5 Sep | Japanese destroyers | SF 36, 41, 2154 |
| Kako | Japanese | heavy cruiser | 10 Aug | Submarine S-44, outside the Savo action | SF 440, 443, 1414 |
| Kinryu Maru | Japanese | transport | 25 Aug | Marine SBD bomb; scuttled by torpedo | SF 451, 454, 2295 |
| Mutsuki | Japanese | destroyer | 25 Aug | B-17 bombs | SF 500, 2271, 2273 |
| Asagiri | Japanese | destroyer | 28 Aug | SBD bomb | SF 2310, 2311, 2312 |
| Yayoi | Japanese | destroyer | 10 to 11 Sep (as stated) | Aircraft | SF 570, 571 |

Two troop transports are named in the rows as sunk before their men landed, with no ship row: Seiyo Maru (EO 836) and Meiyo Maru (LUF 937).

Damaged:

| Ship | Side | Type | Date | Days away | Rows |
| --- | --- | --- | --- | --- | --- |
| USS Chicago | Allied | heavy cruiser | 9 Aug | 145 to 175 (back January 1943, month only) | SF 750 to 756 |
| USS Ralph Talbot | Allied | destroyer | 9 Aug | 94 (to 11 Nov) | SF 757 to 759 |
| USS Patterson | Allied | destroyer | 9 Aug | 0 found | SF 760; EO 792 |
| USS South Dakota | Allied | battleship | 6 Sep (grounding at Tongatabu) | 36 (to 12 Oct) | SF 643 to 646 |
| Chokai | Japanese | heavy cruiser | 9 Aug | 8 (to 17 Aug) | SF 761 to 763 |
| Aoba | Japanese | heavy cruiser | 9 Aug | 8, low, unconfirmed | SF 764 to 766 |
| Kinugasa | Japanese | heavy cruiser | 9 Aug | 8, low, unconfirmed | SF 767 to 769 |
| Tenryu, Yubari | Japanese | light cruisers | 9 Aug | 0 found | EO 782 to 784, 799, 800 |
| Hagikaze | Japanese | destroyer | 19 Aug | 20 (to 8 Sep, low, unconfirmed) | SF 747 to 749 |
| Chitose | Japanese | seaplane carrier | 24 Aug | 25 (to 18 Sep, SF 728, 622); 21 by SF 621 (14 Sep, low, disputed) | SF 618 to 622, 725 to 728 |
| Jintsu | Japanese | light cruiser | 25 Aug (24 Aug in SF 730, disputed) | 137 (to 9 Jan 1943, SF 733) | SF 623 to 627, 729 to 733 |
| Yugiri | Japanese | destroyer | 28 Aug | 140 (to 15 Jan 1943) | SF 734 to 737 |
| Shirakumo | Japanese | destroyer | 28 Aug | 33 (to 30 Sep, low, unconfirmed) | SF 738 to 741 |

Damaged or hurt with no days away on file, or not by the enemy: William Ward Burrows aground at Tulagi 29 Aug to 3 Sep (SF 2120, not by the enemy), Tsugaru attacked 3 to 4 Sep, no repair row (SF 2356), the oilers Shinkoku Maru and Nichiei Maru torpedoed 17 Aug, "light damage" (SF 14495, 14496), PB-35 (SF 2286). O'Brien was torpedoed 15 Sep, outside (SF 638, 642, 1421).

### 1f. Counts from 1a and 1b

| | Allied scores (Japanese ships) | Japanese scores (Allied ships) |
| --- | --- | --- |
| Sunk, scenario's list | Ryujo (carrier) | none |
| Damaged, days known | none | Enterprise 53 days; Saratoga 71 to 74 days |
| Damaged, days a gap | Shokaku, Kumano | none |

## 2. Men lost ashore, each side, in the window

Counted from the fights the rows name. "Lost" is read as the baseline's sentence in decision 0251 reads it for the Japanese side: killed, taken prisoner, and died of hunger or sickness. Men lost at sea in a sunk transport are not ashore and are listed apart at the end. Nothing here is a sum the rows themselves print for the window, except where said.

### 2a. Japanese men lost ashore

| Fight | Killed, low | Killed, high | Rows (the low and the high named) |
| --- | --- | --- | --- |
| Tulagi, Gavutu and Tanambogo, 7 to 9 Aug | 200 | 200 | EO 2231: "the remainder, about 200 men, were killed" (medium, American count). Local counts inside it: 26 (EO 2229), 42 (EO 2230, 2232). No larger row. See gap 5 |
| Matanikau, the brush patrol and the village raid, 19 Aug | 96 (31 + 65) | 99 (34 + 65) | Patrol: 31 (EO 1953, 1955), 34 (EO 1954). Village: 65 (EO 2132 to 2135) |
| Kokumbona operation, 27 to 28 Aug | 20 | 20 | EO 1882 ("only 20 enemy dead were counted") |
| The Tenaru (the Ilu), 21 Aug | 777 | 800 | 800 "nearly" or "close to" (EO 1927, 1928; EO 1920 and 1930 give casualties of almost 800 and 130 survivors, the Japanese side's own); 777 bodies counted (LUF 1200, low). Survivors "little more than 100" (LUF 270) or 128 (LUF 1199) |
| Tasimboko, 8 Sep | 27 | 27 | EO 2212, 2213, 2214, 1881 ("at least 27") |
| Edson's Ridge, 12 to 14 Sep | 633 | 800 | Low: 633 killed in the Japanese 17th Army's own count, 505 wounded (EO 2024, 2031; LUF 951, 1010 high). High: "more than 600" found on the ridge (EO 2023, 2026, 2030, 1874) plus "200-odd" in the other sector (EO 2027 to 2029, 1876), 800. A third estimate, 1,000 for each engagement (EO 1875). The 18th Division History's estimate of 2,000 killed or died of wounds (EO 2025, low, unattributed) and "about 830" lost (EO 4126, low) are outside this range and are in 2d below |
| **Killed, counted fights** | **1,753** | **1,946** | sum of the lines above |

A claim over the whole of Phase IV, 21 Aug to 18 Sep (four days past the window): "total enemy casualties for this phase at 3000", "definitely or probably destroyed", plus "some 200 prisoners (mostly Labor Battalion)" (EO 1886, medium, an American claim). With the two fights before 21 Aug (200 and 99), that is 3,299 killed as an outer high.

Taken prisoner:

| Fight | Low | High | Rows |
| --- | --- | --- | --- |
| Tulagi group | 3 | 23 | 23 (EO 2237, 2239) or "only three of the original garrison surrendered" (EO 2238, 8 Aug, an early count) |
| The Tenaru | 14 | 15 | EO 1931, 1933 (15); EO 1932 (14, twelve wounded) |
| Phase IV claim, 21 Aug to 18 Sep, including the Tenaru's | | about 200 | EO 1886. With the Tulagi group's 23, the outer high is 223 |

Totals: captured 17 low (3 + 14), 38 counted high (23 + 15), 223 outer high.

Missing: **no row** (Japanese rows hold killed, wounded and prisoners).

Died of hunger or sickness in the window: **no row.** The rows that mention it speak of the whole campaign: "of 21,500 casualties, 9,000 died of disease" by Japanese figures (LUF 178, 14926, 7 Aug 1942 to Feb 1943), "close to 25,000 lost, about half killed in action" (LUF 104), and "many died from hunger" at a bivouac on 5 to 6 Oct (LUF 188, low, outside). No row dates a Japanese death from hunger or sickness before 15 September. See gap 3.

Men lost, Japanese (killed plus captured), the three readings:

| Reading | Men | Points (1 for each 100) |
| --- | --- | --- |
| Low (counted low plus captured low) | 1,753 + 17 = **1,770** | 17.70 |
| Counted high (counted high plus captured counted high) | 1,946 + 38 = **1,984** | 19.84 |
| Outer high (the Phase IV claim, EO 1886, with the two earlier fights and the prisoners) | 3,299 + 223 = **3,522** | 35.22 |

Two rows read lower or higher than the lines above and are not used in the range, so that their effect can be seen:

- The Japanese 17th Army's estimate of its own losses "to the end of September", 18 Aug to 30 Sep, "about 1,200 men" (EO 1964; LUF 993, medium). It is lower than the Tenaru and the ridge alone on that side's own counts (800 and 633). If it stood in place of every fight after 18 Aug, with the 200 of the Tulagi group, men lost would be 1,400 killed plus 17 captured, 1,417, or 14.17 points.
- The 2,000 of EO 2025 for the ridge alone would add 1,200 to the counted high (12 points).

Men lost at sea in a sunk transport, not ashore and not counted: 60 to 62 troops in Asagiri on 28 Aug (EO 843, 844, low, disputed); 90 or 400 in the barges bombed on 4 to 5 Sep (EO 853, 854, LUF 923, 928, low, disputed); 414 men of the Sasebo 5th SNLF in Seiyo Maru (EO 836); "many" in Kinryu Maru, no count (EO 739, 740).

### 2b. Allied men lost ashore

| Fight | Low | High | Rows |
| --- | --- | --- | --- |
| Tulagi, Gavutu and Tanambogo, 7 to 9 Aug | 108 | 144 | 108 dead or missing (EO 2264, Miller); 144 dead and 194 wounded (EO 2265, 2267, Shaw, high). Pieces: 36 on Tulagi (EO 2263), 27 parachute dead (EO 2261, 32 in EO 2266) |
| The Goettge patrol, 12 Aug | 22 | 22 | 25 men, all but three killed (EO 2049, 2052; LUF 790) |
| Matanikau, 19 Aug (4 at the village and 3 with the patrol) | 7 | 7 | EO 2139 to 2142, 1956, 1957 |
| The Tenaru, 21 Aug | 34 | 44 | 34 (EO 1936, 1938, 1939), 35 (EO 1937), 44 (EO 4083, low). Parts: 25, 7 and 2 (EO 1940 to 1942) |
| Kokumbona operation, 27 to 28 Aug | 5 | 5 | EO 1882 |
| Tasimboko, 8 Sep | 2 | 2 | EO 1881, 2218 to 2220 |
| Edson's Ridge, 12 to 14 Sep | 40 | 68 | Raider and Parachute battalions: 31 killed, 9 missing (EO 1872, 2039, 2041; EO 2042, 2044), or 59 dead and 10 missing (EO 2040, Shaw). Added: 5th Marines 5 killed (EO 1877); the engineers 4 killed (EO 1879, 2038). Whether the 59 contains the 5 and the 4 is not stated. 12 killed on the night of 12 Sep alone (EO 4101, low) |
| Cresswell's patrol, 14 Sep | 1 | 1 | EO 1998 |
| **Killed, counted fights** | **219** | **293** | sum of the lines above |
| Missing, ridge | 9 | 10 | EO 2042 to 2044 |

A better row for 21 Aug to 18 Sep (four days past the window) than the sum of the fights: the 1st Marine Division's own table for Phase IV gives killed in action 147, died of wounds or other causes 12, missing 4, evacuated 397 (includes sick), total 560 (EO 1883, 1884, 1885, high). The named fights from 21 Aug to 14 Sep add to 82 to 120 killed (34 to 44, 5, 2, 40 to 68, 1) against the table's 147 killed: the fights leave at least 27 deaths of the division unplaced (patrols, shelling and bombing, 15 to 18 Sep). With the fights before 21 Aug (Tulagi group 108 to 144, Goettge 22, the 19 Aug raid 7: 137 to 173), the division's table gives **300 to 336** dead, died and missing for 7 Aug to 18 Sep. Marine aviation: 5 killed and 23 missing, 21 Aug to 18 Sep (EO 1887, 1888; counted among the aircrew, not here).

Men lost, Allied (killed plus missing, the ridge's missing added to the low): low 219 + 9 = **228**; high **336** (the division's table to 18 Sep, which contains its own missing).

Captured: **no row.** Died of sickness: **no row.** The sick are counted by admissions, not deaths: 900 for August and 907 for 1 to 18 September in the 1st Marine Division (LUF 420, 425); 8,580 for the whole operation to 10 December, many of them readmissions (LUF 421, 422). A campaign figure for American battle casualties to 10 December: 1,959 casualties to enemy action in the division (EO 1969). See gap 7.

## 3. The field at Lunga: days open and days shut

There is no daily series (gaps lines 589, 656, 663, 749, 752). The rows give three things: when it first took aircraft, the days it was shut by bombing, and one day it was "practically inoperative".

| Date | What | Rows |
| --- | --- | --- |
| 7 Aug | Captured. 2,600 ft of the strip built by the Japanese, a 196 ft gap in the middle | PF 60, 205, 207 |
| 10 Aug | Field "announced usable" by 36 fighters and 9 scout bombers; no ground crews present | PF 193, 51 |
| 12 Aug | First aircraft: a PBY landed, 2,800 ft operable. PF 52 (high) calls 12 Aug "date first usable" | PF 52, 69, 190, 210 |
| 17 Aug | Tulagi radio reported the field ready | PF 52, 190, 199 |
| 18 Aug | Completed (Hough, Miller; PF 62, 69, 212) or 19 Aug (PF 200, 213, Mersky and Zimmerman). Raid of 17 hits the same day, "a mess" | PF 62, 69, 200, 212, 213; EO 891 |
| 18 to 19 Aug | EO 891 (medium): "counting 18 to 19 Aug as closed"; repaired by 20 Aug | EO 891 |
| 20 Aug | The first fighter squadrons landed (31 aircraft, VMF-223 and VMSB-232) | PF 47, 53 |
| 8 Sep | "Airfield in bad condition following two days rain": limited, not closed (the row's note) | EO 1820 (low) |
| 9 Sep | "Practically inoperative" (Marston mat and gasoline short, crashes), not "closed" | EO 1341 (medium) |
| 9 Sep | Fighter One "placed in commission", a second strip | EO 1828 (high), 905 (low) |
| 10 Sep | 36 aircraft flyable (11 F4F, 22 SBD, 3 P-400) | EO 1342 to 1344 |
| 20 Aug to 30 Sep | Mud restricted operations; fighters flew only when dry. No day named | PF 70, 75 |
| Sep to Nov | The Seabees' claim: never out of operation more than four hours | PF 72; EO 892 (low) |

Days counted, 39 in all (7 Aug is day 1 and 14 Sep is day 39), mine:

| Reading | Opens | Shut days | Open days |
| --- | --- | --- | --- |
| Earliest, the field announced usable | 10 Aug | 3 (7, 8, 9 Aug) + 2 (18, 19 Aug, EO 891) = 5, and 9 Sep not shut because Fighter One was in commission | **34** |
| First aircraft | 12 Aug | 5 (7 to 11 Aug) + 2 = 7 | 32 |
| Complete | 20 Aug (the squadrons landed; 18 and 19 Aug already before it) | 13 (7 to 19 Aug) | 26. With 9 Sep counted shut, 25 |
| Latest, with 9 Sep shut | 20 Aug | 14 | **25** |

So the field was **open 25 to 34 of the 39 days and shut 5 to 14**. What is not resolved: the day it counts as open (10, 12, 17, 18, 19 or 20 Aug, five dates in the rows, none preferred), whether the days of rain from 6 to 8 Sep and the "practically inoperative" 9 Sep count as shut, and the days of mud that sources say grounded fighters and name none (gaps 656, 752). No row gives the field's state on 14 Sep.

## 4. Cargo landed at Lunga by the Allied side, in tons, in the window

| Date | What | Tons | Rows |
| --- | --- | --- | --- |
| 7 to 9 Aug | The landing. "Less than half" of the division's sixty days' supply and ten units of fire were landed; Fomalhaut left with 15 percent of her cargo discharged. **No tons** | gap | EO 900, 901, 4053 |
| 15 Aug | Four destroyer-transports off Kukum with aviation gasoline, oil and ammunition; each could take 30 tons | 120 | LUF 747; TLF 88, 391, 70; PF 14564 |
| 21 Aug | Three destroyer-transports with rations (3.5 days' supply). Landing place unclear: the journal has them at Ringbolt (Tulagi) at 1600 | 120 (Lunga or Tulagi) | EO 822, 1893, 1894, 904; LUF 749; TLF 656, 12859 |
| 21 to 22 Aug | "Over 2,000 tons of logistic support including 200 tons of rations": Alhena, Fomalhaut, McFarland and six APDs, at Guadalcanal and Tulagi | over 2,000 | LUF 748; TLF 60 (medium, unconfirmed) |
| 26 Aug | Fomalhaut's own report: "about 1500 tons or 3/4 cargo on board" discharged to CACTUS. Estimated 600 tons on hand | 1,500 | TLF 12869, 12870 |
| 30 Aug | Colhoun's 17 tons: unloaded at Kukum by 0930 (ONI) or still aboard when she sank (Miller) | 0 or 17 | EO 823, 824; LUF 750; TLF 399 |
| Aug (undated) | The river boat Lakatoi "loaded at Noumea with 400 tons of rations and ammunition". Loaded, not landed, and no date | 400, unplaced | TLF 12890 |
| 22 Aug to 14 Sep | Alhena (22 and 30 Aug), Fomalhaut (3 Sep), the run of 29 Aug, Burrows (60 percent unloaded, at Tulagi: EO 1895), Betelgeuse (200 Seabees, 1 Sep), Bellatrix and Fuller (7 and 14 Sep). **No tons** | gap | gaps lines 614, 652, 653, 1019; LUF 604; EO 1895 |
| 18 Sep | 1,012 tons of rations, 3,823 drums of fuel. After the window | outside | EO 831, 832; PF 14467 |

Range from the rows: **low 1,620** (the 120 of 15 Aug and Fomalhaut's 1,500, which is the only tonnage a ship's own report gives); **high 2,657** (the 120 of 15 Aug, "over 2,000" for 21 to 22 Aug, the 120 of 21 Aug if separate and at Lunga, Colhoun's 17, and Lakatoi's 400 if she landed). The high has no ceiling: "over 2,000" is a floor, and overlaps between the rows are not removed. The 21 to 22 Aug "over 2,000" may contain Fomalhaut's 1,500 and the 120; no row says. No row gives the tons of the 7 to 9 Aug landing, and none gives tons for the days of the gaps' lines.

Kukum, where the 15 August run landed, is on the Lunga perimeter and is read as Lunga. Japanese tons: **no row** (gaps lines 612, 661). The weight is the Allied side's only.

## 5. Aircraft lost for good, each side, every cause

The rows are by measure and by cause, not by every cause, and much is a gap (`history-on-the-scale.md`, parts 2 and 7). What the rows give:

| Where | Side | Count | What it counts | Rows |
| --- | --- | --- | --- | --- |
| 7 to 9 Aug, the carriers | Allied | 20 to 21 | Fighters lost by Task Force 61, "20 of their 99 fighters" (ONI) or "21 of 99 planes" (Zimmerman) | EO 4204, 4205 (disputed) |
| 24 Aug, Eastern Solomons | Allied | 20 to 21 | All seven causes, air groups 1 to 10, 25, 26 | EO 305, 306, 307, 700 (disputed) |
| 21 Aug to 17 Sep, Rabaul measures | Allied | 7 to 23 | Marine and Navy fighters lost to enemy aircraft. Low is August only; high adds September to the 17th (a ceiling, three days past the window) | EO 1263, 1269, 1285 |
| 21 Aug to 17 Sep | Allied | 2 to 3 | Aircraft destroyed on the ground (F4Fs, SBDs) | EO 1266, 1272, 1283, 1299, 1330 |
| 12 and 13 Sep | Allied | at least 4 | SBDs among the day totals (3 on the 12th, 1 on the 13th); the fighters in the same rows overlap the fighters above and are not added | EO 1854, 1859 |
| 24 Aug, Eastern Solomons | Japanese | 35 to 54 | All seven causes, including 4 lost with Ryujo, the carriers' air groups to 18:00. Floatplanes not counted | EO 291, 1172, 289, 270, 293, 974 (974 low, disputed; EO 974 gives 59 and 3 floatplanes) |
| 21 Aug to 17 Sep, Rabaul measures | Japanese | 12 | G4Ms shot down | EO 1048, 1060, 1020, 1024, 1095, 1101, 1034, 1109 |
| 21 Aug to 17 Sep | Japanese | 6 to 10 | Tainan and 6th Air Group fighters shot down; high adds 4 lost escorting a reconnaissance flight | EO 1202, 1216, 1140, 1231 |
| 21 Aug to 17 Sep | Japanese | 5 to 6 | Bombers wrecked in forced landings, reported, a floor | EO 988, 1049, 1061, 1090, 1110, 1102 |
| 7 Aug, Wasp's fighters | Japanese | 22 (an estimate) | 15 patrol and 7 fighter seaplanes "destroyed before they could take off": "an estimate of the report, not a count of Japanese losses" (the rows' note) | EO 4201, 4202 (medium, unconfirmed); not counted |

Range for the scale (counts of aircraft):

| Side | Low | High |
| --- | --- | --- |
| Allied aircraft lost (scored to the Japanese side) | **49** (20 + 20 + 7 + 2) | **72** (21 + 21 + 23 + 3 + 4) |
| Japanese aircraft lost (scored to the Allied side) | **58** (35 + 12 + 6 + 5) | **82** (54 + 12 + 10 + 6) |

What is missing, each a gap in section 8 (items 12 to 14): US losses by all causes in the Rabaul window, US bombers for most of it, US losses on the ground beyond 2 to 3 (gaps lines 579, 655, 1021), Japanese fighters lost to other causes, Japanese aircraft on the ground, the Japanese air losses of 7 to 20 August (the 7 and 8 Aug raids), Savo Island's air action (no measure), the floatplanes, and the 15 to 17 September days that sit inside the Rabaul rows.

## 6. Who held Lunga and Tulagi on 14 September

The Allied side held both.

| Place | Row | What it says |
| --- | --- | --- |
| Lunga (base 1) | LUF 475 | The 1st Marines ashore from 0930 on 7 Aug (Hough) |
| Lunga | LUF 689, 690 | 10,900 troops ashore on Guadalcanal by 8 to 9 Aug |
| Lunga | EO 2022 to 2024, 1872 to 1874 | The Japanese attack on the ridge, 12 to 14 Sep, was held; 633 to 800 Japanese killed |
| Lunga | EO 1881, 2212 | The Marine raid at Tasimboko, 8 Sep: 2 Marines and 27 Japanese killed |
| Tulagi (base 4) | LUF 778, 779 | 6,075 men on Tulagi by 8 to 9 Aug |
| Tulagi | EO 2229 to 2231, 2237 | The garrison of Tulagi, Gavutu and Tanambogo destroyed, 7 to 9 Aug |
| Tulagi | EO 1897 | 13 Sep: "estimated 45 days ration on hand", the Tulagi stock under the Allied command (the place is not named in the row, "most likely Tulagi's") |
| After the window | PF 14470; EO 1903 | End of September: 19,251 men on Guadalcanal and 3,260 on Tulagi; the 7th Marines landed on 18 Sep |

No row has the Japanese side holding any part of either place on 14 September. So each side's `base_held`: Allied Lunga 20 and Tulagi 10, Japanese 0 and 0.

## 7. The arithmetic

Each count times the weight, line by line, the Allied side first, as `objectives::score` works it: a ship's share of the horizon is her days away over 184, cut to six places, and then times her points; the field's points are times the days and then over 39, cut to six places. "Low" and "high" are the ends of the ranges above. Where a column has one figure the rows give no range. Sections 7a to 7d are on the scenario's own list of ships and the rows' whole range for the field; section 7e is the line as the architect ruled it is read.

### 7a. The Allied side (scores the Japanese losses)

| Objective | Count | Weight | Low | High |
| --- | --- | --- | --- | --- |
| `ships_sunk` | Ryujo, a carrier | 20 | 20.000000 | 20.000000 |
| `ships_out_of_action` | Shokaku, Kumano: days a gap, counted 0 | Shokaku 10 x days / 184, Kumano 4 x days / 184 | 0.000000 | 0.000000 |
| `aircraft_destroyed` | 58 to 82 Japanese aircraft | 0.1 | 5.800000 | 8.200000 |
| `cargo_landed` at Lunga | 1,620 to 2,657 tons | 0.01 | 16.200000 | 26.570000 |
| `base_open` at Lunga | 25 to 34 of 39 days | 20 x days / 39 | 12.820512 | 17.435897 |
| `base_held` | Lunga 20 and Tulagi 10 | | 30.000000 | 30.000000 |
| `men_lost`, Japanese | 1,770 to 3,522 | 1 for each 100 | 17.700000 | 35.220000 |
| **Total** | | | **102.520512** | **137.425897** |

With the counted high for men lost (1,984, 19.84) the high total is 122.045897.

### 7b. The Japanese side (scores the Allied losses)

| Objective | Count | Weight | Low | High |
| --- | --- | --- | --- | --- |
| `ships_sunk` | none of the scenario's list | | 0.000000 | 0.000000 |
| `ships_out_of_action`, Enterprise | carrier, 53 days: 53 / 184 = 0.288043, times 10 | | 2.880430 | 2.880430 |
| `ships_out_of_action`, Saratoga | carrier, 71 to 74 days: 0.385869 and 0.402173, times 10 | | 3.858690 | 4.021730 |
| `aircraft_destroyed` | 49 to 72 Allied aircraft | 0.1 | 4.900000 | 7.200000 |
| `cargo_landed` | none (the Allied side only) | | 0.000000 | 0.000000 |
| `base_open` at Lunga | shut 5 to 14 of 39 days | 20 x days / 39 | 2.564102 | 7.179487 |
| `base_held` | none | | 0.000000 | 0.000000 |
| `men_lost`, Allied | 228 to 336 | 1 for each 100 | 2.280000 | 3.360000 |
| **Total** | | | **16.483222** | **24.641647** |

The low and the high of `base_open` are one reading each: the Allied low (25 open days) goes with the Japanese high (14 shut), and the Allied high (34) with the Japanese low (5).

### 7c. The margin

The Allied margin is the Allied total minus the Japanese total, taken as a range across the two sides' ranges.

| | Allied | Japanese | Margin |
| --- | --- | --- | --- |
| Lowest (the Allied low against the Japanese high) | 102.520512 | 24.641647 | **77.878865** |
| Highest (the Allied high against the Japanese low) | 137.425897 | 16.483222 | **120.942675** |
| Highest, counted high for men lost | 122.045897 | 16.483222 | 105.562675 |

So history's line on the scale, for the scenario's own ships, is an Allied margin of **77.878865 to 120.942675**. At the levels of rule 7 (minor 20, major 40, decisive 60) both ends are above the decisive level.

### 7d. What the gaps would move, shown and not added

| Item | Effect on the side that scores it |
| --- | --- |
| Shokaku, per day away | 10 x 0.005434 = 0.054340 a day to the Allied side |
| Shokaku, if away to 26 Oct (63 days, the ceiling in 1b) | 10 x 0.342391 = 3.423910 to the Allied side |
| Kumano, per day away | 4 x 0.005434 = 0.021736 a day to the Allied side |
| The ridge's Japanese dead at 2,000 (EO 2025, low) in place of 800 | + 12.000000 to the Allied side |
| The 17th Army's 1,200 to the end of September (EO 1964) in place of the fights after 18 Aug | 14.17 in place of 17.70 at the low, 3.53 less to the Allied side |
| Japanese deaths from hunger or sickness in the window (no row) | 1 point to the Allied side for each 100, none counted |
| Colhoun's 17 tons | 0.17 to the Allied side |

### 7e. The line as the architect ruled it is read: the whole record's ships, and the field by the objective's own meaning

Added by the architect on Nov 30, 2026 (decision 0251, "History's line, read", rulings 1 and 3). Two things differ from 7a to 7c, and nothing else.

**The ships are the whole record's** (section 1e), each at the engine's kind. The scenario's invented ships stand where these ships stood, and a game can sink them, so a line of the list's 40 named ships alone would call a game that repeats Savo 32 points worse than history. The kinds, by the architect's ruling: a heavy or a light cruiser is the engine's cruiser; a destroyer-transport is a destroyer, as the scenario's own fast transports are; a seaplane carrier is an auxiliary. Left out: South Dakota's grounding and William Ward Burrows aground, which the enemy did not do and no game can; the ships with no days found. In a range: George F. Elliott (her loss is disputed, SF 1940), Yayoi (sunk off Vakuta Island in the operation against Milne Bay, which the scenario does not play), and the ships whose return rests on a row that is low and unconfirmed (Aoba, Kinugasa, Hagikaze, Shirakumo), each 0 at the low.

| Line | Ships | Low | High |
| --- | --- | --- | --- |
| `ships_sunk`, to the Allied side | Ryujo 20, Kako 8, Kinryu Maru 4, Mutsuki 2, Asagiri 2; Yayoi 2 at the high | 36.000000 | 38.000000 |
| `ships_out_of_action`, to the Allied side | Chokai 8 days, 4 x 0.043478 = 0.173912; Chitose 21 to 25 days, 0.114130 to 0.135869; Jintsu 137 days, 4 x 0.744565 = 2.978260; Yugiri 140 days, 0.760869; at the high also Aoba and Kinugasa 8 days, 0.173912 each, Hagikaze 20 days, 0.108695, Shirakumo 33 days, 0.179347. Shokaku and Kumano a gap, 0 | 4.027171 | 4.684776 |
| `ships_sunk`, to the Japanese side | Canberra, Vincennes, Quincy and Astoria 4 x 8 = 32, Jarvis 2, Blue 2, Colhoun, Gregory and Little 3 x 2 = 6; George F. Elliott 4 at the high | 42.000000 | 46.000000 |
| `ships_out_of_action`, to the Japanese side | Enterprise 2.880430; Saratoga 3.858690 to 4.021730; Chicago 145 to 175 days, 4 x 0.788043 = 3.152172 to 4 x 0.951086 = 3.804344; Ralph Talbot 94 days, 0.510869 | 10.402161 | 11.217373 |

**The field is open from 20 August.** `base_open` counts a day on which the base ended with supply and with a ready aircraft of an air group at it. No air group was at the field before 20 August (PF 47, 53); the PBY of 12 August was a visitor and the announcement of 10 August found no ground crews. So by the objective's own meaning the field is open 25 or 26 of the 39 days, as 9 September is counted shut or not, and shut 14 or 13.

| Objective | Allied, low | Allied, high | Japanese, low | Japanese, high |
| --- | --- | --- | --- | --- |
| `ships_sunk` | 36.000000 | 38.000000 | 42.000000 | 46.000000 |
| `ships_out_of_action` | 4.027171 | 4.684776 | 10.402161 | 11.217373 |
| `aircraft_destroyed` | 5.800000 | 8.200000 | 4.900000 | 7.200000 |
| `cargo_landed` at Lunga | 16.200000 | 26.570000 | | |
| `base_open` at Lunga | 25 days: 12.820512 | 26 days: 13.333333 | shut 13 days: 6.666666 | shut 14 days: 7.179487 |
| `base_held` | 30.000000 | 30.000000 | 0.000000 | 0.000000 |
| `men_lost` | 17.700000 | 35.220000 | 2.280000 | 3.360000 |
| **Total** | **122.547683** | **156.008109** | **66.248827** | **74.956860** |

| | Allied | Japanese | Margin |
| --- | --- | --- | --- |
| Lowest (the Allied low against the Japanese high) | 122.547683 | 74.956860 | **47.590823** |
| Highest (the Allied high against the Japanese low) | 156.008109 | 66.248827 | **89.759282** |
| Highest, counted high for men lost (19.84) | 140.628109 | 66.248827 | 74.379282 |

So history's line, as it is printed beside a result of the 39 days, is an Allied margin of **47.590823 to 89.759282**: from above the major level of rule 7 (40) to above the decisive (60). The widest single cause of the range is the Japanese men lost (17.52 points between its ends), then the tons (10.37).

## 8. Gaps, each with what would close it

Each is a named gap in the rows. The count is 14.

1. **Shokaku's days away after the slight damage of 24 August** (EO 281, 283). No repair or out-of-action row for August or September. Would close it: the combinedfleet record for Shokaku (gaps line 355 says it was not read), the Japanese Monograph on the Eastern Solomons, or Akashi's repair entries (as read for Chikuma and Chitose).
2. **Kumano's days away** after the propeller damage of 24 August and the near miss of 14 September (EO 1187, 1188; SF 5511). No repair row; whether the first damage was done by the enemy is "not as written". Would close it: the combinedfleet record for Kumano (the page SF 5511 comes from) and Akashi's page.
3. **Japanese men dead of hunger or sickness, 7 August to 14 September.** Only whole-campaign figures (LUF 178, 14926, 104). Would close it: the Japanese 17th Army's strength and loss returns by month (Japanese Monograph 45), or a monthly division of the 9,000 disease deaths.
4. **Japanese men missing.** No row for the window; the rows give killed, wounded and prisoners. Would close it: the 17th Army's returns (gaps line 1058 names the Japanese count of losses at the Tenaru and the ridge as looked for).
5. **Japanese killed at Tulagi, Gavutu and Tanambogo.** One row, "the remainder, about 200" (EO 2231), with no row for what it is the remainder of; a garrison of about 500 (LUF 227) or 780 with 40 to 70 escaped (EO 2234 to 2236) and 23 prisoners leaves about 200 unplaced. Would close it: the division's Phase II report and the Navy's account of the Tulagi garrison.
6. **Allied dead ashore outside the named fights**, at least 27 killed of the division's 147 for 21 August to 18 September (section 2b), and the whole of 10 to 20 August beyond the Goettge patrol and the 19 August raid. Would close it: the 1st Marine Division's Phase III casualty table (10 to 21 Aug) and the daily returns.
7. **Allied men taken prisoner and dead of sickness.** No row for the window. Would close it: the Phase II to IV casualty annexes by category, and the medical annex's deaths by cause.
8. **Tons landed in the landing, 7 to 9 August.** Only fractions (EO 900, 901, 4053). Would close it: the division's Final Report, Phase II logistics annex.
9. **Tons landed 22 August to 14 September** (gaps lines 614, 652, 653 and 1019): Alhena, the 29 August run, Burrows, Betelgeuse, Bellatrix and Fuller; and whether the 120 tons of 21 August and the 1,500 of Fomalhaut lie inside the "over 2,000" (LUF 748). Would close it: the Final Report's Phase III and IV logistics annexes, and COMAMPHIBFORSOPAC's war diary.
10. **The day the field counts as open to aircraft**, between 10 and 20 August (PF 52, 53, 193, 199, 200, 212, 213), and the state of the field by day (gaps lines 589, 663, 749). Would close it: the Marine Aircraft Group 23 and Cub One war diaries for 10 to 20 August.
11. **Days the field was shut by rain, mud or craters** (gaps lines 656, 752): the rows say it happened and name no day but 18 to 19 August, with 8 and 9 September limited. Would close it: the group diaries and Craven and Cate's daily air notes.
12. **US aircraft lost by all causes, US bombers, US aircraft lost on the ground** (gaps lines 579, 655, 1021), and the 7 to 20 August US losses other than the carriers' fighters. Would close it: the carriers' and the 1st Marine Aircraft Wing's war diaries and action reports.
13. **Japanese aircraft lost to causes other than being shot down, Japanese aircraft destroyed on the ground, and the Japanese air losses of 7 to 20 August** (the 7 and 8 August raids; the seaplanes of 7 August are only an estimate, EO 4201, 4202); gaps lines 572, 583. Would close it: the air flotillas' records as an official history prints them.
14. **The Rabaul air measures run to 17 September, the 39 days end on the 14th.** The rows behind EO 1263, 1269, 1285 and the Japanese losses are by month or by raid and are not split at the 14th (section 5). Would close it: the same unit records by day.

## For the architect

Three lines of the arithmetic sit awkwardly against the record. None is a proposal to change a weight.

1. **`ships_sunk`, on the scenario's own list.** The list holds one ship sunk in the window, Ryujo, and no Allied one, so the line is 20 to 0 for the Allied side. The record's window has more ships sunk than the list holds (section 1e). By the kinds the rows give and the weights of rule 5a, the Allied side's would be Ryujo 20, Kako 8, Kinryu Maru 4 (a transport), Mutsuki 2, Asagiri 2 and Yayoi 2, which is 38. The Japanese side's would be Canberra, Vincennes, Quincy and Astoria 4 x 8 = 32, Jarvis 2, Blue 2 and George F. Elliott 4 (a transport; her loss is disputed, SF 1940), which is 40, and Colhoun, Gregory and Little besides, whose engine kind the scenario does not give. So the whole-record ship line is 38 to 40 or more where the scenario's list gives 20 to 0. The list's omission of Savo's ships (decision 0024) is what moves it, not a weight. The same is true of the damaged ships: Chicago, Ralph Talbot and South Dakota are Allied ships away in the window that the list does not hold.
2. **`men_lost`, Japanese, was the largest line on the Allied side on the figures this sheet was first worked on** (17.70 to 35.22 of 70.11 to 96.32). On the scale as it now stands it is the largest only at its outer high (35.22 of 137.43); at the low the two places (30) and Ryujo (20) are above it (17.70 of 102.52). The rows put no part of it on hunger or sickness: they give no Japanese death from either in the window (gap 3). What they do give is the Tenaru and the ridge, 1,410 to 1,600 of the 1,770 to 1,984 counted men. A line of the scenario's arithmetic that treats unfed men as lost has no row in the window to be laid beside.
3. **`base_open` takes its day count from five dates for the field's opening** (10 to 20 August) that no row prefers, so the line spans 12.820512 to 17.435897 for the Allied side and 2.564102 to 7.179487 for the Japanese. It is a gap in the rows, and not a conflict with a weight.

One more reading, only so that it is not found later: on the scenario's own list both ends of the margin, 77.878865 and 120.942675, are above the decisive level of 60 in rule 7, as that rule said nearly every game would be. With the whole record's ships (7e) the line is 47.590823 to 89.759282 and its low end is a major victory, not a decisive one.
