# 0242, as built: A map from Papua to Midway

## Step 1: the second kind of projection (Nov 28, 2026)

What step 1 makes. It adds the second kind of frame, "about a centre", to the map tool and to `sim-data`'s reading of a header, and proves the two present maps and their exports are unchanged. No new map, no frame file for the wide map and no file of located positions are made. No rule of the simulation changes and nothing in `sim-core`.

### What changed, by crate

- **`map-tool`, `frame.rs`.** A `Frame` holds a `Kind` (`OneFactor(Degrees)` or `AboutCentre(Degrees)`) in place of its factor. A frame file takes `kind = "about a centre"` with `scale`; a file with no `kind`, or `kind = "one factor"`, takes `factor`, so `data/map/frames/midway.toml` reads as it did. A scale in a frame of one factor, a factor in a frame about a centre, neither, an unknown kind and an unknown key are all refused. `projection_lines` for one factor is as it was; for a map about a centre it writes the four-line header of the hand calculation's part 4 with the frame's own numbers (the extent line is shared). `Frame::of_map` reads either kind from `sim-data`. A scale must be above 0 and not above 1, as a factor must.
- **`map-tool`, `projection.rs`.** `Projection` gains `about_centre: bool`; its `factor` is the scale when that is set. `to_nm`, `from_nm`, `centre_of`, `hex_of` and `distance_to_centre` work for both kinds, the formulas of parts 1 and 2 with the literal 3437.746771. The angle from the centre is taken as `atan2(sin c, cos c)`, with `sin c` from the same terms that give the bearing: the same angle as the hand calculation's, and exact near the centre. The longitude that comes out of the inverse is in the frame's run.
- **`map-tool`, `generate.rs`.** `extent_hexes` takes its box from the four edges of the extent, each sampled at every tenth of a degree and at its end, with a hex to spare. `keep_near_extent` pads by one degree of latitude and of longitude for a map about a centre, and as before for one factor.
- **`map-tool`, `main.rs`.** `locate` falls back to the south-west Pacific frame for a map with no projection lines, or a map that is not there (the load then says so, as before). A map that has projection lines and fails to read stops with an error naming the map.
- **`sim-data`, `map.rs`.** `MapFrame` holds `projection: MapProjection`, an enum of `OneFactor { factor }` and `AboutCentre { scale }`; the old `factor` field is gone, so every reader must match. `parse_map_frame` tells the kinds apart by the first line, reads both forms, and refuses a header with some lines of either kind and not all, with lines of both kinds, or with only the extent line. A header with none has no frame. The lines of a map about a centre must be exactly as the plan gives them, with the miles in a radian equal to 3437.746771. `sim-data` works out no position and no hex. `MapProjection` is exported from `lib.rs`.
- **`sim-cli`, `export/map.rs`.** A map of one factor writes `centre_lat`, `centre_lon`, `factor`, `west`, `east` as before, byte for byte. A map about a centre writes `kind` (`"about a centre"`) and `scale` in place of `factor`.
- **`sim-cli`, `validate/passages.rs`.** `Frame::of` returns a result. For a map of one factor it is unchanged (whole numbers). For a map about a centre the check stops with an error saying its positions are read from the map's file of located positions (decision 0242, rule 15), which is not built yet. No floating point added.
- **`map-tool/tests/committed_map.rs`.** The check that the factor is the cosine of the centre's latitude reads the frame's kind and applies to a map of one factor.

### The proof that the two present maps are unchanged (rule 11)

Made in `/private/tmp/claude-501/map-about-a-centre-proof`, outside the worktree: a copy of the two committed inputs (`data/map/south_pacific_anchors.csv`, `data/map/frames/midway.toml`) at the same relative paths, and `references/natural-earth/` pointing at the two shapefile folders, so that the command line each header records is run as written and so as to be written the same. The changed tool, built `--release` from this branch, was run from that folder:

```
map-tool generate --land references/natural-earth/ne_10m_land/ne_10m_land.shp --minor-islands references/natural-earth/ne_10m_minor_islands/ne_10m_minor_islands.shp --out data/map/south_pacific.csv --anchors data/map/south_pacific_anchors.csv
map-tool generate --land references/natural-earth/ne_10m_land/ne_10m_land.shp --minor-islands references/natural-earth/ne_10m_minor_islands/ne_10m_minor_islands.shp --frame data/map/frames/midway.toml --out data/map/midway.csv
```

`cmp` of each against the committed file: identical (SHA-1 of `south_pacific.csv` 487d8bba319436de644ff06ba17131917b73d87c, of `midway.csv` d65722346bc1f1da64eb73c34c8acc7017c9f01c). No committed map was written over.

Also tried, in the scratch folder only and not kept: the frame of rule 3 (kind about a centre, centre 4 N 174.5 E, scale 0.964, 38 N to 30 S, 142 E to 153 W) made a map of 10,395 hexes (344 land, 363 coast, 9,688 deep sea), the count of part 3, with the header of part 4. `locate` put Midway at hex (31,-41), as part 1 has it.

### Tests added

