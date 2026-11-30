// The checks of `web/door.js` that need no browser (decision 0229, stage 5: kept games), run
// by `web/check.mjs` on the shipped files with stand-ins for what a browser gives: a worker
// that answers as the module's door answers, an IndexedDB, Web Locks, the tab's and the site's
// storage, and the host's two lists (`build.json` in a folder, `builds.json` at the top).
//
// What is held here, from the record's statements:
//   17 (the part that needs no module): a game kept is taken up by `resume` of its file, after the
//      page is closed and opened, and goes on from there.
//   18 a kept game of another engine that the site keeps is taken up in that engine's folder; one whose
//      engine the site no longer keeps is listed, with its build's date, and is not taken up.
//   19 the record holds the file and the things ruling 32 lists, and fields it does not know are left.
//   19b the answer to a call reaches the page only after the record holds the file as it stands.
//   19c a game open in one window is refused in a second, in one sentence, and the first plays on.
//   19d a file put in is taken up in its engine's folder where the site keeps it, refused where not,
//       and a file that names no build is refused.
//   19e where the browser refuses the database or gives no lock, the page is told once that the game
//       is not being kept, and the game plays.
//   19f with the list not to be fetched, a game of another engine is not to be reached just now and
//       cannot be removed; with the host saying there is no list, the folder plays as the only build.
// Not held here and said in the as-built file: a real browser (the order of `door.js` is held by the
// order of its calls, and by hand in the three browsers).

import { existsSync, readFileSync } from 'node:fs';

const READS = ['get_briefing', 'list_forces', 'list_bases', 'list_contacts', 'command_state', 'queued', 'events'];
const ENDED = 'The game has stopped on an internal error. Begin it again from the new game screen.';
const OPEN_ELSEWHERE = 'This game is open in another window.';
const OTHER = 'b0b0b0b0b0b0b0b0';
const GONE = 'c1c1c1c1c1c1c1c1';
const NEWER = 'd2d2d2d2d2d2d2d2';

