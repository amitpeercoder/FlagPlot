# 0251, as built: The scale of the 39 days

## Built (Nov 30, 2026)

Rules 10 to 14 of the record, and the tests its hand calculation holds. No rule of the simulation moved: `scale_decision` is not state and is not hashed (`hash_world` skips `objectives`), so the hash version, `hash::name_every_field`, every golden file and every run baseline stand, and so does the batch version, 6. The figures are the record's and are not repeated here: the architect's hand calculation is the doc comment of `tests/scenario_141_the_scale_of_the_39_days.rs`.

### The four files (rule 10)

`data/scenarios/the-scale/`, each an overlay (decision 0234) that states `built_on`, `name` and the whole `[objectives]` table and nothing else:

- `07_full_slice.toml`, built on `../07_full_slice.toml`;
- `07_full_slice_submarines.toml`, `07b_slice_submarines.toml` and `07c_slice_submarines.toml`, built on the files of the same names in `../table-rear-bases/`.

Each name is the name of the file below, resolved, then `, on the scale of decision 0251`. The table is the record's: levels 20, 40 and 60; `horizon_days` 184; `scale_decision` 251; no `history` and no `for_play`; the Allied side's eight objectives and the Japanese side's seven, in the order of the hand calculation (`ships_out_of_action` where the file below had `ships_crippled`). Each side's mission is copied word for word from the file below (the four files below state the same two). Quantities are whole numbers or decimal strings. Each file's header comment says what it is, what it is built on, that it plays the same game, and that its figures are decision 0251's and pinned by scenario 141. The file stage 5's games are recorded on, written out in full beside its overlay (rule 10), is not made: it waits for stage 5's record.

### The key (rule 11)

- `crates/sim-data/src/scenario/objectives.rs`: `scale_decision`, an optional whole number of at least 1, refused as `horizon_days` is when it is not one, and refused together with `for_play = true` with an error that names both keys. Loader tests beside the `for_play` ones in `crates/sim-data/src/scenario/tests/objectives.rs`.
- `crates/sim-core/src/objectives.rs`: `Objectives::scale_decision: Option<u32>`, beside `for_play`. Not state. Three tests of that file and two of `tests/scenario_104_men_put_ashore.rs` gain `scale_decision: None` in their `Objectives` literals and nothing more.
- `crates/sim-cli/src/main.rs` (`print_result`): with the key, the heading is `Result (the scale of decision NNNN):`, the number in four digits; for a scenario for play and for one without the key the headings are as they were. `batch_record.rs` and `batch.rs`: the header's `scale_decision` is written only when the scenario states it (`skip_serializing_if`), after `for_play`; the version stays 6. `validate/input.rs` reads the key and does not use it: `validate` refuses nothing for it.

### The tests (rules 12 and 14)

- `tests/scenario_141_the_scale_of_the_39_days.rs`: statements 1 to 4, below the doc comment, whose "Not built yet" paragraph now says "Built". Statement 3 makes the twenty lines from the loaded objectives and holds the constant `27f65d8c0812be7b`; the test `s3_print_the_lines_of_one_file` prints them with `--nocapture`.
- `crates/sim-cli/tests/scale_decision.rs`, declared in `integration.rs`: statement 5, made as `for_play.rs` is, on a copy of scenario 5 in a folder of its own under `data/scenarios`, removed on drop.
- `tests/scenario_119_hunger_takes_time.rs`, `property_no_game_on_file_moves`: `the-scale/` joins the folders whose files may name the hunger figures, on the architect's word, with the comment that they are games of `table-rear-bases/` and of scenario 7 under another scale. Nothing else of that test moved.
- The same file, `property_the_tables_copies_are_true_copies`: see the ruling below.

### Rulings on the pull request (the architect, Nov 30, 2026)

1. **A second existing test saw the new folder, and its filter gains `the-scale/`.** `property_the_tables_copies_are_true_copies` looks for the one file of each `table-hunger/` file's name outside `table-hunger/`, the top folder and `step2-frozen/`, and `the-scale/07_full_slice.toml` was a second `07_full_slice.toml` beside `staff/07_full_slice.toml`. The record's rule 12 said one existing test is edited; rule 14 foresaw that another might see the folder and left it to the architect. The file keeps the name the record gives it (rule 10: stage 5's record names it), and the test's filter leaves out `the-scale/` as it leaves out `step2-frozen/`: a file of `the-scale/` is a game under another scale and the source of no copy of the table's. The property's words stand, with the folder named in them; every copy is still held, whole, to its one source, and no expected value moved.
2. **No test of `validate` on a batch that carries the key.** `validate` names only the keys it needs and refuses no unknown key in a batch's header, so a batch with `scale_decision` was read before the field was added and is read now; the field in `validate/input.rs` is there to say so and is not used. Statement 5 holds what the key does (the words over a result, the header, the refusal with `for_play`), and `validate` does nothing with it to hold.

### A third test saw the folder (Nov 30, 2026)

Scenario 123's `property_no_game_on_file_moves` reads each file's own `ground` line, which the four overlays do not state; the file stage 5's games are played on, written out in full (decision 0257), does. Its filter gains `the-scale/` as scenario 119's has it, on the architect's ruling on pull request 868 (`0257-the-proof-of-stage-5.md`, ruling 1).

### What did not move

No existing scenario file, nothing under `data/scenarios/step2-frozen/`, no figure of `data/reference`, no golden file, run baseline, export, saved game, recorded game or kept game. The loops over `data/scenarios/*.toml`, CI's export and `pack_from_source.rs` do not enter the new folder, and the table does not take the files yet (the designer's answer 4: after stage 5's games), so `scripts/README.md` and the web pack's list are as they were.

### Documents

`docs/rules/06-objectives-and-results.md` (the scenario file's keys, "Each scenario's scale", the known limit), `docs/glossary.md`, `docs/commands.md`, `docs/step3-spec.md` (the row "The objectives scale set from the record"), `docs/open-work.md` (Now, item 4) and `CLAUDE.md` (Status).
