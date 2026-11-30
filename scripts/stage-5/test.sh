#!/bin/bash
# Tests of the seat (scripts/stage-5/seat) and its launcher (new-game), on
# data/scenarios/05_eastern_solomons.toml, with a budget of 5 and a warning at
# 2 calls left so that the test is short (decision 0257, "What is built for
# it", 2). Needs the release `sim-cli` (SIM_CLI, default target/release/sim-cli
# in the repository). Exits 1 on the first failure.
#
#     bash scripts/stage-5/test.sh
set -u
HERE=$(cd "$(dirname "$0")" && pwd)
REPO=$(cd "$HERE/../.." && pwd)
SIM_CLI=${SIM_CLI:-$REPO/target/release/sim-cli}
SCENARIO=data/scenarios/05_eastern_solomons.toml
SEED=3001
[ -x "$SIM_CLI" ] || { echo "test: $SIM_CLI is not built (cargo build --release -p sim-cli)"; exit 1; }

WORK=$(mktemp -d "${TMPDIR:-/tmp}/stage5-seat-test.XXXXXX")
trap 'rm -rf "$WORK"' EXIT
failed=0
ok() { echo "ok   $1"; }
bad() { echo "FAIL $1"; failed=1; }
check() { # check DESCRIPTION CONDITION-EXIT-STATUS
    if [ "$2" -eq 0 ]; then ok "$1"; else bad "$1"; fi
}
lines_of() { if [ -f "$1" ]; then wc -l < "$1" | tr -d ' '; else echo 0; fi; }

new() { # new WAY NAME [extra new-game options]
    way=$1; name=$2; shift 2
    python3 -I "$HERE/new-game" --way "$way" --scenario "$SCENARIO" --seed "$SEED" \
        --sim-cli "$SIM_CLI" --repo "$REPO" --budget 5 --warn-at 2 "$@" \
        "$WORK/$name-player" "$WORK/$name-settings" > /dev/null
}

# ---------------------------------------------------------------- launcher
new intent a
new orders b
[ "$(ls -A "$WORK/a-player" | sort | tr '\n' ' ')" = "notes.md seat " ]
check "the player's folder holds seat and notes.md and nothing else" $?
[ -x "$WORK/a-player/seat" ] && [ ! -s "$WORK/a-player/notes.md" ]
check "seat is executable and notes.md is empty" $?
[ ! -e "$WORK/a-settings/game.jsonl" ]
check "no game exists before the first call" $?

# ---------------------------------------------------------------- refusals
cd "$WORK/a-player"
msg=$(./seat issue_orders '{"orders": []}' 2>&1 > /dev/null); code=$?
[ $code -eq 1 ] && [ "$msg" = "seat: issue_orders is not among your tools." ]
check "by intent: issue_orders is refused, naming the tool, exit 1" $?
[ ! -e "$WORK/a-settings/game.jsonl" ]
check "a refused tool before the first call begins no game" $?
msg=$(./seat --game x 2>&1 > /dev/null); code=$?
[ $code -eq 1 ] && [ "$msg" = "seat: --game is not among your tools." ]
check "by intent: an option of sim-cli is no tool and is refused" $?

cd "$WORK/b-player"
for t in set_intent set_limit hold propose preview trial command_state; do
    msg=$(./seat "$t" '{}' 2>&1 > /dev/null); code=$?
    [ $code -eq 1 ] && [ "$msg" = "seat: $t is not among your tools." ]
    check "by orders: $t is refused, naming the tool, exit 1" $?
done
[ ! -e "$WORK/b-settings/game.jsonl" ]
check "refused tools begin no game" $?

