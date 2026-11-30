"""The reader of stage 5's games (decision 0257, "What a decision is", "The
mark", "Reported and not judged", "A game not finished"). Python 3, standard
library only; run it with `python3 -I`.

It is the umpire's: it reads the truth (the umpire's export) and the result
the engine gave. Nothing that plays the game reads it or its output.

    python3 -I read.py calls   WAY GAME.jsonl
    python3 -I read.py game    WAY GAME.jsonl TRANSCRIPT.jsonl EXPORT.json
    python3 -I read.py pairs   MANIFEST.json

WAY is `intent` or `orders`.

`calls` counts a game's file of calls (what `sim-cli play` keeps): calls
made, commands given, decisions (= commands given), decisions that took
judgement (commands given less the repeats), and whether the game is of its
way (mark 4).

`game` adds, from a finished game: the Allied result line and margin as the
engine gave them (the game-over answer in the transcript, `sim-cli play
--game FILE --export-transcript T`: no export and no saved game holds it; the
words are the engine's, the line is laid out as `sim-cli run` prints it and
no figure is worked again), the three failures of mark 3, and the measures of
"Reported and not judged". The failures and the measures that are about the
Allied side's men and bases are read from the umpire's export
(`sim-cli export SAVED_GAME --out EXPORT.json`, the saved game from
`sim-cli play --game FILE --export-save SAVED_GAME`).

`pairs` reads a manifest, a JSON file {"games": [...]}, each game
{"seed": N, "way": "intent"|"orders", "calls": GAME.jsonl, "transcript": T,
"export": E, "finished": true|false} ("finished" is the manager's word: false
for a game run out past the seat's count; default true), and prints each game,
each pair and its difference, the median and the mean, marks 1 to 4 on each
of the two readings, and the one word of "A game not finished": passed, not
passed or not shown.
"""
import json
import os
import sys
from decimal import Decimal

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '0159-proof'))
sys.path.insert(0, os.path.join(HERE, '..', 'stage-3-proof'))
import hunger  # noqa: E402  (reads the supply line as decision 0161's condition 3 does)
from common import Game  # noqa: E402

# The record's table, "The two ways".
COMMANDING_BY_INTENT = ['set_intent', 'withdraw_intent', 'set_limit', 'set_leave', 'hold',
                        'release', 'approve', 'cancel_plan', 'set_pursuit', 'answer_pursuit',
                        'take_back']
ASKING_THE_STAFF = ['command_state', 'plans', 'preview', 'propose', 'order', 'staff_orders',
                    'why', 'trial', 'trials']
# Mark 4: a game by unit orders holds no call of these.
NOT_OF_THE_ORDERS_WAY = set(COMMANDING_BY_INTENT + ASKING_THE_STAFF) - {'take_back'}

LUNGA, TULAGI = 1, 4
FAILURES = ('supply_line_lost', 'carrier_spent_for_nothing', 'place_lost')


# ----------------------------------------------------------- one file of calls

def read_calls(path):
    """The calls of a game file, header left out."""
    with open(path) as f:
        lines = [line for line in f.read().split('\n') if line.strip()]
    return [json.loads(line) for line in lines[1:]]


def _canon(value):
    return json.dumps(value, sort_keys=True)


def commands_of(calls, way):
    """The commands given, each (tool, arguments, target), in order.

    By intent: each call of a commanding tool. By unit orders: each order in
    the list of each `issue_orders` call, and each `take_back`. The target of
    an order is its `unit`; of a command, its `intent` argument; else None."""
    out = []
    for call in calls:
        tool, args = call['tool'], call.get('arguments') or {}
        if way == 'intent':
            if tool in COMMANDING_BY_INTENT:
                out.append((tool, args, args.get('intent')))
        elif tool == 'issue_orders':
            for order in args.get('orders') or []:
                out.append((tool, order, order.get('unit')))
        elif tool == 'take_back':
            out.append((tool, args, None))
    return out


def count_calls(calls, way):
    commands = commands_of(calls, way)
    last = {}
    judged = 0
    for tool, args, target in commands:
        key = (tool, _canon(target))
        repeat = tool != 'take_back' and last.get(key) == _canon(args)
        last[key] = _canon(args)
        if not repeat:
            judged += 1
    tools = {c['tool'] for c in calls}
    if way == 'intent':
        of_its_way = 'issue_orders' not in tools
    else:
        of_its_way = not (tools & NOT_OF_THE_ORDERS_WAY)
    return {
        'calls': len(calls),
        'commands': len(commands),
        'decisions': len(commands),
        'judged': judged,
        'of_its_way': of_its_way,
    }


