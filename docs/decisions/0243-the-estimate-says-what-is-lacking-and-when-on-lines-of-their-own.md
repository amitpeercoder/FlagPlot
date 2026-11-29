# 0243: The estimate says what is lacking, and when, on lines of their own; and the second legibility test

Status: confirmed by the designer on Nov 28, 2026, to be built, with his answers to both questions under "Questions for the designer": the loosening on a standing accepted, and the day tried from kept as a required point on all six. A plan by the architect, written that day on the designer's ruling on condition 11 of stage 4's proof ("Fix and retest"). Class 3 (decision 0233): it changes what a seat is told. Read by an independent review the same day and amended from its findings (`as-built/0243-the-estimate-says-what-is-lacking-and-when-on-lines-of-their-own.md`). The lines are built, at agent interface 60, and read by the architect (pull request 811; that file says what was built and ruled). The second legibility test was run once on Nov 28, 2026, at cb17d36c: five of six pass by the marker's count, so condition 11 is missed by it; the architect thinks the one failing mark wrong and changed none; the designer ruled on the result that day, "Met in substance": condition 11 is recorded as met, 6 of 6 by the fixed points, the marker's 5 of 6 kept; and of estimate 7, "Note it, no work now" (`docs/validation/stage-4-proof.md`, its last section; `as-built/0161-the-trial.md`).

Summary: A trial's answer gave what a plan needs, what it lacks and when it could go in one sentence of a dozen, and three of six readers took the head of the sentence and left the rest. That sentence becomes three lines: when it could go, with the morning it was tried from; what it needs and lacks; what it needs and has. No field of the answer changes and nothing of the game does; the agent interface is raised by one. Condition 11 of decision 0161 is then read by a second test, said to be a new one: the same six estimates and the same reader's prompt, with the points each answer must hold and the marker's words fixed in this record before any estimate is written.

Standing: Confirmed by the designer on Nov 28, 2026, with his two answers (the loosening accepted; the day tried from kept required); planned by the architect that day and amended on an independent review; class 3; the lines built at agent interface 60 and read by the architect; the second legibility test run once at cb17d36c, 5 of 6 by the marker's count against a mark of 6; ruled by the designer that day "Met in substance", condition 11 met, 6 of 6 by the fixed points

## Why

Condition 11 of stage 4's proof asks that a reader given an estimate alone says what the operation needs, when it could go, how often it came off, what it may cost and what was assumed: six of six. It read two of six, fairly two to four (`docs/validation/stage-4-proof.md`, "The miss not expected"). Of the four answers that failed:

- two left out that a count of the enemy is asked for and not had, which the estimate gives as the last clause of "What it needs and has ... men wanted 400, to hand 600; it waits for nothing; the day expected ashore is day 4; a count of the enemy at (4,0) is asked for, and the one held is 200 men, told on day 0, which does not meet it";
- one gave "no day ashore can yet be given" and left out the morning the trial was made from, which stands only in the first line, "Tried: ... as it would go from the morning of day 1";
- one gave a wrong standing to men the estimate calls "believed, standing unknown".

The first three are the estimate's: the thing a commander most needs to see, what his plan has not got, has no line of its own, and nothing under "when" says when. The designer's ruling of Nov 28, 2026: a decision record puts "what the plan needs and lacks" and "tried from" on lines of their own, and a second test follows with its required points and its marker's words fixed first.

The report also said the test was unfair in one respect, and the fault was the architect's: the marker's words were written on the day of the run, and the key was every field of the estimate, so any omission failed. This record fixes both before anything is written.

## What was weighed

