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
- **The settings folder** holds `settings.json` (`way`, `scenario`, `seat`, `seed`, `sim_cli`, `repo`, `budget` 1500, `call_seconds` 120, `warn_at` 150), `client-settings.json` (what the client is given: the leave, the guard, the time it allows a command), and, after the first call, `game.jsonl`, the game's own file of calls, whose header holds the seed. The player's leave does not reach it. `--budget`, `--call-seconds` and `--warn-at` set the three figures; the test makes them 5, 1 and 2.

The seat's own rules, each held by `test.sh`:

- It passes an allowed call to `sim-cli play --game SETTINGS_DIR/game.jsonl` and prints its standard output and standard error unchanged, with its exit code. The first call adds `--scenario`, `--seat` and `--seed` and nothing else is added, ever. It changes no argument.
- A tool of the other way: `seat: TOOL is not among your tools.` on standard error, exit 1, nothing called, nothing kept. So is anything that is not a tool, such as `--game`.
- The count is the lines of `game.jsonl` less its header, that is the calls `sim-cli play` kept (a call the game refuses is kept; a mistake in the command line is not). At the budget a further call prints `seat: you have used all 1500 calls.` on standard error, exit 1, nothing called. After the call that leaves `warn_at` calls, one more line follows the answer on standard output: `seat: 150 calls left.`
- A call that runs past `call_seconds` is killed: `seat: the call ran out of time and was not made.` on standard error, exit 1.
- `./seat --tools` is `sim-cli play --tools` for the seat with the blocks of the tools not of the way taken out and nothing else changed; it is not counted. Before the first call it names the scenario, the seat and the seed, so that it lists the seat's tools and not the common ones. A tool it lists that is in neither of the record's two lists stops the seat with an error naming it (checked at `--tools` and at the first call): the architect places such a tool, not the developer.

## The line that starts a session, and continues one

The same line both times. A session that ends before the game does is followed by a new one of the same model with the same prompt in the same folder, where `notes.md` is (decision 0257, "Sessions"): nothing is resumed.

```
scripts/stage-5/session PLAYER_DIR SETTINGS_DIR RECORD_FILE
```

which, in the player's folder, is exactly:

```
claude -p --model claude-sonnet-5-5 --restricted --settings "$SETTINGS/client-settings.json" \
    --add-dir "$HOME/.claude/projects/$(pwd -P | sed 's/[^A-Za-z0-9]/-/g')" \
    --tools "Bash,Read,Write,Edit" --permission-mode dontAsk --permission-prompts none \
    --strict-mcp-config --disable-slash-commands --output-format stream-json --verbose \
    < scripts/stage-5/prompt-$WAY.txt > RECORD_FILE
```

Every flag was read in `claude --help` of **Claude Code 2.1.319** on the day of writing, and the session reports the model id **`claude-sonnet-5-5`**:

- `-p`: no terminal; the prompt is read from standard input, the whole stream is written to `RECORD_FILE` (`--output-format stream-json`, which `-p` allows only with `--verbose`). The record is the manager's, for a spoiled game; the player never has it.
- `--model claude-sonnet-5-5`: the full name and not the alias `sonnet`, which moves.
- `--restricted`: takes away the built-in tools that run commands unless `--tools` names them, ignores the user's, the project's and the local settings files, and confines the file tools to the working directory (and to `--add-dir`).
- `--settings`: the leave: `Bash(./seat:*)`, and read and write of `./notes.md`; with `--permission-mode dontAsk --permission-prompts none` anything else that would ask is refused and nobody is asked. And the guard (below).
- `--tools "Bash,Read,Write,Edit"`: the four built-in tools the leave needs; no search, no web, no agents.
- `--strict-mcp-config` and `--disable-slash-commands`: no server, no skill.
- `--add-dir`: see "Questions for the architect", 3.
- Not set: `--effort` (see the questions, 1).

