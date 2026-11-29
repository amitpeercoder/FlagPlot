# 0250: A carrier force searches for carriers

Status: a plan by the architect, written on Nov 30, 2026. Class 3 (decision 0233): it changes a rule of the staff. Not yet read by an independent review. Nothing is built; a prototype was measured.

Summary: The staff points a carrier force's search at the threats it knows: the enemy's bases, the contacts it holds and the waters it is to deny. It never looks for a carrier it has not seen, so whether two carrier forces find each other rests on where each happens to stand from the base it points at. Decision 0247's cruising speed moved where they stand and showed it: at Midway no American carrier was found in 1,000 games. The staff will search a half circle, centred where it looks today, for as long as its side holds no contact on an enemy carrier. The same group searches. Measured on a prototype, every battle tried has a carrier fight on both sides again.

Standing: A plan by the architect, Nov 30, 2026; not yet reviewed; nothing built

## Why

Rulebook chapter 8, "Operating a carrier force", item 16: a carrier force's search arc "is taken from the hex the force is in that morning", and is the narrowest arc on the ten-degree lines that holds every threat, widened by 30 degrees at each end (`air.rs`, `arc_for`; decision 0115's arc for a base, carried over to a force that moves). The threats are the enemy's bases on the side's map, the contacts it holds, the waters of a deny, and the way ahead where the staff chose the station (decision 0202).

An enemy carrier that has not been sighted is none of these. Worked from the hexes of each battle:

| Battle | Force | Its arc today | Where the enemy carriers lie | Seen? |
| --- | --- | --- | --- | --- |
| Midway | the Japanese carrier force, at its station (5,-3) | 110 to 180, at Midway | 060 | no |
| Midway | the same, on the way down at (5,-11) | 110 to 180 | 127 | yes, and only there |
| The Coral Sea | Task Force 17 | 260 to 000, at Rabaul and the convoy's waters | 044 to 090 | no, on every day read |
| The Eastern Solomons, second proof | the Japanese carriers from the file's start (9,-19) | 140 to 210, at Henderson Field | 159 | yes |
| The same | from where a fact row puts them, (9,-13) | 160 to 230 | 159 | no, by one degree |

On today's engine the forces sprint to their stations and happen to pass through the places that work. At cruise (decision 0247, built and not merged) they do not: at Midway the Japanese carriers strike in 1 game of 1,000 and no American carrier is sunk; in the second proof's Eastern Solomons, with the Japanese carriers started where the row puts them, they strike in none.

In the record a carrier commander who had not found the enemy's carriers searched wide: the Japanese carriers flew 025 to 185 on the morning of 4 June (engagement event 1146), Enterprise flew 290 to 070 and then 290 to 090 on 24 August (events 144, 146 and 158), and Task Force 17 flew all round on 8 May (events 1157 and 2305). None of those is the narrow arc at a base.

## What was weighed

A prototype on decision 0247's build (af21fcda) tried three arcs, each only while the side holds no contact on a carrier, 1,000 games each.

| | Midway | The Coral Sea opened on 4 May (decision 0249) | The Eastern Solomons, five days | The second proof, started from row 414: seeds with a Japanese strike |
| --- | --- | --- | --- | --- |
| Today's arc | 582 to 418; Japanese strike in 1 game | 518 to 482 | 740 to 260 | 0 |
| **A half circle (this plan)** | 569 to 431; in 374; Enterprise sunk in 88, Hornet in 80 | 408 to 592 | 693 to 307; Japanese strike in 835 against 620 | 760 |
| The whole circle | 497 to 503; in 243 | 372 to 628 | 734 to 266 | 492 |
| Today's arc and the half of the sea away from home | 549 to 451; in 364 | 413 to 587 | 836 to 164 | not defined: the side has no base |