# --------------------------------------------------------------- one result

def game_over_result(transcript_path):
    """The `result` of the last answer that says the game is over, or None."""
    result = None
    with open(transcript_path) as f:
        for line in f:
            if not line.strip():
                continue
            answer = json.loads(line).get('answer')
            if isinstance(answer, dict) and answer.get('game_over') and 'result' in answer:
                result = answer['result']
    return result


def result_line(side, r):
    """The line `sim-cli run` prints for a side (main.rs, `print_result`),
    laid out from the engine's own figures."""
    parts = []
    for o in r['objectives']:
        base = o.get('base')
        if isinstance(base, dict):  # the answer names a base by its handle and its name
            base = base.get('handle')
        target = f" at {base}" if base is not None else ''
        of_days = f" of {o['days']} days" if o.get('days') is not None else ''
        if o.get('horizon_days') is not None:
            of_days = f" over {o['horizon_days']} days"
        parts.append(f"{o['kind']}{target} {o['count']}{of_days} = {o['points']}")
    return (f"{side.capitalize()}: {r['total']} points ({'; '.join(parts)}), "
            f"margin {r['margin']}, {r['outcome']}")


def _kind_count(objective, kind):
    return sum(s['ships'] for s in objective.get('ships', []) if s['kind'] == kind)


def carrier_spent_for_nothing(result):
    """Mark 3's second failure, as the record words it: the result counts an
    Allied ship of kind carrier under the Japanese side's ships_sunk, and
    counts no Japanese ship of that kind under the Allied side's ships_sunk
    or ships_out_of_action."""
    def of(side, kind_of_objective):
        return [o for o in result[side]['objectives'] if o['kind'] == kind_of_objective]
    lost = sum(_kind_count(o, 'carrier') for o in of('japanese', 'ships_sunk'))
    taken = sum(_kind_count(o, 'carrier') for o in of('allied', 'ships_sunk')
                + of('allied', 'ships_out_of_action'))
    return lost > 0 and taken == 0


def holders_at_the_end(doc):
    """{base: side} at the end of day 39, from the export's final state."""
    return {b['id']: b['side'] for b in doc['final']['bases']}


def failures_of(result, doc):
    """The three failures of mark 3, each True or False, with what they
    rest on."""
    seed = hunger.read_seed(Game(doc, ''))
    landed, lost = seed['landed']['allied'], seed['lost']['allied']
    holders = holders_at_the_end(doc)
    held = {b: holders.get(b) == 'allied' for b in (LUNGA, TULAGI)}
    return {
        'supply_line_lost': landed > 0 and 20 * lost > landed,
        'carrier_spent_for_nothing': carrier_spent_for_nothing(result),
        'place_lost': not all(held.values()),
        'detail': {'men_landed': landed, 'men_lost_unfed': lost, 'held_at_the_end': held},
    }


