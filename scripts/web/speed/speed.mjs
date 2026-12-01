// The measures of the report of speed (decision 0229, stage 6, ruling 38), run after
// `sh scripts/web/build.sh`, from the top of the repository:
//
//     node scripts/web/speed/speed.mjs SECTION [REPEATS [CASE]]
//
// where CASE, for the section `dry`, is one of day1:small, day1:standard, day1:full, day20:small,
// day20:standard, day20:full.
//
// SECTION is one of: open, begin, days, kept, dry, memory, native, all. Each prints one JSON
// line a figure, with `uptime` before and after the section, since a shared machine's time is
// what it is. REPEATS is how many times each figure is taken (3). No number fails anything.
//
// It serves `target/web/site/` itself (with gzip, as a host would, and at a stated rate where a
// section asks for one), drives the Chrome at CHROME (default: the one in /Applications) headless
// over the DevTools protocol with Node's own WebSocket, and reads the clock inside the page with
// `performance.now()` round a call of the page's own door (`flagplotDoor.reach`), which is the
// path of a click, with the game kept after every call. The module alone is run in the site's own
// worker (`speed.html`), and the native `door` program the build makes is run beside both with the
// same workloads. The clock is outside the game (decision 0100).

import { spawn, execSync } from 'node:child_process';
import { createServer } from 'node:http';
import { createReadStream, existsSync, mkdtempSync, readFileSync, statSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { extname } from 'node:path';
import { fileURLToPath } from 'node:url';
import { gzipSync } from 'node:zlib';

import { endDays, giveOrders, median, quietWeek, dryRun, timed } from './workloads.mjs';

const ROOT = fileURLToPath(new URL('../../../', import.meta.url));
const SITE = `${ROOT}target/web/site/`;
const HERE = fileURLToPath(new URL('.', import.meta.url));
const CHROME = process.env.CHROME || '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome';
const FILE07B = 'data/scenarios/table-rear-bases/07b_slice_submarines.toml';
const TYPES = { '.html': 'text/html', '.js': 'text/javascript', '.mjs': 'text/javascript', '.json': 'application/json', '.wasm': 'application/wasm', '.css': 'text/css' };

const section = process.argv[2] || 'all';
const REPEATS = Number(process.argv[3] || 3);
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
const uptime = () => execSync('uptime').toString().trim().replace(/^.*up /, 'up ');
const out = (obj) => console.log(JSON.stringify(obj));
const spread = (list) => ({ min: Math.min(...list), median: median(list), max: Math.max(...list), n: list.length });
const round = (x) => (typeof x === 'number' ? Math.round(x * 10) / 10 : x);

// ---------------------------------------------------------------------------------- the server

/** Serves the site, the harness files over it, and each file gzipped as a host would; `rate` bytes a second, if given. */
function serve(rate = 0) {
  const gz = new Map();
  const server = createServer((req, res) => {
    let path = decodeURIComponent(req.url.split('?')[0]);
    if (path === '/') path = '/index.html';
    let file = `${SITE}${path}`;
    if (['/speed.html', '/speed-worker.js', '/workloads.mjs'].includes(path)) file = `${HERE}${path}`;
    if (!existsSync(file) || !statSync(file).isFile()) { res.writeHead(404).end(); return; }
    const type = TYPES[extname(file)] || 'application/octet-stream';
    // A validator, as a host sends one, so that the browser's cache (and the compiled module kept with it) is used on a reload.
    const mtime = statSync(file).mtime;
    const etag = `"${statSync(file).size}-${Math.floor(mtime.getTime() / 1000)}"`;
    if (req.headers['if-none-match'] === etag) { res.writeHead(304, { etag, 'cache-control': 'no-cache' }).end(); return; }
    const zip = /\bgzip\b/.test(req.headers['accept-encoding'] || '') && ['.js', '.mjs', '.json', '.wasm', '.html', '.css'].includes(extname(file));
    if (!zip && !rate) { res.writeHead(200, { 'content-type': type, etag, 'last-modified': mtime.toUTCString(), 'cache-control': 'no-cache', 'content-length': statSync(file).size }); createReadStream(file).pipe(res); return; }
    let body = readFileSync(file);
    const headers = { 'content-type': type, etag, 'last-modified': mtime.toUTCString(), 'cache-control': 'no-cache', vary: 'accept-encoding' };
    if (zip) {
      if (!gz.has(file)) gz.set(file, gzipSync(body, { level: 6 }));
      body = gz.get(file);
      headers['content-encoding'] = 'gzip';
    }
    headers['content-length'] = body.length;
    res.writeHead(200, headers);
    if (!rate) { res.end(body); return; }
    // a stated rate: 64 KB at a time, each held for what it takes at that rate
    let at = 0;
    const next = () => {
      if (at >= body.length) { res.end(); return; }
      const chunk = body.subarray(at, at + 65536);
      at += chunk.length;
      res.write(chunk);
      setTimeout(next, (chunk.length / rate) * 1000);
    };
    next();
  });
  return new Promise((resolve) => server.listen(0, '127.0.0.1', () => resolve({ server, base: `http://127.0.0.1:${server.address().port}` })));
}

// ---------------------------------------------------------------------------------- the browser

async function launch() {
  const dir = mkdtempSync(`${tmpdir()}/flagplot-speed-`);
  const child = spawn(CHROME, ['--headless=new', '--remote-debugging-port=0', `--user-data-dir=${dir}`, '--no-first-run', '--no-default-browser-check', '--enable-precise-memory-info', '--js-flags=--expose-gc', 'about:blank'], { stdio: ['ignore', 'ignore', 'pipe'] });
  const wsUrl = await new Promise((resolve, reject) => {
    let text = '';
    child.stderr.on('data', (c) => { text += c; const m = /DevTools listening on (ws:\/\/\S+)/.exec(text); if (m) resolve(m[1]); });
    child.on('exit', () => reject(new Error(`chrome stopped: ${text}`)));
  });
  const ws = new WebSocket(wsUrl);
  await new Promise((r) => (ws.onopen = r));
  let id = 0;
  const waiting = new Map();
  const listeners = [];
  ws.onmessage = (e) => {
    const m = JSON.parse(e.data);
    if (m.id && waiting.has(m.id)) { const [ok, bad] = waiting.get(m.id); waiting.delete(m.id); m.error ? bad(new Error(JSON.stringify(m.error))) : ok(m.result); }
    else for (const l of listeners) l(m);
  };
  const send = (method, params = {}, sessionId) => new Promise((ok, bad0) => { const i = ++id; const bad = (e) => bad0(new Error(method + ": " + e.message)); waiting.set(i, [ok, bad]); ws.send(JSON.stringify({ id: i, method, params, sessionId })); });
  const version = await send('Browser.getVersion');

  async function page() {
    const { targetId } = await send('Target.createTarget', { url: 'about:blank' });
    const { sessionId } = await send('Target.attachToTarget', { targetId, flatten: true });
    const s = (method, params) => send(method, params, sessionId);
    await s('Page.enable');
    await s('Runtime.enable');
    const p = {
      targetId,
      send: s,
      async cache(disabled) { await s('Network.enable'); await s('Network.setCacheDisabled', { cacheDisabled: disabled }); },
      async go(url) {
        const loaded = new Promise((r) => { const l = (m) => { if (m.sessionId === sessionId && m.method === 'Page.loadEventFired') { listeners.splice(listeners.indexOf(l), 1); r(); } }; listeners.push(l); });
        await s('Page.navigate', { url });
        await loaded;
      },
      async eval(expr) {
        const r = await s('Runtime.evaluate', { expression: expr, awaitPromise: true, returnByValue: true });
        if (r.exceptionDetails) throw new Error(`${r.exceptionDetails.text} ${r.exceptionDetails.exception?.description ?? ''}`);
        return r.result.value;
      },
      async close() { await send('Target.closeTarget', { targetId }); },
    };
    return p;
  }
  return { page, version: version.product, close() { ws.close(); child.kill('SIGKILL'); }, dir, pid: child.pid };
}

/** Resident memory, in MB, of every process of the browser started for this run: the sum and the largest. */
function rss(dir) {
  const lines = execSync('ps -axo pid=,rss=,command=').toString().split('\n').filter((l) => l.includes(dir));
  const sizes = lines.map((l) => Number(l.trim().split(/\s+/)[1]) / 1024);
  return { sum: round(sizes.reduce((a, b) => a + b, 0)), largest: round(Math.max(0, ...sizes)), processes: sizes.length };
}

// ---------------------------------------------------------------------------------- the page's door

const PAGE_HELPERS = `
window.R = (path, body) => flagplotDoor.reach(path, body);
window.CALL = async (tool, args) => { const a = await flagplotDoor.reach('/call', { tool, arguments: args }); return a; };
`;

const LIST = JSON.parse(readFileSync(`${SITE}scenarios.json`, 'utf8')).scenarios;
const GAMES = [];
for (const s of LIST) {
  for (const p of s.pairings) {
    const sides = [p.allied, p.japanese].sort();
    if (sides[0] === 'engine' && sides[1] === 'person' && !GAMES.some((g) => g.file === p.file)) GAMES.push({ id: s.id, allied: p.allied, japanese: p.japanese, file: p.file });
  }
}
const GAME07B = GAMES.find((g) => g.file === FILE07B);

/** Opens the page, ready to be driven. */
async function open(browser, base, { cold = false } = {}) {
  const p = await browser.page();
  await p.cache(cold);
  await p.go(`${base}/index.html`);
  await p.eval(PAGE_HELPERS);
  return p;
}

/** The page's door as a `call` the workloads take. */
const pageCall = (p) => async (tool, args) => p.eval(`CALL(${JSON.stringify(tool)}, ${JSON.stringify(args)})`);
/** Milliseconds of one call of the page's door and its answer. */
const begun = (g) => `(async () => { const t = performance.now(); const a = await R('/begin', ${JSON.stringify({ scenario: g.id, allied: g.allied, japanese: g.japanese })}); const c = await R('/config'); return { ms: performance.now() - t, since: performance.now(), ok: a.ok === true && !c.refused }; })()`;

// ---------------------------------------------------------------------------------- the native door

function nativeDoor() {
  const child = spawn(`${ROOT}target/web/door`, [], { stdio: ['pipe', 'pipe', 'inherit'], cwd: ROOT });
  const waiting = [];
  let buffer = '';
  child.stdout.setEncoding('utf8');
  child.stdout.on('data', (chunk) => {
    buffer += chunk;
    let at;
    while ((at = buffer.indexOf('\n')) >= 0) { const line = buffer.slice(0, at); buffer = buffer.slice(at + 1); waiting.shift()?.(JSON.parse(line)); }
  });
  child.stdin.on('error', () => {});
  const ask = (fn, args) => new Promise((resolve) => {
    waiting.push(resolve);
    const list = fn === 'begin' || fn === 'resume' ? [`${ROOT}target/web/pack.json`, ...args] : args;
    child.stdin.write(`${JSON.stringify({ function: fn, args: list })}\n`);
  });
  const call = async (tool, args) => {
    const a = await ask('call', [tool, JSON.stringify(args)]);
    return a.ok === undefined ? { refused: a.error } : JSON.parse(a.ok);
  };
  return { ask, call, close() { child.stdin.end(); } };
}

// ---------------------------------------------------------------------------------- the sections

const sections = {
  // Load time of the page and the module, cold (no cache) and warm, locally unthrottled and at a stated rate.
  async open() {
    for (const [label, rate] of [['local', 0], ['50 Mbit/s', 50e6 / 8], ['20 Mbit/s', 20e6 / 8]]) {
      const { server, base } = await serve(rate);
      for (const g of [GAMES.find((x) => x.id === 'midway'), GAME07B]) {
        for (const cold of [true, false]) {
          const loads = [], opens = [];
          for (let i = 0; i < (rate && rate < 50e6 / 8 ? 1 : REPEATS); i++) {
            // Cold is a browser started with nothing in its cache (a worker does not take the page's switch
            // to leave its cache off); warm is the same files fetched once before in that browser.
            const browser = await launch();
            const p = await browser.page();
            if (!cold) { await p.go(`${base}/index.html`); await p.eval(PAGE_HELPERS); await p.eval(begun(g)); await sleep(200); }
            await p.go(`${base}/index.html`);
            await p.eval(PAGE_HELPERS);
            const load = await p.eval(`(() => { const n = performance.getEntriesByType('navigation')[0]; return n.loadEventEnd; })()`);
            const r = await p.eval(begun(g));
            if (!r.ok) throw new Error('the game did not open');
            loads.push(load); opens.push(r.since);
            browser.close();
          }
          out({ section: 'open', rate: label, game: g.file.split('/').pop(), cache: cold ? 'cold' : 'warm', page_load_ms: spread(loads.map(round)), game_open_ms_since_navigation: spread(opens.map(round)) });
        }
      }
      server.close();
    }
  },

  // The time to begin each game on the list, from a loaded page (module and data in the cache).
  async begin() {
    const { server, base } = await serve();
    const browser = await launch();
    const mod = await open(browser, base);
    for (const g of GAMES) {
      const times = [];
      for (let i = 0; i < REPEATS; i++) {
        const p = await open(browser, base);
        const r = await p.eval(begun(g));
        if (!r.ok) throw new Error(`${g.file} did not begin`);
        times.push(r.ms);
        await p.close();
      }
      out({ section: 'begin', game: g.file.split('/').pop(), seat: g.allied === 'person' ? 'allied' : 'japanese', ms: spread(times.map(round)) });
    }
    await mod.close();
    browser.close();
    server.close();
  },

  // The module alone, the page's door, and the native door: the 39 days and a quiet week.
  async days() {
    const { server, base } = await serve();
    const browser = await launch();
    const rows = { page: [], module: [], native: [] };
    const weeks = { page: [], module: [], native: [] };
    for (let i = 0; i < REPEATS; i++) {
      // the page: a new game of the list, kept after every call as a player's is
      const p = await open(browser, base);
      await p.eval(begun(GAME07B));
      const call = pageCall(p);
      await giveOrders(call, { leave: true });
      rows.page.push(await endDays(call));
      await p.eval(begun(GAME07B));
      await giveOrders(call, { leave: true });
      weeks.page.push(await quietWeek(call));
      await p.close();
      // the module alone, in the site's worker
      const m = await browser.page();
      await m.go(`${base}/speed.html`);
      const w = await m.eval('workloads()');
      rows.module.push(w.days); weeks.module.push(w.week);
      await m.close();
      // the native door
      for (const part of ['days', 'week']) {
        const d = nativeDoor();
        await d.ask('begin', [JSON.stringify({ scenario: FILE07B, seat: 'allied' })]);
        await giveOrders(d.call, { leave: true });
        if (part === 'days') rows.native.push(await endDays(d.call)); else weeks.native.push(await quietWeek(d.call));
        d.close();
      }
    }
    for (const door of ['page', 'module', 'native']) {
      const runs = rows[door];
      const at = (n) => spread(runs.map((r) => r[n - 1]).map(round));
      const late = spread(runs.map((r) => median(r.slice(29))).map(round));
      out({
        section: 'days', door, days_played: runs.map((r) => r.length),
        day1_resolved_ms: at(1), day12_resolved_ms: at(12), days_30_to_39_median_of_each_run_ms: late,
        slowest_day_ms: spread(runs.map((r) => Math.max(...r)).map(round)), slowest_day_number: runs.map((r) => r.indexOf(Math.max(...r)) + 1),
        the_39_days_total_ms: spread(runs.map((r) => r.reduce((a, b) => a + b, 0)).map(round)),
        quiet_week_run7_ms: spread(weeks[door].map((w) => round(w.ms))), quiet_week_days_resolved: weeks[door].map((w) => w.days), quiet_week_calls: weeks[door].map((w) => w.calls),
      });
    }
    browser.close();
    server.close();
  },

  // A kept game taken up after the page is closed and opened again, at days 10, 20 and 39; and with one dry run kept.
  async kept() {
    const { server, base } = await serve();
    const browser = await launch();
    for (const withDry of [false, true]) {
      const by = { 10: [], 20: [], 39: [] };
      const plain = { 10: [], 20: [], 39: [] };
      for (let i = 0; i < REPEATS; i++) {
        let p = await open(browser, base);
        await p.eval(begun(GAME07B));
        let call = pageCall(p);
        await giveOrders(call, { leave: true });
        let played = 0;
        const play = async (to) => { while (played < to - 1) { const a = await call('end_day', {}); if (a.ok === undefined) throw new Error(JSON.stringify(a)); played += 1; } };
        await play(9);
        if (withDry) await dryRun(call, 'standard');
        for (const day of [10, 20, 39]) {
          await play(day);
          // the page is closed and opened again
          const name = await p.eval(`R('/kept').then(function (k) { return k.games[0] ? k.games[0].name : JSON.stringify(k); })`);
          await p.close();
          p = await browser.page();
          await p.cache(false);
          await p.go(`${base}/index.html`);
          await p.eval(PAGE_HELPERS);
          const t0 = await p.eval('performance.now()');
          const r = await p.eval(`(async () => { const t = performance.now(); const k = await R('/kept'); const g = k.games.filter(function (x) { return true; })[0]; const a = await R('/take', { name: ${JSON.stringify(name)} }); const c = await R('/config'); return { take: performance.now() - t, since: performance.now(), a: JSON.stringify(a).slice(0, 80), c: c.refused || null }; })()`);
          if (r.c) throw new Error(`not taken up: ${r.c} ${r.a}`);
          // it stands where it was kept: the clock of the briefing is in the day it was cut at
          const stood = await p.eval(`CALL('get_briefing', { text: false }).then(function (b) { return b.ok ? (b.ok.heading.day) : JSON.stringify(b).slice(0, 100); })`);
          if (stood !== day) throw new Error(`taken up at day ${stood} and not ${day}`);
          (withDry ? by : plain)[day].push({ take_ms: r.take, since_navigation_ms: r.since, open_ms: t0 });
          call = pageCall(p);
        }
        await p.close();
      }
      for (const day of [10, 20, 39]) {
        const list = (withDry ? by : plain)[day];
        out({ section: 'kept', with_one_standard_dry_run_kept: withDry, taken_up_at_day: day, take_ms: spread(list.map((x) => round(x.take_ms))), since_navigation_ms: spread(list.map((x) => round(x.since_navigation_ms))) });
      }
    }
    browser.close();
    server.close();
  },

  // A dry run on the 39 days at each size the list offers, from the evening before day 1 and from day 20 (leave given, 19 days played): the page and the native door.
  async dry() {
    const { server, base } = await serve();
    const browser = await launch();
    for (const [from, played] of [['the evening before day 1', 0], ['day 20', 19]]) {
      for (const size of ['small', 'standard', 'full']) {
        // an optional fourth argument, `day20:standard`, takes one case alone
        if (process.argv[4] && process.argv[4] !== `${played ? 'day20' : 'day1'}:${size}`) continue;
        const r = { page: [], native: [] };
        for (let i = 0; i < REPEATS; i++) {
          const p = await open(browser, base);
          await p.eval(begun(GAME07B));
          const call = pageCall(p);
          await giveOrders(call, { leave: played > 0 });
          if (played) await endDays(call, played);
          r.page.push(await dryRun(call, size));
          await p.close();
          const d = nativeDoor();
          await d.ask('begin', [JSON.stringify({ scenario: FILE07B, seat: 'allied' })]);
          await giveOrders(d.call, { leave: played > 0 });
          if (played) await endDays(d.call, played);
          r.native.push(await dryRun(d.call, size));
          d.close();
        }
        out({ section: 'dry', from, size, page_ms: spread(r.page.map(round)), native_ms: spread(r.native.map(round)), ratio_of_medians: round(median(r.page) / median(r.native)) });
      }
    }
    browser.close();
    server.close();
  },

  // The module's memory, and the browser's (resident, in MB, of every process this run started): loaded, begun, at the end of the 39 days, after a dry run of each size.
  async memory() {
    const { server, base } = await serve();
    for (let i = 0; i < REPEATS; i++) {
      const browser = await launch();
      const row = { section: 'memory', run: i + 1, browser_before_page: rss(browser.dir) };
      const m = await browser.page();
      await m.go(`${base}/speed.html`);
      row.browser_with_blank_page = rss(browser.dir);
      const r = await m.eval('memoryTo39()');
      await sleep(500);
      row.module = r;
      row.browser_at_end_of_39_days = rss(browser.dir);
      row.dry = {};
      for (const size of ['small', 'standard', 'full']) {
        const d = await m.eval(`memoryDry(${JSON.stringify(size)})`);
        await sleep(500);
        row.dry[size] = { ms: round(d.ms), wasm_bytes: d.memory.wasm, browser: rss(browser.dir) };
      }
      out(row);
      browser.close();
    }
    server.close();
  },

  // The native door's own figures for the page's workloads are in `days` and `dry`; this prints the machine.
  async native() {
    out({ section: 'native', note: 'see days and dry' });
  },
};

// ---------------------------------------------------------------------------------- run

const machine = () => ({ cpu: execSync('sysctl -n machdep.cpu.brand_string').toString().trim(), cores: Number(execSync('sysctl -n hw.ncpu').toString()), memory_gb: Math.round(Number(execSync('sysctl -n hw.memsize').toString()) / 2 ** 30), os: execSync('sw_vers -productVersion').toString().trim() });
const todo = section === 'all' ? ['open', 'begin', 'days', 'kept', 'dry', 'memory'] : [section];
{
  const probe = await launch();
  out({ machine: machine(), browser: probe.version, repeats: REPEATS });
  probe.close();
}
for (const name of todo) {
  if (!sections[name]) { console.error(`no section ${name}`); process.exit(1); }
  out({ section: name, start: true, uptime: uptime() });
  const t = performance.now();
  await sections[name]();
  out({ section: name, done: true, seconds: round((performance.now() - t) / 1000), uptime: uptime() });
}
process.exit(0);
