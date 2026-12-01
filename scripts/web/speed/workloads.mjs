// The workloads of the report of speed (decision 0229, stage 6, ruling 38), written once
// and run through three doors by `speed.mjs`: the page's own (`flagplotDoor.reach`, the
// path a player's click takes, with the game kept after every call), the module alone in a
// worker, and the native `door` program. Each takes `call(tool, arguments)`, which gives the
// answer parsed (`{ok: ..}` or `{refused: ..}`), and reads the clock round each call only,
// outside the game (decision 0100).
//
// Nothing here is part of the game or of the build; it is read by no check and fails no test.

const now = () => performance.now();

/** One call, timed: `[milliseconds, answer]`. */
export async function timed(call, tool, args = {}) {
  const t = now();
  const answer = await call(tool, args);
  return [now() - t, answer];
}

/** The two orders of statement 7 (hold Lunga, control Guadalcanal), each previewed and signed. */
export async function giveOrders(call, { leave = false } = {}) {
  for (const intent of [
    { command: 'set_intent', intent_kind: 'hold', base: 1 },
    { command: 'set_intent', intent_kind: 'control_island', island: 1 },
  ]) {
    const preview = await call('preview', intent);
    const signed = await call('approve', { preview: preview.ok?.preview });
    if (signed.ok === undefined) throw new Error(`the order was refused: ${JSON.stringify(signed)}`);
  }
  // Leave to prepare and to launch, so that the staff's plans are played and do not wait for it.
  if (leave) {
    for (const which of ['prepare', 'launch']) {
      const given = await call('set_leave', { leave: which, given: true });
      if (given.ok === undefined) throw new Error(`leave was refused: ${JSON.stringify(given)}`);
    }
  }
}

/**
 * `end_day` until the game is over or `until` days have been resolved: the milliseconds of
 * each, in order. Number 1 is day 1 resolved (early: "day 2 from day 1") and number 12 is
 * day 12 resolved (late: "day 13 from day 12"), as `sim-cli time` has them.
 */
export async function endDays(call, until = 100) {
  const ms = [];
  for (let i = 0; i < until; i++) {
    const [t, answer] = await timed(call, 'end_day', {});
    if (answer.ok === undefined) throw new Error(`end_day refused: ${JSON.stringify(answer)}`);
    ms.push(t);
    if (answer.ok.game_over) break;
  }
  return ms;
}

/** A quiet week by `run`: seven days resolved, the call repeated where something stops it (as a player answers `run` again). */
export async function quietWeek(call) {
  let ms = 0, days = 0, calls = 0;
  while (days < 7 && calls < 50) {
    const [t, answer] = await timed(call, 'run', { days: 7 - days, reason: 'a measure of speed' });
    if (answer.ok === undefined) throw new Error(`run refused: ${JSON.stringify(answer)}`);
    ms += t; calls += 1;
    days += answer.ok.days_resolved?.count ?? 0;
    if (answer.ok.game_over) break;
  }
  return { ms, days, calls };
}

/** A dry run of intent 1 at a size: milliseconds and the number of worlds the answer says it played. */
export async function dryRun(call, size) {
  const [t, answer] = await timed(call, 'trial', { intent: 1, size });
  if (answer.ok === undefined) throw new Error(`trial refused: ${JSON.stringify(answer)}`);
  return t;
}

export function median(list) {
  const s = [...list].sort((a, b) => a - b);
  const n = s.length;
  if (n === 0) return null;
  return n % 2 ? s[(n - 1) / 2] : (s[n / 2 - 1] + s[n / 2]) / 2;
}
