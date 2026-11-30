"""Tests of the reader (`read.py`): the counts of "What a decision is" and the
reading of the pairs of "The mark" and "A game not finished" (decision 0257).
Run with `python3 -I scripts/stage-5/test_read.py`. The expected numbers are
the architect's, written here as he gave them, and none is changed.

The counts. Two hand-made files of calls (a header line as `sim-cli play`
writes it, then the calls).

File A, by intent, in order: `get_briefing`; `set_intent
{"intent_kind":"control_island","island":1}`; `set_intent
{"intent_kind":"control_island","island":2}`; `set_leave
{"leave":"launch","given":true}`; the same `set_leave` again; `set_limit
{"limit":"risk","intent":1,"level":"press"}`; the same `set_limit` again;
`hold {"task_force":3}`; `set_interrupt {"base":1,"below_days":5}`;
`take_back {"place":1}`; `run {"days":39}`.
Expected: calls 11; commands given 8; decisions 8; decisions that took
judgement 6; of its way.

File B, by unit orders, in order: `get_briefing`; `issue_orders` with three
orders (unit `task_force:1` order X; unit `task_force:2` order X; unit
`air_group:1` order Y); `end_day`; `issue_orders` with two orders (unit
`task_force:1` order X; unit `task_force:2` order Z); `end_day`;
`issue_orders` with an empty list; `take_back {"place":1}`. X, Y and Z are
any three different order bodies.
Expected: calls 7; commands given 6; decisions 6; decisions that took
judgement 5; of its way.

A and B as the only pair: mark 2 is not met (8 is not fewer than a tenth of
6). File A with one `issue_orders` call added is not of its way; file B with
one `set_intent` added is not of its way.

The reading. Made-up differences: `[-30, -20, 5, 10, 40]` median 5, mean 1,
mark 1 met; `[-50, -21, -20.5, 0, 3]` median -20.5, not met; four pairs
`[-30, -20, -20, 10]` median -20, met; four pairs `[-30, -21, -20, 10]`
median -20.5, not met. Two finished pairs of five: "not shown". Readings
that give different words: "not shown".
"""
import json
import os
import sys
import tempfile
import unittest
from decimal import Decimal

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import read  # noqa: E402

HEADER = {'format': 'flagplot-game', 'scenario': 'x.toml', 'seat': 'allied', 'seed': 3001}

X = {'kind': 'set_route', 'waypoints': [[1, 2]]}
Y = {'kind': 'set_air_mission', 'mission': 'combat_air_patrol'}
Z = {'kind': 'set_route', 'waypoints': [[5, 6]]}


def order(unit, body):
    return {'unit': unit, 'order': body}


def call(tool, arguments=None):
    return {'tool': tool, 'arguments': arguments or {}}


FILE_A = [
    call('get_briefing'),
    call('set_intent', {'intent_kind': 'control_island', 'island': 1}),
    call('set_intent', {'intent_kind': 'control_island', 'island': 2}),
    call('set_leave', {'leave': 'launch', 'given': True}),
    call('set_leave', {'leave': 'launch', 'given': True}),
    call('set_limit', {'limit': 'risk', 'intent': 1, 'level': 'press'}),
    call('set_limit', {'limit': 'risk', 'intent': 1, 'level': 'press'}),
    call('hold', {'task_force': 3}),
    call('set_interrupt', {'base': 1, 'below_days': 5}),
    call('take_back', {'place': 1}),
    call('run', {'days': 39}),
]

FILE_B = [
    call('get_briefing'),
    call('issue_orders', {'orders': [order('task_force:1', X), order('task_force:2', X),
                                     order('air_group:1', Y)]}),
    call('end_day'),
    call('issue_orders', {'orders': [order('task_force:1', X), order('task_force:2', Z)]}),
    call('end_day'),
    call('issue_orders', {'orders': []}),
    call('take_back', {'place': 1}),
]


def write(directory, name, calls):
    path = os.path.join(directory, name)
    with open(path, 'w') as f:
        f.write(json.dumps(HEADER) + '\n')
        for c in calls:
            f.write(json.dumps(c) + '\n')
    return path


class Counts(unittest.TestCase):
    def counts(self, calls, way):
        with tempfile.TemporaryDirectory() as d:
            return read.count_calls(read.read_calls(write(d, 'game.jsonl', calls)), way)

    def test_file_a(self):
        c = self.counts(FILE_A, 'intent')
        self.assertEqual((c['calls'], c['commands'], c['decisions'], c['judged'], c['of_its_way']),
                         (11, 8, 8, 6, True))

    def test_file_b(self):
        c = self.counts(FILE_B, 'orders')
        self.assertEqual((c['calls'], c['commands'], c['decisions'], c['judged'], c['of_its_way']),
                         (7, 6, 6, 5, True))

    def test_a_game_by_intent_with_an_issue_orders_is_not_of_its_way(self):
        c = self.counts(FILE_A + [call('issue_orders', {'orders': [order('task_force:1', X)]})],
                        'intent')
        self.assertFalse(c['of_its_way'])

    def test_a_game_by_orders_with_a_set_intent_is_not_of_its_way(self):
        c = self.counts(FILE_B + [call('set_intent', {'intent_kind': 'control_island', 'island': 1})],
                        'orders')
        self.assertFalse(c['of_its_way'])

    def test_every_tool_of_the_other_way_is_not_of_the_orders_way_but_take_back(self):
        for tool in read.COMMANDING_BY_INTENT + read.ASKING_THE_STAFF:
            c = self.counts(FILE_B + [call(tool)], 'orders')
            self.assertEqual(c['of_its_way'], tool == 'take_back', tool)

    def test_a_take_back_is_never_a_repeat(self):
        c = self.counts([call('take_back', {'place': 1})] * 3, 'intent')
        self.assertEqual((c['commands'], c['judged']), (3, 3))

    def test_a_and_b_as_the_only_pair_do_not_meet_mark_2(self):
        a = dict(read.count_calls(FILE_A, 'intent'), margin=Decimal(0), finished=True,
                 failures=NO_FAILURES)
        b = dict(read.count_calls(FILE_B, 'orders'), margin=Decimal(0), finished=True,
                 failures=NO_FAILURES)
        m = read.marks([{'intent': a, 'orders': b}])
        self.assertEqual((m['decisions_by_intent'], m['decisions_by_orders']), (8, 6))
        self.assertFalse(m['mark2'])


