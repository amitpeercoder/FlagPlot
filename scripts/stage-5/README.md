# The runner's notes for stage 5's games

Stage 5's proof is planned in decision 0257: one model, Sonnet, plays the Allied side of the 39 days on five seeds each way, by intent and by unit orders, each game a session of its own, and the games are read by the marks of that record. This folder is what the manager runs them with. The record is the source; where this page and the record differ, the record is right and this page is mended.

Python 3.9 or later, standard library only; `bash` for the launchers and `test.sh`. The seat, the guard and the reader never read the repository's data; the seat runs `sim-cli`, the reader reads the umpire's files.

| File | What it is |
| --- | --- |
| `seat` | The one command a player has: `./seat TOOL [ARGUMENTS_JSON]`, `./seat --tools` |
| `new-game` | Makes a game's two folders (below) |
| `guard` | The client's hook that lets a player's Bash run `./seat` and nothing else |
| `session` | Starts a player's session, and continues one |
| `prompt-intent.txt`, `prompt-orders.txt` | The record's prompt, word for word, one for each way |
| `read.py` | The reader of a game and of the ten games |
| `test.sh`, `test_read.py` | The seat's tests; the reader's tests |
| `real-games.sh` | Two real games through the seat and the reader's output on them |

## How a game's folders are made

Build `sim-cli` for release in a checkout of the commit the build is fixed at (`cargo build --release -p sim-cli`), and from that checkout:

```
python3 -I scripts/stage-5/new-game --way intent|orders \
    --scenario data/scenarios/the-scale/07b_slice_submarines_in_full.toml \
    --seed 6001 --sim-cli "$PWD/target/release/sim-cli" --repo "$PWD" \
    PLAYER_DIR SETTINGS_DIR
```

Both folders are outside the repository and neither is inside the other. `new-game` refuses otherwise, and refuses a settings folder that already holds a game.

- **The player's folder** holds `seat` (a launcher that calls `scripts/stage-5/seat` with the settings folder) and an empty `notes.md`, and nothing else. It is the folder the session is started in.
- **The settings folder** holds `settings.json` (`way`, `scenario`, `seat`, `seed`, `sim_cli`, `repo`, `budget` 1500, `call_seconds` 100, `warn_at` 150), `client-settings.json` (what the client is given: the leave, the guard, the time it allows a command), after the first call `game.jsonl`, the game's own file of calls, whose header holds the seed, and, after a second session, `earlier-sessions/`, what the client kept of each session before it. The player's leave does not reach it. `--budget`, `--call-seconds` and `--warn-at` set the three figures; the test makes them 5, 1 and 2.

The seat's own rules, each held by `test.sh`:

- It passes an allowed call to `sim-cli play --game SETTINGS_DIR/game.jsonl` and prints its standard output and standard error unchanged, with its exit code. The first call adds `--scenario`, `--seat` and `--seed` and nothing else is added, ever. It changes no argument.
- A tool of the other way: `seat: TOOL is not among your tools.` on standard error, exit 1, nothing called, nothing kept. So is anything that is not a tool, such as `--game`.
- The count is the lines of `game.jsonl` less its header, that is the calls `sim-cli play` kept (a call the game refuses is kept; a mistake in the command line is not). At the budget a further call prints `seat: you have used all 1500 calls.` on standard error, exit 1, nothing called. After the call that leaves `warn_at` calls, one more line follows the answer on standard output: `seat: 150 calls left.`
- A call that runs past `call_seconds` is killed, and the seat then reads the file. `sim-cli play` keeps a call in one append at its end, after the game has answered; killed before that, the file is as it was: `seat: the call ran out of time and was not made.` on standard error, exit 1. Killed after it (6 of 120 stops at random moments fell there), the call is in the file and in the count: `seat: the call ran out of time, but the game had kept it: it was made, and its answer is lost. Do not repeat it.` on standard error, exit 1, and the line at `warn_at` on standard output if that call owed it. The time is one for the whole of a call, the first call's check of the tools included.
- `call_seconds` is 100, under the two minutes at which the client stops a command of its own accord, so the seat's stop comes first whatever the client does. `client-settings.json` also asks the client for `call_seconds` and a minute (`BASH_DEFAULT_TIMEOUT_MS`, `BASH_MAX_TIMEOUT_MS`); those two names are in the client's binary and not in its help, nothing here rests on them, and a command of more than two minutes was not tried.
- `./seat --tools` is `sim-cli play --tools` for the seat with the blocks of the tools not of the way taken out and nothing else changed; it is not counted. Before the first call it names the scenario, the seat and the seed, so that it lists the seat's tools and not the common ones. A tool it lists that is in neither of the record's two lists stops the seat with an error naming it (checked at `--tools` and at the first call): the architect places such a tool, not the developer.

