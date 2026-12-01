#!/bin/bash
# Makes two real games through the seat, by script, and runs the reader on
# them (decision 0257, "What is built for it", 3): a least commander's game on
# the 39 days written out in full, seed 3001 (the two area intents and leave
# to launch, then `run` to the end), and a short game by unit orders on seed
# 3002 (a briefing and `run` to the end, no order). No number of these is
# pinned: the reader's output is shown, not checked.
#
#     bash scripts/stage-5/real-games.sh [WORK_DIR]
#
# Needs the release `sim-cli` (SIM_CLI, default target/release/sim-cli).
# Never uses seeds 6001 to 6005 (nor any seed the proof plays).
set -eu
HERE=$(cd "$(dirname "$0")" && pwd)
REPO=$(cd "$HERE/../.." && pwd)
SIM_CLI=${SIM_CLI:-$REPO/target/release/sim-cli}
SCENARIO=data/scenarios/the-scale/07b_slice_submarines_in_full.toml
WORK=${1:-$(mktemp -d "${TMPDIR:-/tmp}/stage5-real-games.XXXXXX")}
mkdir -p "$WORK"

to_the_end() { # to_the_end: calls run until the answer says the game is over (a standing interrupt stops a run)
    for _ in $(seq 1 60); do
        answer=$(./seat run '{"days": 39}')
        case "$answer" in *'"game_over": true'*) return 0 ;; esac
    done
    echo 'the game did not end' >&2; return 1
}
make() { # make WAY SEED NAME
    python3 -I "$HERE/new-game" --way "$1" --scenario "$SCENARIO" --seed "$2" \
        --sim-cli "$SIM_CLI" --repo "$REPO" "$WORK/$3-player" "$WORK/$3-settings" > /dev/null
}
finish() { # finish NAME
    (cd "$REPO" && "$SIM_CLI" play --game "$WORK/$1-settings/game.jsonl" \
        --export-save "$WORK/$1.save.json" --export-transcript "$WORK/$1.transcript.jsonl")
    (cd "$REPO" && "$SIM_CLI" export "$WORK/$1.save.json" --out "$WORK/$1.export.json")
}

make intent 3001 least
(
    cd "$WORK/least-player"
    ./seat get_briefing > /dev/null
    ./seat set_intent '{"intent_kind": "control_island", "island": 1}' > /dev/null
    ./seat set_intent '{"intent_kind": "control_island", "island": 2}' > /dev/null
    ./seat set_leave '{"leave": "launch", "given": true}' > /dev/null
    to_the_end
)
finish least

make orders 3002 orders
(
    cd "$WORK/orders-player"
    ./seat get_briefing > /dev/null
    to_the_end
)
finish orders

echo "== the least commander's game, by intent, seed 3001 =="
python3 -I "$HERE/read.py" game intent "$WORK/least-settings/game.jsonl" "$WORK/least.transcript.jsonl" "$WORK/least.export.json"
echo
echo "== a short game by unit orders, seed 3002 =="
python3 -I "$HERE/read.py" game orders "$WORK/orders-settings/game.jsonl" "$WORK/orders.transcript.jsonl" "$WORK/orders.export.json"
echo
echo "(files kept in $WORK)"