# ---------------------------------------------------------------- --tools
cd "$WORK/a-player"
./seat --tools > "$WORK/tools-intent.txt"; code=$?
cd "$WORK/b-player"
./seat --tools > "$WORK/tools-orders.txt"; code2=$?
[ $code -eq 0 ] && [ $code2 -eq 0 ]
check "--tools succeeds before any call" $?
[ ! -e "$WORK/a-settings/game.jsonl" ] && [ ! -e "$WORK/b-settings/game.jsonl" ]
check "--tools begins no game and is not counted" $?
! grep -q '^TOOL set_intent$' "$WORK/tools-orders.txt" && ! grep -q '^TOOL propose$' "$WORK/tools-orders.txt"
check "--tools by orders lists no set_intent (nor propose)" $?
grep -q '^TOOL issue_orders$' "$WORK/tools-orders.txt" && grep -q '^TOOL take_back$' "$WORK/tools-orders.txt"
check "--tools by orders lists issue_orders and take_back" $?
! grep -q '^TOOL issue_orders$' "$WORK/tools-intent.txt"
check "--tools by intent lists no issue_orders" $?
grep -q '^TOOL set_intent$' "$WORK/tools-intent.txt" && grep -q '^TOOL take_back$' "$WORK/tools-intent.txt"
check "--tools by intent lists set_intent and take_back" $?
cd "$REPO"
"$SIM_CLI" play --game "$WORK/none.jsonl" --scenario "$SCENARIO" --seat allied --seed $SEED --tools > "$WORK/tools-all.txt"
python3 -I - "$WORK/tools-all.txt" "$WORK/tools-intent.txt" "$WORK/tools-orders.txt" <<'PY'
import re, sys
def blocks(path):
    out, name, cur = {}, None, []
    for line in open(path):
        m = re.match(r'^TOOL (\S+)$', line.rstrip('\n'))
        if m:
            if name: out[name] = ''.join(cur)
            name, cur = m.group(1), [line]
        else:
            cur.append(line)
    if name: out[name] = ''.join(cur)
    return out
whole, intent, orders = (blocks(p) for p in sys.argv[1:4])
assert all(intent[k] == whole[k] for k in intent), 'a block of the intent list differs'
assert all(orders[k] == whole[k] for k in orders), 'a block of the orders list differs'
assert set(whole) - set(intent) == {'issue_orders'}, set(whole) - set(intent)
assert set(whole) - set(orders) == set(whole) - {
    'get_briefing', 'list_forces', 'list_contacts', 'list_bases', 'get_entity', 'measure',
    'explain', 'events', 'intelligence', 'queued', 'report', 'end_day', 'run', 'set_interrupt',
    'acknowledge', 'issue_orders', 'take_back'}, 'orders list wrong'
PY
check "--tools is sim-cli's own text with the blocks of the other way's tools removed" $?

# ------------------------------------------- an allowed call, to the byte
cd "$WORK/a-player"
TWIN="$WORK/twin.jsonl"
cd "$REPO"
twin() { "$SIM_CLI" play --game "$TWIN" "$@" ; }
"$SIM_CLI" play --game "$TWIN" --scenario "$SCENARIO" --seat allied --seed $SEED get_briefing > "$WORK/twin1.out" 2> "$WORK/twin1.err"; tc1=$?
cd "$WORK/a-player"
./seat get_briefing > "$WORK/seat1.out" 2> "$WORK/seat1.err"; sc1=$?
cmp -s "$WORK/twin1.out" "$WORK/seat1.out" && cmp -s "$WORK/twin1.err" "$WORK/seat1.err" && [ $tc1 -eq $sc1 ]
check "call 1 (the first, which begins the game): output, errors and exit code equal sim-cli's" $?
cd "$REPO"
twin measure '{"question": "nonsense"}' > "$WORK/twin2.out" 2> "$WORK/twin2.err"; tc2=$?
cd "$WORK/a-player"
./seat measure '{"question": "nonsense"}' > "$WORK/seat2.out" 2> "$WORK/seat2.err"; sc2=$?
cmp -s "$WORK/twin2.out" "$WORK/seat2.out" && cmp -s "$WORK/twin2.err" "$WORK/seat2.err" && [ $tc2 -eq $sc2 ] && [ $sc2 -eq 1 ]
check "call 2 (a call the game refuses, and keeps): output, errors and exit code equal sim-cli's" $?
cd "$REPO"
twin end_day > "$WORK/twin3.out" 2> "$WORK/twin3.err"; tc3=$?
cd "$WORK/a-player"
./seat end_day > "$WORK/seat3.out" 2> "$WORK/seat3.err"; sc3=$?
sed '$d' "$WORK/seat3.out" | cmp -s - "$WORK/twin3.out" && cmp -s "$WORK/twin3.err" "$WORK/seat3.err" && [ $tc3 -eq $sc3 ]
check "call 3: output (less the warning line), errors and exit code equal sim-cli's" $?
cmp -s "$WORK/twin.jsonl" "$WORK/a-settings/game.jsonl"
check "the seat's game file is the twin's, byte for byte" $?
[ "$(lines_of "$WORK/a-settings/game.jsonl")" -eq 4 ]
check "three calls kept make a file of four lines (the header and three)" $?

