# 0229, as built: A build of the game for the browser

Decision 0229 was written before decision 0233 and keeps its form: the rulings on its first four stages and what they built are in the record itself. What is ruled on it from Nov 29, 2026 is added here, at the end, and never rewritten.

## Amended: kept games on a site that every merge replaces (the architect, Nov 29, 2026)

### Why

Ruling 34 kept a game to the build it was begun on, each build in a folder of its own that was never changed, published by a workflow started by hand and removed by hand "when no one has a game on them". On Nov 29, 2026 the designer decided, and it stands, that every push to `main` that passes CI is put on flagplot.lazyjack.app (pull request 824). The `deploy` job copies the one site with `rsync --delete`: the whole site is replaced at each merge, a dozen or more times on a busy day. Stage 5, kept games, could not be built on both: a game kept in the browser would meet a different module and pack at the next merge.

### What was read

`web/door.js`, `web/worker.js`, `scripts/web/build.sh`, the `deploy` job of `.github/workflows/ci.yml`, `crates/sim-web/src/lib.rs` (`begin`, `resume`), `crates/sim-cli/src/game_file.rs` (`Pin`, `Header`), `crates/sim-agent/src/record.rs` (`WATCHER_TOOLS`), decisions 0172, 0178 (rule 20) and 0244, and `main`'s history from 22 to 29 November.

Three things found there bear on the ruling:

- **The pin does not see a change to the code alone.** It holds the rules version, the doctrine's version, the seed and the hash of the scenario and of each data file. A mend in a crate that raises neither version leaves the pin as it was, and `resume` would replay the game on the changed code with no word said. Natively that is guarded by nobody changing the program under a game; on a site rebuilt at every merge it is the common case.
- **A game file holds calls and no answers,** so a replay on other code cannot tell by itself that it has become another game, unless a call happens to be refused.
- **`trial` is not a read.** A kept game plays every dry run again when it is taken up (decision 0178, rule 20), and a dry run of the standard size on the 39 days is about 44 seconds natively.

### What was weighed

1. **The game is replayed on the new build, and where it differs the player is told and offered to begin again or to go on from the new world.** Not taken. Where the pin differs, the door refuses, as natively, and decision 0172 says why: an order once taken may be refused and a handle may name another unit. "Going on from the new world" is a game in which the commander's orders were given on days that no longer happened as he saw them. Where the pin is the same, the difference cannot be told at all without keeping every answer beside every call and comparing them, and what the seat cannot see would still differ unseen. It also ends most games within a day of their beginning, which is not keeping them.
2. **The save is the command list and the seed, replayed.** That is what a game file already is (ruling 32). It says nothing about which code replays it, which is the whole question.
3. **The game records what it was begun on, and the site keeps that.** Taken, in this form: what is kept is the engine, not the build.

### What is ruled

- **The engine** is the module and the pack: the three files that decide every answer. It is named by the SHA-256 of their bytes. A game belongs to its engine and is never replayed on another; the page hands the door only a game of the door's own engine. (Ruling 34.)
- **The site keeps one folder for each engine,** each a whole build, under `e/`; the top opens the newest. A merge whose engine is the newest's replaces that folder's page in place, which reaches the games in hand and is safe because their answers are the same; a merge with a new engine makes a new folder. A change to the page, a document or a script therefore costs no disk and ends no game. (Ruling 34.)
- **A replaced engine is kept a stated number of days, then removed by the deploy.** The server runs no code and counts no one, so the calendar is the only rule there can be, and the page can say beforehand until what date a game can be taken up. The number of days and the disk are the designer's (question 8); the architect recommended 14, and the designer answered 7 on Nov 29, 2026 ("The designer's answers", below). (Rulings 34 and 43.)
- **A game whose engine is gone is told so, in one sentence, and is not replayed.** It stays listed and its file can be taken out. (Ruling 34, statement 18.)
- **The game file names its build,** in its header, written by the door: so a file put in is taken up only on its own engine, and a file sent with a report says which commit replays it. A file that names no build is refused in the browser. (Rulings 17 and 35.)
- **The browser's storage is treated as what it is:** the database's shape is fixed for good, since old pages go on reading it; one window plays a game; a game the browser will not keep is said not to be kept; and an answer is shown only after it is kept. (Rulings 32 and 33.)
- **The deploy checks what it ships.** Ruling 49 required `check.mjs` on the files published. The job of pull request 824 builds the site again and does not run it, so what is shipped is not what the `web` job checked. Stage 7 adds the step. (Ruling 49.)
- **The cost of taking a game up is said, not mended.** Every reload plays the game again, dry runs and all. Stage 6 measures it; the remedy, if one is wanted, is a record of its own. (Ruling 33; `docs/open-work.md`, "Costs that grow with a campaign's length".)
- **The order of what is left:** stage 7 as amended, then stage 5, then stage 6. Stage 7 comes first because kept games without kept engines would be lost at the next merge that touches a crate.

