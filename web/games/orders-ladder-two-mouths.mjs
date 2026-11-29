// Statement 19: rung 2, the Allied seat: the reads of a page's load, then the
// supply order for base 2 at a floor of 2 days and an interval of 5, with ship 1
// and base 1 as its forces, previewed and then signed, then the supply order for
// base 3 at the same floor and interval, with ship 2 and base 1 as its forces,
// previewed and then signed, no leave given, then `run` to the end with whatever
// stops it answered by `run` again, then `events` of each day from 1 to 8 as the
// verdict asks them.
import { theReadsOfAPageLoad } from '../support.mjs';

export default {
  scenario: 'data/scenarios/ladder/139_two_mouths.toml',
  seat: 'allied',
  *steps() {
    yield* theReadsOfAPageLoad();
    for (const [base, ship] of [[2, 1], [3, 2]]) {
      const preview = yield ['preview', {
        command: 'set_intent', intent_kind: 'keep_supplied', base, floor_days: 2, interval_days: 5,
        limits: [{ limit: 'forces', ships: [ship], task_forces: [], source: 1 }],
      }];
      yield ['approve', { preview: preview.ok?.preview }];
    }
    for (let i = 0; i < 100; i++) {
      const answer = yield ['run', { days: 8 }];
      if (answer.ok === undefined || answer.ok.game_over) break;
    }
    for (let day = 1; day <= 8; day++) yield ['events', { day }];
  },
};
