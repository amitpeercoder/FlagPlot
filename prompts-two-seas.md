# Research prompts: two seas, six weeks (1 May to 12 June 1942)

Written on Nov 29, 2026 by the architect for stage A of decision 0246, the first game on the map from Papua to Midway. They ask for the gaps that `docs/research/two-seas-stage-a.md` found, and for nothing else. They are for an outside model with access to the web. Nothing here is settled: the prompts gather sourced statements, our readers check every statement against its source, and only then is a row keyed.

## How to run them

The common block of `prompts.md` governs every run: the four tables, the columns, the seventeen rules, where the answer is written and what may be read. The block of `prompts-1942.md` ("THIS RUN IS FOR ONE SCENARIO") is read after it, with one change: the period here is 1 May to 12 June 1942, and a fact from April is wanted where it says how things stood on 1 May.

1. **One prompt a run, a fresh session for each,** started with one line, for example: `Read the common block of prompts.md, the block of prompts-1942.md, then prompts-two-seas.md. Follow them and run prompt T01.`
2. **Answers go to `research-answers/`,** one file a run, named `<id>-<short-subject>.md` (`T01-allied-forces-1-may.md`).
3. **About 80 statements a run.** Where a prompt would give more, answer its questions in order and stop at 80, saying where you stopped.
4. **Every date and hour is given with its clock,** as the source prints it: the zone, or "Tokyo time", "Midway time", "local", or "the source does not say". Never convert a time. This game keeps one calendar across the date line and a date without its clock cannot be used.
5. **Every position is copied character for character** as the source prints it, with what the position is of.
6. **"On file" under a question is what we already hold.** Do not repeat it; say where a source you read agrees or disagrees with it.

## The prompts

### T01. The Allied forces on 1 May and through May

```
Question 1. Task Force 16, 25 April to 26 May 1942. On what date and hour, and on which clock, did Enterprise and Hornet sail from Pearl Harbor after the Doolittle raid, with which cruisers, destroyers and oilers? Where were they, by latitude and longitude, on each day from 1 to 26 May (war diaries, Halsey's report, CINCPAC Graybook)? When were they recalled, by which dispatch? On file: the return of 25 April in a note (PA 18001), a Japanese sighting off the Solomons on 15 May (EE 16915), the arrival at Pearl Harbor 26 May (EE 18092, low).

Question 2. Crace's Task Force 44 on 1 May. Where were Australia and Hobart on 1 May 1942, and when and where did they join Chicago and Perkins? On file: the planned rejoin of 4 May (EP 561) and the junction of 5 May (EP 566, 567); Chicago at Noumea on 1 May (SF 18129).
```

### T02. The Japanese forces of the first operation: 1 May, and the passage home

```
Question 1. The Japanese positions on 1 May. Where, by latitude and longitude, were the Striking Force, the Main Force, the Tulagi force and the Support Force on 1 May 1942 (JM-93 and the MO monographs, the Japanese tabular records, Bates's track chart)? On which date and hour, by which clock, did the Striking Force leave Truk and the Tulagi force leave Rabaul, and at what speed? On file: SF 3503 (Striking Force sortie 1 May, an oiler's record), EE 18116 (Main Force 30 April), SF 3406 (Tulagi force off Tulagi 2 May), EP 605 (630 nm north-west of Tulagi on 3 May).

Question 2. The carriers' passage home. On what dates did Shokaku and Zuikaku reach Truk and Japan in May 1942, by which route, and when did each enter and leave a yard? When was Zuikaku's air group made up again, and to what strength? The same for Myoko and Haguro after 16 May, and when they sailed with the Second Fleet. On file: EE 2517, 16537, SF 3399, 3401, 12851, 12852; nothing of arrivals.

Question 3. The Tulagi force. Which ships made up the Tulagi invasion force (Okinoshima, Kikuzuki, Yuzuki, Koei Maru, minesweepers and subchasers by name), how many men it landed, and the classes, displacements, speeds, fuel and guns of Okinoshima, Tama Maru, Azumayama Maru and any others? On file: EF 376 to 380; Okinoshima's speed and endurance (SCF 2506 to 2508), disputed displacements (2498 to 2500), no fuel or fit; 400 men from a low row (LU 1831).

Question 4. Okinoshima's guns and fuel. Her guns by mount and calibre in May 1942, her mines, and her fuel in tons (the Japanese ship records, ONI 222-J). On file: none.
```

