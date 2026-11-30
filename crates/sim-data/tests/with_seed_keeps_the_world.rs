//! `Scenario::with_seed` with a scenario's own seed gives the world the
//! scenario was loaded with, whatever the scenario sets before day 1.
//!
//! `sim-cli replay` always rebuilds the game with `with_seed`, so a world
//! that differs at day 0 (once, the side's submarine doctrine and its
//! staff's choice of sources were left out) fails every replay of a scenario
//! with a `[side.*]` block. No hand calculation: the two hashes are the same
//! by construction, and any difference is a defect.

use std::collections::BTreeSet;
use std::path::{Path, PathBuf};

use sim_data::Scenario;

/// Every `.toml` file under `dir`, sorted, but for the frozen copies kept
/// for the step 1 hand calculations (they are read with their own figures,
/// and `frozen_figures.rs` watches them).
fn scenario_files(dir: &Path, into: &mut BTreeSet<PathBuf>) {
    for entry in std::fs::read_dir(dir).expect("the directory reads") {
        let path = entry.expect("an entry reads").path();
        if path.is_dir() {
            if path.file_name().is_some_and(|n| n == "step2-frozen") {
                continue;
            }
            scenario_files(&path, into);
        } else if path.extension().is_some_and(|e| e == "toml") {
            into.insert(path);
        }
    }
}

#[test]
fn every_scenario_rebuilt_with_its_own_seed_has_the_hash_it_loaded_with() {
    let root = Path::new(env!("CARGO_MANIFEST_DIR")).join("../..");
    let mut files = BTreeSet::new();
    scenario_files(&root.join("data/scenarios"), &mut files);
    assert!(files.len() > 100, "the walk found {} files", files.len());
    let mut wrong = Vec::new();
    let mut checked = 0;
    for path in &files {
        // A file that does not load on the live figures is not this test's
        // concern: other tests name it.
        let Ok(loaded) = Scenario::load(path) else {
            continue;
        };
        checked += 1;
        let seed = loaded.world.seed();
        let rebuilt = loaded.with_seed(seed).expect("the seed is changed");
        if rebuilt.world.state_hash() != loaded.world.state_hash() {
            wrong.push(
                path.strip_prefix(&root)
                    .unwrap_or(path)
                    .display()
                    .to_string(),
            );
        }
    }
    assert!(checked > 100, "only {checked} scenarios loaded");
    assert!(
        wrong.is_empty(),
        "with_seed(own seed) changes the world of: {wrong:#?}"
    );
}