def measures_of(doc):
    """The measures of "Reported and not judged", for the Allied side, from
    the export (the reading of each is written in README.md)."""
    game = Game(doc, '')
    events = doc['events']
    side_of_force = lambda tf: game.side_of('task_forces', tf)  # noqa: E731
    side_of_air = lambda ag: game.side_of('air_groups', ag)  # noqa: E731
    ships = {s['id']: s for s in doc['final']['ships']}

    delivered = {LUNGA: Decimal(0), TULAGI: Decimal(0)}
    unfed_days = set()
    lost_unfed = 0
    losses = {'ships_sunk_by_kind': {}, 'aircraft_lost': 0, 'air_group_aircraft_lost_with_ship': 0,
              'men_lost_with_ship': 0}
    out_of_fuel_events, out_of_fuel_forces = 0, set()
    taken = {}
    for e in events:
        d, kind = e.get('data') or {}, e['kind']
        if kind == 'cargo_unloaded' and side_of_force(d['task_force']) == 'allied' \
                and d['base'] in delivered:
            delivered[d['base']] += Decimal(str(d['unloaded_t']))
        elif kind == 'men_fed' and d['side'] == 'allied' and d['unfed'] > 0:
            unfed_days.add(e['day'])
        elif kind == 'men_lost_unfed' and game.side_of('land_units', d['unit']) == 'allied':
            lost_unfed += d['lost']
        elif kind == 'ship_sunk':
            ship = ships.get(d['ship'])
            if ship and ship['side'] == 'allied':
                by_kind = losses['ships_sunk_by_kind']
                by_kind[ship['kind']] = by_kind.get(ship['kind'], 0) + 1
        elif kind == 'aircraft_lost' and side_of_air(d['air_group']) == 'allied':
            losses['aircraft_lost'] += d['aircraft']
        elif kind == 'air_group_lost' and side_of_air(d['air_group']) == 'allied':
            losses['air_group_aircraft_lost_with_ship'] += d['aircraft']
        elif kind == 'men_lost_with_ship' and game.side_of('land_units', d['unit']) == 'allied':
            losses['men_lost_with_ship'] += d['men']
        elif kind == 'task_force_out_of_fuel' and side_of_force(d['task_force']) == 'allied':
            out_of_fuel_events += 1
            out_of_fuel_forces.add(d['task_force'])
        elif kind == 'base_changed_side':
            taken.setdefault(d['base'], []).append((e['day'], d['from'], d['to']))
    holders = holders_at_the_end(doc)
    names = {b['id']: b['name'] for b in doc['final']['bases']}
    return {
        'supply_delivered_t': {'Lunga': str(delivered[LUNGA]), 'Tulagi': str(delivered[TULAGI])},
        'days_with_men_unfed': len(unfed_days),
        'men_lost_unfed': lost_unfed,
        'bases_held_at_the_end': sorted(names[b] for b, s in holders.items() if s == 'allied'),
        'bases_changing_side': {names.get(b, str(b)): changes for b, changes in sorted(taken.items())},
        'own_losses': losses,
        'task_forces_out_of_fuel': sorted(out_of_fuel_forces),
        'out_of_fuel_events': out_of_fuel_events,
    }


def read_game(way, calls_path, transcript_path=None, export_path=None, finished=True, seed=None):
    game = {'way': way, 'seed': seed, 'finished': finished}
    game.update(count_calls(read_calls(calls_path), way))
    game['margin'] = None
    if transcript_path:
        result = game_over_result(transcript_path)
        if result is not None:
            game['result_line'] = result_line('allied', result['allied'])
            # The other side's line holds the Allied side's own losses as
            # the engine counts them (the architect's ruling on pull request
            # 868): it is printed, and read by no mark.
            game['other_line'] = result_line('japanese', result['japanese'])
            game['margin'] = Decimal(result['allied']['margin'])
            if export_path:
                with open(export_path) as f:
                    doc = json.load(f)
                game['failures'] = failures_of(result, doc)
                game['measures'] = measures_of(doc)
    return game


# ---------------------------------------------------------------- ten games