### T03. The Japanese forces of Midway: sailings, tracks and clocks

```
Question 1. The Second Fleet's main body before 4 June. When and from where did Atago, Chokai, Myoko, Haguro, Kongo, Hiei, Zuiho and their destroyers sail for Midway, by which clock, and where were they each noon from 29 May to 3 June? On file: a sentence of JM-93 (0500, 29 May) seen and not keyed (note to EE 18058); positions from noon on 4 June (EP 5715 to 5718).

Question 2. The transports' sailing. Did the Midway transports and the Close Support Group leave Saipan, Guam or both, at what hour and by which clock (Bates's "about 2040 May 27th" against JM-93's evening of 28 May)? Where were they each noon to 3 June? On file: SF 9296 to 9324, EE 18055, 18062, 18090; positions from 3 June.

Question 3. The clock of JM-93. What offset is the "Central Pacific time" named in Imperial General Headquarters' order of 5 May 1942, and on which clock are the monograph's dated movements written? On file: the note to EE 18060.

Question 4. Hashirajima's position. A latitude and longitude for the anchorage the carriers left on 27 May. On file: none.
```

### T04. Aircraft ashore: Allied types at Port Moresby and Townsville, Japanese flying boats and floatplanes

```
Question 1. Allied aircraft types at Port Moresby and Townsville. Which marks flew there in May 1942 (P-39D or P-400; P-40E; A-24; B-26 or B-26A; B-25; B-17E or F; Hudson Mk), from the unit histories or Craven and Cate? On file: types inside `as_stated` only (AU 667 to 679).

Question 2. Their figures. For each such mark, from the Army Air Forces' or the Navy's characteristics sheets of 1942: radius or range with a stated load, cruising speed, bomb load, pilot armour and self-sealing tanks. On file: the P-39D's range from one low row (AT 196); the B-26's disputed radius and low armour rows (AT 12014 to 12017); nothing for the P-40E, P-400, A-24, B-25, A-20 and Hudson.

Question 3. The H6K4 and the floatplanes. The H6K4's range with its load, armour and tanks from an official or primary source (the Technical Air Intelligence reports, the Japanese manuals). Which floatplane types the Support Force's tenders carried at Deboyne and Tulagi in May 1942, how many of each, and their figures. On file: low rows of the H6K4 (AT 425, 480 to 483); 12 seaplanes "types not given" (AU 680).

Question 4. Japanese aircraft at Lae, Wake and Kwajalein in May 1942, by unit, type and number. On file: Wake from 31 May (PF 14102 to 14107); Lae, the Tainan group's six fighters (the Coral Sea's header).
```

### T05. Midway from 1 May, and Yorktown and the yard at Pearl Harbor

```
Question 1. Midway on 1 May. Midway's garrison, guns and aircraft on 1 May 1942 by unit, and the dates the 6th Defense Battalion, VMF-221 and VMSB-241 and their aircraft arrived. On file: rows from 5 May (LU 6910) and aircraft from 22 May (AU 12666).

Question 2. Midway's stock. Tons of supply, ammunition and aviation fuel at Midway on 1 May and 3 June 1942. On file: gallons of avgas only (PF 14378, 14379), no tons.

Question 3. Yorktown's damage on 8 May. Her war damage report or the Bureau of Ships' summary for the Coral Sea: near misses, flooding, fuel leaks, what reduced her to 30 kn, and the work done at Pearl Harbor from 27 to 30 May, with the dates she entered and left dry dock. On file: EO 4250, 4256, 4257, 15347, FIT 1219; EE 18089 (low).

Question 4. Pearl Harbor's yard. What the Navy Yard could do in May and June 1942: dry docks, how many carriers at once, and the days a carrier's repair took (Lexington's and Saratoga's cases). On file: PF 117 only.
```

### T06. Stock at the bases, and three positions

```
Question 1. Bases on 1 May. Stock of fuel and supply in tons at Noumea, Efate, Port Moresby, Townsville, Rabaul, Truk, Lae, Wake and Kwajalein in May 1942; Truk's role as a fleet base in May (PF 18049 has July). On file: no tons for any of them.

Question 2. Positions of three places. An official position of Lae and Townsville harbours (the rows are Wikidata, low: PP 44, 98) and of Kwajalein's anchorage and Roi (PP 5120, 5143, 5146 differ).
```

