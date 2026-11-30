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
- **`trial` is not a read.** A kept game plays every dry run again when it is taken up (decision 0178, rule 20), and a dry run of the standard size on the 39 days is about 44 seconds natively. *The figure was stale when written and is corrected on Nov 30, 2026: under a second ("Stage 6 read", below, ruling 3). The ruling that rests on the sentence stands.*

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


## Stage 5 as built (Nov 30, 2026)

Built by a developer; the architect reads it (class 2). The record is followed; where it left a gap or was not followed, the words are below.

### What was built, and where

- **`crates/sim-web/src/lib.rs`, `crates/sim-cli/src/game_file.rs`, `play.rs`.** `begin` reads one more key, `build`: a name, as text, or null or left out; any other value is refused in one sentence. `Header` gains `build: Option<String>`, read by `from_line`, written by `to_line` only when it is there, so a file made natively is as it was and a resumed door gives its file with the key (statement 19a). `play` leaves the first line as it finds it. Tests: three in `crates/sim-cli/tests/door.rs` (statement 19a, in the file's own words) and the same in `web/check.mjs`, against the native `door` and the module: every answer and the saved game are those of a door begun without the key, the header differs in that key alone, `sim-cli play --export-save` gives the same saved game, and a door that resumed the file gives it again.
- **`web/door.js`.** The record (IndexedDB `flagplot`, version 1, the store `games` keyed by `name`, no index; written by `store.write`, which sets the fields it knows and leaves the rest), the lock (`flagplot-game-<name>`, taken with `ifAvailable` and held until the game is let go or the page goes), keeping (after every call the worker is asked for the game file and the record is written where its text is not the text last kept, one write after another; the answer is given after), taking up (`resume` of the record's file, announced as "being laid out again"), the engine and the list (`build.json` and `builds.json`, both fetched with `cache: 'no-store'`; a 404 for the list is told from any other failure), and the paths `/kept`, `/take`, `/remove`, `/file`, `/put` and `/day`. The worker is made after the lock is had, so a game another window plays makes none.
- **`table/index.html`.** The new game screen lists the games in hand (each with its words, TAKE UP, TAKE OUT and REMOVE, the last asked twice), a place to put a file in, the words that say games are not kept here, and the line that names the build (ruling 45). A GAME-menu button, "Game file", takes out the file of the game in hand. A full-screen notice says a game is being laid out again; another gives the fixed sentence when the module has ended, with a button that takes the game up again from its file (a reload) where it is kept, and one for a new game. The page's keys for a game are those of its name. The page reports its day to the door (`/day`), for the list. Under the bridge none of this is reached: every addition is behind `window.flagplotDoor`.
- **`web/kept.mjs`,** called by `web/check.mjs`: statements 17 (the part that needs no module), 18, 19, 19b to 19f, and ruling 27's taking up again, with stand-ins for the worker, IndexedDB, Web Locks and the host's two lists. The existing `ensure` checks (no worker for a game whose seat has stopped; a new game makes a new worker) are held there.

### Where it differs from the record, or fills a gap

- **The page reads `scenario` and `seat` of a file put in, as well as `build`.** Ruling 35 says "of a file the page reads the header's `build` and nothing else". A record for the list needs the scenario's name and the seat, and a game must be matched to a game of the list to be given its map and its directives; the module has no function to say which (the seven are fixed). `door.js` reads the three keys and nothing more; the pin, the doctrine and every call are the module's to judge when the game is taken up. A file whose scenario is not one the list offers for that seat is refused in one sentence.
- **The build's name is `<engine>-<commit>`,** the engine's sixteen digits, a hyphen, and the full commit that first made it (the list's `first_commit`; a folder the list does not hold, such as one on one's own machine, names its own commit). The date on the record is the list's `first_date` in the same way.
- **A game's name** is `g`, the time in base 36 and four random digits, made in JavaScript: the record's "the game's own name". It names the record, the lock and what the page keeps (`home.number`, which the page's keys use, is the name and not a count). `flagplot-games-begun` is no longer written.
- **`/new` leaves the game kept; `/restart` replaces it.** Ruling 34 gives the screen a list of games "in hand"; ending a game by "New game" would otherwise remove what the list is for. The page's two confirmations say so where the door keeps games ("It stays in the games kept." and "The game kept is replaced."); under the bridge they are as they were. The page's keys for a game are forgotten by restart, by removal and (through the bridge) by new game, not by new game on a kept game.
- **A file put in that the module refuses is removed,** and the choice forgotten, so no game is left listed that cannot be taken up. A game kept that the module refuses when taken up (its pin is not the pack's) stays listed and its choice is forgotten; the words are shown once.
- **Words of the page's own,** which the designer may change: "This game is open in another window."; "This game is not being kept: the browser will not store it, so closing the page ends the game." and the two like it for a page not served securely and for a build that cannot be named; "The game is being laid out again from its first evening. A long game takes a while."; "Its build cannot be reached just now." (the list could not be fetched); "Build of 30 November 2026, commit 1a2b3c4d, engine 0123456789abcdef." (ruling 45's line); the refusals of a file put in ("That is not a game file.", "This game file does not say which build it was begun on, so it cannot be taken up here.", "This game was begun on the build 1a2b3c4d, which this site no longer keeps. It cannot be taken up."). The two sentences of question 9 are the record's, word for word.
- **The date** is worked out as ruling 34 and question 9 say: the deploy keeps a replaced folder through the UTC date 7 days after the one it was replaced on, so it is there until that day ends in UTC at the least, and the date shown is the last day of the player's own that ends by then (`lastDay` in `door.js`; checked in six time zones in `web/kept.mjs`). For a game of the engine this folder holds, the sentence about the date is told only once the list says the engine is replaced.
- **Not done here:** the browsers' behaviour (below); the timing of a taking up (stage 6).

### What each browser does with a site's storage

Not yet read. It is owed to the run by hand in Chrome, Safari and Firefox (statement 16, and ruling 32's last paragraph), which this developer could not make. The record's own account stands until it is: Safari is documented to clear the storage of a site not opened for seven days of use; Firefox asks the player's leave when the page asks to keep its storage; a private window may refuse the database, which the page then says.

### What must be checked by hand in a browser (Chrome, Safari, Firefox)

1. A game of the 39 days begun, kept at day 10 (a few orders signed), the tab closed and the site opened again: the game is in the list on the new game screen; TAKE UP lays it out again (the notice shows), and its briefing and orders are as they were (statement 17).
2. The page reloaded at once after an order is signed: the order is in force (statement 19b).
3. The same game opened in a second window: the second is told "This game is open in another window." and the first plays on (19c).
4. A game file taken out ("Game file", and TAKE OUT in the list) and put in on the same site; one with the build's key taken off, which is refused; one begun on `sim-cli play`, which is refused (19d).
5. A private window, or a page served over plain HTTP from another machine: the page says the game is not being kept, and the game plays (19e).
6. On a site laid out by `scripts/web/layout.py` with two engines in the list and a game begun on the older: it is taken up in the older folder; with the older left out of the list it is listed with "no longer kept" and can be taken out and removed (statement 18). With `builds.json` made unreachable (the network panel's blocking), the game of another engine is listed as not to be reached and has no REMOVE (19f).
7. The date in the list in a time zone east of UTC and one west: never later than the folder lasts.
8. Firefox: the leave to keep storage is asked when the first game is kept, and the page plays whichever the answer.
9. A module that has ended (a panic cannot be forced; a worker that is killed from the browser's task manager does the same): the notice, the button that takes the game up again, and the game's last kept call in force.

## The architect's rulings on pull request 849 (stage 5, Nov 30, 2026)

Class 2, as the amendment said: no rule, no state, no draw, no event, no figure, no scenario. CI held on the pushed commit, every shard of the tests and the timing test among them; the two tests the developer saw fail on a loaded machine (`play_and_the_held_open_server_agree_over_the_thirty_nine_days_of_the_full_slice` and `time_reports_its_sections_and_changes_nothing`) passed there, and nothing in this change reaches either: no recorded game carries `build`, and `play` writes a header with none. Read: `door.js` whole, the diff of `crates/sim-web`, `game_file.rs` and `play.rs`, the page's diff, and `web/kept.mjs` as printed (66 checks).

### The developer's choices

- **`door.js` reads `scenario` and `seat` of a file put in, as well as `build`: accepted, and ruling 35 is amended to say so.** The ruling's reason was that the page never rewrites the file and never reads a number of it, where a seed would lose its digits. Two more strings of the header touch neither, and without them a file put in cannot be given its map or its directives, since the seven words of the module's door say nothing of which game a file is. One limit follows and is accepted: the file is matched against the list of the folder the player is in, so a file of an older engine whose game the newest build no longer offers is refused there in one sentence, though its own folder would play it. The file stays the player's.
- **`/new` leaves the game kept; `/restart` replaces it: accepted.** The record was silent. A list of games in hand that "New game" emptied would be no list; and beginning again is the one act that says the game before it is not wanted. The two confirmations say which, and under the bridge they are as they were.
- **The build's name is `<engine>-<full commit that first made it>`: accepted.** It is ruling 35's own two things, with a hyphen. Where the list could not be fetched when a game is begun, the name carries the commit of the page in the folder and not the engine's first; that commit builds the same engine, so `sim-cli play` on it replays the game all the same. Only the engine's sixteen digits are ever read back.
- **A file put in that the module refuses is removed: accepted, and narrowed** (mended here): only the module's own refusal of the file removes it. As built, a file of the page's that could not be fetched (the directives) while a file put in was being laid out removed the record too.
- **The words of the page's own: accepted as a developer's draft,** and they are the designer's to change (questions 5 and 9). None explains a rule of the game. The two sentences of question 9 are the record's, word for word, and are checked so in `web/kept.mjs`.

### The record's fields, fixed from here

The shape of ruling 32 is as built: the database `flagplot` at version 1, the store `games` keyed by `name`, no index. The fields a record carries from this build on, which a later page may add to and never changes or takes away: `name`, `file`, `scenario` (the id on the build's list), `title` (the scenario's name), `seat`, `allied` and `japanese` (who plays each side, `person` or `engine`, as the list's pairing has it), `day`, `engine`, `build` (the build's name), `built` (that build's date), `calls`, `kept`, and `fresh` (true for a file put in until it is first taken up). `scenario`, `allied`, `japanese`, `build` and `fresh` are beyond the list ruling 32 gave and are accepted: each is the page's own choice or the header's own text, and none is anything of the other side (statement 19).

### Truth and belief, and the bridge

Nothing new reads enemy truth. The door is handed a seat's answers and the seat's own game file, and what it keeps is that file and the fields above. The time on a record and a game's name are made in JavaScript and reach no part of the game: `begin` is given the scenario, the seat and the build's name. Under the bridge nothing changes: every addition to the page is behind `window.flagplotDoor` or reads `config.kept`, which the bridge does not give, and the table's screen check held in CI.

### Mended by the architect on the branch

- **The removal of a file put in,** as above.
- **A game let go is kept no further.** `endGame` now ends the keeping of the game it lets go, so a write still waiting (the page's day, say) cannot follow `/restart`'s removal of the record and leave a record with no game file, which no list shows and nothing removes.

### Noted, and not owed before the merge

- **A kept game whose record cannot be read when it is taken up** (the database opened a moment before and now refused) is begun again from its first evening, unkept, with the sentence that it is not being kept; the record is untouched. It should be refused and not begun. Rare; a developer's small job.
- **A lock the browser refuses outright** (not one held elsewhere) is told as "open in another window". It does not arise on a page served as the site is.
- The by-hand checks below are still owed, and "What each browser does with a site's storage" is still to be written from them.

## Stage 6 read (the architect, Nov 30, 2026; pull request 856)

The report is `docs/validation/web-build-speed.md`, with its harness in `scripts/web/speed/`. Read whole, with the harness, the page's rule for the sizes of a dry run, the scenario files' `trial` keys and the live site's headers. Its class is 2: a report under `docs/validation/` and scripts, no rule and no build step.

### The verdict

1. **Stage 6 is built: the report is written and its measure is fair.** The three marks of ruling 39 are met as measured, in headless Chrome 158 on an Apple M3 Pro: a late day 16 ms against 2 s, a game at day 39 taken up in 0.5 s against 60 s, a game opened from a cold page in 0.6 s from the machine itself and 2.9 s at 20 Mbit/s against 10 s. The machine was heavily loaded (a load average of 85 to 350 on 11 cores), which lengthens a time and never shortens one, so the figures are upper bounds for that machine. The workloads are the marks' own: the table's own 39 days (`table-rear-bases/07b_slice_submarines.toml`) with two orders and leave given, through the page's own door with the game kept after every call; a game cut at day 39 and taken up in a page opened again; a browser started with an empty cache. **The marks stay the designer's to accept or set again** (question 4), and statement 16, by hand in Chrome, Safari and Firefox, stays his.
2. **What the measure does not reach, said so that the marks are not read for more than they hold.**
   - *A person's game.* The script gives two orders and ends 39 days. A person's game has more calls kept, and its dry runs are played again when it is taken up: the take is the half second above and each kept dry run's own time. At the full size (2 to 5.5 s) about a dozen kept dry runs bring a reload to the minute of the mark. The amendment's "the cost of taking a game up is said, not mended" stands with this as its figure; no remedy is planned on it.
   - *Safari and Firefox* are not timed, and the harness drives only Chrome. Not asked for: the two marks on the game's own work are met by 45 times and more, which no difference between browsers' engines closes, and the third is the transfer's. If statement 16 by hand shows a day or a reload a person can feel in either browser, that is brought to the architect.
   - *The connection.* The rates are the developer's choice, with no latency. The architect checked the one thing they rest on: the live site sends the module gzipped (3.75 MB for the engine of the day), as the harness's server does.
   - *The map from Papua to Midway* (decision 0242) is not on the list; when a game on it is, the days, the take and the dry runs are taken again.
3. **The "about 44 seconds" of the amendment above was stale when it was written, and the fault is the architect's.** It is the designer's timing of Nov 27, 2026 on his machine of `scripts/time-table-dry-run.py`, a written plan played beside the staff's, taken before decision 0244's store of fields. On Nov 29, the day of the amendment, the same script had already been timed after the store at 1.8 s in a container that took 228 s before it (`as-built/0232-a-plan-the-commander-writes.md`, "The line of time, set again"). As measured now: the plain dry run of the standard size is 0.9 s from the evening before day 1 and 0.3 s from day 20, in the page and natively. Nothing was ruled on the 44 s but that the cost is said and not mended, which stands. The sentence is marked where it is and not rewritten.
4. **Decision 0244's owed reading is taken.** The module holds 29.2 MB at the end of the 39 days, the store of fields within it, and 410 MB after a dry run of the full size, against the target's 4 GB. The reading "before" that rule 12 of that record asked for is not taken and is not owed: it was asked so that the store's cost could be seen, and the store cannot cost more than the 29 MB the whole game holds.

### What differs from the record, and is accepted

5. **`time.html` is not built and `check.mjs` prints no timings; the harness outside the site stands in their place.** Ruling 38 named a page of the build and the same workloads in node. The harness measures more of what a player waits for (the page's door with the keeping, a real browser's cache and compile) and adds nothing to what is published. What is given up: a page anyone can open in any browser, and a ratio printed in CI's log at every merge, so a slowing is seen only when someone runs the harness. Accepted; ruling 38's own words were that no number fails CI. `as-built/0232`'s line that "`web/time.html` reads it" names a file that was never written.
6. **The harness belongs where it is.** `docs/engineering/layout.md` gives `scripts` to commands for working on the repository that are no part of the game, and `web` to the build and its check. `scripts/web/build.sh` copies named files and nothing from `scripts/web/speed/`; `notice.py` and the check of statement 15 read the assembled site, where it is not; no step of `.github/workflows/ci.yml` and no test walks `scripts/web/` (CI runs `build.sh` and `test_layout.py` by name). It is described in `docs/commands.md` from this pull request on, as the layout page asks of a script.

### Corrected in the report by the architect

7. **Where the clock is.** For a day, a quiet week and a dry run through the page, the clock is the harness's own, round its call to the page over the DevTools protocol, not the page's as the report said. Those figures hold the trip and are upper bounds; the module's own column is read in the page and is unaffected.
8. **Midway has a dry run, and it was not measured.** The report read the key `dry_run`, which only the 39 days carry, as the list of games with a dry run. A game has one where its file names a trial's figures, and Midway, the Coral Sea and the five days do, through the files they are built on; an entry without the key is offered all three sizes. Ruling 38's "a dry run on Midway at each size" is therefore owed. It carries no mark.

### The stall of 8.4 minutes

9. **What is known.** One of three runs of the standard dry run from day 20, through the page, took 506,835 ms; the other two took 306 and 323 ms, ten repeats of the case 301 to 352 ms, and no other figure of any section stalled. The call answered, with a dry run's answer. The clock was the harness's (ruling 7), so the time lies somewhere among the harness, the socket, the page, the write of the game file to IndexedDB and the worker.
10. **It is not the game's own work.** Every run of the case plays the same calls on the same seed, and the module's answers are held byte for byte to the native program's (`web/check.mjs`): the same work cannot take 0.3 s twice and 500 s once by anything the rules do. What is left is the browser around the module (the growth of its memory or its compiling under a machine short of memory, the write of the game file, a worker left unscheduled) or the harness's own trip, on a machine whose load was thirty times its cores.
11. **It is worth one look and not a hunt.** A page that hangs for minutes after a click would matter to a player, and one sighting under such a load is not evidence that one will. The look, class 2 (the harness is a script, the report is under `docs/validation/`; no rule, no crate): done together with ruling 8's Midway dry run, on the named machine when it is quiet (a load average under its 11 cores), which the designer's times for stage 4's condition 10 also wait for.
    - The harness reads three clocks for a dry run through the page: its own, the page's round the door's call, and, through `speed.html`'s worker, the module's alone for the same case. While a call is out more than 10 seconds it prints every 10 seconds the load, and the processor time and resident memory of each of the browser's processes, so that a stall is seen as work (processor time rising) or as waiting (not rising).
    - The case, day 20 at the standard size, is run 100 times, and the whole harness once.
    - **Closed if** no run of the 100 takes more than 10 seconds: the stall is then put down to the machine, in the report, and not looked at again unless it is seen on a machine that is not loaded.
    - **Brought to the architect if** one does: with the three clocks and the processes' readings, which say whether it is the module's instance, the page's keeping or the harness. Nothing is mended before that reading.
12. **It does not hold the stage open.** The marks are of the middle of the spread, as ruling 39 wrote them, and the stall is reported beside them, not dropped.

### Owed after this pull request

- The designer: the marks accepted or set again (question 4), and statement 16 by hand.
- One class 2 job: the look of ruling 11 and the Midway dry run of ruling 8, added to the report.