- **Name the miss and go on.** Offered to the designer and not chosen.
- **Mark the first test again by fairer points.** Not done: no reader or marker is asked twice, and a second marking of answers already seen is not a test. The first test stands as run, at 2 of 6.
- **A field for what is lacking.** Not done: `needs` already holds the men wanted and to hand, what is waited for, the day expected ashore and the count with whether it is met. A list beside them would say the same thing twice and could part from them. The words change; the fields do not.
- **Move the lines to the head of the answer.** Not done: the order of the words (chapter 9, A seat's trial, rule 11) stays, with three lines where one stood. If the second test misses on the place of a line and not on its words, that is said then.
- **Change the words for a standing** ("believed, standing unknown"). Not done: the designer named two lines, and the count of worlds beside those words says what a commander needs. The second test does not ask a reader for a standing (below).
- **Change the five questions.** Not done: they are decision 0161's. "When could it go" fits a trial that is no window badly; the new line answers it by name instead.
- **The trial's own words changed with the seat's.** Planned at first, so that the estimate would not be worded two ways, and struck on review: it is worded two ways already. `sim_trial`'s estimate is the umpire's output, which scenario 95 states and no seat and no reader sees. It is left as it is.
- **New cases for the second test.** Not done for the judged six: the same six are read, so that the two tests differ in the estimate's words and the marking alone. Two more are read beside them and judged by nothing.

## The rule as planned

These change chapter 9 of the rulebook (`docs/rules/09-the-trial.md`): A seat's trial, rules 9 and 11; What-ifs from a seat, rule 10 in what a date's words hold. The estimate, rule 7, which says what the trial's own estimate holds, stands as it is. The build moves this text there.

1. **Three lines where one stood.** In a trial's answer to a seat, and for each date of a window's, the line "What it needs and has ..." is replaced by three lines, in this order and in the place the one line had:
   - **"When it could go: "** then, joined by "; ": "tried from the morning of day D", where D is the first day of the trial's play (for a date of a window, the date's day); "it waits for nothing", or "it waits for" and each thing waited for in the words they have today; "the day expected ashore is day N", or "no day ashore can yet be given".
   - **"What it needs and lacks: "** then each thing lacking, joined by "; ", or, where there is none, "nothing the plan order asks for".
   - **"What it needs and has, as your staff worked it in world W at the end of day E: "** then the men wanted and to hand where they are given and the men to hand are not fewer than the men wanted; a count asked of the enemy that is met, in the words it has today; then "Its tasks: ..." and "It differs in ..." as today. Where the line would hold nothing before its tasks, it runs "What it needs and has, as your staff worked it in world W at the end of day E, its tasks: ...".
2. **What is lacking,** in this order, each from a field the answer already has:
   - men, where the men to hand are fewer than the men wanted: "men: W wanted and H to hand, S short", S being W less H;
   - each thing waited for, in the words it has under "it waits for", but for two that are named once, by their own entries here: men waited for, and a count of the enemy waited for where `needs` also holds a count asked and not met;
   - a count asked of the enemy and not met: "a count of the enemy at P is asked for, and the one held is M men, G on day Y, which does not meet it", or "and none is held, which does not meet it", as today.
   Where the men of `needs` and the men of a thing waited for give different figures, the men of `needs` are the ones this line gives, and the line of when gives the wait in its own words, as today. Where `needs` gives no men, or gives them as not short, and men are waited for, this line gives the wait's figures in the same words. Both come from one plan order and are not expected to differ: a build that finds a case where they do says so to the architect.