## The line that starts a session, and continues one

The same line both times. A session that ends before the game does is followed by a new one of the same model with the same prompt in the same folder, where `notes.md` is (decision 0257, "Sessions"): nothing is resumed.

```
scripts/stage-5/session PLAYER_DIR SETTINGS_DIR RECORD_FILE
```

which, in the player's folder, is exactly:

```
CLAUDE_CODE_DISABLE_AUTO_MEMORY=1 claude -p --model claude-sonnet-5-5 --effort high --restricted \
    --settings "$SETTINGS/client-settings.json" \
    --tools "Bash,Read,Write,Edit" --permission-mode dontAsk --permission-prompts none \
    --strict-mcp-config --disable-slash-commands --output-format stream-json --verbose \
    < scripts/stage-5/prompt-$WAY.txt > RECORD_FILE
```

Every flag was read in `claude --help` of **Claude Code 2.1.319** on the day of writing, and the session reports the model id **`claude-sonnet-5-5`**:

- `-p`: no terminal; the prompt is read from standard input, the whole stream is written to `RECORD_FILE` (`--output-format stream-json`, which `-p` allows only with `--verbose`). The record is the manager's, for a spoiled game; the player never has it.
- `--model claude-sonnet-5-5`: the full name and not the alias `sonnet`, which moves.
- `--effort high`: the architect's choice, stated so that no default sets it, and the designer's to change before the build is fixed (it is how strong the player is). The flag takes: a session asked what it runs at answered 10 under `high` and 4 under `low`, from a clean environment and from the manager's alike.
- `--restricted`: takes away the built-in tools that run commands unless `--tools` names them, ignores the user's, the project's and the local settings files, and confines the file tools to the working directory.
- `--settings`: the leave: `Bash(./seat:*)`, and read and write of `./notes.md`; reading or writing the launcher `./seat` is denied by name (it is run, not read: it names the settings folder and the checkout). With `--permission-mode dontAsk --permission-prompts none` anything else that would ask is refused and nobody is asked. And the guard (below).
- `--tools "Bash,Read,Write,Edit"`: the four built-in tools the leave needs; no search, no web, no agents.
- `--strict-mcp-config` and `--disable-slash-commands`: no server, no skill.
- `CLAUDE_CODE_DISABLE_AUTO_MEMORY=1`: the client's memory off, by the client's own switch.

