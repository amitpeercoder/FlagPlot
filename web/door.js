// The worker's door, the page's own (decision 0229, rulings 15, 16, 18 and 32 to 35).
//
// `table/index.html` asks the game through one function, `reach(path, body)`. In the
// browser's build the build script turns one marked line of the page into the script
// tag of this file, and this file answers every path the bridge answers for a person
// against the engine, from the worker that holds the game and from static files that
// lie beside the page, and the paths of kept games (below). It sets `window.flagplotDoor`
// and nothing else.
//
// This file is the page's, and plays: it is given a seat's answers and nothing else.
// It never names the module or the data the worker hands to it; it makes the worker
// and speaks to it in the seven words of the module's door, in the order sent. It is
// the only thing that makes a worker (ruling 24). Every address in it is relative to
// this file, so the folder plays from any host that serves it, or from a folder.
//
// A game is kept (stage 5): its game file, which the module's door gives after every
// call, is written to the browser's IndexedDB before the answer to the call is given to
// the page, and a reload takes it up by `resume`. A game belongs to the engine it was
// begun on (`build.json`, ruling 34) and is taken up only on that engine: here, or in
// its own engine's folder, where the list `builds.json` at the top of the site names it.
// One window plays a game: a Web Lock named by the game is held while it is played.
// Where the browser will not keep a game, it plays on and the page says so, once.
// What was chosen at the new game screen is kept for the tab, so that a reload takes up
// the same game; `/new` forgets it and the screen comes back.
//
// The paths of kept games, beside the bridge's: `/kept` (the games in hand, each with
// the words that tell where it stands), `/take`, `/remove`, `/file` (a game file to be
// taken out), `/put` (one put in), `/day` (the day the page has reached, for the list).