export async function checkKept({ SITE, check }) {
  const build = JSON.parse(readFileSync(`${SITE}build.json`, 'utf8'));
  const ENGINE = build.engine;
  const scenarios = JSON.parse(readFileSync(`${SITE}scenarios.json`, 'utf8')).scenarios;
  const entry = scenarios[0];
  const pairing = entry.pairings[0];
  const seat = pairing.allied === 'person' ? 'allied' : 'japanese';
  const begin = { scenario: entry.id, allied: pairing.allied, japanese: pairing.japanese };
  const doorText = readFileSync(`${SITE}door.js`, 'utf8');
  const sleep = (ms) => new Promise((r) => setTimeout(r, ms));

  // ---- the stand-ins ----------------------------------------------------------------------
  class StubWorker {
    constructor(url) {
      this.url = String(url);
      this.terminated = false;
      this.header = null;
      this.calls = [];
      this.messages = [];
      this.dead = false;
      StubWorker.made.push(this);
    }
    postMessage({ id, fn, args }) {
      this.messages.push(fn);
      setTimeout(() => this.handle(id, fn, args), 0);
    }
    terminate() {
      this.terminated = true;
    }
    reply(id, ok) {
      this.onmessage({ data: { id, ok } });
    }
    fail(id, error) {
      this.onmessage({ data: { id, error } });
    }
    handle(id, fn, args) {
      if (this.dead) return this.fail(id, ENDED);
      if (fn === 'begin') {
        this.begun = JSON.parse(args[0]);
        this.header = { format: 'flagplot-game', scenario: this.begun.scenario, seat: this.begun.seat, seed: null };
        if (this.begun.build) this.header.build = this.begun.build;
        return this.reply(id, '');
      }
      if (fn === 'resume') {
        if (args[0].includes('POISON')) return this.fail(id, 'call 1 of the game file is refused: poisoned');
        const lines = args[0].split('\n').filter(Boolean);
        this.resumed = args[0];
        this.header = JSON.parse(lines[0]);
        this.calls = lines.slice(1);
        return this.reply(id, '');
      }
      if (fn === 'tools') return this.reply(id, '{"tools":[{"name":"get_briefing"}]}');
      if (fn === 'game_file') return this.reply(id, `${[JSON.stringify(this.header), ...this.calls].join('\n')}\n`);
      if (fn === 'call') {
        if (args[0] === 'trap') {
          this.dead = true;
          return this.fail(id, ENDED);
        }
        if (!READS.includes(args[0])) this.calls.push(JSON.stringify({ tool: args[0], arguments: JSON.parse(args[1]) }));
        return this.reply(id, '{"ok":1}');
      }
      return this.fail(id, 'not a message of the door');
    }
  }
  StubWorker.made = [];

  const clone = (v) => (v === undefined ? v : structuredClone(v));
  const storage = (map) => ({
    getItem: (k) => (map.has(k) ? map.get(k) : null),
    setItem: (k, v) => map.set(k, String(v)),
    removeItem: (k) => map.delete(k),
    key: (i) => [...map.keys()][i] ?? null,
    get length() {
      return map.size;
    },
  });

  // One browser: its database, its locks, the site's storage, and what the host answers.
  function profile() {
    return {
      dbs: new Map(),
      locks: new Map(),
      local: new Map(),
      opened: [],
      created: [],
      puts: [],
      persisted: 0,
      delay: 6,
      refuseDb: false,
      failWrites: false,
      list: { mode: 'list', body: null },
      folders: new Map(),
      redirected: [],
    };
  }
  function listBody(p, entries) {
    return { version: 1, days: 7, newest: entries.newest, builds: entries.builds, gone: [] };
  }
  function listed(engine, extra = {}) {
    return { engine, engine_sha256: engine.repeat(4), first_date: '2026-11-20T09:00:00Z', first_commit: `${engine.slice(0, 2)}c0ffee`.padEnd(40, '0'), page_date: '2026-11-20T09:00:00Z', page_commit: 'f'.repeat(40), ...extra };
  }
  function fakeIdb(p) {
    return {
      open(name, version) {
        const req = {};
        setTimeout(() => {
          p.opened.push([name, version]);
          if (p.refuseDb) {
            req.error = new Error('the browser refuses');
            return req.onerror?.();
          }
          let db = p.dbs.get(name);
          const first = !db;
          if (first) {
            db = { stores: new Map(), keyPaths: new Map() };
            p.dbs.set(name, db);
          }
          req.result = {
            objectStoreNames: { contains: (n) => db.stores.has(n) },
            createObjectStore: (n, o) => {
              p.created.push([n, o]);
              db.stores.set(n, new Map());
              db.keyPaths.set(n, o.keyPath);
              return {};
            },
            close() {},
            transaction: (n) => transaction(p, db, n),
          };
          if (first) req.onupgradeneeded?.();
          req.onsuccess?.();
        }, 0);
        return req;
      },
    };
  }
  function transaction(p, db, name) {
    const data = db.stores.get(name);
    const tx = { pending: 0, error: null };
    const settle = () => {
      if (tx.pending === 0 && !tx.done) {
        tx.done = true;
        setTimeout(() => (tx.error ? tx.onabort?.() : tx.oncomplete?.()), 0);
      }
    };
    const request = (run, slow) => {
      const req = {};
      tx.pending += 1;
      setTimeout(() => {
        if (!tx.error) run(req);
        if (!tx.error) req.onsuccess?.();
        tx.pending -= 1;
        settle();
      }, slow ? p.delay : 0);
      return req;
    };
    tx.objectStore = () => ({
      get: (k) => request((r) => (r.result = clone(data.get(k))), false),
      getAll: () => request((r) => (r.result = [...data.values()].map(clone)), false),
      put: (v) =>
        request(() => {
          if (p.failWrites) {
            tx.error = new Error('the quota is exceeded');
            return;
          }
          data.set(v[db.keyPaths.get(name)], clone(v));
          p.puts.push(clone(v));
        }, true),
      delete: (k) => request(() => data.delete(k), true),
    });
    // A transaction with no request left ends; one made and not used ends at once.
    setTimeout(settle, 0);
    return tx;
  }
  function fakeLocks(p, owner) {
    return {
      request(name, opts, callback) {
        if (p.locks.has(name) && opts.ifAvailable) return Promise.resolve(callback(null));
        p.locks.set(name, owner);
        return Promise.resolve(callback({ name })).finally(() => p.locks.delete(name));
      },
    };
  }
  function fakeFetch(p) {
    return async (url) => {
      const text = String(url).replace('http://site.test/', '');
      if (text.startsWith('builds.json')) {
        if (p.list.mode === 'down') throw new Error('network');
        if (p.list.mode === 'error') return { ok: false, status: 503 };
        if (p.list.mode === 'none') return { ok: false, status: 404 };
        if (p.list.mode === 'junk') return { ok: true, status: 200, json: async () => ({ not: 'a list' }) };
        return { ok: true, status: 200, json: async () => clone(p.list.body) };
      }
      const m = /^e\/([0-9a-f]{16})\/(.*?)(\?.*)?$/.exec(text);
      const folder = m ? m[1] : null;
      const path = m ? m[2] : text.replace(/\?.*$/, '');
      if (path === 'build.json' && folder && folder !== ENGINE) {
        return { ok: true, status: 200, json: async () => ({ engine: folder, commit: 'e'.repeat(40), date: '2026-11-28T09:00:00Z' }) };
      }
      const file = `${SITE}${path}`;
      return existsSync(file) ? { ok: true, status: 200, json: async () => JSON.parse(readFileSync(file, 'utf8')) } : { ok: false, status: 404 };
    };
  }
  let loads = 0;
  // A window of the browser: its tab's storage and its page's own copy of the door.
  async function open(p, { folder = ENGINE, tab = new Map(), locks = true, db = true } = {}) {
    const win = { p, tab, folder, owner: `window ${++loads}` };
    win.session = storage(tab);
    win.workers = [];
    win.activate = () => {
      globalThis.window = globalThis;
      globalThis.document = { currentScript: { src: `http://site.test/e/${folder}/door.js?v=${build.commit}` } };
      globalThis.Worker = class extends StubWorker {
        constructor(url) {
          super(url);
          win.workers.push(this);
        }
      };
      globalThis.fetch = fakeFetch(p);
      globalThis.sessionStorage = win.session;
      globalThis.localStorage = storage(p.local);
      globalThis.location = { search: '', hash: '', replace: (u) => p.redirected.push(u) };
      const navigator = { storage: { persist: async () => (p.persisted += 1, true) } };
      if (locks) navigator.locks = fakeLocks(p, win.owner);
      Object.defineProperty(globalThis, 'navigator', { value: navigator, configurable: true, writable: true });
      if (db) globalThis.indexedDB = fakeIdb(p);
      else delete globalThis.indexedDB;
    };
    win.activate();
    // Each window has its own copy of the page's script, as a page does (an import would be evaluated once).
    new Function(doorText).call(globalThis);
    const door = globalThis.flagplotDoor;
    win.reach = (path, body) => {
      win.activate();
      return door.reach(path, body);
    };
    win.said = { keeping: [], laying: [], stopped: [] };
    for (const name of Object.keys(win.said)) door.on(name, (d) => win.said[name].push(d));
    win.close = () => {
      for (const [k, v] of p.locks) if (v === win.owner) p.locks.delete(k);
    };
    return win;
  }
  const records = (p) => [...(p.dbs.get('flagplot')?.stores.get('games')?.values() ?? [])];
  const chosenOf = (win) => JSON.parse(win.tab.get('flagplot-chosen') || 'null');
  const call = (win, tool, args = {}) => win.reach('/call', { tool, arguments: args });
  const workersOf = (win) => win.workers;
  const newest = (p, engines) => {
    p.list = { mode: 'list', body: listBody(p, { newest: engines[0].engine, builds: engines }) };
  };

  // ---- 1. a game is begun, kept after each call, and the answer comes after the record (19, 19b) --------
  {
    const p = profile();
    newest(p, [listed(ENGINE)]);
    const w = await open(p);
    check((await w.reach('/begin', begin)).ok === true && workersOf(w).length === 0 && chosenOf(w).name.startsWith('g'), 'door.js: begin makes the game a name and makes no worker');
    const config = await w.reach('/config');
    const made = workersOf(w);
    check(made.length === 1 && config.kept === true && config.home.number === chosenOf(w).name, 'door.js: the game is opened in one worker, when the page asks for it, and is kept; the page keys what it keeps by the game\'s name');
    const first = listed(ENGINE).first_commit;
    check(made[0].begun.build === `${ENGINE}-${first}` && made[0].begun.seat === seat, "door.js: begin's request names the build: the engine's name and the commit that first made it");
    const rec = records(p)[0];
    check(
      records(p).length === 1 && rec.name === config.home.number && rec.engine === ENGINE && rec.build === `${ENGINE}-${first}` && rec.built === '2026-11-20T09:00:00Z' && rec.seat === seat && rec.scenario === entry.id && rec.title === entry.name && rec.day === 1 && rec.calls === 0 && typeof rec.kept === 'string' && rec.file.startsWith('{"format":"flagplot-game"'),
      'the record holds the game file and its name, scenario, seat, day, engine, build, build date, calls and the time kept (ruling 32)',
    );
    check(
      JSON.stringify(p.opened.every((o) => o[0] === 'flagplot' && o[1] === 1)) === 'true' && JSON.stringify(p.created) === JSON.stringify([['games', { keyPath: 'name' }]]),
      'the database is flagplot at version 1, one store keyed by the name, no index (ruling 32)',
    );
    check(p.persisted === 1, 'the page asks the browser to keep its storage, once, when the first game is kept');

    // 19b: the answer is given only after the record holds the file as it stands after the call.
    const puts = p.puts.length;
    const answer = await call(w, 'issue_orders', { orders: [{ unit: 'task_force:1' }] });
    const now = records(p)[0];
    check(answer.ok === 1 && p.puts.length === puts + 1 && now.file.includes('issue_orders') && now.calls === 1, 'door.js: the answer to a kept call is given after the record holds the call (19b)');
    const after = p.puts.length;
    await call(w, 'get_briefing');
    await call(w, 'list_forces');
    check(p.puts.length === after, 'door.js: a read changes no text, and nothing is written for it');
    // A refused call that the module keeps is kept (the stub keeps every call that is not a read).
    await call(w, 'no_such_order');
    check(records(p)[0].calls === 2, 'door.js: a call the game refused is kept as the module gives it');
    // A field a later page added is left as it is, and the day the page reached is kept.
    p.dbs.get('flagplot').stores.get('games').get(rec.name).later = { added: true };
    await call(w, 'issue_orders', { orders: [] });
    await w.reach('/day', { day: 3 });
    await w.reach('/day', { day: 3 });
    const grown = records(p)[0];
    check(grown.later?.added === true && grown.day === 3 && grown.calls === 3, 'a write sets the fields it knows and leaves the others; the page\'s day is kept (ruling 32)');
    check(!JSON.stringify(grown).includes('japanese_truth') && Object.keys(grown).sort().join() === 'allied,build,built,calls,day,engine,file,fresh,japanese,kept,later,name,scenario,seat,title', 'the record holds the game file and what ruling 32 lists, and nothing else (19)');

    // ---- 2. the page is closed and opened: the game is taken up by its file (17) ----
    w.close();
    const again = await open(p, { tab: w.tab });
    const text = records(p)[0].file;
    const laid = await again.reach('/config');
    const second = workersOf(again);
    check(second.length === 1 && second[0].resumed === text && !second[0].messages.includes('begin') && laid.home.number === config.home.number && again.said.laying.length === 1, 'door.js: a reload takes the game up by `resume` of the file kept, and says it is being laid out again');
    await call(again, 'issue_orders', { orders: [{ unit: 'air_group:1' }] });
    check(records(p).length === 1 && records(p)[0].calls === 4 && records(p)[0].file.startsWith(text.trimEnd()), 'door.js: the game goes on from the file taken up, in the same record');

    // ---- 3. a second window is refused, the first plays on (19c) ----
    const other = await open(p, { tab: new Map(again.tab) });
    const refused = await other.reach('/config').then(() => 'given', (e) => e.message);
    check(refused === OPEN_ELSEWHERE && chosenOf(other) === null && workersOf(other).length === 0, 'door.js: a game open in one window is refused in a second in one sentence, and no game is given there (19c)');
    check((await call(again, 'get_briefing')).ok === 1, 'door.js: and the first window plays on');
    const listOne = await other.reach('/kept');
    check((await other.reach('/take', { name: listOne.games[0].name })).refused === OPEN_ELSEWHERE, 'door.js: taking the game up in a window while another plays it is refused in the same sentence');
    check((await other.reach('/remove', { name: listOne.games[0].name })).refused === OPEN_ELSEWHERE && records(p).length === 1, 'door.js: so is removing it');
    again.close();
  }

  // ---- 4. a worker that has stopped; the game is taken up again from its file (ruling 27) ------------------
  {
    const p = profile();
    newest(p, [listed(ENGINE)]);
    const w = await open(p);
    await w.reach('/begin', begin);
    const config = await w.reach('/config');
    await call(w, 'issue_orders', { orders: [{ unit: 'task_force:1' }] });
    const kept = records(p)[0].file;
    const failedCall = await call(w, 'trap');
    check(failedCall.refused === ENDED && w.said.stopped.length === 1 && w.said.stopped[0].kept === true && w.said.stopped[0].words === ENDED, 'door.js: a module that ends gives the fixed sentence, and the page is told once that it can be taken up again');
    const later = await call(w, 'get_briefing');
    check(later.refused === ENDED && workersOf(w).length === 1 && w.said.stopped.length === 1, 'door.js: every later call is the fixed sentence and no worker is made');
    check((await w.reach('/tools').then(() => 'answered', (e) => e.message)) === ENDED && (await w.reach('/config').then(() => 'answered', (e) => e.message)) === ENDED && workersOf(w).length === 1, 'door.js: so is every other path that needs the game, and the game is not begun again');
    check(records(p)[0].file === kept, 'the record holds the game as it stood before the call that failed');
    w.close();
    const again = await open(p, { tab: w.tab });
    await again.reach('/config');
    check(workersOf(again).length === 1 && workersOf(again)[0].resumed === kept, 'door.js: a new page takes the game up from that file, in a new worker');
    // A new game from the screen makes a new name and a new worker; the old record stays in the list.
    await again.reach('/new', {});
    const kept1 = records(p).length;
    await again.reach('/begin', begin);
    const next = await again.reach('/config');
    check(next.home.number !== config.home.number && records(p).length === kept1 + 1 && workersOf(again).length === 2 && workersOf(again)[0].terminated, 'door.js: a new game makes a new name and a new worker, and the game before it stays kept');
    // Beginning again replaces the game: the old record is let go, with the page's keys for it.
    p.local.set(`flagplot-stops--${next.home.number}`, '{}');
    const before = records(p).length;
    await again.reach('/restart', {});
    const restarted = await again.reach('/config');
    check(restarted.home.number !== next.home.number && records(p).length === before && !records(p).some((r) => r.name === next.home.number) && ![...p.local.keys()].some((k) => k.includes(next.home.number)), 'door.js: beginning again replaces the game kept and forgets what the page kept for it');
    again.close();
  }

  // ---- 5. where the browser will not keep it (19e) ---------------------------------------------------------
  for (const [name, options, setup] of [
    ['no lock is given', { locks: false }, () => {}],
    ['the database cannot be opened', {}, (p) => (p.refuseDb = true)],
    ['no database is there', { db: false }, () => {}],
  ]) {
    const p = profile();
    newest(p, [listed(ENGINE)]);
    setup(p);
    const w = await open(p, options);
    await w.reach('/begin', begin);
    const config = await w.reach('/config');
    const answer = await call(w, 'issue_orders', { orders: [] });
    const shelf = await w.reach('/kept');
    check(config.kept === false && answer.ok === 1 && w.said.keeping.length === 1 && /^This game is not being kept: [^.]*\.$/.test(w.said.keeping[0].words) && records(p).length === 0 && shelf.games.length === 0 && shelf.keeping.ok === false, `door.js: where ${name}, the game plays, the page is told once in one sentence that it is not kept, and nothing is kept (19e)`);
  }
  {
    const p = profile();
    newest(p, [listed(ENGINE)]);
    const w = await open(p);
    await w.reach('/begin', begin);
    await w.reach('/config');
    p.failWrites = true;
    const a = await call(w, 'issue_orders', { orders: [] });
    const b = await call(w, 'issue_orders', { orders: [{ unit: 'x' }] });
    check(a.ok === 1 && b.ok === 1 && w.said.keeping.length === 1 && records(p)[0].calls === 0, 'door.js: a write that fails is told once, the game plays on, and no later write is tried');
    w.close();
    const q = profile();
    newest(q, [listed(ENGINE)]);
    const insecure = await open(q, { locks: false });
    check(/not served securely/.test((await insecure.reach('/kept')).keeping.words), 'door.js: where the browser gives no lock the page says why: it is not served securely');
  }

  // ---- 6. the list of games, and where each stands (18, 19f, question 9) -----------------------------------
  {
    const p = profile();
    const replaced = '2026-11-24T10:00:00Z';
    newest(p, [listed(NEWER), listed(ENGINE, { replaced: '2026-11-27T10:00:00Z' }), listed(OTHER, { replaced })]);
    const db = (name, engine, built, extra = {}) => {
      const rec = { name, file: `{"format":"flagplot-game","scenario":"${pairing.file}","seat":"${seat}","build":"${engine}-aa"}\n`, scenario: entry.id, title: entry.name, seat, allied: pairing.allied, japanese: pairing.japanese, day: 4, engine, build: `${engine}-aa`, built, calls: 0, kept: '2026-11-25T08:00:00Z', ...extra };
      if (!p.dbs.has('flagplot')) p.dbs.set('flagplot', { stores: new Map([['games', new Map()]]), keyPaths: new Map([['games', 'name']]) });
      p.dbs.get('flagplot').stores.get('games').set(name, rec);
    };
    db('gHere', ENGINE, '2026-11-20T09:00:00Z');
    db('gOther', OTHER, '2026-11-22T09:00:00Z');
    db('gGone', GONE, '2026-11-18T09:00:00Z');
    const w = await open(p);
    const shelf = await w.reach('/kept');
    const by = Object.fromEntries(shelf.games.map((g) => [g.name, g]));
    check(shelf.games.length === 3 && shelf.keeping.ok === true && /^Build of .*commit [0-9a-f]{8}, engine [0-9a-f]{16}\.$/.test(shelf.build), 'door.js: the games in hand are listed, with the one line that names the build (ruling 45)');
    check(by.gHere.can_take && by.gHere.where === 'here' && /^Begun on the build of \d+ November\. It can be taken up until \d+ December\.$/.test(by.gHere.says), 'a game of this folder\'s engine, once replaced, says the build\'s date and until what date it can be taken up (18)');
    check(by.gOther.can_take && by.gOther.where === 'elsewhere' && /^Begun on the build of 22 November\. It can be taken up until (30 November|1 December)\.$/.test(by.gOther.says), 'a game of another engine the site keeps is listed with its build\'s date and the date it can be taken up until');
    check(!by.gGone.can_take && by.gGone.can_remove && by.gGone.says === 'Begun on the build of 18 November, which is no longer kept. This game cannot be continued.', 'a game whose engine is no longer kept says so in the two sentences of the record, and can be removed (18)');
    // The date is the last day of the player's own that ends within the time the folder is kept (question 9).
    const zones = ['UTC', 'Pacific/Auckland', 'America/Los_Angeles', 'Asia/Kolkata', 'Pacific/Kiritimati', 'Pacific/Pago_Pago'];
    const was = process.env.TZ;
    const bad = [];
    for (const zone of zones) {
      process.env.TZ = zone;
      const listing = await (await open(p)).reach('/kept');
      const until = listing.games.find((g) => g.name === 'gOther').until; // YYYY-MM-DD, the player's own
      const [y, m, d] = until.split('-').map(Number);
      const ends = new Date(y, m - 1, d + 1).getTime();
      const endsNext = new Date(y, m - 1, d + 2).getTime();
      const limit = Date.UTC(2026, 10, 24 + 7 + 1); // the replaced date's UTC day, 7 days on, to its end
      if (!(ends <= limit && endsNext > limit)) bad.push(`${zone}: ${until}`);
    }
    if (was === undefined) delete process.env.TZ;
    else process.env.TZ = was;
    check(bad.length === 0, `the date shown is in the player's own time and never later than the folder lasts (${zones.length} zones${bad.length ? `; not so: ${bad}` : ''})`);

    // Taking up: here, or in the folder of its engine; none where the build is gone.
    const here = await w.reach('/take', { name: 'gHere' });
    check(here.ok === true && chosenOf(w).name === 'gHere', 'door.js: a game of this engine is taken up here (the page reloads)');
    await w.reach('/new', {});
    const away = await w.reach('/take', { name: 'gOther' });
    check(away.go === `http://site.test/e/${OTHER}/` && chosenOf(w).name === 'gOther', 'door.js: a game of another engine the site keeps is taken up in that engine\'s folder, what was chosen going with the tab (18)');
    const there = await open(p, { folder: OTHER, tab: w.tab });
    const played = await there.reach('/config');
    check(workersOf(there).length === 1 && workersOf(there)[0].resumed.includes(`${OTHER}-aa`) && played.home.number === 'gOther', 'door.js: in that folder the game is taken up from its file and plays on there');
    await there.reach('/new', {});
    check((await w.reach('/take', { name: 'gGone' })).refused?.endsWith('This game cannot be continued.') === true, 'door.js: a game whose build is no longer kept is not taken up, anywhere (18)');
    check((await w.reach('/remove', { name: 'gGone' })).ok === true && !records(p).some((r) => r.name === 'gGone'), 'door.js: and it can be removed');

    // A folder that is not the newest, with no game chosen, goes to the top; one with a game chosen stays.
    const old = await open(p, { folder: ENGINE, tab: new Map() });
    old.reach('/config');
    await sleep(60);
    check(p.redirected.length === 1 && p.redirected[0] === 'http://site.test/', 'door.js: a page in a folder that is not the newest, with no game chosen, goes to the top');
    p.redirected.length = 0;
    const playing = await open(p, { folder: ENGINE, tab: new Map([['flagplot-chosen', JSON.stringify({ scenario: entry.id, allied: pairing.allied, japanese: pairing.japanese, name: 'gHere' })]]) });
    await playing.reach('/config');
    check(p.redirected.length === 0, 'door.js: and one with a game chosen stays');
    playing.close();
    // The newest is not sent anywhere.
    const top = await open(p, { folder: NEWER });
    check((await top.reach('/config')).screen === true && p.redirected.length === 0, 'door.js: the newest folder opens the new game screen');
  }

  // ---- 7. the list cannot be fetched, or is not there (19f) ------------------------------------------------
  {
    const p = profile();
    const db = (name, engine) => {
      if (!p.dbs.has('flagplot')) p.dbs.set('flagplot', { stores: new Map([['games', new Map()]]), keyPaths: new Map([['games', 'name']]) });
      p.dbs.get('flagplot').stores.get('games').set(name, { name, file: 'x\n', scenario: entry.id, title: 'T', seat, allied: pairing.allied, japanese: pairing.japanese, day: 2, engine, build: `${engine}-aa`, built: '2026-11-22T09:00:00Z', calls: 0, kept: '2026-11-25T08:00:00Z' });
    };
    db('gHere', ENGINE);
    db('gOther', OTHER);
    for (const mode of ['down', 'error', 'junk']) {
      p.list = { mode, body: null };
      const w = await open(p);
      const by = Object.fromEntries((await w.reach('/kept')).games.map((g) => [g.name, g]));
      check(by.gOther.where === 'out of reach' && by.gOther.can_remove === false && by.gOther.can_take === false && /cannot be reached just now/.test(by.gOther.says), `door.js: with the list not to be fetched (${mode}), a game of another engine is not to be reached just now and cannot be removed (19f)`);
      check(by.gHere.can_take && by.gHere.can_remove, 'door.js: a game of this folder\'s engine is still taken up and removed');
      check((await w.reach('/remove', { name: 'gOther' })).refused !== undefined && records(p).length === 2, `door.js: and a removal asked for is refused (${mode})`);
      check((await w.reach('/config')).screen === true && p.redirected.length === 0, `door.js: where the list is not to be fetched the page judges nothing of its own folder (${mode})`);
    }
    p.list = { mode: 'none', body: null };
    const w = await open(p);
    const by = Object.fromEntries((await w.reach('/kept')).games.map((g) => [g.name, g]));
    check(by.gOther.where === 'gone' && by.gOther.can_remove === true && by.gHere.can_take, 'door.js: with the host saying there is no list, this folder is the only build, and a game of another is not kept (19f)');
    check((await w.reach('/config')).screen === true && p.redirected.length === 0, 'door.js: and the folder plays, with no game sent to the top');
    await w.reach('/begin', begin);
    await w.reach('/config');
    check(workersOf(w)[0].begun.build === `${ENGINE}-${build.commit}`, 'door.js: a folder with no list names the build by its own commit');
  }

  // ---- 8. a game file taken out and put in (19d, ruling 35) ----------------------------------------------
  {
    const p = profile();
    newest(p, [listed(ENGINE), listed(OTHER, { replaced: '2026-11-27T10:00:00Z' })]);
    const w = await open(p);
    await w.reach('/begin', begin);
    await w.reach('/config');
    await call(w, 'issue_orders', { orders: [{ unit: 'task_force:1' }] });
    const out = await w.reach('/file', {});
    const kept = (await w.reach('/file', { name: chosenOf(w).name })).ok;
    check(out.ok.text === kept.text && /^[\w.-]+\.game$/.test(out.ok.name) && JSON.parse(out.ok.text.split('\n')[0]).build === `${ENGINE}-${listed(ENGINE).first_commit}`, 'door.js: the game file is taken out as the module gives it, its header naming the build (ruling 35)');
    await w.reach('/new', {});
    w.close();
    const head = (o) => `${JSON.stringify({ format: 'flagplot-game', scenario: pairing.file, seat, seed: null, ...o })}\n{"tool":"issue_orders","arguments":{}}\n`;
    const key = (id) => `${id}-${'a'.repeat(40)}`;
    const w2 = await open(p);
    check((await w2.reach('/put', { text: head({}) })).refused === 'This game file does not say which build it was begun on, so it cannot be taken up here.' && records(p).length === 1, 'door.js: a game file that names no build is refused (19d)');
    check((await w2.reach('/put', { text: 'not a game file' })).refused === 'That is not a game file.', 'door.js: and one that is not a game file');
    const lost = await w2.reach('/put', { text: head({ build: key(GONE) }) });
    check(lost.refused === 'This game was begun on the build aaaaaaaa, which this site no longer keeps. It cannot be taken up.', 'door.js: a file of an engine the site does not keep is refused in one sentence that names its build (19d)');
    const away = await w2.reach('/put', { text: head({ build: key(OTHER) }) });
    check(away.go === `http://site.test/e/${OTHER}/` && records(p).length === 2 && chosenOf(w2).scenario === entry.id, 'door.js: a file of an engine the site keeps is put in the database and taken up in that engine\'s folder (19d)');
    const there = await open(p, { folder: OTHER, tab: w2.tab });
    await there.reach('/config');
    check(workersOf(there)[0].resumed.includes(OTHER), 'door.js: and plays there from the file put in');
    await there.reach('/new', {});
    there.close();
    const here = await w2.reach('/put', { text: head({ build: key(ENGINE) }) });
    check(here.ok === true && records(p).length === 3, 'door.js: a file of this folder\'s engine is put in and taken up here');
    await w2.reach('/config');
    const fresh = records(p).find((r) => r.name === chosenOf(w2).name);
    check(fresh.fresh === false && workersOf(w2).some((x) => x.resumed?.includes(ENGINE)), 'door.js: and, taken up, is a game kept like another');
    await w2.reach('/new', {});
    w2.close();
    // A file the module refuses is not kept.
    const w3 = await open(p);
    const count = records(p).length;
    await w3.reach('/put', { text: `${head({ build: key(ENGINE) })}POISON\n` });
    const refused = await w3.reach('/config').then(() => 'given', (e) => e.message);
    check(/refused: poisoned/.test(refused) && records(p).length === count && chosenOf(w3) === null, 'door.js: a file put in that the module refuses is not kept, and no game is chosen');
    w3.close();
  }
}