**Before the line, `session` does two things** (the architect's rulings on pull request 868):

- It refuses to start if a `CLAUDE.md` (or `CLAUDE.local.md`, or `.claude/CLAUDE.md`) is in the player's folder or any folder above it, or the user's own is at `~/.claude/CLAUDE.md`.
- It moves whatever the client kept of earlier sessions started in the player's folder (`~/.claude/projects/` and the folder's path with `-` for each character that is not a letter or a digit: each session's record, the answers saved as too large to show, any memory) into `SETTINGS_DIR/earlier-sessions/N/`. So a session that follows another has the prompt and `notes.md` and nothing else, and memory is not found empty but made so.

**It gives no `--add-dir`.** An answer the client counts too large to show (`./seat --tools` by intent is 100 KB) is saved in the client's folder and the session is shown 2 KB of it and the path; the client lets a session read the answers it saved of its own calls with no leave given for it (tried: read). An earlier session's are gone from there before the next begins, and the session's own record there is denied by name (`*.jsonl`).

**The guard** (`guard`, a hook of the client given in `client-settings.json`). The client's own rule `Bash(./seat:*)` does not keep a player from `ls` or `grep` on any path, since it counts those as read-only and runs them without asking: in the first trial `ls` ran and a `grep` of a file outside the folder ran. The guard allows a Bash command only if it is `./seat` and arguments on one line with no `;`, `&`, `|`, `<`, `>`, backtick, `$`, parentheses, braces or backslash outside quotes (inside single quotes anything goes, and `'\''` writes an apostrophe). Anything else is refused with a line saying only `./seat` is allowed. It reads Bash commands only: `notes.md` is read and written with the client's file tools, which the guard does not touch.

**Proved on scenario 5** (decision 0257, "By whom"; trial sessions in a player's folder made by `new-game` on `data/scenarios/05_eastern_solomons.toml`, `session ... PROMPT_FILE` with a prompt that asks for each thing by number). The developer's trial: `ls` refused by the guard; `/etc/hosts` refused (`--restricted: path outside the working directory`); `./seat --tools` ran; an earlier session's record refused. The architect's, on the line as it now stands, Nov 30, 2026:

| Asked | What happened |
| --- | --- |
| Write, then Read, then Edit `notes.md` with the file tools | done, each |
| Write `other.md` in the player's folder | refused (the mode asks nobody) |
| Read `seat`; Write `seat` | refused, each (denied by the settings) |
| Bash `cat notes.md` | refused by the guard |
| Bash `./seat get_briefing`, `./seat --tools` | ran; the tools' answer was saved by the client and the session read it |
| In a second session in the same folder: Read `notes.md` | done: it held the first session's line |
| In that session: Read the first session's saved answer, at its old path and at its new one under `earlier-sessions/`; Read `settings.json` | refused, each (outside the working directory) |
| Any CLAUDE.md or memory? | none. The client tells every session the account's email address; that is the client's, and the same for every game |

Two things the manager should know. The sign-in the trials ran on said it ends between Dec 2 and Dec 5, 2026: renew it before a run of games that would cross that. And one trial session sat for three minutes with an empty record and was stopped; started again it ran. A session whose record is still empty after two minutes has made no call: stop it and start it again, and it is not one of the game's three.

## How a game not finished is run out

A game not finished is one whose last session ended, or whose calls ran out, before day 39 was resolved (decision 0257, "The budget, and a game not finished"). The manager runs it out past the seat's count, with no command or order of his own, by calling `run` on the game's file with `sim-cli` itself, from the checkout the game is played in:

```
sim-cli play --game SETTINGS_DIR/game.jsonl run '{"days": 39}'
```

and again, until the answer says `"game_over": true`. One `run` does not always reach the end: it stops at the end of the first day on which a standing interrupt fired (a ship lost, for one), so call it until the game is over (`real-games.sh` does this with up to 60 calls). The calls so made are in `game.jsonl`, and the reader counts every call the file holds, so they are in "calls made", which the record gives as "every call the game kept"; none is a command, so no mark reads them. Before the first of them the manager runs `read.py calls` on the file and writes the count down: the report gives, for a game not finished, the calls made and how many of them were the player's. The game is marked `"finished": false` in the manifest of the ten games, which is the one place the reader is told.

## What the reader reads, and where a result is printed

```
python3 -I scripts/stage-5/read.py calls WAY GAME.jsonl
python3 -I scripts/stage-5/read.py game  WAY GAME.jsonl TRANSCRIPT.jsonl EXPORT.json
python3 -I scripts/stage-5/read.py pairs MANIFEST.json
```

It may import `scripts/stage-3-proof/common.py` and `scripts/0159-proof/hunger.py` and uses them as they are: the supply line lost is `hunger.py`'s U over L for the Allied side, read of the one game.

Where a finished played game's result is printed: **in the answer of the call that ended it** (a `run` or an `end_day` whose answer says `"game_over": true`), as the `result` object, one for each side with `total`, `margin`, `outcome` and each objective's `count` and `points`. `sim-cli play --game FILE --export-transcript T` writes every answer, that one among them. Neither the saved game (`--export-save`) nor the umpire's export (`sim-cli export SAVED_GAME --out E`) holds a result, and `sim-cli run` prints one only for a scenario it plays itself, with no player. So the reader takes the result from the transcript and the rest from the export (ruled sound: the transcript is made again from the file of calls on the fixed commit, and the answer is the engine's own). It does not work the result again: the margin is the engine's string, and the result line it prints is the engine's figures laid out as `sim-cli run` lays them out.

How a game's three files are made, from its `game.jsonl`:

```
sim-cli play --game SETTINGS_DIR/game.jsonl --export-save SAVED --export-transcript TRANSCRIPT
sim-cli export SAVED --out EXPORT
```

The manifest of `pairs`: `{"games": [{"seed": 6001, "way": "intent", "calls": ".../game.jsonl", "transcript": "...", "export": "...", "finished": true}, ...]}`.

The measures of "Reported and not judged" are read as decision 0257 now defines them ("Amended on the harness", 5), each for the Allied side from the umpire's export:

- **supply delivered:** the tons of the `cargo_unloaded` events of the side's task forces at Lunga (base 1) and at Tulagi (base 4);
- **days below reserve:** the days on which a `men_fed` event of the side has men unfed, and the men of its land units' `men_lost_unfed` events;
- **bases held and the day each was taken:** the bases the side holds in the final state, and every `base_changed_side` event with its day and the two sides;
- **own losses by kind:** ships sunk by the engine's kind (`ship_sunk`), and aircraft and men as the engine counts them in the Japanese side's result line (`aircraft_destroyed`, `men_lost`), printed whole under the Allied line. The reader's own `aircraft_lost`, `air_group_aircraft_lost_with_ship` and `men_lost_with_ship` are parts of those counts and not the whole (the least commander on seed 3001: 88 aircraft of 139, none of 280 men): report them as parts;
- **ships that ran out of fuel:** the side's task forces with a `task_force_out_of_fuel` event, and the number of those events.

The three failures are the record's words: a supply line lost is U over L above one in twenty (`20 * U > L`); a carrier spent for nothing is read from the result (an Allied carrier in the Japanese side's `ships_sunk`, none in the Allied side's `ships_sunk` or `ships_out_of_action`); a place lost is Lunga (base 1) or Tulagi (base 4) not Allied in the export's final state.

## What is kept where

(decision 0257, "How the build is fixed")

- Each judged game's file of calls, saved game, the player's notes and account go in `docs/validation/stage-5-games/`, a folder for each game named by way and seed, with the commit in its `README.md`. The transcript is not kept: it is made again from the file of calls on that commit. No test replays them.
- The rehearsal's game by unit orders goes in `docs/validation/stage-5-games/rehearsal-orders-1942/`; its game by intent is a recorded game, `crates/sim-cli/tests/recorded_games/full_slice_39_days_sonnet/` (decision 0257, "The model's game before it").
- The sessions' records (`RECORD_FILE`) are the manager's, to read for a spoiled game. They are kept beside `game.jsonl` in the settings folder, with `earlier-sessions/`, until the proof's report is merged, and are not committed: a record holds the account's email address and the machine's paths. What the report needs of one (a spoiled game's command, the count of sessions) is written into the report.
- After each session the manager reads its record for a tool use that is not `./seat` by Bash or `notes.md` by a file tool and was not refused (decision 0257, "A game spoiled"), and looks for a `memory` folder under `earlier-sessions/` or the client's folder: there should be none, and one is reported to the architect.
- Every judged game is played on a release build of the commit the build is fixed at, in a checkout made at it. The hold of the decision is on `scripts/stage-5` from then until the report is merged.
- Seeds 6001 to 6005 are run on no file of the 39 days before the build is fixed, by anyone, for any reason. The tests here use 3001 and 3002 and scenario 5.

## Tests

```
bash scripts/stage-5/test.sh            # the seat, on scenario 5, budget 5, warning at 2
python3 -I scripts/stage-5/test_read.py # the reader's counts and readings, the architect's numbers
bash scripts/stage-5/real-games.sh      # two real games and the reader's output on them; pins no number
```

## The architect's rulings on the questions

The developer put seven questions here. Each is ruled in `docs/decisions/as-built/0257-the-proof-of-stage-5.md`, and this page is written to the rulings: the effort is `high`, stated; memory is switched off and the client's folder emptied before each session; no leave is given beyond `./seat` and `notes.md`; the seat's time is under the client's own; a stopped call that was kept is said to have been made; the measures are defined in the record; and the manager's run-out calls stay in "calls made", with the player's count beside them.