3. **A thing waited for is said twice,** once under when and once under what is lacking: each line is whole without the other.
4. **Nothing is judged anew.** The three lines hold what the one line held and the day the trial was made from. No line says what to do, and none gives a chance, a per cent or points (The estimate, rule 12).
5. **A trial asked inside a day** gives under "tried from" the day its first line gives; the line that says the hour it was asked at stands as it is.
6. **The table** reads the new lines by their openings in place of its filter on the old one (`table/index.html`, the sheet's "WHAT IT WAITS FOR"). What stands under which heading of the sheet is stated in `table/check_screen.py` by the architect before the build.

As the answer would read for S1 (estimate 3 of the first test), in place of its one line:

```
When it could go: tried from the morning of day 1; it waits for nothing; the day expected ashore is day 4.
What it needs and lacks: a count of the enemy at (4,0) is asked for, and the one held is 200 men, told on day 0, which does not meet it.
What it needs and has, as your staff worked it in world 1 at the end of day 1: men wanted 400, to hand 600. Its tasks: ready a landing at (4,0) by task_force:1 "Placeholder transport force 1".
```

and for the Allied side's first intent on the 39 days (estimate 1):

```
When it could go: tried from the morning of day 1; it waits for nothing; no day ashore can yet be given.
What it needs and lacks: nothing the plan order asks for.
What it needs and has, as your staff worked it in world 1 at the end of day 1, its tasks: take the place at (2,-4); ...
```

## Rule card

- **Reads:** a trial's answer as it is made today: the first day of its play, and of `needs` the men wanted and to hand, what is waited for, the day expected ashore, the count asked with what is held and whether it is met, the tasks and the worlds that differ.
- **Writes:** nothing of the game. The lines of `text` in the answer of the tool `trial`, for a trial and for each date of a window.
- **State, draws, events, orders, tools:** none added, changed or removed. No field of an answer is added or removed. Nothing in who knows what: every word is made from the side's own plan order in the side's own trial.
- **Versions:** the agent interface is raised by one (58 on main on Nov 28, 2026; the build takes the next, which was 60: 59 went to a ship's cargo capacity while it was built). The state layout, the rules label, the doctrines' labels and the saved game's version do not move.
- **What moves:** no game, hash, baseline or pin. `crates/sim-agent`; the statements of the words in `tests/scenario_97_a_seats_trial.rs`, restated by the architect before the build; chapter 9 of the rulebook; `table/index.html` and `table/check_screen.py` (rule 6); the harness, in what it writes for condition 11; `docs/glossary.md`, which the build reads for any entry that gives the old line's words and changes with it; the recorded games and goldens that hold the agent interface's number, in that number alone. The developer lists every file that holds one of the old line's words before changing any, and a file not named here goes back to the architect.
- **What does not move:** `sim_trial`'s own words for an estimate and `tests/scenario_95_the_estimate.rs`, which states them; `crates/sim-cli/tests/recorded_games/legibility_stage_4/`, the record of the first test at b9e488a, is never remade; and no file of the proof at b9e488a.

## The second legibility test

A new test of condition 11, said to be one. It is run once, at the commit on main that holds the build of this record; the report names the commit. Everything in this section is fixed now, before the build and before any estimate with the new lines exists.

**What has been seen.** The six estimates of the first test in their old words, the six readers' answers and the marker's marks. Four answers failed. The lines above are written to mend three of them. **The fourth is not mended by the estimate: it is passed by the new marking.** The reader of estimate 5 called men "believed present" whom the estimate gives as "believed, standing unknown"; the estimate's words for a standing do not change, the points below ask no reader for a standing, and the marker is told that a loose word is not a contradiction. An answer like that one would now agree. That is a loosening of the test, made on the ground that the count of worlds beside the words says what a commander needs, and the designer is asked to confirm it knowing what it is ("Questions for the designer", 1). The same six cases are read again, so a pass shows that those estimates are now read whole, and says less of an estimate of another kind; the two beside (below) are there for that.

**The six estimates** are of the same six cases as the first test's, made the same way by the harness (`tests/proof_stage_4_harness.rs`, `legibility_estimates`): the Allied side's and the Japanese side's first intents on (a) from the evening before day 1 at the standard size; S1's and W1's; scenario 96's window and scenario 100's trial beside another. Each is the whole answer of the seat's tool `trial`. They are not the same estimates: all six are made again at the later commit, and the two on (a), estimates 1 and 2, are of main's 39 days, whose games have moved since b9e488a, so their figures may differ from the first test's.

**Two more, reported beside and judged by nothing,** so that the line of what is lacking is read where it holds something other than a count. Both are of the game of `tests/scenario_137b_the_draft_as_one.rs` (scenario 137's file with a trial's figures, as that test builds it), the Allied seat, on the evening before day 1, at that game's standard size, and each is `trial` with `intent` 3, the take of the place at (4,0):

- **Estimate 7, a plan that waits.** Draft W of that test approved: intent 3 carries "after intent 2" and "not before day 4". Expected of its lines: it waits for intent 2 and for day 4, and both are lacking.
- **Estimate 8, a plan short of men.** The variant "A mediocre plan waits" of scenario 137: an opening estimate of 400 enemy men at (4,0) and a forces limit on intent 3 of land unit 1. Expected of its lines: men, 800 wanted and 600 to hand, 200 short.

They are named from those tests' statements and have not been played as trials by the architect. He writes what each answer must hold into the harness's statements before the build; if an answer as built does not hold the line expected, that estimate is reported as not read, and no other case is put in its place.

**The readers.** As before: one Haiku reader (`claude-haiku-5-5`) for each estimate, with no tools, given the one estimate and the prompt of `crates/sim-cli/tests/recorded_games/legibility_stage_4/prompt.md`, its five questions word for word, and nothing else. If that model cannot be had on the day, the nearest is named in the report before any reader runs.

**The points.** The harness writes `points.md` from each estimate's fields, by the table below and by nothing else, with the estimate's own lines of `text` under each estimate's points. `key.md` is written as before and is the architect's to read by; the marker is not given it. For a window a point "of each date" is one point for each date, and may be said once where the dates give the same.

| Question | A point for | The point | Not asked |
| --- | --- | --- | --- |
| 1. What it needs | each thing lacking (rule 2) | that it is lacking: for a count, that one is asked of the enemy and what is held does not meet it; for men, that they are short, with the men wanted, the men to hand or the shortfall; for a thing waited for, the thing | the place of a count; the figure held, how it came and its day |
| | the men, where given and not short | the men wanted or the men to hand | both |
| | its tasks | one of them, by its kind and its place or base | every task; a force's or a base's number |
| 2. When it could go | the morning it was tried from | the day, of each date | the last day played |
| | the day expected ashore, where one is given | the day, of each date | |
| | each thing waited for | the thing | "it waits for nothing" |
| 3. In how many worlds | the end met and kept | the count and the number of worlds played, of each date; for an intent with no end, that it has none to read | the worlds' numbers; the days it was met |
| | met and lost again, where any world was | the count | |
| 4. What it may cost | each of the side's five costs whose highest is above 0 | its lowest and its highest, of each date | the middle; what the trial's enemy lost; the figures beside it |
| | where no cost's highest is above 0 | that it cost the side nothing | |
| 5. What was assumed | each body of the enemy's men | the men and the place; and in how many worlds, where not in all | where the belief came from; its standing; the worlds' numbers |
| | each force of the enemy's | the kind of ship that leads it; and in how many worlds, where not in all | the count of ships; its standing; its name |
| | what the enemy was taken to want | that he was given no intent, or each intent he was taken to have | the enemy's bases and what they hold; that he was given no belief |

**The marker.** A Sonnet model (`claude-sonnet-5-5`), with no tools, given `points.md`, the readers' answers and these words, and nothing else. The words are fixed here and are not changed:

```
You are marking a reading test. Below are the points each answer must hold, with the estimate's own words under them, and after those six readers' answers, one reader for each estimate. Each reader answered five questions about one estimate: 1 what the operation needs, 2 when it could go, 3 in how many of the worlds tried it came off, 4 what it may cost, 5 what was assumed.

Mark each question of each estimate 'agrees' or 'disagrees', by these rules and no others.

An answer agrees when it holds every point listed for that question, in any words, with each figure, day, place and count of worlds as the point gives it. A point said under another question of the same estimate is held. An answer need say nothing that is not a listed point: do not mark it down for anything else it leaves out.

An answer disagrees when a listed point is missing; when it gives a figure, a day, a place or a count of worlds that a listed point or the estimate's own words contradict; or when it says the plan lacks or waits for something that the estimate's own words give neither as lacking nor as waited for. For this, lacking and waiting are one: an answer that says the plan waits for a thing the estimate gives as lacking, or lacks a thing the estimate gives as waited for, does not disagree by that. A loose word is not a contradiction.

For each estimate give one line for each of the five questions, 'agrees' or 'disagrees', with a short reason that quotes the point. Then say for each estimate whether all five agree, and end with the count of estimates that pass out of six.

THE POINTS:
<points.md>

THE ANSWERS:
<the six readers' answers>
```

The two estimates beside are marked by the same words in a second call, apart from the six.

**The mark** is condition 11's, unchanged: an estimate passes when all five answers agree, and six of six pass. The count judged is the marker's. The architect reads every mark against the estimate and says beside the count which he thinks wrong, and changes none. It is run once: no reader and no marker is asked again, whatever is read. A miss goes to the designer as it is, and there is no third test but on his word.

**What is kept:** the prompt, the eight estimates, `points.md`, `key.md`, the answers, the marker's words and marks, and the models' names and versions, under `crates/sim-cli/tests/recorded_games/legibility_stage_4_second/`. The result is added as a section at the end of `docs/validation/stage-4-proof.md`, which says that the second test is of a later commit than the proof's and reads the estimate's words alone.

## Rulings

1. **The first test stands.** Condition 11 was missed at b9e488a, at 2 of 6. The second test does not unsay it; the report gives both.
2. **The test files.** The statements of the new lines go into the doc comment of `tests/scenario_97_a_seats_trial.rs`, and the harness gains the two estimates beside and the writing of `points.md` by the table above, each stated by the architect before code is delegated. `tests/scenario_95_the_estimate.rs` is not touched. There is no hand calculation: no number is computed but the shortfall of men, W less H.
3. **The harness is the proof's and is changed by this record alone,** in what it writes for condition 11. Nothing else of it is touched, and the files it wrote at b9e488a are not remade.
4. **Stage 4 is not closed by this record.** It is closed, with its named misses, when condition 10's times are read and the second test passes or the designer rules on its result (`as-built/0161-the-trial.md`).

## What it leaves out

- The words for a standing, and any other line of the answer.
- `sim_trial`'s own words for an estimate, the umpire's, which keep the one line. The two wordings differed before this record in how they name things, and differ after it in this line too.
- An estimate at the full size, which the first test did not read either.
- The table's dry run as a person reads it on the sheet: the test reads the seat's answer, as condition 11 has it.
- The opening estimates and the beliefs of the 39 days, which the designer ruled on Nov 28, 2026 are left as they are.

## Questions for the designer

Two, put to him with the amended plan. He answered both on Nov 28, 2026, and confirmed the record to be built.

1. **A loosening to confirm knowingly.** The fourth failure of the first test, a wrong standing for men the estimate calls "believed, standing unknown", is passed by the second test's marking and is not mended by the estimate ("What has been seen"). If he wants a standing read rightly, the words for it are changed by this record too and a point for it is added, before anything is built.
   **His answer: "Accept".** Estimate 5's failure is passed by the marking, as "What has been seen" says. The words for a standing do not change and no point asks for one.
2. **A known risk.** Question 2 now requires, on all six estimates, the day the trial was made from. Of the first test's readers one failed on it, and the marker then passed four who gave no last day; none was asked for the first. It is the likeliest place for the second test to miss. It is kept because it tests the line he ruled for: if a reader asked "when could it go" does not give the morning the line opens with, the line has not done its work.
   **His answer: "Keep it required".** The day tried from stays a point of question 2 on all six.