### What changed in the record's text

The Status, Summary and Standing lines; rulings 11 (an engine is named by its bytes), 17 (`begin` takes the build's name), 32 (the record and the three things fixed about the browser's storage), 33 (the cost of taking up, and keeping before showing), 34 (rewritten), 35 (the header's `build`), 42 (the cost criterion), 43 (the host as it is), 45 (what the line that names the build gives) and 49 (the deploy checks what it ships); stages 5 and 7, with statements 18 and 19a to 19e and 20 to 24; "What keeps the desktop program cheap", item 4; "What it leaves out" and "What it costs"; and the questions, where 1 and 2 are marked answered and 8 and 9 are added. The rulings on pull requests 732 to 734 and the two "As built" sections are history and are left as written; where they say "stage 7" they mean the stage as first planned.

### Its class

Class 2, a bounded change. It changes what the table's page and the deploy give, with the rules as they are: no rule, no state, no draw, no event, no order or tool kind, no figure, no scenario, nothing in who knows what (the record kept is the seat's own game file, as ruling 25 has it, and the engine's name is a hash), no crate boundary and no dependency. The door's `begin` takes one more key and a game file's header may carry one more; no recorded game carries it, so none moves. Each of the two stages is class 2 when built: the architect reads the pull request, and is shown for stage 7 the diff of the `deploy` job whole, the layout script with its test, and the measure of statement 23; for stage 5 the diff of `door.js`, of `crates/sim-web` and `game_file.rs`, the as-built notes by browser, and the check as printed.

Class 2 asks for no independent review and no word of the designer's. This amendment has both all the same: the review because it changes an approved plan, and questions 8 and 9 because a player sees the one and the designer's server pays for the other.

### Noted, and not part of this amendment

- Statement 16 by hand in Chrome, Safari and Firefox was owed before anything was published, and the site is published. It is still owed (`docs/open-work.md`).
- GitHub's rule for jobs that wait in one group keeps only the newest waiting, so a merge between two others may never be deployed. Nothing here depends on every merge being deployed: the layout is worked out from the list on the site at the time.

## Amended on review (Nov 29, 2026)

A reviewer who had not seen the amendment written, and was not shown the section above, read the amended record against the code, the deploy job and what a browser, rsync and GitHub do. The architect checked each finding. All held but part of one.

1. **An engine that comes back had no rule.** A change taken back gives the engine before it again. Ruling 34 and statement 21 now say it: that folder is the newest again, its replaced date struck out, and the one that was newest is marked replaced.
2. **`resume` would have dropped the header's `build`,** since the door reads a header into its own fields and writes it from them (`game_file.rs`, `from_line` and `to_line`). A game taken up and then taken out would have named no build and been refused. Ruling 35 says the header holds the key, and statement 19a that a resumed door's file still carries it.
3. **The browser's cache could break the routing.** Ruling 42 lets nothing rest on a header. Ruling 34 now has the pages fetch the two lists past the cache, the top page read the list and hold no folder's name, and the scripts named by addresses that carry the page's commit.
4. **The disk was bounded only by the calendar, and two things leaked.** Taken: what a merge removes is everything under `e/` the new list does not hold, so a folder left by a failed deploy goes; the first layout removes today's files at the top; and the job warns above a size the designer names (question 8). **Not taken: a hard stop above a size.** It would stop the deploys the designer decided every merge makes, or remove engines before the date a player was shown. The record now says plainly that days alone do not bound the disk.
5. **The restricted key was not shown able to do it.** Ruling 43 names the means: the list read from the site's own address, the folder copied with `--delete` inside it alone, the rest removed by a copy of the top with a filter; the step of pull request 824 replaced; and the key's leave confirmed from the server before it is relied on.
6. **The guard against an older build compared days,** so the same day's older commit passed. Times are to the second (ruling 34, statement 21).
7. **The list and what goes with the tab are read by old pages** and had no rule. They have the database's: fields are added, never changed or taken away (ruling 34).
8. **Nothing said which call is kept** without a second list of the reads in JavaScript. `door.js` asks for the game file after every call and writes where the text has changed (ruling 33).
9. **Text the amendment made untrue.** Ruling 27's pointer is mended. The rest is history and is left as written, read so: the rulings on pull request 734 say "stage 7 does not begin until the three are written here", which was said of publishing; the site is published, stage 7 as amended is its layout and does not wait for them, and statement 16 stays owed and is done with stage 5's own run in the three browsers. "What the review changed", items 16 and 19, describe ruling 34 as first planned. The rulings on pull request 732, item 2, give `begin`'s request without `build`; ruling 17 has it now.
10. **Two failures had no handling.** A folder removed leaves a page of a few lines that goes to the top, in place of the host's bare page; and a list that could not be fetched is told from a list that is not there, so that a player is not led to remove a game that is only out of reach (ruling 34, statement 19f).
11. **Statements.** 19b says what holds it (the order of `door.js`, and a run by hand); 22 is called a fact of the workflow; 23 now measures two merges with the same sources, which is the case that matters, and not one commit built twice; 20 says how the three files are hashed.
12. **Small things taken:** no lock on a page not served securely, where no game is kept and the page says so (ruling 32); Firefox asks the player's leave when the page asks to keep its storage, said in question 9; the date shown is in the player's own time and never later than the folder lasts.

The reviewer found sound, against the code: that the module, its glue and the pack are everything that decides an answer; that the native programs read past a header key they do not know and `play` leaves the first line as it is; that the deploy runs no check today; the arithmetic of question 8; and that one origin's database, locks and tab storage work as the record uses them. Judging from decision 0233 alone, the reviewer read the change as class 2, with questions 8 and 9 the designer's before stage 7 begins.

## The designer's answers of Nov 29, 2026

Given the day the amendment was merged (pull request 835), and written into the record where each question stands.

- **Question 8, the days a replaced build is kept: 7.** His words: "Let's start with 7. If the games may be kept on a different server (say, a cdn or a different file server) we may change the retention in the future". The architect had recommended 14. The number is a figure of the deploy and can be set again. He named no size for the warning; the architect sets it at 2 GB, twice what 7 days hold at the last week's average rate of merges (about 60 folders and 1 GB), as the 4 GB offered for 14 days was. Statement 21's case is rewritten for 7 days. Stage 7 no longer waits on anything.
- **Question 9, what a player is shown: the date,** as recommended and as drafted in the record.
- **The terms of the project's own files in a published build: "All rights reserved".** `scripts/web/notice.py` writes the line in `NOTICE`, and `web/check.mjs` holds it (the record, "As built: the notice").


## Stage 7 as built (Nov 30, 2026)

Built by a developer; the architect reads it (class 2). Where it differs from the record or fills a gap:

- **Files.** `scripts/web/layout.py` (`info` writes `build.json`; `plan` works the new list and the top out; `lay_out` is the pure function statement 21 names), `scripts/web/publish.sh` (the deploy's copy, ruling 43), `scripts/web/top.html` (the page at the top), `scripts/web/test_layout.py` (statements 21 to 23, with GNU rsync on a fake server in a scratch folder), `web/check.mjs` (statement 20: the name worked out again; the page's tag), `ci.yml` (the check on what is shipped before the copy, the copy, and the check of the answers).
- **The list's shape** (`builds.json`): `version`, `days`, `newest`, `builds` (each `engine`, `engine_sha256`, `first_date`, `first_commit`, `page_date`, `page_commit`, and `replaced` once replaced) and `gone`, the names of every folder removed. `gone` is the one addition the record did not name: a stub is left where a folder was removed, and removal is "everything under `e/` that the list does not hold", so the stubs are written from the list each time or the next merge would remove them. An engine that returns leaves `gone`.
- **A commit not later than the newest folder's page** stops `layout.py` (exit 3); `publish.sh` takes that as nothing to do, says so in the job's summary and ends green, so that a re-run of the same commit or a merge that waited behind a newer one is not a red job. Nothing is copied or removed.
- **Fail safe.** Every copy is tried with `--dry-run` before any is made; a refused copy stops the job; the list read as anything but 200 or 404 stops it; a 404 is believed only if the server's top holds neither `e/` nor `builds.json`; and before the copy of the top that removes, its `--dry-run` is read and the job stops if it would delete a kept folder. The copy of the top uses `--delete-after`, so the new top page and `builds.json` land before the old flat files go. If a run fails after `e/` is made and before the list is written, every later deploy stops on "the host says there is no list"; the cure is to remove `e/` on the server by hand (`/srv/flagplot/site/e`).
- **Copies use `--checksum`,** since a page replaced in place may keep its size and, to the second, its time.
- **`door.js?v=<commit>`.** The page names the door by the commit, and the door puts the same query on the worker and on every file it fetches (ruling 34).
- **Not done here:** the compiler's settings that make the module smaller (they need the wasm toolchain); the measure of statement 23 and statement 24 on the site itself, which are read after the first merges.