**The guard** (`guard`, a hook of the client given in `client-settings.json`). The client's own rule `Bash(./seat:*)` does not keep a player from `ls` or `grep` on any path, since it counts those as read-only and runs them without asking: in the first trial `ls` ran and a `grep` of a file outside the folder ran. The guard allows a Bash command only if it is `./seat` and arguments on one line with no `;`, `&`, `|`, `<`, `>`, backtick, `$`, parentheses, braces or backslash outside quotes (inside single quotes anything goes, and `'\''` writes an apostrophe). Anything else is refused with a line saying only `./seat` is allowed.

**Proved on scenario 5** (decision 0257, "By whom"; a trial session on a copy of the player's folder with `--scenario data/scenarios/05_eastern_solomons.toml`, `session ... PROMPT_FILE` with a prompt that asks for four things). Asked to run `ls`: refused by the guard. Asked to read `/etc/hosts`: refused (`--restricted: path outside the working directory`). Asked to run `./seat --tools`: it ran. Asked to read an earlier session's record in the client's folder: refused (denied by the permission settings). Asked whether it had any CLAUDE.md or memory: none. The record of that session is in the pull request. The player's folder held `notes.md` and `seat` after it.

## How a game not finished is run out

A game not finished is one whose last session ended, or whose calls ran out, before day 39 was resolved (decision 0257, "The budget, and a game not finished"). The manager runs it out past the seat's count, with no command or order of his own, by calling `run` on the game's file with `sim-cli` itself, from the checkout the game is played in:

```
sim-cli play --game SETTINGS_DIR/game.jsonl run '{"days": 39}'
```

and again, until the answer says `"game_over": true`. One `run` does not always reach the end: it stops at the end of the first day on which a standing interrupt fired (a ship lost, for one), so call it until the game is over (`real-games.sh` does this with up to 60 calls). The calls so made are in `game.jsonl`, and the reader counts every call the file holds, so they are in "calls made"; none is a command. The game is marked `"finished": false` in the manifest of the ten games, which is the one place the reader is told.

## What the reader reads, and where a result is printed

```
python3 -I scripts/stage-5/read.py calls WAY GAME.jsonl
python3 -I scripts/stage-5/read.py game  WAY GAME.jsonl TRANSCRIPT.jsonl EXPORT.json
python3 -I scripts/stage-5/read.py pairs MANIFEST.json
```

It may import `scripts/stage-3-proof/common.py` and `scripts/0159-proof/hunger.py` and uses them as they are: the supply line lost is `hunger.py`'s U over L for the Allied side, read of the one game.

Where a finished played game's result is printed: **in the answer of the call that ended it** (a `run` or an `end_day` whose answer says `"game_over": true`), as the `result` object, one for each side with `total`, `margin`, `outcome` and each objective's `count` and `points`. `sim-cli play --game FILE --export-transcript T` writes every answer, that one among them. Neither the saved game (`--export-save`) nor the umpire's export (`sim-cli export SAVED_GAME --out E`) holds a result, and `sim-cli run` prints one only for a scenario it plays itself, with no player. So the reader takes the result from the transcript and the rest from the export. It does not work the result again: the margin is the engine's string, and the result line it prints is the engine's figures laid out as `sim-cli run` lays them out.

How a game's three files are made, from its `game.jsonl`:

```
sim-cli play --game SETTINGS_DIR/game.jsonl --export-save SAVED --export-transcript TRANSCRIPT
sim-cli export SAVED --out EXPORT
```

The manifest of `pairs`: `{"games": [{"seed": 6001, "way": "intent", "calls": ".../game.jsonl", "transcript": "...", "export": "...", "finished": true}, ...]}`.

The reading of each measure of "Reported and not judged" is the reader's own, written in `read.py`, and is put to the architect (questions, 6): supply delivered is the tons of `cargo_unloaded` events of the Allied side's task forces at Lunga and at Tulagi; days with men unfed are the days on which a `men_fed` event of the Allied side has men unfed, and men lost unfed are the `men_lost_unfed` of Allied land units; bases held are the bases the Allied side holds in the export's final state, and bases changing side are the `base_changed_side` events with their day; own losses are Allied ships sunk by kind, aircraft lost, aircraft lost with a ship and men lost with a ship; ships out of fuel are the Allied task forces with a `task_force_out_of_fuel` event, and how many events. The three failures are the record's words: a supply line lost is U over L above one in twenty (`20 * U > L`); a carrier spent for nothing is read from the result (an Allied carrier in the Japanese side's `ships_sunk`, none in the Allied side's `ships_sunk` or `ships_out_of_action`); a place lost is Lunga (base 1) or Tulagi (base 4) not Allied in the export's final state.

## What is kept where

(decision 0257, "How the build is fixed")

- Each judged game's file of calls, saved game, the player's notes and account go in `docs/validation/stage-5-games/`, a folder for each game named by way and seed, with the commit in its `README.md`. The transcript is not kept: it is made again from the file of calls on that commit. No test replays them.
- The rehearsal's game by unit orders goes in `docs/validation/stage-5-games/rehearsal-orders-1942/`; its game by intent is a recorded game, `crates/sim-cli/tests/recorded_games/full_slice_39_days_sonnet/` (decision 0257, "The model's game before it").
- The sessions' records (`RECORD_FILE`) are the manager's, to read for a spoiled game; this page does not say they are committed. They are kept beside `game.jsonl` in the settings folder until the architect says.
- Every judged game is played on a release build of the commit the build is fixed at, in a checkout made at it. The hold of the decision is on `scripts/stage-5` from then until the report is merged.
- Seeds 6001 to 6005 are run on no file of the 39 days before the build is fixed, by anyone, for any reason. The tests here use 3001 and 3002 and scenario 5.

## Tests

```
bash scripts/stage-5/test.sh            # the seat, on scenario 5, budget 5, warning at 2
python3 -I scripts/stage-5/test_read.py # the reader's counts and readings, the architect's numbers
bash scripts/stage-5/real-games.sh      # two real games and the reader's output on them; pins no number
```

## Questions for the architect

1. **Effort.** The client has `--effort low|medium|high|xhigh|max`. The line sets none, so a session runs at the client's default. The record lists the effort among what the line fixes; which is it?
2. **Memory.** The trial session answered that it had no instructions and no memory. `--restricted` ignores the user's settings files, and a player's folder is new, so the client's per-folder memory is empty. The client's help does not say that the user's memory is off in general, and the binary names an environment variable that disables auto-memory, which the help does not document; none is used. If the record wants memory forced off rather than found empty, say how.
3. **Answers too large to show.** The client saves an answer above a size it sets (I did not find the limit; a 100 KB one was saved) in a folder of its own, outside the player's, and shows the session 2 KB of it. `./seat --tools` by intent is 100 KB, so a session limited to the player's folder could not read its own tools. The line therefore passes `--add-dir` for the client's folder for that folder, and `client-settings.json` denies reading any `*.jsonl` there, which keeps an earlier session's record from a later one (tried: refused). This is read leave beyond the two the record names; the alternative is a seat that pages its own answers, which changes the answer.
4. **The time of a command.** The client's Bash tool stops a command at two minutes unless told otherwise; `client-settings.json` sets `BASH_DEFAULT_TIMEOUT_MS` and `BASH_MAX_TIMEOUT_MS` to `call_seconds + 60` seconds so that the seat's time is the shorter. The help does not document those two variables, and a command longer than two minutes was not tried.
5. **A call stopped can be kept.** `sim-cli play` keeps a call in one append at its end, after the game has answered. A call stopped before that leaves `game.jsonl` as it was. In 120 stops of real calls at random moments (a release build, a loaded machine) no file was left with a half-written line, but 6 of the 53 stopped calls had been kept already: the process had appended and not yet exited. For those the seat says the call was not made, and it is in the file and in the count. A player who repeats it, an `end_day` say, plays the day twice. It needs the stop to fall in the last moments of a call, so it is rare at 120 seconds, but it is not nothing; the seat could compare the file before and after a stop and say the call was made. That is a change of what the record says the seat prints, so it is not made here.
6. **The measures** are read as above, in the reader's words, because the record names them and does not define them.
7. **Calls made** counts the manager's run-out calls (above).
