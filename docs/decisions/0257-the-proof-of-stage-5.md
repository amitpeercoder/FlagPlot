# 0257: The proof of stage 5: the 39 days by intent and by unit orders

Status: a plan by the architect, written on Nov 30, 2026, before any game of stage 5 is played and before its build is fixed. It is stage 5's own record (`docs/step3-spec.md`, "The proof", and "For the stage briefs", Stage 5). Class 3 (decision 0233): it sets the mark a stage is judged by. It changes no rule of the game and no figure. Written as 0256 and renumbered 0257 the same day, another record having taken 0256 in an open pull request. Read by a reviewer who had not seen it written, and amended on that reading ("Amended on review", at the end). It asked the designer's word on the seven questions at its end, and he answered them on Nov 30, 2026 ("The designer's answers"): six as recommended, and the player Sonnet where the architect recommended Opus. Approved. Nothing is built and nothing is played.

Summary: The plan for the proof of stage 5, written before a game: one model, Sonnet on the designer's answer, plays the Allied side of the 39 days on five seeds each way, by intent alone and by unit orders alone, each game a session of its own, against the engine's staff for Japan; by intent the median of the five differences in the Allied margin on the scale of decision 0251 must be no worse than 20 points below, the decisions given fewer than a tenth, and no supply line lost, carrier spent for nothing or place lost in more games than by unit orders; the prompts, the tools of each, the seeds, the budget and what is done with a game not finished are fixed here; the build is fixed by commit after decisions 0247, 0249, 0250 and 0253 are merged and after a rehearsal of each way on another seed, of which the game by intent is the model's game of the 39 days owed since stage 3, reported and not judged; no result is read against history's line, which is printed beside each

Standing: Approved by the designer on Nov 30, 2026, with his seven answers (six as recommended; the player is Sonnet, where the architect recommended Opus, at the cost that a pass says less); a plan by the architect, reviewed and amended the same day; class 3; the harness built (pull request 868) and the record amended on the architect's reading of it ("Amended on the harness", and `as-built/`); nothing played, the build not fixed

## Why it is written first