- **The whole circle** halves the chance of each sighting again and is weaker in three of the four.
- **The sea away from home** makes one battle worse and has no meaning for a side with no base on the map.
- **Another group searching** (part of an attack unit, as Shokaku's eight on 23 August, events 427 and 1200). The game holds a whole group on one mission; a part of a group is a rule of the engine and larger than this. It is what the second proof's 760 still wants, and it is left as open work.
- **An order in each scenario.** Tried, and it brought each battle into the band; decision 0187's rule 20 forbids it, and it hides a fault of the staff.

## The rule as planned

1. **While its side holds no contact whose kind is believed a carrier, a carrier force searches a half circle.** Take today's narrow arc, from s to e clockwise, before the 30 degrees are added at each end. Its width is w. The middle is s plus half of w, rounded to the ten-degree lines, a half of five rounding up. The search arc is from 90 degrees before the middle to 90 degrees after it.
2. **Where today's widened arc is already a half circle or more, it stands.**
3. **Once the side holds such a contact, today's arc stands,** the contact among its threats as now. If the side holds none again, rule 1 applies again the next morning.
4. **Nothing else changes:** which group searches, the radius, the hour the arc is set (each morning, from the hex the force is in), and a base's arc. A commander's own arc, held, is not touched.
5. **The staff's reason says which it is:** that it holds no carrier contact and searches the half circle about a named bearing.

Worked by the architect, to be written into the test's doc comment before the build:

- Midway, the Japanese force at (5,-11) on day 2: today's narrow arc 140 to 150; w is 10, half is 5, rounded up to 10; middle 150; the arc is 060 to 240. The American carriers at 127 are inside it, and from the station at 060 they are on its edge.
- A narrow arc of 110 to 180: w is 70, half is 35, rounded to 40; middle 150; the arc is 060 to 240.

## The rule card

- **Reads:** the side's contacts and each one's believed kind (through `SideView`); the force's hex; the threats, as today.
- **Writes:** the search arc the staff orders for the force's searching group, and its reason.
- **Reuses:** `arc_for`, the arc order and its reason. No new state, no draw, no event kind; the hash version does not move. The doctrine's version label is raised.
- **Rulebook:** chapter 8, "Operating a carrier force", item 16, and the glossary's "search arc".

## What it costs

- **A wider search is a thinner one.** The chance of a sighting on each roll falls with the arc (chapter 3). Three floatplanes at 183 miles have 0.10 over a half circle against 0.14 over today's 70 degrees; seventeen dive bombers at 183 miles have 0.59 against 0.97.
- **It costs the side that was already looking the right way.** In the Coral Sea Task Force 17's search of the convoy's waters is thinner, and the balance moves from 518 to 408.
- **Every game with a carrier force moves.** Baselines, pins and recorded games are remade in the pull request the architect reads, with those of decision 0247.

## What it does to the finished proofs

- **The second proof's Eastern Solomons** (decisions 0128 and 0130) is a scenario of record. Under decision 0247 it ends 0 to 0, because its starts were worked back from the noon positions at 17 and 20 knots (decision 0031, rule 5) and are not on a row. Its Japanese carrier forces are started at (9,-13), where engagement position 414 puts them at 1625 on 23 August. With this rule the Allied side then strikes on 823 seeds of 1,000 and the Japanese on 760, against decision 0128's mark of 800; it closed in its day with the Allied side at 767, a named miss. Scenario 60's statement on the morning's reports holds.
- The architect reads every other proof the two rules move and rules on each, as decision 0247 has it.

## Named weaknesses

- **The Japanese carriers search with three to five floatplanes** where the record has attack planes beside them. The half circle makes that few thinner still.
- **The middle is where the staff looks today,** at a base. A half circle about it can still miss a carrier behind the force, as Task Force 17 misses the Striking Force on some mornings of the Coral Sea.
- **A contact wrongly believed a carrier narrows the search.** It is what the commander would believe too.

## Questions for the designer

1. **The rule itself:** a half circle until a carrier is found. Recommended: yes.
2. **The second proof:** its Japanese carriers started from the row, and the Japanese strike count of 760 against 800 kept as a named miss beside the Allied side's. Recommended: yes.