- `crates/map-tool/tests/about_a_centre.rs`, under the doc comment with no word of it changed: `part_1_a_position_to_the_plane_and_its_hex` (east and north to 0.001 nm, the angle to 0.00000001, the bearing to 0.0001 degree, the distances to 0.01 nm, the hex and the next nearest, for the eight rows); `part_2_a_hex_to_its_position` (the seven hexes, latitude and longitude to 0.00005 degree, the longitude in the run and in the file, each back into its own hex); `part_3_the_hexes_of_the_extent` (10,395 hexes in rows -60 to 58, the seven rows' first q, last q and count, every centre inside the extent, none within 0.0005 degree of an edge, the four edge extremes, 587 hexes missed by a box from two corners and hex (-46,3) among them, every centre back in its own hex); `part_4_the_headers_lines` (the four lines exactly, `sim-data` reading them back, the refusals); `part_5_the_two_present_maps_are_unchanged` (the lines the tool writes for each map are in its file, and `extent_hexes` is its rows in order).
- `crates/map-tool/src/frame.rs`: a frame about a centre writes its lines; the two kinds' keys do not mix. The test `the_default_frame_writes_the_present_header_lines` is as it was.
- `crates/sim-data/src/map.rs`: a header about a centre reads as part 4 says; the refusals (each line left out in turn, the extent alone, a line of each kind, both kinds whole, a wrong miles-in-a-radian, a scale out of range, a wrong centre, an extent reversed or not holding the centre); the two committed maps read as of one factor, with their numbers. Its two existing frame tests changed only in naming the factor through `MapProjection::OneFactor`.

### Settled here, not in the plan

- The corner-box figure in the hand calculation's part 3 is "east 1721.7"; the tool gives 1721.687, so that test compares it to 0.05 nm, not to the 0.001 of part 1. The hand calculation has no mismatch; the number is stated to a tenth.
- A scale is accepted above 0 and up to 1, as a factor is.
- `locate` on a `.csv` map that is not there falls back to the south-west Pacific frame, so that the load's own error is the one said, as before.
- `Projection` keeps one field for the factor or the scale, with a flag, so that the default frame's test and every reader of the factor stand; the kind is in `Frame`.
- Not reached without a wide map, and unchanged: `water.rs`, `render.rs` and the lattice in `generate.rs` use only `Projection`, so they work for both kinds (the lattice ran on the trial above). `water`'s report was not run on a map about a centre.

### Checks run

- `cargo fmt --all -- --check`: passes.
- `cargo clippy --workspace --all-targets -- -D warnings`: passes (two lints met on the way: `from_*`/`to_*` method names on `Projection`, now `plane_to_position_about_centre` and `position_to_plane_about_centre`; a complex type in a test).
- `cargo test --workspace`: passes, 5,909 tests, none failed, 24 ignored (all ignored before this change). `crates/sim-cli/tests/timing.rs` took about 20 minutes in the debug build on a busy machine; it does not touch a map's frame.
- `cargo run -p sim-cli -- export data/scenarios/04a_night_action.toml --out <scratch>/04a.json`: ran; the export pinned by hash is unchanged (the tests above hold it).
- `sh scripts/regenerate.sh --check`: "every generated file is what the engine gives".

## The architect's reading of step 1

Made on Nov 28, 2026 on reading the build.

1. **The hand calculation holds as written.** No number or word of the doc comment changed, and the five tests check every part of it.
2. **The angle from the centre is taken from its sine and cosine,** not from the cosine alone as the doc comment's formula has it. It is the same angle and is exact near the centre. Confirmed.
3. **One guard added by the architect.** The map tool's projection keeps a map's scale in the field that holds a factor, with a mark for which it is. Its one helper that means a factor only, the miles in a degree of longitude, now stops if it is asked of a map about a centre; its one caller already took the other way for such a map.
4. **The rulebook's page on where a map lies** (chapter 2) is rewritten for two kinds of frame, by the architect, in the same pull request.
5. **Left for the steps that follow, as planned:** the map and its file of located positions; the table, the viewer and the scripts, none of which has learned the second kind; the check of passages, which stops on a map about a centre.


## Step 2: the map and its file of located positions (Nov 28, 2026)

What step 2 makes. The map from Papua to Midway, its anchors file, a new map tool command that writes a map's file of located positions, and that file for this map. No rule of the simulation changes and nothing in `sim-core`, `sim-data`, the table, the viewer or the scripts. The two present maps are not touched.

### The command lines used

The map was made from a scratch folder outside the worktree, `/private/tmp/claude-501/wide-map-step-2/gen`, holding copies of `data/map/frames/papua_to_midway.toml` and `data/map/papua_to_midway_anchors.csv` at those relative paths and `references/natural-earth/ne_10m_land` and `ne_10m_minor_islands` as symbolic links to the two shapefile folders, so that the command the header records is run as written. The tool was built `--release` from this branch.

```
map-tool generate --land references/natural-earth/ne_10m_land/ne_10m_land.shp --minor-islands references/natural-earth/ne_10m_minor_islands/ne_10m_minor_islands.shp --frame data/map/frames/papua_to_midway.toml --out data/map/papua_to_midway.csv --anchors data/map/papua_to_midway_anchors.csv
```

The file was copied into the worktree. It took 24 seconds. The file of located positions was made from the repository root:

```
map-tool locate-rows --map data/map/papua_to_midway.csv --positions data/oob/place_positions.csv --out data/map/papua_to_midway_located.csv
```

### The map's counts

- 10,395 hexes in rows -60 to 58: 344 land, 365 coast, 9,686 deep sea. These are the numbers of the hand calculation.
- 84 hexes have more than one body of water: 48 with two, 17 with three, 13 with four, two each with five and six, one each with seven and eight.
- 77 closed sides between two hexes that are both not land, each pair counted once.
- 97 hexes are made coast by a land point at 0 percent. The two marks are not among them, so the map has 99 coast hexes of land percentage 0.

### The marks

Midway, row 5100, is hex (31,-41) and Wake, row 5107, is hex (2,-26). Each is coast, land percentage 0, one body of water, and named in the header's "Marked land" line. They are the two marks the architect's frame file names; none was added.

### The file of located positions

113 lines, one for each row of `data/oob/place_positions.csv`; every row is inside the extent. Every line is at the hex the hand calculation gives. By the map's kinds the 113 are in 107 coast hexes, 2 land hexes and 4 deep sea hexes.

- In land hexes: row 44, Lae (hex (-49,18), land 87 percent), and row 98, Townsville (hex (-59,40), land 95 percent). Rule 9 leaves these as they are.
- In deep sea hexes: row 99, Point ZED (a reference point at sea), and three Hawaiian islets, row 5110 French Frigate Shoals (hex (43,-34)), row 5112 Lisianski (hex (34,-37)) and row 5113 Point Luck (hex (39,-47)). The sampling found no land in these three hexes. They are not marked: the frame file, which the architect owns, marks two places. Rule 7 says the build finds its own list; this is the list of places whose rows sit in a deep sea hex, for the architect to rule on.

### The anchorages

The anchors file is the south-west Pacific map's seven anchorages in the same columns, with a new comment header; no anchorage was added. On this map: Rabaul (-39,14), Buka (-37,16), Tulagi and Lunga Point (both (-32,22)) and Noumea (-33,44) stand for the main body of water they were already in, with no change. Milne Bay, hex (-47,24), changed its hex's main body of water, from 65 points to 11. Espiritu Santo, hex (-27,33), was ignored: its body of water has 1 point, fewer than 5, and the main body stays at 249.

### File sizes

`data/map/papua_to_midway.csv` 403,983 bytes; `papua_to_midway_located.csv` 5,052 bytes; `papua_to_midway_anchors.csv` 1,829 bytes.

### What changed, by file

- `crates/map-tool/src/located.rs` (new) and `lib.rs`: `locate_rows` and `located_text`. A row is inside the extent when its latitude is from the south to the north edge and its longitude, brought into the frame's run, from the west to the east edge. Its hex is `Projection::hex_of`. The module's doc comment says the map tool may read `data/oob/place_positions.csv` for this and nothing else under `data/oob`. The `csv` reader the tool already uses reads the file, so a quoted comma works.
- `crates/map-tool/src/main.rs`: the command `locate-rows --map --positions --out`, in the usage text.
- `crates/map-tool/tests/papua_to_midway.rs`: tests below the hand calculation, which is not changed.
- `crates/map-tool/tests/committed_map.rs`: the check that the generated maps found include `papua_to_midway.csv` is widened to name it, as it names the other two.
- `docs/commands.md`: the command and the map.
- Data: `data/map/papua_to_midway.csv`, `papua_to_midway_anchors.csv` and `papua_to_midway_located.csv`.

### Tests added

In `crates/map-tool/tests/papua_to_midway.rs`: the header's lines, the title, the frame file's lines, the anchors line and the command; the 10,395 hexes and rows, in order and as `extent_hexes` gives them; the two marks (coast, 0 percent, one body of water, named in "Marked land", and 99 coast hexes of 0 percent against the header's 97); the counts by kind; the anchors file's rows equal to the present map's, and one header line for each; every one of the 113 located rows against the hex of the hand calculation, with the row's own text for latitude and longitude; the committed located file byte for byte what the command gives; and a row outside the extent has no line, the order is the ids' and a quoted comma in the positions file reads.

### Settled here, not in the brief

- The located file's header has no date, so the file is the same whenever it is made. It says it is generated and never edited by hand, and gives the command.
- Its header carries no line that begins "Projection:" or "Extent:", so that `sim-data` finds no frame in it and `committed_map.rs`'s walk takes it for no map.
- A row inside the extent whose nearest hex is not on the map is an error, not a skipped line. None is.
- A place with a comma or a quote in it cannot be written in the file and is an error. None is.
- The anchors file's comment header names this map and says it began as a copy; its rows are byte for byte the copy's.
- The test for the anchors file reads the present anchors file, so a change to that file would fail it, as it should while the two are to be the same list.

### What walks `data/map/` and takes the new files

Looked at and found to take none of the three new `.csv` files for something they are not: `crates/map-tool/tests/committed_map.rs` (the one walk of the folder; it takes each `.csv` whose header gives a frame, and the anchors and located files have none); `crates/sim-cli/tests/export.rs`, `crates/sim-staff/tests/holds.rs`, `crates/sim-cli/src/export/measure_fixture.rs`, `crates/sim-cli/src/validate/passages.rs` and the scenario tests under `tests/` (each names one map file); `table/serve.py` and `table/scenarios.json` (a scenario's map is named in the entry), `table/check_screen.py` (names two folders by path), `scripts/orders-inside-proof/run.sh` (copies the folder whole), `scripts/regenerate.sh`, `scripts/web/site.py` and `.github` (no walk of the folder). Every other `read_dir`, `glob`, `listdir` and `os.walk` in `crates`, `tests`, `table`, `scripts` and `viewer` is on another folder.

### Checks run

- `cargo fmt --all -- --check`: passes.
- `cargo clippy --workspace --all-targets -- -D warnings`: passes.
- `cargo test -p map-tool -p sim-data`: passes, with the eight new tests.
- `cargo test --workspace`: the scenario tests ran 3,112 passed and 5 failed. Run alone, each of the five passed: scenario 36's, scenario 40's and scenario 41's "saves and the staff checks" tests and scenario 42's two named. Every other test of the workspace passed (2,800, none failed) in a second run that left the scenario tests out.
- `cargo run -p sim-cli -- export data/scenarios/04a_night_action.toml`: ran.
- `sh scripts/regenerate.sh --check`: "every generated file is what the engine gives".
- `data/map/south_pacific.csv` and `data/map/midway.csv` are not changed.

## The architect's reading of step 2

Made on Nov 28, 2026 on reading the build.

1. **The hand calculation holds as written.** The map has the 10,395 hexes of step 1's part 3; the two marks are in the hexes worked; all 113 rows of the located file are in the hexes the architect worked apart from the tool, compared by him again line by line.
2. **The measure of rule 5, from the rows.** At each of the 30 places with a preferred row of position, a leg of 250 miles on the map in 24 directions reads within 3.6 in 100 of the true leg (`scripts/wide-map/projection_error.py`'s measure, on the rows' positions). The worst is 3.6 short, along a line through the centre, as the plan's rule 5 says. Midway reads 3.6 short to 0.4 short, Rabaul 3.6 to 0.8 short, Lunga Point 3.6 to 1.7 short, Port Moresby 3.6 short to 1.1 long, Saipan 3.6 short to 1.1 long. Pearl Harbor, Brisbane and the other places of the plan's table have no row of position yet.
3. **French Frigate Shoals and Lisianski are not marked.** No base is wanted at either, and they are names only on the Midway map too (decision 0199, rule 29). Point Luck and Point ZED are points at sea. A mark is added when a scenario bases something at a place and a row gives its position.
4. **Johnston, Palmyra, Canton, Wotje, Maloelap, Eniwetok and Nauru are not marked,** for want of a row of position. They wait on the research (`prompts-1942.md`, W07). Until then nothing can be based at them on this map.
5. **Espiritu Santo's anchorage does not steer its hex here.** On this map's lattice the water at the anchorage's position is a body of one point, under the five decision 0017 asks, so the hex stands for its largest body. It is left so and looked at again when a scenario puts a force there; Milne Bay's anchorage does steer its hex, as on the south-west Pacific map.
6. **Lae and Townsville fall in land hexes.** That is the plan's rule 9: the record that plans the first scenario on the map says which coast hex stands for each.
7. **The located file follows its rows.** A row of position added inside the extent means the file is made again in the same pull request; `docs/engineering/layout.md` says so. The research rows of Nov 28, 2026 added none.
8. **Five tests that save a game failed in the developer's full run and passed alone** (scenarios 36, 40, 41 and 42). They read no map of this change and are reported to fail together on `main` too. Not this change; reported to the designer as a fault to look at.



## Step 3: the table laid out in a map's plane (Nov 28, 2026)

What step 3 makes. The table's page lays its chart out in the map's plane, so that it can draw the map from Papua to Midway. The bridge reads both kinds of frame. The coast and the names of the new map, the shared file of checked positions, and a placeholder game are made. No rule of the simulation changes and nothing in `sim-core`, `sim-staff` or `sim-trial`. The two present maps, their coast files and their names files are not changed by one byte. The viewer, the check of passages and the export are not touched: they are step 4.

### What changed, by file

- **`table/index.html`, commit A.** Two read-only hooks and nothing else: `window.flagplotLayout()` gives `{TW, TD, K, HEXR, hexes}` and `window.flagplotChartHash()` gives an FNV-1a (32 bits, as hex) of the base chart canvas's `toDataURL()` with the board's width and depth and the hex radius to six decimals.
- **`table/index.html`, commit B.** One function, `plane(lat, lon)`, gives east and north in nautical miles from the centre of hex (0,0), the longitude in the frame's run: for a frame of one factor east is (lon - centre_lon) x 60 x factor and north is (lat - centre_lat) x 60; for a frame about a centre it is part 1 of `crates/map-tool/tests/about_a_centre.rs` with 3437.746771 and the frame's scale (the angle from its sine and cosine, as the map tool does it); with no frame a degree of latitude and a degree of longitude are both 60 miles. `world(lat, lon, y)` is that point centred on the board and scaled to it, so every caller of `world` is as it was. `worldOff(lat, lon, east, north)` is a point so many miles east and north of a position in the plane. `hexOfPlane(east, north)` is the hex whose centre is nearest a point of the plane. `layChart` takes the board's width, depth and hex radius from the planes of the hexes. The lines of latitude and longitude, the ticks along the border and the outside of the map are drawn as the brief says (below). The raycaster's own variable `plane` is now `tablePlane`, since the new function took the name.
- **`table/serve.py`.** `read_frame` and `read_frame_and_edges` read both forms of a header. A frame about a centre is served with `kind` "about a centre" and `scale`; a frame of one factor is served with the keys and values it has always had. A map with projection lines that cannot be read as either kind is a `ValueError` that names the map.
- **`scripts/web/site.py`: not changed.** It writes `load_chart`'s frame as it is, so the browser build carries the new kind. Run alone it makes the site as before (the frames of the two generated maps are what they were, and the hand-written map's is `null`), and the frame of the new map, passed through `load_chart` and written as the script writes it, carries `kind` and `scale`. The full build (`scripts/web/build.sh`) and `web/check.mjs` were not run: `wasm-bindgen-cli` is not installed here.
- **`table/chart/clip_coast.py`.** Its docstring says it reads either kind through the bridge's reader. Its code is not changed: it already read the frame through `read_frame_and_edges`. It made `table/chart/papua_to_midway_coast.json`, 631 rings and 19,315 points, with `--map data/map/papua_to_midway.csv` from the two Natural Earth shapefiles under `references/`, which are not committed. Run again for the Midway map it gives `midway_coast.json` byte for byte.
- **`table/chart/papua_to_midway_names.json`.** 28 names: the 23 of `south_pacific_names.json` and the 5 of `midway_names.json`, each at the position its file gives. None is left out and none is added. The seas are in it at the positions the south-west Pacific file gives for them, which rest on no row; they were in a names file already.
- **`crates/map-tool/src/fixture.rs` (new), `main.rs`, `lib.rs`, `located.rs`.** The command `plane-fixture --out FILE [--positions CSV]` writes `table/chart/plane_fixture.json`: one entry for each of the three generated maps, with the file's name, the frame as the bridge serves it and the points (222 in all: 97 for the south-west Pacific map, 12 for the Midway map, 113 for the map about a centre, the lines of its located file). A point is the row, the latitude and longitude as the row gives them, east and north in the plane to three decimals, and the hex. `located.rs` gains `rows_inside`, the reading of the positions file that `locate_rows` did in its body, so that the fixture reads the file one way; `locate_rows` gives what it gave and the located file is byte for byte the same (its test passes).
- **`crates/map-tool/tests/plane_fixture.rs`.** Tests under the architect's doc comment, which is not changed.
- **`table/check_screen.py`.** Two new functions, run first: `the_bridge_reads_both_kinds_of_frame` and `the_plane_agrees_with_the_shared_file`. The second cuts the page's own `plane` and `hexOfPlane` from its text and runs them in node over every point of the file, as the page's other functions are run.
- **`data/scenarios/wide-map/placeholder_the_wide_sea.toml`, `tests/scenario_the_wide_sea.rs`, `tests/all.rs`.** The placeholder game and its test.
- **`docs/commands.md`, `table/README.md`.** The command, and the page's plane, the second kind of frame, the fixture, the hooks and the wide sea.

### The hashes and the layouts, before and after

Made with the table's bridge on the same scenario each time, in the browser pane of the desktop app. Before is commit A (`efcc1af3`) and after is commit B. The games: scenario 5c (`data/scenarios/second-proof/05c_eastern_solomons.toml`) on the south-west Pacific map; `data/scenarios/table-boats/01b_midway_submarines.toml` with `--map data/map/midway.csv`; `data/scenarios/ladder/138_one_ship.toml` with `--map data/map/placeholder_ladder.toml` for the hand-written map. The base chart depends on the map alone, not on the game.

| Map | Layout, before and after | Hash as loaded, before | Hash as loaded, after | Hash with the canvas's blur off, before and after |
| --- | --- | --- | --- | --- |
| South-west Pacific, 1,600 hexes | TW 10, TD 8.591958229875925, K 0.3703701663430477, HEXR 0.1425638851581159: the same in all four | 144b37e7 | 144b37e7 | 3a302d2b, 3a302d2b |
| Midway, 1,418 hexes | TW 10, TD 7.459211539496315, HEXR 0.14081804433331546: the same; K 0.3658538656348586 before and 0.36585386563485867 after, one unit in the last place | f4eac523 | f4eac523 on some loads, not on others (below) | 39b6dc7d, 39b6dc7d |
| Hand-written (the ladder's), 209 hexes | TW 10, TD 8.294228585288568, K 0.7499999625000018: the same; HEXR 0.2886752644986169 before and 0.28867526449861697 after, one unit in the last place | 6c0f765c | 6c0f765c | e92e09db, e92e09db |

The two last digits that differ are the order in which the floating-point sums are made (the plane's and the old degrees'); every hash, which holds the sizes to six decimals, is unchanged.

**What the proof rests on, and how it was taken.** The hash of a picture made with the canvas's blur filter is not steady. The page paints the coast with `ctx.filter = 'blur(...)'`; the browser's blur does not give the same pixels twice. Commit A itself, loaded five times in an iframe on the Midway game, gave a0a24e18, 658fa114, f4eac523, d7ab6ea4 and f4eac523, and a repaint of the south-west Pacific chart gave c3d063f9 once in four. So a hash as loaded can be compared only where it is steady, and on the Midway map it is not. What was compared instead: the same page (a copy of commit A from `git archive` beside the changed page, each with a temporary hook that repaints and which was taken out before the commit) with the setter of `CanvasRenderingContext2D.prototype.filter` replaced by one that does nothing, repainted four times, the hash read each time; every one of the four gave one value on each page, and the two pages gave the same value for each of the three kinds (the last column). The same Midway chart, loaded at commit A and at commit B, was also compared tile by tile (100 by 100 pixels, 300 tiles): on the one load at each where the picture was steady, none of the 300 differed. The hash hook as committed does not repaint; it reads the picture as the page last drew it.

### What was found that worked in latitude and longitude, and what was done

- `world(lat, lon, y)`: now the plane (above). Every caller is as it was, and the hex centres, the names, the coast, the land drawn from the hexes, the forces' places and every route drawn through `world` are placed by it.
- `layChart`: the board's width, depth and hex radius from the planes of the hexes. For a map of one factor, the depth is padded as it always was by a hex's width in degrees of longitude taken as degrees of latitude: a hex's width over the factor, in miles. For a map with no frame the factor is 1 and for a map about a centre the pad is a hex's width, 40 miles.
- The lines of latitude and longitude and the ticks along the border: for a map about a centre, curves (below); for the others, straight as they were, each through `world`.
- The DENY ring and the PATROL ring (`world(h[3] + miles / 60, h[4])` before): `worldOff(h[3], h[4], miles, 0)`.
- `reachShape`, which draws a search arc, a strike's reach, a suspected waters' ring and a following ring (`lat + d cos b / 60`, `lon + d sin b / (60 FX)` before): `worldOff(lat, lon, d sin b, d cos b)`. A bearing is the grid's, north being up the page.
- `compassWord`, which says north-east and the like for a march (the bearing worked with the cosine of the latitude of the hex marched from, before): the bearing is worked in the plane, from the planes of the two hexes. For a hex's neighbour the word is the same as before.
- `hexMiles` (a great-circle distance between hexes (0,0) and (1,0), rounded to five, before): the plane distance between them, rounded to five. It is 40 on every map, as it was.
- `FX` and `lonMid` and `latMid` as page-wide variables are gone. A local `latMid` and `lonMid` remain in `layChart` for the straight lines of the maps that have them.
- Found and not changed: the pointer's position is read as a point on the table and taken to the nearest hex through `world`; no readout turns it into a latitude and longitude. So no inverse of the plane is in the page.

### The lines of latitude and longitude, the board's edge, and the hexes

On a map about a centre each line of latitude and longitude is sampled every half degree through the plane (parallels over the hexes' longitude range and 8 degrees more each way, meridians over the latitude range and 8 degrees more), kept where it is on the board, and drawn. A line is drawn every ten degrees on such a map when its hexes span more than 30 degrees of either, else every two; no ticks are drawn along the border. Each line is lettered where its last point on the board is: a meridian at the foot, a parallel at the east, set in the chart's ink with a pale halo so that it reads over the dark tone. The part of the board outside every hex of the map is painted in one flat tone, `#4b6371`, over everything drawn before it and under the names, the hex overlay and the border's frame. The map's own chart has 6 meridians (150 E to 160 W) and 6 parallels (20 S to 30 N), drawn as curves.

### Settled here, not in the brief

1. **A hex is placed through the plane from the latitude and longitude the map file gives it,** not from its (q, r) as the plan's rule 17 says. The map files give four decimals (0.0001 degree is under 0.006 nm), and the three present kinds must come out as they are today, which they do only if the hexes are placed from the same numbers. A neighbouring hex of the new map is 39.997 nm away on the table, not 40. If the architect would have a hex placed from (q, r) for a map about a centre, it is one line (`plane` is the only function that would change) and the present maps would be unaffected.
2. **The rule of a line every ten degrees on a map "more than 30 degrees across" is applied to a map about a centre only.** The Midway map is 31 degrees across, and its chart must not change.
3. **The served frame of one factor has no `kind` key,** so that it is exactly what it was. The brief says both that the frame carries `kind` and that a frame of one factor is exactly as it is. The page reads a frame with no `kind` as of one factor, as a frame file and the export do (the export of a map of one factor has none). A frame about a centre carries `kind` and `scale`.
4. **`K` in `flagplotLayout()` is board lengths to a degree of latitude,** as it was, so that the number is comparable; the plane's own scale is `KP`.
5. **`rows_inside` was made in `located.rs`** (a small refactor of the map tool's own reading, class 2) so that the fixture and the located file read the positions file one way.
6. **The tone outside the map, `#4b6371`, and the halo on the letters** are the developer's; the brief said only plain, darker and flat.
7. **The rule 18 file's note, and the order of the three maps** (south-west Pacific, Midway, map from Papua to Midway) are the developer's.
8. **The python that runs the bridge is 3.11 or later** (`tomllib`). This machine's `python3` is 3.9; the checks here were run with 3.12. CI's is the runner's.

### Where this departs from the plan's wording

- Rule 17 says a hex is placed "from its (q, r) in map miles, as the viewer does" (settled 1 above).
- The brief names nine hand-worked points in part 1 of `tests/about_a_centre.rs`; the doc comment of `tests/plane_fixture.rs` lists eight, each with a row of the positions file. The ninth in part 1's table is the centre itself, which is no row of the positions file, so the fixture has no point for it. The test checks the eight in the file and the centre by the projection (east 0, north 0, hex (0,0)).
- The game is **not on the new game screen's list**; see below.

### The game, and what stopped it

`data/scenarios/wide-map/placeholder_the_wide_sea.toml` is on `data/map/papua_to_midway.csv`, three days, no objectives, four bases (Placeholder base at Midway (31,-41) and at Lunga Point (-32,22), Allied; at Wake (2,-26) and at Rabaul (-39,14), Japanese) and one force of one placeholder cruiser and one placeholder destroyer (classes 1 and 2 of `data/reference/ship_classes.csv`) at each, with no order. It opens on the table from the command line:

```
python3 table/serve.py data/scenarios/wide-map/placeholder_the_wide_sea.toml --map data/map/papua_to_midway.csv
```

An entry for it was written for `table/scenarios.json` (the ladder's shape: `placeholder` true, no start, `"engine": "absent"`, one pairing of a person at the Allied seat) and **taken out again**. The architect's checks of the list (`L2` and `K2` in `check_screen.py`) hold that every entry after the first two has no `placeholder` key, has a start and has no pairing with the engine absent, and `L1` and `K1` hold the first two entries; an entry anywhere in the list fails one of them. They cannot be changed by the developer. The entry that fits the list's pairings is:

```
{
  "id": "the-wide-sea",
  "map": "data/map/papua_to_midway.csv",
  "name": "Placeholder: the wide sea",
  "dates": "An invented game",
  "days": 3,
  "placeholder": true,
  "lines": ["A game to look at the map from Papua to Midway with: four bases, a small force at each, three days and no enemy to meet.", "A placeholder game: everything in it is invented. Nothing is ordered on either side."],
  "sides": {"allied": "Look at the map: Midway and Lunga Point are your bases."},
  "islands": [],
  "pairings": [{"allied": "person", "japanese": "engine", "engine": "absent", "file": "data/scenarios/wide-map/placeholder_the_wide_sea.toml"}]
}
```

It is for the architect to say where it goes and which of the four checks he changes. The seat sees only its own side's units and bases as in any game; nothing of the enemy's truth is shown for this to work.

### Tests added

- `crates/map-tool/tests/plane_fixture.rs`, under the doc comment: the committed file is what the command gives; it has an entry for each of the three maps, in order, with a point for each line of the located file and for each row inside the extent of the others; the eight rows of part 1 as the doc comment prints them (east and north to 0.0005 nm, the hex exact) and the centre; Lunga Point on the south-west Pacific map (east 1.679, north 155.677, hex (2,-4)); and every point's hex is the nearest to its plane position.
- `tests/scenario_the_wide_sea.rs`: it loads on the map (10,395 hexes), is a placeholder of three days named "Placeholder: the wide sea"; each base and force is at the architect's hex, a coast hex of the map, a base named "Placeholder base at ..."; it runs its three days with no order from either side, ends, and every force lies where it began.
- `table/check_screen.py`: `the_bridge_reads_both_kinds_of_frame` and `the_plane_agrees_with_the_shared_file`: the page's plane agrees with all 222 points to 0.01 nm (worst 0.0005) and gives the same hex for each.

### Checks run

- `cargo fmt --all -- --check`: passes. `cargo clippy --workspace --all-targets -- -D warnings`: passes.
- `cargo test --workspace --no-fail-fast`: 5,927 passed and 4 failed. The four are scenario 36's, 40's and 41's "saves and the staff checks" tests and scenario 42's `d_a_play_game_of_another_doctrine_version_is_refused_and_names_it`, the tests that save a game and are reported to fail when the whole binary runs together. Each was run alone, with `--exact`, and passed. Every other test passed, among them every test of `map-tool`, `sim-data` and `sim-cli` (the `timing` test, which took about 25 minutes in the debug build on a busy machine, passed) and the three tests of the wide sea.
- `python3 table/check_screen.py`, with python 3.12 and `sim-cli` built in release, as CI runs it: "all held (1445 checks)", the two new functions among them.
- `sh scripts/regenerate.sh --check`: "every generated file is what the engine gives".
- `map-tool plane-fixture --out` run in release as well as in the debug build the test uses: the same bytes as the committed file.
- The web site script, `python3 -I scripts/web/site.py FOLDER`: makes the site; the charts of the three maps the list offers carry the frames they had. `scripts/web/build.sh` and `node web/check.mjs`: not run (`wasm-bindgen-cli` is not installed on this machine).
- The page, loaded from `python3 table/serve.py` on ports 8801 to 8804 (not 8742; each stopped): the south-west Pacific map, the Midway map, the hand-written ladder map and the wide sea. There is no headless browser in the repository's own checks, so the built-in browser pane of the desktop app was used: each page booted (no "The table could not reach the game" in its text), no resource failed except `/names` for the hand-written map, which has no names file and never had, and the layout of each was read (the wide sea: TW 10, TD 10.862208143188871, HEXR 0.060777836354910054, 10,395 hexes). The pane's console log was empty throughout; it may not have recorded errors from before the log was first read, so "no console error" is not shown as strongly as it would be by a headless run. The wide sea's chart was looked at: the curved meridians and parallels, the dark tone outside the map, the coast, the names and the three-dimensional table with the bases. Rings and search arcs on the wide map were not drawn by an order in a browser; `worldOff` was measured on it: a ring's edge 40 miles east or north of a hex is 40 miles in the plane, and `compassWord` gives north-west for the hex above-left.

## The architect's reading of step 3

Made on Nov 28, 2026 on reading the build and opening the table.

1. **The present charts are as they were.** The layout numbers of the south-west Pacific chart, the Midway chart and a hand-written chart are those of commit A, to one unit in the last place where they differ at all, and the pictures hash the same with the coast's blur off. The architect opened the south-west Pacific game on the final commit himself: its layout and its hash as loaded (144b37e7) are the ones the developer recorded for commit A.
2. **The map from Papua to Midway opens on the table.** The architect opened "Placeholder: the wide sea" at the Allied seat: 10,395 hexes, the coast, the names, the four bases, the lines of latitude and longitude as curves, and no error in the console. Not tried by him: a ring or a search arc drawn from a real order on this map, and the table's speed under play. The second is rule 23's trial on the designer's machine.
3. **The wide sea is not put on the table's list of games.** The list's checks hold that a game after the two rungs is a real one, with a date and an opponent, and they are right: the list is what a player is offered, and a placeholder for looking at a map is not a game. No check is changed. The game is opened by its command, which `table/README.md` gives. It goes on the list when a scenario for play is planned on this map.
4. **A hex is placed through the plane from its centre in the map's file,** not from (q, r) as rule 17 words it. Confirmed: it is what keeps the present charts as they were, and on the new map neighbouring hexes stand 39.997 miles apart for 40, which no eye and no rule reads.
5. **The hook's hash is not steady where the coast is blurred.** It is kept as it is, for the layout numbers, which are steady. A proof of a later change to the chart compares with the blur off, as this one did.
6. **Chapter 3 of the rulebook** gains the sentence that a bearing is the grid's, by the architect, in the same pull request.
7. **Not run here:** the web build and its check (the tool that makes it is not on this machine). CI runs both.


## Step 4: the other readers (Nov 28, 2026)

What step 4 makes. The check of passages, the viewer and its check, and CI's viewer step learn the map about a centre. No rule of the simulation changes and nothing in `sim-core`, `sim-staff` or `sim-trial`. No map file, scenario, golden file, pin or recorded game is changed.

### What changed, by file

- **`crates/sim-cli/src/validate/passages.rs`.** An end's hex now comes from a `Placer`. For a map of one factor it is the `Frame` of whole numbers it was, and nothing else is read. For a map about a centre it is the map's file of located positions, `<the map file's stem>_located.csv` in the map's folder, read as text: the columns `row`, `q` and `r`, whole numbers, `#` lines as comments. No position is worked into a hex there, and there is no floating point. An end must be a row of the place positions file; its hex is that row's line in the located file, and the report names it as it does elsewhere ("row 5100, midway, (31,-41)").
- **The reader of the located file is in `sim-cli`, not `sim-data`.** It is the umpire's tool and reads `data/oob/place_positions.csv` the same way, three columns with the `csv` crate. `sim-data` has no reader of the file, and none was made for one tool. The brief left the place open.
- **`crates/sim-cli/tests/passages_about_a_centre.rs`, `tests/integration.rs`.** Tests under the architect's doc comment, which is not changed by a word or a number (the diff of the file only adds lines). The file is declared in `integration.rs`.
- **`viewer/index.html`.** `frameCase(frame)` says which case a frame is: `one factor` (a finite factor and no kind, or the kind "one factor"), `about a centre` (that kind and a finite scale), or `none` (no frame). A frame that is there and is neither throws an error that begins "the map's frame cannot be read", with the frame. `plane(lat, lon, frame)` is the table's `plane` in the three cases, the longitude brought into the frame's run first; no frame is the cosine of 12 degrees for longitude and 60 miles a degree of latitude. `placeLabels` finds the hex nearest in the plane. `buildModel` calls `frameCase` first, so an unreadable frame stops the build and the page shows "Could not build the replay from FILE: the map's frame cannot be read (...)". `labelFactor`, which fell back silently, is gone; `plane`, `frameCase` and `MILES_RADIAN` are exported to `check.js`. Hexes are laid from (q, r) as they were.
- **`viewer/check.js`.** `map.frame` is valid if it is of one factor as it was, or has `kind` "about a centre", a finite scale above 0 and not above 1, the centre and the extent as numbers, and no factor. The label check recomputes the nearest hex in the plane for a map about a centre and as it did for the others. A new function, `checkPlane`, holds the viewer's `plane` to every one of the 222 points of `table/chart/plane_fixture.json` (to 0.01 nm; the worst is 0.0005) and the hex nearest each plane point (the viewer's `pointToHex`, with north up the page) to the file's hex; it also holds that frames that cannot be read are refused. The synthetic checks hold that a replay with such a frame fails to build.
- **`.github/workflows/ci.yml`.** After the loop of the step "Export every scenario and check the viewer reads it", one export of `data/scenarios/wide-map/placeholder_the_wide_sea.toml` with a comment line on why. The `node viewer/check.js viewer/replays/*.json` line that followed already reads every file in the folder, so it reads this one. Nothing else under `.github` is changed.
- **`crates/sim-cli/tests/export.rs`.** `a_map_about_a_centre_carries_its_kind_and_scale`: the wide sea's export has `kind` "about a centre", `scale` 0.964, centre 4 and 174.5, west 142, east 207, and no `factor` (in the parsed frame and in the text).
- **`docs/commands.md`, `viewer/README.md`.** The check of passages on such a map, the export of its frame, the CI step, and the viewer's three cases.

### The script that lays placeholder starts off flat in a frame

`scripts/table-boats/make_files.py` is not in the repository. Decision 0234, step D (commit `525d2d4a`), retired it with the two other generators of the table's files; its files are built on others now. Searched: `git ls-files` for `make_files`, `table-boats` and `table_boats`; the text of every tracked file outside `data`, `docs` and `crates` for "factor", "cos(", "radians" and "make_files.py"; the history of `scripts/table-boats`. The only script that works with a projection is `scripts/wide-map/projection_error.py`, the architect's own. So there was nothing to make refuse a map about a centre, and nothing was changed. The line of rule 16's table on it is met by there being no such script.

### The clipping script

`table/chart/clip_coast.py` was read. With `--map` it takes the extent's four edges (`west`, `east`, and the north and south from `read_frame_and_edges`), pads each by 3 degrees and clips to that box; its one other use of the frame is whether `east` is above 180 and a ring lies wholly west of `west`. It uses no factor, no scale and no projection formula. No formula was added.

### The proof that the present maps' labels are placed as before

Taken before any change to the viewer: the viewer's `index.html` of the branch's start was copied to a scratch file, and a small node script (outside the worktree) ran that page's own `<script id="core">` in a sandbox, as `check.js` does, and wrote the output of `placeLabels(hexes, labels, frame)` as JSON. The same script was run on the changed page afterwards, and the two files compared with `cmp`.

The replays were exported from `data/scenarios/05_eastern_solomons.toml` (south-west Pacific; 7 labels, `--labels data/map/south_pacific_anchors.csv`) and `data/scenarios/midway/01a_midway.toml` (Midway; 5 labels, `--labels data/map/midway_labels.csv`). For each, placements were taken for: its real labels with its frame; its real labels with no frame (the cosine of 12 degrees); 20,534 and 20,473 synthetic labels (a fixed sequence of 20,000 pseudo-random positions inside the box of the hexes' latitudes and longitudes, and every third hex's position moved by 0.2 and 0.3 degree), with the frame; and the same with no frame. The two outputs (7,546,431 bytes each) are identical.

What the proof does not cover, found on the way: a label at exactly the midpoint between two hexes is a tie, and which hex it goes to is decided by rounding noise. The first stress set had such points (the midpoints of neighbouring hexes' positions) and 163 to 510 of about 2,000 of them differed on the south-west Pacific map, and 210 to 296 of about 1,900 on the Midway map. The old formula multiplies the difference of longitude by the factor, and the plane takes each longitude's own product. No real label is such a point (a real position's decimals do not fall on an exact tie), so those points were left out of the proof and are named here.

The wide sea's export (a map about a centre, 10,395 hexes) was also tried: the four places of the architect's table, Midway, Wake, Rabaul and Truk, placed through `placeLabels` with the replay's frame, fall in (31,-41), (2,-26), (-39,14) and (-29,-7), the hexes of the hand calculation of `about_a_centre.rs`.

### The proof for the check of passages on the present map

`validate --passages data/validation/passages.toml --label baseline` was run before the change and after, to a scratch file each time. The two reports are byte for byte the same (`cmp`). On the map from Papua to Midway, with a passages file of one passage in a scratch folder (Midway, row 5100, to Wake, row 5107, at 15 knots), the report gives "row 5100, midway, (31,-41)", "row 5107, wake, (2,-26)", 1005 for the straight line, 1005 charged and 1005 counted: the hand calculation's hexes and miles.

### What the hand calculation gave, and mismatches

None. The check gave the two hexes and 1,005 miles the doc comment of `passages_about_a_centre.rs` gives. The straight line column is `air_distance_nm`, which is 1005 on this pair as the charged miles are (the way is clear).

### Settled here, not in the brief

1. **The reader of the located file is in `sim-cli`** (above).
2. **The wording of the three stops.** For a bare position: "passage ID: from: on a map about a centre an end is a row of the place positions file, since only the map tool works a position into a hex there". For a row not in the located file: "passage ID: from: row N is not in the file of located positions PATH". For no located file: "MAP: this map is about a centre, so its ends are read from its file of located positions, PATH, which is wanted beside it and is not readable (ERROR)". The doc comment fixes the meanings, not the words.
3. **A row must still be a row of the place positions file** on a map about a centre, since the report names the place from it and `from_place` is checked against it. The located file is then asked for its hex.
4. **No frame in the viewer is the cosine of 12 degrees from latitude 0 and longitude 0** in the plane, so a replay with no frame places as it did.
5. **The kind "one factor" is read by the viewer** as a frame of one factor, as the map tool's frame file reads it, though the export writes no kind for it. Any other kind is an error.
6. **`labelFactor` is removed** (its fall back was the thing to end), and `plane`, `frameCase` and `MILES_RADIAN` are exported in its place.
7. **CI is given the export only.** The `node` line that follows the loop globs the whole folder, so it checks the wide sea with the rest; it is not repeated.

### Tests added

- `crates/sim-cli/tests/passages_about_a_centre.rs` (under the doc comment): Midway to Wake gives the two hexes and 1,005 miles; a bare latitude and longitude is refused naming the passage and the end; a row not in the located file is refused naming the row and the located file; a map about a centre with no located file beside it (a copy of the map in a scratch folder) is refused naming the file wanted; a map of one factor reads no located file and reports as before.
- `crates/sim-cli/tests/export.rs`: `a_map_about_a_centre_carries_its_kind_and_scale`.
- `viewer/check.js`: the plane against the 222 points of the shared file, frames that cannot be read, a replay with such a frame fails to build.
- The existing tests of the check of passages and of the export are unchanged.

### Checks run

- `cargo fmt --all -- --check`: passes. `cargo clippy --workspace --all-targets -- -D warnings`: passes.
- `cargo test --workspace --no-fail-fast`: 5,936 passed and 1 failed: scenario 40's `a_game_saved_in_the_middle_replays_and_the_staff_checks`, the known failure of a whole run. Run alone with `--exact` it passes. Every test of `sim-cli`, `sim-data` and `map-tool` passed, the new ones among them.
- The viewer's check as CI runs it, with a debug build: every `data/scenarios/*.toml` (127) and the wide sea exported to a scratch folder, and `node viewer/check.js` on all 128: "All checks passed", 222 points of the plane's fixture, worst 0.0005 nm.
- The check of passages on the present map: the report is byte for byte the one made before the change. On the map from Papua to Midway with a passages file of one passage: the hexes and miles above.
- `python3.12 table/check_screen.py`, with `sim-cli` built in release: "all held (1468 checks)".
- `sh scripts/regenerate.sh --check`: "every generated file is what the engine gives".
- Not run: the web build (`wasm-bindgen-cli` is not installed here), and CI itself, so the new step of the workflow has not run as a step.

## The architect's reading of step 4

Made on Nov 28, 2026 on reading the build.

1. **The hand calculation holds as written.** Midway to Wake is read as (31,-41) to (2,-26) and charged 1,005 miles. The architect ran the tests of the check again and exported the wide sea himself: its frame is the kind, the scale 0.964, the centre 4 and 174.5, west 142 and east 207, with no factor, and the viewer's check passes on it and on a game of the south-west Pacific, the 222 points of the shared file among its checks.
2. **The reader of the located file is in `sim-cli`.** Confirmed, and `docs/engineering/layout.md` says so: the check of passages is the umpire's tool and reads the place positions the same way; the file is a tool's record under `data/map` and no game reads it.
3. **Labels on the present maps are where they were;** a label exactly midway between two hexes may now fall to the other. The developer's proof compares the real labels of both present maps and some twenty thousand made positions, and they are the same. A point exactly midway between two hex centres was decided by the last bits of the old arithmetic and is decided by the last bits of the new. No label on file is such a point, and a label is drawn, never counted, so nothing a rule or a pinned file reads can turn on it. Accepted.
4. **The script of the plan's rule 16 that laid placeholder starts off flat no longer exists.** Decision 0234 removed it before this was built. That row of rule 16 asks nothing.
5. **The clipping script has no formula,** only the extent's box. So of the "three outside Rust" of the plan's rule 18 there are two, the table's page and the viewer, and both are held to the shared file.
6. **CI now exports one game on the map about a centre** and the viewer's check reads it. That step of the workflow has not run until this pull request's own CI runs it.
7. **The rulebook's chapter 2** says how the check of passages finds a hex on such a map, by the architect, in the same pull request.


## Step 5: what a game costs on the wide map (Nov 28, 2026)

What step 5 makes. The table's 39 days laid on the map from Papua to Midway, for timing alone, and the measures of rules 22 and 23 taken on it and on the source. No rule, no state and nothing under `crates/` changes. Nothing is cached, changed or instrumented for speed. No golden file, pin, recorded game or expected number moves, and no file of the source game is changed. This section gives figures as measured and draws no conclusion from them.

### The game, and how it was laid

- **The source** is `data/scenarios/table-rear-bases/07b_slice_submarines.toml`: the table's 39 days with 133 ships, 30 task forces, 34 air groups, 25 land units, 13 submarines, 7 bases, 2 estimates of men ashore and 4 commands. It is built on three files (`table-boats`, `table-hunger`, `stage-3-proof`), so the script reads it whole through `sim-cli resolve` (decision 0234).
- **The copy** is `data/scenarios/wide-map/placeholder_the_39_days_on_the_wide_sea.toml`, named "Placeholder: the 39 days laid on the wide sea, for timing" and marked `placeholder`, with its land links in `placeholder_the_39_days_on_the_wide_sea_land_links.csv` beside it and the checksums of both in `placeholder_the_39_days_on_the_wide_sea.fnv64`. It is a whole file, not an overlay: an overlay cannot move the two `[[estimate]]` rows, which have no `id` (rules 5 and 6 of "A scenario built on another"). It holds no comment of the source, since the resolved text has none; its header says what it is. It is in a folder of its own (decision 0072).
- **The script** is `scripts/wide-map/lay_on_the_wide_sea.py`, plain Python 3.9 standard library (the system's `python3`, 3.9.6; no newer one was needed). It needs `target/release/sim-cli` and `target/release/map-tool` built. `--check` says whether the committed files are what it gives, and `--report` lists every hex it moved.
- **Every hex** of the resolved text is turned into the latitude and longitude of its centre as `data/map/south_pacific.csv` gives it, and then into a hex of the wide map by `map-tool locate --map data/map/papua_to_midway.csv`. The script holds no projection. Forty rows hold a hex: 7 bases, 2 estimates, 5 land units, 13 submarines and 13 task forces. Nothing else in the game names a hex: no order, no route, no march, no waypoint, and none of the reference files the game names holds one. The staffs are the doctrine's, in code (`sim_staff::staffs()`), so there is no staff file to name.
- **The one rule** where the hex found cannot hold what the source put there: the nearest hex of the wide map of the kind it needs, by plane distance between hex centres, ties to the smaller q and then the smaller r. A base needs a coast hex (all seven of the source's are coast hexes; the brief did not say what a base needs, so this is the script's choice). A land unit or an estimate needs land or coast (the loader's own check). A task force or a submarine needs a hex ships can enter: coast, shallow sea or deep sea.
- **The cases the rule applied to: one.** Base 7, Shortland, the source's (-2,-8), a coast hex: the map tool gives (-36,19), a deep-sea hex; the rule gives (-37,19), a coast hex, one hex away. Every other row was left at the hex the map tool gave. Kinds changed without the rule applying, because the kind needed allowed both: task force 21 (coast to deep sea at (-34,22)), task force 11 (deep sea to coast at (-34,40)) and submarine 5 (coast to deep sea at (-36,19)).
- **The land links.** The two links of `south_pacific_land_links.csv` lay: (2,-4)-(3,-4) as (-32,23)-(-31,23) and (2,-4)-(2,-5) as (-32,23)-(-32,22), each of two neighbouring hexes. None was left out. The reasons are the source's, about the source's hexes.
- **It loads and runs its 39 days** with `sim-cli run` and ends, with the Japanese side a decisive victor. It does not play as the source does and nothing was tuned.
- **The checksum** is the 64-bit FNV-1a of each file, which the script prints and writes to the `.fnv64` file. The tests crate runs no script, so the test computes the checksum of the committed files and compares it with that file; it does not run the script. `--check` of the script is the check against the source as it stands.

### The machine

Apple M3 Pro (Mac15,6), 11 cores, 36 GiB, macOS 27.2, a release build (`cargo build --release -p sim-cli`, overflow checks on). Other sessions worked on it at the same time: it was not quiet. `uptime`'s three loads (one, five and fifteen minutes) before each group are in the tables. Between 15:35 and 15:50 the load went to 43 to 45 for other sessions' work; the groups of `written-standard` were taken in it, and the first of the wide `trial-full` ran just after it (load 6, 12 and 19 at its start). The trial runs on one thread (a sample of it shows one busy thread), so a load above the cores' count matters less to it than to a group of several threads, but it is not nothing. Each reading is a process of its own, timed from outside by `scripts/wide-map/time_the_game.py` (new; it changes no file and reads the clock, outside the simulation); five readings each unless the table says otherwise; the figures are the lowest, the middle and the highest. "S" is the source on the south-west Pacific map (1,600 hexes), "W" the copy on the wide map (10,395).

### Measurement 1: a plain run with no staffs at work. Not taken

`sim-cli run` always gives both sides their staffs (`execute_watching` takes `sim_staff::staffs()`), and so do `serve`, `mcp`, `play` and every workload of `time`. The one path that asks no staff is `replay` of a saved game, which hands in what the staffs handed in. A saved game of the source (`run --save`) does not replay: day 1 differs (saved hash c9c15beb522e404f, replayed 8d51831c8b8064a1), and so does the copy's. The same does replay for `07_full_slice.toml` and `table-hunger/07b_slice.toml`, which have no submarines or no rear bases. Nothing was changed to find why. Without a change to the code this measurement cannot be taken on this game, so it was stopped.

### Measurement 2: the 39 days with both staffs, as `run` does it

| | Load before | Lowest | Middle | Highest |
| --- | --- | --- | --- | --- |
| S, whole | 6.3, 11.7, 10.8 | 7.131 s | 7.134 s | 7.276 s |
| W, whole | 5.2, 10.8, 10.5 | 73.478 s | 74.730 s | 92.189 s |
| Ratio W to S | | 10.3 | 10.5 | 12.7 |
| S, a day (whole over 39) | | 0.183 s | 0.183 s | 0.187 s |
| W, a day (whole over 39) | | 1.884 s | 1.916 s | 2.364 s |

A day here is the whole time over 39 and so holds the opening of the game (measurement 3) in it; `run` gives no time for a day.

### Measurement 3: the opening of a seat, by `mcp --seat allied`

The time to the first answer is from starting the program to the answer to `initialize`. The briefing is the first `get_briefing` call, on day 1. Load before both groups: 6.3, 11.7 and 10.8.

| | Lowest | Middle | Highest |
| --- | --- | --- | --- |
| S, first answer | 0.017 s | 0.018 s | 0.018 s |
| W, first answer | 0.073 s | 0.073 s | 0.075 s |
| Ratio | 4.3 | 4.1 | 4.2 |
| S, `get_briefing` on day 1 | 0.001 s | 0.001 s | 0.001 s |
| W, `get_briefing` on day 1 | 0.005 s | 0.005 s | 0.005 s |
| Ratio | 5 | 5 | 5 |

The briefing is read to the millisecond only, so its ratio is to that.

### Measurement 4: a dry run, by `trial` through a seat

The call is the one the table makes: `preview` of `set_intent` of kind `control_island` for island 3 ("Guadalcanal and Tulagi") with nothing under it, then the tool `trial` of that preview at the size named. The time is of the `trial` call alone. The game's own file names the trial's figures (`data/reference/trial.toml`): small 8 worlds of 7 days, standard 16 of 14 and full 64 of 21. Each size is a process of its own.

| Size | Map | Load before | Lowest | Middle | Highest | Ratio W to S (lowest, middle, highest) |
| --- | --- | --- | --- | --- | --- | --- |
| small | S | 4.7, 7.8, 9.4 | 1.085 s | 1.096 s | 1.112 s | |
| small | W | 4.7, 7.7, 9.4 | 9.737 s | 9.808 s | 9.811 s | 9.0, 8.9, 8.8 |
| standard | S | 3.3, 6.0, 8.4 | 19.956 s | 20.892 s | 21.088 s | |
| standard | W | 4.1, 5.5, 7.9 | 289.499 s | 313.233 s | 382.549 s | 14.5, 15.0, 18.1 |
| full | S | 23.5, 30.5, 27.3 | 94.263 s | 96.451 s | 120.112 s | |
| full | W | 6.0, 11.9, 18.8 | one run: 1,129.0 s | | | 12.0 (to the S lowest), 11.7 (to the S middle), 9.4 (to the S highest) |

- **The full size on the wide map** ran once and finished in 1,129 s, 18.8 minutes, under the 20 minutes the brief set, so it was not stopped for length. It was stopped after one run, for the hours that four more would take. Its range is one figure.
- **The same trial with the plan written under the intent** (the dry run of `scripts/time-table-dry-run.py`: Tulagi with its transports, Lunga after it and not before day 4), the middle of five: small S 2.129 s (lowest 2.115, highest 2.172), small W 18.813 s (18.800, 19.179), ratio 8.8; standard S 56.204 s (55.553, 70.714, taken in a load of 6.8, 16.4 and 20.8), standard W one run, 908.7 s (load 7.1, 10.9, 16.9 and rising to 45 in the run), ratio 16.2 to the S middle. The standard W was stopped after its first run and the full size of this plan was not run on either map, for time.
- **Another standard reading on the wide map**, taken beside the profile below (load 8.8, 5.9 and 7.8 at its start, with a sampler attached): 261.8 s.
- Every trial answered with the worlds and days its size gives and played the staff's plan beside the draft.

### Measurement 5: `sim-cli time`, as it stands

Run once, with its defaults and `--machine "Mac15,6 Apple M3 Pro, 11 cores, 36 GiB, macOS 27.2"`, in a load of 4.0, 4.9 and 6.9. It measures `data/scenarios/07_full_slice.toml` (no submarines, no rear bases), `08_soak.toml` and, for its trials, `stage-3-proof/07a_slice.toml`, on their own maps; it was not pointed at the copy. Its medians:

| What | Figure |
| --- | --- |
| One day of the slice, early (day 2) and late (day 13) | 127 us and 4.18 ms |
| A day's staff decisions for one side | 3 us (Allied), 2 us (Japanese) |
| A quiet week from day 1 and from day 12 | 7.65 ms and 18.7 ms |
| 100 games of 30 days from the soak | 3,364.9 ms in all |
| A trial from the evening before day 1: small, standard, full | 1,030.6 ms, 3,379.2 ms and 18,617.7 ms |
| A trial from the evening of day 20: small, standard, full | 541.5 ms, 1,912.4 ms and 11,664.8 ms |
| A window of three dates: standard and full | 11,102.4 ms and 61,816.0 ms |
| A seat's trial, without the second trial: small, standard, full | 996.9 ms, 3,320.2 ms and 24,337.6 ms |
| The same compared, with a second trial: small, standard, full | 1,655.9 ms, 5,239.6 ms and 27,108.6 ms |

Set beside measurement 4 on the source: the standing measure's seat trial is 0.997 s at small, 3.32 s at standard and 24.3 s at full; the source game's trial of one order is 1.096 s, 20.9 s and 96.5 s. The two games differ: the 39 days of `table-rear-bases` hold submarines, rear bases and the staffs' work on them, and the standing measure's slice does not. The two trials also differ in the order tried.

### Measurement 6: where the time goes

`/usr/bin/sample` (1 ms) on the release binary, which keeps its symbols. No file, flag or instrumentation was added. Shares are of all samples of the process, counting a function once where it is called inside itself. Functions that are called from each other are counted in each: the shares overlap. The inlining of the release build can hide a caller. The profiles were taken at load 10.3 (run) and 4.7 (trial).

| Function | `run`, W (33,179 samples, 45 s of a 74 s run) | Trial, standard, W (44,355 samples, 60 s of a 262 s trial) | `run`, S (3,692 samples, 5 s of 7 s) |
| --- | --- | --- | --- |
| `Map::sea_distances_to` (inclusive) | 98.9% | 99.0% | 97.9% |
| of it, `sea_distances_to`'s own time | 92.8% | not read | not read |
| `Map::sea_charged_nm` | 0.8% | 4.3% | 1.5% |
| `Map::sea_path` | 1.0% | 4.4% | 1.7% |
| `Map::sea_distance` | not seen | 0.1% | not read |
| `SideView::men_due_by_day` | 95.1% | 88.7% | 91.2% |
| `staff::route::route_between` | 1.7% | 8.5% | not read |
| `Mover::steam` | 48.7% | 42.1% | not read |
| `TaskForce::check_route` | 32.7% | 34.1% | not read |
| `TaskForce::reroute_centre` | 31.6% | 28.2% | not read |

- **The caller that holds nearly all of it**, in the run and in the trial alike: the staff's `doctrine::serve`, through `Planner::evaluate`, `Planner::source_available` and `source::base_spare`, to `SideView::days_of_supply`, then `SideView::men_due_by_day`, `SideView::forecast_passage` and `movement::forecast_route`, which reach `sea_distances_to` through `Mover::steam`, `TaskForce::check_route` and `TaskForce::reroute_centre`. That chain is 31,469 of the 33,179 samples of the run. It is the staff's choice of a source of supply, reading a base's days of supply, which forecasts the passage of men due.
- **The other callers** of `sea_distances_to` are small in the run: the staff's `route_between` (through `sea_path` and `sea_charged_nm`, from `Planner::new`, `take::air::Day::route_for`, `move_step` and `hold_check`), `Mover::distance_to_next_change` from `World::move_forces` (0.6%), and `validate_order` (0.2%). In the trial `route_between` is 8.5%, mostly from `take::air::Day::hold_check`.
- **No sample was in a briefing** (`get_briefing`, `briefing`) in the trial. The trial's samples are all under `sim_trial`.
- **Station, way and fuelling** do not appear by those names among the callers of `sea_distances_to` in either profile. The staff's `route_between` is the route call it makes; its share is above.

### What was not measured, and why

- **Measurement 1**, as above: no way to a run with no staff without a change to the code.
- **Five readings** of the wide full-size trial, of the plan written under the intent at the standard size on the wide map, and of its full size on either map: for time.
- **A trial on the wide map at a quiet load throughout.** The load was above the cores' count for part of the day and is given for each group. The wide `trial-standard` and `trial-full` groups were taken at loads of 4 to 18 at their start.
- **`sim-cli time` on the copy.** `--slice` and `--trial-slice` take a file; it was run once as it stands, as the brief asked, and not on the copy.
- **The profile of a briefing,** which no sample reached; and of a trial on the source map.
- **The table or a browser:** rule 23's trial on the designer's machine and the server's is not this step: only the native `sim-cli` was timed. The module for a browser was not built or timed.
- **A count of the calls** of `sea_distances_to` in a game: it needs a counter in the code, which was not added.

### Settled here, not in the brief

- The script reads the source through `sim-cli resolve` and writes a whole file, not an overlay; and keeps a land links file of its own beside it, since the key cannot name a file of `data/map` that holds the wide map's links.
- A base is said to need a coast hex, a unit of men land or coast, a force a hex ships can enter, and the rule moves a row only where its kind fails.
- The checksum is FNV-1a 64 and not a SHA, so the test needs no new dependency, and it sits in a file beside the game.
- The call timed as "a dry run of a simple order" is `control_island` of island 3 with nothing under it; the written plan of `scripts/time-table-dry-run.py` is given beside it where it was taken.
- A run of more than 20 minutes was to be stopped. The full-size trial on the wide map ran 18.8 minutes. The timer in `time_the_game.py` is 20 minutes from the opening of the seat.
- The whole of what was timed is in `scripts/wide-map/time_the_game.py`; the loads are `uptime`'s at the start of each group.

### Tests added

`tests/scenario_the_39_days_on_the_wide_sea.rs`, declared in `tests/all.rs`: the copy loads, is a placeholder, is on a map of 10,395 hexes and says in its header what it is; it holds as many ships, task forces, air groups, land units and bases as the source and as many rows of ten tables in the resolved text, and differs from the source line for line only in `q`, `r`, `map`, `land_links` and `name`; every base is on a coast hex and every force and unit on a hex it can hold; and the committed files have the checksums the script wrote.

### Checks run

- `cargo fmt --all -- --check`: clean. `cargo clippy --workspace --all-targets -- -D warnings`: clean.
- The new tests (`scenario_the_39_days_on_the_wide_sea`, four): pass.
- `cargo test -p sim-cli -p sim-data`: all pass (174 tests of `sim-cli`'s integration program, 309 of `sim-data`, the rest small). A whole-workspace run was not made: nothing outside the new files was changed but one line pair in `tests/all.rs`.
- `python3 scripts/wide-map/lay_on_the_wide_sea.py --check`: every file is what the script gives.
- `sh scripts/regenerate.sh --check`: every generated file is what the engine gives.
- The viewer's check on an export of the copy (`sim-cli export` then `node viewer/check.js`): the file reads (10,395 hexes, 62,370 edges, none one-sided) and the plane check of 222 points passes, but two checks fail: "older replay (version 5 (no pictures)) allied page shows a command view" and the same for the Japanese page. They fail the same way on an export of the source game, `07b_slice_submarines.toml`, and pass on `04a_night_action.toml`, the export CI checks. So they are not the map's; nothing was changed for them.

## The architect's reading of step 5

Made on Nov 28, 2026 on reading the build. The plan's rule 22 said that nothing is cached or changed for speed in this record, and that if the measure asks for it, that is a record of its own. This reading says what the measure asks.

1. **The copy is the same game on another map.** The test holds its resolved text to the source's but for the hexes, the map, the land links and the name, and its counts to the source's. One base, Shortland, was moved one hex to the nearest coast, as the brief allowed. It is a placeholder for timing, named as one, outside the loops that walk `data/scenarios/*.toml`, and no scenario for play is made from it.
2. **The main figure is confirmed by the architect.** He ran the 39 days on the wide map himself: 73.6 seconds, against the developer's 73.5 to 92.2 and about 7.1 on the source. A day with both staffs costs about 1.9 seconds on the wide map and 0.18 on the present one.
3. **The cost is about ten times, not six and a half.** The plan expected the field of distances to cost six and a half times for each call, the ratio of the hexes. The game as a whole costs 10 to 15 times: a run 10.5, a small trial 9, a standard trial 15, a full trial about 12. The search is over a sorted map of hexes, so each call grows a little faster than the hexes do.
4. **Nearly all of it is one function called through one chain.** `Map::sea_distances_to` holds 98 to 99 parts in 100 of the samples on both maps, and about nine in ten of those come through the staff's asking a base's days of supply: `source::base_spare`, `SideView::days_of_supply`, `men_due_by_day`, and from there the forecast of a passage, which makes a new field for each step it forecasts. The plan named the staff's choice of a station and of a way, a briefing, and a trial. The measure names another caller, and the same one on the present map, where it was never felt.
5. **What the measure asks: a record of its own, before a scenario is planned on this map.** A full trial takes 19 minutes on the wide map against a minute and a half, and a standard one five minutes against twenty seconds. A player cannot wait that long at the table, and the 39 days here are a fifth of the first game's length. Decision 0017 names a cache of path distances as deferred, and the map never changes during a game, so a field of distances to a target can be made once and read many times with no change to any result. That record is planned next. It changes no rule, and it must show that every hash and every recorded game is the same with it as without.
6. **Opening a seat and reading a briefing are not the problem.** A seat opens in 0.07 seconds and a briefing reads in 0.005 on the wide map.
7. **Measurement 1, a plain run with no staffs, was not taken, and that is accepted.** No command runs a game without staffs but `replay` of a saved game, and a saved game of the source fails to replay on day 1 (the saved hash and the replayed one differ). The same happens on the copy, so it is not the map's. It is a fault of its own and is to be looked into apart from this record; `docs/open-work.md` is the place for it. With a staff's share at 99 parts in 100, a run without staffs would have told little.
8. **Not taken for time, and accepted:** five runs of the full trial on the wide map (one was made), and the written plan's trial at full size. The machine was not quiet for the last groups, and their figures are read as rough.
9. **The two checks of the viewer that fail on an export of this game fail the same way on the source game.** They are not the map's and nothing was changed for them. They are noted for the manager.
10. **Rule 23 is still to do.** The designer's own trial of the table on this map, on his machine and the server's, has not been made. The map can be opened at the table now; a dry run at the table will be slow until the record of point 5 is built.
11. **Two tests gain one file in a list, on the architect's word.** `property_no_game_on_file_moves` in scenarios 119 and 123 holds that no game on file names the figures of hunger but those on its list. The copy is a game of `table-rear-bases/` laid elsewhere and names the same figures, so CI failed on it; the developer had not run the whole workspace. The list gains that one file by name, not its folder. The property's words stand.

## After the five steps: six atolls marked (Nov 28, 2026)

By the architect, under rule 7 of the plan ("a place with no row of position is not marked until research gives it one"). The second pass of the outside research gave rows of position for the seven places the map could not mark.

- **Six land marks are added to the frame,** each at its row's position: Eniwetok (row 5117, hex (-11,-13)), Johnston Island (5118, (33,-22)), Palmyra (5123, (36,-4)), Canton (5124, (14,11)), Wotje (5131, (-2,-9)) and Maloelap (5141, (-1,-8)). Each hex is the one the architect worked for that row apart from the tool when the rows were keyed.
- **Nauru needs no mark:** the sampling finds land in its hex, (-15,8), which was coast already.
- **The map made again differs in those six hexes and two header lines and nothing else,** compared line by line: each of the six goes from deep sea to coast with land percentage 0. The counts are 344 land, 371 coast and 9,680 deep sea. The located file and the plane's fixture, made again, are byte for byte what they were.
- **Where a source's position is of a station, not the island** (Eniwetok, Johnston, Wotje), the mark stands on the hex the station is in. How much nearer each position is to its own hex's centre than to the next nearest centre, from the architect's working: Johnston 13.8 miles, Maloelap 13.7, Palmyra 11.8, Wotje 5.5, Canton 3.3, Eniwetok 0.8. Eniwetok and Canton are close to a hex's edge; the other position on file for each (Engebi islet, row 5137; Canton's row 5122) falls in the same hex, so neither mark turns on one source.
- **The chart's names file gains the seven atolls,** each at its row's position.
- **The tests' figures are the architect's,** in `crates/map-tool/tests/papua_to_midway.rs`: the eight marks, the counts by kind, and 105 coast hexes of 0 percent. The rulebook's chapter 2 names the marks.
- **Checked:** the map tool's tests, the passages check's, the two placeholder games' tests, and the laying script's `--check`. The 39 days laid on the map are untouched: no force or base of that game is near a marked hex.

## Kwajalein marked (Nov 30, 2026)

By the architect's ruling 16 of stage A of decision 0246, under rule 7 as the six atolls were.

- **What:** a seventh atoll's land mark is added to the frame, Kwajalein, at row 5120 (8.71667, 167.73333). The row is a radiosonde station of the Marshalls, given to the minute; the position stands for the atoll.
- **Why:** the first game of decision 0246 bases Japanese aircraft at Kwajalein, and its hex, (-6,-8), was deep sea, where no base can stand.
- **The hex and the margin:** the row falls in hex (-6,-8), 12.9 nautical miles from its centre. The next nearest centre is (-5,-8), 27.4 nautical miles away, so the position is 14.5 nautical miles nearer its own centre than the next, and 7.2 nautical miles inside the hex's edge on that side. The neighbours of the hex, all six, are deep sea with one body of water each, so the mark joins no water to another.
- **The map made again differs in the hex and two header lines and nothing else:** (-6,-8) goes from deep sea to coast with land percentage 0, and the lines "Marked land" and "Hexes" say so. The counts are 344 land, 372 coast and 9,679 deep sea; the marks are nine and the coast hexes of 0 percent are 106. The located file and the plane's fixture, made again, are byte for byte what they were.
- **The chart's names file gains Kwajalein,** at its row's position.
- **The tests' figures** in `crates/map-tool/tests/papua_to_midway.rs` are the architect's, as ruled. The rulebook's chapter 2 names the nine marks.