# ------------------------------------------------------------- the warning
[ "$(tail -n 1 "$WORK/seat3.out")" = "seat: 2 calls left." ]
check "the call that leaves 2 calls prints 'seat: 2 calls left.' last on standard output" $?
[ "$(wc -c < "$WORK/seat3.out" | tr -d ' ')" -eq $(( $(wc -c < "$WORK/twin3.out" | tr -d ' ') + 20 )) ]
check "the warning is the only addition to that answer (20 bytes: the line and its newline)" $?
! grep -q '^seat: ' "$WORK/seat1.out" "$WORK/seat2.out"
check "no earlier answer carries a warning" $?

# ------------------------------------------------ a refused tool is not kept
before=$(lines_of "$WORK/a-settings/game.jsonl")
./seat issue_orders '{"orders": []}' > /dev/null 2>&1
[ "$(lines_of "$WORK/a-settings/game.jsonl")" -eq "$before" ]
check "a refused tool adds no line to game.jsonl" $?

# ------------------------------------------------------- past the budget
./seat end_day > "$WORK/seat4.out" 2>&1
! grep -q 'calls left' "$WORK/seat4.out"
check "the call after the warning carries no warning" $?
./seat end_day > "$WORK/seat5.out" 2>&1
[ "$(lines_of "$WORK/a-settings/game.jsonl")" -eq 6 ]
check "five calls kept make a file of six lines" $?
before=$(cat "$WORK/a-settings/game.jsonl" | cksum)
msg=$(./seat end_day 2>&1 > "$WORK/seat6.out"); code=$?
[ $code -eq 1 ] && [ "$msg" = "seat: you have used all 5 calls." ] && [ ! -s "$WORK/seat6.out" ]
check "the 6th call prints 'seat: you have used all 5 calls.' on standard error, exit 1" $?
[ "$(cat "$WORK/a-settings/game.jsonl" | cksum)" = "$before" ]
check "the refused call past the budget called nothing: game.jsonl is as it was" $?
./seat --tools > /dev/null 2>&1
check "--tools still works past the budget (it is not counted)" $?

# ------------------------------------------------------ a call out of time
cat > "$WORK/slow" <<'SH'
#!/bin/sh
sleep 30
SH
chmod +x "$WORK/slow"
python3 -I "$HERE/new-game" --way intent --scenario "$SCENARIO" --seed $SEED --sim-cli "$WORK/slow" \
    --repo "$REPO" --budget 5 --call-seconds 1 "$WORK/c-player" "$WORK/c-settings" > /dev/null
cd "$WORK/c-player"
start=$(date +%s)
msg=$(./seat get_briefing 2>&1 > /dev/null); code=$?
end=$(date +%s)
[ $code -eq 1 ] && [ "$msg" = "seat: the call ran out of time and was not made." ] && [ $((end - start)) -lt 10 ]
check "a call past call_seconds is stopped: the message on standard error, exit 1" $?
[ ! -e "$WORK/c-settings/game.jsonl" ]
check "a stopped first call leaves no game file" $?