NO_FAILURES = {f: False for f in read.FAILURES}


def game(margin, decisions, finished=True, failures=None, of_its_way=True):
    return {'margin': Decimal(str(margin)), 'decisions': decisions, 'finished': finished,
            'failures': failures or NO_FAILURES, 'of_its_way': of_its_way}


def pairs_of(differences, finished=None):
    """Pairs whose differences are as given; every other mark is met."""
    finished = finished or [True] * len(differences)
    return [{'intent': game(d, 1, f), 'orders': game(0, 100, f)}
            for d, f in zip(differences, finished)]


class Reading(unittest.TestCase):
    def check(self, differences, median, mean, met):
        m = read.marks(pairs_of(differences))
        self.assertEqual(m['median'], Decimal(str(median)))
        if mean is not None:
            self.assertEqual(m['mean'], Decimal(str(mean)))
        self.assertEqual(m['mark1'], met)

    def test_five_pairs_median_5_mean_1_met(self):
        self.check([-30, -20, 5, 10, 40], 5, 1, True)

    def test_five_pairs_median_minus_20_5_not_met(self):
        self.check([-50, -21, Decimal('-20.5'), 0, 3], Decimal('-20.5'), None, False)

    def test_four_pairs_median_minus_20_met(self):
        self.check([-30, -20, -20, 10], -20, None, True)

    def test_four_pairs_median_minus_20_5_not_met(self):
        self.check([-30, -21, -20, 10], Decimal('-20.5'), None, False)

    def test_the_order_of_the_differences_does_not_matter(self):
        self.check([40, -30, 10, -20, 5], 5, 1, True)

    def test_a_pair_with_a_failure_by_intent_alone_fails_mark_3(self):
        pairs = pairs_of([0, 0, 0])
        pairs[0]['intent']['failures'] = dict(NO_FAILURES, place_lost=True)
        self.assertFalse(read.marks(pairs)['mark3'])
        pairs[0]['orders']['failures'] = dict(NO_FAILURES, place_lost=True)
        self.assertTrue(read.marks(pairs)['mark3'])

    def test_no_decision_by_orders_does_not_meet_mark_2(self):
        pairs = pairs_of([0, 0, 0])
        for p in pairs:
            p['orders']['decisions'] = 0
        self.assertFalse(read.marks(pairs)['mark2'])

    def test_all_five_finished_and_met_is_passed(self):
        v = read.verdict(pairs_of([-30, -20, 5, 10, 40]))
        self.assertEqual(v['word'], 'passed')

    def test_all_five_finished_and_not_met_is_not_passed(self):
        v = read.verdict(pairs_of([-50, -21, Decimal('-20.5'), 0, 3]))
        self.assertEqual(v['word'], 'not passed')

    def test_two_finished_pairs_of_five_are_not_shown(self):
        v = read.verdict(pairs_of([0, 10, 20, 30, 40], [True, True, False, False, False]))
        self.assertEqual(v['word'], 'not shown')

    def test_three_finished_pairs_may_show(self):
        v = read.verdict(pairs_of([0, 10, 20, 30, 40], [True, True, True, False, False]))
        self.assertEqual(v['word'], 'passed')

    def test_readings_that_give_different_words_are_not_shown(self):
        # Every pair read passes (median 40); the three that finished do not
        # (median -30).
        v = read.verdict(pairs_of([-30, -30, -30, 40, 50, 60, 70],
                                  [True, True, True, False, False, False, False]))
        self.assertEqual(v['all_scored']['word'], 'passed')
        self.assertEqual(v['finished_only']['word'], 'not passed')
        self.assertEqual(v['word'], 'not shown')

    def test_a_pair_with_an_unscored_game_is_in_neither_reading(self):
        pairs = pairs_of([0, 0, 0, 0])
        pairs[3]['orders']['margin'] = None
        v = read.verdict(pairs)
        self.assertEqual(v['all_scored']['pairs'], 3)
        self.assertEqual(v['finished_only']['pairs'], 3)

    def test_the_median_of_an_even_number_is_the_mean_of_the_two_middle_ones(self):
        self.assertEqual(read.median([Decimal(x) for x in (3, 1, 2, 10)]), Decimal('2.5'))


if __name__ == '__main__':
    unittest.main()