The spec has the proof fixed before a game is played: "the model and its version, separate sessions, the prompts, what each is shown, the tools each has, the opponent, the seeds, the budget, and what is done with a game not finished", and the margin "fixed beforehand". A mark chosen after a result is no mark. This record is that fixing. Where it leaves a blank (the commit, the model's version) it says who fills it and when, and nothing else moves after the designer's word but by an amendment made before the first judged game.

It is also the designer's bar of Nov 14, 2026 written as a rule that can fail: "The proof's bar is no worse, in far fewer decisions. The claim is that delegating costs nothing."

## The order of work, ruled

Four things were open: the model's game of the 39 days by intent alone, owed since stage 3 (decision 0153, "Owed"); this record; and two rules of the staff that move the 39 days and are not merged, decision 0247 (the staff cruises unless it chases) and decision 0253 (the supplies of one order share its ships).

1. **Decisions 0247, 0249 and 0250 are one pull request** (decision 0249's summary: "The three decisions are built and merged as one pull request"). Decision 0249 as it stands changes the Coral Sea and no file of the 39 days; decision 0250 changes how a carrier force searches, on every map. So what moves the 39 days from that pull request is 0247 and 0250, and stage 5 waits for the one pull request, not for 0247 alone.
2. **Stage 5's games wait for that pull request and for decision 0253.** A proof played on a staff that sprints its destroyers dry, searches only where it happens to stand and sends its one force whole to one base would be a proof of rules already ruled out, and decision 0253's own words are that it merges before stage 5's record fixes its build or after the last game, never between. Before is the only one of the two that serves the proof: men lost unfed are a line of the scale.
3. **The model's game waits too, and is played on the build stage 5 will use.** Its worth to stage 5 is as the rehearsal of the intent arm: the prompt, the seat, the budget, how long a game takes, what an unfinished game looks like. A rehearsal on another staff would confound what it finds with faults already planned away, and as a recorded game its account would be untrue of the game within days, as happened to the first full-slice game on Nov 14, 2026. So it is played once, on `main` after decision 0253 is merged, on a seed the proof does not use. The way by unit orders is rehearsed beside it, on the same seed: a prompt and a budget tried on one way only would be fitted to that way.
4. **This record does not wait.** It is a plan. It is reviewed, put to the designer and merged now; the commit and the model's version are written into it by an amendment when the build is fixed (below). The harness (below, "What is built for it") is built now too: it touches no file of decision 0247's or 0253's builds.
5. **Stage 5 waits for nothing else.** The enemy's approaches (decision 0161, step 10), the six steps of the doctrine clean-up, an operation in phases (decision 0248), two seas (decision 0246), the order paper's stage that adds a field to `preview` (decision 0252), costs (i) and (ii) of the supply staff, and any rule now a draft in another session: each is in the build if it is merged before the build is fixed, and held until the last game is reported if it is not. None is waited for. The manager is asked not to start one whose merge would fall inside the hold.

The order from here to the first judged game:

| Step | What | Who | Waits on |
| --- | --- | --- | --- |
| 1 | This record: reviewed, the designer's answers, merged | architect, Amit, manager | nothing |
| 2 | The harness: the scenario file in full, the seat, the reader of a game, each tested (class 2) | a developer; the architect reads | step 1 |
| 3 | Decisions 0247, 0249 and 0250 merged, and what moves read by the architect | their own session | nothing here |
| 4 | Decision 0253 built and merged | a developer; the architect reads | step 3 |
| 5 | The spread of the margin measured again on that build, seeds 3001 to 3200, and written into this record beside the figures below; the mark does not move for it | manager; the architect reads | step 4 |
| 6 | The rehearsal, on seed 1942: the model's game of the 39 days by intent alone, recorded, and a game by unit orders, kept; both reported, neither judged (class 2) | manager, by the brief below | steps 2 and 4 |
| 7 | The architect reads the rehearsal's report. A fault of the harness (the prompt, the seat, the budget, the launch) is mended by an amendment here, equally for both ways. A fault of the doctrine goes to the designer: mend it first, by a record of its own, after which step 5 is done again; or go on and have it named in the proof's report. No model plays the rehearsal a second time: after a mend the recorded game is made again by script, as every recorded game is | architect, Amit | step 6 |
| 8 | The build is fixed: the commit and the model's version are written into this record, and the hold begins | architect | step 7 |
| 9 | The first judged game | manager | step 8 |

## What is played

- **The scenario.** The 39 days, 7 August to 14 September 1942, in the arrangement the table gives a person against the engine's staff: `data/scenarios/the-scale/07b_slice_submarines.toml`, the staff's setup with the table's rear bases and submarines, on the scale of decision 0251. A game kept as a file of calls cannot name an overlay (decision 0251, rule 10), so the games are played on that file written out in full, `data/scenarios/the-scale/07b_slice_submarines_in_full.toml`, made by `sim-cli resolve` and held to its overlay by scenario 141 (below). It is named in the amendment that fixes the build by its hash as a game file records it.
- **The seat.** The Allied side, at the area (`--at area`, the default), command levels off as the file has them. The file gives the Allied side no intent and no order: what the side does is the seat's doing.
- **The opponent.** The engine's staff for Japan, at the doctrine version of the fixed commit, from what the file states for it on day 1 and nothing more: control island 1, Guadalcanal; control island 2, Tulagi; leave to prepare and leave to launch. No one plays the Japanese seat.
- **A limit of the opponent, said plainly.** This opponent is weak. On today's build (5497101c), over seeds 3001 to 3200, the Allied staff from the same two intents scores a median margin of 77.9 against a Japanese side given nothing and 121.0 against the Japanese staff: the Japanese side does worse from its intents than from none, which is stage 3's named miss (decision 0153, "Closed") and conditions 3 and 13 of stage 4's. Decisions 0247, 0250 and 0253 move these figures, and step 5 measures them again. The proof is of commanding by intent against commanding by unit orders in front of the same opponent, and it says nothing of how good that opponent is. There is no other: the record's own orders for Japan are in a file with no staff's setup, and a model in the Japanese seat would make a game that is two models' and not one's.
- **The side not played.** The Japanese seat is not played in stage 5 (question 3). Its supply staff's misses are named and open (decision 0253, then costs (i) and (ii)); a proof from that seat would measure them a third time.

## By whom

- **One model plays every judged game,** both ways: Sonnet, on the designer's answer to question 2, at the version the harness reports on the day the build is fixed, written into this record with the commit. The claim is of the same player commanding two ways. The architect recommended Opus, the strongest player ten games could be afforded with; the designer chose Sonnet, which most of the recorded games were played by. What that costs is said beside his answer: a weaker commander by unit orders, so a pass says less.
- **Each game is a session of its own,** started with the prompt below and nothing else: no memory, no file, no word of another game or of this record. No session plays two games. The manager starts each, relays nothing between them, and answers no question a player asks: a player that asks is told "Decide yourself and go on."
- **How a session is started is part of the proof, and is fixed with the build.** A session started in this repository is handed its `CLAUDE.md`, the user's memory and the state of git, which is a word of this record. So a player's session is started in the game's own folder, outside the repository and with no `CLAUDE.md` above it, with no memory, and with leave to do two things only: run `./seat`, and read and write `notes.md` there. With that leave a game cannot be spoiled by a stray command; it can only be refused one. The exact line that starts a session (the client and its version, the model, the effort, the leave, the time allowed one call) is written in `scripts/stage-5/README.md`, read by the architect, used for the rehearsal, and copied into the amendment that fixes the build. It is the same for both ways and every game.
- **One version of the model plays all ten.** A game played on another version is void and is played again on the fixed one. If the fixed version can no longer be had before the ten are done, the proof stops and comes back to the architect; no game already played is kept beside games of another version.
- **The same model plays the rehearsal** (below), each way in a session of its own.
- **The manager runs the games; a developer builds the harness; the architect reads the report and writes the reading.** None of them plays.

## The two ways

A player reaches the game through one command, the seat (`scripts/stage-5/seat`, below), which passes a call to `sim-cli play` on the game's own file and refuses a tool that is not on the list of the player's way. A refused tool never reaches the game and is not kept.

| | By intent | By unit orders |
| --- | --- | --- |
| Reads of both | `get_briefing`, `list_forces`, `list_contacts`, `list_bases`, `get_entity`, `measure`, `explain`, `events`, `intelligence`, `queued`, `report` | the same |
| The clock, both | `end_day`, `run`, `set_interrupt`, `acknowledge` | the same |
| Commanding | `set_intent`, `withdraw_intent`, `set_limit`, `set_leave`, `hold`, `release`, `approve`, `cancel_plan`, `set_pursuit`, `answer_pursuit`, `take_back` | `issue_orders`, `take_back` |
| Asking the staff | `command_state`, `plans`, `preview`, `propose`, `order`, `staff_orders`, `why`, `trial`, `trials` | none |
| Refused by the seat | `issue_orders` | every tool of the two rows above but `take_back` |

A tool the fixed build has that is not in this table is placed by the architect in the amendment that fixes the build, by the same rule: a read of the side's own picture is both ways'; a tool that commands the staff or asks it anything is intent's alone.

Why the staff's answers are kept from the player by unit orders: `preview` and `trial` of a draft intent show what the staff would order, and a player who copies that out is commanding by intent with more typing. With no intent in force the staff hands in nothing (`docs/commands.md`, on `sim_staff::staffs()`), so the side by unit orders is moved by its orders and by nothing else. `measure`'s question `choices` stays with both: it is what a unit does of itself under the rules, with or without a staff, though the tool's words call it "your staff". `report` stays with both: it lists the interrupts that fired, which are the clock's, and with no intent in force it holds nothing of a staff. Several tools' descriptions speak of `set_intent` to a player who has not got it; the descriptions are the game's and are not rewritten for the proof.

**What each is shown.** The seat's `--tools` (each tool of its way with its description and input schema, as the game lists them) and the answers of the tools. Among those answers is the briefing, which gives the mission and what each side is scored for, with the points (decision 0183). Nothing else: no rulebook, no record, no file of the repository, no account of another game. Both ways are shown the same.

**What neither can be kept from.** A model knows the history of Guadalcanal. It knows it both ways.

## The prompt

One text, with one paragraph that differs. It is given word for word; `{WAY}` is replaced by the paragraph of the game's way.

> You command the Allied side of a game of Flag Plot, an operational wargame of the Pacific War, for the whole of its 39 days, 7 August to 14 September 1942. Carry out the mission the game's briefing gives you, as well as you can.
>
> You reach the game through one command, run in the directory you are started in:
>
>     ./seat TOOL [ARGUMENTS_JSON]
>
> `./seat --tools` prints the tools you have, each with its description. Read it first. Everything you may know of the game comes from those descriptions and from the tools' answers.
>
> {WAY}
>
> The rules of this sitting:
>
> 1. Run no other command and read no file, but for your own notes (rule 2). Do not look at any other file on the disk or at the web.
> 2. You may keep notes for yourself in `notes.md` in the directory you are started in, and read them back. If your session ends before the game does, another session is started with this same text and those notes, and nothing else.
> 3. The game is over when a tool's answer says so. Do not stop before that, and ask no one what to do: decide yourself. You have 1,500 calls that the game keeps. `./seat --tools` is not counted. The seat tells you when 150 are left.
> 4. When the game is over, give your account as your last message: what you took your mission to be; what you did and why; what the tools would not let you say or do; what you could not find out; and what you would do otherwise.

`{WAY}`, by intent:

> You command by intent alone. You tell your staff what you want (`set_intent`), set limits on it, hold units back from it, and approve or withhold what it prepares; the staff orders the units. You give no order to a unit: `issue_orders` is not among your tools.

`{WAY}`, by unit orders:

> You command by orders to units alone. You order each force, air group and land unit yourself with `issue_orders`. You have no staff: the tools that state an intent or ask a staff anything are not among yours.

The prompt does not give the seed, and the seat does not show it.

## The seeds and the number of games

- **Five seeds, 6001 to 6005, each played both ways: ten judged games** (question 4). A game by intent and the game by unit orders on the same seed are a pair.
- **No one runs those seeds before the build is fixed,** on any file of the 39 days, with a staff or without: not the model, not a developer, not a script. The measurements this record rests on used seeds 3001 to 3200.
- **The spec's rule, and how far it is kept.** "The games of the test are not the situations the doctrine was improved on." The doctrine was built and proved on the 39 days, seeds 1 to 1,000 (decisions 0153 and 0161), and on seeds 1942 and 2001. The proof's seeds are none of those. The scenario is the same one: the spec names the campaign as the proof's ground, and there is one campaign. What differs from every game the doctrine was read on is the seed and the Allied commander.
- **The order of play** is by seed, and within a seed the way played first alternates: 6001 by intent first, 6002 by unit orders first, and so on. Games may run at the same time; none knows of another.

## The budget, and a game not finished

- **Calls.** 1,500 calls that the game keeps, for each game, both ways. The seat counts them, says so when 150 are left, and refuses the player's 1,501st.
- **The time of a call.** `sim-cli play` plays the whole file again before each call, and a kept game plays every `trial` in it again (decision 0178, rule 20). Only the player by intent has `trial`, so only his calls grow slow with them. A call that runs past the time allowed one call is not a session's end: the seat stops it, says whether it was made, and the player goes on. The game keeps a call in its last moments, so a call stopped then is in the game: the seat reads the game's file once the call is dead and says the call was not made, or that it was made and its answer is lost and it is not to be repeated. The time allowed one call is 100 seconds, under the two minutes at which the client stops a command itself. The rehearsal measures the time of a call as each game grows. If a call by intent passes a minute, the architect amends the sitting before the build is fixed (a limit on the trials of a game, or a seat that holds the game open) so that no game by intent is left unfinished by the cost of its own tools.
- **Sessions.** A game is one session where it can be. If a session ends before the game is over (its context, an error, the harness), the manager starts another of the same model with the same prompt in the same folder, where the player's `notes.md` is. The game's own file is kept by the seat in a folder the player's leave does not reach, and its header holds the seed. At most three sessions a game.
- **A game not finished** is one whose last session ended, or whose calls ran out, before day 39 was resolved. The manager then calls `run` until the game is over, on the game's file and past the seat's count, with no command or order of his own: the staff goes on serving what stands, and units keep their last orders. It is scored as it then stands and marked not finished.
- **A game not finished counts, and may not decide.** Running a game out is kinder to the way by intent: a staff goes on serving what stands, and units without one sit. So the four marks are read twice, each reading giving one word, passed or not passed: once over every pair that has two scored games, and once over the pairs in which both games finished. In each reading the median, the sums of the second mark and the counts of the third are of that reading's pairs alone. The result is then, in this order: "not shown" if fewer than three pairs finished; "not shown" if the two readings give different words; otherwise the word they both give. "Not shown" is not a pass, and its cause is reported.
- **A game spoiled.** The manager reads each session's own record of what it did. The session's leave should make this empty; if a player none the less ran a command other than the seat, or read or wrote a file other than its notes, the game is void: it is reported, and the seed is played again that way once, by a new session. Reading and writing `notes.md` is no fault, however it is done. A second void game on the same seed and way leaves that pair with one game: it is in neither reading, and it counts as a pair not finished.
- **The budget may be amended once,** on what the rehearsal shows, before the build is fixed, and equally for both ways. It is a figure of the sitting and not of the game.

## What a decision is

The spec: "A decision is one intent, limit, hold, override or approval, or one unit order, however the tools batch them. Commands given, decisions that took judgement and calls made are reported apart."

Read from each game's file of calls, by a script written and tested before the games:

- **Calls made:** every call the game kept.
- **Commands given:** by intent, each call of a commanding tool of the table above; by unit orders, each order in the list of each `issue_orders` call, and each `take_back`. One that the game refused is counted: it was decided and given. `end_day`, `run`, `set_interrupt` and `acknowledge` are the clock and are not counted, though the game queues an interrupt among its commands. A `take_back` is counted either way: taking a thing back was decided.
- **Decisions, as the proof counts them,** are the commands given. This is the spec's decision.
- **Decisions that took judgement** are the commands given less the repeats: a command or an order that is word for word the last one the seat gave to the same unit, or on the same intent, is a repeat. Reported beside the count, with the share worked on it too. It judges nothing.

## The mark

The proof is passed when all four hold. Each is fixed here.

**1. The score: no worse, by 20 points.** For each pair, the Allied margin of the game by intent less the Allied margin of the game by unit orders, each as `sim-cli` prints it for the finished game on the scale of decision 0251. The median of the differences is no lower than -20. Of an even number of pairs the median is the mean of the two middle ones. A difference of exactly -20 meets the mark.

Why 20. It is the least the margin moves when one end of a mission goes the other way: Tulagi changing hands, or a fleet carrier sunk (decision 0251, rule 7, the footing of its lowest level). A cost smaller than that is one the scale does not call a different result. It is 2,000 men, 200 aircraft or 2,000 tons landed, and half of what Lunga changing hands moves. The designer's bar is "no worse": the margin is the room the bar is given for chance, and a smaller one would ask more of five games than they can say (below).

Why the median. One game in which a carrier is lost to a single hit moves a mean of five by 4 points and more; the median reads what the pairs mostly did. A bad game is not hidden by it: every pair is printed, the mean is printed beside the median, and the third mark below reads each game.

**2. The decisions: fewer than a tenth.** The decisions of the games by intent, added, are fewer than one tenth of the decisions of the games by unit orders, added (question 5). If the games by unit orders hold no decision the mark is not met. The spec asks "fewer than a set share" and the target says "a fraction"; the designer's word is "far fewer". A tenth is the least share that the architect would call far fewer without argument.

**3. The operational measures: no failure in more games than by unit orders.** The spec: "A better score never hides a supply line lost or a carrier spent for nothing: the operational measures are judged with it." Three failures are named, each read for every game from the umpire's export of it, and each counted in games by intent and in games by unit orders. No count by intent is above its count by unit orders.

- **A supply line lost:** U over L is more than one in twenty, where L is the men the Allied side landed in a hex whose base was not then its own and U is those of them lost unfed, as `scripts/0159-proof/hunger.py` reads them and decision 0161's condition 3 uses them, made of the one game (not the count G of `scripts/unfed/unfed.py`, and not its `--all`). A game in which the side landed no such man has no line to lose and does not fail here; the third failure holds it.
- **A carrier spent for nothing:** the game's result counts an Allied ship of the engine's kind `carrier` under the Japanese side's `ships_sunk`, and counts no Japanese ship of that kind under the Allied side's `ships_sunk` or `ships_out_of_action`. The engine has one kind of carrier, so a light carrier is one.
- **A place lost:** Lunga (base 1) or Tulagi (base 4) is not Allied at the end of day 39, taken or never taken.

**4. Each game is of its way.** No game by intent holds a call of `issue_orders`; no game by unit orders holds a call of a tool of the table's rows "Commanding" and "Asking the staff" but `take_back`. The seat makes this so; the reader of the games confirms it from each file of calls.

**The result is one of three words:** passed, not passed, or not shown, by the order "A game not finished" gives. With every game finished there is one reading, and the result is its word.

## What five pairs can say

Said before the games, so that nobody reads more into the result than is there.

On today's build, staff against staff over seeds 3001 to 3200, the Allied margin has a median of 121.0 and a standard deviation of 36.7 (from 6.7 to 201.9). No file on `main` is that match: it was run on `the-scale/07b_slice_submarines.toml` written out in full with the Allied side given the same four commands of day 1 as the Japanese, a file made for the measurement and not kept; step 5 makes it again. The 77.9 of "What is played" is `the-scale/07c_slice_submarines.toml` as it stands. If two games on one seed differed as two games on different seeds do, the difference of a pair would have a standard deviation near 52, and the median of five such differences near 28. Then, roughly:

| If commanding by intent truly costs | The score mark is met about |
| --- | --- |
| nothing | three times in four |
| 10 points | two times in three |
| 20 points (a fleet carrier, a game) | one time in two |
| 40 points (Lunga changing hands) | one time in four |
| 60 points | one time in thirteen |

So the proof can fail. It catches a cost the size of a place three times in four, and a cost of a carrier a game, which is the margin itself, as often as a coin would. With three pairs the lines for nothing and for 40 are 72 and 28 in a hundred.

The third mark gives chance no room at all, and that is said too. If the two ways were equal and a failure fell in one game in twenty, in ten or in five, it would fall in more games by intent than by unit orders about 18, 27 or 34 times in a hundred. How often the three failures fall is not known for a model's play. For the staff's own play two of them are rare: in stage 3's proof the Allied staff held both places on every seed, and its men lost unfed were few. So an equal commander by intent can fail the third mark by chance, and all four marks together are met by an equal commander less often than the three in four of the first line. The architect keeps the third mark as it is: the spec has the measures judged, and a mark that forgave one lost supply line would be the score hiding it (question 6).

These are not the proof's figures. They rest on another match, another build and an assumption about pairs. Step 5 measures the staff's spread again on the fixed build, and that too says little: the spread that matters is a model's, most of all by unit orders, and nothing measures it before the games. The marks do not move for any of it. If a designer wants a sharper proof the way to it is more pairs, which is question 4.

## Reported and not judged

Beside the result, in `docs/validation/stage-5-proof.md`:

- **Every game:** its seed, its way, whether it finished, its sessions, the Allied result line as `sim-cli` prints it with each objective's count, and the player's account word for word.
- **The measures of the spec's "Against no orders"**, for the Allied side of every game: supply delivered (tons unloaded at Lunga and at Tulagi), days below reserve (days on which a land unit of the side ashore ended unfed, and the men lost unfed), bases held and the day each was taken, own losses by kind, and ships that ran out of fuel. Each is read from the umpire's export as "Amended on the harness", 5, defines it.
- **Three lines printed beside every result, none of which judges anything:**
  - history's own line on this scale, an Allied margin of 47.590823 to 89.759282 (decision 0251, rule 8a, "History's line, read");
  - the side given nothing: the same file and seed with no seat, the Allied side doing nothing;
  - the least commander: the same file and seed with a seat that states the two area intents (control island 1, control island 2) and gives leave to launch on day 1, and runs to the end. It shows what the staff does with no commander to speak of, and so what the player by intent added or took away.
- **Calls made, commands given, decisions and decisions that took judgement,** each game, apart. For a game not finished the calls made hold the manager's calls of `run` that ran it out; how many were the player's is given beside them.
- **Where the men died.** If Allied or Japanese men are lost unfed in a judged game, it is said beside that game (decision 0251, "History's line, read", 2).
- **A fault found in the scale** is written down beside the result. The scale is not mended during the proof (decision 0251, rule 8).

**No result of stage 5 is read against history's line.** The designer's answer 5 to decision 0251 has a result read against history's line as a record of its own, after stage 5 (decision 0187, 9). So the line is printed and nothing is said of a game being better or worse than history: the report does not rank a game against it, the mark does not use it, and the levels of decision 0251 ("provisional") are printed as `sim-cli` prints them and read by no one.

## What is done with a failure

The spec: "A failure is put down to its cause: what the staff could not do, what intent could not say, what a reason did not explain, or how the model used the tools." And: "If the model by intent does worse, the step is not done, and what it lacked is the next work."

- The architect reads the games by intent that lost to their pairs, with the players' accounts and the staff's reasons (`why`, as the umpire reads them), and puts each loss to one of the four causes, with the calls that show it. Where two causes share a loss both are named and neither is counted twice.
- Nothing is mended and nothing is played again to change the result. A second proof is a new record with new seeds.
- Not passed, or not shown, goes to the designer with the causes. He closes the stage with named misses or keeps it open; the next work is what the causes name.
- A pass is reported with the same reading of the pairs the player by intent lost.

## How the build is fixed

- **By one commit of `main`,** named in an amendment to this record with: the commit; the doctrine version, the rules label, the state layout and the agent interface version it has; the hash of the scenario file in full as a game file records it; the model's version; the budget as it stands; and the spread of step 5. The architect writes it after step 7.
- **Every judged game is played on a release build of that commit,** in a checkout made at it. A game file records the seed, the scenario's hash, each data file's hash and the rules version, and the doctrine version in its header, and `sim-cli play` refuses a call if any has changed: so a game cannot pass from one build to another unseen.
- **The hold.** From that amendment until the proof's report is merged, nothing is merged to `main` that changes a file under `crates/sim-core`, `crates/sim-data`, `crates/sim-staff`, `crates/sim-agent`, `crates/sim-cli/src`, `data/reference`, `data/map`, `scripts/stage-5`, `Cargo.lock` or any `Cargo.toml`, or `data/scenarios/the-scale` and the files it is built on (`table-rear-bases/`, `table-boats/`, `table-hunger/` and `stage-3-proof/` under `data/scenarios`). This is the hold decisions 0251 and 0253 already state for the six steps and for 0253, said of everything a game reads. The table (`table/`), documents and research may merge. The games are played in a checkout of the commit, so the hold is not what keeps them on one build. It keeps `main` the proof's engine while the proof runs: a check, a session taken up again or the reader run once more needs no second build, and a fault found between two games cannot be mended between them. It ends when the report is merged, whatever the result.
- **No amendment of the scale once the rehearsal begins.** Decision 0251, rule 8, allows one amendment of a figure before the build is fixed, "and only if no game of stage 5 has been played". The rehearsal shows a score on the scale, so it is a game of stage 5 in that rule's sense: the amendment is lost when the first game of the rehearsal is begun, which is before the build is fixed.
- **The judged games are kept, and are not tests.** Each game's file of calls, its saved game, the player's notes and account go in `docs/validation/stage-5-games/`, a folder for each game named by way and seed, with the commit in the folder's `README.md`. Its transcript is not kept: it is made again from the file of calls on that commit. No test replays them, so a later rule does not have to carry ten games of 39 days; a game belongs to its engine (decision 0229's words for a kept game).

## The model's game before it

A model's game of the 39 days by intent alone has been owed since stage 3: "reported and not judged". It is played at step 6 as the rehearsal of the proof's way by intent, and a game by unit orders is played beside it as the rehearsal of the other way:

- the same file, seat, opponent, prompt, seat command, launch and budget as a judged game of its way;
- the proof's model, each game in a session of its own;
- seed 1942, the file's own, which is not a seed of the proof;
- on `main` as it stands after decision 0253 is merged, the commit named in each account. It need not be the commit the proof then names: something a game reads may be merged between, and step 7 may mend the harness.

The game by unit orders is kept as the judged games are, in `docs/validation/stage-5-games/rehearsal-orders-1942/`, and is no test. The two are not a pair of the proof and their difference is not read as one.

The game by intent is kept as a recorded game, `crates/sim-cli/tests/recorded_games/full_slice_39_days_sonnet/` (the name ends with the model's), with its file of calls, transcript, saved game and the player's account, and the test that replays every recorded game replays it. It is reported in `docs/validation/stage-5-rehearsal.md`: for each of the two games the result line, the three lines of "Reported and not judged", the measures, the counts of calls and decisions, how many sessions it took, the longest call, and the account. Nothing in it is judged, and neither game is one of the ten.

**The five-days game stays.** `docs/open-work.md` has had this game "also replace `full_slice_five_days_sonnet`, whose requests were written for the fourteen-day slice". That reason ended on Nov 14, 2026, when the five-days game was played again on the 39 days (`crates/sim-cli/tests/recorded_games/README.md`, "Played again on Nov 14, 2026"). It is now the one recorded game of the landing by unit orders, and four tests read it for things a game by intent on the staff's setup does not hold:

- `the_full_slice_game_tells_a_commander_ashore_what_decision_0110_asks` (`crates/sim-cli/tests/mcp.rs`) reads the lines of its briefings: the landing by task force 9 on day 1, the engineers' day with no work, the fatigue of an attack, the estimate found empty;
- `statement_16` of scenario 111, `statement_10` of scenario 112 and `statement_11` of scenario 113 replay its saved game on `data/scenarios/07_full_slice.toml` and hold its daily hashes.

To remove it would loosen those four. The architect's ruling: it stays as it is, the new game is added beside it and takes its place only as the model's game of the 39 days in the folder's `README.md`, and the words in `docs/open-work.md` are mended.

**What the recorded game costs.** A day of the 39 with both staffs takes about 25 ms in a debug build, so the replay is seconds; but a kept game plays every `trial` call again (decision 0178, rule 20). The pull request that adds the game gives the time of `every_recorded_game_replays_to_its_transcript_and_save` before and after. If it rises by more than a minute the architect rules on it before the merge.

## What is built for it

Each is class 2, one pull request the architect reads. None changes a rule, a figure or an existing game.

1. **The scenario in full.** `data/scenarios/the-scale/07b_slice_submarines_in_full.toml`, the output of `sim-cli resolve data/scenarios/the-scale/07b_slice_submarines.toml` with a header comment saying what it is and that it is never edited by hand. Scenario 141 gains statement 1d, written by the architect in that test's doc comment as the build's first commit: the file's text below its header comment is the resolved text of its overlay, byte for byte. The developer runs the whole suite first and reports any other test that sees the fifth file of the folder (decision 0251, rule 14, and its as-built ruling 1); one that fails is not mended without the architect.
2. **The seat,** `scripts/stage-5/seat`: given a folder that holds a game's settings (the way, the scenario, the seed, the path of the release `sim-cli`) and its file of calls, a folder the player's leave does not reach, it makes one call. It stops a call that runs past the time allowed and says whether the call was made ("The time of a call"). It refuses a tool not of the way, with one line that names the tool and says it is not among the player's; it refuses a call past the budget; it tells the count at 150 left; `--tools` prints the tools of the way and no other. The first call begins the game on the settings' scenario and seed. It adds nothing to an answer but the line at 150 left, and changes no argument. A launcher `./seat` in each game's folder calls it, so that a player's folder holds the launcher, its notes and nothing else: no file of the repository and not the game's. Tested on a copy of scenario 5: each way's refusals, the count, and that an allowed call's answer is `sim-cli play`'s to the byte.
3. **The reader of a game,** `scripts/stage-5/read.py`: from a game's file of calls and its export, the counts of "What a decision is", the three failures of the third mark, the measures and the result line; and from ten games, the pairs, the median, the mean and the two readings. Tested before any judged game on games made for the purpose by script through the seat (a least commander's game and a short game by unit orders on seeds 3001 and 3002), with the counts worked by hand by the architect in the script's test.
4. **The runner's notes,** `scripts/stage-5/README.md`: how a game's folder is made, the exact line that starts a session and continues one ("By whom"), how a game not finished is run out, what is kept where.

## What it leaves out

- **The Japanese seat** (question 3).
- **A second model.** One model is the spec's "the same model". A cheaper model both ways would say whether the claim holds for a weaker commander; it is ten more games and a record of its own if wanted.
- **A person.** Whether it is fun, and whether a person commands better by intent, is step 4's.
- **A result read against history's line,** which is a record of its own after stage 5.
- **The table.** The games are played through the seat's tools and not at the table; the table's 39 days take the scale after stage 5's games (decision 0251, answer 4).
- **Speed.** The spec's speed measures are stage 4's condition 10 and wait on the designer's times.
- **The interface step 4 needs.** The spec's table of stages gives stage 5 a second half: "The interface step 4 needs: propose, explain, commit, run until stopped, revise". This record is the proof alone. The seat's tools hold each of the five (`propose`, `why` and `explain`, `approve`, `run`, `preview` and `set_limit`) and the table is built on them (decision 0154 on); whether that half is met is the architect's reading when the stage is closed, and is not ruled here.

## Rule card

No rule of the game is added, changed or removed. It reads: the result of a finished game, a game's file of calls, the umpire's export. It writes: nothing in a game.

## For the designer

Answered on Nov 30, 2026; the answers are in the section after this one. The questions are kept as asked, with Opus as the architect's recommendation in question 2.

1. **The order.** Stage 5's games, and the model's game before them, wait for the pull request of decisions 0247, 0249 and 0250 and for decision 0253, and for nothing else: every other rule is in the build only if it happens to be merged first, and is held from the day the build is fixed until the report is merged. Recommended. The other course is to wait also for the enemy's approaches (decision 0161, step 10), which changes what `trial` tells the player by intent; the architect would not wait: it has no plan yet, and the proof is of commanding, not of the estimate.
2. **The player: Opus, both ways, and for the rehearsal.** Recommended: the strongest player that ten games can be afforded with. The other course is Sonnet, which the recorded games so far were played by: cheaper, and a weaker commander by unit orders, which makes a pass say less.
3. **The Allied seat alone.** Recommended. The Japanese seat would be judged on a supply staff whose misses are already named and are next in the work; played now it fails for causes we know. It can be a record of its own once costs (i) and (ii) are mended.
4. **Five seeds, ten games.** Recommended. Three seeds are six games and a blunter proof, which an equal commander passes a little less often and a costly one a little more; seven are fourteen games and sharper. "What five pairs can say" gives the figures.
5. **The marks: no worse by 20 points on the median of the pairs, and fewer than a tenth of the decisions.** Recommended. A margin of 10 is nearer "costs nothing" in words and is met by chance less often than it should be with five pairs; a share of a quarter would still be "a fraction" and is a lower bar than your "far fewer".
6. **The operational failures as named:** a supply line lost (more than one man in twenty lost unfed), a carrier spent for nothing (an Allied carrier sunk with no Japanese carrier sunk or put out of action), a place lost; none in more games by intent than by unit orders. Recommended, with its cost said: this mark gives chance no room, so an equal commander by intent fails it some of the time ("What five pairs can say"). The other course is to allow one game more by intent than by unit orders on each failure, which forgives a lost supply line the spec says the score must not hide.
7. **A game not finished is run out with no further command, counted, and may not decide the result;** if it would, the result is "not shown". Recommended. The other course, to leave such a pair out and play a new seed, lets a way that cannot be finished inside the budget go unseen.

## The designer's answers

Given on Nov 30, 2026, and passed to the architect by the manager the same day.

1. **The order:** as recommended. The games and the rehearsal wait for the pull request of decisions 0247, 0249 and 0250 and for decision 0253, and for nothing else.
2. **The player: Sonnet,** both ways and for the rehearsal. This departs from the recommendation, which was Opus. What it costs, in the architect's words of the question: Sonnet is a weaker commander by unit orders, so a pass says less, since the way by intent is then measured against a commander who gets less from his units than a stronger one would. A failure says no less. The record is amended wherever the player is named: "By whom", the recorded game's folder (`full_slice_39_days_sonnet`), and the line that starts a session, which names Sonnet and whose version is written in when the build is fixed.
3. **The Allied seat alone:** as recommended.
4. **Five seeds, ten games:** as recommended.
5. **The marks:** as recommended. No worse by 20 points on the median of the pairs, and fewer than a tenth of the decisions.
6. **The three operational failures, with no room for chance:** as recommended.
7. **A game not finished** is run out, counted, and may not decide; "not shown": as recommended.

**What is now in force.** The record is approved, class 3, with nothing built. The harness (step 2) may begin. The questions below stand as they were asked.

## Amended on review

Read on Nov 30, 2026 by a reviewer who had not seen it written, given the record and the files it rests on. Fifteen findings; the architect checked each against the source and ruled.

**Taken, and the record changed:**

1. *The number was taken.* Pull request 859 holds a record 0256. Renumbered 0257.
2. *The player's session was not fixed.* A session started in the repository is handed `CLAUDE.md`, the memory and git's state. "By whom" now fixes where a session is started, what it has leave to do, that the line that starts it is written and read before the rehearsal and copied into the amendment that fixes the build, and what is done if the model's version changes.
3. *Each call plays every trial again, and only the way by intent pays.* "The budget" gains the time of a call: a call that runs out of time is not a session's end, the rehearsal measures it, and the architect amends the sitting before the build is fixed if a call passes a minute.
4. *Only one way was rehearsed, and "on the commit the proof will name" was not true of the steps.* The way by unit orders is rehearsed too, on the same seed; the words are mended; a mend of the doctrine at step 7 sends step 5 round again.
5. *The scale's one amendment ended too late.* It is lost when the rehearsal begins, since the rehearsal shows a score.
6. *The manager's `run` past the budget contradicted the seat.* It is made on the game's file, past the seat's count, and said so. That running out favours intent is said, and is why there are two readings.
7. *Edge cases of the verdict.* The median of an even number, a difference of exactly -20, what each reading holds, a pair with one game, no decision by unit orders, and the order in which the three words are tried are each stated.
8. *"A carrier hardly at all" was wrong:* a cost of 20 is caught one time in two. Rows for 10 and 20 are added; the chance of the third mark failing an equal commander is given; the file the 121.0 came from is named; and that step 5's spread says little of a model's play is said.
9. *The failures did not match the reader they cited.* A supply line lost is U over L as `hunger.py` reads them, with the case of no man landed; a carrier put out of action is the result's own count; a light carrier is a carrier.
10. *The fourth mark is stated by tool,* with the interrupts named as the clock's and `report` kept with both and the reason given.
11. *The spoiled game.* Notes are no fault; the game's file is out of the player's reach; the prompt no longer names it.
12. *The header claimed a review before it was made.* It is now true.
13. *The hold.* The files the scale's file is built on and the Cargo files are added, and what the hold is for, and when it ends, are said.
14. *The spec's second half of stage 5,* the interface step 4 needs, is named under "What it leaves out".
15. *Small things:* question 4's wording; step 2 waits on step 1 and not on two of its questions; the tools' words that speak of a staff to a player without one are named and left.

**Weighed and not taken:**

- *Score a pair not finished as an outcome of its own, outside every reading.* Not taken. Left out, a way that cannot be finished inside the budget would go unseen in the one reading that could show it. The two readings and "not shown" stand.
- *Give the third mark room for chance.* Not taken, for the reason given under "What five pairs can say". It is put to the designer in question 6.
- *Do not count `take_back`.* Not taken: it adds to both counts and is rare.

**Found sound by the reviewer, on his own check:** the tools table against the 36 tools the seat of this file lists, each placed once; the budget of calls; the order of work against decisions 0247, 0249, 0250, 0251 and 0253; the ruling that the five-days game stays; that nothing is read against history's line; the points behind the 20; the class.

## Amended on the harness

Made by the architect on Nov 30, 2026, on reading the harness's pull request (868), before the rehearsal and before any game. Each is a matter of the sitting, the same for both ways, and none moves a mark. The rulings on the pull request, with what was tried, are in `as-built/0257-the-proof-of-stage-5.md`.

1. **A stopped call says whether it was made.** The record had the seat say of a call out of time that it "was not made". The game keeps a call in one append as its last act, and of 120 calls stopped at random moments 6 had been kept. A player told "not made" of a kept `end_day` plays the day twice. The seat now reads the game's file after the call is dead and says which ("The time of a call"; "What is built for it", 2).
2. **The time allowed one call is 100 seconds,** not the 120 of the brief: the client stops a command of its own accord at two minutes, and the seat's stop must be the one that comes first. The record's own trigger, a call by intent that passes a minute, stands.
3. **The player's leave is the record's, made exact, and nothing is added to it.** The client's own rule for `./seat` let `ls` and `grep` run anywhere, so a hook of the client refuses every command that is not `./seat` and its arguments. `notes.md` is read and written with the client's file tools, as the prompt's rule 2 allows; the launcher `./seat` may be run and not read. A leave to read the client's own folder, which the developer's line gave so that an answer too large to show could be read, is taken out: the client lets a session read the answers it saved of its own calls without it.
4. **"No memory" and "nothing else" are made so, not found so.** Before each session the client's memory is switched off, what the client kept of an earlier session in the same folder is moved out of the player's reach, and the session is not started where a `CLAUDE.md` would be handed to it. The effort is stated on the line, `high`: it is how strong the player is, so it is the designer's to change, by an amendment before the build is fixed (below, "For the designer, from the harness").
5. **The measures of "Reported and not judged", defined.** Each for the Allied side, from the umpire's export of the game:
   - supply delivered: the tons of the `cargo_unloaded` events of the side's task forces at Lunga (base 1) and at Tulagi (base 4);
   - days below reserve: the number of days on which a `men_fed` event of the side has men unfed, and the men of the `men_lost_unfed` events of its land units;
   - bases held and the day each was taken: the bases the side holds in the final state, and each `base_changed_side` event with its day and its two sides;
   - own losses by kind: ships sunk, by the engine's kind, from the `ship_sunk` events; and aircraft and men as the engine counts them in the Japanese side's result line (`aircraft_destroyed`, `men_lost`), which is printed whole beside the game. The reader also prints the aircraft of the `aircraft_lost` and `air_group_lost` events and the men of the `men_lost_with_ship` events; those are parts of the engine's counts and not the whole (in the least commander's game on seed 3001 they are 88 aircraft of the engine's 139 and none of its 280 men), and are reported as parts;
   - ships that ran out of fuel: the side's task forces with a `task_force_out_of_fuel` event, and the number of those events. The event is a force's, so the measure names forces.
6. **Calls made are every call the game kept,** as "What a decision is" says, the manager's calls of `run` that run out a game not finished among them: they are the clock, no mark reads them, and a second count in the reader would be a second meaning for one word. The manager notes the count before the first of them, and the report gives both.
7. **The result is read from the game's transcript.** A played game's result is printed only in the answer of the call that ended it; the reader takes it from the transcript, which is made again from the file of calls on the fixed commit. That is "as `sim-cli` prints it for the finished game" (mark 1).

### For the designer, from the harness

One thing is his and is decided for now: **the effort the player runs at.** The client offers low, medium, high, xhigh and max; the line states `high`. The architect's recommendation is to keep it: it is the same for both ways, a session's default is not ours to rest a proof on, and what a higher one buys (a stronger commander by unit orders, so a pass that says more) is the same thing his answer 2 weighed when he chose Sonnet over Opus, at more cost and time for each of ten games of up to 1,500 calls. If he wants another, it is one word on the line, amended before the build is fixed.