# a call stopped after the game kept it: the seat says it was made
cat > "$WORK/keeps-then-hangs" <<'SH'
#!/bin/sh
# Stands for `sim-cli play` stopped in its last moments: it appends the call
# and does not exit.
while [ $# -gt 0 ]; do
    if [ "$1" = "--game" ]; then game=$2; fi
    shift
done
echo '{"tool": "end_day", "arguments": {}}' >> "$game"
sleep 30
SH
chmod +x "$WORK/keeps-then-hangs"
python3 -I "$HERE/new-game" --way intent --scenario "$SCENARIO" --seed $SEED --sim-cli "$WORK/keeps-then-hangs" \
    --repo "$REPO" --budget 5 --call-seconds 1 --warn-at 3 "$WORK/f-player" "$WORK/f-settings" > /dev/null
# The game exists already (a header and one call), so that the first call's
# check of the tools is not asked of the stub.
printf '{"header": true}\n{"tool": "get_briefing", "arguments": {}}\n' > "$WORK/f-settings/game.jsonl"
cd "$WORK/f-player"
msg=$(./seat end_day 2> "$WORK/f.err"); code=$?
[ $code -eq 1 ] && [ "$(cat "$WORK/f.err")" = "seat: the call ran out of time, but the game had kept it: it was made, and its answer is lost. Do not repeat it." ]
check "a call stopped after the game kept it: the seat says it was made, exit 1" $?
[ "$(lines_of "$WORK/f-settings/game.jsonl")" -eq 3 ] && [ "$msg" = "seat: 3 calls left." ]
check "it is in the count (two calls kept of five), and the warning it owed is printed" $?

# a stopped call on a real game leaves the file as it was
cd "$WORK/a-player"
python3 -I - "$WORK/a-settings/settings.json" "$WORK/d-settings" <<'PY'
import json, os, shutil, sys
s = json.load(open(sys.argv[1])); d = sys.argv[2]
os.makedirs(d); s['budget'] = 1500; s['call_seconds'] = 0.002
json.dump(s, open(os.path.join(d, 'settings.json'), 'w'))
shutil.copy(os.path.join(os.path.dirname(sys.argv[1]), 'game.jsonl'), os.path.join(d, 'game.jsonl'))
PY
before=$(cksum < "$WORK/d-settings/game.jsonl")
msg=$(python3 -I "$HERE/seat" "$WORK/d-settings" end_day 2>&1 > /dev/null); code=$?
[ $code -eq 1 ] && [ "$msg" = "seat: the call ran out of time and was not made." ] && [ "$(cksum < "$WORK/d-settings/game.jsonl")" = "$before" ]
check "a call of a real game stopped in time leaves game.jsonl as it was" $?

# ------------------------------------------- a tool in neither list stops it
cat > "$WORK/odd" <<'SH'
#!/bin/sh
printf 'TOOL get_briefing\nthe briefing\n\ninput schema:\n{}\n\nTOOL brand_new_tool\nnew\n\ninput schema:\n{}\n\n'
SH
chmod +x "$WORK/odd"
python3 -I "$HERE/new-game" --way orders --scenario "$SCENARIO" --seed $SEED --sim-cli "$WORK/odd" \
    --repo "$REPO" "$WORK/e-player" "$WORK/e-settings" > /dev/null
cd "$WORK/e-player"
msg=$(./seat --tools 2>&1 > /dev/null); code=$?
[ $code -eq 1 ] && echo "$msg" | grep -q 'brand_new_tool'
check "a tool sim-cli lists that is in neither list stops the seat with an error naming it" $?

# ----------------------------------------------- the guard of the session
guard() { python3 -I -c 'import json,sys; print(json.dumps({"tool_name": "Bash", "tool_input": {"command": sys.argv[1]}}))' "$1" \
    | python3 -I "$HERE/guard" 2> /dev/null; }
for c in './seat --tools' './seat get_briefing' "./seat set_intent '{\"intent_kind\": \"hold\"}'" \
         "./seat set_limit '{\"reason\": \"it'\\''s a rule; & more | less\"}'"; do
    guard "$c"
    check "the guard lets through: $c" $?
done
for c in 'ls' 'cat /etc/hosts' './seat --tools; ls' './seat $(ls)' './seat x | cat' './seat x > f' \
         'cd / && ./seat --tools' './seatx' ' ./seat' "./seat 'x" './seat `ls`'; do
    guard "$c"
    [ $? -eq 2 ]
    check "the guard refuses: $c" $?
done

echo
if [ $failed -eq 0 ]; then echo "all passed"; else echo "FAILED"; exit 1; fi