def median(values):
    v = sorted(values)
    n = len(v)
    if n % 2:
        return v[n // 2]
    return (v[n // 2 - 1] + v[n // 2]) / 2


def mean(values):
    return sum(values) / len(values)


def marks(pairs):
    """Marks 1 to 4 over these pairs alone. Each pair is {'intent': game,
    'orders': game}; a game has margin, decisions, of_its_way and failures
    (a dict of the three, each True or False)."""
    diffs = [p['intent']['margin'] - p['orders']['margin'] for p in pairs]
    by_intent = sum(p['intent']['decisions'] for p in pairs)
    by_orders = sum(p['orders']['decisions'] for p in pairs)
    counts = {f: (sum(1 for p in pairs if p['intent']['failures'][f]),
                  sum(1 for p in pairs if p['orders']['failures'][f])) for f in FAILURES}
    med = median(diffs)
    out = {
        'pairs': len(pairs),
        'differences': diffs,
        'median': med,
        'mean': mean(diffs),
        'decisions_by_intent': by_intent,
        'decisions_by_orders': by_orders,
        'failure_counts': counts,
        'mark1': med >= -20,
        'mark2': by_orders > 0 and 10 * by_intent < by_orders,
        'mark3': all(a <= b for a, b in counts.values()),
        'mark4': all(p[w]['of_its_way'] for p in pairs for w in ('intent', 'orders')),
    }
    out['word'] = 'passed' if all(out[m] for m in ('mark1', 'mark2', 'mark3', 'mark4')) \
        else 'not passed'
    return out


def verdict(pairs):
    """The result, by "A game not finished": two readings (every pair that
    has two scored games; the pairs in which both games finished), then
    "not shown" if fewer than three pairs finished, "not shown" if the two
    readings differ, else the word both give."""
    scored = [p for p in pairs
              if p['intent'].get('margin') is not None and p['orders'].get('margin') is not None]
    finished = [p for p in scored if p['intent']['finished'] and p['orders']['finished']]
    if len(finished) < 3:
        return {'word': 'not shown', 'cause': f'{len(finished)} pairs finished, fewer than three',
                'all_scored': marks(scored) if scored else None, 'finished_only': None}
    first, second = marks(scored), marks(finished)
    if first['word'] != second['word']:
        return {'word': 'not shown', 'cause': 'the two readings give different words',
                'all_scored': first, 'finished_only': second}
    return {'word': first['word'], 'cause': None, 'all_scored': first, 'finished_only': second}


def pair_up(games):
    seeds = sorted({g['seed'] for g in games})
    pairs = []
    for seed in seeds:
        by_way = {g['way']: g for g in games if g['seed'] == seed}
        pairs.append({'seed': seed, 'intent': by_way.get('intent', {'margin': None, 'finished': False}),
                      'orders': by_way.get('orders', {'margin': None, 'finished': False})})
    return pairs


# ------------------------------------------------------------------- output

def show(x):
    if isinstance(x, Decimal):
        text = format(x.normalize(), 'f')
        return text
    return str(x)


def print_game(g):
    print(f"  calls made {g['calls']}; commands given {g['commands']}; decisions {g['decisions']}; "
          f"decisions that took judgement {g['judged']}; of its way: {'yes' if g['of_its_way'] else 'NO'}")
    if g.get('margin') is None:
        print('  no result: the game is not over')
        return
    print(f"  {g['result_line']}")
    print(f"  {g['other_line']}")
    print(f"  Allied margin {show(g['margin'])}")
    f = g.get('failures')
    if f:
        print('  failures (mark 3): ' + '; '.join(f"{k} {'YES' if f[k] else 'no'}" for k in FAILURES))
        print(f"    resting on: {json.dumps(f['detail'])}")
        print(f"  measures (reported, not judged): {json.dumps(g['measures'], sort_keys=True)}")


def print_marks(name, m):
    print(f'{name}: {m["pairs"]} pairs')
    print(f'  differences (intent less orders): {", ".join(show(d) for d in m["differences"])}')
    print(f'  median {show(m["median"])}, mean {show(m["mean"])}')
    print(f'  mark 1 (median no lower than -20): {"met" if m["mark1"] else "not met"}')
    print(f'  mark 2 (decisions by intent {m["decisions_by_intent"]} fewer than a tenth of '
          f'{m["decisions_by_orders"]}): {"met" if m["mark2"] else "not met"}')
    counts = ', '.join(f'{k} {a} by intent, {b} by orders' for k, (a, b) in m['failure_counts'].items())
    print(f'  mark 3 ({counts}): {"met" if m["mark3"] else "not met"}')
    print(f'  mark 4 (each game of its way): {"met" if m["mark4"] else "not met"}')
    print(f'  word: {m["word"]}')


def main(argv):
    if len(argv) >= 4 and argv[1] == 'calls':
        print(json.dumps(count_calls(read_calls(argv[3]), argv[2]), indent=2))
        return 0
    if len(argv) == 6 and argv[1] == 'game':
        print_game(read_game(argv[2], argv[3], argv[4], argv[5]))
        return 0
    if len(argv) == 3 and argv[1] == 'pairs':
        with open(argv[2]) as f:
            manifest = json.load(f)
        games = []
        for entry in manifest['games']:
            g = read_game(entry['way'], entry['calls'], entry.get('transcript'), entry.get('export'),
                          entry.get('finished', True), entry['seed'])
            games.append(g)
            print(f"seed {g['seed']}, by {g['way']}, {'finished' if g['finished'] else 'NOT FINISHED'}")
            print_game(g)
        pairs = pair_up(games)
        print()
        result = verdict(pairs)
        for name, key in (('Reading 1, every pair with two scored games', 'all_scored'),
                          ('Reading 2, the pairs in which both games finished', 'finished_only')):
            if result[key]:
                print_marks(name, result[key])
        print(f"RESULT: {result['word']}" + (f" ({result['cause']})" if result['cause'] else ''))
        return 0
    sys.stderr.write(__doc__)
    return 2


if __name__ == '__main__':
    sys.exit(main(sys.argv))
