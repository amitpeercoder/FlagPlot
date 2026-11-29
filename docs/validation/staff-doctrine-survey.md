# What the doctrines of `sim-staff` repeat: a survey

The clean-up of decision 0233, item G (`docs/decisions/0233-ceremony-by-risk-and-where-things-are-written.md`, the table of the clean-up; `docs/open-work-closed.md`, "The clean-up in progress"): a survey, by a developer, which changes nothing, of what the doctrines repeat. Class 1: this page is the whole change. It is read by the architect, who plans from it before stage 5.

This page reports. It proposes no design; the architect's reading of it and the plan he makes from it are its last section, added on his reading of pull request 831. Where it says a mechanism "already does" a thing, it names the function. Every reference is `file:line` in `crates/sim-staff/src/` unless it says otherwise, as of `origin/main` at 6a25c144. Line numbers move with any change; the quoted names do not.

## What was read, and the scope

`crates/sim-staff/src` is 35,761 lines in 46 files (`take/coming.rs` included). The doctrines, in the order `Day::run` serves them (`air.rs:565` to `air.rs:598`): follow, leaves, islands, carriers for ends, holds, neutralise, deny, work turns, covers, raids, strikes, searches, supply covers, stands, carrier forces, take prepare, readies, take launch, bombards, take carriers, patrols. The supply doctrine (`doctrine.rs`) runs before them and builds its hand-in another way (`handin.rs`'s `Out`, `lib.rs:462-467`); the rest build theirs on `Day` (`air.rs:311`) with `Day::target` (`air.rs:615`).

`crates/sim-agent` does not call a doctrine. A search of `crates/sim-agent/src` for `sim_staff` finds nothing. The staff is reached only through `sim_staff::staffs()` and `as_staffs` (`lib.rs:495`, `lib.rs:504`), called from `crates/sim-cli/src/game.rs:100`, `main.rs:279`, `main.rs:363` and `timing.rs:183`. So the survey is of `sim-staff` alone.

Method: the function lists of every file, then a search for each repeated shape, then a reading of every copy. Where copies differ, the difference is stated. "Deliberate" is the survey's reading only where a comment or a decision number in the code says so; otherwise the difference is named and left to the architect. Counts are of what was found; a count with "at least" may be short.

## The groups, ranked

Rank is by the number of copies and the code in them. Groups 1 to 6 are the large ones.

| # | What is repeated | Copies | Lines in a copy |
| --- | --- | --- | --- |
| 1 | The sortie of a force: the threat, the speed, the fuel and ammunition, the day it may be used | 2 whole, 1 part | about 190 |
| 2 | The preamble of a task served at a force's level: gone, entering, waiting, held | 5 whole, 4 part | 40 to 75 |
| 3 | A staff-formed intent made and handed in | 13 | 25 to 60 |
| 4 | The hand-in of a reason with a notice that rests on it | 13 literals, 3 helpers | 8 to 12 |
| 5 | The loop that serves each intent of a kind in force | 5 identical, 7 near | 10 to 15 |
| 6 | The bases and groups a base task reads, and the "cannot meet" reason | 2 whole, 2 part | 50 to 110 |
| 7 | The air group's roles, the claim on a group, its fatigue words and its rest order | 5 doctrines | 20 to 80 |
| 8 | Withdrawing a task the staff formed | 5 | 8 to 20 |
| 9 | Tables of figures by risk | about 20 functions | 5 to 8 |
| 10 | Small words and look-ups | about 15 shapes | 1 to 10 |
| 11 | The fuel a passage needs | 4 | 8 to 16 |
| 12 | Reading the picture's contacts | 9 | 8 to 20 |
| 13 | Hours and days arithmetic | 6 | 1 to 6 |

---

## 1. The sortie of a force (bombard and stand)

**What is repeated.** `serve_bombard` and `serve_stand` decide, for a force that goes out for a night, in this order: whether it sorties tonight by the risk; the speed (cruise if the engine's measure brings it there within the night's hours, full speed if that does, else it cannot be met); the fuel for the passage out and home, times the risk's margin; the ammunition; and, if short, the day it may be used again. Then the same orders: set the speed, route it, set the readiness. The two blocks are one block with the word "target" in the one and "station" in the other.

| Copy | Where |
| --- | --- |
| Bombard: sortie, speed, fuel, ammunition, the day | `bombard.rs:765-1040` (`serve_bombard`, `bombard.rs:546`) |
| Stand: the same | `stand.rs:826-1335` (`serve_stand`, `stand.rs:725`); the sortie block proper is `stand.rs:1137-1335` |
| Stand from the sea: the speed and the fuel again, in part | `stand.rs:1574-1640` (`serve_from_sea`, `stand.rs:1345`) |

A line-by-line comparison of `bombard.rs:905-1000` against `stand.rs:1195-1290` shows these differences, and no others of substance:

- The hex is the target's in bombard and the station in stand: the words "target", "station", the `act_at` set against the `stand_at` set (`bombard.rs:911-915`, `stand.rs:1206-1210`).
- Bombard also reads rounds: `rounds_words` (`bombard.rs:56`) and the line "at {risk_text} {rounds_text}: it has the rounds". Stand reads ammunition only through `crate::ammunition::short` (`ammunition.rs:96`).
- Stand's `speaks_of(&self.state, LimitKind::Risk)` on the reason; bombard's does not.
- Bombard's `would_change` names a night, stand's a threat.

**The part that is the same code word for word.**

- The speed choice: `let cruise = hours_to(view, id, X, SpeedSetting::Cruise); let full = hours_to(view, id, X, SpeedSetting::Full); let night = Fixed::from_int(NIGHT_HOURS); let chosen = match (cruise, full) {...}` at `bombard.rs:853-858`, `stand.rs:1141-1146` and, without the `chosen` match, `stand.rs:1575-1577`. The same "{X} is {} hours away at cruise and {} at full speed" text: `bombard.rs:862`, `stand.rs:1151`, `stand.rs:1578`.
- The fuel line: `fuel_needs(view, id, &[X, home_hex], Some(speed), margin(risk))`, then `needs.iter().copied().filter(|n| n.short()).collect()`, then "the passage to the {X} and home, by the engine's measure, times the {margin} of the {risk_text}: {needs_words}": `bombard.rs:885-896`, `stand.rs:1174-1185`, and again `stand.rs:1434-1435`, `stand.rs:1588`, `stand.rs:1622`.
- The speed in words, `match speed { SpeedSetting::Full => "full speed", _ => "cruise" }`: `bombard.rs:898-901`, `stand.rs:1190-1193`, `stand.rs:1608-1611`, `carrier.rs:602-607` (`setting_words`), `station.rs:1121-1124`, `way.rs:566-569`. `night.rs:172-177` (`speed_name`) is the same but says "cruising speed", not "cruise", for the second case.
- The day a force short of fuel or rounds may be used: `usable_day(today, h)` of the longer of the fuelling hours and the ammunition hours: `bombard.rs:935`, `bombard.rs:972-975`; `stand.rs:1227`, `stand.rs:1264-1268`.
- The end: `if let Some(order) = speed_order { out.orders.push(order); } if let Some(order) = route { out.orders.push(order); }` then the hand-in: `bombard.rs:1038-1045`, `stand.rs:1328-1335`.

**The threat rule, written twice.** At preserve the force, a force sorties only where no contact of more ships than it has afloat is within `THREAT_HEXES` of the place. `stand.rs:98-117` (`threat`, `outnumbering`) is the rule as a function. `bombard.rs:796-825` writes the preserve branch out again by hand: the same filter (`hexes <= THREAT_HEXES && ships > afloat_count`), the same ordering (a sorted tuple of hexes then number), the same wording. The difference is the centre: bombard measures from the target (`bombard.rs:804`), stand from the station (`stand.rs:838`). `bombard.rs` does import from `crate::stand` (`bombard.rs:41`) but not `outnumbering`.

**Which mechanism already does it, in part.** `stand::speed_from_sea` (`stand.rs:122`) and `carrier::speed_for` (`carrier.rs:367`) are two further statements of "cruise if within the night, else full": `speed_for` returns full whenever cruise is not within the night and does not ask that full is (and returns cruise at preserve); `speed_from_sea` returns `None` when `reachable` is false; the inline `chosen` returns `None` unless cruise or full is within the night. These are three rules that differ; `speed_for` cites decision 0130, 1 (`carrier.rs:363`) and `speed_from_sea` decision 0192, 2 (`stand.rs:114-118`), and the inline `chosen` cites none. The survey notes that none calls another. `stand::fuel_needs` (`stand.rs:317`), `needs_words` (`stand.rs:306`), `hours_to` (`stand.rs:343`) and `usable_day` (`stand.rs:133`) are shared and are called from bombard, stand and carrier (`carrier.rs:61`, `bombard.rs:41`).

**Related, in the same two functions.** `Out` is declared twice, with the same three fields and the same meaning: `bombard.rs:48-52` and `stand.rs:415-421` (stand's has doc comments). It is not `handin::Out` (`handin.rs:67`), which is the supply doctrine's. Group 4 has the two `hand_in_*` that consume it.

## 2. The preamble of a task served at a force's level

**What is repeated.** Each doctrine that serves a force reads, before it does its work, the same four things in the same order and gives the same four reasons: the force is gone (no longer one of the side's, and not held apart); the force is held apart until its day (decision 0195, 13); the force may not be used until a day (decision 0140, 3); the force is held by the commander. Each reason is the same five-part reason built the same way.

| Copy | Gone | Entering (held apart) | Waiting | Held |
| --- | --- | --- | --- | --- |
| `serve_bombard` | `bombard.rs:587` | `bombard.rs:566-584` | `bombard.rs:599-613` | `bombard.rs:615-630` |
| `serve_stand` | `stand.rs:769` | `stand.rs:747-765` | `stand.rs:781-796` | `stand.rs:798-806` |
| `serve_carrier_with` | `carrier.rs:764` | `carrier.rs:735-760` | `carrier.rs:773-790` | `carrier.rs:791-800` |
| `serve_landing` (ready) | `ready.rs:400` | `ready.rs:383-397` | `ready.rs:412-426` | `ready.rs:442` and `ready.rs:481` (worded with `hold_words`) |
| the take, at a lift | `take.rs:2375` | `take.rs:2350-2368` | not in this block | `take.rs:2637-2655`, `take.rs:2821` (with `hold_words`) |
| `send_home` (cover) | not read | not read | not read | `cover.rs:1019-1031` |
| `free_escort` (escort) | not read | not read | `escort.rs:162-164` | `escort.rs:171-173` |
| `assemble` | not read | `assemble.rs:317` | `assemble.rs:368` | `assemble.rs:319-324`, `assemble.rs:348` (with `hold_words`) |
| the take's list of what is refused | `take.rs:1453` | `take.rs:1451-1452` | `take.rs:1472` | `take.rs:1475-1480` (with `hold_words`) |

The first three rows are the same code (the fourth and fifth are the same questions with the words of the day taken from `available`, and the held reason worded with `hold_words`). For `bombard.rs:566-630` and `stand.rs:747-806` the only differences are the variable that holds the reason (`out.summary`, set in the one by `let reason = ... out.summary = Some(reason)`) and the hand-in call at the end of each branch (`hand_in_bombard`, `hand_in_stand`). `carrier.rs:735-800` is the same four branches in a `match (&force, held)`, with "and its groups" added to the worked words ("gives {id} and its groups no order") and a push to `notes` for the `out.summary`. Its words for a force that is gone differ too: "{id} is gone, so the staff cannot meet {task}" (`carrier.rs:766`), where bombard and stand say "so the staff gives no order and cannot meet {task}".

**The exact strings repeated.** In at least these places and with no change:

- `"{id} is not one of the side's forces now"`: `bombard.rs:587`, `carrier.rs:764`, `stand.rs:769`, `ready.rs:400` (with `{force_id}`), `take.rs:1453`, `take.rs:2375`.
- `"the day {id} enters, {day}"` as the binding: `bombard.rs:574`, `carrier.rs:751`, `stand.rs:757`, `ready.rs:388`, `take.rs:2356`.
- `"the day {id} may be used from, {day}"` as the binding: `bombard.rs:604`, `carrier.rs:781`, `stand.rs:787`. (`ready.rs:414-415` uses `available::named_with_day` for the same fact.)
- `"{hold} is held by the commander"` as evidence: `bombard.rs:618`, `carrier.rs:793`, `stand.rs:800`, `cover.rs:1021`, `escort.rs:172`, `station.rs:475` (with ": a force held is let go"), `look.rs:265` (a group, not a force). Also `would_change("the hold released")`, with either wording of the hold: `bombard.rs:623`, `carrier.rs:796`, `stand.rs:803`, `cover.rs:1027`, `ready.rs:485`, `take.rs:2649`, `take.rs:2829`, `turn_back.rs:377`, `holding.rs:182`, `station.rs:505` (a longer clause).
- `would_change("the day come")` in bombard, carrier and stand (`bombard.rs:579`, `bombard.rs:609`, `carrier.rs:756`, `carrier.rs:786`, `stand.rs:762`, `stand.rs:792`) and `would_change("the day coming")` in ready and take (`ready.rs:393`, `ready.rs:422`, `take.rs:2361`): two wordings of one clause.

**A difference that may be deliberate, or not.** There are two wordings of "held by the commander", and a function that makes the second.

- "`{hold} is held by the commander`", where `{hold}` is the `HoldTarget` printed: `bombard.rs:618`, `carrier.rs:793`, `cover.rs:1021`, `stand.rs:800`, `escort.rs:172`.
- `reasons::hold_words(target, hold)` (`reasons.rs:404-415`): "`{target} is held by the commander's hold of day {n}`" or "...'s order of day {n}". Used by `assemble.rs:323`, `assemble.rs:348`, `ready.rs:286`, `ready.rs:481`, `take.rs:1479`, `take.rs:1555`, `take.rs:2641`, `take.rs:2821`, `take.rs:3886`, `take.rs:4173`, `turn_back.rs:368`. These sites fetch the hold by `self.state.hold_of(hold)` and fall back to "`{hold} is held`" when it is not found (`assemble.rs:323`, `ready.rs:481`, `take.rs:1479`, `take.rs:2641`, `turn_back.rs:368`).

The first list is bombard, carrier, cover, escort and stand; the second is assemble, ready, take and turn_back. The survey did not date the two lists against the decisions, and the code does not say whether the plainer wording is kept on purpose. Reasons recorded in a saved game carry both wordings, which the architect will want to weigh (decision 0233, item G: "every recorded game and proof file untouched").

**Which mechanism already does it, in part.**

- `available.rs` is "the one place the staff asks whether it may use a unit" (its heading, `available.rs:1-4`), and has the words: `enters_words` (`available.rs:131`), `from_day_words` (`available.rs:104`), `named_with_day` (`available.rs:136`), `entering_on` (`available.rs:117`), `force_waiting` (`available.rs:155`). Every copy above calls these for the words of the day. What is copied is the two-step `entering_on` then `force_waiting` and the whole reason built round them.
- `reasons::force_held_words` (`reasons.rs:63`) and `base_held_words` (`reasons.rs:53`) give "force plus its as-of note"; `reasons::serving` (`reasons.rs:271`) starts every reason.
- `fleet::Fleet::hold_on_ship` (`fleet.rs:46`) and `CommandState::hold_on_force` (`sim-core/src/command.rs:2549`) are the shared hold look-ups. The call `self.state.hold_on_force(id, &force.ships)` is made at: `assemble.rs:319`, `cover.rs:320`, `cover.rs:1019`, `carrier.rs:714`, `escort.rs:171`, `escort.rs:349`, `ready.rs:442`, `station.rs:460`, `stand.rs:798`, `take.rs:1475`, `take.rs:2637`, `bombard.rs:615`, `doctrine.rs:1762`, `turn_back.rs:364`: 14 places, each with the same arguments.
- `bombard.rs:474-480` (`not_on_the_map`) is a function for "why the landing force is not on the map" (entering or gone); it is called for the landing force and not for the bombarding force.

## 3. A staff-formed intent made and handed in

**What is repeated.** To form a task under an intent, a doctrine takes `self.state.next_intent_number()`, inserts an `Intent { id, kind, parent: Some(parent), maker: Maker::Staff, addressee: kind.addressee(), limits: IntentLimits::default(), set_day: today, plan, withdrawn_day: None }` into `self.state.intents` (so that this morning's later passes see it), then pushes a `StaffCommand { kind: CommandKind::FormIntent { parent, kind }, reason }` to the hand-in.

| Copy | `next_intent_number` | Insert | `FormIntent` | Plan taken from |
| --- | --- | --- | --- | --- |
| air: cover under a hold | `air.rs:1057` | `air.rs:1060-1070` | `air.rs:1086` | `hold.plan` |
| bombard (task force) | `bombard.rs:178` | `bombard.rs:182-191` | `bombard.rs:205` | `end.plan` |
| bombard (island) | `bombard.rs:358` | `bombard.rs:362-371` | `bombard.rs:388` | `end.plan` |
| cover: carrier force | `cover.rs:438` | `cover.rs:442-451` | `cover.rs:468` | `end.plan` |
| cover: carrier force, second | `cover.rs:629` | `cover.rs:633-642` | `cover.rs:657` | `end.plan` |
| deny | `deny.rs:541` | `deny.rs:545-554` | `deny.rs:572` | `end.plan` |
| holding (a hold's supply, first) | `holding.rs:536` | `holding.rs:540-549` | `holding.rs:589` | `hold.plan` |
| holding (a hold's supply, second) | `holding.rs:693` | `holding.rs:716-726` | `holding.rs:769` | its own plan where `forms_own_plan`, else `hold.plan` |
| island: `form_under` | `island.rs:154` | `island.rs:176-190` | `island.rs:189` | its own plan where `forms_own_plan`, else `parent.plan` |
| neutralise | `neutralise.rs:206` | `neutralise.rs:210-221` | `neutralise.rs:234` | `end.plan` |
| station | `station.rs:1169` | `station.rs:1173-1182` | `station.rs:1212` | `end.plan` |
| stand (supply covers) | `stand.rs:612` | `stand.rs:616-625` | `stand.rs:649` | `end.plan` |
| take | `take.rs:745` | `take.rs:749-762` | `take.rs:798` | `end.plan`, with a forces limit (`take.rs:754-757`) and then `CommandKind::SetLimit` (`take.rs:803-`) |

That is 13 sites. A fourteenth call of `next_intent_number`, `island.rs:1095`, forms nothing itself: it reads the number beforehand for the words of its reason, forms through `form_under` (`island.rs:1108`) and asserts the two agree. In every one of the 13 but the take, the literal is the same field for field (the take sets `limits` to a forces limit instead of `IntentLimits::default()`). The only variation of substance is the plan.

**Which mechanism already does it.** `Day::form_under` (`island.rs:146-199`) does the whole of it, including the draft of a plan of its own where `CommandState::forms_own_plan(kind, parent)` (`sim-core/src/command.rs:2212`) says the kind forms one (decision 0151, 9). It is called from `island.rs:341`, `island.rs:538`, `island.rs:987`, `island.rs:1108`, `island.rs:1180` and `beside.rs:342`. `holding.rs:693-727` is the same code as `island.rs:154-190`, written again, including the comment "drafted as intake drafts it". Only these two sites, `holding.rs:693` and `island.rs:154`, ask `forms_own_plan`; the other eleven take the parent's plan without asking.

`forms_own_plan` (`sim-core/src/command.rs:2212-2230`) is true for exactly three pairs of kind and parent: a `TakePlace` or a `KeepSupplied` directly under `ControlIsland`, and a `KeepSupplied` under a `Hold` that is under `ControlIsland`. The survey did not trace each of the eleven sites to the kinds and parents it can form; whether any can form one of the three is for the architect to check. `take.rs:745` forms a take, and the island's take goes through `form_under` (`island.rs:341`).

## 4. The hand-in of a reason, with a notice that rests on it

**What is repeated.** Handing in a decision to give no order and the notice (`StaffNotice`) that rests on it: push the reason to `no_orders`, take its index (`len() - 1`), push `StaffNotice { kind, plan: plan.id, run: None, rests_on: NoticeBasis::NoOrder(index), pursuit: None, follow: None }`.

| Copy | Where | Kind |
| --- | --- | --- |
| `Day::notice` | `ready.rs:215-228` | any, `in_scope` |
| `Day::waits` | `air.rs:822-840` | any, `in_scope`; body identical to `Day::notice` |
| `Out::notice` | `handin.rs:84-100` | any, for the supply doctrine's `Out`; takes `run` |
| `hand_in_follow` | `follow.rs:492-515` | any, with `follow: Some(..)` |
| inline | `air.rs:1684-1691` | `CannotMeet` |
| inline | `bombard.rs:1077-1084` | `CannotMeet`, in `hand_in_bombard` |
| inline | `carrier.rs:2190-2197`, `carrier.rs:2202-2209` | `CannotMeet`; and kinds with `pursuit: Some(..)` |
| inline | `deny.rs:616-623` | `CannotMeet` |
| inline | `neutralise.rs:315-322` | `CannotMeet` |
| inline | `raid.rs:746-753` | `CannotMeet` |
| inline | `stand.rs:1753-1760` | `CannotMeet`, in `hand_in_stand` |
| inline | `turn_back.rs:607-614` | `LiftTurnedBack` |
| inline | `take.rs:522-529` | `Met`, resting on `NoticeBasis::Command` |

Calls of a method named `.notice(` by file: `take.rs` 7, `doctrine.rs` 4, `ready.rs` 3, `island.rs` 2, `look.rs` 2, `morning.rs` 1, `told.rs` 1. The survey did not sort which are `Day::notice` and which `Out::notice` (`doctrine.rs` and `morning.rs` build on `Out`). The inline copies are in doctrines that already hold `out` borrowed from `self.target(in_scope)` (see `deny.rs:613`, `neutralise.rs:312`), which is the likeliest reason they do not call it; the survey did not test that.

**`hand_in_bombard` and `hand_in_stand` are the same function.** `bombard.rs:1048-1092` and `stand.rs:1726-1771`: the same signature (`task, plan, force, out, in_scope, intent_words`), the same three steps (each `out.orders` into a `StaffOrder { kind: OrderKind::TaskForce { target: force, order }, intent: task.id, reason }`; the summary pushed to `no_orders` with a `CannotMeet` notice if `out.cannot`; the one line of the proposal). They differ in one comment (bombard's says the notice is "as the stand doctrine's"). `hand_in_follow` (`follow.rs:492`) is the same hand-in for one reason. `Out` itself is copied (group 1).

**The "noticed once" check.** `Day::noticed(kind, plan)` (`ready.rs:203-213`) reads the side's events to see whether a notice of the kind was already handed in; the notices that are "handed in once" use it: `take.rs:609`, `take.rs:644`, `take.rs:2455`, `take.rs:2992`, `island.rs:388`, `look.rs:727`, `look.rs:777`, `told.rs:293`. The `CannotMeet` notices of bombard, stand, deny, neutralise, raid, carrier and air (the list above) are handed in every morning the condition holds (`bombard.rs:1071` says "The notice on each morning it holds"). That is a difference between two classes of copy, and may be deliberate (decision 0146, 6 and 7, is cited in `bombard.rs:1071`).

## 5. The loop that serves each intent of a kind in force

**What is repeated.**

```text
let tasks = self.in_priority_order(|i| matches!(i.kind, IntentKind::X { .. }));
for id in tasks {
    let Some(task) = self.state.intents.get(&id).cloned() else { continue; };
    if !self.released(&task) { continue; }
    self.serve_x(&task);
}
```

| Copy | Where |
| --- | --- |
| `covers` | `air.rs:1184-1195` (`serve_cover`) |
| `raids` | `raid.rs:459-470` (`serve_raid`) |
| `strikes` | `strike.rs:254-265` (`serve_strike`) |
| `searches` | `search.rs:236-247` (`serve_search`) |
| `stands` | `stand.rs:711-722` (`serve_stand`) |

These five are the same function for the same shape. Seven more differ only by one added condition or step:

| Copy | Where | What is added |
| --- | --- | --- |
| `carrier_forces` | `carrier.rs:644-662` | skips a task under a take or an island (`under_take`, `under_island`) |
| `bombards` (the tasks) | `bombard.rs:453-473` | serves also a task whose plan is released "at the staff's hour" (`released_at_hour`) |
| `patrols` | `patrol.rs:735-751` | also reads `plan_of`; carries a `used` map across the tasks |
| `neutralises` | `neutralise.rs:126-136` | does its work in the loop |
| `denials` | `deny.rs:146-160` | the same, with an `ends` list of two kinds |
| `islands` | `island.rs:62-68` | the same |
| `take_carriers`, `takes_prepare`, `takes_launch` | `cover.rs:95-150`, `take.rs:374`, `take.rs:2307` | the same preamble, then work |

The priority key itself is written four times: `(rank.is_none(), rank.unwrap_or(0), id)` with `rank = self.state.priority_read_up(id)`: `air.rs:633-636` (`in_priority_order`), `search.rs:190-194`, `strike.rs:246-251` (`ranks_above`), `morning.rs:239`. `in_priority_order` (`air.rs:626`) is the mechanism; the other three do not call it. `strike.rs:245` `ranks_above` is called once (`raid.rs:499`).

`in_priority_order` is called from 30 lines in 17 files. The calls whose loop opens with `if !self.released(..) { continue; }` are at `air.rs:952`, `air.rs:1190`, `bombard.rs:418`, `carrier.rs:651`, `cover.rs:110`, `deny.rs:157`, `island.rs:67`, `neutralise.rs:131`, `patrol.rs:742`, `raid.rs:465`, `search.rs:140`, `search.rs:242`, `station.rs:255`, `stand.rs:717`, `strike.rs:260`. `bombard.rs:467` asks `released` with an alternative.

## 6. The bases and groups a base task reads, and "cannot meet"

**Candidates.** `deny.rs:101-143` (`deny_candidates`, with `struct Candidate` at `deny.rs:87`) and `neutralise.rs:84-123` (`candidates`, with `struct Candidate` at `neutralise.rs:53`) read, for each base of the area command, the groups at it that the intent may use and are not waiting for their day, and sort them:

```text
let allowed = self.state.groups_on_chain(intent.id);
let mut bases: Vec<_> = self.area.bases().collect(); bases.sort_by_key(|b| b.id);
for base in bases {
    let mut groups: Vec<_> = self.view.air_groups()
        .filter(|g| g.location == AirGroupLocation::Base(base.id))
        .filter(|g| allowed.as_ref().is_none_or(|set| set.contains(&g.id)))
        .filter(|g| crate::available::group_may_be_used(self.view, g.id))
        .collect();
    groups.sort_by_key(|g| g.id);
    if allowed.is_some() && groups.is_empty() { continue; }
    ...
    waiting: self.waiting_groups_at(base.id, allowed.as_ref()),
```

The first ten lines are identical (`deny.rs:104-121`, `neutralise.rs:85-103`). They differ in what is read after: neutralise reads only bombers and the air distance from the base to the target (`distance_nm`, `neutralise.rs:48`); deny reads bombers and searchers and keeps the hex (`search_range`, `deny.rs:70`). The bombers' name-and-reach tuple is built twice, one with a closure `name` (`deny.rs:123-128`) and one inline (`neutralise.rs:105-112`); both use `bomber_reach` (`neutralise.rs:36`).

The same three conditions on a group appear a third time, in `Day::may_use` and `Day::waiting_groups_at` (`air.rs:849-904`), the mechanism the other two do not use. `may_use(intent)` (`air.rs:849`) returns the groups on the chain or, failing a chain, at the intent's base, minus those waiting. It is called in `at_base` (`air.rs:914`), `raid.rs:404`, `strike.rs:233`, `cover_may_use` (`raid.rs:411`). `search.rs:196-203` filters `g.location == AirGroupLocation::Base(base)` by hand once more.

**The "cannot meet" reason.** `cannot_deny` (`deny.rs:589-635`) and `cannot_neutralise` (`neutralise.rs:253-330`) are one shape: build a body from each candidate base ("`{base} is N nm from {X}`" with the reach of each type); add the carrier words (`self.carrier_words(end.id)`, `station.rs:360`, the same two lines `deny.rs:600-603`, `neutralise.rs:293-296`); build one reason (`serving(end, plan).evidence(body).binding(..).worked("No base {} may use has ... The staff forms no ... task and cannot meet {}.").would_change(..)`); push it and the `CannotMeet` notice (group 4); push the line of the proposal. The wording differs only in the nouns. Their candidates' base text uses `base_held_words` (`reasons.rs:53`) in both. `cannot_serve` (`patrol.rs:676-733`) and `cannot_carry` (`take/coming.rs:527`) are the same idea in other doctrines; the survey did not compare them line for line.

**The base's lines.** `deny.rs:411-458` (`base_lines`) and the loop at the head of `cannot_neutralise` (`neutralise.rs:262-285`) each build "`{base} is {nm} nm from the nearest hex of the waters`" or "`... {nm} nm from {target}`". The "waiting" suffix, `neutralise.rs:65-71` (`waiting_note`) and `air.rs:895-904` (`Day::waiting_note`), is two functions that make `" (group:3 may be used from day 4)"` and `", group:3 may be used from day 4"`: the same list with a different bracket.

**The task formed for each base that qualifies.** Neutralise (inside `neutralises`, `neutralise.rs:166-243`) and deny (`form_or_stand`, `deny.rs:502-588`) each look for a child of the kind already in force under the intent and say so in a reason, else form it (group 3). `doctrine.rs:1166-1284` (`form_or_join`) is the supply doctrine's version, for runs and not for intents.

## 7. The air group: roles, claims, fatigue words, rest

**The share of one pool of groups.** Three maps of group to the intent that claimed it, with the same meaning and a different rule at each: `Day::taken` (cover's, `air.rs:328`, used `air.rs:1273-1276`), `raid_taken` (`air.rs:331`; `raid.rs:496`, `raid.rs:530`), `strike_taken` (`air.rs:334`; `strike.rs:298-301`, `strike.rs:331`). Read together, in `look.rs:269-272`. The rules:

- cover: a group is the cover's if no other cover has taken it: `self.taken.get(&m.id).is_none_or(|by| *by == cover.id)` (`air.rs:1273`);
- raid: not taken by another raid, and not a bomber a strike task of higher rank may use: `raid.rs:496-499`, with `strike_bombers` (`strike.rs:222`) and `ranks_above` (`strike.rs:245`);
- strike: not taken by any raid or strike served before: `strike.rs:298-303`. Note the raid's test is `is_none_or(|by| *by == raid.id)` and the strike's is `is_some_and(|by| *by != task.id)`: the same test, written two ways.

A group's hold is read the same way everywhere (`self.state.hold_on_group(m.id).is_none()`, `air.rs:1272`, `raid.rs:495`, `strike.rs:291`, `search.rs:200`, `look.rs`, `cover.rs`, `carrier.rs`).

**The lent bomber.** `self.turns.get(&base).filter(|t| t.group == m.id && t.lender == X.id).cloned()` and then "if lent, the role is Other": `raid.rs:515-521`, `strike.rs:307-312`. The raid maps a group to `RaidRole` by `whose(fighter, bomber, cover_may_use, true)` (`raid.rs:523`), the strike to `StrikeRole` by `if/else` (`strike.rs:313-326`); each role set has `Bomber`, `Fighter`, `CoverFighter`, `Other`. The test "is this group a fighter" is written in `raid.rs:505-513` and `strike.rs:303-306`, besides `Day::kind_of` (`air.rs:921-926`), which is the shared one.

**The fatigue line.** The sentence "`{g}, a bomber group of {lender} that can search, has fatigue {f} against the {level} of the {risk_text}; {turn words}`" is written in `air.rs:1347-1351` and `search.rs:362-366`; the sentence "`fatigue {f}, not above/above the {level} of the {risk_text}`" is written in `raid.rs:345-353` (`verdict_words`, private), `cover.rs:922-931` (its own copy, of the same verdict enum), `carrier.rs:2011-2019`, `strike.rs:335`. `raid.rs:345` and `cover.rs:922` differ in the third verdict: raid's says "at least the {share} of what it sent that the {risk} risk allows" and cover's omits the share.

**The rest and the search order for a searching group.** "If its fatigue is above the level it rests, else it searches; give the order only if its mission differs" is written in `air.rs:1455-1500` (a cover's searcher) and `search.rs:366-420` (a search task's group). The cover's fighter, `air.rs:1368-1402`, has the same "rest above the level" with its own words. Each builds a `serving(..).evidence(..).evidence(..).binding(..).worked(..).would_change(..).speaks_of(.., LimitKind::Risk).done()` reason with nearly the same words. The differences: the binding says "at {risk_text}" in the cover and "at the {risk_text}" in the search; the cover's worked words add "and a search group is never kept".

The same "wanted mission, and an order if it differs" in the doctrines that give no reasons of their own (the pure ones, group orders only): `carrier.rs:225-250`, `raid.rs:266-280`, `strike.rs:136-150` (`let wanted = if rests { AirMission::Rest } else { X }; if g.mission != wanted { orders.push(SetAirMission(wanted)) }`).

**The rest level.** `air::level_of` (`air.rs:65-71`) and `raid::rest_level` (`raid.rs:55-61`) return the same 30, 45 and 60. `raid.rs:54` says "the cover doctrine's (30, 45, 60)". Cover and every other doctrine call `rest_level` (`carrier.rs:197`, `carrier.rs:701`, `cover.rs:883`, `raid.rs:212`, `raid.rs:485`, `search.rs:269`, `strike.rs:133`, `strike.rs:279`); `air.rs:1208` calls `level_of`, which is private and tested alone (`air.rs:1790-1792`).

**The risk text.** `format!("{} risk", risk.name())`: `air.rs:1329`, `bombard.rs:557`, `carrier.rs:700`, `cover.rs:882`, `raid.rs:571`, `search.rs:270`, `strike.rs:280`. `stand.rs:143` (`risk_words`) is the same; `turn_back.rs:153` is "at {} risk"; `station.rs:708` is "the {} risk"; `ready.rs:73` (`risk_name`) is "preserve the force" for preserve and "balanced" and "press" (not `Risk::name`, `sim-core/src/command.rs:722`, which gives "preserve").

## 8. Withdrawing a task the staff formed

Five copies of the loop that marks the task and everything below it withdrawn at once, in the staff's own copy of the state (so the day's later passes do not serve it):

```text
for below in self.state.descendants_in_force(id) {
    if let Some(found) = self.state.intents.get_mut(&below) { found.withdrawn_day = Some(today); }
}
if let Some(found) = self.state.intents.get_mut(&id) { found.withdrawn_day = Some(today); }
```

at `beside.rs:211-218`, `follow.rs:442-449` (a withdrawal of a lost order's tasks), `follow.rs:579-586`, `island.rs:264-271`, `station.rs:515-522`. Each pairs it with a `StaffCommand { kind: CommandKind::WithdrawIntent { intent }, reason }` (`beside.rs:208`, `follow.rs:572`, `island.rs:255`, `station.rs:508`) and `if in_scope { self.lines.push("{} would withdraw {}: {why}.") }` (`beside.rs:200-205`, `follow.rs:575-578`, `island.rs:259-263`, `station.rs:511-514`).

**Which mechanism already does it.** `Day::withdraw_task` (`follow.rs:550-588`) does the whole, with the reason's evidence `why`, binding "`{task} is the staff's own task`" and a `would_change`. It is used by `follow.rs:534` and `deny.rs:371` (via `withdraw_base_task`, `deny.rs:354`). `station.rs:496-522` has the same binding string and nearly the same worked words ("so the staff withdraws {task}, the carrier task it chose for {fid} at {hex}"); `island.rs:231-275` and `beside.rs:195-220` word their own bindings ("`{id} has done its work`").

## 9. Tables of figures by risk

About 20 functions give a figure for each of `Risk::Preserve`, `Balanced` and `Press`:

| Figure | Where | Preserve, Balanced, Press |
| --- | --- | --- |
| rest level (fatigue) | `air.rs:65` `level_of`; `raid.rs:55` `rest_level` | 30, 45, 60 (both) |
| share of fighters over the base | `air.rs:75` `base_share_of` | 3/4, 1/2, 1/4 |
| rounds share short | `ammunition.rs:22` `rounds_share` | 3/4, 1/2, 1/4 |
| tubes allowed | `ammunition.rs:32` `tubes_allowed` | 0, half, all |
| held share of bombers | `raid.rs:65` `held_share` | 1/3, 0, 0 |
| least weight of a raid | `raid.rs:73` `least_weight` | 12, 6, 1 |
| stand-down share | `raid.rs:88` `stand_down_share` | 1/10, 1/4, none |
| fuel margin | `stand.rs:63` `margin` | 3/2, 6/5, 1 |
| break-off level | `stand.rs:73` `break_off` | 1/4, 1/2, 3/4 |
| kinds closed on | `carrier.rs:344` `closes_on`; `carrier.rs:355` `closes_on_words` | none, carrier, all |
| a lift turns back | `turn_back.rs:79` `turns` | always, if hurt, never |
| escort wanted | `escort.rs:255-259` (inline) | always, if a threat, never |
| hold's margin in days | `holding.rs:41` `margin_days` | 10, 5, 0 |
| men per man wanted | `take.rs:185` `men_per_man`; `take/coming.rs:37` `men_per_man_with_nothing_coming` | 3, 2, 1; 3, 1, 0 |
| attack share of fatigue | `take.rs:313` `attack_share` | 1/3, 2/3, 1 |
| rehearsal and loading | `ready.rs:84` `thresholds` | (100, 100, strict), (100, 100), (50, 50) |
| a strike's target kinds | `strike.rs:62` | per risk |
| a strike's contact age | `strike.rs:49`, `strike.rs:599` | per risk |
| the latest pulse a way may arrive | `way.rs:88` `latest_pulse` | the same pulse of the next day, the next pulse, the present pulse |

The shape is "a function from `Risk` to a figure, with the table in its doc comment and 'placeholders' said". It is the same shape everywhere; there is no shared type for it. Two tables give the same numbers for what may be a different thing: the pair `air::level_of` and `raid::rest_level` are one thing written twice (group 7); `air::base_share_of` and `ammunition::rounds_share` are not one thing and are written apart (3/4, 1/2, 1/4 are the same fractions by coincidence of the survey's reading; neither document says otherwise).

Other places select by risk without a table of figures: `doctrine.rs:1994` (a reason's words), `look.rs:146-160` (`risk_ask_words`), `stand.rs:854`, `stand.rs:870`, `station.rs:928`, `take.rs:2984`, `ready.rs:539`, `ready.rs:962`, `bombard.rs:797`.

## 10. Small words and look-ups

Each of these is a function or an expression of one to ten lines written more than once. "Copy" means a body that does the same thing.

**Words.**

- **Day or days.** `units::days_word` (`units.rs:58`), `units::days_word_of` (`units.rs:50`, for a `Fixed`), `reasons::days_word` (`reasons.rs:17`, private), `ready::days_word` (`ready.rs:65`, private), `look::days_words` (`look.rs:117`, "1 day" with the number), `island.rs:443` inline. `units::days_word` is the one named "the words for a quantity" (`units.rs:1-3`); `take.rs:46` imports `units::days_word`.
- **Hex or hexes.** `patrol::hexes` (`patrol.rs:103`), `reasons.rs:127-130` inline, `patrol.rs:763` inline, `waters.rs:25-30` inline, `turn_back::nm_words` (`turn_back.rs:95`, with the miles).
- **Pulse in words.** `sim_core::time::Pulse::name` (`sim-core/src/time.rs:58`) exists and gives "night", "morning", "afternoon". `stand::pulse_words` (`stand.rs:147-153`) and `follow::pulse_words` (`follow.rs:71-79`, which adds "the ... of day N") each write the match out again.
- **A capital letter.** `capitalised` at `holding.rs:779-785` and `turn_back.rs:618-624`. Two bodies of the same effect.
- **A land unit in words.** `unit_words` (`take.rs:210-212`, `pub(crate)`; `ready.rs:93-95`, private): `"{id} ({name})"`, both.
- **A base in words.** `reasons::base_words` (`reasons.rs:27`: "base:2 (Name)" for the side's or the enemy's) and `patrol::base_words` (`patrol.rs:280`: "Name (base:2) at (q,r)"): two functions of one name for two phrases. `take::base_text_of` (`take.rs:354`) wraps the first for a hold.
- **The waters.** "the waters within {distance} hexes of {hex}": `reasons.rs:175`, `deny.rs:183`, `follow.rs:147`, `search.rs:282`, `search.rs:289`, `patrol.rs:762`, `island.rs:982`, `targets.rs:89`.
- **A list of units with their day.** `available::list_words` (`available.rs:169`), used by `deny.rs:435`, `neutralise.rs:69`, `air.rs:899`, `doctrine.rs:309`, `planner.rs:223`; the same list made by hand: `carrier.rs:1905` (`named_with_day`).
- **A sentence form.** "`{intent_words}: {X} ... so the staff gives {id} no order.`" with `would_change("the day come")` or "the hold released": see group 2.

**Look-ups.**

- **The hex of a base.** 42 lines in 24 files call `bases().find(..)` (enemy bases not counted), most to take the hex, as `self.view.bases().find(|b| b.id == base).map(|b| b.hex)`; examples (`air.rs:1004`, `air.rs:1283`, `bombard.rs:704`, `carrier.rs:824`, `cover.rs:1034`, `holding.rs:129`, `holding.rs:414`, `holding.rs:651`, `lifts.rs:451`, `island.rs:845`, `look.rs:210`, `look.rs:220`, `look.rs:574`, `look.rs:773`, `order.rs:302`, `proposal.rs:114`, `projection.rs:121`, `raid.rs:389`, `ready.rs:237`, `search.rs:273`, `stand.rs:702`, `stand.rs:930`, `station.rs:786`, `station.rs:1149`, `take.rs:832`, `take.rs:1916`, `take.rs:2392`, `told.rs:96`, and more). Two functions do it with the enemy's bases as a second try: `island::hex_of` (`island.rs:276-288`) and `beside::hex_of_base` (`beside.rs:108-120`), which have the same body; `take.rs:1908-1911` does it inline. `SideView` has no method for it (`sim-core/src/view.rs`, searched for `fn base`).
- **A task force by id.** `view.task_forces().find(|f| f.id == id).cloned()` at 19 sites in `bombard.rs`, `carrier.rs`, `cover.rs`, `escort.rs`, `order.rs`, `ready.rs`, `stand.rs`, `station.rs`, `take.rs`, `take/coming.rs`.
- **The ships in a force.** 33 lines in 15 files name `ShipLocation::TaskForce(`; most are `view.ships().filter(|s| s.location == ShipLocation::TaskForce(force))` (`assemble.rs:386`, `assemble.rs:396`, `available.rs:49`, `cover.rs:246`, `lifts.rs:60`, `fuelling.rs:79`, `ready.rs:611`, `island.rs:859`, `stand.rs:167`, `turn_back.rs:188`, `take/coming.rs:215`, and `take.rs` at 14 lines: `take.rs:1462`, `1485`, `1518`, `1562`, `1797`, `1942`, `2223`, `3045`, `3306`, `4002`, `4087`, `4214`, `4405`). `stand::afloat` (`stand.rs:161`) is the one that returns each ship's fuel and class; `take/coming.rs:210` has its own `afloat` that answers a yes or no, and `assemble.rs:393` `has_ship_afloat` another, with the same body as `coming.rs:210-216` less the empty check.
- **The picture a doctrine reads.** `picture::picture_of(view, addressee)` (`picture.rs:13`) is the one function; it is called in eight files (`air.rs`, `bombard.rs`, `carrier.rs`, `cover.rs`, `escort.rs`, `stand.rs`, `station.rs`, `turn_back.rs`). `follow.rs:163-164` reads `self.area.contacts()` without it.

## 11. The fuel a passage needs

When the engine's forecast runs a ship dry it reports only what the ship had, so the staff works the whole passage's burn at the class's rate. `night::burn_of` (`night.rs:238-253`) does it: `miles.mul_div(fuel_capacity_t, endurance_nm)`, times the square of the speed over the cruise speed above cruise. Copies:

- `escort.rs:195-210`: the same formula inline (`if speed_kn <= class.cruise_speed_kn { Fixed::ONE } else { let ratio = ...; ratio * ratio }`, `route_nm.mul_div(class.fuel_capacity_t, class.endurance_nm)`), written out for `ctx.route_nm` and the speed asked, with `map_or(line.burned_t, ...)`. It does not call `burn_of`. It multiplies in another order: the base burn times the square of the ratio, where `burn_of` multiplies the base burn by the ratio and by the ratio again, so in fixed point the two may differ in the last place. It also differs from `burn_of` in that the miles and the knots are the staff's (`ctx.route_nm`, `speed_kn`), not the forecast's (`f.route_nm`, `f.speed_kn`).
- `night.rs:209-213` and `take.rs:2179-2183` call `burn_of`: the right use, two lines each.
- `stand::fuel_needs` (`stand.rs:317-339`) takes the forecast's `burned_t` times the margin and carries `runs_dry` as a flag (`ShipFuel::short`, `stand.rs:279-283`, is `runs_dry || aboard < need`); it does not call `burn_of`. `night.rs:215-220` sets `runs_dry: false` and the burn of the whole route as the need; `stand::fuel_needs` keeps the flag and the forecast's burn. The two read "short" the same, by different data.
- `station.rs:1105` calls `burn_of` for a passage out.

## 12. Reading the picture's contacts

Each doctrine that reacts to an enemy contact reads `picture.contacts()` into a struct of its own and ranks it by its own key.

| Doctrine | Struct | Read at | Rank |
| --- | --- | --- | --- |
| stand | `Sighted { number, hexes, ships }` (`stand.rs:84`) | `stand.rs:835-840` | (hexes, number) |
| escort | the same `Sighted` | `escort.rs:123-128` | (hexes, number), via `stand::threat` |
| bombard | a tuple `(hexes, number, ships)` | `bombard.rs:801-808` | sorted tuple |
| turn back | `Seen { number, words, kind, age, hexes }` (`turn_back.rs:61`) | `turn_back.rs:219-229` | (hexes, age, number), carriers only |
| carrier | `Held { number, hex, kind, age, distance_nm, in_waters }` (`carrier.rs:381`) | `carrier.rs:1089-1100` | (not in waters, kind, distance, number) |
| cover (carrier) | tuple of number, hex, distance | `cover.rs:804-818` | by distance and kind |
| station | tuple of number, hex, age | `station.rs:674-682` | carriers inside the age |
| follow | `Held { number, hex, count, kind, age, day, pulse }` (`follow.rs:82`) | `follow.rs:163-180` | per rule |
| air | `Threat { hex, words }` | `air.rs:1133-1141` | none |

Two `Held` structs of the same name, in `carrier.rs:381` and `follow.rs:82`, hold different fields. `contact_words(&picture, number)` (`picture.rs:30`) is the one place that words a contact; every row above calls it. The age limits are named constants in different places: `CLOSE_MAX_AGE` (`carrier.rs:342`, used `carrier.rs:452`, `carrier.rs:494`, `cover.rs:805`, `station.rs:675`), `FRESH_PULSES` and `CLEAR_PULSES` (`turn_back.rs:47`, `turn_back.rs:51`; the first is carrier's `CLOSE_MAX_AGE`), `fresh_contact_max_age_pulses` (a figure read from the view, `follow.rs:216`), `strike_contact_max_age_pulses` (`strike.rs:284`, `carrier.rs:1897`).

## 13. Hours and days

`Fixed::from_int(24)` as the hours of a day is written at `stand.rs:134` (`usable_day`), `night.rs:46` (`night_hours`), `planner.rs:797-798`, `doctrine.rs:788`, `take.rs:3120`, `station.rs:1291`. `units::HOURS_PER_DAY` (`units.rs:9`) and `units::ceil_days` (`units.rs:26-34`) are the mechanism. `stand::usable_day(today, hours)` is `today` plus `ceil_days(hours)`, but at least one day (`stand.rs:133-143` takes the integer part, adds one if there is a remainder, then `max(1)`); `ceil_days(0)` is 0. So they agree everywhere except at 0 hours, where `usable_day` is the day after (`stand.rs:1928`).

## What already exists, for the architect's reading

These are the mechanisms the copies above sit beside. Each does one piece of what is repeated, and the survey lists where it is not used.

| Mechanism | Where | Does | Not called by |
| --- | --- | --- | --- |
| `Day::in_priority_order`, `released`, `plan_of`, `in_scope`, `target` | `air.rs:626`, `644`, `640`, `610`, `615` | the loop preamble | the priority key at `search.rs:190`, `strike.rs:246`, `morning.rs:239` |
| `Day::form_under` | `island.rs:146` | forms a staff intent, with its own plan | the 11 other formers (group 3) |
| `Day::withdraw_task` | `follow.rs:550` | withdraws a staff task | `beside.rs`, `island.rs`, `station.rs` (group 8) |
| `Day::notice`, `Day::waits`, `Out::notice` | `ready.rs:215`, `air.rs:822`, `handin.rs:84` | a no-order with a notice | the inline `StaffNotice` literals (group 4) |
| `available::*` | `available.rs` | may a unit be used, and the words of its day | nothing wholly bypasses it; the reasons built round it are copied (group 2) |
| `reasons::serving`, `force_held_words`, `base_held_words`, `hold_words` | `reasons.rs:271`, `63`, `53`, `404` | reasons | one wording of "held" is not `hold_words` (group 2) |
| `stand::threat`, `outnumbering`, `fuel_needs`, `needs_words`, `hours_to`, `usable_day`, `margin`, `break_off`, `afloat`, `silence_order` | `stand.rs` | the sortie's parts | the hand-written threat in `bombard.rs:796` |
| `night::burn_of` | `night.rs:238` | the burn of a whole passage | `escort.rs:195` |
| `units::*` | `units.rs` | days, tons, a rate | the hour arithmetic of group 13 |
| `picture::picture_of`, `contact_words` | `picture.rs` | the picture and the contact's words | none, but the contact structs differ (group 12) |
| `raid::rest_level`, `held_share`, `can_send`, `least_weight` | `raid.rs` | the bomber's figures | `air::level_of` is the same figure |
| `sim_core::time::Pulse::name`, `Risk::name` | `sim-core/src/time.rs:58`, `command.rs:722` | words | `stand::pulse_words`, `follow::pulse_words`, `ready::risk_name` |
| `CommandState::forms_own_plan`, `hold_on_force`, `hold_on_group`, `groups_on_chain` | `sim-core/src/command.rs:2212`, `2549`, ... | state look-ups | see groups 2, 3, 6 |

## What could be shared, one line each, for the architect to plan from

Not a design; a list of what the copies have in common. The order is the ranking above.

1. The sortie: the threat, the speed within the night, the fuel and ammunition, and the day it may be used again, as one thing that bombard and stand both ask (groups 1; and the second `serve_from_sea`).
2. The four-way preamble of a task served at a force (gone, entering, waiting, held), returning the reason or nothing (group 2); and the two wordings of "held" read as one.
3. Forming a staff intent: one function, of which `form_under` is the start (group 3).
4. Handing in a reason with a notice that rests on it, and `hand_in_bombard` and `hand_in_stand` as one function (group 4); `Out` of bombard and stand as one type.
5. The "serve each intent of a kind in force" loop, with the priority key once (group 5).
6. The bases and groups a base task may use, read once for deny and neutralise (and their "cannot meet" reasons), with the groups' filter once (group 6).
7. The air group's claim on a group, its role by doctrine, its fatigue words and its rest order (group 7); `air::level_of` and `raid::rest_level` as one.
8. Withdrawing a task, with `withdraw_task` as the one (group 8).
9. A table of a figure by risk as one shape (group 9).
10. The small words, `Pulse::name`, `Risk::name`, days and hexes in the plural, `capitalised`, `unit_words`, and the look-ups of a base's hex, a force by id and the ships of a force (group 10).
11. `burn_of` for every passage's burn (group 11).
12. The contact the picture holds, read once into a type that the doctrines rank each their own way (group 12).
13. Hours to days through `units` (group 13).

## What the survey did not do

- It did not read `take.rs` (4,442 lines) line by line. Its repeated shapes were found by search (the force preamble at `take.rs:2349` and `take.rs:2637`, its 14 ship look-ups, its notices); its internal repetition (the lift's checks, the landing, the many `not_on` returns) is not surveyed and is likely large.
- It did not compare `cannot_serve` (`patrol.rs`), `cannot_carry` (`take/coming.rs`) and the "cannot bring enough" reasons of `take.rs` and `lifts.rs` with `cannot_deny` and `cannot_neutralise`.
- It did not read the tests. Many tests repeat a small builder (`fx`, `held`, `seen`, a `Day` made by hand); they are not counted.
- It did not run anything. The page is read from source at 6a25c144; whether a merge of two copies would change a recorded reason or a hash is not known, and is the architect's to settle with class 2 or 3 per decision 0233, item G ("Any change from it is 2 at least, with every recorded game and proof file untouched").
- The "differences" it names between copies are read from source. Where it says a difference "may be deliberate", it found no comment or decision number in the code that says so; where a comment or number is there, the page gives it.

## The architect's reading, and the plan made from it (Nov 29, 2026, pull request 831)

**The reading.** About 25 of the page's claims were checked against the source at 6a25c144, which is `crates/sim-staff` as it stands on `origin/main` at c20c053f: the order `Day::run` serves the doctrines in; the preambles of `serve_bombard`, `serve_stand` and `serve_carrier_with` read side by side; `hand_in_bombard` against `hand_in_stand` by `diff` (they differ in the name and one comment); the two `Out`; `Day::notice` against `Day::waits`; `form_under` against `holding.rs:693`; every site of `next_intent_number`, `FormIntent`, `StaffNotice {`, `withdrawn_day = Some`, `hold_on_force` and `in_priority_order` counted by search; `forms_own_plan`; the threat rule in `stand.rs` and `bombard.rs`; `level_of` against `rest_level`; `usable_day` against `ceil_days`; `burn_of` against `escort.rs:195`; `hold_words`; the five loops of group 5; `withdraw_task` against `island.rs:231`; and two of the places of `take.rs` that group 2 names. The page is accurate. Five things were corrected in place on this reading: the count of files (46, not 48); the carrier doctrine's own words for a force that is gone; the fourteenth call of `next_intent_number`; the count of group 9 in the ranking, which disagreed with its section; and the order of multiplication in `escort.rs`, which makes that copy not the same arithmetic as `burn_of`. Line ranges in groups 2 and 3, which the author gave as approximate, were right to within a line or two wherever they were checked. `take.rs` was not read line by line by the survey or by this reading, and groups 6, 7, 9 and 12 were read in part only.

**What a change from this page may and may not move.** Item G: "Any change from it is 2 at least, with every recorded game and proof file untouched." Read against the code, that binds two things, and a step that would break either is not a step of this plan.

- *The hashes.* A reason's words are not in the world's hash (`hash_world` counts the events and does not read them, and does not read what the staff handed in), so a change of wording alone moves no pin. What moves a pin is a change in the number or the order of what the staff hands in: its commands, whose order gives each new intent its number, its orders, and the reasons and notices that become events. Every step below keeps that number and order. It is shown by `tests/golden/pinned_hashes.txt` and every file under `crates/sim-cli/tests/run_baseline/` standing unchanged.
- *The words.* A reason's words are recorded: in the events baselines (`crates/sim-cli/tests/run_baseline/*.events.txt`; those of 41b, 41c, 65, 66 and 74 carry sentences of group 2's preamble), in the recorded games (`crates/sim-cli/tests/recorded_games/`, `stage_2b_seat_sonnet/save.json` and `legibility_haiku/reasons.json` among them), in the expected strings of `tests/` and `crates/sim-staff/tests/`, in `table/check_screen.py`, and in the proof folders under `scripts/`. Every step below keeps every reason, line of a proposal and notice word for word. So no step joins two wordings into one.

**What every step is held to.** Each is class 2 under decision 0233, item 6, "a refactoring of a crate's `src` with every hash as it is", and changes nothing the game does, so none has a record; what is built is noted at the end of this page. Each is one pull request by one developer, and the architect reads it before it is merged. He is shown, in the pull request's description: that every path changed is under `crates/sim-staff/src`; that no file under `tests/`, a crate's `tests/`, `data/`, `table/` or `scripts/` is changed; that `cargo test --workspace` passes with no test changed, removed or loosened but the one named below; and, wherever a line that makes a string was touched, the old line and the new side by side. A copy that cannot be brought to the shared function without a change of words or of order is left as it is and named in the description; nobody changes an expected string to make a step pass. `sim-core` is not changed by any step: no method is added to `SideView` or `CommandState` for this.

**The steps, in order.**

| Step | Class | What is shared | Groups | What moves |
| --- | --- | --- | --- | --- |
| 1 | 2 | The copies that are one function already: `hand_in_bombard` and `hand_in_stand` as one, with one `Out`; `Day::waits` calling `Day::notice`; `air::level_of` gone for `raid::rest_level`; one `capitalised`, one `unit_words`; `stand::pulse_words` gone for `Pulse::name`; `island::hex_of` and `beside::hex_of_base` as one; the priority key written once and read by `search.rs:190`, `strike.rs:246` and `morning.rs:239`; the marking of a task and what is below it as withdrawn, as one private function called by the five sites of group 8, each keeping its own reason | 1, 4, 5, 7, 8 and 10, each in part | Nothing recorded. One unit test inside `src`: `levels_and_shares` (`air.rs:1788`) asserts `rest_level` where it asserted `level_of`, its numbers as they are, on the architect's word given here |
| 2 | 2 | Forming a staff intent through `Day::form_under`: the eleven sites that write the literal out, and `holding.rs:693`; the take's (`take.rs:745`) through a form of it that takes the limits. The inline `StaffNotice` literals of group 4 through `Day::notice`, where the borrow of `out` allows | 3, 4 | Nothing recorded, on two conditions the developer shows for each site: `forms_own_plan` is false there, and nothing is pushed to the hand-in's commands between the site's insert and its `FormIntent`. A site that fails either is left |
| 3 | 2 | The preamble of a task served at a force's level, as one function for `serve_bombard`, `serve_stand` and `serve_carrier_with`, giving the reason or nothing; the carrier's two differences of wording are its parameters. `ready`, the take, `assemble`, `escort` and `cover` are not brought in: their words differ | 2 | Nothing recorded. The two wordings of "held by the commander" stay two |
| 4 | 2 | The sortie of bombard and stand: the contact that stops a sortie at preserve chosen through `stand::outnumbering`, bombard keeping its words; the speed within the night as one function for the two inline copies; the fuel line; the orders pushed at the end | 1 | Nothing recorded. Group 1 is read again against what decision 0247 leaves before the step is briefed, since 0247 changes the speed a force goes at in these same functions |
| 5 | 2 | The bases and groups a base task may use, read once for deny and neutralise (the ten lines at `deny.rs:104` and `neutralise.rs:85`), and the shape of their "cannot meet" reasons, each keeping its nouns and its bracket | 6 | Nothing recorded |
| 6 | 2 | The look-ups: the hex of a base (42 lines), a force by its id (19), the ships of a force (33), as functions of `sim-staff` over the view | 10 | Nothing recorded. It changes `take.rs` at its look-ups and nowhere else |

No step moves a recorded reason, a pinned hash, a golden file, a baseline or a recorded game. A pull request for a step in which one of them has moved is not that step: it stops and comes back to the architect.

On step 2's first condition this reading found, and the developer confirms: the kinds formed at the eleven sites are a cover, a bombardment, a carrier task, a raid, a stand, a readying of a landing and, at `holding.rs:536`, a "keep supplied" under a hold that `hold_supply` sends there only where no island is on the hold's chain (`holding.rs:660`); `forms_own_plan` is true for none of them.

**What is not taken, and why.**

- *The two wordings of "held by the commander"* (group 2). Joining them changes reasons recorded in the events baselines, a recorded game, the tests and the table's check, which item G forbids. If the designer wants one wording it is a change to what the game says: class 2 with a short record that names those files, read by the architect. It is not asked for here.
- *`escort.rs:195` through `burn_of`* (group 11). The two multiply in a different order and may differ in the last place of a fixed number, which could move a hash. Left as it is.
- *`usable_day` through `ceil_days`* (group 13). They differ at 0 hours, as rule 11 has it. Left; the literal 24 is not worth a change.
- *The three rules for a speed within the night* (`speed_for`, `speed_from_sea` and the inline choice; group 1). They are three rules, two of them under decisions 0130 and 0192, not one rule written three times, and decision 0247 is changing them.
- *The loop that serves each intent of a kind* (group 5), beyond the priority key. Twelve lines in five places; a function that takes a closure over the day saves little and reads worse.
- *The claim on a group, the roles and the fatigue words* (group 7), beyond `level_of`. Cover, raid and strike share a pool by three different rules, and the words differ by doctrine. One claim for all three is a design, not a clean-up; if it is ever wanted it is a rule's plan, class 3.
- *A type for a table by risk* (group 9) and *one type for a contact read from the picture* (group 12). A function from the risk to a figure is already the simplest form, and each doctrine reads different things of a contact. The two structs named `Held` stay.
- *`take.rs` within itself.* Not surveyed. A survey of it is asked for only if work on the take shows the need.

**When.** The survey and this plan are what stage 5 waited for from item G; the steps themselves are not a condition of stage 5's games. No step is merged between the day stage 5's record fixes its build and the last of its games. Steps 1 to 4 change `bombard.rs`, `stand.rs` and `carrier.rs`, which decision 0247's build is in, so no step begins before 0247 is merged (two developers never edit the same files at the same time); they are then taken one at a time, each from `origin/main` as the last left it. Line numbers on this page will have moved by then: a brief names functions, not lines.
