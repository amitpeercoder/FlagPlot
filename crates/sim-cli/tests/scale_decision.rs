//! The key `scale_decision` (decision 0251, rule 11): `run` names the scale
//! of a scenario that states it by the decision's number, `batch` carries the
//! key in its header only for such a scenario, and the loader refuses the key
//! with `for_play = true`. The expected words are written in the doc comment
//! of `tests/scenario_141_the_scale_of_the_39_days.rs`, statement 5; they are
//! not written anywhere else.
//!
//! As `for_play.rs` makes its scenario: a copy of scenario 5 with the one
//! line `scale_decision = 251` under `[objectives]`, written in a folder of
//! its own under `data/scenarios` (so that the loops over
//! `data/scenarios/*.toml` never see it) with its relative paths made one
//! level deeper, and removed when the test ends.

use std::fs;
use std::path::PathBuf;
use std::process::{Command, Output};

use serde_json::Value;

const ROOT: &str = concat!(env!("CARGO_MANIFEST_DIR"), "/../..");
const OF_RECORD: &str = "data/scenarios/05_eastern_solomons.toml";
const RESULT_LINE: &str = "Result (the scale of decision 0251):";
const PLACEHOLDER_LINE: &str = "Result (the placeholder scale of decision 0054):";

fn binary(args: &[&str]) -> Output {
    Command::new(env!("CARGO_BIN_EXE_sim-cli"))
        .args(args)
        .current_dir(ROOT)
        .output()
        .expect("the binary starts")
}

/// The copy with the key, and the folder that holds it; both go on drop.
struct Scaled {
    folder: PathBuf,
    file: String,
}

impl Scaled {
    /// `lines` are put under `[objectives]`.
    fn new(name: &str, lines: &str) -> Scaled {
        let folder = PathBuf::from(ROOT)
            .join("data/scenarios")
            .join(format!("tmp-scale-decision-{}-{name}", std::process::id()));
        let _ = fs::remove_dir_all(&folder);
        fs::create_dir_all(&folder).expect("make the folder");
        let text = fs::read_to_string(PathBuf::from(ROOT).join(OF_RECORD)).expect("scenario 5");
        let text = text.replace("= \"../", "= \"../../");
        assert_eq!(text.matches("\n[objectives]\n").count(), 1);
        let text = text.replace("\n[objectives]\n", &format!("\n[objectives]\n{lines}\n"));
        fs::write(folder.join("scaled.toml"), text).expect("write the copy");
        let file = format!(
            "data/scenarios/tmp-scale-decision-{}-{name}/scaled.toml",
            std::process::id()
        );
        Scaled { folder, file }
    }
}

impl Drop for Scaled {
    fn drop(&mut self) {
        let _ = fs::remove_dir_all(&self.folder);
    }
}

fn stdout(o: &Output) -> String {
    String::from_utf8_lossy(&o.stdout).into_owned()
}

fn stderr(o: &Output) -> String {
    String::from_utf8_lossy(&o.stderr).into_owned()
}

fn batch_of(scenario: &str, name: &str) -> (PathBuf, Value) {
    let out = std::env::temp_dir().join(format!(
        "flagplot-scale-decision-{}-{name}.json",
        std::process::id()
    ));
    let result = binary(&[
        "batch",
        scenario,
        "--runs",
        "2",
        "--label",
        "scale-decision-test",
        "--out",
        &out.to_string_lossy(),
    ]);
    assert!(result.status.success(), "{}", stderr(&result));
    let value = serde_json::from_slice(&fs::read(&out).expect("batch file")).expect("JSON");
    (out, value)
}

/// 5a and 5b.
#[test]
fn run_names_the_scale_of_a_scenario_that_states_its_decision() {
    let scaled = Scaled::new("run", "scale_decision = 251");
    let result = binary(&["run", &scaled.file]);
    assert!(result.status.success(), "{}", stderr(&result));
    let text = stdout(&result);
    assert_eq!(text.matches(RESULT_LINE).count(), 1, "{text}");
    assert!(text.lines().any(|line| line == RESULT_LINE), "{text}");
    assert!(!text.contains("placeholder scale"));
    assert!(!text.contains("for play"));

    // Every other line is a line of scenario 5 itself, in the same order.
    let of_record = binary(&["run", OF_RECORD]);
    assert!(of_record.status.success());
    let plain = stdout(&of_record);
    assert!(
        plain.lines().any(|line| line == PLACEHOLDER_LINE),
        "{plain}"
    );
    assert!(!plain.contains(RESULT_LINE));
    assert!(!plain.contains("for play"));
    let swap = |line: &str| {
        if line == RESULT_LINE {
            PLACEHOLDER_LINE.to_string()
        } else {
            line.to_string()
        }
    };
    let ours: Vec<String> = text.lines().map(swap).collect();
    let theirs: Vec<String> = plain.lines().map(str::to_string).collect();
    assert_eq!(ours, theirs);
}

/// 5b: scenario 7, as it is, prints what it prints today.
#[test]
fn scenario_7_still_prints_the_placeholder_scale() {
    let result = binary(&["run", "data/scenarios/07_full_slice.toml"]);
    assert!(result.status.success(), "{}", stderr(&result));
    let text = stdout(&result);
    assert!(text.lines().any(|line| line == PLACEHOLDER_LINE), "{text}");
    assert!(!text.contains(RESULT_LINE));
}

/// 5c.
#[test]
fn a_batch_header_carries_the_key_only_when_the_scenario_states_it() {
    let scaled = Scaled::new("batch", "scale_decision = 251");
    let (path, with) = batch_of(&scaled.file, "with");
    assert_eq!(with["version"], 6);
    assert_eq!(with["scale_decision"], 251);
    assert_eq!(with["for_play"], false);
    let _ = fs::remove_file(path);
    let (path, without) = batch_of(OF_RECORD, "without");
    assert_eq!(without["version"], 6);
    assert!(without
        .as_object()
        .expect("object")
        .get("scale_decision")
        .is_none());
    let _ = fs::remove_file(path);
}

/// 5d.
#[test]
fn the_key_with_for_play_does_not_load() {
    let scaled = Scaled::new("refused", "scale_decision = 251\nfor_play = true");
    let result = binary(&["run", &scaled.file]);
    assert!(!result.status.success());
    let message = stderr(&result);
    assert!(
        message.contains("scale_decision") && message.contains("for_play"),
        "{message}"
    );
}