(function () {
  'use strict';

  var HERE = document.currentScript.src;
  // The page names this file with `?v=<its commit>`; every address made here carries it
  // on, so a file put in place in this folder is not met by an older one the browser kept.
  var VERSION = new URL(HERE).search;
  function at(path) { return new URL(path, HERE).href + VERSION; }
  // The top of the site is two folders up from `e/<engine>/` (ruling 34). Served from one's
  // own machine there is no list at that address, and the folder is the only build.
  function topAt(path) { return new URL('../../' + path, HERE).href; }
  var SIDES = ['allied', 'japanese'];
  var SIDE_NAME = { allied: 'Allied', japanese: 'Japanese' };
  var CHOSEN = 'flagplot-chosen';
  // What a player is told when the game's worker has stopped (ruling 27): one fixed
  // sentence, never the engine's own words.
  var STOPPED = 'The game has stopped on an internal error. Begin it again from the new game screen.';
  // The database's shape is fixed for good (ruling 32): old pages go on reading it, so it is
  // never raised; what a later build needs is a new field of the record.
  var DB = 'flagplot', STORE = 'games';
  var LOCK = 'flagplot-game-';
  // The words a player is shown (the record's draft, rulings 32 and 34, question 9).
  var OPEN_ELSEWHERE = 'This game is open in another window.';
  var NOT_KEPT = 'This game is not being kept: the browser will not store it, so closing the page ends the game.';
  var NOT_SECURE = 'This game is not being kept: this page is not served securely, so the browser gives it no lock, and closing the page ends the game.';
  var NOT_NAMED = 'This game is not being kept: this build cannot be named, so closing the page ends the game.';
  var LAYING = 'The game is being laid out again from its first evening. A long game takes a while.';
  var OTHER_BUILD = 'This game was begun on another build and is not played on this one.';

  function getJson(path) {
    return fetch(at(path)).then(function (r) {
      if (!r.ok) throw new Error(path + ' is not there (' + r.status + ')');
      return r.json();
    });
  }

  // ---- what the page listens for: the door says a thing once and the page shows it ----
  var listeners = {}, said = {};
  function on(name, fn) { (listeners[name] = listeners[name] || []).push(fn); if (said[name]) fn(said[name]); }
  function announce(name, detail, remember) {
    if (remember) said[name] = detail;
    (listeners[name] || []).forEach(function (fn) { try { fn(detail); } catch (e) {} });
  }

  // ---- what was chosen, kept for this tab ----
  var chosenHere = null;
  function chosen() {
    if (chosenHere) return chosenHere;
    try { chosenHere = JSON.parse(sessionStorage.getItem(CHOSEN) || 'null'); } catch (e) {}
    return chosenHere;
  }
  function choose(value) {
    chosenHere = value;
    try { if (value) sessionStorage.setItem(CHOSEN, JSON.stringify(value)); else sessionStorage.removeItem(CHOSEN); } catch (e) {}
  }
  // A game's own name: the key of its record, its lock, and what the page keeps for it.
  function newName() {
    return 'g' + Date.now().toString(36) + Math.random().toString(36).slice(2, 6);
  }

  // ---- the list of games the build offers ----
  var listed = null;
  function list() {
    if (!listed) listed = getJson('scenarios.json').then(function (a) { return a.scenarios; });
    return listed;
  }
  function entryOf(id) { return list().then(function (all) { return all.filter(function (e) { return e.id === id; })[0]; }); }
  // A scenario as the screen shows it: no file named.
  function offered(entry) {
    return {
      id: entry.id, name: entry.name, dates: entry.dates || '', days: entry.days, lines: entry.lines || [], sides: entry.sides || {},
      pairings: entry.pairings.map(function (p) { var q = {}; Object.keys(p).forEach(function (k) { if (k !== 'file') q[k] = p[k]; }); return q; })
    };
  }
  function stem(path) { return path.split('/').pop().replace(/\.[^.]*$/, ''); }

  // ---- the build this folder is, and the engines the site keeps (ruling 34) ----
  // `build.json` is this folder's own; `builds.json` at the top is the list. Both are asked for past
  // the browser's cache: nothing rests on a header (ruling 42). A list the host says is not there
  // (404) is told from one that could not be read: where it is not there the folder is the only
  // build; where it could not be read, nothing is judged of the other engines.
  function readBuild() {
    return fetch(at('build.json'), { cache: 'no-store' }).then(function (r) { return r.ok ? r.json() : null; }).then(function (b) {
      return b && /^[0-9a-f]{16}$/.test(b.engine) && typeof b.commit === 'string' && typeof b.date === 'string' ? b : null;
    }).catch(function () { return null; });
  }
  function readList() {
    return fetch(topAt('builds.json'), { cache: 'no-store' }).then(function (r) {
      if (r.status === 404) return { state: 'none' };
      if (!r.ok) return { state: 'unreachable' };
      return r.json().then(function (l) {
        return l && Array.isArray(l.builds) && typeof l.newest === 'string' ? { state: 'list', list: l } : { state: 'unreachable' };
      });
    }).catch(function () { return { state: 'unreachable' }; });
  }
  function listed_(l, engine) {
    if (l.state !== 'list') return null;
    return l.list.builds.filter(function (b) { return b.engine === engine; })[0] || null;
  }
  var environment_ = null;
  function environment() {
    if (!environment_) environment_ = Promise.all([readBuild(), readList()]).then(function (a) {
      var build = a[0], l = a[1], me = null;
      if (build) {
        var entry = listed_(l, build.engine);
        // The build's name is the engine's and the commit that first made it: the list has it,
        // and a folder the list does not hold (one's own machine) is its own first.
        me = { engine: build.engine, commit: build.commit, date: build.date, first: entry ? entry.first_commit : build.commit, built: entry ? entry.first_date : build.date };
        me.name = me.engine + '-' + me.first;
      }
      return { me: me, list: l };
    });
    return environment_;
  }

  // ---- dates, in the player's own time ----
  function dayMonth(date, year) {
    var o = { day: 'numeric', month: 'long' }; if (year) o.year = 'numeric';
    return date.toLocaleDateString('en-GB', o);
  }
  // The last day on which a game of a replaced engine can be taken up: the deploy keeps a replaced
  // folder through the UTC date `days` after the one it was replaced on and removes it at the first
  // merge after that (`scripts/web/layout.py`), so it is there until that day ends in UTC at the
  // least; the date shown is the last day of the player's own that ends by then, and so is never
  // later than the folder lasts.
  function lastDay(replaced, days) {
    var d = new Date(replaced), end = Date.UTC(d.getUTCFullYear(), d.getUTCMonth(), d.getUTCDate() + days + 1), t = new Date(end - 1);
    var day = new Date(t.getFullYear(), t.getMonth(), t.getDate());
    if (new Date(day.getFullYear(), day.getMonth(), day.getDate() + 1).getTime() > end) day = new Date(day.getFullYear(), day.getMonth(), day.getDate() - 1);
    return day;
  }
  function isoDay(day) {
    function two(n) { return (n < 10 ? '0' : '') + n; }
    return day.getFullYear() + '-' + two(day.getMonth() + 1) + '-' + two(day.getDate());
  }

  // ---- the browser's storage (ruling 32): list, read, write, remove, and nothing else ----
  var dbp = null;
  function openDb() {
    if (dbp) return dbp;
    dbp = new Promise(function (resolve, reject) {
      var q;
      try { q = indexedDB.open(DB, 1); } catch (e) { reject(e); return; }
      q.onupgradeneeded = function () { if (!q.result.objectStoreNames.contains(STORE)) q.result.createObjectStore(STORE, { keyPath: 'name' }); };
      q.onsuccess = function () { var db = q.result; db.onversionchange = function () { db.close(); dbp = null; }; resolve(db); };
      q.onerror = function () { reject(q.error || new Error('the database cannot be opened')); };
      q.onblocked = function () { reject(new Error('the database is blocked')); };
    });
    dbp.catch(function () { dbp = null; });
    return dbp;
  }
  function transact(mode, work) {
    return openDb().then(function (db) {
      return new Promise(function (resolve, reject) {
        var t = db.transaction(STORE, mode), result = { value: undefined };
        t.oncomplete = function () { resolve(result.value); };
        t.onerror = t.onabort = function () { reject(t.error || new Error('the browser did not keep it')); };
        work(t.objectStore(STORE), result);
      });
    });
  }
  var store = {
    list: function () { return transact('readonly', function (s, r) { var q = s.getAll(); q.onsuccess = function () { r.value = q.result; }; }); },
    read: function (name) { return transact('readonly', function (s, r) { var q = s.get(name); q.onsuccess = function () { r.value = q.result || null; }; }); },
    // Only the fields given are set: the fields a later page added to the record are left as they are.
    write: function (name, fields) {
      return transact('readwrite', function (s) {
        var q = s.get(name);
        q.onsuccess = function () {
          var rec = q.result || { name: name };
          Object.keys(fields).forEach(function (k) { rec[k] = fields[k]; });
          s.put(rec);
        };
      });
    },
    remove: function (name) { return transact('readwrite', function (s) { s.delete(name); }); }
  };

  // ---- one window plays a game (ruling 32) ----
  function hasLocks() { try { return !!(navigator.locks && typeof navigator.locks.request === 'function'); } catch (e) { return false; } }
  // The lock of a game, held until the page goes or the game is let go: the function that releases it, or null.
  function hold(name) {
    return new Promise(function (resolve) {
      navigator.locks.request(LOCK + name, { ifAvailable: true }, function (lock) {
        if (!lock) { resolve(null); return; }
        return new Promise(function (release) { resolve(release); });
      }).catch(function () { resolve(null); });
    });
  }
  // Whether a game's lock is free, taking it for no longer than the asking.
  function free(name) {
    return navigator.locks.request(LOCK + name, { ifAvailable: true }, function (lock) { return !!lock; }).catch(function () { return false; });
  }
  // The words that say why no game is kept here, or nothing where one can be.
  function unkeepable(env) {
    if (!env.me) return NOT_NAMED;
    if (!hasLocks()) return NOT_SECURE;
    try { if (!indexedDB) return NOT_KEPT; } catch (e) { return NOT_KEPT; }
    return '';
  }
  var asked = false;
  function persistOnce() {
    if (asked) return;
    asked = true;
    // Firefox asks the player's leave in its own words; a browser may still clear what a site keeps.
    try { if (navigator.storage && navigator.storage.persist) navigator.storage.persist().catch(function () {}); } catch (e) {}
  }
  function countCalls(text) { return Math.max(0, text.split('\n').filter(function (l) { return l.trim() !== ''; }).length - 1); }

  // ---- the worker: one game, one seat, one worker ----
  var held = null;     // { seat, ready, config, entry, name, keeping, last, release } of the game in hand
  function Seat() {
    var self = this, worker = new Worker(at('worker.js'), { type: 'module' });
    self.worker = worker; self.waiting = {}; self.next = 0; self.stopped = false; self.onstop = null;
    function stop(words) {
      var first = !self.stopped;
      self.stopped = true;
      Object.keys(self.waiting).forEach(function (id) { self.waiting[id].reject(new Error(words)); });
      self.waiting = {};
      if (first && words === STOPPED && self.onstop) self.onstop();
    }
    worker.onmessage = function (m) {
      var w = self.waiting[m.data.id]; if (!w) return;
      delete self.waiting[m.data.id];
      if (m.data.error !== undefined) {
        w.reject(new Error(m.data.error));
        // The module has ended: the worker answers every later message with this one sentence (ruling 27).
        if (m.data.error === STOPPED) stop(STOPPED);
      } else w.resolve(m.data.ok);
    };
    worker.onerror = function () { stop(STOPPED); };
    worker.onmessageerror = function () { stop(STOPPED); };
    // One message at a time, answered in the order sent: the worker takes them so.
    self.ask = function (fn, args) {
      if (self.stopped) return Promise.reject(new Error(STOPPED));
      return new Promise(function (resolve, reject) {
        var id = ++self.next; self.waiting[id] = { resolve: resolve, reject: reject };
        worker.postMessage({ id: id, fn: fn, args: args || [] });
      });
    };
    self.end = function () { stop(STOPPED); worker.terminate(); };
  }
  // A game let go is kept no further: a write of it still waiting is not made, so none can follow
  // the removal of its record (`/restart`) and leave a record with no game file behind it.
  function endGame() {
    if (held) { held.keeping = false; if (held.seat) { held.seat.onstop = null; held.seat.end(); } if (held.release) held.release(); held = null; }
  }

  // ---- keeping the game in hand (ruling 33) ----
  // Writes are made one after another, so that the record is never older than the answer given.
  // A write that fails ends the keeping of this game, once, and the game plays on.
  function failed(game, words) {
    if (game.keeping) game.keeping = false;
    if (!game.told) { game.told = true; announce('keeping', { words: words || NOT_KEPT }, true); }
  }
  function write(game, fields) {
    game.writing = (game.writing || Promise.resolve()).then(function () {
      if (!game.keeping) return;
      return store.write(game.name, fields).then(function () { persistOnce(); });
    }).catch(function () { failed(game); });
    return game.writing;
  }
  // The game file as it stands is written where its text is not the text last kept.
  function keep(game, text, more) {
    if (!game.keeping || (text === game.last && !more)) return Promise.resolve();
    var fields = { file: text, calls: countCalls(text), kept: new Date().toISOString() };
    if (more) Object.keys(more).forEach(function (k) { fields[k] = more[k]; });
    game.last = text;
    return write(game, fields);
  }

  // The game a kept game is, and what stands against its being taken up where the page is. The record
  // names the engine it was begun on; the list names the engines the site keeps (ruling 34).
  function standing(rec, env) {
    var mine = env.me && rec.engine === env.me.engine, entry = listed_(env.list, rec.engine);
    var built = 'Begun on the build of ' + dayMonth(new Date(rec.built)) + '.';
    var out = { take: false, remove: true, says: built, until: null, where: 'here' };
    if (mine) {
      if (env.list.state === 'list') {
        var own = listed_(env.list, rec.engine);
        if (own && own.replaced) { out.until = lastDay(own.replaced, env.list.list.days || 7); out.says += ' It can be taken up until ' + dayMonth(out.until) + '.'; }
      }
      out.take = true; return out;
    }
    out.where = 'elsewhere';
    if (env.list.state === 'list' && entry) {
      if (entry.replaced) { out.until = lastDay(entry.replaced, env.list.list.days || 7); out.says += ' It can be taken up until ' + dayMonth(out.until) + '.'; }
      out.take = true; return out;
    }
    if (env.list.state === 'unreachable') {
      out.where = 'out of reach'; out.remove = false;
      out.says += ' Its build cannot be reached just now.';
      return out;
    }
    // Not in the list, or no list at all: the build is not kept here.
    out.where = 'gone';
    out.says = 'Begun on the build of ' + dayMonth(new Date(rec.built)) + ', which is no longer kept. This game cannot be continued.';
    return out;
  }
  function describe(rec, env) {
    var s = standing(rec, env);
    var detail = [SIDE_NAME[rec.seat] + ' seat', rec.day != null ? 'day ' + rec.day : null, rec.calls + (rec.calls === 1 ? ' call' : ' calls') + ' kept', dayMonth(new Date(rec.kept)) + ' ' + new Date(rec.kept).toLocaleTimeString('en-GB', { hour: '2-digit', minute: '2-digit' })].filter(Boolean).join(' · ');
    return { name: rec.name, title: rec.title, detail: detail, says: s.says, can_take: s.take, can_remove: s.remove, where: s.where, until: s.until ? isoDay(s.until) : null, kept: rec.kept };
  }
  function buildLine(env) {
    return env.me ? 'Build of ' + dayMonth(new Date(env.me.date), true) + ', commit ' + env.me.commit.slice(0, 8) + ', engine ' + env.me.engine + '.' : '';
  }
  function keptGames() {
    return environment().then(function (env) {
      var why = unkeepable(env), line = buildLine(env);
      if (why) return { games: [], keeping: { ok: false, words: why }, build: line };
      return store.list().then(function (all) {
        all.sort(function (a, b) { return a.kept < b.kept ? 1 : a.kept > b.kept ? -1 : 0; });
        return { games: all.filter(function (r) { return r && r.name && r.file; }).map(function (r) { return describe(r, env); }), keeping: { ok: true }, build: line };
      }, function () { return { games: [], keeping: { ok: false, words: NOT_KEPT }, build: line }; });
    });
  }
  // The page's own keys for a game are forgotten with the game.
  function forgetKeys(name) {
    try {
      var drop = [], re = new RegExp('^flagplot-.*-' + name + '(-|$)');
      for (var i = 0; i < localStorage.length; i++) { var k = localStorage.key(i); if (k && re.test(k)) drop.push(k); }
      drop.forEach(function (k) { localStorage.removeItem(k); });
    } catch (e) {}
  }

  // Opens the game that was chosen, once; a game whose worker has failed is never used again.
  function ensure() {
    var c = chosen();
    if (!c) return Promise.reject(new Error('no game is in hand: choose one on the new game screen'));
    // The game in hand is the one chosen: while it stands it is used, and once its worker has
    // stopped it stays stopped until the player begins again (a new name), never begun anew
    // under him.
    if (held && held.name === c.name) {
      if (held.seat && held.seat.stopped) return Promise.reject(new Error(STOPPED));
      return held.ready;
    }
    endGame();
    // The worker is made once the game's lock is had: a game that another window plays makes none.
    var game = held = { seat: null, name: c.name, entry: null, config: null, ready: null, keeping: false, last: null, release: null, writing: null, told: false, day: null };
    game.ready = Promise.all([environment(), entryOf(c.scenario)]).then(function (a) {
      var env = a[0], entry = a[1];
      game.entry = entry;
      // The lock and the record: a game is kept where the browser gives both, and plays unkept where it does not.
      return claim(game, env, c).then(function (rec) { return { env: env, entry: entry, rec: rec }; });
    }).then(function (a) {
      var env = a.env, entry = a.entry, rec = a.rec;
      game.seat = new Seat();
      game.seat.onstop = function () { announce('stopped', { kept: game.keeping, words: STOPPED }, true); };
      var side = SIDES.filter(function (s) { return c[s] === 'person'; })[0];
      var file = entry.pairings.filter(function (p) { return p.allied === c.allied && p.japanese === c.japanese; })[0].file;
      var directives = (entry.directives || {})[side];
      var start, refusedIt = false;
      if (rec) {
        // A game kept is taken up by playing its calls again, from its first evening (ruling 33).
        announce('laying', { words: LAYING });
        start = game.seat.ask('resume', [rec.file]).catch(function (e) { refusedIt = true; throw e; }).then(function () { return game.seat.ask('game_file'); }).then(function (text) {
          game.last = rec.file; game.day = rec.day;
          return keep(game, text, { fresh: false });
        });
      } else {
        start = game.seat.ask('begin', [JSON.stringify({ scenario: file, seat: side, build: env.me ? env.me.name : null })]).then(function () {
          if (!game.keeping) return;
          return game.seat.ask('game_file').then(function (text) {
            game.last = text; game.day = 1;
            return write(game, { file: text, scenario: entry.id, title: entry.name, seat: side, allied: c.allied, japanese: c.japanese, day: 1, engine: env.me.engine, build: env.me.name, built: env.me.built, calls: countCalls(text), kept: new Date().toISOString(), fresh: false });
          });
        });
      }
      return Promise.all([start, directives ? getJson('directives/' + directives.split('/').pop()) : []]).then(function (b) {
        game.config = {
          seat: side, start: entry.start || '', islands: entry.islands || [], directives: b[1],
          home: { scenario: entry.name, kind: 'engine', agents: [], number: c.name }, kept: game.keeping
        };
        // A rung of the ladder (decision 0237) gives the page its mission, the entry's, unchanged.
        if (entry.mission) game.config.mission = entry.mission;
        // The sizes of a dry run the entry offers, and the seconds each takes (decision 0232, item 22a), unchanged.
        if (entry.dry_run) game.config.dry_run = entry.dry_run;
        return game;
      }).catch(function (e) {
        // A game kept that cannot be taken up (its pin is not the pack's, say) is not offered again
        // at once; a file put in that the module refuses is not kept. Only the module's own refusal
        // of the file removes it: a file of the page's that could not be fetched leaves it listed.
        if (!rec) throw e;
        choose(null);
        if (!rec.fresh || !refusedIt) throw e;
        return store.remove(c.name).then(function () { throw e; }, function () { throw e; });
      });
    }).catch(function (e) {
      if (held === game) { if (game.seat) { game.seat.onstop = null; game.seat.end(); } if (game.release) game.release(); held = null; }
      throw e;
    });
    return game.ready;
  }

  // The lock of the game and its record. Resolves with the record kept, or null where there is none (a
  // new game, or one that is not kept); rejects, with the choice forgotten, where another window plays it.
  function claim(game, env, c) {
    var why = unkeepable(env);
    if (why) { failed(game, why); return Promise.resolve(null); }
    return hold(c.name).then(function (release) {
      if (!release) { choose(null); throw new Error(OPEN_ELSEWHERE); }
      game.release = release;
      return store.read(c.name).then(function (rec) {
        if (rec && rec.engine !== env.me.engine) { choose(null); throw new Error(OTHER_BUILD); }
        game.keeping = true;
        return rec;
      }, function () { game.release = null; release(); failed(game, NOT_KEPT); return null; });
    });
  }

  // ---- the chart: files made when the build was made, for the map of the game in hand ----
  function chart(part) {
    var c = chosen();
    if (!c) return Promise.resolve({ refused: 'no game is in hand: choose one on the new game screen' });
    return entryOf(c.scenario).then(function (entry) {
      return getJson('chart/' + stem(entry.map) + '.json');
    }).then(function (all) {
      return all[part] === undefined || all[part] === null ? (part === 'frame' ? null : { refused: 'this map has no ' + part }) : all[part];
    });
  }

  // ---- taking a game up, taking one out, putting one in (rulings 34 and 35) ----
  function chosenOf(rec) { return { scenario: rec.scenario, allied: rec.allied, japanese: rec.japanese, name: rec.name }; }
  // Where the game is played: here (the page reloads), or in its own engine's folder (the page goes there).
  function goTo(rec, env) {
    if (env.me && rec.engine === env.me.engine) return { ok: true };
    return { go: new URL('../' + rec.engine + '/', HERE).href };
  }
  function take(name) {
    if (typeof name !== 'string' || !name) return Promise.resolve({ refused: 'a game is taken up by its name' });
    return environment().then(function (env) {
      if (unkeepable(env)) return { refused: unkeepable(env) };
      return store.read(name).then(function (rec) {
        if (!rec) return { refused: 'that game is no longer kept' };
        if (!standing(rec, env).take) return { refused: standing(rec, env).says };
        return free(name).then(function (ok) {
          if (!ok) return { refused: OPEN_ELSEWHERE };
          endGame(); choose(chosenOf(rec));
          return goTo(rec, env);
        });
      });
    }).catch(function () { return { refused: NOT_KEPT }; });
  }
  function remove(name) {
    if (typeof name !== 'string' || !name) return Promise.resolve({ refused: 'a game is removed by its name' });
    return environment().then(function (env) {
      if (unkeepable(env)) return { refused: unkeepable(env) };
      return store.read(name).then(function (rec) {
        if (!rec) return { ok: true };
        if (!standing(rec, env).remove) return { refused: 'Its build cannot be reached just now, so the game is not removed.' };
        return free(name).then(function (ok) {
          if (!ok) return { refused: OPEN_ELSEWHERE };
          return store.remove(name).then(function () { forgetKeys(name); return { ok: true }; });
        });
      });
    }).catch(function () { return { refused: NOT_KEPT }; });
  }
  function fileOf(name) {
    function out(rec, text) { return { ok: { text: text, name: (rec ? rec.scenario + '-' + rec.seat + '-' + rec.name : 'game') + '.game' } }; }
    if (name) return store.read(name).then(function (rec) { return rec ? out(rec, rec.file) : { refused: 'that game is no longer kept' }; }).catch(function () { return { refused: NOT_KEPT }; });
    // The game in hand: the file as it stands, from the worker.
    if (!chosen()) return Promise.resolve({ refused: 'no game is in hand: choose one on the new game screen' });
    return ensure().then(function (g) {
      return g.seat.ask('game_file').then(function (text) { return out({ scenario: g.entry.id, seat: g.config.seat, name: g.name }, text); });
    }).catch(function (e) { return { refused: e.message }; });
  }
  // A game file put in. Its header is read for the build it names, and for the scenario and seat that say
  // which game of the list it is; the rest of it is the module's to judge when the game is taken up.
  function put(text) {
    if (typeof text !== 'string' || !text) return Promise.resolve({ refused: 'that is not a game file' });
    var header = null;
    try { header = JSON.parse(text.split('\n')[0]); } catch (e) {}
    if (!header || typeof header !== 'object' || header.format !== 'flagplot-game') return Promise.resolve({ refused: 'That is not a game file.' });
    if (typeof header.build !== 'string') return Promise.resolve({ refused: 'This game file does not say which build it was begun on, so it cannot be taken up here.' });
    var m = /^([0-9a-f]{16})-([0-9a-f]+)$/.exec(header.build);
    if (!m) return Promise.resolve({ refused: 'This game file names a build this site does not know: ' + header.build.slice(0, 60) + '.' });
    return Promise.all([environment(), list()]).then(function (a) {
      var env = a[0], all = a[1], engine = m[1], commit = m[2].slice(0, 8);
      if (unkeepable(env)) return { refused: unkeepable(env) };
      var entry = listed_(env.list, engine), mine = engine === env.me.engine;
      if (!mine && !entry) {
        return { refused: env.list.state === 'unreachable'
          ? 'This game was begun on the build ' + commit + ', which cannot be reached just now.'
          : 'This game was begun on the build ' + commit + ', which this site no longer keeps. It cannot be taken up.' };
      }
      var found = null;
      all.forEach(function (e) { e.pairings.forEach(function (p) { if (p.file === header.scenario && p[header.seat] === 'person') found = { entry: e, pairing: p }; }); });
      if (!found || SIDES.indexOf(header.seat) < 0) return { refused: 'This game file is of a game this build does not offer.' };
      var rec = {
        name: newName(), file: text, scenario: found.entry.id, title: found.entry.name, seat: header.seat,
        allied: found.pairing.allied, japanese: found.pairing.japanese, day: null, engine: engine, build: header.build,
        built: mine ? env.me.built : entry.first_date, calls: countCalls(text), kept: new Date().toISOString(), fresh: true
      };
      return store.write(rec.name, rec).then(function () {
        persistOnce(); endGame(); choose(chosenOf(rec));
        return goTo(rec, env);
      }, function () { return { refused: NOT_KEPT }; });
    }).catch(function (e) { return { refused: e.message || NOT_KEPT }; });
  }

  var NOT_HERE = 'This build plays a person against the engine. Watching a game and playing against an agent are at the table, with the bridge.';

  function reach(path, body) {
    var name = path.split('?')[0];
    switch (name) {
      case '/config':
        if (!chosen()) {
          // A page that finds itself in a folder that is not the newest, with no game chosen, goes to the
          // top (ruling 34); a folder the list does not hold is the only build there is.
          return environment().then(function (env) {
            if (env.me && env.list.state === 'list' && env.list.list.newest !== env.me.engine && listed_(env.list, env.me.engine)) {
              try { location.replace(topAt('') + location.search + location.hash); } catch (e) {}
              return new Promise(function () {});
            }
            return { screen: true };
          });
        }
        return ensure().then(function (g) { return g.config; });
      case '/scenarios':
        return list().then(function (all) { return { scenarios: all.map(offered) }; });
      case '/kept': return keptGames();
      case '/take': return take((body || {}).name);
      case '/remove': return remove((body || {}).name);
      case '/file': return fileOf((body || {}).name);
      case '/put': return put((body || {}).text);
      case '/day':
        if (held && held.keeping && body && Number.isInteger(body.day) && body.day !== held.day) { held.day = body.day; return write(held, { day: body.day }).then(function () { return { ok: true }; }); }
        return Promise.resolve({ ok: true });
      case '/begin':
        return list().then(function (all) {
          var entry = all.filter(function (e) { return e.id === (body || {}).scenario; })[0];
          if (!entry) return { refused: 'no such scenario on the list' };
          var pairing = entry.pairings.filter(function (p) { return SIDES.every(function (s) { return p[s] === body[s]; }); })[0];
          if (!pairing) return { refused: 'that game is not offered for this scenario' };
          endGame();
          choose({ scenario: entry.id, allied: pairing.allied, japanese: pairing.japanese, name: newName() });
          return { ok: true };
        });
      case '/restart':
        if (!chosen()) return Promise.resolve({ refused: 'no game is in hand: choose one on the new game screen' });
        // Beginning again replaces the game kept: the old game is let go, with what the page kept for it.
        var old = chosen();
        endGame();
        choose({ scenario: old.scenario, allied: old.allied, japanese: old.japanese, name: newName() });
        // The window held the game's lock, so no other plays it: the record goes with the page's keys for it.
        return environment().then(function (env) {
          if (unkeepable(env)) return { ok: true };
          return store.remove(old.name).then(function () { forgetKeys(old.name); }, function () {}).then(function () { return { ok: true }; });
        });
      case '/new':
        endGame(); choose(null);
        return Promise.resolve({ ok: true });
      case '/map': return chart('hexes');
      case '/frame': return chart('frame');
      case '/coast': return chart('coast');
      case '/names': return chart('names');
      case '/tools':
        return ensure().then(function (g) { return g.seat.ask('tools'); }).then(function (text) {
          return JSON.parse(text).tools.map(function (t) { return t.name; });
        });
      case '/call':
        if (!body || typeof body.tool !== 'string') return Promise.resolve({ refused: 'a call is {tool, arguments}' });
        if ('side' in body) return Promise.resolve({ refused: 'there is no watcher in this game' });
        return ensure().then(function (g) {
          return g.seat.ask('call', [body.tool, JSON.stringify(body.arguments || {})]).then(function (text) {
            // After every call the game file is asked for, and the record is written where its text has
            // changed; the answer is given to the page only then, so that the screen never shows a game
            // further on than the one kept (ruling 33). Which calls are kept is the module's to say.
            if (!g.keeping) return text;
            return g.seat.ask('game_file').then(function (file) { return keep(g, file); }).then(function () { return text; });
          });
        }).then(function (text) { return JSON.parse(text); })
          // A fault of the door's own use is words of the door's, which may be shown;
          // a worker that has stopped says its one sentence.
          .catch(function (e) { return { refused: e.message }; });
      default:
        return Promise.resolve({ refused: NOT_HERE });
    }
  }

  window.flagplotDoor = { reach: reach, on: on };
})();
