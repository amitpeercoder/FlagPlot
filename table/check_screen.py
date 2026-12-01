#!/usr/bin/env python3
"""A check, by script, of the table's bridge started with no scenario: the new
game screen and the games it begins (decision 0185).

It starts `table/serve.py` with no scenario, reads the list of scenarios,
begins every game the list offers and plays a little of each, plays a person
against an agent through several days with the person's page calls and the
agent's door both made by script, checks that the sides are kept apart, that
an agent's door holds its address across a new game and that a call held when
a game ends is told so, runs `seat_mcp.py` against a door, and then runs
`table/check_watch.py` for the bridge started with a scenario. It needs
`sim-cli` built (`cargo build --release -p sim-cli`) and is run from the top
of the repository:

    python3 table/check_screen.py

It uses ports 8780 to 8785 (`--port` for the first of six). It prints one line
for each thing checked and stops at the first that does not hold. Every
process it starts it stops. Standard library only. It is run by CI,
with `check_watch.py`.
"""

import argparse
import json
import os
import re
import signal
import subprocess
import sys
import tempfile
import threading
import time
import urllib.error
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
SIDES = ("allied", "japanese")
COUNT = {"held": 0}
# What the page calls through /call when it loads and on every refresh (index.html, refresh()).
PAGE_LOAD_CALLS = [
    ("list_forces", {}),
    ("list_bases", {}),
    ("list_contacts", {}),
    ("command_state", {}),
    ("get_briefing", {"text": False}),
    # On every refresh, not in a watched game: what the seat has queued, for SIGNED (showSigned).
    ("queued", {}),
    # Once at load, not on refresh: the day's reports for the stop paper's SINCE (loadSince). Its day is the
    # day just fought at dusk, or the day in hand inside one.
    ("events", {"day": 1}),
]


# What the page asks at load that a seat whose call is held is not answered (not a watcher's read, decision 0182).
NOT_WHILE_HELD = {"queued"}


def check(holds, words):
    if not holds:
        raise AssertionError(words)
    COUNT["held"] += 1
    print("ok  " + words, flush=True)


def page_scripts_parse():
    """Every inline <script> of the page parses: each one's text is written to a temporary file and
    `node --check` is run on it. A syntax error once passed every other check. Then, every `  function NAME(`
    at two spaces' indent in the page's script has a name of its own: a name declared twice in one function
    scope is replaced by the later declaration without an error, and the earlier function is never run (the
    chart's plan was once not drawn for that reason)."""
    import re
    import shutil
    node = shutil.which("node")
    check(node is not None, "node is found, to check that the page's scripts parse")
    with open(os.path.join(HERE, "index.html"), encoding="utf-8") as page:
        text = page.read()
    scripts = [body for attrs, body in re.findall(r"<script([^>]*)>(.*?)</script>", text, re.S)
               if "src=" not in attrs and body.strip()]
    check(scripts, "the page has inline scripts")
    with tempfile.TemporaryDirectory() as folder:
        for number, body in enumerate(scripts, 1):
            path = os.path.join(folder, f"script{number}.js")
            with open(path, "w", encoding="utf-8") as out:
                out.write(body)
            done = subprocess.run([node, "--check", path], capture_output=True, text=True)
            check(done.returncode == 0, f"inline script {number} of the page parses" + ("" if done.returncode == 0 else ": " + done.stderr.strip()))
    # A second declaration of a name in one function scope silently replaces the first, so the earlier
    # one is never called and nothing says so.
    names = [name for body in scripts for name in re.findall(r"^  function (\w+)\(", body, re.M)]
    twice = sorted({name for name in names if names.count(name) > 1})
    check(names and not twice, f"no function at two spaces' indent in the page's script is declared twice ({len(names)} names" + (f"; twice: {', '.join(twice)}" if twice else "") + ")")


def outcomes_said_one_way():
    """Every outcome the page says goes through one function with its kind (decision 0221, stage 0):
    nothing writes the status line but `say`, and every call names a kind the page knows."""
    import re
    with open(os.path.join(HERE, "index.html"), encoding="utf-8") as page:
        text = page.read()
    check("function say(kind, words, home)" in text and "setStatus" not in text,
          "the page says every outcome through say(kind, words), and nothing else writes the status line")
    kinds = set(re.findall(r"\b(\w+): 1", re.search(r"var SAY_KINDS = \{([^}]*)\}", text).group(1)))
    used = set(re.findall(r"\bsay\('(\w+)'", text))
    check(used and used <= kinds, f"every say names a kind of SAY_KINDS ({', '.join(sorted(used))})")


def the_stop_paper():
    """The stop paper (decision 0221, stage 1): one column down the left with a head and a foot that do not
    scroll, its parts in order, the outcomes' line and the controls that run time in its foot; cards and
    forms at the right; the chart's controls at the chart's foot; the tray, the reports panel and the bar
    gone. The page is drawn in a browser and is not run here: these read the page's text."""
    import re
    with open(os.path.join(HERE, "index.html"), encoding="utf-8") as page:
        text = page.read()
    start = text.index('<aside id="stop"')
    column = text[start:text.index("</aside>", start)]
    parts = ['id="sp-head"', 'id="clock"', 'id="clock-state"', 'id="sp-body"', 'id="sp-seats"', "WHY THE CLOCK STOPPED",
             "FOR YOUR DECISION", 'id="sp-since"', 'id="sp-orders"', "YOUR ORDERS", 'id="sp-signed"', "SIGNED", 'id="sp-foot"']
    at = [column.find(p) for p in parts]
    check(all(a >= 0 for a in at) and at == sorted(at),
          "the stop paper holds, in order: the head with the clock and its state, the seats, WHY THE CLOCK STOPPED, FOR YOUR DECISION, SINCE, YOUR ORDERS with SIGNED, the foot")
    foot = column[column.index('id="sp-foot"'):]
    check(all(f'id="{b}"' in foot for b in ("btn-day", "btn-go", "btn-end")) and not any(f'id="{g}"' in column for g in ("status", "btn-intent")),
          "its foot holds the step, Carry on and Read how it ended, and no outcomes' line and no Give an order")
    check(">Next day<" in foot and "'Next pulse'" in text, "the step is named for the game: Next day, or Next pulse where the game is played by pulses")
    css = lambda selector: (re.search(re.escape(selector) + r" \{([^}]*)\}", text) or [None, ""])[1]
    check("flex: none" in css(".sp-head") and "flex: none" in css(".sp-foot") and "overflow-y: auto" in css(".sp-body"),
          "the head and the foot do not scroll; what lies between scrolls as one")
    check("--sp-w: 360px" in text and re.search(r"@media \(min-width: 1440px\) \{[^}]*--sp-w: 400px", text)
          and "@media (max-width: 1099px)" in text and "drawer-open" in text,
          "it is 360 wide, 400 from 1440, and a drawer under 1100")
    check(not any(old in text for old in ('id="plot"', 'class="tray"', 'class="bar"', 'id="btn-in"', "--bar-h", 'id="btn-intent"', 'id="btn-orders"', 'id="pop-orders"',
                                          'id="planchip"', 'id="status"', "$('status')", "#planchip")),
          "the reports panel, the signals tray, the bar at the foot, the in-tray button, Give an order, the Orders menu, the plan chip and the outcomes' line are gone")
    view = text[text.index('<div class="view"'):]
    view = view[:view.index("</div>\n</div>") if "</div>\n</div>" in view else 2000]
    check(all(f'id="{b}"' in view for b in ("btn-plans", "btn-pieces", "btn-labels", "btn-hexes", "btn-view", "btn-lean", "btn-back")) and 'id="btn-above"' not in text
          and "$('btn-view').addEventListener('click', function () { setView(!chartView); });" in text and "'VIEW \\u00b7 ' + (chartView ? '2D' : '3D')" in text
          and "bottom: 16px" in css(".view"),
          "the chart's controls are at its foot: plans, pieces, names, hexes, one button that turns between the table (3D) and the chart from above (2D), and the zoom")
    menus = text[text.index('<div class="menus"'):]
    menus = menus[:menus.index("</div>")]
    check(all(f'id="{b}"' in menus for b in ("btn-staff", "btn-game")) and 'id="btn-orders"' not in menus and 'id="btn-agent"' in text[text.index('id="pop-game"'):],
          "the menus at the top right are Staff and Game, and the agent's seat is under Game")
    check("right: 16px" in css(".order") and "setViewOffset" in text,
          "cards and order forms open at the right, and the chart turns to the middle of what is not covered")
    check("pressed[p.number]" in text and text.count("press('APPROVE PLAN '") == 1 and text.count("press('CANCEL PLAN '") == 1
          and text.index("doc.appendChild(first)") < text.index("doc.appendChild(shown)") and "needSaid[" in text and "taskWords('strong'" in text,
          "the plan's paper gives each plan's APPROVE and CANCEL once, under the plan's line at the top and before the tree, says a need once, and names a task's places")


def orders_and_signed():
    """YOUR ORDERS and SIGNED (decision 0221, stage 2), by the page's text: the orders in force with their empty fact
    and the leave to launch; SIGNED read from `queued` with TAKE BACK through `take_back`; each outcome in its place; the
    drawer open at load, with its chevron and its count, and the two controls that run time in sight with it closed."""
    import re
    with open(os.path.join(HERE, "index.html"), encoding="utf-8") as page:
        text = page.read()
    check("YOUR ORDERS" in text and "'No order in force.'" in text and "i.in_force && !i.parent" in text,
          "YOUR ORDERS lists the orders in force, each a link to its plan's paper, and says \"No order in force.\" when there is none")
    check("'Plans launch: ' + (given ? 'when ready' : 'on my word')" in text and "act('set_leave', { leave: 'launch', given: !given }" in text,
          "it says \"Plans launch: when ready\" or \"on my word\", with the switch that gives and withholds the leave")
    check("api('queued').catch(function () { return null; })" in text and "api('take_back', { queue: one.place.queue, number: one.place.number, as_of: q.as_of })" in text
          and "'TAKE BACK'" in text and "NOT TAKEN BACK" in text,
          "SIGNED is read from queued at each refresh, TAKE BACK withdraws one entry by its place and as_of, and a refusal is said beside the entry")
    check("function canSign() { return !WATCH && !M.over && !playing; }" in text and "if (canSign()) {" in text and "(e.goes_with || [])" in text,
          "TAKE BACK is offered only while the clock is stopped and the seat may sign; what goes with an entry is not a line of its own")
    check("function actsWords(e)" in text and "clock.at === 'dusk' ? ACTS_TONIGHT : a.at === 'pulse' ? ACTS_NOW : ACTS_DUSK" in text,
          "each entry says when it acts in the words of ACTS: at dusk \"Acts at 1800, with tonight's orders\", inside a day \"Acts at once\" or \"Acts at 1800, for the coming day\"")
    check("refusedIn(home, words)" in text and "'NOT SENT'" in text and "act(tool, args, done, home)" in text,
          "a refusal is said as NOT SENT in the form, paper or entry that was signed")
    check("else if (kind === 'confirm') $('game-says')" in text and "else if (kind === 'running')" in text and "'clock-doing'" in text
          and "showPrompt(kind, words)" in text and "else if (kind === 'draft') $('sr')" in text,
          "a confirm is said in the GAME menu, what the clock is doing under the head's state, a pick and the first hint in a prompt by the chart's controls, a draft to the live region")
    check("act(tool, { plan: p.number }, done, row)" in text and "tallied[word]" not in text and "el('h3', '', 'The brief')" not in text,
          "the plan's paper has no tally and no brief: the plan's line is one, the tree is the rest")
    paper = text[text.index("// ---- the plan's paper as one tree ----"):text.index("// ---- the dry run (decisions")]
    check("function paperNode(t, bare)" in paper and "t.kids.forEach(function (k) { n.appendChild(paperNode(k)); })" in paper
          and "function proposedTree(top, said, pr)" in paper and "pr.tree" in paper and "tr.sub_intents" in paper and "s.parent" in paper
          and "st.intents.filter(function (c) { return c.parent === i.number; })" in paper,
          "the plan's paper is one tree: a plan that waits from propose's tree (each task under its parent), a plan in force from command_state's intents under the root")
    css = lambda selector: (re.search(re.escape(selector) + r" \{([^}]*)\}", text) or [None, ""])[1]
    check("border-left: 2px solid" in css(".sheet .doc .node") and "node ptask" in paper,
          "each task is a node with the rule down its left, the brief's own look, nested in its parent's")
    check("'order ' + i.number" not in paper and "'Order ' + top.number" in paper and "PAPER_TASKS[n]" in text,
          "a task is named by what it is, never by its number; the root keeps the player's own order number")
    check(paper.count("sm.textContent = 'WHY'") == 1 and "'WEIGHED'" in paper and "'CHOSE'" in paper and "'HOLDS IT BACK'" in paper and "paperArcsDraw()" in paper and "mouseenter" in paper,
          "each task has one fold, WHY, with what was weighed, what was chosen and what holds it back, and its search arc is drawn on the chart while the fold is open or the task is hovered")
    last = text.index("if (working) doc.appendChild(working);")
    check("fold('THE STAFF\\'S WORKING IN FULL')" in text and last > text.index("rk = fold('RISK AND TIMING')") and last < text.index("'WITHDRAW THIS ORDER'", last),
          "the staff's working in full is the last fold, closed, before the withdrawal")
    column = text[text.index('<aside id="stop"'):text.index("</aside>", text.index('<aside id="stop"'))]
    check('id="sp-chev"' in column and "The stop paper is closed: open it" in text and "The stop paper is open: close it" in text
          and "' for your decision'" in text and "role=\"img\"" in column,
          "the head has a chevron whose label says the paper is open or closed, and the count of what waits for a decision")
    check("function atStop() { setDrawer(true); focusStop(); }" in text and text.count("atStop();") >= 4 and "function startRun() { setDrawer(false);" in text,
          "the drawer opens at load and at every stop of the clock; the clock's starting closes it")
    check(re.search(r"\.stoppaper \.sp-body, \.stoppaper \.fold \{ display: none; \}", text) and not re.search(r"\.stoppaper \.sp-foot \{ display: none", text)
          and 'id="sp-foot"' in column and 'id="btn-day"' in column and 'id="btn-go"' in column,
          "with the drawer closed the two controls that run time stay in sight under the head: the same buttons of the foot")


def one_order_paper():
    """The one order paper (decision 0221, stage 3), by the page's text: the three forms and the forms inside the cards
    are folded into one paper with the same parts in the same places; it opens in the card's place with a way back, asks before
    Escape tears up a draft with something chosen, lets the chart draw what is drafted while it is open, says NOT SENT line by
    line, takes the hold back where nothing of the order went, and gives an air group's mission and arc as one entry under
    SIGNED. (Tried in a browser, not here.)"""
    import re
    with open(os.path.join(HERE, "index.html"), encoding="utf-8") as page:
        text = page.read()
    check('<form class="order gives" id="paper"' in text and not any(f'id="{old}"' in text for old in ("order", "force", "course"))
          and "'airorder'" not in text and "'landorder'" not in text and "function orderForce(" not in text and "function closeForce(" not in text and "function closeOrder(" not in text,
          "one order paper: the forms #order, #force and #course and the forms inside the air group's and the land unit's cards are gone")
    check(text.count("openPaper('force'") == 1 and text.count("openPaper('staff'") == 3 and text.count("openPaper('air'") == 1 and text.count("openPaper('land'") == 1,
          "every way to an order opens the one paper: a force's card, an air group's, a land unit's, and a card's orders you can give (and, for the staff's, the hook of a trial at size, decision 0252 stage 4b, and a contact's two buttons, stage 6)")
    start = text.index('<form class="order gives" id="paper"')
    form = text[start:text.index("</form>", start)]
    parts = ['id="p-head"', 'id="p-title"', 'id="p-the"', "IN WHOSE HANDS", 'id="o-pv"', "THE STAFF'S READING", 'id="p-says"', 'id="p-acts-t"', "SIGN AND SEND", "TEAR UP"]
    at = [form.find(p) for p in parts]
    check(all(a >= 0 for a in at) and at == sorted(at), "the paper's parts are in order: the heading, the order, IN WHOSE HANDS, the staff's reading, what was sent, when it acts, SIGN AND SEND, TEAR UP")
    check('id="o-pv" open' in form and "$('o-pv').open = true" in text and 'id="p-dry"' in form and "OFFERED.trial" in text,
          "the staff's reading is shown open, with DRY RUN where the game has a trial")
    check("function actsText(orders)" in text and "return ACTS_NOW;" in text and "return ACTS_DUSK;" in text and "return ACTS_TONIGHT;" in text and "ACTS_NOW + ': ' + names(now)" in text,
          "ACTS says before signing when the order acts: at dusk with tonight's orders, inside a day at once or at 1800 for the coming day, or each part by itself")
    check("function handsText(d)" in text and "STAFF_HANDS = 'you keep it out of the staff\u2019s plans'" in text and "'The staff\u2019s now. Yours once signed: '" in text,
          "IN WHOSE HANDS says, for a unit, whose it is now and whose it will be once signed, in decision 0216's words")
    check('id="p-back"' in form and "'\u2190 BACK TO '" in text and "from.go()" in text and "from: from" in text,
          "the paper has a way back to the card it was opened from")
    check("function paperAsk(words, yes)" in text and "'KEEP WRITING'" in text and "function tearUpAsking(then, words, back)" in text and "if (!paperChosen())" in text
          and "else if (paper) { if ($('p-says').querySelector('.ask'))" in text and "tearUpAsking(null, null, true)" in text,
          "Escape tears up a draft with nothing chosen, and asks in the paper where something is chosen")
    check("arcDraft && (!$('card').hidden || paper)" in text and "marchDraft && (!$('card').hidden || paper)" in text and "$('card').hidden && !paper &&" in text
          and "else if (!picking && !paper && !playing" in text and "if (draft) ring(draft.v" in text and "force && force.route" in text,
          "the chart draws what is drafted while the paper is open (a course, an arc, a march, the deny circle) and a touch on it opens no card")
    check("function paperLines(lines)" in text and "el('b', '', 'NOT SENT')" in text and "' \\u2014 '" in text and "ORDER_LABEL" in text and "createTextNode('sent.')" in text,
          "a refusal keeps the paper open and says NOT SENT line by line: \"Speed: sent.\" and \"Course: NOT SENT\" with the engine's reason")
    check("function takeBackHold(p)" in text and "e.command.kind === 'hold'" in text and "api('take_back', { queue: mine.place.queue" in text and "nothing && p.holdSent ? takeBackHold(p)" in text,
          "where nothing of a unit's order went, the hold sent before it is taken back with take_back")
    check("also[arc.place.queue" in text and "x.order.kind === 'set_search_arc' && x.unit === e.unit" in text and "var group = [e].concat(also[" in text,
          "an air group's mission and its search arc, signed together, are one entry under SIGNED, taken back together")
    check(not any(w in text for w in ("BEFORE YOU SIGN", "f-when", "your direct order takes it out of the staff")),
          "the captions before signing are gone: what a unit's order does to whose hands it is in is said as a fact, in IN WHOSE HANDS")


def stops_speak_as_the_staff():
    """The stops of the clock speak as the commander's own staff (decision 0221, stage 2): "we" and "our" for the side, "you"
    only for what is the commander's to do; an aircraft type is said as the cards say it (the maker left off, a Japanese
    type cut after its designation), by the page's text."""
    with open(os.path.join(HERE, "index.html"), encoding="utf-8") as page:
        text = page.read()
    told = text[text.index("var TOLD = {"):text.index("\n", text.index("var TOLD = {"))]
    check("'We are attacked'" in told and "'Our strike is away'" in told and "'Our men are ashore, or fighting'" in told
          and not any(w in told for w in ("You ", "Your ")), "what the clock was stopped for is said as \"we\" and \"our\", never \"you\" for the side")
    check("'We ask your leave.'" in text and "'A plan waits for your leave.'" in text and "'our reinforcements '" in text and "the commander's/g, 'your'" in text,
          "a leave asked or waited for is the commander's own: \"your\"; the side's reinforcements are \"our\"")
    check("function toldHead(t)" in text and "'We have lost '" in text and "' is on fire among her aircraft'" in text and "'Our men are ashore at '" in text
          and "'Our men are fighting at '" in text and "'We have a contact: '" in text and "' bombed'" in text and "events: told.map(" in text,
          "where a slip's own events say which it is, its heading says so (a ship lost or out of action, men ashore or fighting, the contact, the base bombed); the general heading stays for a mix")
    check("function shortType(name)" in text and "' by ' + shortType(seen[1]) + ' aircraft'" in text,
          "an aircraft type in a stop's line is the short designation, not the data's long name")


def cards_show_no_handle():
    """A contact's HOW WE KNOW is said in the table's words, not the engine's raw lines (decision 0221, stage 2), by the
    page's text: its rows are a when and the words, units by name, places linked, and a handle of the form word:number is
    never put on a card (the page is drawn in a browser; the same was read there for every kind of card)."""
    import re
    with open(os.path.join(HERE, "index.html"), encoding="utf-8") as page:
        text = page.read()
    check("howWeKnow(how, " in text and "listOf(how, 'HOW WE KNOW'" not in text and ".replace(/\\bcontact:\\d+/g, 'it')" in text,
          "a contact's HOW WE KNOW is built by howWeKnow, which has no handle of its own: a contact is \"it\"")
    css = (re.search(r"#card \.how \.hrow \.words \{([^}]*)\}", text) or [None, ""])[1]
    check("text-align: left" in css and "#card .how .hrow .when { display: block;" in text,
          "each row is the when on its own small line and the words beneath it, left-aligned, with no figure column")


def the_plan_paper_has_no_rule_caption():
    """The plan's paper (the plan as one tree): no caption at its foot explains how a plan is changed (agreed Nov 19, 2026);
    inside a day it says only when it was worked."""
    with open(os.path.join(HERE, "index.html"), encoding="utf-8") as page:
        text = page.read()
    check("You change a plan by instruction" not in text
          and "if (!WATCH && a[2].inside_day) doc.appendChild(el('div', 'foot', 'Worked now, inside the day; the staff works it again at 1800.'));" in text,
          "the plan's paper has no caption explaining how a plan is changed; inside a day its foot says when it was worked")


def the_trail_holds_no_duplicate():
    """The trail of cards (decision 0221, stage 2), by the page's text: a card is the thing it shows by its handle; opening the
    card of the thing already shown changes nothing in the trail; the trail never holds one thing twice running; stepping
    replaces the card; a link from the stop paper starts a new trail. (Tried in a browser, not here.)"""
    with open(os.path.join(HERE, "index.html"), encoding="utf-8") as page:
        text = page.read()
    check("function remember(f, keyOf)" in text and "same = !!key && key === shownKey;" in text
          and "trail[trail.length - 1].key === shownKey" in text,
          "opening the card of the thing whose card is open leaves the trail as it is, and the trail never holds one thing twice running")
    check("while (key && trail.length && trail[trail.length - 1].key === key) trail.pop();" in text,
          "BACK never leads to the thing about to be shown, as after a form closed its card and the thing is touched again")
    check("stepping = true; try { stepStackIn(by); }" in text and "if (!stepping && viaStop && !(same && !$('card').hidden)) trail = [];" in text and "closest('#stop')" in text,
          "stepping through a stack replaces the card without growing the trail, and a link from the stop paper starts a new trail")
    check(all("remember(" + c + ", function" in text for c in ("cardContact", "cardForce", "cardBase", "cardPlace", "cardHex", "cardUnit", "cardEntity", "cardGone")),
          "every way a card opens names the thing it shows")


def the_paper_reads_as_the_order():
    """Decision 0240, stage A: the order paper's head and foot, by the page's text and by the page's own functions run in node.
    Written by the architect before the build; the expected words here are his and are changed by nobody else. (The page as drawn is
    tried in a browser, not here.)

    The parts.
    A1. Inside `<form class="order gives" id="paper"`, in this order: `id="p-back"`, `id="p-head"`, `id="p-title"`, `id="p-the"`,
        `id="p-hands"`, `id="p-limits"`, `id="p-plan"`, `id="o-pv"`, `id="o-dry-says"`, `id="p-says"`, `id="p-foot"`. Inside
        `p-foot`, in this order: `id="p-acts-t"`, `id="p-sign"`, `id="p-dry"`, `id="p-cancel"`. (Stage B moves the reading above
        LIMITS: from then the order of `o-pv`, `o-dry-says`, `p-limits` and `p-plan` is B1's, in `the_face_and_the_fold`, and this
        check holds the rest.)
    A2. Gone from the page's text: `id="p-to"`, `id="p-to-name"`, `id="o-ends"`, `id="o-place"`, `name = 'end'`, `chosen('end')`,
        "you are to:", `<legend>END</legend>`, the labels `<span class="pl">TO</span>`, `<span class="pl">THE ORDER</span>` and
        `<span class="pl">ACTS</span>`, and the heading `<h2>ORDER &middot;`. `id="p-acts"` is gone; `id="p-acts-t"` stays, in the foot.
        (Amended Nov 30, 2026, decision 0252, stage 2: the label THE ORDER is on the paper again, as `<span class="pl" id="p-the-l">THE ORDER</span>`, the
        first child of `p-the` (Q2 of `one_paper_for_every_order`). The page's text still holds no `<span class="pl">THE
        ORDER</span>` without that id, and the rest of A2 stands.)
    A3. The end of a draft is kept in the draft itself: the page's text holds `draft.end = first || 0` in `openDraft`, and every
        place that read the chosen radio reads `draft.ends[draft.end]`.

    The head line: the page's own `headLine(kind)`, cut and run in node.
    A4. headLine('staff') is "ORDER TO THE STAFF \u00b7 DRAFT"; headLine('force'), ('air'), ('land') and ('boat') are each
        "ORDER \u00b7 DRAFT"; headLine('limit') is "CHANGE OF LIMITS \u00b7 DRAFT"; headLine('giveback') is "GIVEN BACK TO THE STAFF
        \u00b7 DRAFT". headLine('landing'), the paper of a landing written under an order in force (decision 0232, step 3, which came
        to main while this stage was built), is "A LANDING OF YOUR PLAN \u00b7 DRAFT", and `openLanding` puts the order's link in its
        heading. `openPaper` sets `$('p-head').textContent = headLine(kind)`.

    The heading: the page's own `draftHeading(e, target)`, cut and run in node with `round` and `cleanName` cut from the page beside
    it, `showHexes` false and `hexMiles` standing in as a function that returns 40. `e` is an entry of `ends(target)`:
    [words, the order's arguments, ...]. `target` is {kind, name, ...}.
    A5. e = ['Hold Placeholder base T', {intent_kind: 'hold', base: 2}], target named "Placeholder base T": "Hold Base T".
    A6. e = ['Keep it supplied', {intent_kind: 'keep_supplied', base: 2}], the same target: "Keep Base T supplied". With a target named
        "Thornwick": "Keep Thornwick supplied".
    A7. e = ['Cover it from the air', {intent_kind: 'cover', base: 2}], target named "Lunga": "Cover Lunga from the air".
    A8. e = ['Seize and hold Guadalcanal', {intent_kind: 'control_island', island: 1}]: "Seize and hold Guadalcanal".
        e = ['Capture Lunga only', {intent_kind: 'take_place', base: 3}]: "Capture Lunga only".
        e = ['Neutralise Rabaul', {intent_kind: 'neutralise', target: 7}]: "Neutralise Rabaul". (Each is the end's own words, cleaned.)
    A9. target = {kind: 'waters', name: 'the waters about 9\u00b026\u2032S 160\u00b002\u2032E'}:
        e = ['Deny these waters, within 80 miles', {intent_kind: 'deny', distance: 2}]: "Deny the waters about 9\u00b026\u2032S
        160\u00b002\u2032E, within 80 miles"; with distance 4: "..., within 160 miles".
        e = ['Patrol these waters with submarines', {intent_kind: 'patrol'}]: "Patrol the waters about 9\u00b026\u2032S
        160\u00b002\u2032E with submarines" (no distance: it is the paper's blank).
        e = ['Operate Task Force 17 from here', {intent_kind: 'operate_carriers', task_force: 17}]: "Operate Task Force 17 from the
        waters about 9\u00b026\u2032S 160\u00b002\u2032E".
        e = ['Station Task Force 44 here', {intent_kind: 'stand_at', task_force: 44}]: "Station Task Force 44 in the waters about
        9\u00b026\u2032S 160\u00b002\u2032E".
        (Amended Dec 1, 2026, decision 0252, stage 6: the last two headings are ended. The card offers a carrier's and a station order once each, and
        the force is a blank of the paper: e = ['Operate carriers from here', {intent_kind: 'operate_carriers'}] gives "Operate
        carriers from the waters about 9\u00b026\u2032S 160\u00b002\u2032E", and e = ['Station a surface force here', {intent_kind:
        'stand_at'}] gives "Station a surface force in the waters about 9\u00b026\u2032S 160\u00b002\u2032E". And two headings are
        new, of an order against a contact, whose target is {kind: 'contact', name: 'the enemy force', q, r}: e = ['DESTROY THIS
        FORCE', {intent_kind: 'destroy_force', search_only: false}] gives "Destroy the enemy force reported at " and the place as
        `hexWords` says it; with search_only true, "Shadow the enemy force reported at " and the place. V3 and V9 of
        `every_order_has_a_paper`.)
    A10. No heading holds the word "Placeholder", "it" as a word by itself, "these waters" or "here".
    A11. In the page's text: `openDraft` sets `$('p-title').textContent = draftHeading(` once; for a unit's paper `openPaper` puts the
        unit's link in the heading, `$('p-title').appendChild(refTo(o.unit, o.name))`; for a change of limits and a give-back the
        heading is the order's own link, `orderLink(`, and "'Change the limits of '" is still in the page.

    The foot.
    A12. `actsText([])` is "" (it was "\u2014"), by the page's own `actsText` run in node as `the_submarines` runs it; the other
        answers of `actsText` are as they were. The page's text holds `$('p-acts-t').hidden = !` so that an empty line takes no room.
    A13. The style sheet holds a rule for `#paper .pfoot` with `position: sticky` and `bottom: 0` and a `background`, inside
        `@media (min-width: 760px)`; outside it `.pfoot` is not sticky.
        (Amended Nov 30, 2026, decision 0252, stage 2: the foot is held at every width, and the rule is Q12's, in `one_paper_for_every_order`, outside any
        `@media`, with `bottom: -14px`.)

    The look.
    A14. `.order`'s width is `min(400px, calc(100% - var(--sp-w) - 48px))`, and `body.papered #prompt` has
        `right: calc(min(400px, 100% - var(--sp-w) - 48px) + 32px)`. Neither holds 360px.
        (Amended Nov 30, 2026, decision 0252, stage 3: both rules stand as written, and are the card's width and the one-column paper's. From 1160 px of
        window the paper is wider by rules of its own and the prompt keeps clear of it another way: T2 and T8 of
        `the_paper_at_three_sizes`.)
    A15. `#paper .pp` has no `border-top`. `#paper .phead` has a `border-bottom` or `#paper #p-title` has one (one rule under the
        heading), and `#paper .pfoot` has a `border-top` (one rule above the foot). No other rule of `#paper` holds "dashed".
        A15a. `#paper fieldset` and `#paper .pv` each have `border-top: 0`: the dashed rule those take from `.order`, which the
        card shares, is not drawn in the paper.
    A16. A number blank of the paper (`#paper input[type=number]`) has `background: transparent`, `border: 0` and a `border-bottom`.
    A17. Each of `o-floor`, `o-interval` and `o-dist` has a `<label for="...">` in the paper, and keeps its `aria-label`.

    What does not change: every statement of `one_order_paper` but its list of parts (restated by A1 and A2), the ACTS words of
    `the_words_and_what_the_papers_say`, and what any order sends. `the_supply_orders_two_numbers`, `the_submarines` and
    `the_island_of_two_places` hold as they are but for the page lines they quote that this stage moves."""
    import re
    print("-- the order paper reads as the order: its head and its foot", flush=True)
    text = page_text()
    start = text.index('<form class="order gives" id="paper"')
    form = text[start:text.index("</form>", start)]
    # A1
    parts = ['id="p-back"', 'id="p-head"', 'id="p-title"', 'id="p-the"', 'id="p-hands"', 'id="p-says"', 'id="p-foot"']
    at = [form.find(p) for p in parts]
    check(all(a >= 0 for a in at) and at == sorted(at), "A1: the paper's parts are in order: the way back, the head line, the heading, the order, in whose hands, what was sent, the foot (the reading and the folds between are B1's)")
    foot = form[form.index('id="p-foot"'):]
    fat = [foot.find(p) for p in ('id="p-acts-t"', 'id="p-sign"', 'id="p-dry"', 'id="p-cancel"')]
    check(all(a >= 0 for a in fat) and fat == sorted(fat), "A1: the foot holds, in order, when the order acts, SIGN AND SEND, DRY RUN and TEAR UP")
    # A2
    gone = ['id="p-to"', 'id="p-to-name"', 'id="o-ends"', 'id="o-place"', "name = 'end'", "chosen('end')", "you are to:", "<legend>END</legend>",
            '<span class="pl">TO</span>', '<span class="pl">THE ORDER</span>', '<span class="pl">ACTS</span>', "<h2>ORDER &middot;", 'id="p-acts"']
    check(not [g for g in gone if g in text] and 'id="p-acts-t"' in foot,
          "A2: the part TO, the list of ends with its radios, the sentence \"you are to:\", the labels TO, THE ORDER and ACTS and the old heading are gone; the line that says when it acts stays, in the foot")
    # A3
    open_draft = cut_function(text, "  function openDraft(best, first) {")
    check("draft.end = first || 0" in open_draft and "draft.ends[draft.end]" in text and "draft.ends[parseInt(" not in text,
          "A3: the end of a draft is kept in the draft, and everything that read the chosen radio reads it there")
    # A4
    head = run_in_node(cut_function(text, "  function headLine(kind) {")
                       + "\nfunction main(ks) { return ks.map(headLine); }", ["staff", "force", "air", "land", "boat", "limit", "giveback", "landing"])
    check(head == ["ORDER TO THE STAFF \u00b7 DRAFT", "ORDER \u00b7 DRAFT", "ORDER \u00b7 DRAFT", "ORDER \u00b7 DRAFT", "ORDER \u00b7 DRAFT",
                   "CHANGE OF LIMITS \u00b7 DRAFT", "GIVEN BACK TO THE STAFF \u00b7 DRAFT", "A LANDING OF YOUR PLAN \u00b7 DRAFT"]
          and "$('p-title').appendChild(orderLink(order))" in cut_function(text, "  function openLanding(order, hex) {"), f"A4: the head line says what the paper is ({head})")
    check("$('p-head').textContent = headLine(kind)" in cut_function(text, "  function openPaper(kind, o) {"), "A4: opening the paper sets the head line")
    # A5 to A10
    waters = "the waters about 9\u00b026\u2032S 160\u00b002\u2032E"
    base_t, thorn, lunga, wt = {"kind": "own", "name": "Placeholder base T"}, {"kind": "own", "name": "Thornwick"}, {"kind": "own", "name": "Lunga"}, {"kind": "waters", "name": waters}
    ct = {"kind": "contact", "name": "the enemy force", "q": 4, "r": -3}
    cases = [
        (["Hold Placeholder base T", {"intent_kind": "hold", "base": 2}], base_t, "Hold Base T"),
        (["Keep it supplied", {"intent_kind": "keep_supplied", "base": 2}], base_t, "Keep Base T supplied"),
        (["Keep it supplied", {"intent_kind": "keep_supplied", "base": 2}], thorn, "Keep Thornwick supplied"),
        (["Cover it from the air", {"intent_kind": "cover", "base": 2}], lunga, "Cover Lunga from the air"),
        (["Seize and hold Guadalcanal", {"intent_kind": "control_island", "island": 1}], lunga, "Seize and hold Guadalcanal"),
        (["Capture Lunga only", {"intent_kind": "take_place", "base": 3}], lunga, "Capture Lunga only"),
        (["Neutralise Rabaul", {"intent_kind": "neutralise", "target": 7}], lunga, "Neutralise Rabaul"),
        (["Deny these waters, within 80 miles", {"intent_kind": "deny", "distance": 2}], wt, "Deny " + waters + ", within 80 miles"),
        (["Deny these waters, within 160 miles", {"intent_kind": "deny", "distance": 4}], wt, "Deny " + waters + ", within 160 miles"),
        (["Patrol these waters with submarines", {"intent_kind": "patrol"}], wt, "Patrol " + waters + " with submarines"),
        (["Operate carriers from here", {"intent_kind": "operate_carriers"}], wt, "Operate carriers from " + waters),
        (["Station a surface force here", {"intent_kind": "stand_at"}], wt, "Station a surface force in " + waters),
        (["DESTROY THIS FORCE", {"intent_kind": "destroy_force", "search_only": False}], ct, "Destroy the enemy force reported at 9\u00b026\u2032S 160\u00b002\u2032E"),
        (["SHADOW IT", {"intent_kind": "destroy_force", "search_only": True}], ct, "Shadow the enemy force reported at 9\u00b026\u2032S 160\u00b002\u2032E"),
    ]
    code = (cut_function(text, "  function cleanName(s)") + "\n" + cut_function(text, "  function round(n)") + "\n" + cut_function(text, "  function hexWords(pl)") + "\nfunction whereIs(pl) { return '9\u00b026\u2032S 160\u00b002\u2032E'; }\n" + cut_function(text, "  function draftHeading(e, target) {")
            + "\nfunction main(cs) { return cs.map(function (c) { return draftHeading(c[0], c[1]); }); }")
    said = run_in_node(code, [[c[0], c[1]] for c in cases])
    for (e, tgt, want), got in zip(cases, said):
        check(got == want, f"A5-A9: {e[1]['intent_kind']} at {tgt['name']} is headed \"{want}\" ({got})")
    check(not [s for s in said if "Placeholder" in s or "these waters" in s or "here" in s or re.search(r"\bit\b", s)],
          "A10: no heading holds \"Placeholder\", \"it\" by itself, \"these waters\" or \"here\"")
    # A11
    check(text.count("$('p-title').textContent = draftHeading(") == 1 and "$('p-title').textContent = draftHeading(" in open_draft,
          "A11: openDraft sets the heading to the end's words once")
    open_paper = cut_function(text, "  function openPaper(kind, o) {")
    check("$('p-title').appendChild(refTo(o.unit, o.name))" in open_paper and "$('p-title').appendChild(orderLink(" in cut_function(text, "  function openLimitPaper(root, key, back) {")
          and "$('p-title').appendChild(orderLink(" in cut_function(text, "  function openGiveBack(i) {") and "'Change the limits of '" in text,
          "A11: a unit's paper is headed by the unit's link, and a change of limits and a give-back by the order's link")
    # A12
    acts = run_in_node(text[text.index("  var ACTS_TONIGHT"):text.index("\n", text.index("  var ACTS_TONIGHT"))] + "\n" + text[text.index("  var INSIDE_KINDS"):text.index("\n", text.index("  var INSIDE_KINDS"))]
                       + "\nvar ORDER_LABEL = { station: 'Station' }; var clock = { at: 'dusk' };\n" + cut_function(text, "function labelOf(o)") + "\n" + cut_function(text, "function actsText(orders)")
                       + "\nfunction main(x) { const o = [{ unit: 'submarine:1', order: { kind: 'station', hex: [1, 1] } }]; const out = [actsText([]), actsText(o)]; clock = { at: '1200' }; out.push(actsText(o)); return out; }", None)
    check(acts == ["", "Acts at 1800, with tonight\u2019s orders", "Acts at 1800, for the coming day"] and "$('p-acts-t').hidden = !" in text,
          f"A12: with nothing chosen the line of when it acts is empty and takes no room, and says what it said otherwise ({acts})")
    # A13 to A16, from the style sheet
    css = re.sub(r"/\*.*?\*/", "", text[text.index("<style"):text.index("</style>")], flags=re.S)
    rules = re.findall(r"([^{}]+)\{([^{}]*)\}", css)
    def decl(sel_has):
        return [(s.strip(), b) for s, b in rules if sel_has(s)]
    # A13 as decision 0252, stage 2, has it (Q12 of `one_paper_for_every_order`): the foot is held at the paper's bottom at every width, so the rule stands outside every @media.
    held = "#paper .pfoot { position: sticky; bottom: -14px; background: var(--paper); margin-bottom: -14px; padding-bottom: 14px; }"
    check(held in css and "@media (min-width: 760px) { #paper .pfoot {" not in css and css[:css.index(held)].count("{") == css[:css.index(held)].count("}"),
          "A13: the foot is held at the paper's bottom at every width: its rule is outside every @media")
    check(re.search(r"\.order \{[^}]*width: min\(400px, calc\(100% - var\(--sp-w\) - 48px\)\)", css) is not None
          and "body.papered #prompt { right: calc(min(400px, 100% - var(--sp-w) - 48px) + 32px); }" in css
          and not any("360px" in b for s, b in rules if s.strip() == ".order") and not any("360px" in b for s, b in rules if "#prompt" in s),
          "A14: the paper and the card are 400 px wide and the prompt lies beside them")
    pp = [b for s, b in rules if s.strip() == "#paper .pp"]
    check(pp and not any("border-top" in b for b in pp), "A15: a part of the paper has no rule above it")
    check(any("border-bottom" in b for s, b in rules if s.strip() in ("#paper .phead", "#paper #p-title")) and any("border-top" in b for s, b in rules if s.strip() == "#paper .pfoot"),
          "A15: one rule under the heading and one above the foot")
    check(not any("dashed" in b for s, b in rules if "#paper" in s), "A15: no rule of the paper is dashed")
    check(all(any("border-top: 0" in b for s, b in rules if s.strip() == sel) for sel in ("#paper fieldset", "#paper .pv")),
          "A15a: the paper draws no rule above a fieldset or above the staff's reading")
    num = [b for s, b in rules if s.strip() == "#paper input[type=number]"]
    check(num and "background: transparent" in num[0] and "border: 0" in num[0] and "border-bottom" in num[0], "A16: a number blank is drawn as a blank, transparent with a rule beneath it")
    for i in ("o-floor", "o-interval", "o-dist"):
        tag = re.search(r'<input type="number" id="%s"[^>]*>' % i, form).group(0)
        check(f'<label class="fl" for="{i}">' in form and "aria-label=" in tag, f"A17: {i} has a label tied to it and keeps its aria-label")


def the_face_and_the_fold():
    """Decision 0240, stage B: what an order needs stands on its face, the staff's reading stands under the order, and the rest is in
    the fold with the risk first. By the page's text and by the page's own functions run in node. Written by the architect before the
    build; the expected words here are his and are changed by nobody else. (The page as drawn is tried in a browser, not here.)

    The parts.
    B1. Inside `<form class="order gives" id="paper"`, in this order: `id="p-back"`, `id="p-head"`, `id="p-title"`, `id="p-the"`,
        `id="p-hands"`, `id="o-pv"`, `id="o-dry-says"`, `id="p-limits"`, `id="p-plan"`, `id="p-says"`, `id="p-foot"`. (This takes the
        place of stage A's A1 for the order of the reading and the folds; A1's foot stands.) Inside `p-the`, `id="p-face"` comes
        after `id="o-supply"` and before `id="p-summary"`.
        (Amended Nov 30, 2026, decision 0252, stage 2: the order of the paper's parts is Q1's, in `one_paper_for_every_order`, and this statement holds
        nothing of it. `p-face` is no longer inside `p-the`: it is the body of the part FORCES, `p-forces`; `p-summary` is in
        `p-does`.)
    B2. Gone from the page's text: `id="o-risk"`, `name="risk"`, `chosen('risk')`, `<legend>RISK</legend>`. The risk of a draft is
        `lim.risk`, and `sentLimits` reads it there.

    The model: five new pure functions inside the limits model (between `var LIMITS_OFFERED` and its end marker), run in node as
    `the_limits_on_the_paper` runs the model, with the names it stands in ("Task Force 17" for task_force:17, "Merrowdale" for ship:1,
    "Saltmere" for base:1, "Thornwick" for base:2, "Lunga" for base:3).
    B3. `faceKeys(kind)`: for 'keep_supplied' it is ['ships', 'source']; for 'patrol' ['submarines']; for 'stand_at' ['risk']; for
        'hold', 'cover', 'deny', 'neutralise', 'operate_carriers', 'take_place', 'control_island' and 'destroy_force' it is [].
        (Amended Nov 28, 2026, decision 0245, rules 4 and 6, E3: the forces lines the kind offers in the order ships, in_place, air groups, land
        units, boats, then the source, and the risk where the fold would otherwise hold it alone; the table is in the check's message.)
        (Amended Nov 30, 2026, decision 0252, stage 1: the risk is never on the face. `faceKeys` is the forces lines the kind offers and its source, in that order,
        and nothing else: for 'stand_at' and 'operate_carriers' it is []; for 'cover' ['air_groups']; for 'destroy_force' ['ships',
        'air_groups']; for 'patrol' ['submarines']; for 'keep_supplied' ['ships', 'source']; for 'deny' and 'neutralise' ['ships',
        'in_place', 'air_groups']; for 'hold', 'take_place' and 'control_island' ['ships', 'air_groups', 'land_units', 'source'];
        for 'written_landing' ['ships', 'land_units', 'source'].)
    B4. `hasFold(kind)`: false for 'patrol' and 'stand_at'; true for each of the other nine kinds of B3.
        (Amended, E3: false exactly where nothing but face keys remain: a patrol, a stand_at, a cover and a destroy_force.)
        (Amended Nov 30, 2026, decision 0252, stage 1: `hasFold` is gone from the page: LIMITS has no fold, and L1 and L3 of `limits_stand_open` hold what
        took its place. This statement holds only that the page's text has no `hasFold`.)
    B5. `missing(kind, lim, 30)` (stage C's floor, given as 30 here), what the order still needs, in the order of the face: for 'keep_supplied' with a new model (`newLim()`)
        it is ['ships', 'source']; with ship 1 named (ships.mode 'only', ships [1]) and no source, ['source']; with source 1 and no
        ship, ['ships']; with a task force named and source 1, []; with ship 1 and source 1, []. With ships.mode 'only' and nothing
        named it still holds 'ships'. For every other kind of B3 with a new model it is [].
        (Amended, E4: for every other kind with a new model it is the forces lines it offers and its source, in the order of the face.)
        (Amended Dec 1, 2026, decision 0252, stage 6: `missing` takes a fourth argument, the force of the draft, and for 'operate_carriers' and
        'stand_at' it gives ['force'] first where that is null: V9 of `every_order_has_a_paper`. For every other kind it is as it
        was whatever the fourth argument.)
    B6. `sourceChoices(kind, bases, place)`, the bases a source may be chosen from, as [number as a string, name]: with bases 1
        "Saltmere", 2 "Thornwick" and 3 "Lunga", for 'keep_supplied' at place 2 it is [['1', 'Saltmere'], ['3', 'Lunga']] (the place
        itself is not offered); for 'hold' at place 2 it is all three, in that order.
    B7. `foldLine(kind, lim)`, the fold's closed line without its label:
        - 'keep_supplied', a new model: "Risk: balanced \u00b7 nothing else set".
        - the same with lim.risk 'press': "Risk: press \u00b7 nothing else set".
        - 'keep_supplied' with ship 1 and source 1 named and nothing else: "Risk: balanced \u00b7 nothing else set"
          (what is on the face is not said in the fold's line).
        - 'hold' with task force 17 named (ships.mode 'only', task_forces [17]) and risk 'press': "Risk: press \u00b7 nothing else set"
          (the ships are on the face now, decision 0245), and with a strike-first of carriers also set "Risk: press \u00b7 Strike first: carriers".
        - 'hold', a new model: "Risk: balanced \u00b7 nothing else set".
        (Amended Nov 28, 2026, E9: "nothing else set" where the line said "the rest the staff\u2019s choice".)
        `limitsLine` itself answers as it did (the plan's paper and the change-of-limits paper use it).
        (Amended Nov 30, 2026, decision 0252, stage 1: the line is the foot's now (L8 of `limits_stand_open`) and `foldLine` keeps its name. Every line above
        stands. Added: where the kind offers no risk and nothing is set the line is "nothing set": 'patrol', a new model, is
        "nothing set". 'stand_at' and 'cover', each a new model, are "Risk: balanced \u00b7 nothing else set"; 'stand_at' with
        lim.risk 'press' is "Risk: press \u00b7 nothing else set".)

    The page.
    B8. `endChanged` sets `lim.ships.mode = 'only'` where the kind is 'keep_supplied', hides the fold where the kind has none
        (`$('p-limits').hidden = !hasFold(kind)`), and `limSummary` says `'LIMITS \u00b7 ' + foldLine(kind, lim)` for a draft.
        (Amended Nov 30, 2026, decision 0252, stage 1: `endChanged` still sets `lim.ships.mode = 'only'` for 'keep_supplied'; it shows LIMITS for every kind
        (`$('p-limits').hidden = false`, with no test of the kind); and `limSummary` says the line in the foot, L8.)
    B9. `drawLimits` draws each key of `faceKeys(kind)` into `p-face` and every other line into `p-limits-body`, the risk first there
        where the kind offers it and it is not on the face. A line is drawn once.
        (Amended Nov 30, 2026, decision 0252, stage 1: every other line goes into `p-limits-body`, the risk first wherever the kind offers it, and on a new
        order to the staff the row of rank last (L6). A line is drawn once.)
    B10. On a supply order's face the ships line is headed "Ships" and the source "From"; neither offers "Leave to the staff",
        "None" or a way back (CLEAR IT). Beside an empty one the paper says "No ship named yet." or "No source named yet."
        (`id="need-ships"`, `id="need-source"`), in the paper's plain ink (not the class `bad` or `notsent`). The page's text holds
        both sentences once.
        (Amended Nov 30, 2026, decision 0252, stage 4a: the two headings and the two sentences stand. The ships are the rows of F3 and not every ship as
        a tick, and the source is rows and not a list that drops down; neither offers "None", "Leave to the staff" or "None named".)
        (Amended Nov 30, 2026, decision 0252, stage 5a: the source's CHOOSE ON THE CHART is no longer in its head with a pick of its own. It is in the
        line's foot, as every line's is (`lim-source-chart`), and opens the slip: K2 and K3 of `choosing_on_the_chart`. `pickSource`,
        `stopSource`, `id="lim-source-pick"` and "Touch the base the supply comes from." are gone from the page.)
    B11. `askPreview` asks nothing while the order needs something: before `api('preview'` it tests `missing(kind, lim, 30).length` (stage C: `supplyFloor()` for the 30), and
        then the reading's place is empty (`$('o-preview').textContent = ''`), `p-sign` and `p-dry` are disabled, and no call is
        made. `signStaff` is not reached with a need unmet.
    B12. The change-of-limits paper draws its lines open in `p-face` and shows no fold (`$('p-limits').hidden = true` in
        `openLimitPaper`); what it sends is as it was.
        (Amended Nov 30, 2026, decision 0252, stage 2: it draws its line where a new order has it (Q9): the forces lines and the source in `p-face`, under
        FORCES, where the forces are what is changed; any other line in `p-limits-body`, under LIMITS, which is then shown
        (`$('p-limits').hidden = group === 'forces'` in `openLimitPaper`). It has no row of rank and no line of limits in the foot.
        What it sends is as it was.)
    B13. A limit refused is still marked at its line, on the face or in the fold, and the fold opened where the line is in it;
        a risk refused is marked at the fold's risk line (`[data-key="risk"]`).
        (Amended Nov 30, 2026, decision 0252, stage 1: there is no fold to open. A limit refused is marked at its line, in `p-face` or in `p-limits-body`,
        and the line is brought into view (`scrollIntoView`); `limitRefused` sets no `.open`. A risk refused is marked at the risk's
        row in `p-limits-body` for every kind.)
        (Amended Nov 30, 2026, decision 0252, stage 2: on the change-of-limits paper too the row is looked for where Q9 draws it: in `p-face` for a forces
        line or the source, in `p-limits-body` for any other.)

    What does not change: what any order sends, key for key (the forces limit of a supply order is the body it was: `limit:
    "forces"`, `ships`, `task_forces`, `source`); the words of every limit line but the two headings of B10; `LIMITS_OFFERED`; the
    reading's own words; YOUR PLAN. The floor still starts at 30: stage C empties it."""
    import re
    print("-- the face and the fold: what an order needs on its face, the reading under the order, the risk first in the fold", flush=True)
    text = page_text()
    start = text.index('<form class="order gives" id="paper"')
    form = text[start:text.index("</form>", start)]
    # B1, as amended on Nov 30, 2026 (decision 0252, stage 2): the order of the parts is Q1's and is held there; here p-face is the body of the part p-forces
    # and p-summary and p-costs are in p-does, none of them inside p-the.
    the = form[form.index('id="p-the"'):form.index('id="p-forces"')]
    forces = form[form.index('id="p-forces"'):form.index('id="p-plan"')]
    does = form[form.index('id="p-does"'):form.index('id="p-hands"')]
    check('id="p-face"' in forces and 'id="p-summary"' in does and 'id="p-costs"' in does and not any(i in the for i in ('id="p-face"', 'id="p-summary"', 'id="p-costs"')),
          "B1: the face of the order, p-face, is the body of the part FORCES, and the summary and the costs are in the part WHAT IT DOES; none is inside THE ORDER")
    # B2
    gone = ['id="o-risk"', 'name="risk"', "chosen('risk')", "<legend>RISK</legend>"]
    check(not [g for g in gone if g in text] and "risk = lim.risk" in cut_function(text, "  function sentLimits(kind) {"),
          "B2: the risk's fieldset and the radios that read it are gone; the risk of a draft is lim.risk and sentLimits reads it there")
    # B3 to B7, and what is sent
    model = text[text.index("  var LIMITS_OFFERED"):text.index("  // ---- end of the limits model ----")]
    for f in ("faceKeys", "missing", "sourceChoices", "foldLine"):
        check(f"  function {f}(" in model and f"\n  }}\n" in cut_function(model, f"  function {f}(") + "\n",
              f"B3 to B7: {f} is inside the limits model and closes with its lone brace")
    code = "".join(cut_function(text, f"  function {h}(") + "\n" for h in ["cleanName", "num", "hexDist", "hexWords"]) + model + r"""
function dateOf() { return ''; } const hexes = [];
function main() {
  M.names['task_force:17'] = 'Task Force 17'; M.names['ship:1'] = 'Merrowdale'; M.names['base:1'] = 'Saltmere'; M.names['base:2'] = 'Thornwick'; M.names['base:3'] = 'Lunga';
  const out = {}, kinds = ['hold', 'cover', 'deny', 'neutralise', 'operate_carriers', 'take_place', 'control_island', 'destroy_force', 'written_landing'];
  out.offered = Object.keys(LIMITS_OFFERED);
  out.face = {}; ['keep_supplied', 'patrol', 'stand_at'].concat(kinds).forEach(k => out.face[k] = faceKeys(k));
  const mk = (ships, tfs, src, mode) => { const l = newLim(); l.ships = { mode: mode || 'only', task_forces: tfs || [], ships: ships || [] }; l.source = src == null ? null : src; return l; };
  out.missing = [missing('keep_supplied', newLim(), 30), missing('keep_supplied', mk([1], [], null), 30), missing('keep_supplied', mk([], [], 1), 30), missing('keep_supplied', mk([], [17], 1), 30),
                 missing('keep_supplied', mk([1], [], 1), 30), missing('keep_supplied', mk([], [], 1, 'only'), 30)];
  out.others = {}; ['patrol', 'stand_at'].concat(kinds).forEach(k => out.others[k] = missing(k, newLim(), 30));
  const keptHold = newLim(); keptHold.targets = { kinds: ['carrier'], waters_first: false }; keptHold.risk = 'press'; keptHold.ships = { mode: 'only', task_forces: [17], ships: [] };
  const bases = [1, 2, 3].map(n => ({ base: { handle: 'base:' + n } }));
  out.sources = [sourceChoices('keep_supplied', bases, 2), sourceChoices('hold', bases, 2)];
  const press = newLim(); press.risk = 'press'; const fixed = newLim(); fixed.ships = { mode: 'only', task_forces: [], ships: [1] }; fixed.source = 1;
  const hp = newLim(); hp.ships = { mode: 'only', task_forces: [17], ships: [] }; hp.risk = 'press';
  out.lines = [foldLine('keep_supplied', newLim()), foldLine('keep_supplied', press), foldLine('keep_supplied', fixed), foldLine('hold', hp), foldLine('hold', newLim()), foldLine('hold', keptHold),
                foldLine('patrol', newLim()), foldLine('stand_at', newLim()), foldLine('stand_at', press), foldLine('cover', newLim())];
  out.limitsLine = limitsLine('hold', newLim());
  out.bodies = [limitBodies('keep_supplied', mk([1], [], 1)), limitBodies('keep_supplied', mk([], [17], 1))];
  return out;
}
"""
    said = run_in_node(code, None)
    faces = {"keep_supplied": ["ships", "source"], "patrol": ["submarines"], "stand_at": [], "hold": ["ships", "air_groups", "land_units", "source"], "cover": ["air_groups"],
             "deny": ["ships", "in_place", "air_groups"], "neutralise": ["ships", "in_place", "air_groups"], "operate_carriers": [], "take_place": ["ships", "air_groups", "land_units", "source"],
             "control_island": ["ships", "air_groups", "land_units", "source"], "destroy_force": ["ships", "air_groups"], "written_landing": ["ships", "land_units", "source"]}
    table = "; ".join(f"{k}: {v}" for k, v in said["face"].items())
    check(sorted(said["offered"]) == sorted(faces) and said["face"] == faces, f"B3: faceKeys of every kind in LIMITS_OFFERED, the forces lines in the order ships, in_place, air_groups, land_units, submarines, then source, and never the risk ({table})")
    check("hasFold" not in text, "B4: hasFold is gone from the page: LIMITS has no fold")
    lines_of = {"patrol": ["submarines"], "stand_at": [], "cover": ["air_groups"], "deny": ["ships", "air_groups"], "neutralise": ["ships", "air_groups"], "operate_carriers": [], "destroy_force": ["ships", "air_groups"],
                "hold": ["ships", "air_groups", "land_units", "source"], "take_place": ["ships", "air_groups", "land_units", "source"], "control_island": ["ships", "air_groups", "land_units", "source"], "written_landing": ["ships", "land_units", "source"]}
    check(said["missing"] == [["ships", "source"], ["source"], ["ships"], [], [], ["ships"]] and said["others"] == lines_of,
          f"B5: what a supply order still needs, in the order of its face, and for every other kind the forces lines it offers and its source, all unanswered in a new model ({said['missing']}, {said['others']})")
    check(said["sources"] == [[["1", "Saltmere"], ["3", "Lunga"]], [["1", "Saltmere"], ["2", "Thornwick"], ["3", "Lunga"]]], f"B6: a supply order's source is not offered its own place ({said['sources']})")
    rest = "nothing else set"
    check(said["lines"] == ["Risk: balanced · " + rest, "Risk: press · " + rest, "Risk: balanced · " + rest, "Risk: press · " + rest, "Risk: balanced · " + rest, "Risk: press · Strike first: carriers",
                            "nothing set", "Risk: balanced · " + rest, "Risk: press · " + rest, "Risk: balanced · " + rest],
          f"B7: the limits' line says the risk first and what is set in LIMITS (or that nothing else is, or \"nothing set\" where the kind has no risk), and not what is on the face ({said['lines']})")
    check(said["limitsLine"] == "Left to the staff in all.", "B7: limitsLine answers as it did, in the new words")
    check(said["bodies"] == [[{"limit": "forces", "task_forces": [], "ships": [1], "source": 1}], [{"limit": "forces", "task_forces": [17], "ships": [], "source": 1}]],
          f"what a supply order sends is the forces limit it was: ships, task forces and source ({said['bodies']})")
    # B8
    end = cut_function(text, "  function endChanged() {")
    summary = cut_function(text, "  function limSummary() {")
    check("if (kind === 'keep_supplied') lim.ships.mode = 'only';" in end and "$('p-limits').hidden = false" in end and "hasFold" not in end and "'Limits · ' + foldLine(kind, lim)" in summary,
          "B8: a supply order's ships are 'use only these' from the start, LIMITS is shown for every kind, and the foot's line is \"Limits · \" and foldLine")
    # B9
    draw = cut_function(text, "  function drawLimits(focusId) {")
    check("faceKeys(kind)" in draw and "$('p-face')" in draw and "$('p-limits-body')" in draw and "onFace.concat(offers(kind, 'risk') ? ['risk'] : [], LINES.filter(" in draw and draw.count("appendChild(row)") == 1
          and "'risk'" not in re.search(r"var LINES = \[[^\]]*\]", text).group(0),
          "B9: drawLimits draws the kind's face keys into p-face and every other line into LIMITS, the risk first wherever the kind offers it, each line once")
    # B10, by rendering the two lines with the page's own functions
    need = cut_function(text, "  function needLine(key, name, kind) {")
    check("Leave to the staff" not in need and "LEFT" not in need and "'None'" not in need and "limBack" not in need and "BACK TO" not in need and "'bad'" not in need and "notsent" not in need
          and "!limCtx && kind === 'keep_supplied' && (key === 'ships' || key === 'source')) return needLine(key, key === 'ships' ? 'Ships' : 'From', kind)" in text,
          "B10: a supply order's ships line is headed Ships and its source From, with no choice of the staff's, no None and no way back to it")
    sline = cut_function(text, "  function sourceLine(name, kind, face) {")
    check(text.count("No ship named yet.") == 1 and text.count("No source named yet.") == 1 and "'need-ships'" in need and "'need-source'" in sline, "B10: the page holds each sentence once, with the ids need-ships and need-source")
    render = "".join(cut_function(text, f"  function {h}(") + "\n" for h in ["cleanName", "num", "limRow", "limHead", "limRadio", "limCheck", "limBack", "toggled", "needLine", "sourceLine", "lineBody", "itemCheck", "handleId", "lineId", "listBys", "lineItems", "itemHex", "aboardHex", "baseAt",
                                                                            "byName", "byNear", "farFrom", "hexDist", "leftWords", "itemFacts", "lineRows", "countWords", "limReading", "limFailed", "countSays", "lineSays", "commas", "shortType"]) + model + r"""
Object.defineProperty(Node.prototype, 'dataset', { get() { return this._ds || (this._ds = {}); } }); Node.prototype.addEventListener = function () {};
function limShips() { return [{ h: 'task_force:17', label: 'Task Force 17', far: 1 }, { h: 'ship:1', label: 'Merrowdale, at Saltmere', far: 2 }]; } function limSupplyShips() { return limShips(); }
function limSet() {} function supplyFloor() { return 30; } function draftForce() { return undefined; } const limCtx = null; const draft = { base: { base: { handle: 'base:2' } } }; function draftPlace() { return { q: 0, r: 0 }; }
function hexWords(pl) { return '(' + pl.q + ', ' + pl.r + ')'; } function airPlace() { return null; } let listLine = {}; const limEnt = {}; function openList() {} function stopSource() {} function say() {} function drawLimits() {} const canvas = { classList: { add() {} } };
let lim, picking = false;
function walk(n, f) { f(n); n.kids.forEach(k => walk(k, f)); }
function main() {
  M.names['ship:1'] = 'Merrowdale'; M.names['base:1'] = 'Saltmere'; M.names['base:2'] = 'Thornwick'; M.names['base:3'] = 'Lunga';
  M.forces = []; M.air = []; M.units = []; M.boats = []; M.bases = [1, 2, 3].map(n => ({ base: { handle: 'base:' + n } }));
  const out = {}, draw = (key, name) => { const row = needLine(key, name, 'keep_supplied'); const ids = []; let rows = [], cls = []; walk(row, n => { if (n.id) ids.push(n.id); if (n.tag === 'label' && n.kids.some(k => k.type === 'checkbox')) rows.push(n.textContent); cls.push(n.className); }); return { text: row.textContent, ids, rows, cls }; };
  lim = newLim(); lim.ships.mode = 'only';
  out.shipsEmpty = draw('ships', 'Ships'); out.sourceEmpty = draw('source', 'From');
  lim.ships.ships = [1]; lim.source = 1;
  out.shipsGiven = draw('ships', 'Ships'); out.sourceGiven = draw('source', 'From');
  return out;
}
"""
    r = run_in_node(render, None)
    se, so = r["shipsEmpty"], r["sourceEmpty"]
    check("Ships" in se["text"] and "No ship named yet." in se["text"] and "need-ships" in se["ids"] and "Task Force 17" in se["text"] and "Merrowdale, at Saltmere" in se["text"]
          and not any(w in se["text"] for w in ("Left to the staff", "None", "CLEAR")) and not any("bad" in c.split() or "notsent" in c.split() for c in se["cls"]),
          f"B10: an empty ships line says Ships, ticks for each ship and force, and \"No ship named yet.\" in plain ink ({se['text']})")
    check("lim-source-chart" in so["ids"] and "CHOOSE ON THE CHART" in so["text"] and "lim-source-chart" in r["sourceGiven"]["ids"] and "lim-ships-chart" in se["ids"] and "lim-source-pick" not in so["ids"]
          and "units: pickUnits" in text and "pickSource" not in text and "Touch the base the supply comes from." not in text,
          "B10 (amended in stage 5a): the source line and the ships line each offer CHOOSE ON THE CHART in their foot (lim-source-chart, lim-ships-chart), and a touch of the chart is handed to pickUnits")
    check("From" in so["text"] and "No source named yet." in so["text"] and "need-source" in so["ids"] and [w.strip() for w in so["rows"]] == ["Lunga", "Saltmere"]
          and not any(w in so["text"] for w in ("Left to the staff", "None", "CLEAR", "Thornwick")),
          f"B10: an empty source line says From, the other bases as rows with a tick and no \"None named\", and \"No source named yet.\" ({so['rows']})")
    check("No ship named yet." not in r["shipsGiven"]["text"] and "need-ships" not in r["shipsGiven"]["ids"] and "No source named yet." not in r["sourceGiven"]["text"] and "need-source" not in r["sourceGiven"]["ids"],
          "B10: once a ship and a source are given, the sentences beside them are gone")
    # B11
    ask = cut_function(text, "  function askPreview() {")
    pre = ask[:ask.index("api('preview'")]
    check("missing(kind, lim, supplyFloor(), draftForce()).length" in pre and "$('o-preview').textContent = ''" in pre and "$('p-sign').disabled = true" in pre and "$('p-dry').disabled = true" in pre and "return;" in pre[pre.index("missing(kind, lim, supplyFloor(), draftForce()).length"):],
          "B11: the staff is not asked while the order needs something: the reading's place is empty, SIGN AND SEND and DRY RUN wait, and no call is made")
    check("missing(limKind(), lim, supplyFloor(), draftForce()).length" in cut_function(text, "  function limAsk() {") and "if (previewNo == null) return;" in cut_function(text, "  function signStaff() {"),
          "B11: a change does not show the staff being asked while a need is unmet, and signing is not reached without a reading")
    # B12
    lp = cut_function(text, "  function openLimitPaper(root, key, back) {")
    check("$('p-limits').hidden = group === 'forces'" in lp and "$('p-limits').open" not in lp and "$('p-face')" in lp and "limitPlan(" not in lp and "limCtx = { root: root, top: top, kind: top.kind, key: key, group: group, keys: keys }" in lp,
          "B12: the change-of-limits paper draws a forces line in p-face and any other line in p-limits-body, which is then shown, and shows no fold; what it sends is as it was")
    # B13
    refused = cut_function(text, "  function limitRefused(key) {")
    check("faceKeys(limKind()).indexOf(key) >= 0" in refused and ".open" not in refused and "scrollIntoView" in refused and "(face ? $('p-face') : $('p-limits-body'))" in refused and "limMarked === key" in draw
          and "limRow('risk', name)" in cut_function(text, "  function riskLine() {"),
          "B13: a limit refused is marked at its line on the face or in LIMITS and brought into view, nothing is opened, and a risk refused at the risk's row in LIMITS")


def every_limit_is_the_commanders():
    """Decision 0245, "Every limit is the commander's to name": no limit starts at "the staff's choice". By the page's text and the page's own
    functions run in node. The statements are E1 to E12; the words are the architect's, from the decision.

    E1. `newLim()` gives ships, air_groups, land_units and submarines a mode that is none of 'only', 'none', 'staff' ('open'), and the
        source is unanswered. The readers of an order in force (`limFromBodies`, `limFromState`, `limPart`, `foldLine` on their output) never
        yield 'open': a kind not bound reads 'staff', a kind in `none_of` reads 'none', units named read 'only'.
    E2. `limitPlan` sends nothing for a line that is 'open' or 'staff', the units for 'only' with units ticked, and the kind in `none_of` for
        'none'; never a kind both named and in `none_of`.
    E3, E4. In B3, B4 and B5 (the table of faceKeys is in the message of B3); here, `missing` for a hold and a deny in each state, and the
        supply order's floor first with "None named" no answer for it.
    E5. A forces line draws its ticks (shown while open), a "None" choice and a "Leave to the staff" choice; chosen, the line says "None" or
        "Left to the staff" with a way back to the ticks (CHOOSE UNITS). Beside an open line the paper says what is not named yet, each
        sentence once in the page.
        (Amended Nov 30, 2026, decision 0252, stage 4a: a forces line no longer draws every unit as a tick. It draws the rows of F3 of
        `choosing_from_a_list`, the count and CHOOSE FROM THE LIST; "None", "Leave to the staff", what is not named yet and CHOOSE
        UNITS are as E5 has them.)
    E6. On `take_place` with no island above it the air groups line offers no "Leave to the staff"; with an order above it, it does.
    E7. The source of a hold, a take and an island starts unanswered, offers the bases and "None named", says "No source named yet." while
        unanswered; "None named" sends no source; CHOOSE ON THE CHART stays.
        (Amended Nov 30, 2026, decision 0252, stage 4a: the source is no longer a list that drops down. Its bases are rows with a tick, of which one may be
        ticked, by F3 and F5 of `choosing_from_a_list`; "None named" is a choice in the line's head, as "None" is on a forces line,
        on every kind but a supply order. What starts unanswered, what is said and what is sent are as E7 has them.)
        (Amended Nov 30, 2026, decision 0252, stage 5a: CHOOSE ON THE CHART stays, in the line's foot beside CHOOSE FROM THE LIST, as on every line: K2.)
    E8. A landing (`landingLim`) and a paper opened under an order above it: every line starts "As the order above", nothing is missing,
        nothing is sent for a line left so, and `landingLim` never sends `none_of`.
        (Amended Nov 30, 2026, decision 0252, stage 4b: a landing's Ships and forces and its Land units have no choice "Use only these" and draw no unit
        until one is named: each takes the form of G4 of `every_line_that_names_a_unit`, and naming a unit is what narrows the
        line. Every line still starts "As the order above", nothing is missing, and what is sent is as E8 has it.)
    E9. In the fold an unset narrowing limit says "Not set"; "The staff’s choice" is drawn nowhere; STAFF_ALL is "Left to the staff in all.";
        the plan paper's way back is LEAVE TO THE STAFF and sends `cleared` for the forces limit whole.
        (Amended Nov 30, 2026, decision 0252, stage 1: "In the fold" reads "In LIMITS": the part has no fold. The words are as they were. For E3 and E4 the
        table of `faceKeys` is B3's as amended that day: no kind has the risk on its face.)
    E10. Lists for kinds other than a supply order are ordered by hex distance from the order's place, then by name.
        (Amended Nov 30, 2026, decision 0252, stage 4a: stands, and is the order of the rows on the paper and in the list. The source's bases, which had
        no order of their own but their numbers, are ordered so too: by hex distance from the order's place, then by name.)
    E11. An order in force on the plan's paper shows 'none' as "None", unbound as "Left to the staff", named units ticked.
    E12. Risk starts at 'balanced'."""
    import re
    print("-- every limit is the commander's to name: the forces lines and the source start unanswered, a narrowing limit is not set", flush=True)
    text = page_text()
    model = text[text.index("  var LIMITS_OFFERED"):text.index("  // ---- end of the written plan model ----")]
    names = ["cleanName", "num", "hexDist", "hexWords", "limRow", "limHead", "limSelect", "limCheck", "limRadio", "toggled", "needLine", "kindLine", "staffOffered", "leftWords", "byName", "byNear", "farFrom", "limPortShips",
             "limShips", "limAir", "airPlace", "limUnits", "limBoats", "planLimits", "limGroup", "lineOffered", "landingLim",
             "limBack", "sourceLine", "lineBody", "itemCheck", "handleId", "lineId", "listBys", "lineItems", "itemHex", "aboardHex", "baseAt", "itemFacts", "lineRows", "countWords", "limReading", "limFailed", "countSays", "lineSays", "commas", "shortType"]
    code = "".join(cut_function(text, f"  function {h}(") + "\n" for h in names) + model + re.search(r"^  var FROM_ABOVE = \{.*?\};$", text, re.M).group(0) + "\n" + r"""
function dateOf() { return ''; } const hexes = [];
Object.defineProperty(Node.prototype, 'dataset', { get() { return this._ds || (this._ds = {}); } }); Node.prototype.addEventListener = function () {};
document.createElement = tag => new Node(tag);
let lim = null, limCtx = null, draft = null, picking = false, here = { q: 0, r: 0 }, sets = [];
let listLine = {}; function openList() {} function stopSource() {} function say() {} function drawLimits() {} const canvas = { classList: { add() {} } }; const limEnt = new Proxy({}, { get: (t, k) => limEnts[k] });
function limKind() { return limCtx ? limCtx.kind : 'hold'; } function supplyFloor() { return 30; } function draftForce() { return undefined; } function limSet(key, change) { sets.push(key); change(); }
function draftPlace() { return here; } function limGet(h) { return limEnts[h] || null; } let limEnts = {};
function canSign() { return true; } function orderLink() { return el('a', '', 'order'); } function openLimitPaper() {}
function walk(n, f) { f(n); n.kids.forEach(k => walk(k, f)); }
const all = (row, test) => { const out = []; walk(row, n => { if (test(n)) out.push(n); }); return out; };
const draw = (key, kind, setup) => { lim = newLim(); if (setup) setup(); const mode = lim[key].mode, setMode = m => { lim[key].mode = m; }, items = [{ h: key + ':1', label: 'First' }, { h: key + ':2', label: 'Second' }];
  const row = kindLine(key, mode, setMode, () => items, h => false, () => {}); return { text: row.textContent, ids: all(row, n => !!n.id).map(n => n.id), radios: all(row, n => n.tag === 'input' && n.type === 'radio').length }; };
function main() {
  M.names['task_force:1'] = 'Task Force 17'; M.names['task_force:2'] = 'Task Force 11'; M.names['ship:7'] = 'USS Hornet'; M.names['base:1'] = 'Saltmere'; M.names['base:2'] = 'Thornwick'; M.names['base:3'] = 'Lunga';
  M.names['air_group:3'] = 'VB-6'; M.names['land_unit:4'] = 'the 1st Marines'; M.names['submarine:1'] = 'USS Tambor';
  const out = {}, kinds = Object.keys(LIMITS_OFFERED), KEYS = ['ships', 'air_groups', 'land_units', 'submarines'];
  // E1
  const nl = newLim(); out.e1new = KEYS.map(k => nl[k].mode); out.e1source = [nl.source, nl.sourceMode];
  const rd = [limFromBodies([]), limFromBodies([{ limit: 'forces', task_forces: [1], none_of: ['air_groups', 'submarines'], source: 2 }]), limFromState({}), limFromState({ forces: { task_forces: [1], none_of: ['air_groups', 'land_units'], ships: [], air_groups: [], land_units: [], submarines: [] } })];
  out.e1read = rd.map(l => KEYS.map(k => l[k].mode)); out.e1src = rd.map(l => l.sourceMode);
  out.e1line = kinds.map(k => rd.map(l => foldLine(k, l)).join('|')).join('|'); out.e1part = rd.map(l => KEYS.map(k => limPart('hold', l, k)));
  // E2
  const plan = (k, f) => { const l = newLim(); f(l); return limitBodies(k, l); };
  out.e2 = [plan('hold', l => {}), plan('hold', l => { KEYS.forEach(k => l[k].mode = 'staff'); }), plan('hold', l => { l.ships = { mode: 'only', task_forces: [1], ships: [7] }; l.air_groups = { mode: 'only', list: [3] }; l.land_units.mode = 'none'; l.land_units.list = [4]; }),
            plan('deny', l => { l.ships = { mode: 'none', task_forces: [1], ships: [7] }; l.air_groups = { mode: 'none', list: [3] }; }), plan('hold', l => { l.ships = { mode: 'only', task_forces: [], ships: [] }; l.air_groups.mode = 'open'; l.air_groups.list = [3]; l.sourceMode = 'none'; }),
            plan('hold', l => { l.source = 2; l.sourceMode = 'named'; })];
  // E4
  const st = (k, f) => { const l = newLim(); f(l); return missing(k, l, 30); };
  const answered = l => { l.ships = { mode: 'only', task_forces: [1], ships: [] }; l.air_groups.mode = 'none'; l.land_units.mode = 'staff'; l.submarines.mode = 'staff'; l.sourceMode = 'none'; };
  out.e4 = [st('hold', () => {}), st('hold', answered), st('hold', l => { answered(l); l.ships.task_forces = []; l.ships.ships = []; }), st('hold', l => { answered(l); l.sourceMode = 'open'; }), st('hold', l => { answered(l); l.source = 2; l.sourceMode = 'named'; }),
            st('deny', l => { l.ships = { mode: 'only', task_forces: [1], ships: [] }; l.in_place = true; l.air_groups.mode = 'staff'; }), st('patrol', () => {}), st('patrol', l => { l.submarines = { mode: 'only', list: [1] }; }),
            st('take_place', answered), st('cover', l => { l.air_groups.mode = 'staff'; }), st('keep_supplied', l => { l.sourceMode = 'none'; }), missing('keep_supplied', newLim(), null)];
  // E5, E6, E7 (kindLine and needLine as the page draws them)
  M.bases = [1, 2, 3].map(n => ({ base: { handle: 'base:' + n }, place: { q: n, r: 0 } }));
  out.e5 = {}; KEYS.forEach(k => { out.e5[k] = {}; ['open', 'only', 'none', 'staff'].forEach(m => { out.e5[k][m] = draw(k, k === 'submarines' ? 'patrol' : 'hold', () => { lim[k].mode = m; }); }); });
  out.e6 = {}; ['take_place', 'control_island', 'hold'].forEach(k => { out.e6[k] = { open: (() => { limCtx = null; lim = newLim(); const r = kindLine('air_groups', 'open', () => {}, () => [], () => false, () => {}); limKindName = null; return r.textContent; })() }; });
  return out;
}
let limKindName = null;
"""
    # E6 needs the kind: the page's kindLine asks limKind(), so the node code gives each its own kind.
    code = code.replace("function limKind() { return limCtx ? limCtx.kind : 'hold'; }", "function limKind() { return limCtx ? limCtx.kind : (limKindName || 'hold'); }")
    code = code.replace("""const row = kindLine(key, mode""", """limKindName = kind; const row = kindLine(key, mode""")
    code = code.replace("""  out.e6 = {}; ['take_place', 'control_island', 'hold'].forEach(k => { out.e6[k] = { open: (() => { limCtx = null; lim = newLim(); const r = kindLine('air_groups', 'open', () => {}, () => [], () => false, () => {}); limKindName = null; return r.textContent; })() }; });
  return out;""", r"""  out.e6 = {}; ['take_place', 'control_island', 'hold', 'deny'].forEach(k => { out.e6[k] = draw('air_groups', k).text; });
  limCtx = { kind: 'take_place', top: { parent: 3 }, group: 'forces', keys: [] }; out.e6above = draw('air_groups', 'take_place').text; limCtx = { kind: 'take_place', top: { parent: null }, group: 'forces', keys: [] }; out.e6root = draw('air_groups', 'take_place').text; limCtx = null;
  const src = (kind, f) => { lim = newLim(); if (f) f(); const row = needLine('source', LINE_NAME.source, kind);
    return { text: row.textContent, ids: all(row, n => !!n.id).map(n => n.id), rows: all(row, n => n.tag === 'label' && n.kids.some(k => k.type === 'checkbox')).map(n => n.textContent.trim()), ticked: all(row, n => n.tag === 'input' && n.type === 'checkbox' && n.checked).map(n => n.id),
             none: all(row, n => n.tag === 'input' && n.type === 'radio').map(n => [n.id, n.checked]), cls: all(row, () => true).map(n => n.className) }; };
  out.e7 = { hold: src('hold'), take: src('take_place'), island: src('control_island'), none: src('hold', () => { lim.sourceMode = 'none'; }), named: src('hold', () => { lim.source = 2; lim.sourceMode = 'named'; }), supply: src('keep_supplied') };
  const noneNamed = newLim(); noneNamed.sourceMode = 'none'; out.e7sent = [limitBodies('hold', noneNamed), (() => { const l = newLim(); l.source = 3; l.sourceMode = 'named'; return limitBodies('hold', l); })()];
  // E8
  const land = newLanding([1, 1]); land.lim.ships.mode = 'none'; land.lim.land_units.mode = 'none'; land.lim.land_units.list = [4];
  out.e8 = { fresh: [KEYS.map(k => newLanding([1, 1]).lim[k].mode), newLanding([1, 1]).lim.sourceMode], missing: missing('written_landing', landingLim(newLanding([1, 1])), null), sent: landingsSent(1, [newLanding([1, 1])]).map(s => s.plan.length),
             odd: JSON.stringify(landingsSent(1, [land]).map(s => s.plan.map(p => p.body))), oddMissing: missing('written_landing', landingLim(land), null) };
  // E9
  out.e9 = { all: STAFF_ALL, notSet: NOT_SET, above: ABOVE, left: LEFT, cleared: limGroupBody('hold', newLim(), 'forces'), clearedRead: limGroupBody('hold', limFromState({}), 'forces'), none: limGroupBody('hold', (() => { const l = limFromState({}); l.ships.mode = 'none'; return l; })(), 'forces') };
  // E10
  M.forces = [['task_force:1', 'Zulu', 1], ['task_force:2', 'Beta', 3], ['task_force:3', 'Alpha', 3], ['task_force:4', 'Away', 0, 'away_at_yard']].map(a => ({ task_force: { handle: a[0] }, place: { q: a[2], r: 0 }, status: a[3] || 'ok' }));
  ['Zulu', 'Beta', 'Alpha', 'Away'].forEach((n, i) => M.names['task_force:' + (i + 1)] = n);
  limEnts = { 'base:1': { ships_in_port: [{ handle: 'ship:20', name: 'Port Near' }] }, 'base:2': { ships_in_port: [{ handle: 'ship:21', name: 'Port Far' }] }, 'base:3': { ships_in_port: [] } };
  M.forces.forEach(f => limEnts[f.task_force.handle] = { ships: [] });
  out.e10ships = limShips().map(x => x.label);
  M.air = [['air_group:1', 'VF-9', 'base:3'], ['air_group:2', 'VB-2', 'base:1'], ['air_group:3', 'VB-1', 'base:1'], ['air_group:4', 'VT-8', 'base:9']].map(a => ({ air_group: { handle: a[0] }, location: { handle: a[2] } }));
  ['VF-9', 'VB-2', 'VB-1', 'VT-8'].forEach((n, i) => M.names['air_group:' + (i + 1)] = n);
  out.e10air = limAir('hold').map(x => x.label);
  M.units = [['land_unit:1', 'Third', 4], ['land_unit:2', 'Second', 1], ['land_unit:3', 'First', 1]].map(a => ({ land_unit: { handle: a[0] }, place: { q: a[2], r: 0 } }));
  ['Third', 'Second', 'First'].forEach((n, i) => M.names['land_unit:' + (i + 1)] = n);
  out.e10units = limUnits().map(x => x.label);
  M.boats = [['submarine:1', 'Far boat', 5, 'on_station'], ['submarine:2', 'Near boat', 2, 'on_station'], ['submarine:3', 'Sunk', 0, 'sunk']].map(a => ({ submarine: { handle: a[0] }, place: { q: a[2], r: 0 }, state: a[3] }));
  ['Far boat', 'Near boat', 'Sunk'].forEach((n, i) => M.names['submarine:' + (i + 1)] = n);
  out.e10boats = limBoats().map(x => x.label);
  here = { q: 2, r: 0 }; out.e10moved = limShips().map(x => x.label); out.e10source = lineItems('source', 'hold').map(x => x.label);
  // E11, on the plan's paper
  M.names['task_force:1'] = 'Task Force 17'; M.names['task_force:2'] = 'Task Force 11';
  const plans = {};
  const read = (name, top) => { const d = planLimits(top); const rows = {}; all(d, n => n.className === 'limrow').forEach(r => { rows[r.dataset.key] = { said: all(r, n => n.className === 'limsaid')[0].textContent, buttons: all(r, n => n.tag === 'button').map(b => b.textContent) }; }); plans[name] = rows; };
  read('bound', { number: 1, kind: 'hold', in_force: true, limits: { forces: { task_forces: [1], ships: [], air_groups: [], land_units: [], submarines: [], none_of: ['air_groups'] } }, limits_read_up: {} });
  read('bare', { number: 2, kind: 'hold', in_force: true, limits: {}, limits_read_up: {} });
  out.e11 = plans;
  limCtx = { kind: 'hold', top: { parent: null }, group: 'forces', keys: [] };
  const inForce = limFromState({ forces: { task_forces: [1], ships: [], air_groups: [], land_units: [], submarines: [], none_of: ['land_units'] } });
  lim = inForce; out.e11ticked = (() => { const row = kindLine('ships', lim.ships.mode, () => {}, () => [{ h: 'task_force:1', label: 'Task Force 17' }, { h: 'task_force:2', label: 'Task Force 11' }], h => lim.ships.task_forces.indexOf(num(h)) >= 0, () => {});
    return all(row, n => n.tag === 'input' && n.type === 'checkbox').map(n => n.checked); })();
  out.e11none = kindLine('land_units', lim.land_units.mode, () => {}, () => [], () => false, () => {}).textContent; out.e11bare = kindLine('air_groups', lim.air_groups.mode, () => {}, () => [], () => false, () => {}).textContent; limCtx = null;
  // E12
  out.e12 = newLim().risk;
  return out;""")
    r = run_in_node(code, None)
    # E1
    check(r["e1new"] == ["open"] * 4 and all(m not in ("only", "none", "staff") for m in r["e1new"]) and r["e1source"] == [None, "open"], f"E1: a new draft's forces lines and source are unanswered ({r['e1new']}, {r['e1source']})")
    check(all(m != "open" for row in r["e1read"] for m in row) and r["e1read"][0] == ["staff"] * 4 and r["e1read"][1] == ["only", "none", "staff", "none"] and r["e1read"][2] == ["staff"] * 4 and r["e1read"][3] == ["only", "none", "none", "staff"]
          and set(r["e1src"]) == {"staff"} and "open" not in r["e1line"].lower().replace("nothing else set", ""),
          f"E1: the readers of an order in force never yield 'open': a kind not bound reads 'staff', one in none_of 'none', units named 'only' ({r['e1read']})")
    check(r["e1part"][1] == ["Ships and forces: Task Force 17", "Air groups: None", None, None] and r["e1part"][0] == [None] * 4, f"E1: limPart says a line in none_of as None and an unbound one not at all ({r['e1part']})")
    # E2
    e2 = r["e2"]
    check(e2[0] == [] and e2[1] == [] and e2[2] == [{"limit": "forces", "task_forces": [1], "ships": [7], "air_groups": [3], "none_of": ["land_units"]}]
          and e2[3] == [{"limit": "forces", "none_of": ["ships", "air_groups"]}] and e2[4] == [] and e2[5] == [{"limit": "forces", "source": 2}] and not any("none_of" in b and k in b for body in e2 for b in body for k in b.get("none_of", [])),
          f"E2: nothing is sent for a line open or left to the staff, units for 'only', the kind in none_of for 'none', never both, no source for None named ({e2})")
    # E4
    e4 = r["e4"]
    check(e4[0] == ["ships", "air_groups", "land_units", "source"] and e4[1] == [] and e4[2] == ["ships"] and e4[3] == ["source"] and e4[4] == [] and e4[5] == [] and e4[6] == ["submarines"] and e4[7] == []
          and e4[8] == [] and e4[9] == [] and e4[10] == ["ships", "source"] and e4[11] == ["floor", "ships", "source"],
          f"E4: missing lists, in face order, each open line, a line of 'only' with nothing ticked and an unanswered source; a supply order keeps its floor first and None named is no answer for it ({e4})")
    ask = cut_function(text, "  function askPreview() {"); pre = ask[:ask.index("api('preview'")]
    check("missing(kind, lim, supplyFloor(), draftForce()).length" in pre and "$('p-sign').disabled = true" in pre and "if (previewNo == null) return;" in cut_function(text, "  function signStaff() {")
          and "missing(limKind(), lim, supplyFloor(), draftForce()).length" in cut_function(text, "  function limAsk() {") and "paper.kind === 'staff' && draft" in cut_function(text, "  function limAsk() {"),
          "E4: SIGN AND SEND waits while `missing` is not empty, for every kind of order and not for a supply order alone")
    # E5
    sentences = {"ships": "No ship named yet.", "air_groups": "No air group named yet.", "land_units": "No land unit named yet.", "submarines": "No boat named yet."}
    ok = True
    for k, sentence in sentences.items():
        o, n, d, f = (r["e5"][k][m] for m in ("open", "only", "none", "staff"))
        ok = ok and "None" in o["text"] and "Leave to the staff" in o["text"] and "First" in o["text"] and "Second" in o["text"] and sentence in o["text"] and o["radios"] == 2
        ok = ok and "First" in n["text"] and sentence in n["text"] and "0 named of 2 offered" in o["text"] and "CHOOSE FROM THE LIST" in o["text"] and f"lim-{k}-list" in o["ids"] and f"lim-{k}-count" in o["ids"]
        ok = ok and d["text"].startswith(LINE_WORD[k] + "None") and "First" not in d["text"] and f"lim-{k}-back" in d["ids"] and "CHOOSE UNITS" in d["text"] and sentence not in d["text"]
        ok = ok and f["text"].startswith(LINE_WORD[k] + "Left to the staff") and "First" not in f["text"] and f"lim-{k}-back" in f["ids"] and sentence not in f["text"]
    check(ok, f"E5: a forces line draws ticks, None and Leave to the staff while open; answered, it says None or Left to the staff with the way back to the ticks ({r['e5']['ships']['open']['text']} | {r['e5']['ships']['none']['text']} | {r['e5']['ships']['staff']['text']})")
    check("function nothingToName(l)" in text and "lim.ships.mode = 'only'; nothingToName(lim);" in text and "if (lim && lim[key] && lim[key].absent) return null;" in cut_function(text, "  function kindLine(")
          and "[['air_groups', M.air], ['land_units', M.units], ['submarines', M.boats]]" in text,
          "E13: a draft's line for a kind of which the side has nothing (air groups, land units, boats; never ships) is not unanswered, is not drawn and sends nothing")
    check(all(text.count(sentence) == 1 for sentence in list(sentences.values()) + ["No source named yet."]) and all(f"NOT_NAMED[key]" in cut_function(text, h) for h in ("  function kindLine(", "  function needLine(")),
          "E5: each sentence of what is not named yet is in the page once")
    # E6
    check("Leave to the staff" not in r["e6"]["take_place"] and "None" in r["e6"]["take_place"] and "Leave to the staff" in r["e6"]["control_island"] and "Leave to the staff" in r["e6"]["hold"] and "Leave to the staff" in r["e6"]["deny"]
          and "As the order above" in r["e6above"] and "Leave to the staff" not in r["e6root"] and "As the order above" not in r["e6root"],
          f"E6: an order to take a place under no island offers its air groups units and None and no Leave to the staff; under an island (there the line reads As the order above), and for any other kind, it does ({r['e6']}, {r['e6above']})")
    # E7
    h = r["e7"]["hold"]
    check(h["rows"] == ["Saltmere", "Thornwick", "Lunga"] and h["none"] == [["lim-source-none", False]] and h["ticked"] == [] and "None named" in h["text"] and "0 named of 3 offered" in h["text"] and "No source named yet." in h["text"] and "need-source" in h["ids"] and "lim-source-chart" in h["ids"] and "CHOOSE ON THE CHART" in h["text"]
          and "lim-source-list" in h["ids"] and "CHOOSE FROM THE LIST" in h["text"] and "lim-source-base-1" in h["ids"] and h["text"].startswith("Supplied from") and "Left to the staff" not in h["text"] and all(r["e7"][k]["rows"] == h["rows"] for k in ("take", "island")),
          f"E7: the source of a hold, a take and an island starts unanswered, is the bases as rows with a tick and None named in its head, says No source named yet. and keeps CHOOSE ON THE CHART ({h['rows']}, {h['none']})")
    check(r["e7"]["none"]["none"] == [["lim-source-none", True]] and "No source named yet." not in r["e7"]["none"]["text"] and r["e7"]["named"]["ticked"] == ["lim-source-base-2"] and r["e7"]["named"]["none"] == [["lim-source-none", False]] and "1 named of 3 offered" in r["e7"]["named"]["text"]
          and "No source named yet." not in r["e7"]["named"]["text"] and r["e7sent"] == [[], [{"limit": "forces", "source": 3}]],
          f"E7: None named answers the line and sends no source; a base ticked sends it ({r['e7']['none']['none']}, {r['e7']['named']['ticked']}, {r['e7sent']})")
    sp = r["e7"]["supply"]
    check(sp["none"] == [] and "None named" not in sp["text"] and "lim-source-none" not in sp["ids"], f"E7: a supply order's source still needs a base: None named is not offered ({sp['none']})")
    need_src = cut_function(text, "  function sourceLine(name, kind, face) {")
    check("limRadio('lim-source', 'lim-source-none', 'none', NONE_NAMED," in need_src and "var NONE_NAMED = 'None named';" in text and "Leave to the staff" not in need_src and "LEFT" not in need_src and "(supply ? null : limRadio('lim-source', 'lim-source-none'" in need_src
          and "lim.sourceMode = 'none'" in need_src and "lim.sourceMode = 'open'" in need_src and "lim.sourceMode = 'named'" in need_src,
          "E7: the source's second answer is None named, never Leave to the staff")
    # E8
    e8 = r["e8"]
    check(e8["fresh"] == [["staff"] * 4, "staff"] and e8["missing"] == [] and e8["sent"] == [0] and e8["oddMissing"] == [] and "none_of" not in e8["odd"],
          f"E8: a landing's lines start as the order above, nothing is missing, nothing is sent for a line left so, and landingLim never sends none_of ({e8})")
    rows = cut_function(text, "  function landingRows(l) {") + cut_function(text, "  function planNamed(l, key, itemKey, any, has, apply, reset, one) {") + cut_function(text, "  function planChoose(l, key, options, value, change, reset, more, blank) {")
    check("if (!any) p.head.appendChild(el('span', 'limsaid', ABOVE));" in rows and "Use only these" not in text and "blank || ABOVE" in rows and "leftWords()" in cut_function(text, "  function kindLine(") and "ABOVE" in cut_function(text, "  function hisLineRows(") and "ABOVE" in cut_function(text, "  function landingHead("),
          "E8: every line of a paper under an order above it starts As the order above (the landing's lines, his landing's, and the change paper of an order with a parent)")
    # E9
    e9 = r["e9"]
    check(e9["all"] == "Left to the staff in all." and e9["notSet"] == "Not set" and e9["above"] == "As the order above" and "The staff’s choice" not in text and "STAFFS" not in text and "the rest the staff" not in text,
          f"E9: The staff’s choice is drawn nowhere; an order in force with nothing bound is Left to the staff in all. ({e9['all']})")
    check(text.count("NOT_SET") >= 5 and "NOT_SET, !a," in cut_function(text, "  function areaLine() {") and "NOT_SET, !on," in cut_function(text, "  function targetsLine(kind) {") and "el('span', 'limsaid', NOT_SET)" in cut_function(text, "  function protectedLine() {") and "el('span', 'limsaid', NOT_SET)" in cut_function(text, "  function limLine(key, kind) {")
          and "blank || NOT_SET" in cut_function(text, "  function chooseLine(key, options, value, change, reset, more, blank) {"),
          "E9: an unset narrowing limit (area, targets, protected, not before, wait for, after, knowledge) says Not set")
    check(e9["cleared"] == {"limit": "forces", "cleared": True} and e9["clearedRead"] == e9["cleared"] and e9["none"] == {"limit": "forces", "none_of": ["ships"]} and "'LEAVE TO THE STAFF'" in cut_function(text, "  function planLimits(top) {")
          and "openLimitPaper(top.number, key, true)" in cut_function(text, "  function planLimits(top) {"),
          f"E9: the plan paper's way back reads LEAVE TO THE STAFF and sends cleared for the forces limit whole ({e9['cleared']}, {e9['none']})")
    # E10
    check(r["e10ships"] == ["Port Near, at Saltmere", "Zulu", "Port Far, at Thornwick", "Alpha", "Beta"] and r["e10air"] == ["VB-1", "VB-2", "VF-9", "VT-8"] and r["e10units"] == ["First", "Second", "Third"] and r["e10boats"] == ["Near boat", "Far boat"]
          and r["e10moved"] == ["Port Far, at Thornwick", "Alpha", "Beta", "Port Near, at Saltmere", "Zulu"] and r["e10source"] == ["Thornwick", "Lunga", "Saltmere"]
          and "limSupplyShips()" in cut_function(text, "  function lineItems(key, kind) {") and "limShips()" not in cut_function(text, "  function needLine(key, name, kind) {") and "lineItems('ships', kind)" in cut_function(text, "  function needLine(key, name, kind) {"),
          f"E10: the lists are ordered by hex distance from the order's place and then by name, the source's bases too; a supply order's ships keep limSupplyShips ({r['e10ships']}, {r['e10air']}, {r['e10units']}, {r['e10boats']}, {r['e10moved']}, {r['e10source']})")
    # E11
    b, bare = r["e11"]["bound"], r["e11"]["bare"]
    check(b["ships"]["said"] == "Ships and forces: Task Force 17" and b["air_groups"]["said"] == "Air groups: None" and b["land_units"]["said"] == "Land units: Left to the staff" and b["source"]["said"] == "Supplied from: None named"
          and b["targets"]["said"] == "Strike first: Not set" and b["risk"]["said"] == "Risk: balanced" and "LEAVE TO THE STAFF" in b["ships"]["buttons"] and "LEAVE TO THE STAFF" in b["air_groups"]["buttons"] and "LEAVE TO THE STAFF" not in b["land_units"]["buttons"],
          f"E11: an order in force shows what was sent: None for a kind in none_of, Left to the staff for an unbound kind, named units by name ({b})")
    check(all(v["said"].endswith(": Left to the staff") for k, v in bare.items() if k in ("ships", "air_groups", "land_units")) and bare["source"]["said"] == "Supplied from: None named" and all(v["said"].endswith(": Not set") for k, v in bare.items() if k in ("targets",)) and all("open" not in v["said"].lower() for v in bare.values()),
          f"E11: an order from a scenario or an agent, with no limit, reads Left to the staff on every forces line and None named for its source, and is never unanswered ({bare})")
    check(r["e11ticked"] == [True, False] and r["e11none"].startswith("Land units" + "None") and r["e11bare"].startswith("Air groups" + "Left to the staff"), f"E11: on the change paper, named units are ticked and a kind in none_of says None ({r['e11ticked']}, {r['e11none']}, {r['e11bare']})")
    # E12
    check(r["e12"] == "balanced", "E12: risk starts at balanced")


LINE_WORD = {"ships": "Ships and forces", "air_groups": "Air groups", "land_units": "Land units", "submarines": "Boats"}


def limits_stand_open():
    """Decision 0252, stage 1: limits stand open. LIMITS and YOUR PLAN lose their folds, the risk is the first row of LIMITS on every
    kind that offers it, the row of rank is its last, and the foot says the limits in one line. By the page's text and by the page's
    own functions run in node, as `the_face_and_the_fold` runs them, with the names it stands in. Written by the architect before the
    build; the expected words here are his and are changed by nobody else. (The page as drawn is tried in a browser, not here.)

    Every word a player reads that this stage adds is here: "nothing set" (L7), "Rank", "Not ranked" and "THE ORDERS" (L6), and
    "Limits \u00b7 " before the foot's line (L8). It adds no other, and changes none: "LIMITS", "YOUR PLAN", "Not set", "CLEAR IT",
    "nothing else set" and every row's words are as they were.

    The parts.
    L1. `p-limits` and `p-plan` are parts and not folds. The page's text holds `<div class="pp" id="p-limits" hidden><span class="pl"
        id="p-limits-sum">LIMITS</span><div id="p-limits-body"></div></div>` and `<div class="pp" id="p-plan" hidden><span class="pl"
        id="p-plan-sum">YOUR PLAN</span><div id="p-plan-body"></div></div>`. It holds no `<details` with either id, no `<summary`
        with the id `p-limits-sum` or `p-plan-sum`, and neither `$('p-limits').open` nor `$('p-plan').open` anywhere. The order of
        the paper's parts is B1's, unchanged: this stage moves nothing.
        (Amended Nov 30, 2026, decision 0252, stage 2: the order of the parts is Q1's, in `one_paper_for_every_order`; the markup of the two parts is as L1
        has it.)
    L2. `p-limits-sum` says "LIMITS" and nothing more on every paper: no function writes to it. (`limSummary` wrote the closed line
        there.) `p-plan-sum` is written as before: "YOUR PLAN \u00b7 " and the model's words on an order to seize and hold an
        island, "THE LANDING \u00b7 " and its words on the paper of a written landing.
    L3. On a new order to the staff LIMITS is shown for every kind: `endChanged` sets `$('p-limits').hidden = false` with no test of
        the kind. The page's text holds no `hasFold`. On the papers `limit`, `giveback`, `landing` and the four direct orders
        `p-limits` stays hidden, as now (B12 for the change of limits).
        (Amended Nov 30, 2026, decision 0252, stage 2: on a change of limits LIMITS is shown where the line changed is not a forces line, as B12's note of
        that day and Q9 have it; on the other papers named it stays hidden.)

    The rows.
    L4. `drawLimits`, for a new order to the staff, draws into `p-limits-body`, in this order: the risk's row where the kind offers
        a risk; each line of `LINES` that the kind offers and that is not in `faceKeys(kind)`, in the order of `LINES`; then the
        row of rank. So the rows of each kind are, by their `data-key`: 'keep_supplied': risk, area, protected, rank. 'hold': risk,
        targets, rank. 'cover', 'stand_at' and 'destroy_force': risk, rank. 'deny', 'neutralise' and 'operate_carriers': risk,
        targets, rank. 'take_place' and 'control_island': risk, area, targets, not_before, wait_for, after, knowledge, rank.
        'patrol': rank. The words "Nothing to set." are no longer drawn in LIMITS on a new order to the staff: the row of rank is
        always there.
    L5. A narrowing limit's row that is set has the class `isset` beside `limline`, and one that is not set does not: the rows of
        area, targets, protected, not_before, wait_for, after and knowledge. The risk's row and the row of rank never have it. The
        page's style holds one rule for it, `#p-limits .limline.isset { border-left-color: var(--paper-ink); }`. Nothing else of a
        row's look or words changes: an unset row says "Not set" where it said it, and a set one has CLEAR IT.
    L6. The row of rank is drawn by a new function `limRankLine()` (mended by the architect on reading pull request 854: the
        statement first said `rankLine()`, a name SIGNED's `rankLine(list)` has): `limRow('rank', 'Rank')`, whose head holds the label "Rank", then
        `<span class="limsaid">Not ranked</span>`, then a button of the class `quiet` with the id `lim-rank-orders` and the words
        "THE ORDERS", whose click calls `readOrders()`. It has no radio, tick, list or number. It is drawn only for a new order to
        the staff (`paper.kind === 'staff'` and no `limCtx`). It sends nothing: 'rank' is not in `LINES`, `LIMITS_OFFERED` is as it
        was, and `limitBodies` of any kind gives what it gave. Opening THE ORDERS from it tears nothing up: the draft and what was
        filled in are there when that paper is put away.
        (Amended Nov 30, 2026, decision 0252, stage 2: the change-of-limits paper still draws no row of rank; where it changes the risk, the risk's row is
        now in `p-limits-body`, as Q9 has it, and not in `p-face`.)

    The words.
    L7. `foldLine(kind, lim)` as B7 has it, with one addition: where the kind offers no risk and nothing is set it is "nothing
        set" (a patrol). The examples are B7's as amended.
    L8. The foot's first child is `<button type="button" class="quiet" id="p-limits-line" hidden></button>`, before `p-acts-t`. For a
        new order to the staff `limSummary` shows it and gives it the words "Limits \u00b7 " and `foldLine(kind, lim)`: on a new
        supply order "Limits \u00b7 Risk: balanced \u00b7 nothing else set"; on a hold with risk press and a strike-first of
        carriers "Limits \u00b7 Risk: press \u00b7 Strike first: carriers"; on a new patrol "Limits \u00b7 nothing set". It is
        said again at every change, as the closed line was. Its click brings `p-limits` into view (`scrollIntoView`) and puts the
        focus on the first control in `p-limits-body`. It is hidden on every other kind of paper and when a paper is put away
        (`dropPaper`). It has no title and no other label. The style that draws a quiet button in `p-limits` draws it in the foot
        (`#p-foot button.quiet` joins that rule).
        (Amended Nov 30, 2026, decision 0252, stage 2: it is the foot's second child, after `p-reading-line` (Q10); the rest of L8 stands.)

    Nothing opens, because nothing is shut.
    L9. `limitRefused`, `planFocus`, `planRefused`, `landingFocus`, `openLanding` and `askLanding` set no `.open` on `p-limits` or
        `p-plan`; where one opened a fold at a row it now brings the row into view, and marks it as it did. `openLanding` opened
        the fold of a paper just made and has no row to bring into view: the paper starts at its top (said so by the architect on
        reading pull request 854).

    What does not change.
    L10. What any order sends, key for key. Run in node, the bodies `sentLimits(kind)` gives for the draft's limits (mended by the
        architect on reading pull request 854: the statement first named `limitBodies`, which gives the forces and the narrowing
        limits and not the risk; `sentLimits` is what the paper sends and adds it): for 'stand_at' with l.risk 'press' they are
        [{limit: 'risk', risk: 'press'}] and with a new model []; for 'cover' with air group 4 named (air_groups.mode 'only', list [4]) and
        risk 'preserve' they are exactly two bodies, a forces limit whose `air_groups` is [4] and {limit: 'risk', risk: 'preserve'}; the
        two bodies of B7's supply orders, from `limitBodies`, are as B7 has them.
    L11. `limitsNote` is not changed, and follows `faceKeys`: ('stand_at', [{key: 'risk'}]) and ('cover', [{key: 'risk'}]) are now
        "This reading is worked with the limits you set.", as ('hold', [{key: 'risk'}]) always was; ('cover', [{key:
        'air_groups'}]) is "".
    L12. `LIMITS_OFFERED`, `LINES`, `FACE_ORDER`, `missing`, `sourceChoices`, `limitsLine`; the words of every row; the forces lines
        and the source on the face and how each is answered (decision 0245); the reading above LIMITS; the foot's other lines and
        its buttons; the change-of-limits paper, the give-back paper, the landing's paper and the direct orders; the plan paper and
        THE ORDERS; `the_fold_and_the_keys`, whose fold is the stop paper's WHAT STOPS THE CLOCK and no part of this."""
    import re
    print("-- limits stand open: no fold on LIMITS or YOUR PLAN, the risk first and the rank last, the limits' line in the foot", flush=True)
    text = page_text()
    start = text.index('<form class="order gives" id="paper"')
    form = text[start:text.index("</form>", start)]
    css = text[:text.index("</style>")]
    # L1
    check('<div class="pp" id="p-limits" hidden><span class="pl" id="p-limits-sum">LIMITS</span><div id="p-limits-body"></div></div>' in text
          and '<div class="pp" id="p-plan" hidden><span class="pl" id="p-plan-sum">YOUR PLAN</span><div id="p-plan-body"></div></div>' in text
          and not re.search(r'<details[^>]*id="p-(limits|plan)"', text) and not re.search(r'<summary[^>]*id="p-(limits|plan)-sum"', text)
          and "$('p-limits').open" not in text and "$('p-plan').open" not in text,
          "L1: LIMITS and YOUR PLAN are parts, each with its label and its body, and not folds: no details, no summary, nothing set open")
    # as amended on Nov 30, 2026 (decision 0252, stage 2): the order of the parts is Q1's, held whole in `one_paper_for_every_order`; here YOUR PLAN stands before LIMITS and both before the reading
    parts = ['id="p-the"', 'id="p-forces"', 'id="p-plan"', 'id="p-limits"', 'id="p-does"', 'id="p-hands"', 'id="o-pv"', 'id="o-dry-says"', 'id="p-says"', 'id="p-foot"']
    at = [form.find(p) for p in parts]
    check(all(a >= 0 for a in at) and at == sorted(at), "L1: the order of the paper's parts is Q1's: YOUR PLAN before LIMITS, and both above the reading")
    # L2
    check("$('p-limits-sum')" not in text and "'YOUR PLAN · '" in cut_function(text, "  function planHead() {") and "'THE LANDING · '" in cut_function(text, "  function landingHead() {"),
          "L2: no function writes to the label LIMITS, and YOUR PLAN and THE LANDING are written as before")
    # L3
    end = cut_function(text, "  function endChanged() {")
    check("$('p-limits').hidden = false" in end and "hasFold" not in text,
          "L3: LIMITS is shown on a new order to the staff for every kind, with no test of the kind, and the page holds no hasFold")
    check("$('p-limits').hidden = group === 'forces'" in cut_function(text, "  function openLimitPaper(root, key, back) {") and "'p-limits', 'p-limits-line', 'p-plan'].forEach(function (id) { $(id).hidden = true; })" in cut_function(text, "  function openPaper(kind, o) {"),
          "L3: on the papers giveback, landing and the direct orders LIMITS stays hidden, as it was; on a change of limits it is shown where the line is not a forces line (B12, as amended)")
    # the page's own functions, run in node: L4 to L8, L10, L11
    model = text[text.index("  var LIMITS_OFFERED"):text.index("  // ---- end of the limits model ----")]
    names = ["cleanName", "num", "hexDist", "hexWords", "limRow", "limHead", "limRadio", "riskLine", "limRankLine", "limLine", "limPart", "limKind", "drawLimits", "forgetLines", "limSummary", "toggled", "sentLimits"]
    code = "".join(cut_function(text, f"  function {h}(") + "\n" for h in names) + model + re.search(r"^  var SET_LINES = .*$", text, re.M).group(0) + "\n" + re.search(r"^  var LINES = .*$", text, re.M).group(0) + "\n" + r"""
function dateOf() { return ''; } const hexes = [];
Object.defineProperty(Node.prototype, 'dataset', { get() { return this._ds || (this._ds = {}); } });
Object.defineProperty(Node.prototype, 'classList', { get() { const n = this; return { add: c => { n.className = (n.className + ' ' + c).trim(); }, contains: c => n.className.split(' ').indexOf(c) >= 0 }; } });
Node.prototype.addEventListener = function (t, f) { (this.on || (this.on = {}))[t] = f; }; Node.prototype.contains = function () { return false; };
Node.prototype.querySelector = function () { return null; }; Node.prototype.focus = function () {};
document.activeElement = null; document.createElement = tag => new Node(tag);
let paper = null, draft = null, lim = null, limCtx = null, limMarked = null, picking = false, called = 0;
const clock = { at: 'dusk' }; M.day = 1; M.lastDay = 5; M.forces = []; M.units = []; M.state = { intents: [] }; M.bases = []; M.air = []; M.boats = [];
function readOrders() { called += 1; } function showParts() {} function drawOrderLine() {}
function needLine(key) { return limRow(key, key); } function kindLine(key) { return limRow(key, key); } function chooseLine(key) { return limRow(key, key); } function sourceLine() { return limRow('source', 'source'); } function lineItems() { return []; } let listLine = {}; let listKey = null; function listSync() {} function closeList() {}
function areaLine() { return limRow('area', 'area'); } function targetsLine() { return limRow('targets', 'targets'); } function protectedLine() { return limRow('protected', 'protected'); }
function limShips() { return []; } function limAir() { return []; } function limUnits() { return []; } function limBoats() { return []; } function limSet() {} function limBack() { return el('span'); } function lineBody() {}
function leftWords() { return ''; } function limSupplyShips() { return []; }
const walk = (n, f) => { f(n); n.kids.forEach(k => walk(k, f)); };
const KINDS = Object.keys(LIMITS_OFFERED);
const rows = (kind, setup) => {
  paper = { kind: 'staff' }; draft = { ends: [['x', { intent_kind: kind }]], end: 0 }; limCtx = null; limMarked = null; lim = newLim(); if (setup) setup(lim);
  made['p-limits-body'] = new Node('div'); made['p-face'] = new Node('div'); drawLimits();
  return { fold: made['p-limits-body'].kids.map(k => ({ key: k.dataset.key, cls: k.className })), face: made['p-face'].kids.map(k => k.dataset.key) };
};
function main() {
  M.names['task_force:17'] = 'Task Force 17'; M.names['ship:1'] = 'Merrowdale'; M.names['base:1'] = 'Saltmere';
  const out = { rows: {}, isset: {}, rank: {}, line: {}, bodies: {}, notes: {} };
  KINDS.forEach(k => { const r = rows(k); out.rows[k] = r.fold.map(x => x.key); });
  // L5: each narrowing limit set, on a kind that offers it, then not set
  const setters = { area: l => { l.area = { q: 1, r: 1, dist: 3 }; }, targets: l => { l.targets = { kinds: ['carrier'], waters_first: false }; }, protected: l => { l.protected = [1]; },
    not_before: l => { l.not_before = 3; }, wait_for: l => { l.wait_for = { task_force: 17 }; }, after: l => { l.after = 2; }, knowledge: l => { l.knowledge = { knowledge: 'count', within_days: null }; } };
  const on = { area: 'take_place', targets: 'take_place', protected: 'keep_supplied', not_before: 'take_place', wait_for: 'take_place', after: 'take_place', knowledge: 'take_place' };
  Object.keys(setters).forEach(key => {
    const set = rows(on[key], setters[key]).fold, bare = rows(on[key]).fold, pick = (r, k) => r.filter(x => x.key === k)[0];
    out.isset[key] = [pick(set, key).cls.split(' '), pick(bare, key).cls.split(' ')];
  });
  const withRisk = rows('hold', l => { l.risk = 'press'; l.targets = { kinds: ['carrier'], waters_first: false }; }).fold;
  out.isset.risk = withRisk.filter(x => x.key === 'risk')[0].cls.split(' '); out.isset.rank = withRisk.filter(x => x.key === 'rank')[0].cls.split(' ');
  // a paper that is not a new order to the staff draws no row of rank
  paper = { kind: 'limit' }; limCtx = { kind: 'hold', keys: ['risk'] }; lim = newLim(); made['p-limits-body'] = new Node('div'); made['p-face'] = new Node('div'); drawLimits();
  out.rank.limit = [made['p-limits-body'].kids.map(k => k.dataset.key), made['p-face'].kids.map(k => k.dataset.key)]; limCtx = null;
  // L6
  const rk = limRankLine(), btn = []; walk(rk, n => { if (n.tag === 'button') btn.push(n); });
  const kinds = []; walk(rk, n => { kinds.push(n.tag + ':' + (n.type || '') + ':' + n.className); });
  out.rank.row = { key: rk.dataset.key, text: rk.textContent, head: rk.kids[0].kids.map(k => [k.tag, k.className, k.textContent]), button: btn.map(b => [b.id, b.className, b.type, b.textContent]), tags: kinds };
  btn[0].on.click(); out.rank.called = called; out.rank.inLines = LINES.indexOf('rank') >= 0 || 'rank' in LIMITS_OFFERED;
  // L7 and L8
  const said = (kind, setup, p) => { paper = p || { kind: 'staff' }; draft = { ends: [['x', { intent_kind: kind }]], end: 0 }; limCtx = null; lim = newLim(); if (setup) setup(lim); made['p-limits-line'] = new Node('button'); made['p-limits-line'].hidden = true; limSummary(); const b = made['p-limits-line']; return b.hidden ? null : b.textContent; };
  const sup = newLim(); out.line.supply = said('keep_supplied');
  out.line.hold = said('hold', l => { l.risk = 'press'; l.targets = { kinds: ['carrier'], waters_first: false }; });
  out.line.patrol = said('patrol'); out.line.fold = [foldLine('patrol', newLim()), foldLine('stand_at', newLim()), foldLine('cover', newLim()), foldLine('stand_at', (() => { const l = newLim(); l.risk = 'press'; return l; })())];
  out.line.giveback = said('hold', null, { kind: 'giveback' }); out.line.limit = (() => { paper = { kind: 'limit' }; limCtx = { kind: 'hold', keys: ['risk'] }; lim = newLim(); made['p-limits-line'] = new Node('button'); limSummary(); return made['p-limits-line'].hidden === true; })();
  limCtx = null;
  // L10
  const mkl = (f) => { const l = newLim(); f(l); return l; };
  // The statement names `sentLimits` for the risk's body and `limitBodies` for the two supply orders: `limitBodies` is the forces and narrowing limits alone and `sentLimits` adds the risk.
  const sentOf = (kind, l) => { lim = l; return sentLimits(kind).map(p => p.body); };
  out.bodies = [sentOf('stand_at', mkl(l => { l.risk = 'press'; })), sentOf('stand_at', newLim()), sentOf('cover', mkl(l => { l.air_groups = { mode: 'only', list: [4] }; l.risk = 'preserve'; })),
                limitBodies('keep_supplied', mkl(l => { l.ships = { mode: 'only', task_forces: [], ships: [1] }; l.source = 1; })), limitBodies('keep_supplied', mkl(l => { l.ships = { mode: 'only', task_forces: [17], ships: [] }; l.source = 1; }))];
  // L11
  out.notes = [limitsNote('stand_at', [{ key: 'risk' }]), limitsNote('cover', [{ key: 'risk' }]), limitsNote('hold', [{ key: 'risk' }]), limitsNote('cover', [{ key: 'air_groups' }])];
  return out;
}
"""
    r = run_in_node(code, None)
    # L4
    want = {"keep_supplied": ["risk", "area", "protected", "rank"], "hold": ["risk", "targets", "rank"], "cover": ["risk", "rank"], "stand_at": ["risk", "rank"], "destroy_force": ["risk", "rank"],
            "deny": ["risk", "targets", "rank"], "neutralise": ["risk", "targets", "rank"], "operate_carriers": ["risk", "targets", "rank"],
            "take_place": ["risk", "area", "targets", "not_before", "wait_for", "after", "knowledge", "rank"], "control_island": ["risk", "area", "targets", "not_before", "wait_for", "after", "knowledge", "rank"],
            "patrol": ["rank"], "written_landing": ["risk", "area", "targets", "not_before", "wait_for", "after", "knowledge", "rank"]}
    # a written landing is the plan paper's own and is not drawn by drawLimits on a new order to the staff; its row is not part of this statement
    want.pop("written_landing")
    check(all(r["rows"][k] == v for k, v in want.items()),
          f"L4: LIMITS draws, for each kind, the risk first where it is offered, the other lines in the order of LINES, then the row of rank ({ {k: r['rows'][k] for k in want} })")
    check("Nothing to set." in cut_function(text, "  function drawLimits(focusId) {") and all("Nothing to set" not in "".join(v) for v in r["rows"].values()),
          "L4: the row of rank is always there, so LIMITS on a new order to the staff never says \"Nothing to set.\"")
    # L5
    set_rows = {k: v for k, v in r["isset"].items() if k not in ("risk", "rank")}
    check(all("limline" in v[0] and "isset" in v[0] and "isset" not in v[1] for v in set_rows.values()) and len(set_rows) == 7 and "isset" not in r["isset"]["risk"] and "isset" not in r["isset"]["rank"],
          f"L5: a narrowing limit's row that is set has the class isset beside limline and one that is not set does not; the risk's row and the row of rank never have it ({r['isset']})")
    check("#p-limits .limline.isset { border-left-color: var(--paper-ink); }" in css and css.count(".limline.isset") == 1,
          "L5: the page's style holds the one rule for isset")
    # L6
    rk = r["rank"]["row"]
    check(rk["key"] == "rank" and rk["head"] == [["span", "fl", "Rank"], ["span", "limsaid", "Not ranked"], ["button", "quiet", "THE ORDERS"]] and rk["button"] == [["lim-rank-orders", "quiet", "button", "THE ORDERS"]]
          and not any(t.startswith("input") or t.startswith("select") for t in rk["tags"]) and r["rank"]["called"] == 1,
          f"L6: the row of rank says Rank, Not ranked and a quiet button THE ORDERS (lim-rank-orders) that calls readOrders(); no radio, tick, list or number ({rk['head']})")
    check(r["rank"]["limit"] == [["risk"], []] and "paper.kind === 'staff'" in cut_function(text, "  function drawLimits(focusId) {") and "!limCtx" in cut_function(text, "  function drawLimits(focusId) {"),
          "L6: the row of rank is drawn on a new order to the staff only: the change-of-limits paper draws its line and no rank")
    check(r["rank"]["inLines"] is False and "rank" not in re.search(r"var LINES = \[[^\]]*\]", text).group(0), "L6: 'rank' is in neither LINES nor LIMITS_OFFERED, so the row sends nothing")
    rank = cut_function(text, "  function limRankLine() {")
    orders = cut_function(text, "  function readOrders(focus) {")
    check("readOrders()" in rank and not re.search(r"dropPaper|closePaper|tearUp|paper = null|openPaper|draft = null|limSeq", rank + orders)
          and "$('sheet').hidden = true; });" in text and "else if (!$('sheet').hidden) $('sheet').hidden = true;" in text,
          "L6: THE ORDERS opened from the row of rank is a paper for reading over the draft: neither it nor its opening drops the draft, and the sheet's close and Escape only hide it (tried by hand as well)")
    # L7, L8
    check(r["line"]["fold"] == ["nothing set", "Risk: balanced · nothing else set", "Risk: balanced · nothing else set", "Risk: press · nothing else set"], f"L7: foldLine says nothing set where the kind offers no risk and nothing is set ({r['line']['fold']})")
    check(r["line"]["supply"] == "Limits · Risk: balanced · nothing else set" and r["line"]["hold"] == "Limits · Risk: press · Strike first: carriers" and r["line"]["patrol"] == "Limits · nothing set"
          and r["line"]["giveback"] is None and r["line"]["limit"] is True,
          f"L8: limSummary gives the foot's line \"Limits · \" and foldLine for a new order to the staff, and hides it on the other papers ({r['line']})")
    foot = form[form.index('id="p-foot"'):]
    check('<button type="button" class="quiet" id="p-limits-line" hidden></button>' in foot and foot.index('id="p-limits-line"') < foot.index('id="p-acts-t"') < foot.index('id="p-sign"') < foot.index('id="p-dry"') < foot.index('id="p-cancel"')
          and foot.index('id="p-reading-line"') < foot.index('id="p-limits-line"') and 'title=' not in re.search(r'<button[^>]*id="p-limits-line"[^>]*>', form).group(0),
          "L8: the foot's second child (after p-reading-line, Q10) is the button p-limits-line, before p-acts-t, with no title, and the foot's other lines and buttons follow as they were")
    drop = cut_function(text, "  function dropPaper() {")
    click = text[text.index("$('p-limits-line').addEventListener('click'"):]
    click = click[:click.index("\n  });") + 6]
    check("$('p-limits-line').hidden = true" in drop and "scrollIntoView" in click and "$('p-limits-body').querySelector(" in click and ".focus(" in click
          and "#p-limits button.quiet, #p-plan button.quiet, #p-face button.quiet, #p-foot button.quiet {" in css,
          "L8: a paper put away hides the foot's line; its click brings LIMITS into view and the focus to the first control in LIMITS; a quiet button is drawn in the foot as in LIMITS")
    # L9
    for f in ("limitRefused", "planFocus", "planRefused", "landingFocus", "openLanding", "askLanding"):
        body = cut_function(text, f"  function {f}(")
        check(not re.search(r"p-(limits|plan)'\)\.open", body) and (f == "openLanding" or "scrollIntoView" in body), f"L9: {f} opens no fold" + ("" if f == "openLanding" else " and brings its row into view"))
    # L10
    check(r["bodies"][0] == [{"limit": "risk", "risk": "press"}] and r["bodies"][1] == [] and len(r["bodies"][2]) == 2 and r["bodies"][2][0]["limit"] == "forces" and r["bodies"][2][0]["air_groups"] == [4]
          and r["bodies"][2][1] == {"limit": "risk", "risk": "preserve"}
          and r["bodies"][3] == [{"limit": "forces", "task_forces": [], "ships": [1], "source": 1}] and r["bodies"][4] == [{"limit": "forces", "task_forces": [17], "ships": [], "source": 1}],
          f"L10: what an order sends is as it was: a station order's risk, a cover's forces limit and risk, a supply order's forces limit ({r['bodies']})")
    # L11
    sentence = "This reading is worked with the limits you set."
    check(r["notes"] == [sentence, sentence, sentence, ""], f"L11: limitsNote follows faceKeys: a risk on a station order or a cover now has the note ({r['notes']})")
    # L12
    check(all(k in text for k in ("var FACE_ORDER = ['ships', 'in_place', 'air_groups', 'land_units', 'submarines', 'source'];", "var LINES = ['ships', 'in_place', 'air_groups', 'land_units', 'submarines', 'source', 'area', 'targets', 'protected', 'not_before', 'wait_for', 'after', 'knowledge'];")),
          "L12: FACE_ORDER and LINES are as they were; LIMITS_OFFERED, missing, sourceChoices and limitsLine are held by B3, B5, B6 and E1 to E12, and the stop paper's fold by the_fold_and_the_keys")


def one_paper_for_every_order():
    """Decision 0252, stage 2: the seven parts in one order, on every paper (rule 1, in one column). The strip, the labels THE ORDER,
    FORCES and WHAT IT DOES, the order of the parts, the foot's lines, and the foot held at every width. By the page's text and by the
    page's own functions run in node, as `limits_stand_open` runs them. Written by the architect before the build; the expected words
    here are his and are changed by nobody else. (The page as drawn is tried in a browser, not here.)

    Every word a player reads that this stage adds is here: the labels "THE ORDER", "FORCES" and "WHAT IT DOES" (Q2); the strip's
    pieces (Q4); the foot's two new lines (Q10, Q11). It adds no other. The words that go: "Thornwick holds 5 days of supply."
    (`holdsLine`; the strip says it).

    Three things of the plan's tables are settled here and are not built in this stage, each said in the as-built file:
    - A landing written under an order keeps its nine lines together, in the part `p-plan`, headed "THE LANDING \u00b7 " as now.
      They are divided among THE ORDER, FORCES and LIMITS in stage 7, with the plan paper, whose lines they share (`landingRows`).
    - A deny's distance is said in its heading and nowhere else, so a deny has no part THE ORDER.
    - The force of a carrier's and of a station order is in the heading, as now, until stage 6 makes it a blank of THE ORDER.

    The parts.
    Q1. Inside `<form class="order gives" id="paper"`, in this order: `id="p-back"`, `id="p-head"`, `id="p-title"`, `id="p-strip"`,
        `id="p-the"`, `id="p-forces"`, `id="p-plan"`, `id="p-limits"`, `id="p-does"`, `id="p-hands"`, `id="o-pv"`, `id="o-dry-says"`,
        `id="p-says"`, `id="p-foot"`. Inside `p-foot`, in this order: `id="p-reading-line"`, `id="p-limits-line"`, `id="p-needs"`,
        `id="p-acts-t"`, `id="p-sign"`, `id="p-dry"`, `id="p-cancel"`.
        (Amended Nov 30, 2026, decision 0252, stage 3: the order stands. Two wrappers are added that the order passes through: `p-col-a` opens before
        `p-the` and closes after `p-plan`, and `p-col-b` opens before `p-limits` and closes after `p-hands` (T1).)
    Q2. Three parts have a label that is their first child, and each is a `div` of the class `pp`:
        `p-the`: `<span class="pl" id="p-the-l">THE ORDER</span>`, then `p-staff` (with `o-patrol` and `o-supply`), `p-force` and
        `p-unit`, as they were. `p-face`, `p-summary` and `p-costs` are no longer inside it.
        `p-forces`: `<span class="pl" id="p-forces-l">FORCES</span>`, then `<div id="p-face"></div>`.
        `p-does`: `<span class="pl" id="p-does-l">WHAT IT DOES</span>`, then `p-summary` and `p-costs`.
        `p-hands`, `p-limits`, `p-plan` and `o-pv` keep their own labels and markup.
    Q3. A part with nothing in it is not drawn, and no line says why. One new function, `showParts()`, called by `paperShow`, at the
        end of `drawLimits`, by `showPatrol` and by `showSupply`, sets: `p-the` hidden unless `p-force` or `p-unit` is shown or
        `o-patrol` or `o-supply` is shown; `p-forces` hidden unless `p-face` has a child; `p-does` hidden unless the paper is a direct
        order (`force`, `air`, `land`, `boat`). So, of the orders to the staff, a patrol and a supply order have THE ORDER and no
        other has; every kind with a forces line or a source has FORCES, and a station order and a carrier's order have not; a
        change of limits, a give-back and a written landing have THE ORDER, which holds their sentence (it is in `p-unit`, as it
        was); a direct order has THE ORDER, WHAT IT DOES and IN WHOSE HANDS and neither FORCES, YOUR PLAN nor LIMITS.

    The strip.
        (Amended Dec 1, 2026, decision 0252, stage 6: a station order and a carrier's order have THE ORDER, which holds the blank of their force, and
        an order against a contact has it for the distance round the force: V4 and V9 of `every_order_has_a_paper`.)
    Q4. `stripWords(t)`, a new pure function beside the limits model, gives the strip's pieces as a list of strings, run in node
        with the page's own `commas`, `dayCount`, `aboutTons` and `daysOld` beside it:
        - {kind: 'own', men: 1000, supply_t: '25', dos: {days: '5', planned_use_t: '5'}} is ["1,000 men", "25 t of supply",
          "5 days at 5 t a day"].
        - the same with from: {name: 'Saltmere', nm: 200} adds "200 miles by sea from Saltmere" as its last piece.
        - {kind: 'own', men: 0, supply_t: '1200', dos: {days: null}} is ["1,200 t of supply"]: no men, no piece; no figure of
          days, no piece.
        - {kind: 'enemy', est: {men: 2000, day: 5, age_days: 3}} is ["About 2,000 men", "Report 3 days old"]; with est: {men:
          2000, day: 0} it is ["About 2,000 men", "Told at the start; not seen since"]; with no `est` it is []; with from: {name:
          'Saltmere', nm: 560} the miles are the last piece, as for a base of ours.
        - {kind: 'waters', from: {name: 'Lunga', nm: 120}} is ["120 miles by sea from Lunga"]; with no `from` it is [].
        Every piece but the miles is in the words the thing's card uses (`cardBase`, `cardPlace`).
    Q5. The strip is `<div id="p-strip" hidden></div>`, drawn by one function, `drawStrip()`: its pieces joined by " \u00b7 ", and
        hidden where there is none. For a new order to the staff the pieces are `stripWords` of the draft's place: for a base of
        ours its men (the men ashore of the side's land units in its hex, as MEN ASHORE on its card counts them), its `supply_t`
        and its `days_of_supply`; for an enemy place the estimate the side holds of its men, if any (`M.estimates`). `from` is,
        for a base or an enemy place, the source once one is named (`lim.source`), and for waters the nearest base of ours by
        `hexDist`; its miles are the `distance_nm` of one call of `measure`, `{question: 'sea_route', from: 'base:N', to: the
        place's hex}`, and the piece is left out while the answer is awaited, where no route is found, and where no source is
        named. The call is made again when the source changes, and an answer for a source since changed is dropped. On a change of
        limits and a give-back the strip is the place of the order as a link (`placeLink`), on a written landing the landing's
        place, and on a direct order where the unit lies, as the Where row of its card has it; hidden where there is no place.
        (Said by the architect on reading pull request 857: where a unit has no place the strip says what its card's Where row
        says, "aboard ship" for a land unit afloat, the ship for an air group aboard one, "Not yet on the map" or "Gone home" for
        a boat; these are the cards' words and none is new. A give-back whose order has no place of its own, an island's, has the
        landing's place.)
        `openPaper` and `dropPaper` empty and hide it.
    Q6. `holdsLine` and `id="o-holds"` are gone from the page's text.

    What stands where.
    Q7. On a new order to the staff `drawLimits` draws the keys of `faceKeys(kind)` into `p-face` and the rest into
        `p-limits-body`, as L4 has them; nothing of it changes but that `p-face` is in `p-forces`.
    Q8. YOUR PLAN is shown when it was (P1) and stands between FORCES and LIMITS. The landing's paper shows `p-plan` with its
        nine lines, as now, and neither `p-forces` nor `p-limits`.
    Q9. On the change-of-limits paper `drawLimits` draws a key of `FORCES_LINES` into `p-face` and any other key into
        `p-limits-body`; `openLimitPaper` shows LIMITS where the line changed is not a forces line; no row of rank is drawn, and
        `p-limits-line` stays hidden. On opening, the focus goes to the first control of the line, wherever it is drawn.

    The foot.
    Q10. The foot's first child is `<button type="button" class="quiet" id="p-reading-line" hidden></button>`: the reading's head
        sentence. One new function, `sayReading(words, bad)`, gives it its words and shows it, or hides it where `words` is
        empty, and sets the class `bad` on it where `bad` is true (drawn in the warning ink, `var(--enemy)`, by one rule,
        `#p-foot #p-reading-line.bad`). Its words are `footReading(words)`, a new pure function: a sentence that ends in a colon
        ends in a full stop, and any other is as it is. footReading("The staff would give these orders:") is "The staff would
        give these orders."; footReading("The staff would take it up in these tasks:") is "The staff would take it up in these
        tasks."; footReading("Nothing can serve this order yet.") is itself; footReading("") is "". It is called with: the
        reading's head line and whether it is in the warning ink, in `readingView`; "Asking the staff." wherever the page writes
        that into `o-preview`; "The staff refuses it." and true wherever the page writes "The staff refuses it: " and its reason
        there; and "" wherever the reading's place is emptied (`limAsk` and `askPreview` while something is missing). That is in
        `readingView`, `limAsk`, `askPreview`, `askLimitPreview`, `askGiveBack` and `askLanding`. Its click brings `o-pv` into view
        (`scrollIntoView`). It is hidden on a direct order, and by `openPaper` and `dropPaper`.
    Q11. `<div id="p-needs" hidden></div>` says what a new order to the staff still needs, from `needsWords(kind, keys)`, a new pure
        function inside the limits model, `keys` being what `missing` gives: needsWords('keep_supplied', ['floor', 'ships',
        'source']) is "Not yet given: the days of supply, a ship, the source."; ('keep_supplied', ['source']) is "Not yet given:
        the source."; ('hold', ['ships', 'air_groups', 'land_units', 'source']) is "Not yet given: ships and forces, air groups,
        land units, the source."; ('patrol', ['submarines']) is "Not yet given: boats."; ('deny', ['ships', 'air_groups']) is
        "Not yet given: ships and forces, air groups."; with [] it is "". It is said again at every change (`limAsk`), in the
        paper's plain ink, hidden where it is empty and on every other kind of paper. The sentences beside the empty blanks ("No
        ship named yet." and the rest) stand as they were.
    Q12. The foot is held at the bottom of the paper at every width: the page's style holds `#paper .pfoot { position: sticky;
        bottom: -14px; background: var(--paper); margin-bottom: -14px; padding-bottom: 14px; }` outside any `@media`, and no longer
        holds `@media (min-width: 760px) { #paper .pfoot {`. (Mended by the architect on reading pull request 857: the statement first
        had `bottom: 0`, as the rule had from decision 0240. With that the foot is held 14 px above the paper's edge, the depth of
        the paper's own padding, and what scrolls shows through under the buttons; tried in the browser, `-14px` holds it at the
        edge, stuck and at the paper's end.)

    What does not change.
    Q13. What any order sends, key for key; the limits model but for `needsWords`; the head line and the heading (A4 to A11); the
        rows of FORCES and LIMITS and how each is answered; the row of rank and the foot's line of limits (L6, L8); the reading
        itself, its tree and its folds; SIGN AND SEND, DRY RUN and TEAR UP and their keys; NOT SENT and the question before a draft
        is torn up, which stand directly above the foot; the paper's width and where it lies (stage 3); the cards, the plan paper
        and THE ORDERS.
    Q14. `docs/rules/differences.md` has row 88, written by the architect with these statements: a deny's heading on its draft says
        its distance and its words once signed do not. This check reads no Markdown and does not hold it."""
    print("-- one paper for every order: the seven parts in one order, the strip, the foot's lines, the foot held", flush=True)
    import re
    text = page_text()
    start = text.index('<form class="order gives" id="paper"')
    form = text[start:text.index("</form>", start)]
    css = text[:text.index("</style>")]
    # Q1
    parts = ['id="p-back"', 'id="p-head"', 'id="p-title"', 'id="p-strip"', 'id="p-the"', 'id="p-forces"', 'id="p-plan"', 'id="p-limits"', 'id="p-does"', 'id="p-hands"', 'id="o-pv"', 'id="o-dry-says"', 'id="p-says"', 'id="p-foot"']
    at = [form.find(p) for p in parts]
    check(all(a >= 0 for a in at) and at == sorted(at), "Q1: the paper's parts are in one order: the way back, the head line, the heading, the strip, THE ORDER, FORCES, YOUR PLAN, LIMITS, WHAT IT DOES, in whose hands, the reading, the dry run's line, what was sent, the foot")
    foot = form[form.index('id="p-foot"'):]
    fat = [foot.find(p) for p in ('id="p-reading-line"', 'id="p-limits-line"', 'id="p-needs"', 'id="p-acts-t"', 'id="p-sign"', 'id="p-dry"', 'id="p-cancel"')]
    check(all(a >= 0 for a in fat) and fat == sorted(fat), "Q1: the foot holds, in order, the reading's sentence, the limits' line, what is not yet given, when the order acts, SIGN AND SEND, DRY RUN and TEAR UP")
    # Q2
    the = form[form.index('id="p-the"'):form.index('id="p-forces"')]
    check(form.count('<div class="pp" id="p-the">') == 1 and '<div class="pp" id="p-the"><span class="pl" id="p-the-l">THE ORDER</span>\n    <div id="p-staff"' in form
          and the.index('id="p-staff"') < the.index('id="p-force"') < the.index('id="p-unit"') and the.index('id="o-patrol"') < the.index('id="o-supply"') < the.index('id="p-force"')
          and not any(i in the for i in ('id="p-face"', 'id="p-summary"', 'id="p-costs"')),
          "Q2: THE ORDER is a part with its label first, then the staff's blanks, the force's and the unit's, and holds neither the face, the summary nor the costs")
    check('<div class="pp" id="p-forces" hidden><span class="pl" id="p-forces-l">FORCES</span><div id="p-face"></div></div>' in form
          and re.search(r'<div class="pp" id="p-does" hidden><span class="pl" id="p-does-l">WHAT IT DOES</span><div id="p-summary"[^>]*></div><div id="p-costs"[^>]*></div></div>', form) is not None
          and '<div class="pp" id="p-hands" hidden><span class="pl">IN WHOSE HANDS</span>' in form and 'id="p-limits-sum">LIMITS</span>' in form and 'id="p-plan-sum">YOUR PLAN</span>' in form
          and 'id="o-pv-sum">THE STAFF' in form,
          "Q2: FORCES holds the face and nothing else; WHAT IT DOES holds the summary then the costs; IN WHOSE HANDS, YOUR PLAN, LIMITS and the reading keep their own labels")
    # Q3: showParts, run in node on each kind of paper
    for caller, header in (("paperShow", "  function paperShow() {"), ("drawLimits", "  function drawLimits(focusId) {"), ("showPatrol", "  function showPatrol() {"), ("showSupply", "  function showSupply() {")):
        check("showParts()" in cut_function(text, header), f"Q3: {caller} calls showParts()")
    check(re.search(r"showParts\(\)", cut_function(text, "  function drawLimits(focusId) {").rstrip().rsplit("\n", 2)[-2]) is not None, "Q3: drawLimits calls showParts() at its end")
    parts_code = cut_function(text, "  function showParts() {") + r"""
Object.defineProperty(Node.prototype, 'firstChild', { get() { return this.kids[0] || null; } });
Object.defineProperty(Node.prototype, 'classList', { get() { return { toggle: () => {} }; } });
let paper = null;
const IDS = ['p-the', 'p-forces', 'p-does', 'p-plan', 'p-staff', 'p-force', 'p-unit', 'o-patrol', 'o-supply', 'o-follow', 'o-force', 'p-face'];
function paperOf(kind, shown, face) { IDS.forEach(i => { $(i).hidden = true; $(i).kids = []; }); shown.forEach(i => { $(i).hidden = false; }); if (face) $('p-face').appendChild(new Node('div')); paper = { kind }; showParts(); return IDS.slice(0, 3).filter(i => !$(i).hidden).map(i => i.slice(2)); }
function main() {
  return { patrol: paperOf('staff', ['p-staff', 'o-patrol'], true), supply: paperOf('staff', ['p-staff', 'o-supply'], true), hold: paperOf('staff', ['p-staff'], true), station: paperOf('staff', ['p-staff'], false), cover: paperOf('staff', ['p-staff'], true),
           limitForces: paperOf('limit', ['p-unit'], true), limitOther: paperOf('limit', ['p-unit'], false), giveback: paperOf('giveback', ['p-unit'], false), landing: paperOf('landing', ['p-unit'], false),
           force: paperOf('force', ['p-force'], false), air: paperOf('air', ['p-unit'], false), land: paperOf('land', ['p-unit'], false), boat: paperOf('boat', ['p-unit'], false),
           staleSupply: paperOf('force', ['p-force'], false) };
}
"""
    sp = run_in_node(parts_code, None)
    want = {"patrol": ["the", "forces"], "supply": ["the", "forces"], "hold": ["forces"], "station": [], "cover": ["forces"], "limitForces": ["the", "forces"], "limitOther": ["the"], "giveback": ["the"], "landing": ["the"],
            "force": ["the", "does"], "air": ["the", "does"], "land": ["the", "does"], "boat": ["the", "does"], "staleSupply": ["the", "does"]}
    check(sp == want, f"Q3: showParts hides a part with nothing in it: THE ORDER where a blank of the kind is shown, FORCES where the face has a line, WHAT IT DOES on a direct order only ({sp})")
    # Q4: stripWords, run in node with the page's own commas, dayCount, aboutTons and daysOld
    strip_code = "".join(cut_function(text, f"  function {h}(") + "\n" for h in ("commas", "dayCount", "aboutTons", "daysOld", "stripWords")) + r"""
function main() {
  const own = { kind: 'own', men: 1000, supply_t: '25', dos: { days: '5', planned_use_t: '5' } }, enemy = { kind: 'enemy', est: { men: 2000, day: 5, age_days: 3 } };
  return [stripWords(own), stripWords(Object.assign({}, own, { from: { name: 'Saltmere', nm: 200 } })), stripWords({ kind: 'own', men: 0, supply_t: '1200', dos: { days: null } }),
          stripWords(enemy), stripWords({ kind: 'enemy', est: { men: 2000, day: 0 } }), stripWords({ kind: 'enemy' }), stripWords({ kind: 'enemy', est: { men: 2000, day: 5, age_days: 3 }, from: { name: 'Saltmere', nm: 560 } }),
          stripWords({ kind: 'waters', from: { name: 'Lunga', nm: 120 } }), stripWords({ kind: 'waters' })];
}
"""
    sw = run_in_node(strip_code, None)
    check(sw == [["1,000 men", "25 t of supply", "5 days at 5 t a day"], ["1,000 men", "25 t of supply", "5 days at 5 t a day", "200 miles by sea from Saltmere"], ["1,200 t of supply"],
                 ["About 2,000 men", "Report 3 days old"], ["About 2,000 men", "Told at the start; not seen since"], [], ["About 2,000 men", "Report 3 days old", "560 miles by sea from Saltmere"],
                 ["120 miles by sea from Lunga"], []], f"Q4: stripWords gives a base of ours its men, supply and days of supply, an enemy place the estimate and its age, waters nothing but the miles ({sw})")
    # Q5: the strip, drawn by drawStrip, run in node with a stand-in for the tool
    check('<div id="p-strip" hidden></div>' in form, "Q5: the strip is <div id=\"p-strip\" hidden></div>")
    draw_code = "".join(cut_function(text, f"  function {h}(") + "\n" for h in ("cleanName", "num", "nm", "hexDist", "sameHex", "commas", "dayCount", "aboutTons", "daysOld", "stripWords", "stripClear", "stripTarget", "stripFrom", "asPlace", "drawStrip", "draftPlace")) \
        + re.search(r"^  var stripKey = .*$", text, re.M).group(0) + "\n" + r"""
function taskHex(i) { return i.hex || null; } function airPlace(x) { return x.place || null; }
function placeLink(pl) { const n = new Node('span'); n.own = 'link:' + pl.q + ',' + pl.r; return n; } function rich(tag, cls, t) { const n = new Node(tag); n.own = 'rich:' + t; return n; }
let paper = { kind: 'staff' }, draft = null, lim = { source: null }, limCtx = null; const calls = [], waiting = [];
function api(tool, args) { calls.push([tool, args]); return new Promise(res => waiting.push(res)); }
const tick = () => new Promise(r => setTimeout(r, 0));
const shown = () => { const b = $('p-strip'); return b.hidden ? null : b.textContent; };
async function main() {
  const out = {}; M.names = { 'base:1': 'Saltmere', 'base:2': 'Thornwick', 'base:3': 'Lunga' }; M.estimates = []; M.units = [{ men_ashore: 1000, place: { q: 1, r: 1 } }]; M.forces = []; M.air = []; M.boats = [];
  M.bases = [{ base: { handle: 'base:1' }, place: { q: 5, r: 5 } }, { base: { handle: 'base:2' }, place: { q: 1, r: 1 }, supply_t: '25', days_of_supply: { days: '5', planned_use_t: '5' } }, { base: { handle: 'base:3' }, place: { q: 3, r: 4 } }];
  draft = { kind: 'own', name: 'Thornwick', base: { base: { handle: 'base:2' }, place: { q: 1, r: 1 }, supply_t: '25', days_of_supply: { days: '5', planned_use_t: '5' } } };
  drawStrip(); out.noSource = [shown(), calls.length];
  lim.source = 1; drawStrip(); out.asked = [shown(), calls.length, calls[0]];
  waiting[0]({ route_found: true, distance_nm: 200 }); await tick(); out.answered = shown();
  lim.source = 3; drawStrip(); out.changed = [shown(), calls.length, calls[1][1].from]; lim.source = 1; drawStrip(); out.back = [calls.length, calls[2][1].from];
  waiting[1]({ route_found: true, distance_nm: 111 }); await tick(); out.stale = shown();
  waiting[2]({ route_found: true, distance_nm: 200 }); await tick(); out.fresh = shown();
  lim.source = 3; drawStrip(); waiting[3]({ route_found: false, distance_nm: null }); await tick(); out.noRoute = shown();
  draft = { kind: 'waters', q: 3, r: 3 }; lim.source = null; calls.length = 0; waiting.length = 0; drawStrip(); out.watersAsked = [shown(), calls[0] && calls[0][1]];
  waiting[0]({ route_found: true, distance_nm: 120 }); await tick(); out.waters = shown();
  draft = { kind: 'enemy', name: 'Rabaul', base: { base: { handle: 'base:9' }, place: { q: 7, r: 7 } } }; M.estimates = [{ place: { q: 7, r: 7 }, men: 2000, day: 5, age_days: 3 }]; lim.source = 1; calls.length = 0; waiting.length = 0; drawStrip();
  out.enemy = [shown(), calls[0] && calls[0][1]]; waiting[0]({ route_found: true, distance_nm: 560 }); await tick(); out.enemyMiles = shown();
  const link = (kind, setup) => { paper = { kind }; limCtx = null; setup(); drawStrip(); const b = $('p-strip'); return b.hidden ? null : b.textContent; };
  out.limit = link('limit', () => { limCtx = { top: { hex: [2, 2] } }; }); out.limitNone = link('limit', () => { limCtx = { top: { island: 1 } }; });
  M.state = { intents: [{ number: 4, hex: [6, 6] }] };
  out.giveback = link('giveback', () => { paper.give = { root: 4, hex: [9, 9] }; }); out.givebackLanding = link('giveback', () => { paper.give = { root: 5, hex: [9, 9] }; });
  out.landing = link('landing', () => { paper.landing = { hex: [8, 7] }; });
  M.forces = [{ task_force: { handle: 'task_force:1' }, place: { q: 4, r: 4 } }]; M.units = [{ land_unit: { handle: 'land_unit:1' }, place: { q: 2, r: 1 } }, { land_unit: { handle: 'land_unit:2' }, place: null }];
  M.air = [{ air_group: { handle: 'air_group:1' }, place: { q: 1, r: 0 } }, { air_group: { handle: 'air_group:2' }, location: { handle: 'ship:3' } }];
  M.boats = [{ submarine: { handle: 'submarine:1' }, place: { q: 0, r: 5 }, state: 'on station' }];
  out.force = link('force', () => { paper.unit = 'task_force:1'; }); out.land = link('land', () => { paper.unit = 'land_unit:1'; }); out.landAboard = link('land', () => { paper.unit = 'land_unit:2'; });
  out.air = link('air', () => { paper.unit = 'air_group:1'; }); out.airAboard = link('air', () => { paper.unit = 'air_group:2'; }); out.boat = link('boat', () => { paper.unit = 'submarine:1'; });
  paper = { kind: 'staff' }; draft = { kind: 'own', base: { base: { handle: 'base:2' }, place: { q: 1, r: 1 } } }; lim.source = 1; drawStrip(); stripClear(); out.cleared = [shown(), $('p-strip').hidden]; waiting[waiting.length - 1]({ route_found: true, distance_nm: 5 }); await tick(); out.dropped = shown();
  return out;
}
"""
    ds = run_in_node(draw_code, None)
    men = "1,000 men · 25 t of supply · 5 days at 5 t a day"
    m_call = {"question": "sea_route", "from": "base:1", "to": {"q": 1, "r": 1}}
    check(ds["noSource"] == [men, 0] and ds["asked"] == [men, 1, ["measure", m_call]] and ds["answered"] == men + " · 200 miles by sea from Saltmere",
          f"Q5: a base of ours has no miles and no call while no source is named; naming one asks `measure` sea_route once, from the source's handle to the place's hex, and the miles come when it answers ({ds['noSource']}, {ds['asked']}, {ds['answered']})")
    check(ds["changed"] == [men, 2, "base:3"] and ds["back"] == [3, "base:1"] and ds["stale"] == men and ds["fresh"] == men + " · 200 miles by sea from Saltmere" and ds["noRoute"] == men,
          f"Q5: the call is made again when the source changes, an answer for a source since changed is dropped, and where no route is found there are no miles ({ds['changed']}, {ds['stale']}, {ds['fresh']}, {ds['noRoute']})")
    check(ds["watersAsked"] == [None, {"question": "sea_route", "from": "base:3", "to": {"q": 3, "r": 3}}] and ds["waters"] == "120 miles by sea from Lunga",
          f"Q5: for waters the miles are from the nearest base of ours, which is the strip's only piece ({ds['watersAsked']}, {ds['waters']})")
    check(ds["enemy"][0] == "About 2,000 men · Report 3 days old" and ds["enemy"][1] == {"question": "sea_route", "from": "base:1", "to": {"q": 7, "r": 7}} and ds["enemyMiles"] == "About 2,000 men · Report 3 days old · 560 miles by sea from Saltmere",
          f"Q5: an enemy place says the estimate the side holds and its age, and the miles from the source once one is named ({ds['enemy']}, {ds['enemyMiles']})")
    check(ds["limit"] == "link:2,2" and ds["limitNone"] is None and ds["giveback"] == "link:6,6" and ds["givebackLanding"] == "link:9,9" and ds["landing"] == "link:8,7",
          f"Q5: a change of limits and a give-back have the order's place as a link, a written landing the landing's place, and none is drawn where the order has no place ({ds['limit']}, {ds['limitNone']}, {ds['giveback']}, {ds['givebackLanding']}, {ds['landing']})")
    check([ds["force"], ds["land"], ds["landAboard"], ds["air"], ds["airAboard"], ds["boat"]] == ["link:4,4", "link:2,1", "aboard ship", "link:1,0", "rich:ship:3", "link:0,5"],
          f"Q5: a direct order has where the unit lies, as the Where row of its card has it ({[ds['force'], ds['land'], ds['landAboard'], ds['air'], ds['airAboard'], ds['boat']]})")
    check(ds["cleared"] == [None, True] and ds["dropped"] is None, f"Q5: clearing the strip empties and hides it, and an answer that comes after is dropped ({ds['cleared']}, {ds['dropped']})")
    check("stripClear()" in cut_function(text, "  function openPaper(kind, o) {") and "stripClear()" in cut_function(text, "  function dropPaper() {"), "Q5: openPaper and dropPaper empty and hide the strip")
    # Scoped to drawStrip: the claim is that the strip makes one call, of `measure`, and no other. The page has other `measure sea_route`
    # calls elsewhere (the force paper's list of bases to base a force at), so a count over the whole page would say nothing of the strip.
    strip = cut_function(text, "  function drawStrip() {")
    check(strip.count("api('measure', { question: 'sea_route'") == 1 and strip.count("api(") == 1,
          "Q5: the strip makes one call of `measure` and no other call of any tool")
    # Q6
    check("holdsLine" not in text and "o-holds" not in text and "holds 5 days of supply" not in text, "Q6: holdsLine and o-holds are gone from the page's text")
    # Q7 and Q9: drawLimits on a new order and on the change-of-limits paper, run in node
    names = ["cleanName", "num", "hexDist", "hexWords", "limRow", "limHead", "limRadio", "riskLine", "limRankLine", "limLine", "limPart", "limKind", "drawLimits", "forgetLines", "limSummary", "toggled", "showParts"]
    model = text[text.index("  var LIMITS_OFFERED"):text.index("  // ---- end of the limits model ----")]
    code = "".join(cut_function(text, f"  function {h}(") + "\n" for h in names) + model + re.search(r"^  var SET_LINES = .*$", text, re.M).group(0) + "\n" + re.search(r"^  var LINES = .*$", text, re.M).group(0) + "\n" + r"""
function dateOf() { return ''; } const hexes = [];
Object.defineProperty(Node.prototype, 'dataset', { get() { return this._ds || (this._ds = {}); } }); Object.defineProperty(Node.prototype, 'firstChild', { get() { return this.kids[0] || null; } });
Object.defineProperty(Node.prototype, 'classList', { get() { const n = this; return { add: c => { n.className = (n.className + ' ' + c).trim(); }, contains: c => n.className.split(' ').indexOf(c) >= 0, toggle: () => {} }; } });
Node.prototype.addEventListener = function () {}; Node.prototype.contains = function () { return false; }; Node.prototype.querySelector = function () { return null; }; Node.prototype.focus = function () {};
document.activeElement = null; document.createElement = tag => new Node(tag);
let paper = null, draft = null, lim = null, limCtx = null, limMarked = null, picking = false;
const clock = { at: 'dusk' }; M.day = 1; M.lastDay = 5; M.forces = []; M.units = []; M.state = { intents: [] }; M.bases = []; M.air = []; M.boats = [];
function readOrders() {} function drawOrderLine() {} function needLine(key) { return limRow(key, key); } function kindLine(key) { return limRow(key, key); } function chooseLine(key) { return limRow(key, key); } function sourceLine() { return limRow('source', 'source'); } function lineItems() { return []; } let listLine = {}; let listKey = null; function listSync() {} function closeList() {}
function areaLine() { return limRow('area', 'area'); } function targetsLine() { return limRow('targets', 'targets'); } function protectedLine() { return limRow('protected', 'protected'); }
function limShips() { return []; } function limAir() { return []; } function limUnits() { return []; } function limBoats() { return []; } function limSet() {} function limBack() { return el('span'); } function lineBody() {}
function leftWords() { return ''; } function limSupplyShips() { return []; }
function drawn(kind, ctx) {
  ['p-limits-body', 'p-face', 'p-forces', 'p-limits', 'p-staff', 'p-force', 'p-unit', 'o-patrol', 'o-supply', 'o-follow', 'o-force', 'p-the', 'p-does'].forEach(i => { made[i] = new Node('div'); made[i].hidden = true; });
  paper = { kind: ctx ? 'limit' : 'staff' }; limCtx = ctx; made['p-unit'].hidden = !ctx; if (!ctx) { draft = { ends: [['x', { intent_kind: kind }]], end: 0 }; made['p-staff'].hidden = false; }
  lim = newLim(); drawLimits();
  return { face: made['p-face'].kids.map(k => k.dataset.key), body: made['p-limits-body'].kids.map(k => k.dataset.key), forces: !made['p-forces'].hidden };
}
function main() {
  const out = {};
  out.supply = drawn('keep_supplied', null); out.hold = drawn('hold', null); out.station = drawn('stand_at', null); out.patrol = drawn('patrol', null);
  out.limForces = drawn(null, { kind: 'hold', keys: ['ships', 'air_groups', 'land_units', 'source'] }); out.limRisk = drawn(null, { kind: 'hold', keys: ['risk'] }); out.limTargets = drawn(null, { kind: 'hold', keys: ['targets'] });
  out.limSource = drawn(null, { kind: 'keep_supplied', keys: ['ships', 'source'] });
  return out;
}
"""
    dl = run_in_node(code, None)
    check(dl["supply"] == {"face": ["ships", "source"], "body": ["risk", "area", "protected", "rank"], "forces": True} and dl["hold"] == {"face": ["ships", "air_groups", "land_units", "source"], "body": ["risk", "targets", "rank"], "forces": True}
          and dl["station"] == {"face": [], "body": ["risk", "rank"], "forces": False} and dl["patrol"] == {"face": ["submarines"], "body": ["rank"], "forces": True},
          f"Q7: on a new order to the staff the forces lines and the source are drawn into p-face (so FORCES is shown) and the rest into p-limits-body, as L4 has them; a station order has no FORCES ({dl['supply']}, {dl['hold']}, {dl['station']}, {dl['patrol']})")
    check(dl["limForces"] == {"face": ["ships", "air_groups", "land_units", "source"], "body": [], "forces": True} and dl["limSource"] == {"face": ["ships", "source"], "body": [], "forces": True}
          and dl["limRisk"] == {"face": [], "body": ["risk"], "forces": False} and dl["limTargets"] == {"face": [], "body": ["targets"], "forces": False},
          f"Q9: the change-of-limits paper draws a key of FORCES_LINES into p-face and any other key into p-limits-body, and no row of rank ({dl['limForces']}, {dl['limRisk']}, {dl['limTargets']})")
    lp = cut_function(text, "  function openLimitPaper(root, key, back) {")
    check("$('p-limits').hidden = group === 'forces'" in lp and "p-limits-line" not in lp and "limRankLine" not in lp and "drawStrip()" in lp
          and "[$('p-face'), $('p-limits-body')].map(function (b) { return b.querySelector('input:checked, select, input, button'); })" in lp,
          "Q9: openLimitPaper shows LIMITS where the line changed is not a forces line, draws no foot line and no rank, and puts the focus on the first control of the line wherever it is drawn")
    # Q8
    land = cut_function(text, "  function openLanding(order, hex) {")
    check("$('p-plan').hidden = false" in land and "p-limits" not in land and "p-forces" not in land and form.index('id="p-forces"') < form.index('id="p-plan"') < form.index('id="p-limits"'),
          "Q8: YOUR PLAN stands between FORCES and LIMITS; a written landing's paper shows YOUR PLAN with its nine lines, and neither FORCES nor LIMITS")
    # Q10
    check('<button type="button" class="quiet" id="p-reading-line" hidden></button>' in foot and re.search(r"#p-foot #p-reading-line\.bad \{[^}]*color: var\(--enemy\)", css) is not None and css.count("#p-reading-line.bad") == 1,
          "Q10: the foot's first child is the quiet button p-reading-line, hidden, drawn in the warning ink by one rule where it is bad")
    say_code = "".join(cut_function(text, f"  function {h}(") + "\n" for h in ("footReading", "sayReading")) + r"""
Object.defineProperty(Node.prototype, 'classList', { get() { const n = this; return { add: c => { if (n.className.split(' ').indexOf(c) < 0) n.className = (n.className + ' ' + c).trim(); }, remove: c => { n.className = n.className.split(' ').filter(x => x !== c).join(' '); } }; } });
function main() {
  const b = $('p-reading-line'), say = (w, bad) => { sayReading(w, bad); return [b.textContent, b.hidden, b.className]; };
  return { foot: ["The staff would give these orders:", "The staff would take it up in these tasks:", "Nothing can serve this order yet.", ""].map(footReading),
           a: say('The staff would give these orders:'), refused: say('The staff refuses it.', true), nothing: say('Nothing can serve this order yet.', true), after: say('Asking the staff.'), emptied: say('') };
}
"""
    sr = run_in_node(say_code, None)
    check(sr["foot"] == ["The staff would give these orders.", "The staff would take it up in these tasks.", "Nothing can serve this order yet.", ""], f"Q10: footReading makes a colon a full stop and leaves any other sentence as it is ({sr['foot']})")
    check(sr["a"] == ["The staff would give these orders.", False, ""] and sr["refused"] == ["The staff refuses it.", False, "bad"] and sr["nothing"] == ["Nothing can serve this order yet.", False, "bad"]
          and sr["after"] == ["Asking the staff.", False, ""] and sr["emptied"][:2] == ["", True],
          f"Q10: sayReading gives the button its words and shows it, hides it for none, and sets the class bad only where bad is true ({sr})")
    reading = cut_function(text, "  function readingView(out, p, e, own) {")
    refusals = text.count("'The staff refuses it: '")
    asks = [cut_function(text, f"  function {h}(") for h in ("limAsk", "askPreview", "askLimitPreview", "askGiveBack", "askLanding", "endChanged")]
    check("sayReading(lead.text, lead.bad)" in reading and text.count("sayReading('The staff refuses it.', true); out.textContent = 'The staff refuses it: '") == refusals == 8
          and all("sayReading('Asking the staff.')" in a or "sayReading(wait ? '' : 'Asking the staff.')" in a for a in asks) and "sayReading('')" in cut_function(text, "  function askPreview() {") and "sayReading(wait ? ''" in asks[0],
          f"Q10: the foot says the reading's head line and whether it is bad, \"Asking the staff.\" wherever the reading's place says it, \"The staff refuses it.\" and bad wherever it says it refuses ({refusals} places), and nothing where the reading's place is emptied")
    check("sayReading('')" in cut_function(text, "  function openPaper(kind, o) {") and "sayReading('')" in cut_function(text, "  function dropPaper() {")
          and "$('o-pv').scrollIntoView" in text[text.index("$('p-reading-line').addEventListener('click'"):][:200] or "pv.scrollIntoView" in text[text.index("$('p-reading-line').addEventListener('click'"):][:260],
          "Q10: openPaper and dropPaper hide the foot's sentence, and its click brings the reading into view")
    # Q11
    needs_code = cut_function(text, "  function needsWords(kind, keys) {") + "\n" + re.search(r"^  var NEEDS_WORD = .*$", text, re.M).group(0) + r"""
function main() { return [needsWords('keep_supplied', ['floor', 'ships', 'source']), needsWords('keep_supplied', ['source']), needsWords('hold', ['ships', 'air_groups', 'land_units', 'source']), needsWords('patrol', ['submarines']), needsWords('deny', ['ships', 'air_groups']), needsWords('hold', [])]; }
"""
    nw = run_in_node(needs_code, None)
    check(nw == ["Not yet given: the days of supply, a ship, the source.", "Not yet given: the source.", "Not yet given: ships and forces, air groups, land units, the source.", "Not yet given: boats.", "Not yet given: ships and forces, air groups.", ""],
          f"Q11: needsWords says what the order still needs, in the order `missing` gives it ({nw})")
    model_text = text[text.index("  var LIMITS_OFFERED"):text.index("  // ---- end of the limits model ----")]
    need_fn = cut_function(text, "  function limNeeds() {")
    check('<div id="p-needs" hidden></div>' in foot and "function needsWords(" in model_text and "needsWords(k, missing(k, lim, supplyFloor(), draftForce()))" in need_fn and "paper.kind === 'staff'" in need_fn
          and "limNeeds()" in cut_function(text, "  function limAsk() {") and "limNeeds()" in cut_function(text, "  function endChanged() {") and "sayNeeds('')" in cut_function(text, "  function openPaper(kind, o) {") and "sayNeeds('')" in cut_function(text, "  function dropPaper() {")
          and text.count("No ship named yet.") == 1,
          "Q11: p-needs is in the foot, drawn from needsWords of `missing` at every change and on a new order to the staff only, in the paper's plain ink; the sentences beside the blanks stand")
    # Q12
    held = "#paper .pfoot { position: sticky; bottom: -14px; background: var(--paper); margin-bottom: -14px; padding-bottom: 14px; }"
    check(css.count(held) == 1 and css[:css.index(held)].count("{") == css[:css.index(held)].count("}") and "@media (min-width: 760px) { #paper .pfoot {" not in css,
          "Q12: the foot is held at the bottom of the paper at every width: its rule stands outside every @media")
    # Q13, where this check can hold it: the pieces that stay
    check("function limRankLine()" in text and "'Limits · ' + foldLine(kind, lim)" in cut_function(text, "  function limSummary() {") and "limitBodies" in text and "sentLimits" in text
          and "$('p-says').textContent = ''" in text and form.index('id="p-says"') < form.index('id="p-foot"') and form.index('id="o-dry-says"') < form.index('id="p-says"'),
          "Q13: the row of rank, the foot's line of limits and what is sent stand as they were; NOT SENT and the question before a draft is torn up stand directly above the foot")
    check("width: min(400px, calc(100% - var(--sp-w) - 48px))" in css, "Q13: the paper's width is as it was (stage 3 changes it)")


def the_paper_at_three_sizes():
    """Decision 0252, stage 3: two columns and the three sizes (rule 7). The paper is two columns wide where the window has room, one
    column as now where it has not, and the whole window under 760 px; its width is its own and no longer the card's. By the page's
    text, and by the page's own `showParts` and `coverRight` run in node. Written by the architect before the build; the rules and
    figures here are his and are changed by nobody else.

    This stage adds no word a player reads, and takes none away.

    What this check can hold is the rules as text: the breakpoints, the widths, which parts are in which column. What the paper looks
    like at each width it cannot see, and is judged by eye, by the list in the as-built file ("Stage 3, as planned"). A rule that
    holds here and looks wrong there is wrong.

    The columns.
    T1. Inside the paper two wrappers are added and nothing is moved: `<div id="p-col-a">` holds `p-the`, `p-forces` and `p-plan`, in
        that order and nothing else; `<div id="p-col-b">` holds `p-limits`, `p-does` and `p-hands`, in that order and nothing else.
        `p-back`, the head, `p-strip`, `o-pv`, `o-dry-says`, `p-says` and `p-foot` are children of the paper itself. The order of
        the ids is Q1's. (Mended by the architect on reading the build, Nov 30, 2026: the reading, `o-pv` and `o-dry-says`, was in `p-col-b`. On an order whose
        reading is long the right column then ran to five times the left and half the paper stood empty; the reading now runs
        across both columns under them, which is where rule 1's order has it in one column.)
    T2. The style holds, outside any `@media`:
        `#p-col-a, #p-col-b { display: flex; flex-direction: column; gap: 10px; min-width: 0; }`
        `#p-col-a:not(:has(> :not([hidden]))), #p-col-b:not(:has(> :not([hidden]))) { display: none; }`
        so that in one column the parts flow as they did, 10 px apart as `.order` sets its children, and a wrapper with nothing
        shown takes no room.
    T3. Two columns, from 1160 px of window: the least at which the paper's columns have 720 px between them beside a stop
        column of 360 px, the paper's own padding of 32 px and margins of 48 px. (Mended by the architect on reading the build, Nov 30, 2026: the statement first had
        1128 px and `- 48px`, which left the paper's padding out of the sum, so that at 1128 px the paper touched the stop column.)
        The style holds one block, `@media (min-width: 1160px) {`, with these five rules and no other:
        `body:not(:has(#scene.picking)) #paper:not(.single) { width: min(820px, calc(100% - var(--sp-w) - 80px)); display: grid; grid-template-columns: minmax(0, 1fr) minmax(0, 1fr); column-gap: 24px; row-gap: 10px; align-content: start; }`
        `body:not(:has(#scene.picking)) #paper:not(.single) > * { grid-column: 1 / -1; }`
        `body:not(:has(#scene.picking)) #paper:not(.single) > #p-col-a { grid-column: 1; }`
        `body:not(:has(#scene.picking)) #paper:not(.single) > #p-col-b { grid-column: 2; }`
        `body.papered #prompt { right: 200px; }`
        So the way back, the head, the strip, the reading, NOT SENT and the foot run across both columns; THE ORDER, FORCES and
        YOUR PLAN are the left column; LIMITS, WHAT IT DOES and IN WHOSE HANDS the right.
    T4. A paper with nothing in one of its columns is one column at every width. `showParts()` sets the class `single` on the
        paper where `p-the`, `p-forces` and `p-plan` are all hidden, or `p-limits`, `p-does` and `p-hands` are all hidden, and takes
        it off otherwise (`$('paper').classList.toggle('single', ...)`); `dropPaper` takes it off. Run in node as Q3 runs
        `showParts`: a station order (nothing on the left), a give-back, a written landing and a change of the forces (nothing on
        the right) are `single`; a supply order, a hold, a cover, a patrol, a change of a narrowing limit and each direct order are
        not. (Mended by the architect on reading the build, Nov 30, 2026: the statement first counted the left column alone; with the reading out of the right column a
        paper can have nothing there.)
        (Amended Dec 1, 2026, decision 0252, stage 6: a station order has its force in its left column and is no longer `single`: V9 of
        `every_order_has_a_paper`.)
    T5. Between 760 px and 1159 px, and for a `single` paper, nothing of this stage applies: the paper is 400 px in one column by
        `.order`'s own rule, as A14 has it.

    The whole window.
    T6. At 760 px and under the paper takes the window. (Mended by the architect on reading the build of stage 4b, Nov 30, 2026:
        the block first opened at 759 px, a pixel short of the page's other narrow rules, which begin at 760; at 760 px the paper
        was the short card of those rules, 448 px high.) The style holds one block, `@media (max-width: 760px) {`, with these two rules and
        no other:
        `body:not(:has(#scene.picking)) #paper { left: 0; right: 0; top: 0; bottom: 0; width: auto; max-height: none; border-radius: 0; z-index: 30; }`
        `body:not(:has(#scene.picking)) #paper.abovesheet { z-index: 45; }`
        So it lies over the stop paper's head, the menus and the chart's controls, and under a paper that is read (40), but for a
        paper opened from one (`abovesheet`, 45, as now). Its foot is held at the window's bottom by Q12's rule, which is not
        changed. Its way back is `p-back`, where it has one, and TEAR UP. (Mended by the architect on reading the build, Nov 30, 2026: the second rule
        first read `#paper.abovesheet`, which the first rule out-ranks, so a change of limits opened from the plan's paper lay
        under it.)

    While a place is being picked.
    T7. While any pick is on, the canvas has the class `picking` (as now, for a course, a march, a station, the middle of Keep
        within and the source), and every rule of T3 and T6 that sizes the paper is written under `body:not(:has(#scene.picking))`.
        So during a pick the paper is the 400 px card it was before this stage, at every width, and the chart can be touched;
        when the pick ends it is the paper of T3 or T6 again. The page's script is not changed for this: no function sets a class
        for it. (Stage 5 gives the pick its slip.)

    What lies with it.
        (Amended Dec 1, 2026, decision 0252, stage 5b: the paper is not on the screen while any place is picked (J2 of `one_way_to_pick`), so the rules
        of T3 and T6 that size the paper are no longer written under `body:not(:has(#scene.picking))`: each begins `#paper`. The
        figures and the breakpoints stand. The page's style holds no `:has(#scene.picking)`.)
    T8. From 1160 px the prompt keeps the place it has with no paper (`right: 200px`, T3's fifth rule): it lies in the band above
        the paper, which begins 60 px down. Under 1160 px `body.papered #prompt` is as A14 has it.
    T9. A paper that is read, opened over the order paper, puts it by. The style holds, outside any `@media`:
        `body:has(#sheet:not([hidden])) #paper:not(.abovesheet) { visibility: hidden; }`
        The order paper is not put away: what was written is there when the paper over it is closed. A paper marked `abovesheet`
        (a change of limits, a give-back, a written landing, each opened from the plan's paper) lies over that paper, as now.
    T10. The chart does not move aside further for the wide paper than for the card: in `coverRight` a paper counts
        `Math.min(n.offsetWidth, 400)` and the card its `offsetWidth`. Run in node with stand-ins: a paper 820 wide gives 416; a
        paper 400 wide gives 416; a card 400 wide with no paper gives 416; neither shown gives 0.

    What does not change.
    T11. `.order`'s own rule, which the card keeps: its width, its place, its `max-height`. The card of what was touched is 400 px
        at every width. The rules at 1099 px and 760 px for `.order`, the stop paper, the menus and the prompt, and
        `body.prompting .order`. Q12's rule for the foot. `.sheetwrap`. The stop column.
    T12. Nothing of the page's script but `showParts`, `dropPaper` and `coverRight` (T4, T10), and nothing of what any paper says or
        sends. The markup gains the two wrappers and no other element. (Added by the architect on reading the build, Nov 30,
        2026: one more line of the script. A paper opens at its top: `openPaper` sets `$('paper').scrollTop = 0` as it shows the
        paper. It opened at the place the paper before it was scrolled to, which a longer paper made plain.)"""
    print("-- the paper at three sizes: two columns from 1160 px, one column as now, the whole window under 760 px", flush=True)
    import re
    from html.parser import HTMLParser
    text = page_text()
    start = text.index('<form class="order gives" id="paper"')
    form = text[start:text.index("</form>", start)]
    css = text[:text.index("</style>")]

    def block(header):
        """The text inside the one block that opens with `header` (an @media line), and how many such blocks there are."""
        at = css.find(header)
        depth, i = 1, at + len(header)
        while depth and i < len(css):
            depth += {"{": 1, "}": -1}.get(css[i], 0)
            i += 1
        return css[at + len(header):i - 1], css.count(header)

    def rules_of(inside):
        return [re.sub(r"\s+", " ", r).strip() for r in re.findall(r"[^{}]+\{[^{}]*\}", inside)]

    def outside_media(rule):
        return css.count(rule) == 1 and css[:css.index(rule)].count("{") == css[:css.index(rule)].count("}")

    # T1: which part is the child of which, by the page's own markup
    class Tree(HTMLParser):
        def __init__(self):
            super().__init__()
            self.stack, self.parent, self.order, self.attrs = [], {}, [], {}
        def handle_starttag(self, tag, attrs):
            a = dict(attrs)
            if a.get("id"):
                self.parent[a["id"]] = self.stack[-1] if self.stack else None
                self.order.append(a["id"])
                self.attrs[a["id"]] = a
            if tag not in ("input", "br", "img", "hr"):
                self.stack.append(a.get("id") or "")
        def handle_endtag(self, tag):
            if self.stack:
                self.stack.pop()
    tree = Tree()
    tree.feed(form)
    kids_of = lambda p: [i for i in tree.order if tree.parent.get(i) == p]
    top = kids_of("paper")
    check(kids_of("p-col-a") == ["p-the", "p-forces", "p-plan"] and kids_of("p-col-b") == ["p-limits", "p-does", "p-hands"] and top == ["p-strip", "p-col-a", "p-col-b", "o-pv", "o-dry-says", "p-list", "p-says", "p-foot"]
          and tree.parent["p-back"] == "" and tree.parent["p-head"] == "" and tree.parent["p-title"] == "",
          f"T1: p-col-a holds p-the, p-forces and p-plan and nothing else; p-col-b holds p-limits, p-does and p-hands and nothing else; the way back, the head, the strip, the reading, p-says and p-foot are the paper's own ({kids_of('p-col-a')}, {kids_of('p-col-b')}, {top})")
    check(tree.order.index("p-col-a") < tree.order.index("p-the") and tree.order.index("p-plan") < tree.order.index("p-col-b") < tree.order.index("p-limits") and tree.order.index("p-hands") < tree.order.index("o-pv") < tree.order.index("o-dry-says") < tree.order.index("p-says")
          and len([i for i in tree.order if i.startswith("p-col-")]) == 2 and form.count("<div id=\"p-col-a\">") == 1 and form.count("<div id=\"p-col-b\">") == 1,
          "T1: the two wrappers are plain divisions with an id and no class, and the ids of the parts keep Q1's order")
    # T2
    wrap1 = "#p-col-a, #p-col-b { display: flex; flex-direction: column; gap: 10px; min-width: 0; }"
    wrap2 = "#p-col-a:not(:has(> :not([hidden]))), #p-col-b:not(:has(> :not([hidden]))) { display: none; }"
    check(outside_media(wrap1) and outside_media(wrap2) and ".order { position: fixed;" in css and "display: flex; flex-direction: column; gap: 10px; }" in css[css.index(".order { position: fixed;"):][:700],
          "T2: the wrappers are columns 10 px apart, outside any @media, and a wrapper with nothing shown takes no room")
    # T3
    two, n_two = block("@media (min-width: 1160px) {")
    pick = "#paper:not(.single)"  # Dec 1, 2026, stage 5b: the rules no longer wait for the pick to be off (T7)
    five = [pick + " { width: min(820px, calc(100% - var(--sp-w) - 80px)); display: grid; grid-template-columns: minmax(0, 1fr) minmax(0, 1fr); column-gap: 24px; row-gap: 10px; align-content: start; }",
            pick + " > * { grid-column: 1 / -1; }", pick + " > #p-col-a { grid-column: 1; }", pick + " > #p-col-b { grid-column: 2; }", "body.papered #prompt { right: 200px; }"]
    check(n_two == 1 and rules_of(two) == five, f"T3: one block @media (min-width: 1160px) holds these five rules and no other ({rules_of(two)})")
    # T4
    sp = cut_function(text, "  function showParts() {")
    check("$('paper').classList.toggle('single'" in sp and "$('p-the').hidden" in sp.split("classList.toggle('single'")[1].split(";")[0] and "$('p-forces').hidden" in sp.split("classList.toggle('single'")[1].split(";")[0]
          and "$('p-plan').hidden" in sp.split("classList.toggle('single'")[1].split(";")[0] and all(("$('" + i + "').hidden") in sp.split("classList.toggle('single'")[1].split(";")[0] for i in ("p-limits", "p-does", "p-hands")) and "classList.remove('single')" in cut_function(text, "  function dropPaper() {"),
          "T4: showParts toggles the class single on the paper by whether p-the, p-forces and p-plan are all hidden or p-limits, p-does and p-hands are; dropPaper takes it off")
    parts_code = sp + r"""
Object.defineProperty(Node.prototype, 'firstChild', { get() { return this.kids[0] || null; } });
Object.defineProperty(Node.prototype, 'classList', { get() { const n = this; return { toggle: (c, on) => { const l = n.className.split(' ').filter(x => x && x !== c); if (on) l.push(c); n.className = l.join(' '); } }; } });
let paper = null;
const IDS = ['p-the', 'p-forces', 'p-does', 'p-plan', 'p-limits', 'p-hands', 'p-staff', 'p-force', 'p-unit', 'o-patrol', 'o-supply', 'o-follow', 'o-force', 'p-face'];
function paperOf(kind, shown, face) { IDS.forEach(i => { $(i).hidden = true; $(i).kids = []; }); shown.forEach(i => { $(i).hidden = false; }); if (face) $('p-face').appendChild(new Node('div')); paper = { kind }; showParts(); return /(^| )single( |$)/.test($('paper').className); }
function main() {
  return { patrol: paperOf('staff', ['p-staff', 'o-patrol', 'p-limits'], true), supply: paperOf('staff', ['p-staff', 'o-supply', 'p-limits'], true), hold: paperOf('staff', ['p-staff', 'p-limits'], true), station: paperOf('staff', ['p-staff', 'o-force', 'p-limits'], false), cover: paperOf('staff', ['p-staff', 'p-limits'], true),
           limitForces: paperOf('limit', ['p-unit'], true), limitOther: paperOf('limit', ['p-unit', 'p-limits'], false), giveback: paperOf('giveback', ['p-unit'], false), landing: paperOf('landing', ['p-unit'], false),
           force: paperOf('force', ['p-force'], false), air: paperOf('air', ['p-unit'], false), land: paperOf('land', ['p-unit'], false), boat: paperOf('boat', ['p-unit'], false),
           staleStation: paperOf('staff', ['p-staff', 'p-limits'], false), afterSingle: paperOf('staff', ['p-staff', 'o-supply', 'p-limits'], true) };
}
"""
    one = run_in_node(parts_code, None)
    check(one == {"patrol": False, "supply": False, "hold": False, "station": False, "cover": False, "limitForces": True, "limitOther": False, "giveback": True, "landing": True, "force": False, "air": False, "land": False, "boat": False, "staleStation": True, "afterSingle": False},
          f"T4: run in node, a give-back, a written landing and a change of the forces are single, and a station order (its force a line of THE ORDER, stage 6), a supply order, a hold, a cover, a patrol, a change of a narrowing limit and each direct order are not, and a paper that comes after a single one is not left single ({one})")
    # T5: nothing of this stage reaches a paper between 760 and 1127 px, or a single one
    check(css.count("@media (min-width: 1160px)") == 1 and all(r.startswith(pick) or r.startswith("body.papered #prompt") for r in rules_of(two)) and ":not(.single)" in two
          and css.count(".order { position: fixed;") == 1 and "width: min(400px, calc(100% - var(--sp-w) - 48px));" in css[css.index(".order { position: fixed;"):][:300],
          "T5: every rule of the 1160 px block needs a paper that is not single (or is the prompt's), and the one-column paper keeps .order's own width")
    # T6
    # the page has two blocks that open so: the older, of the menus and the card, and this stage's; the one held here is the one whose first rule sizes the paper
    wholes = [b for b in re.findall(r"@media \(max-width: 760px\) \{((?:[^{}]*\{[^{}]*\})*)\s*\}", css) if "#paper {" in b]
    whole, n_whole = (wholes[0] if wholes else ""), len(wholes)
    two_w = ["#paper { left: 0; right: 0; top: 0; bottom: 0; width: auto; max-height: none; border-radius: 0; z-index: 30; }", "#paper.abovesheet { z-index: 45; }"]
    check(n_whole == 1 and rules_of(whole) == two_w, f"T6: one block @media (max-width: 760px) holds these two rules and no other ({rules_of(whole)})")
    check(outside_media(wrap1) and ".sheetwrap { z-index: 40;" in css and "#paper .pfoot { position: sticky; bottom: -14px; background: var(--paper); margin-bottom: -14px; padding-bottom: 14px; }" in css,
          "T6: a paper that is read is at 40 and the foot is held by Q12's rule, which this stage leaves as it is")
    # T7
    sizing = [r for r in rules_of(two) + rules_of(whole) if "#prompt" not in r]
    check(len(sizing) == 6 and all(r.startswith("#paper") for r in sizing) and ":has(#scene.picking)" not in css and 'id="scene"' in text and "canvas.classList.add('picking')" in text and "canvas.classList.remove('picking')" in text
          and "classList.add('wide')" not in text and "classList.add('narrow')" not in text,
          f"T7 (as amended Dec 1, 2026, stage 5b): every rule of T3 and T6 that sizes the paper begins #paper and the style holds no :has(#scene.picking), and the class picking is the one the page already sets ({len(sizing)} rules)")
    # T8
    check(rules_of(two)[-1] == "body.papered #prompt { right: 200px; }" and "body.papered #prompt { right: calc(min(400px, 100% - var(--sp-w) - 48px) + 32px); }" in css
          and css.index("body.papered #prompt { right: calc(") < css.index("@media (min-width: 1160px)") and "#prompt, body.papered #prompt { top: calc(var(--sp-h, 190px) + 8px)" in css,
          "T8: from 1160 px the prompt keeps the place it has with no paper, after the rule that gives it the paper's width; under 1160 px it is as A14 has it")
    # T9
    sheet_rule = "body:has(#sheet:not([hidden])) #paper:not(.abovesheet) { visibility: hidden; }"
    check(outside_media(sheet_rule) and ".order.abovesheet { z-index: 45; }" in css, "T9: a paper that is read puts the order paper by at every width, and a paper opened from it lies over it as now")
    # T10
    cr = cut_function(text, "  function coverRight() {")
    cover_code = cr + r"""
function show(paper, card) { made['card'] = Object.assign(new Node('aside'), card ? { hidden: false, offsetWidth: card } : { hidden: true, offsetWidth: 0 }); made['paper'] = Object.assign(new Node('form'), paper ? { hidden: false, offsetWidth: paper, classList: { contains: () => false } } : { hidden: true, offsetWidth: 0, classList: { contains: () => false } }); return coverRight(); }
function main() { return [show(820, 0), show(400, 0), show(0, 400), show(0, 0), show(820, 400)]; }
"""
    cv = run_in_node(cover_code, None)
    check("Math.min(n.offsetWidth, 400)" in cr and cv == [416, 416, 416, 0, 416], f"T10: coverRight counts a paper as at most 400 px and a card as it is: a paper 820 wide, a paper 400 wide, a card 400 wide, neither, both ({cv})")
    # T11
    order_rule = ".order { position: fixed; right: 16px; left: auto; top: 60px; bottom: auto; width: min(400px, calc(100% - var(--sp-w) - 48px)); max-height: calc(100% - 60px - 124px);"
    check(css.count(order_rule) == 1 and "  .order { width: min(400px, calc(100% - 32px)); }" in css and "  .order { top: 256px; max-height: calc(100% - 256px - 124px); }" in css and "body.prompting .order { top: calc(var(--sp-h, 190px) + 56px + var(--pr-h, 60px) + 8px);" in css
          and "@media (max-width: 1099px) {\n  :root { --sp-w: 0px; }" in css and "@media (max-width: 760px) {\n  .menus { top: 208px; }" in css and css.count("@media (min-width: 1440px) { :root { --sp-w: 400px; } }") == 1
          and "#paper .pfoot { position: sticky; bottom: -14px; background: var(--paper); margin-bottom: -14px; padding-bottom: 14px; }" in css and ".sheetwrap { z-index: 40; position: fixed; left: calc(var(--sp-w) + (100% - var(--sp-w)) / 2);" in css
          and 'id="card"' in text and 'class="order card" id="card"' in text and "#card { width" not in css,
          "T11: .order's own rule and the card's 400 px, the rules at 1099 px and 760 px, the foot's rule, .sheetwrap and the stop column are as they were")
    # T12
    check(len(re.findall(r"<div id=\"p-col-[ab]\">", form)) == 2 and len(re.findall(r"function dropPaper\(|function showParts\(|function coverRight\(", text)) == 3 and sp.count("classList") == 1,
          "T12: the markup gains the two wrappers and no other element, and showParts holds the one new line")
    check("$('paper').hidden = false; $('paper').scrollTop = 0;" in cut_function(text, "  function openPaper(kind, o) {"), "T12: a paper opens at its top")


def choosing_from_a_list():
    """Decision 0252, stage 4a: the form of a line, and the list, for the forces lines and the source (rule 3 but for the chart, and
    rule 4 for what the page already holds). A line that names units has one form at every count: the rows of what is named and of
    the likeliest, the count, and CHOOSE FROM THE LIST, which opens the list in the paper's body. By the page's text and by the
    page's own pure functions run in node, over the small lists the other checks use and over a list the check makes at size.
    Written by the architect before the build; the words and figures here are his and are changed by nobody else. (The page as
    drawn is tried in a browser, not here.)

    The stage is cut in two, and this is the first part. Stage 4b has: Protected ships, Wait for, the lines of a landing in YOUR
    PLAN and on its own paper, a direct order's Detach, Join and Fuel from; the miles by sea on a row; one function for every
    change to a draft; and the hook for a trial at size in the browser. Nothing of those is built or changed here.

    The lines this stage gives the form to are six, on a new order to the staff and on a change of limits: `ships`, `air_groups`,
    `land_units`, `submarines` (each takes many) and `source` (takes one). `in_place` is not one: it names nothing.

    Every word a player reads that this stage adds: the count, "2 named of 41 offered" (F4); "and 14 more" (F3); CHOOSE FROM THE
    LIST and DONE (F3, F8); the list's "Filter", "By force", "By port", "By place", "As one list", "All here", "At sea" and "Nothing
    offered matches." (F9 to F12); and a row's facts (F2). The words "None", "Leave to the staff", "None named", CHOOSE UNITS, CHOOSE
    ON THE CHART and the five sentences of what is not named yet stand as they were.

    What a line offers.
    F1. One function, `lineItems(key, kind)`, gives a line's units in the list's order, and is the only thing the paper's rows and
        the list are drawn from. For `ships` it is `limSupplyShips()` where the kind is 'keep_supplied' and `limShips()` otherwise;
        for `air_groups` `limAir(kind)`; for `land_units` `limUnits()`; for `submarines` `limBoats()`; for `source` the bases of
        `sourceChoices`, each {h: 'base:N', label: its name}, by hex distance from the order's place and then by name. What each
        of the five gives and its order are as they were (decision 0245, rules 9 and 10): this stage offers nothing more and
        nothing less, and each item keeps its `h` and its `label`.
    F2. Each item also has `facts`, a list of strings, from `itemFacts(key, x)`, a new pure function run in node with the page's own
        `commas`, `shortType` and `cleanName` beside it, `x` being what the page already holds of the unit (a line of `list_forces`
        or `list_bases`, with `at` the name of the base of ours in its hex where there is one, and `where` its position in the
        chart's words where there is none). No tool is called for a fact.
        - ('ships', a task force {ships_afloat: 3, at: 'Saltmere'}) is ["3 ships", "at Saltmere"]; with ships_afloat 1 and no `at`
          and where '9°26′S 160°02′E' it is ["1 ship", "9°26′S 160°02′E"]. A single ship in port has [] (its label has its port).
        - ('air_groups', {aircraft_type: 'Placeholder F4F Wildcat', ready: 18, base: 'Lunga'}) is [shortType of the type, "18
          ready", "at Lunga"]; with ship: 'Enterprise' in place of the base its last is "aboard Enterprise".
        - ('land_units', {men_ashore: 1200, at: 'Lunga'}) is ["1,200 men", "at Lunga"]; ({men_ashore: 0, men_aboard: 800}) is
          ["800 men", "aboard ship"].
        - ('submarines', {state: 'on station', where: '8°32′S 161°22′E'}) is ["on station", "8°32′S 161°22′E"].
        - ('source', {supply_t: '2120'}) is ["2,120 t of supply"].
        A row says the item's `label`, then its facts joined by " · " in the paper's dim ink.

    The form of a line.
    F3. `lineRows(items, named, most, least)`, a new pure function, gives the rows a line shows on the paper: the named, in the
        list's order, the first `most` of them; then, where fewer than `least` rows are named, the first of those not named, in the
        list's order, until `least` rows show; and `more`, how many named are not shown. The paper calls it with most 6, and with
        least 3 on a line the order cannot do without (a supply order's Ships and From on its draft, decision 0240's rule N) and
        least 0 on every other line: such a line shows what is named and no more, and its units are named from the list. (Mended
        again by the architect on reading the build of stage 4b, Nov 30, 2026: where a line offers three units or fewer, on any
        kind of line, it is called with least 3 and so shows them all. On rung 3 an order to take a place offered one force, one
        unit and one base, and each was a list opened to tick the one thing in it. `lineBody` asks `least || list.length <= 3 ? 3
        : 0`.) (Mended by the architect on reading the build, Nov 30, 2026:
        the statement first had least 3 on every line. Built so, an order to hold a place had 887 px of FORCES, three rows of two
        lines on each of four lines, none of them asked for, beside 182 px of LIMITS. The form of a line is one at every count and
        on every paper; what differs is whether the order can go without the line, which the paper already marks.) Over items a to h in that order: named [] gives rows [a, b, c], more 0; named [e] gives [e, a, b]; named [e, b] gives
        [b, e, a]; named [a, b, c, d] gives those four; named all eight gives the first six and more 2; two items and none named
        gives both; no item gives none. Each row is a tick (`limCheck`) with the id `lim-KEY-HANDLE`, the handle with its colon
        made a hyphen (`lim-ships-ship-1`, `lim-ships-task_force-17`, `lim-source-base-1`), ticked where it is named. (Amended Nov 30, 2026, decision 0252, stage 4b:
        the count and the buttons under the rows stand on one line, the count first: G9 of `every_line_that_names_a_unit`.) Where `more`
        is above 0 a quiet button under the rows says "and 2 more" (`lim-KEY-more`) and opens the list. Under them a quiet button,
        CHOOSE FROM THE LIST (`lim-KEY-list`), on every one of the six lines whatever the count. CHOOSE ON THE CHART is on the
        source alone, as now, until stage 5; the other lines have nothing in its place. (Amended Nov 30, 2026, decision 0252, stage
        5a: it is on every line, after CHOOSE FROM THE LIST: K2 of `choosing_on_the_chart`.)
    F4. Under the rows, before the buttons, the count: `countWords(named, offered)`, a new pure function: (2, 41) is "2 named of 41
        offered"; (0, 2) is "0 named of 2 offered"; (1, 1) is "1 named of 1 offered". It is `id="lim-KEY-count"`, in the dim ink.
    F5. A forces line answered "None" or "Leave to the staff" shows that word and CHOOSE UNITS and no row, count or button, as now
        (E5). Ticking a row of an unanswered line makes it "use only these", as ticking did (E5). The source takes one: ticking a
        base names it and unticks any other; unticking it leaves the source unanswered; "None named", where the kind offers it, is
        a choice in the head as "None" is. A supply order's ships and source offer neither "None", "Leave to the staff" nor "None
        named", as B10 has it.
    F6. The rows are not in a box that scrolls: the page's style no longer gives `.limlist` a `max-height` or `overflow-y` in
        `p-face`. A new order to hold a place, with three forces lines and a source unanswered and many units of each, shows no
        row on any of the four: each is its head, what is not named yet, the count and CHOOSE FROM THE LIST. A new supply order
        shows the three likeliest ships and the three likeliest bases. (Mended by the architect on reading the build, Nov 30, 2026, with F3.)
    F7. What is sent is what was sent, key for key, for the same units named. Run in node as `the_limits_on_the_paper` runs the
        model: nothing of `limitBodies`, `limitPlan`, `missing`, `sentLimits` or `limFromBodies` is changed.

    The list.
    F8. The list is one new part of the paper, `<div id="p-list" hidden></div>`, a child of the paper after `o-dry-says` and before
        `p-says`. While it is open the paper has the class `listing`, and the style holds
        `#paper.listing > :not(.cardnav):not(.phead):not(#p-list):not(#p-foot) { display: none; }`
        so that the head and the foot stand and the list has the paper's body, in both columns' room where the paper has two.
        `openList(key)` opens it for one line and puts the paper at its top (`$('paper').scrollTop = 0`); `closeList()` hides it,
        takes the class off, brings the line into view and puts the focus on its CHOOSE FROM THE LIST. Its first row holds the
        line's name as its paper has it, the count of F4 (`id="p-list-count"`, said again at every tick) and the button DONE
        (`id="p-list-done"`), and is held at the top of the list while it scrolls. `dropPaper` closes it.
        (Amended Nov 30, 2026, decision 0252, stage 4b: DONE is in the paper's foot while the list is open, and not in the list's first row: G10 of
        `every_line_that_names_a_unit`. The first row keeps the line's name and the count.)
    F9. Under that, `<label for="p-list-filter">Filter</label>` and `<input type="search" id="p-list-filter">`. `listFilter(items,
        text)`, a new pure function, keeps an item where the text, with its case and the spaces at its ends put by, is in its
        label, in one of its facts, or, for a task force, in the name of one of its ships (`it.ships`, the names the page has
        read of the force); an empty text keeps all. Where none is kept the list says "Nothing offered matches." The count is of
        the whole line and does not change with the filter.
    F10. The ways to group, a row of choices of which one is chosen: for `ships`, "By force" (chosen when the list opens), "By
        port" and "As one list"; for `air_groups` and `land_units`, "By place" (chosen) and "As one list"; `submarines` and `source`
        have no such row and are one list. `listGroups(items, by)`, a new pure function, gives the groups in order, each {head, all,
        items}; a group comes where its first item comes in the list's order, and within a group the items keep that order.
        - 'none': one group, head null, all false.
        - 'force', for ships: each task force is a group of itself, head null, and its ships' names are said under its row, to
          read and with no tick; the single ships are grouped by their port, head "At Saltmere", all true.
        - 'port', for ships, and 'place' for air groups and land units: a group for each place that has a name (`it.at`), head "At
          Saltmere", all true, holding everything offered there, forces and single ships alike; and one last group, head "At sea"
          for ships and "Elsewhere" for air groups and land units, all false, for what lies at no named place. (The record has
          the forces at sea grouped by the place each is nearest. One group is built: nearness is the list's order already.)
    F11. A group whose `all` is true has in its head a tick, "All here" (`p-list-all-N`, N its place among the groups), which names
        every item of the group that the filter keeps, or takes them all off where all are named. A task force is one row and is
        named whole: its tick sends it as a task force, and no ship of it has a tick.
    F12. The keys, in the list: Down and Up move the focus to the next and the last tick; Space ticks, as a tick does; Escape
        closes the list and no more (the draft stands). The one listener of Escape answers the list after a paper for reading and
        before a draft (`the_fold_and_the_keys` holds the order, as amended).
    F13. A tick in the list is the tick on the paper: both change the draft's limits through `limSet`, and when the list closes the
        line's rows are F3's of what is then named. A line that takes one closes nothing at a tick: DONE does.

    At size.
    F14. The pure functions are run in node over a list the check makes, with no game: for `ships`, 400 ships in 60 task forces
        (300 of them, five to a force) and 100 single ships in 60 ports, the forces lying 40 in port and 20 at sea; for
        `air_groups` 120 at 30 places; for `land_units` 80 at 20 places and 10 aboard; for `submarines` 40; for `source` 60 bases.
        Each item has a `far` of its own, so that the order is told. Held: `lineRows` shows 3 rows with none named and 6 and "and 34
        more" with 40 named; `countWords` (40, 160) for the ships (60 forces and 100 single ships offered); `listGroups` by force
        gives 60 groups of one force and then the ports' groups, 160 items in all and none twice; by port gives a group for each
        of the 60 ports and "At sea" last with 20 forces; `listFilter` by a port's name keeps what lies there and by a ship's name
        the one force that has her; "All here" on a port names every single ship and force there and no other. Each call returns
        in under 50 ms.

    What does not change.
    F15. `LIMITS_OFFERED`, `LINES`, `FACE_ORDER`, the limits model's functions and what any order sends; what each of `limShips`,
        `limSupplyShips`, `limAir`, `limUnits`, `limBoats` and `sourceChoices` offers; the labels of the items; `in_place`, the rows
        of LIMITS, the row of rank; Protected ships, Wait for, a landing's lines and a direct order's (stage 4b); the foot; the
        paper's sizes; the source's pick on the chart."""
    print("-- choosing from a list: the form of a line at every count, the rows, the count, the list in the paper's body", flush=True)
    import re
    text = page_text()
    # F1, by the page's text
    li = cut_function(text, "  function lineItems(key, kind) {")
    check("limSupplyShips()" in li and "limShips()" in li and "kind === 'keep_supplied'" in li and "limAir(kind)" in li and "limUnits()" in li and "limBoats()" in li and "sourceChoices(kind, M.bases," in li and ".sort(byNear)" in li,
          "F1: lineItems(key, kind) wraps the five list functions (limSupplyShips for a supply order's ships, limShips otherwise, limAir, limUnits, limBoats) and the source's bases, which are ordered by byNear")
    check(all(f in cut_function(text, "  function kindLine(") + cut_function(text, "  function needLine(") + cut_function(text, "  function sourceLine(") for f in ("lineItems(", "lineBody(")) and "lineItems('ships', kind)" in cut_function(text, "  function limLine(")
          and "lineItems('air_groups', kind)" in cut_function(text, "  function limLine(") and "lineItems('land_units', kind)" in cut_function(text, "  function limLine(") and "lineItems('submarines', kind)" in cut_function(text, "  function limLine("),
          "F1: the paper's rows and the list are drawn from lineItems, and from nothing else")
    for words in ("2 named of 41 offered", ):
        pass
    # the words that are new: each in the function that says it, and said nowhere else by that function's neighbours
    said_in = {"'CHOOSE FROM THE LIST'": "lineBody(row, key, name, items, has, apply, least, how) {", "'Filter'": "openList(key) {", "'By force'": "listBys(key) {", "'By port'": "listBys(key) {", "'By place'": "listBys(key) {", "'As one list'": "listBys(key) {",
               "'All here'": "listBody() {", "'At sea'": "listGroups(items, by) {", "'Elsewhere'": "listGroups(items, by) {", "'Nothing offered matches.'": "listBody() {", "' named of '": "countWords(named, offered) {", "' offered'": "countWords(named, offered) {",
               "'and ' + r.more + ' more'": "lineBody(row, key, name, items, has, apply, least, how) {", "' ready'": "itemFacts(key, x) {", "'aboard ship'": "itemFacts(key, x) {", "' t of supply'": "itemFacts(key, x) {"}
    for w, fn in said_in.items():
        check(w in cut_function(text, "  function " + fn), f"F2 to F12: the new word {w} is said by {fn.split('(')[0]}")
    check(text.count('<button type="button" id="p-list-done">DONE</button>') == 1 and "el('button', 'quiet', 'DONE')" not in text, "F8 (amended in stage 4b): DONE is in the page once, in the paper's foot and not in the list's head")
    # F6, F8: the style
    check(re.search(r"#p-face \.limlist \{[^}]*\}", text) is not None and not re.search(r"#p-face \.limlist[^{]*\{[^}]*(max-height|overflow)", text) and not re.search(r"#p-face \.limlist[^{,]*,[^{]*\{[^}]*(max-height|overflow)", text)
          and "#p-limits .limlist, #p-plan .limlist {" in text,
          "F6: the rows are not in a box that scrolls: no rule gives .limlist in p-face a max-height or an overflow (p-limits and p-plan keep theirs, for stage 4b)")
    check('<div id="p-list" hidden></div>' in text and text.index('id="o-dry-says"') < text.index('<div id="p-list" hidden></div>') < text.index('<div id="p-says"')
          and text.count("#paper.listing > :not(.cardnav):not(.phead):not(#p-list):not(#p-foot) { display: none; }") == 1 and text.count("#paper.listing") == 2,
          "F8: p-list is a child of the paper after o-dry-says and before p-says, and one style rule gives the list the paper's body while the paper is listing")
    op = cut_function(text, "  function openList(key) {"); cl = cut_function(text, "  function closeList() {")
    check("$('paper').classList.add('listing')" in op and "$('paper').scrollTop = 0" in op and "'p-list-count'" in op and "$('p-list-foot').hidden = false" in op and "'lhead'" in op and "position: sticky; top: -14px" in text
          and "$('paper').classList.remove('listing')" in cut_function(text, "  function shutList() {") and "L.set(null, lineId(key) + '-list')" in cl and "scrollIntoView" in cl and "b.focus(" in cl and "shutList()" in cut_function(text, "  function dropPaper() {"),
          "F8: openList opens the list at the paper's top, with a held head of the line's name, the count and DONE; closeList hides it, brings the line into view and puts the focus on its CHOOSE FROM THE LIST; dropPaper closes it")
    lb = cut_function(text, "  function lineBody(row, key, name, items, has, apply, least, how) {")
    check("lineRows(list, named, 6, least || list.length <= 3 ? 3 : 0)" in lb and "P + '-' + handleId(it.h)" in lb and "lineSays(key, named.length, list.length)" in lb and "cnt.id = P + '-count'" in lb and "more.id = P + '-more'" in lb and "ls.id = P + '-list'" in lb
          and "set(function () { apply(it.h, on); }, id)" in lb and "limSet(key, change, focusId)" in lb and "if (r.more > 0)" in lb and lb.index("foot.appendChild(cnt)") < lb.index("foot.appendChild(ls)") and "'CHOOSE FROM THE LIST'" in lb and "limCheck" not in lb,
          "F3, F4: a line's rows are lineRows(items, named, 6, 3), each a tick with the id lim-KEY-HANDLE, the count lim-KEY-count under them, then \"and N more\" where named rows are cut and CHOOSE FROM THE LIST on every line")
    check(not any("CHOOSE ON THE CHART" in cut_function(text, "  function " + fn) for fn in ("kindLine(key, mode, setMode, items, has, toggle) {", "needLine(key, name, kind) {", "itemCheck(id, it, on, change) {", "sourceLine(name, kind, face) {")) and "'CHOOSE ON THE CHART'" in lb and "lim-source-pick" not in text,
          "F3 (amended in stage 5a): CHOOSE ON THE CHART is in lineBody, the foot of every line, and nowhere else but the four picks of a place; the source has none of its own")
    lbody = cut_function(text, "  function listBody() {")
    check("listFilter(items, listText)" in lbody and "listGroups(kept, listBy)" in lbody and "'Nothing offered matches.'" in lbody and "'p-list-all-' + gi" in lbody and "g.items.every" in lbody and "L.apply(it.h, on)" in lbody and "it.ships.join(', ')" in lbody
          and "'lships'" in lbody and "L.set(" in lbody and "lineSays(listKey, items.filter" in cut_function(text, "  function listCount() {") and "L.items()" in cut_function(text, "  function listCount() {"),
          "F9 to F11: the list is the filter's items in the chosen groups, with All here on a group of a place, a force as one row with its ships under it, and the count of the whole line")
    check("lab.htmlFor = 'p-list-filter'" in op and "inp.type = 'search'" in op and "inp.id = 'p-list-filter'" in op and "'Filter'" in op and "bys = L.bys" in op and "'p-list-by-' + b[0]" in op and "listBy = bys.length ? bys[0][0] : 'none'" in op,
          "F9, F10: a Filter label and a search field, and the choices of how to group, the first chosen when the list opens")
    esc = cut_function(text, "  function escapeOnce(e) {")
    check(esc.index("$('sheet').hidden") < esc.index("$('p-list').hidden") < esc.index("else if (paper)") and "closeList()" in esc and "tearUpAsking" not in esc[esc.index("$('p-list').hidden"):esc.index("else if (paper)")],
          "F12: Escape answers the list after a paper for reading and before a draft, and closes the list and no more")
    keys = text[text.index("$('p-list').addEventListener('keydown'"):text.index("// ---- the YOUR PLAN part")]
    check("'ArrowDown'" in keys and "'ArrowUp'" in keys and "input[type=checkbox]" in keys and ".focus()" in keys and "e.key === 'Enter'" in keys and "preventDefault" in keys,
          "F12: Down and Up move the focus to the next and the last tick of the list; Enter in the filter signs nothing; Space is the tick's own")
    ds = cut_function(text, "  function draftSet(scope, change, focusId, quiet) {")
    check("function limSet(chosenKey, change, focusId) { draftSet('limit', change, focusId, picking === 'units'); }" in text and "lim.touched = true; limMarked = null; change();" in ds and "drawLimits(focusId);" in ds and "limSummary(); drawStrip(); limAsk();" in ds and "listSync()" in ds and "listSync()" in cut_function(text, "  function drawLimits(focusId) {"),
          "F13 (restated in stage 4b): a tick in the list and a tick on the paper both change the draft through limSet, which is a call of draftSet and draws the line and the list again")
    # F2 to F4, F9 to F11, F14: the pure functions, run in node over a list made here
    code = "".join(cut_function(text, f"  function {h}(") + "\n" for h in ["cleanName", "commas", "shortType", "itemFacts", "lineRows", "countWords", "listFilter", "listGroups", "listBys"]) + r"""
function main() {
  const out = {}, now = () => performance.now(), times = [];
  const timed = f => { const t = now(); const r = f(); times.push(now() - t); return r; };
  out.facts = [itemFacts('ships', { ships_afloat: 3, at: 'Saltmere' }), itemFacts('ships', { ships_afloat: 1, where: '9°26′S 160°02′E' }), itemFacts('ships', {}),
    itemFacts('air_groups', { aircraft_type: 'Placeholder F4F Wildcat', ready: 18, base: 'Lunga' }), itemFacts('air_groups', { aircraft_type: 'Placeholder F4F Wildcat', ready: 18, ship: 'Enterprise' }),
    itemFacts('land_units', { men_ashore: 1200, at: 'Lunga' }), itemFacts('land_units', { men_ashore: 0, men_aboard: 800 }), itemFacts('submarines', { state: 'on station', where: '8°32′S 161°22′E' }),
    itemFacts('source', { supply_t: '2120' })];
  const abc = 'abcdefgh'.split('').map(c => ({ h: 'x:' + c, label: c }));
  const rows = (items, named, most, least) => { const r = lineRows(items, named.map(c => 'x:' + c), most, least); return [r.rows.map(i => i.label).join(''), r.more]; };
  out.rows = [rows(abc, [], 6, 3), rows(abc, ['e'], 6, 3), rows(abc, ['e', 'b'], 6, 3), rows(abc, ['a', 'b', 'c', 'd'], 6, 3), rows(abc, 'abcdefgh'.split(''), 6, 3), rows(abc.slice(0, 2), [], 6, 3), rows([], [], 6, 3)];
  out.counts = [countWords(2, 41), countWords(0, 2), countWords(1, 1)];
  // a small list for the filter and the groups
  const small = [
    { h: 'task_force:1', label: 'Task Force 17', at: 'Saltmere', facts: ['3 ships', 'at Saltmere'], ships: ['Hornet', 'Vincennes'] },
    { h: 'ship:2', label: 'Merrowdale, at Saltmere', at: 'Saltmere', facts: [] },
    { h: 'task_force:3', label: 'Task Force 11', at: null, facts: ['1 ship', '9°26′S 160°02′E'], ships: ['Lexington'] },
    { h: 'ship:4', label: 'Thornwell, at Lunga', at: 'Lunga', facts: [] }, { h: 'ship:5', label: 'Orrin, at Saltmere', at: 'Saltmere', facts: [] }];
  const names = g => g.map(x => [x.head, x.all, x.items.map(i => i.h).join(' ')]);
  out.filters = [listFilter(small, '  saltmere ').map(i => i.h), listFilter(small, 'LEXINGTON').map(i => i.h), listFilter(small, '9°26').map(i => i.h), listFilter(small, '').length, listFilter(small, 'nothing').length, listFilter(small, 'hornet').map(i => i.h)];
  out.groups = { none: names(listGroups(small, 'none')), force: names(listGroups(small, 'force')), port: names(listGroups(small, 'port')), place: names(listGroups(small, 'place')) };
  out.bys = ['ships', 'air_groups', 'land_units', 'submarines', 'source'].map(k => listBys(k).map(b => b[1]));
  // F14: a list made at size
  const ships = []; const portName = i => 'Port ' + String(i).padStart(2, '0');
  for (let f = 0; f < 60; f++) { const at = f < 40 ? portName(f) : null, ns = [1, 2, 3, 4, 5].map(n => 'Ship ' + f + '-' + n);
    ships.push({ h: 'task_force:' + f, label: 'Force ' + f, far: 1 + f, at, ships: ns, facts: itemFacts('ships', { ships_afloat: 5, at, where: '(' + f + ', 0)' }) }); }
  for (let s = 0; s < 100; s++) { const at = portName(s % 60); ships.push({ h: 'ship:' + s, label: 'Single ' + s + ', at ' + at, far: 100 + s, at, facts: [] }); }
  const air = [], land = [], boats = [], src = [];
  for (let i = 0; i < 120; i++) { const at = 'Place ' + String(i % 30).padStart(2, '0'); air.push({ h: 'air_group:' + i, label: 'VF-' + i, far: i, at, facts: itemFacts('air_groups', { aircraft_type: 'F4F', ready: 9, base: at }) }); }
  for (let i = 0; i < 80; i++) { const at = i < 70 ? 'Place ' + String(i % 20).padStart(2, '0') : null; land.push({ h: 'land_unit:' + i, label: 'Unit ' + i, far: i, at, facts: itemFacts('land_units', { men_ashore: at ? 900 : 0, men_aboard: at ? 0 : 800, at }) }); }
  for (let i = 0; i < 40; i++) boats.push({ h: 'submarine:' + i, label: 'Boat ' + i, far: i, facts: itemFacts('submarines', { state: 'on_station', where: '(' + i + ', 1)' }) });
  for (let i = 0; i < 60; i++) src.push({ h: 'base:' + i, label: 'Base ' + i, far: i, facts: itemFacts('source', { supply_t: String(1000 + i) }) });
  const named40 = ships.slice(0, 160).filter((x, i) => i % 4 === 0).map(x => x.h);
  const big = {};
  big.rows0 = timed(() => lineRows(ships, [], 6, 3)); big.rows40 = timed(() => lineRows(ships, named40, 6, 3)); big.count = timed(() => countWords(named40.length, ships.length));
  const gForce = timed(() => listGroups(ships, 'force')), gPort = timed(() => listGroups(ships, 'port')), gNone = timed(() => listGroups(ships, 'none'));
  const f07 = timed(() => listFilter(ships, 'port 07')), fShip = timed(() => listFilter(ships, 'Ship 17-3')), fAll = timed(() => listFilter(ships, ''));
  const at07 = ships.filter(x => x.at === 'Port 07').map(x => x.h), grp07 = gPort.filter(g => g.head === 'At Port 07')[0];
  const named = {}; grp07.items.forEach(x => { named[x.h] = true; });
  out.big = { rows0: [big.rows0.rows.length, big.rows0.more], rows40: [big.rows40.rows.length, big.rows40.more], count: big.count, items: ships.length,
    forceGroups: gForce.length, forceFirst60: gForce.slice(0, 60).every(g => g.head === null && !g.all && g.items.length === 1 && /^task_force/.test(g.items[0].h)), forceRest: gForce.slice(60).every(g => /^At Port/.test(g.head) && g.all && g.items.every(x => /^ship/.test(x.h))), forceRestN: gForce.length - 60,
    forceItems: gForce.reduce((n, g) => n + g.items.length, 0), forceUnique: new Set([].concat(...gForce.map(g => g.items.map(x => x.h)))).size,
    portGroups: gPort.length, portLast: [gPort[gPort.length - 1].head, gPort[gPort.length - 1].all, gPort[gPort.length - 1].items.length, gPort[gPort.length - 1].items.every(x => /^task_force/.test(x.h))], portHeads: gPort.slice(0, -1).every(g => /^At Port \d\d$/.test(g.head) && g.all),
    portItems: gPort.reduce((n, g) => n + g.items.length, 0), noneGroups: gNone.map(g => [g.head, g.all, g.items.length]),
    f07: f07.map(x => x.h).sort().join() === at07.slice().sort().join(), f07n: f07.length, fShip: fShip.map(x => x.h), fAll: fAll.length,
    allHere: Object.keys(named).sort().join() === at07.slice().sort().join(), allHereN: at07.length, allHereSingles: at07.filter(h => /^ship/.test(h)).length, allHereForces: at07.filter(h => /^task_force/.test(h)).length,
    order: gForce.slice(60).map(g => g.items[0].far).every((v, i, a) => i === 0 || v > a[i - 1]) };
  const gAir = timed(() => listGroups(air, 'place')), gLand = timed(() => listGroups(land, 'place'));
  out.big.air = [gAir.length, gAir.every(g => g.all && g.items.length === 4), gAir.map(g => g.head).slice(0, 2)];
  out.big.land = [gLand.length, gLand.slice(0, -1).every(g => g.all), gLand[gLand.length - 1].head, gLand[gLand.length - 1].all, gLand[gLand.length - 1].items.length, gLand.reduce((n, g) => n + g.items.length, 0)];
  out.big.other = [listGroups(boats, 'none').length, listGroups(src, 'none').length, lineRows(boats, [], 6, 3).rows.length, lineRows(src, ['base:9', 'base:3'], 6, 3).rows.map(x => x.h).join(), lineRows(air, air.slice(0, 40).map(x => x.h), 6, 3).more, lineRows(land, [], 6, 3).more];
  out.big.filters = [timed(() => listFilter(air, 'Place 07')).length, timed(() => listFilter(land, 'aboard ship')).length, timed(() => listFilter(src, '1,005 t')).length, timed(() => listFilter(boats, 'boat 39')).map(x => x.h)];
  out.slowest = Math.max.apply(null, times);
  return out;
}
"""
    r = run_in_node(code, None)
    f = r["facts"]
    check(f[0] == ["3 ships", "at Saltmere"] and f[1] == ["1 ship", "9°26′S 160°02′E"] and f[2] == [], f"F2: a task force says its ships and where it lies; a single ship in port says nothing ({f[:3]})")
    check(f[3] == ["F4F Wildcat", "18 ready", "at Lunga"] and f[4] == ["F4F Wildcat", "18 ready", "aboard Enterprise"], f"F2: an air group says its type, how many are ready and where, at a base or aboard a ship ({f[3:5]})")
    check(f[5] == ["1,200 men", "at Lunga"] and f[6] == ["800 men", "aboard ship"] and f[7] == ["on station", "8°32′S 161°22′E"] and f[8] == ["2,120 t of supply"], f"F2: a land unit, a boat and a base ({f[5:]})")
    check(r["rows"] == [["abc", 0], ["eab", 0], ["bea", 0], ["abcd", 0], ["abcdef", 2], ["ab", 0], ["", 0]], f"F3: lineRows shows the named to six, then the likeliest until three show, and says how many named it cuts ({r['rows']})")
    check(r["counts"] == ["2 named of 41 offered", "0 named of 2 offered", "1 named of 1 offered"], f"F4: countWords ({r['counts']})")
    flt = r["filters"]
    check(flt[0] == ["task_force:1", "ship:2", "ship:5"] and flt[1] == ["task_force:3"] and flt[2] == ["task_force:3"] and flt[3] == 5 and flt[4] == 0 and flt[5] == ["task_force:1"],
          f"F9: listFilter keeps an item by its label, a fact or, for a force, one of its ships' names, with case and the spaces at the ends put by; empty keeps all ({flt})")
    g = r["groups"]
    check(g["none"] == [[None, False, "task_force:1 ship:2 task_force:3 ship:4 ship:5"]]
          and g["force"] == [[None, False, "task_force:1"], ["At Saltmere", True, "ship:2 ship:5"], [None, False, "task_force:3"], ["At Lunga", True, "ship:4"]]
          and g["port"] == [["At Saltmere", True, "task_force:1 ship:2 ship:5"], ["At Lunga", True, "ship:4"], ["At sea", False, "task_force:3"]]
          and g["place"] == [["At Saltmere", True, "task_force:1 ship:2 ship:5"], ["At Lunga", True, "ship:4"], ["Elsewhere", False, "task_force:3"]],
          f"F10: listGroups gives one group, a group for each force and each port, a group for each place with At sea or Elsewhere last, each where its first item comes ({g})")
    check(r["bys"] == [["By force", "By port", "As one list"], ["By place", "As one list"], ["By place", "As one list"], [], []], f"F10: the choices of how to group: ships, air groups and land units have them; boats and the source are one list ({r['bys']})")
    b = r["big"]
    check(b["items"] == 160 and b["rows0"] == [3, 0] and b["rows40"] == [6, 34] and b["count"] == "40 named of 160 offered", f"F14: over 400 ships in 60 forces and 60 ports, none named shows 3 rows and 40 named shows 6 and \"and 34 more\" ({b['rows0']}, {b['rows40']}, {b['count']})")
    check(b["forceGroups"] == 60 + b["forceRestN"] and b["forceFirst60"] and b["forceRest"] and b["forceRestN"] == 60 and b["forceItems"] == 160 and b["forceUnique"] == 160 and b["order"],
          f"F14: by force the list is 60 groups of one force and then the ports' groups, 160 items and none twice ({b['forceGroups']}, {b['forceItems']}, {b['forceUnique']})")
    check(b["portGroups"] == 61 and b["portLast"] == ["At sea", False, 20, True] and b["portHeads"] and b["portItems"] == 160 and b["noneGroups"] == [[None, False, 160]],
          f"F14: by port the list is a group for each of 60 ports and At sea last with 20 forces ({b['portGroups']}, {b['portLast']})")
    check(b["f07"] and b["f07n"] == b["allHereN"] and b["fShip"] == ["task_force:17"] and b["fAll"] == 160 and b["allHere"] and b["allHereSingles"] > 0 and b["allHereForces"] > 0,
          f"F14: the filter on a port's name keeps what lies there, on a ship's name the one force that has her; All here on a port names every single ship and force there and no other ({b['f07n']}, {b['allHereSingles']} ships and {b['allHereForces']} forces)")
    check(b["air"] == [30, True, ["At Place 00", "At Place 01"]] and b["land"] == [21, True, "Elsewhere", False, 10, 80] and b["other"] == [1, 1, 3, "base:3,base:9,base:0", 34, 0] and b["filters"] == [4, 10, 1, ["submarine:39"]],
          f"F14: 120 air groups at 30 places, 80 land units at 20 places and 10 aboard, 40 boats and 60 bases ({b['air']}, {b['land']}, {b['other']}, {b['filters']})")
    check(r["slowest"] < 50, f"F14: each call returns in under 50 ms (the slowest took {r['slowest']:.2f} ms)")
    # F5, F7: what a tick does to the draft, and what is sent, run with the page's own lines
    render = "".join(cut_function(text, f"  function {h}(") + "\n" for h in ["cleanName", "num", "limRow", "limHead", "limRadio", "limCheck", "limBack", "toggled", "needLine", "sourceLine", "kindLine", "lineBody", "itemCheck", "handleId", "lineId", "listBys", "lineItems", "itemHex", "aboardHex", "baseAt", "byName", "byNear",
                                                                              "farFrom", "hexDist", "leftWords", "staffOffered", "itemFacts", "lineRows", "countWords", "limReading", "limFailed", "countSays", "lineSays", "commas", "shortType"]) + re.search(r"^  var FROM_ABOVE = \{.*?\};$", text, re.M).group(0) + "\n" + text[text.index("  var LIMITS_OFFERED"):text.index("  // ---- end of the written plan model ----")] + r"""
Object.defineProperty(Node.prototype, 'dataset', { get() { return this._ds || (this._ds = {}); } }); Node.prototype.addEventListener = function (t, f) { this['on' + t] = f; };
let lim, limCtx = null, draft = null, picking = false, here = { q: 0, r: 0 }, sets = [], limKindName = 'hold', listLine = {}; const limEnt = {};
function limKind() { return limKindName; } function supplyFloor() { return 30; } function draftForce() { return undefined; } function limSet(key, change) { sets.push(key); change(); } function draftPlace() { return here; } function dateOf() { return ''; } const hexes = [];
function hexWords(pl) { return '(' + pl.q + ', ' + pl.r + ')'; } function airPlace() { return null; } function openList() {} function stopSource() {} function say() {} function drawLimits() {} const canvas = { classList: { add() {} } };
function limShips() { return []; } function limSupplyShips() { return []; } function limAir() { return []; } function limUnits() { return []; } function limBoats() { return []; }
function walk(n, f) { f(n); n.kids.forEach(k => walk(k, f)); } const all = (row, test) => { const o = []; walk(row, n => { if (test(n)) o.push(n); }); return o; };
const tick = (row, id, on) => { const c = all(row, n => n.id === id)[0]; c.checked = on; c.onchange(); };
function main() {
  M.names['task_force:17'] = 'Task Force 17'; M.names['ship:7'] = 'Merrowdale'; M.names['base:1'] = 'Saltmere'; M.names['base:2'] = 'Thornwick'; M.names['base:3'] = 'Lunga';
  M.forces = []; M.air = []; M.units = []; M.boats = []; M.bases = [1, 2, 3].map(n => ({ base: { handle: 'base:' + n }, place: { q: n, r: 0 }, supply_t: String(n * 100) }));
  const out = {};
  const shipItems = [{ h: 'task_force:17', label: 'Task Force 17', facts: ['3 ships'] }, { h: 'ship:7', label: 'Merrowdale, at Saltmere', facts: [] }];
  const ship = (setup, keep) => { if (!keep) lim = newLim(); if (setup) setup(); const row = kindLine('ships', lim.ships.mode, m => { lim.ships.mode = m; }, () => shipItems, h => (/^task_force/.test(h) ? lim.ships.task_forces : lim.ships.ships).indexOf(num(h)) >= 0, (h, on) => toggled(/^task_force/.test(h) ? lim.ships.task_forces : lim.ships.ships, num(h), on)); return row; };
  // a line the order can do without shows no row until a unit is named: the units are named as the list names them, and then stand as rows with their ticks
  let row = ship(); out.f3hold = all(row, n => n.type === 'checkbox').length; listLine.ships.apply('task_force:17', true); listLine.ships.apply('ship:7', true); row = ship(null, true); out.f3named = all(row, n => n.type === 'checkbox' && n.checked).map(n => n.id);
  const viaTicks = limitBodies('hold', lim); const direct = newLim(); direct.ships = { mode: 'only', task_forces: [17], ships: [7] };
  out.f7ships = [viaTicks, limitBodies('hold', direct), lim.ships.mode]; tick(row, 'lim-ships-task_force-17', false); out.f7off = [lim.ships.task_forces, lim.ships.ships];
  out.f5ids = all(ship(null, true), n => !!n.id).map(n => n.id);
  // the source: one tick at a time
  const src = (kind, face) => { limCtx = face ? null : { kind: kind, top: { parent: null }, group: 'forces', keys: [] }; limKindName = kind; return needLine('source', LINE_NAME.source, kind); };
  lim = newLim(); row = src('hold', true); listLine.source.apply('base:2', true); out.s1 = [lim.source, lim.sourceMode];
  row = src('hold', true); listLine.source.apply('base:3', true); row = src('hold', true); out.s2 = [lim.source, lim.sourceMode, all(row, n => n.tag === 'input' && n.checked).map(n => n.id)]; tick(row, 'lim-source-base-3', false); out.s3 = [lim.source, lim.sourceMode];
  tick(row, 'lim-source-none', true); out.s4 = [lim.source, lim.sourceMode, limitBodies('hold', lim)];
  out.rowsOfHold = all(src('hold', true), n => n.tag === 'label' && n.kids.some(k => k.type === 'checkbox')).length;
  lim = newLim(); out.rowsOfSource = all(src('keep_supplied', true), n => n.tag === 'label' && n.kids.some(k => k.type === 'checkbox')).map(n => n.textContent.trim()); limKindName = 'hold';
  limCtx = { kind: 'hold', top: { parent: null }, group: 'forces', keys: [] }; lim = newLim(); lim.sourceMode = 'staff'; row = sourceLineFor(); listLine.source.apply('base:1', true); out.s5 = [lim.source, lim.sourceMode, all(row, n => n.id === 'lim-source-back').length];
  row = sourceLineFor(); out.s6 = [all(row, n => n.id === 'lim-source-back').length, all(row, n => n.id === 'lim-source-none').map(n => n.checked)]; all(row, n => n.id === 'lim-source-back')[0].onclick(); out.s7 = [lim.source, lim.sourceMode];
  lim = newLim(); limCtx = null; limKindName = 'hold'; out.f3four = all(kindLine('ships', 'open', m => {}, () => [1, 2, 3, 4].map(n => ({ h: 'ship:' + (20 + n), label: 'Ship ' + n, facts: [] })), h => false, () => {}), n => n.type === 'checkbox').length;
  return out;
}
function sourceLineFor() { return sourceLine(LINE_NAME.source, 'hold', false); }
"""
    r = run_in_node(render, None)
    check(r["f7ships"][0] == r["f7ships"][1] == [{"limit": "forces", "task_forces": [17], "ships": [7]}] and r["f7ships"][2] == "only" and r["f7off"] == [[], [7]] and r["f3hold"] == 2 and r["f3four"] == 0 and r["f3named"] == ["lim-ships-task_force-17", "lim-ships-ship-7"],
          f"F5, F7: ticking rows names the units as before and what is sent is what the same units named send ({r['f7ships']}, {r['f7off']})")
    check(r["s1"] == [2, "named"] and r["s2"][:2] == [3, "named"] and r["s2"][2] == ["lim-source-base-3"] and r["s3"] == [None, "open"] and r["s4"][:2] == [None, "none"] and r["s4"][2] == [] and r["rowsOfHold"] == 3 and r["rowsOfSource"] == ["Saltmere · 100 t of supply", "Thornwick · 200 t of supply", "Lunga · 300 t of supply"],
          f"F5: the source takes one: ticking a base names it and unticks the other, unticking leaves it unanswered, None named answers it with no source sent ({r['s1']}, {r['s2']}, {r['s3']}, {r['s4']}, {r['rowsOfSource']})")
    check(r["s5"] == [1, "staff", 0] and r["s6"][0] == 1 and r["s7"] == [None, "staff"], f"F5: on a change of limits a base named has its way back, which leaves the source as the order above has it ({r['s5']}, {r['s6']}, {r['s7']})")
    # F15: what stands
    check("var LIMITS_OFFERED" in text and "var LINES = " in text and "var FACE_ORDER" in text and all(f"  function {fn}(" in text for fn in ("limShips", "limSupplyShips", "limAir", "limUnits", "limBoats", "sourceChoices", "limitBodies", "limitPlan", "missing", "limFromBodies")),
          "F15: the model's names and the five list functions are still the page's own")


def every_line_that_names_a_unit():
    """Decision 0252, stage 4b: every line of an order to the staff that names a unit takes the form stage 4a gave the forces
    lines and the source, and opens the same list; one function changes a draft; and the page has a hook for a trial at size. By
    the page's text and by the page's own functions run in node. Written by the architect before the build; the words and figures
    here are his and are changed by nobody else. (The page as drawn is tried in a browser, not here.)

    The lines this stage brings to the form: Protected ships, on a supply order's LIMITS; Wait for, on a landing's LIMITS; and, on a
    landing a commander writes (in YOUR PLAN on a draft and on the landing's own paper), its Ships and forces, its Land units, its
    Supplied from and its Wait for.

    Three things the plan had for this stage are not in it, and the as-built file says why: a direct order's Detach, Join and
    Fuel from keep the ticks and choices they have; a row does not say the miles by sea; and nothing else is asked of any tool.

    Every word a player reads that this stage adds: none. Words that go: "These ships" (Protected ships) and "Use only these" (a
    landing's ships and land units); each line is narrowed by naming a unit. "Not set", "As the order above", CLEAR IT, AS THE ORDER
    ABOVE, CHOOSE FROM THE LIST, DONE, the count and "and N more" are the words they were.

    One list for every line.
    G1. A line that names units registers itself for the list as the forces lines do: `listLine[id]` is {name, items, has, apply,
        set, one, bys}. `items()` gives the line's units in the list's order, each {h, label, facts}; `has(h)` whether one is named;
        `apply(h, on)` names it or takes it off in the draft; `set(change, focusId)` is the one way the draft is changed for that
        line (G7); `one` is true where the line takes one unit; `bys` is the ways to group, as `listBys` gave them. `openList(id)`,
        `listBody`, `listCount`, `listSync` and `closeList` read these and nothing of the limits model by name: the page's text of
        those five functions holds neither `limKind()` nor `lineItems(`. The five lines of stage 4a register so too, and what they
        draw and send is as it was.
    G2. Where `one` is true, a tick in the list names that unit and unticks any other, and unticking leaves none named; the list
        stays open until DONE, as F13 has it.

    The lines.
    G3. Protected ships (`lim-protected`). Its units are `limTransportShips()`'s, as now: the single ships of the transport forces
        and the ships in port, by name; each item of a force's ship has `of`, the force's name, and a ship in port `at`, her port.
        Nothing named, the row says "Not set", the count and CHOOSE FROM THE LIST (`lim-protected-list`), and has the class of an
        unset row (L5); with a ship named it shows her row with its tick, the count, the buttons and CLEAR IT, and has the class
        `isset`. `lim.protected` is null while no ship is named and the list of their numbers otherwise: taking the last one off
        makes it null. What is sent for the same ships named is what was sent. Its list is grouped "By force" (chosen) or "As one
        list": `listGroups(items, 'of')`, a new case of the pure function, gives a group for each force, head the force's name, all
        true, its ships each a row with her own tick, and then the ports' groups as 'port' gives them. So a transport force's
        ships are named singly here, and "All here" on the force's group names them all.
    G4. A landing's Ships and forces and Land units (`pl-HEX-ships`, `pl-HEX-land_units`, HEX as `hexId` gives it). Nothing named, the
        row says "As the order above", the count and CHOOSE FROM THE LIST (`pl-HEX-ships-list`); with units named it shows their
        rows, the count, the buttons and AS THE ORDER ABOVE, which takes them all off. Naming the first unit sets the line's mode
        'only' and taking the last off sets it 'staff'. The units offered are what `landingRows` offers now (the task forces not
        away at the yard, by name; the land units, by name), each with the facts `itemFacts` gives a force or a land unit. Their
        lists are grouped as the forces lines' are (F10).
    G5. A landing's Supplied from and its Wait for (`pl-HEX-source`, `pl-HEX-wait_for`), and Wait for in LIMITS (`lim-wait_for`): each
        takes one. Nothing named, the row says "As the order above" on a landing and "Not set" in LIMITS, the count and CHOOSE FROM
        THE LIST; with one named, its row with its tick, the count, the buttons and the way back the line has now. The units
        offered are what each offers now: the side's bases; and the task forces and then the land units, by name. No list of these
        three has a way to group. The lists that drop down for these lines are gone from the page: `planChoose` and `chooseLine`
        draw a list that drops down only for Not before, After, Knowledge, Risk and By the end of.
    G6. Each of those lines shows no row until a unit is named, but where it offers three or fewer, which it shows (`lineRows`
        with least 0, and F3's rule of three as mended), to six rows and "and N more", as F3 has
        it; the list of each opens in the paper's body, as F8 has it, from YOUR PLAN and from the landing's paper as from FORCES and
        LIMITS.

    One function for every change to a draft.
    G7. `draftSet(scope, change, focusId)` is the one function through which a line changes a draft. It makes the change, then for
        scope 'limit' does what `limSet` did (marks the limits touched, draws FORCES and LIMITS, says the limits' line, draws the
        strip, asks the staff), for scope 'plan' what `planSet` did (draws YOUR PLAN or the landing's paper, asks the staff), and
        in every case calls `listSync()` where the list is open. `limSet` and `planSet` are each one call of it. Every `set` of
        G1 is a call of `limSet` or of `planSet`. The page's text holds no other place that changes `lim` or a written landing's
        limits from a row or from the list.

    The paper and the list, tightened.
    G8. What does not change on the paper: a line's head (its name, its choices, what is not named yet) and its rows.
    G9. The count and the buttons under a line's rows stand on one line: one `div` of the class `limfoot` holds `lim-KEY-count`,
        then "and N more" where there is one, then CHOOSE FROM THE LIST, then for the source CHOOSE ON THE CHART is where it was, in
        the head. The style holds `.limfoot { display: flex; flex-wrap: wrap; align-items: baseline; gap: 2px 14px; }`. A line with
        nothing named is so one line shorter than stage 4a left it.
    G10. While the list is open the paper's foot shows the list's count and DONE and nothing else. The foot gains
        `<div id="p-list-foot" hidden><span id="p-list-count-foot"></span><button type="button" id="p-list-done">DONE</button></div>`
        as its last child; the style holds `#paper.listing .pfoot > :not(#p-list-foot) { display: none; }`; `openList` shows
        `p-list-foot` and `shutList` hides it; `listCount` says the count in both places. The list's first row holds the line's
        name and the count and no button. So DONE is at the bottom of the paper, which at 400 px is the bottom of the window, and
        an order cannot be signed from the list.

    A trial at size.
    G11. `trialModel(counts)`, a new pure function, makes a side of the size asked, with no game: for counts {ships: 400, forces:
        60, ports: 60, air: 120, units: 80, boats: 40} it gives 60 bases named "Trial port 1" to "Trial port 60", each at a hex of
        its own; 60 task forces named "Trial force 1" to "Trial force 60" with five ships each, the first 40 lying one at each of
        the first 40 ports and the last 20 at sea, each at a hex of its own that is no port's; 100 single ships in port, spread
        over the 60 ports in turn; 120 air groups, four at each of the first 30 ports; 80 land units, 70 ashore over the first 20
        ports in turn and 10 aboard; 40 boats on station at hexes of their own. Every ship is named "Trial ship N", every air
        group "Trial group N", every land unit "Trial unit N", every boat "Trial boat N". It gives {forces, bases, air, units,
        boats, entities}, each line in the shape `list_forces` and `list_bases` give and `entities` the answers `get_entity` would
        give for each force, base and single ship (a force's ships, a base's ships in port, a ship's cargo capacity). Run in node:
        the counts above, 400 ships in all and none twice, every handle its own.
    G12. `window.flagplotTrial(counts)` is the hook, beside `flagplotLayout` and `flagplotChartHash`: with no argument the counts
        of G11. It sets `TRIAL` true, hands the page the model as what it holds of its side (`M.forces`, `M.bases`, `M.air`,
        `M.units`, `M.boats` and their names), draws the chart again, and opens the order paper for an order to hold the first
        trial port. While `TRIAL` is true `reach` asks nothing of the bridge or the door: its first line is `if (TRIAL) return
        trialAnswer(path, body);`, and `trialAnswer` answers `get_entity` from the model's `entities`, `preview` with a refusal
        whose reason is "This is a trial at size: nothing is asked of the staff.", `measure` with no route, and anything else with
        a refusal; its text holds no `fetch(`, no `XMLHttpRequest` and no name of the door. So nothing is sent, and SIGN AND SEND
        waits. A reload ends the trial. The hook is called by hand from the browser's own tools and by nothing in the page.

    What does not change.
    G13. What any order sends for the same units named; `LIMITS_OFFERED`, `LANDING_LINES` and the written plan's model; Not before,
        After, Knowledge, Risk and By the end of; Keep within and Strike first; the row of rank; the forces lines and the source
        as stage 4a left them, but for G9 and G10; a direct order's paper, whole; the paper's sizes; the foot when no list is open;
        the plan's paper of an order in force."""
    print("-- every line that names a unit: Protected ships, Wait for and a landing's lines in the one form; one function for a draft; a trial at size", flush=True)
    import re
    text = page_text()
    # ---- the page's text: G1, G7, G9, G10, G12 and the words
    lb = cut_function(text, "  function lineBody(row, key, name, items, has, apply, least, how) {")
    check("listLine[key] = { name: name, items: items, has: has, apply: apply, set: set, one: !!how.one, bys: how.bys || listBys(key) };" in lb,
          "G1: a line registers itself for the list as {name, items, has, apply, set, one, bys}")
    reads = {fn: cut_function(text, "  function " + fn) for fn in ("openList(key) {", "listBody() {", "listCount() {", "listSync() {", "closeList() {")}
    check(all("limKind()" not in body and "lineItems(" not in body for body in reads.values()) and "listItems" not in text
          and all("L." in reads[fn] or "listLine" in reads[fn] for fn in reads),
          "G1: openList, listBody, listCount, listSync and closeList read the registered line and nothing of the limits model by name: no limKind() and no lineItems( in the text of any of the five")
    check("closeList" not in reads["listBody() {"] and "L.one" in reads["listBody() {"] and "o.h !== it.h && L.has(o.h)" in reads["listBody() {"],
          "G2: a tick in the list on a line that takes one first takes off any other and the list is not closed by it (DONE closes)")
    check(all(w not in text for w in ("These ships", "Use only these")) and "function planKind(" not in text and "function protectedLine() {" in text,
          "the words that go are gone: \"These ships\" and \"Use only these\"")
    ds = cut_function(text, "  function draftSet(scope, change, focusId, quiet) {")
    check("function limSet(chosenKey, change, focusId) { draftSet('limit', change, focusId, picking === 'units'); }" in text and "function planSet(change, focusId) { draftSet('plan', change, focusId, picking === 'units'); }" in text
          and "lim.touched = true; limMarked = null; change();" in ds and "drawLimits(focusId);" in ds and "limSummary(); drawStrip(); limAsk();" in ds and "change(); planMarked = null;" in ds
          and "drawLandingPaper(focusId)" in ds and "drawPlan(focusId)" in ds and ds.rstrip().endswith("listSync();\n  }") and "if (change)" in ds,
          "G7: draftSet(scope, change, focusId) is the one function that changes a draft; limSet and planSet are each one call of it")
    # every way a row or the list changes a draft is a call of a line's `set`, and `apply` is called nowhere else
    # (stage 5a: the pick's two functions that name and take back also change a draft, each through the line's set: K12)
    picks = [cut_function(text, "  function pickChange(hs, to) {"), cut_function(text, "  function pickUndo() {")]
    check(all("L.set(function () {" in f and f.count("L.apply(") == 1 for f in picks), "G7 (stage 5a): pickChange and pickUndo change a draft only through the line's set")
    outside = text.replace(lb, "").replace(cut_function(text, "  function listBody() {"), "")
    for f in picks:
        outside = outside.replace(f, "")
    check(len(re.findall(r"(?<![A-Za-z_.])apply\(", lb)) == 1 and "set(function () { apply(it.h, on); }, id)" in lb
          and all(s in cut_function(text, "  function listBody() {") for s in ("L.set(tick(it, on), null)", "L.set(function () { g.items.forEach(function (it) { L.apply(it.h, on); }); }, null)"))
          and len(re.findall(r"\bL\.apply\(", cut_function(text, "  function listBody() {"))) == 3 and not re.search(r"\bL\.apply\(", outside),
          "G7: a tick on the paper, a tick in the list and All here each change the draft through the line's set, and apply is called from nowhere else")
    check(re.search(r"lim\.(protected|wait_for|source|ships|land_units) = [^;]*;", cut_function(text, "  function lineBody(row, key, name, items, has, apply, least, how) {")) is None
          and "lim." not in cut_function(text, "  function openList(key) {") and "lim." not in cut_function(text, "  function closeList() {") and "lim." not in cut_function(text, "  function listBody() {"),
          "G7: the page's text holds no other place that changes the limits from a row or from the list: the rows and the list change nothing but through apply")
    check(re.search(r"\.limfoot \{ display: flex; flex-wrap: wrap; align-items: baseline; gap: 2px 14px; \}", text) is not None and "el('div', 'limfoot')" in lb
          and lb.index("foot.appendChild(cnt)") < lb.index("foot.appendChild(more)") < lb.index("foot.appendChild(ls)") and "row.appendChild(foot)" in lb and "limbtns" not in text
          and lb.index("foot.appendChild(ls)") < lb.index("foot.appendChild(ch)") and "CHOOSE ON THE CHART" not in cut_function(text, "  function sourceLine("),
          "G9 (amended in stage 5a): the count, \"and N more\", CHOOSE FROM THE LIST and, after it, CHOOSE ON THE CHART stand in one div of the class limfoot, the style holds the rule, and the source has no CHOOSE ON THE CHART in its head")
    form = text[text.index('<form class="order gives" id="paper"'):text.index("</form>", text.index('<form class="order gives" id="paper"'))]
    foot_html = '<div id="p-list-foot" hidden><span id="p-list-count-foot"></span><button type="button" id="p-list-done">DONE</button></div>'
    check(form.count(foot_html) == 1 and form.rstrip().endswith(foot_html + "\n  </div>") and form.index('id="p-foot"') < form.index(foot_html) and form.index('id="p-cancel"') < form.index(foot_html)
          and text.count("#paper.listing .pfoot > :not(#p-list-foot) { display: none; }") == 1,
          "G10: the foot's last child is p-list-foot, with the count and DONE, and one style rule hides everything else in the foot while the paper is listing")
    cnt = reads["listCount() {"]
    check("$('p-list-foot').hidden = false" in reads["openList(key) {"] and "$('p-list-foot').hidden = true" in cut_function(text, "  function shutList() {") and "$('p-list-count').textContent" in cnt and "$('p-list-count-foot').textContent" in cnt
          and "el('button'" not in reads["openList(key) {"] and "$('p-list-done').addEventListener('click'" in text,
          "G10: openList shows p-list-foot and shutList hides it, listCount says the count in both places, and the list's first row holds the name and the count and no button")
    # G12 text
    hook = text[text.index("  window.flagplotTrial = function (counts) {"):text.index("  // ---- what the side knows, as the tools gave it ----")]
    ans = cut_function(text, "  function trialAnswer(path, body) {")
    check(text.index("window.flagplotLayout") < text.index("window.flagplotTrial") and text.count("flagplotTrial") == 1 and "TRIAL = true;" in hook and "layPieces(); drawMarks();" in hook and "openPaper('staff'" in hook
          and "M.forces = m.forces; M.bases = m.bases;" in hook and "M.air = m.air; M.units = m.units; M.boats = m.boats;" in hook
          and "function reach(path, body) {\n    if (TRIAL) return trialAnswer(path, body);\n" in text and "var TRIAL = false" in text
          and all(w not in ans for w in ("fetch(", "XMLHttpRequest", "flagplotDoor", "BASE")) and "This is a trial at size: nothing is asked of the staff." in ans,
          "G12: the hook is beside flagplotLayout, sets TRIAL, hands the page the model, draws the chart again and opens the paper; reach's first line answers from trialAnswer, whose text holds no fetch, no XMLHttpRequest and no name of the door; nothing in the page calls it")
    # G13 text
    check("var LANDING_LINES = ['ships', 'land_units', 'source', 'not_before', 'wait_for', 'after', 'knowledge', 'risk', 'by_day'];" in text
          and "hold: ['ships', 'air_groups', 'land_units', 'source', 'targets', 'risk']," in text and "keep_supplied: ['ships', 'source', 'area', 'protected', 'risk']," in text
          and "take_place: ['ships', 'air_groups', 'land_units', 'source', 'area', 'targets', 'landing', 'risk']," in text and "written_landing: ['ships', 'land_units', 'source', 'landing', 'risk']" in text
          and "limfoot" not in cut_function(text, "  function planLimits(top) {"),
          "G13: LIMITS_OFFERED and LANDING_LINES are as they were, and the plan's paper of an order in force draws none of the new form")
    # G5: which lines drop down
    land = cut_function(text, "  function landingRows(l) {"); lim_line = cut_function(text, "  function limLine(key, kind) {")
    check(sorted(re.findall(r"planChoose\(l, '(\w+)'", land)) == sorted(["not_before", "after", "knowledge", "risk", "by_day"]) and sorted(re.findall(r"chooseLine\('(\w+)'", lim_line)) == sorted(["not_before", "after", "knowledge"])
          and sorted(re.findall(r"planNamed\(l, '(\w+)'", land)) == sorted(["ships", "land_units", "source", "wait_for"]),
          "G5: planChoose and chooseLine draw a list that drops down only for Not before, After, Knowledge, Risk and By the end of; the four lines that name a unit are planNamed")
    # ---- the page's own functions, run in node
    heads = ["cleanName", "num", "limRow", "limHead", "limRadio", "limCheck", "limBack", "toggled", "needLine", "sourceLine", "kindLine", "protectedLine", "limLine", "lineBody", "itemCheck", "handleId", "lineId", "listBys", "lineItems", "itemHex", "aboardHex", "baseAt", "byName", "byNear",
             "farFrom", "hexDist", "leftWords", "staffOffered", "itemFacts", "lineRows", "countWords", "limReading", "limFailed", "countSays", "lineSays", "commas", "shortType", "listFilter", "listGroups", "listHandles", "listBody", "listCount", "listSync", "openList", "shutList", "closeList", "forgetLines",
             "planRow", "planBack", "planNamed", "landingRows", "sourceChoices", "limPart", "draftSet", "limSet", "planSet", "trialModel", "trialAnswer"]
    code = "".join(cut_function(text, f"  function {h}(") + "\n" for h in heads) + re.search(r"^  var FROM_ABOVE = \{.*?\};$", text, re.M).group(0) + "\n" + text[text.index("  var LIMITS_OFFERED"):text.index("  // ---- end of the written plan model ----")] + r"""
Object.defineProperty(Node.prototype, 'dataset', { get() { return this._ds || (this._ds = {}); } }); Node.prototype.addEventListener = function (t, f) { this['on' + t] = f; }; Object.defineProperty(Node.prototype, 'firstChild', { get() { return this.kids[0]; } });
Node.prototype.focus = function () {}; Node.prototype.scrollIntoView = function () {}; Node.prototype.querySelector = function () { return null; }; Node.prototype.querySelectorAll = function () { return []; };
Object.defineProperty(Node.prototype, 'classList', { get() { const s = this; return { add: c => { s.cls = (s.cls || new Set()).add(c); }, remove: c => { if (s.cls) s.cls.delete(c); }, contains: c => !!(s.cls && s.cls.has(c)) }; } });
let lim, limCtx = null, draft = null, picking = false, here = { q: 0, r: 0 }, calls = [], limKindName = 'take_place', listLine = {}, planMarked = null, paper = { kind: 'staff' }, trialHeld = null, limMarked = null;
let listKey = null, listBy = 'none', listText = '', listSig = ''; const limEnt = {}; const hexes = []; const clock = { at: 'dusk' };
function limKind() { return limKindName; } function supplyFloor() { return 30; } function draftForce() { return undefined; } function draftPlace() { return here; } function dateOf() { return ''; } function hexWords(pl) { return '(' + pl.q + ', ' + pl.r + ')'; } function airPlace() { return null; }
function limShips() { return [{ h: 'task_force:1', label: 'Landing force', far: 0 }, { h: 'ship:7', label: 'Merrowdale, at Saltmere', far: 1 }]; } function limSupplyShips() { return limShips(); }
function limAir() { return [{ h: 'air_group:1', label: 'VB-6', far: 0 }]; } function limUnits() { return [{ h: 'land_unit:1', label: 'Saltmere battalion', far: 0 }]; } function limBoats() { return [{ h: 'submarine:1', label: 'USS Tambor', far: 0 }]; }
function limTransportShips() { return TRANSPORT; } let TRANSPORT = [];
function areaLine() { return limRow('area', 'area'); } function targetsLine() { return limRow('targets', 'targets'); } function chooseLine(key) { return limRow(key, key); } function limSummary() { calls.push('limSummary'); } function drawStrip() { calls.push('drawStrip'); } function limAsk() { calls.push('limAsk'); }
function drawLimits(f) { calls.push('drawLimits:' + f); } function drawPlan(f) { calls.push('drawPlan:' + f); } function drawLandingPaper(f) { calls.push('drawLandingPaper:' + f); }
function planDates() { return []; } function afterOptions() { return []; } function hisOtherLandings() { return []; } function sayIntent() { return ''; } function planHead() {} function stopSource() {} function say() {} const canvas = { classList: { add() {} } };
const planState = { lines: [], written: [] }; function planChoose(l, key) { return planRow(l, key).row; } function listSyncReal() {}
function walk(n, f) { f(n); n.kids.forEach(k => walk(k, f)); } const all = (row, test) => { const o = []; walk(row, n => { if (test(n)) o.push(n); }); return o; };
const ids = row => all(row, n => !!n.id).map(n => n.id); const ticks = row => all(row, n => n.type === 'checkbox' && n.tag === 'input'); const byId = (row, id) => all(row, n => n.id === id)[0];
const said = row => { const o = []; walk(row, n => { if (n.own && n.own.trim()) o.push(n.own.trim()); }); return o.join(' ').replace(/\s+/g, ' ').trim(); };
const A = h => h; const hold = () => { lim = newLim(); limCtx = null; limKindName = 'hold'; listLine = {}; };
async function main() {
  M.names['task_force:1'] = 'Landing force'; M.names['task_force:2'] = 'Convoy'; M.names['task_force:3'] = 'Bravo'; M.names['land_unit:1'] = 'Saltmere battalion'; M.names['land_unit:2'] = 'Alpha company'; M.names['base:1'] = 'Saltmere'; M.names['base:2'] = 'Thornwick'; M.names['base:3'] = 'Lunga';
  M.forces = [{ task_force: { handle: 'task_force:1' }, place: { q: 0, r: 0 }, ships_afloat: 3, status: 'ready' }, { task_force: { handle: 'task_force:2' }, place: { q: 1, r: 0 }, ships_afloat: 1, status: 'away_at_yard' }, { task_force: { handle: 'task_force:3' }, place: { q: 9, r: 9 }, ships_afloat: 2, status: 'ready' }];
  M.units = [{ land_unit: { handle: 'land_unit:1' }, men_ashore: 600, men_aboard: 0, place: { q: 0, r: 0 } }, { land_unit: { handle: 'land_unit:2' }, men_ashore: 0, men_aboard: 90, place: null }];
  M.bases = [1, 2, 3].map(n => ({ base: { handle: 'base:' + n }, place: { q: n - 1, r: 0 }, supply_t: String(n * 100) }));
  M.air = []; M.boats = []; const out = {};
  const keys = o => Object.keys(o).sort();
  // G1: every line registers the same seven things
  const reg = {};
  hold(); const f = limLine('ships', 'hold'); limLine('air_groups', 'hold'); limLine('land_units', 'hold'); limLine('source', 'hold'); reg.hold = keys(listLine).map(k => [k, keys(listLine[k]), listLine[k].items().length, listLine[k].one, listLine[k].bys.length]);
  lim = newLim(); listLine = {}; limLine('ships', 'keep_supplied'); limLine('source', 'keep_supplied'); limLine('protected', 'keep_supplied'); reg.supply = keys(listLine).map(k => [k, keys(listLine[k]), listLine[k].one]);
  lim = newLim(); listLine = {}; limKindName = 'patrol'; limLine('submarines', 'patrol'); reg.patrol = keys(listLine);
  lim = newLim(); listLine = {}; limKindName = 'take_place'; limLine('wait_for', 'take_place'); reg.wait = keys(listLine).map(k => [k, keys(listLine[k]), listLine[k].one, listLine[k].bys.length]);
  out.reg = reg;
  // G3: Protected ships
  TRANSPORT = [{ h: 'ship:1', label: 'Halberry', of: 'Task Force 3', facts: [] }, { h: 'ship:2', label: 'Merrowdale', of: 'Task Force 3' }, { h: 'ship:3', label: 'Thornwell, at Lunga', at: 'Lunga' }, { h: 'ship:4', label: 'Orrin', of: 'Task Force 5' }, { h: 'ship:5', label: 'Zulu, at Saltmere', at: 'Saltmere' }];
  const prot = {}; lim = newLim(); listLine = {}; limKindName = 'keep_supplied';
  let row = protectedLine(); prot.unset = { said: said(row), ids: ids(row), ticks: ticks(row).length, null: lim.protected === null, radios: all(row, n => n.type === 'radio').length, kids: row.kids.map(k => k.className) };
  prot.items = listLine.protected.items().map(i => [i.h, i.label, i.of || null, i.at || null, i.facts]);
  listLine.protected.apply('ship:2', true); listLine.protected.apply('ship:4', true); row = protectedLine();
  prot.set = { said: said(row), ticks: ticks(row).map(n => [n.id, n.checked]), ids: ids(row), lim: lim.protected.slice(), sent: limitBodies('keep_supplied', lim) };
  const direct = newLim(); direct.protected = [2, 4]; prot.same = JSON.stringify(limitBodies('keep_supplied', direct)) === JSON.stringify(prot.set.sent);
  byId(row, 'lim-protected-back').onclick(); prot.cleared = [lim.protected === null, calls.length];
  listLine.protected.apply('ship:2', true); listLine.protected.apply('ship:2', false); prot.last = [lim.protected, limitBodies('keep_supplied', lim)]; const e = newLim(); e.protected = []; prot.empty = limitBodies('keep_supplied', e);
  prot.part = [limPart('keep_supplied', newLim(), 'protected'), (() => { const l = newLim(); l.protected = [2]; return limPart('keep_supplied', l, 'protected'); })()];
  prot.by = listBys('protected').map(b => b[1]);
  const names = g => g.map(x => [x.head, x.all, x.items.map(i => i.h).join(' ')]);
  prot.groups = { of: names(listGroups(TRANSPORT, 'of')), none: names(listGroups(TRANSPORT, 'none')) };
  prot.tick = (() => { lim = newLim(); listLine = {}; protectedLine(); listKey = 'protected'; listBy = 'of'; listText = ''; $('p-list-body').textContent = ''; listBody(); const c = ticks($('p-list-body')).filter(n => n.dataset.h === 'ship:2')[0]; c.checked = true; c.onchange(); return [lim.protected, ticks($('p-list-body')).filter(n => n.dataset.h).length, all($('p-list-body'), n => n.tag === 'label' && /All here/.test(n.textContent)).length]; })();
  out.prot = prot;
  // G2: a line that takes one (the source)
  hold(); limLine('source', 'hold'); listKey = 'source'; listBy = 'none'; listLine.source.apply('base:2', true); listBody();
  const tk = id => ticks($('p-list-body')).filter(n => n.dataset.h === id)[0]; const one = {};
  tk('base:3').checked = true; tk('base:3').onchange(); one.afterTick = [lim.source, lim.sourceMode, listLine.source.has('base:2'), listLine.source.has('base:3')];
  tk('base:3').checked = false; tk('base:3').onchange(); one.afterUntick = [lim.source, lim.sourceMode]; one.open = listKey; out.one = one;
  // G5: Wait for in LIMITS
  lim = newLim(); listLine = {}; limKindName = 'take_place'; limCtx = null; row = limLine('wait_for', 'take_place'); const wf = {};
  wf.unset = { said: said(row), ticks: ticks(row).length, ids: ids(row), cls: row.kids.map(k => k.className), items: listLine.wait_for.items().map(i => [i.h, i.label, i.facts]) };
  listLine.wait_for.apply('task_force:3', true); row = limLine('wait_for', 'take_place'); wf.named = { w: lim.wait_for, said: said(row), ids: ids(row), sent: limitBodies('take_place', lim) };
  listKey = 'wait_for'; listBy = 'none'; listBody(); const tw = ticks($('p-list-body')).filter(n => n.dataset.h === 'land_unit:1')[0]; tw.checked = true; tw.onchange(); wf.swapped = lim.wait_for;
  byId(row, 'lim-wait_for-back').onclick(); wf.cleared = lim.wait_for; out.wf = wf; listKey = null;
  // G4 and G5: a landing's lines
  const land = {}; listLine = {}; lim = newLim(); const l = newLanding([3, 3]); calls.length = 0;
  const rows = () => { listLine = {}; const r = landingRows(l); return { ships: r[0], land_units: r[1], source: r[2], wait_for: r[4], all: r }; };
  let r = rows(); land.start = { ships: said(r.ships), land_units: said(r.land_units), source: said(r.source), wait_for: said(r.wait_for), shipsIds: ids(r.ships), srcIds: ids(r.source), waitIds: ids(r.wait_for), ticks: ticks(r.ships).length + ticks(r.land_units).length + ticks(r.source).length + ticks(r.wait_for).length,
    kinds: r.all.map(x => x.dataset.key), sentStart: limitPlan('written_landing', landingLim(l)).length, keys: keys(listLine), foot: r.ships.kids.map(k => k.className) };
  land.items = { ships: listLine['pl-3_3-ships'].items().map(i => [i.h, i.label, i.facts]), land_units: listLine['pl-3_3-land_units'].items().map(i => [i.h, i.label, i.facts]), source: listLine['pl-3_3-source'].items().map(i => [i.h, i.label, i.facts]),
    wait_for: listLine['pl-3_3-wait_for'].items().map(i => i.label), one: ['ships', 'land_units', 'source', 'wait_for'].map(k => listLine['pl-3_3-' + k].one), bys: ['ships', 'land_units', 'source', 'wait_for'].map(k => listLine['pl-3_3-' + k].bys.map(b => b[1])) };
  listLine['pl-3_3-ships'].apply('task_force:1', true); listLine['pl-3_3-land_units'].apply('land_unit:2', true); listLine['pl-3_3-source'].apply('base:1', true); listLine['pl-3_3-wait_for'].apply('task_force:3', true);
  land.mode = [l.lim.ships.mode, l.lim.land_units.mode]; r = rows();
  land.named = { said: said(r.ships), ticks: [r.ships, r.land_units, r.source, r.wait_for].map(x => ticks(x).map(n => n.id + (n.checked ? '+' : '-'))), ids: ids(r.ships), srcIds: ids(r.source) };
  const s1 = limitPlan('written_landing', landingLim(l)); const d = readLim(); d.ships = { mode: 'only', task_forces: [1], ships: [] }; d.land_units = { mode: 'only', list: [2] }; d.source = 1; d.wait_for = { task_force: 3 }; d.risk = null;
  land.sent = [s1.map(p => p.body), limitPlan('written_landing', landingLim({ hex: [3, 3], lim: d, by_day: null })).map(p => p.body)];
  listKey = 'pl-3_3-source'; listBy = 'none'; listBody(); const ts = ticks($('p-list-body')).filter(n => n.dataset.h === 'base:3')[0]; ts.checked = true; ts.onchange(); land.sourceOne = [l.lim.source, listLine['pl-3_3-source'].has('base:1')];
  listKey = null; calls.length = 0;
  byId(r.ships, 'pl-3_3-ships-back').onclick(); byId(r.land_units, 'pl-3_3-land_units-back').onclick(); byId(r.source, 'pl-3_3-source-back').onclick(); byId(r.wait_for, 'pl-3_3-wait_for-back').onclick();
  land.back = [l.lim.ships.mode, l.lim.ships.task_forces.length, l.lim.land_units.mode, l.lim.land_units.list.length, l.lim.source, l.lim.wait_for, limitPlan('written_landing', landingLim(l)).length, calls.slice()];
  listLine['pl-3_3-ships'].apply('task_force:1', true); listLine['pl-3_3-ships'].apply('task_force:1', false); land.lastOff = [l.lim.ships.mode, l.lim.ships.task_forces];
  out.land = land;
  // G6: more than six named
  const many = []; for (let i = 0; i < 8; i++) { M.names['task_force:' + (10 + i)] = 'Force ' + i; M.forces.push({ task_force: { handle: 'task_force:' + (10 + i) }, place: { q: i, r: 1 }, ships_afloat: 1, status: 'ready' }); }
  listLine = {}; const l2 = newLanding([4, 4]); const nine = landingRows(l2)[0]; for (let i = 0; i < 8; i++) listLine['pl-4_4-ships'].apply('task_force:' + (10 + i), true);
  listLine = {}; const rr = landingRows(l2)[0]; out.more = { ticks: ticks(rr).length, ids: ids(rr).filter(i => /more|count|list|chart/.test(i)), said: said(rr), offered: listLine['pl-4_4-ships'].items().length };
  // lists open from the landing's line as from a limit's
  listLine = {}; paper = { kind: 'landing' }; landingRows(l2); listKey = null; openList('pl-4_4-ships'); out.open = { key: listKey, by: listBy, head: $('p-list').kids[0].kids.map(k => k.id || k.className), buttons: all($('p-list').kids[0], n => n.tag === 'button').length, foot: $('p-list-foot').hidden, listing: $('paper').classList.contains('listing'),
    count: [$('p-list-count').textContent, $('p-list-count-foot').textContent], bys: all($('p-list'), n => n.type === 'radio').map(n => n.id) };
  listLine['pl-4_4-ships'].apply('task_force:10', false); listSync(); out.open.count2 = [$('p-list-count').textContent, $('p-list-count-foot').textContent];
  calls.length = 0; closeList(); out.open.closed = { key: listKey, foot: $('p-list-foot').hidden, listing: $('paper').classList.contains('listing'), calls: calls.slice() };
  hold(); limLine('protected', 'keep_supplied'); listLine = {}; lim = newLim(); TRANSPORT = [{ h: 'ship:1', label: 'A', of: 'F' }]; protectedLine(); openList('protected'); out.open.protBy = listBy; calls.length = 0; closeList(); out.open.protClosed = calls.slice();
  // G7: draftSet
  const ord = {}; lim = { touched: false }; limMarked = 'x'; planMarked = 'y'; paper = { kind: 'staff' };
  const run = (scope, change, kind) => { calls.length = 0; paper = { kind: kind || 'staff' }; listLine = {}; listKey = null; draftSet(scope, change, 'F'); return calls.slice(); };
  ord.limit = run('limit', () => calls.push('change')); ord.limitTouched = lim.touched; ord.limitNull = run('limit', null); ord.plan = run('plan', () => calls.push('change')); ord.landing = run('plan', () => calls.push('change'), 'landing'); ord.planNull = run('plan', null);
  calls.length = 0; limSet('k', () => calls.push('c'), 'Z'); planSet(() => calls.push('p'), 'Y'); ord.sets = calls.slice(); out.ord = ord;
  // G11: the trial model
  out.trial = trialModel({ ships: 400, forces: 60, ports: 60, air: 120, units: 80, boats: 40 });
  trialHeld = out.trial; out.answers = { entity: await trialAnswer('/call', { tool: 'get_entity', arguments: { handle: 'task_force:1' } }), preview: await trialAnswer('/call', { tool: 'preview', arguments: {} }), measure: await trialAnswer('/call', { tool: 'measure', arguments: {} }),
    other: await trialAnswer('/call', { tool: 'list_forces', arguments: {} }), path: await trialAnswer('/day', { day: 1 }) };
  const small = trialModel({ ships: 12, forces: 3, ports: 3, air: 6, units: 4, boats: 2 }); out.small = [small.forces.length, small.bases.length, small.air.length, small.units.length, small.boats.length, Object.keys(small.entities).length];
  return out;
}
"""
    r = run_in_node(code, None)
    # G1
    shape = sorted(["apply", "bys", "has", "items", "name", "one", "set"])
    reg = r["reg"]
    check(all(k[1] == shape for k in reg["hold"]) and [k[0] for k in reg["hold"]] == ["air_groups", "land_units", "ships", "source"] and all(k[1] == shape for k in reg["supply"]) and [k[0] for k in reg["supply"]] == ["protected", "ships", "source"]
          and reg["patrol"] == ["submarines"] and all(k[1] == shape for k in reg["wait"]) and reg["hold"][2][2] == 2 and [k[3] for k in reg["hold"]] == [False, False, False, True] and [k[4] for k in reg["hold"]] == [2, 2, 3, 0],
          f"G1: the five lines of stage 4a and Protected ships and Wait for each register {{name, items, has, apply, set, one, bys}}, items() gives the units, and one is true on the source alone of the hold's ({reg['hold']})")
    check([k[2] for k in reg["supply"]] == [False, False, True] and reg["wait"] == [["wait_for", shape, True, 0]], f"G1, G2: Wait for takes one, as the source does, and has no way to group; Protected ships and the ships take many ({reg['supply']}, {reg['wait']})")
    # G3
    p = r["prot"]
    check(p["unset"]["said"].startswith("Protected ships Not set 0 named of 5 offered") and p["unset"]["said"].endswith("CHOOSE FROM THE LIST CHOOSE ON THE CHART") and p["unset"]["ids"] == ["lim-protected-count", "lim-protected-list", "lim-protected-chart"] and p["unset"]["ticks"] == 0 and p["unset"]["radios"] == 0 and p["unset"]["null"]
          and p["unset"]["kids"] == ["limhead", "limlist lnrows", "limfoot"],
          f"G3: with no ship named the row says Not set, the count and CHOOSE FROM THE LIST, no tick, no radio and no CLEAR IT; lim.protected is null ({p['unset']})")
    check(p["items"][0] == ["ship:1", "Halberry", "Task Force 3", None, ["Task Force 3"]] and p["items"][2][3] == "Lunga" and p["items"][3][2] == "Task Force 5" and len(p["items"]) == 5,
          f"G3: a force's ship has `of`, the force's name, and a ship in port `at`, her port ({p['items']})")
    check(p["set"]["ticks"] == [["lim-protected-ship-2", True], ["lim-protected-ship-4", True]] and p["set"]["lim"] == [2, 4] and p["set"]["ids"][-1] == "lim-protected-back" and "2 named of 5 offered" in p["set"]["said"] and p["set"]["said"].endswith("CHOOSE FROM THE LIST CHOOSE ON THE CHART CLEAR IT")
          and "Not set" not in p["set"]["said"] and p["set"]["sent"] == [{"limit": "protected", "ships": [2, 4]}] and p["same"],
          f"G3: with ships named the row shows their rows with ticks, the count, the buttons and CLEAR IT, and what is sent for the same ships is what was sent ({p['set']})")
    check(p["cleared"][0] and p["last"] == [None, []] and p["empty"] == [] and p["part"][0] is None and p["part"][1] is not None,
          f"G3: CLEAR IT and taking the last ship off leave lim.protected null, which sends what an empty list sent: nothing; the row is `isset` through limPart only where a ship is named ({p['cleared']}, {p['last']}, {p['part']})")
    check(p["by"] == ["By force", "As one list"] and p["groups"]["of"] == [["Task Force 3", True, "ship:1 ship:2"], ["Task Force 5", True, "ship:4"], ["At Lunga", True, "ship:3"], ["At Saltmere", True, "ship:5"]]
          and p["groups"]["none"] == [[None, False, "ship:1 ship:2 ship:3 ship:4 ship:5"]] and p["tick"][0] == [2] and p["tick"][1] == 5 and p["tick"][2] == 4,
          f"G3: its list is By force (chosen) or As one list; listGroups(items, 'of') gives a group for each force with its ships each a row of her own, all true, and then the ports' groups ({p['groups']}, {p['tick']})")
    # G2
    o = r["one"]
    check(o["afterTick"] == [3, "named", False, True] and o["afterUntick"] == [None, "open"] and o["open"] == "source",
          f"G2: a tick in the list on a line that takes one names that unit and unticks the other, unticking leaves none named, and the list stays open ({o})")
    # G5, Wait for in LIMITS
    w = r["wf"]
    check(w["unset"]["said"].startswith("Wait for Not set 0 named of 5 offered") and w["unset"]["ticks"] == 0 and w["unset"]["ids"] == ["lim-wait_for-count", "lim-wait_for-list", "lim-wait_for-chart"] and w["unset"]["cls"] == ["limhead", "limlist lnrows", "limfoot"]
          and [i[1] for i in w["unset"]["items"]] == ["Bravo", "Convoy", "Landing force", "Alpha company", "Saltmere battalion"] and w["unset"]["items"][0][2] == ["2 ships", "(9, 9)"] and w["unset"]["items"][3][2] == ["90 men", "aboard ship"],
          f"G5: Wait for in LIMITS says Not set, the count and CHOOSE FROM THE LIST; it offers the task forces and then the land units, by name, with their facts ({w['unset']})")
    check(w["named"]["w"] == {"task_force": 3} and w["named"]["ids"] == ["lim-wait_for-task_force-3", "lim-wait_for-count", "lim-wait_for-list", "lim-wait_for-chart", "lim-wait_for-back"] and "Not set" not in w["named"]["said"] and w["named"]["said"].endswith("CHOOSE FROM THE LIST CHOOSE ON THE CHART CLEAR IT")
          and w["named"]["sent"] == [{"limit": "wait_for", "task_force": 3}] and w["swapped"] == {"land_unit": 1} and w["cleared"] is None,
          f"G5: with one named Wait for shows its row with its tick, the count, the buttons and CLEAR IT; naming another replaces it; CLEAR IT leaves it not set; what is sent is what was sent ({w['named']}, {w['swapped']})")
    # G4, G5 landing
    n = r["land"]
    st = n["start"]
    check(all(st[k].startswith(x) and "0 named of" in st[k] and st[k].endswith("CHOOSE FROM THE LIST CHOOSE ON THE CHART") for k, x in (("ships", "Ships and forces As the order above"), ("land_units", "Land units As the order above"), ("source", "Supplied from As the order above"), ("wait_for", "Wait for As the order above")))
          and st["ticks"] == 7 and st["shipsIds"] == ["pl-3_3-ships-task_force-3", "pl-3_3-ships-task_force-1", "pl-3_3-ships-count", "pl-3_3-ships-list", "pl-3_3-ships-chart"] and st["srcIds"] == ["pl-3_3-source-base-1", "pl-3_3-source-base-2", "pl-3_3-source-base-3", "pl-3_3-source-count", "pl-3_3-source-list", "pl-3_3-source-chart"] and st["waitIds"] == ["pl-3_3-wait_for-count", "pl-3_3-wait_for-list", "pl-3_3-wait_for-chart"]
          and st["kinds"][:3] == ["ships", "land_units", "source"] and st["sentStart"] == 0 and st["keys"] == ["pl-3_3-land_units", "pl-3_3-ships", "pl-3_3-source", "pl-3_3-wait_for"] and st["foot"] == ["limhead", "limlist lnrows", "limfoot"],
          f"G4, G5: on a written landing Ships and forces, Land units, Supplied from and Wait for each say As the order above, the count and CHOOSE FROM THE LIST until a unit is named, with the units offered as unticked rows where they are three or fewer (the two forces, the two units, the three bases; not Wait for's five), and nothing is sent for a line left so ({st})")
    it = n["items"]
    check(it["ships"] == [["task_force:3", "Bravo", ["2 ships", "(9, 9)"]], ["task_force:1", "Landing force", ["3 ships", "at Saltmere"]]] and it["land_units"] == [["land_unit:2", "Alpha company", ["90 men", "aboard ship"]], ["land_unit:1", "Saltmere battalion", ["600 men", "at Saltmere"]]]
          and [i[1] for i in it["source"]] == ["Saltmere", "Thornwick", "Lunga"] and it["source"][0][2] == ["100 t of supply"] and it["wait_for"] == ["Bravo", "Convoy", "Landing force", "Alpha company", "Saltmere battalion"]
          and it["one"] == [False, False, True, True] and it["bys"] == [["By force", "By port", "As one list"], ["By place", "As one list"], [], []],
          f"G4, G5: a landing offers the task forces not away at the yard, by name, the land units, by name, the side's bases and, for Wait for, the forces and then the units; the ships and land units are grouped as the forces lines are and the source and Wait for take one with no way to group ({it})")
    nm_ = n["named"]
    check(n["mode"] == ["only", "only"] and nm_["ticks"] == [["pl-3_3-ships-task_force-1+", "pl-3_3-ships-task_force-3-"], ["pl-3_3-land_units-land_unit-2+", "pl-3_3-land_units-land_unit-1-"], ["pl-3_3-source-base-1+", "pl-3_3-source-base-2-", "pl-3_3-source-base-3-"], ["pl-3_3-wait_for-task_force-3+"]] and "As the order above" not in nm_["said"]
          and nm_["ids"][-1] == "pl-3_3-ships-back" and nm_["srcIds"][-1] == "pl-3_3-source-back" and nm_["said"].endswith("CHOOSE FROM THE LIST CHOOSE ON THE CHART AS THE ORDER ABOVE"),
          f"G4: naming the first unit sets the mode only; with units named the line shows their rows first, ticked, then the others it offers where it offers three or fewer, the count, the buttons and AS THE ORDER ABOVE ({n['mode']}, {nm_['ticks']}, {nm_['said']})")
    check(n["sent"][0] == n["sent"][1] == [{"limit": "forces", "task_forces": [1], "ships": [], "source": 1, "land_units": [2]}, {"limit": "wait_for", "task_force": 3}] and n["sourceOne"] == [3, False],
          f"G13, G2: what a landing sends for the same units named is what it sent, and its source takes one ({n['sent']}, {n['sourceOne']})")
    check(n["back"][:7] == ["staff", 0, "staff", 0, None, None, 0] and n["back"][7] == ["drawPlan:pl-3_3-ships-list", "limAsk", "drawPlan:pl-3_3-land_units-list", "limAsk", "drawPlan:pl-3_3-source-list", "limAsk", "drawPlan:pl-3_3-wait_for-list", "limAsk"] and n["lastOff"] == ["staff", []],
          f"G4: AS THE ORDER ABOVE takes every unit off and taking the last off sets the mode staff ({n['back']}, {n['lastOff']})")
    m6 = r["more"]
    check(m6["ticks"] == 6 and m6["ids"] == ["pl-4_4-ships-count", "pl-4_4-ships-more", "pl-4_4-ships-list", "pl-4_4-ships-chart"] and "8 named of 10 offered" in m6["said"] and "and 2 more" in m6["said"] and m6["offered"] == 10,
          f"G6: a line of a landing shows its named units to six and \"and N more\" ({m6})")
    op = r["open"]
    check(op["key"] == "pl-4_4-ships" and op["by"] == "force" and op["head"] == ["fl", "p-list-count"] and op["buttons"] == 0 and op["foot"] is False and op["listing"] and op["count"] == ["8 named of 10 offered"] * 2 and op["count2"] == ["7 named of 10 offered"] * 2
          and op["bys"] == ["p-list-by-force", "p-list-by-port", "p-list-by-none"] and op["closed"]["key"] is None and op["closed"]["foot"] is True and not op["closed"]["listing"] and op["closed"]["calls"] == ["drawLandingPaper:pl-4_4-ships-list"],
          f"G6, G10: the list opens from a landing's line as from FORCES and LIMITS, grouped as a forces line is, with the line's name and the count in its first row and no button, the count said again in the foot, and DONE closes it and draws the line again ({op})")
    check(op["protBy"] == "of" and op["protClosed"] == ["drawLimits:lim-protected-list"], f"G3, G7: Protected ships' list opens grouped By force and closing it draws the limits' line again ({op['protBy']}, {op['protClosed']})")
    d = r["ord"]
    check(d["limit"] == ["change", "drawLimits:F", "limSummary", "drawStrip", "limAsk"] and d["limitTouched"] is True and d["limitNull"] == ["drawLimits:F"] and d["plan"] == ["change", "drawPlan:F", "limAsk"]
          and d["landing"] == ["change", "drawLandingPaper:F", "limAsk"] and d["planNull"] == ["drawPlan:F"] and d["sets"] == ["c", "drawLimits:Z", "limSummary", "drawStrip", "limAsk", "p", "drawPlan:Y", "limAsk"],
          f"G7: draftSet makes the change, then for a limit draws the limits, says the limits' line, draws the strip and asks the staff; for a plan draws YOUR PLAN or the landing's paper and asks the staff; limSet and planSet are each one call of it ({d})")
    # G11
    tm = r["trial"]
    ports = {(b["place"]["q"], b["place"]["r"]) for b in tm["bases"]}
    ship_handles = [s["ship"]["handle"] for f in tm["forces"] for s in tm["entities"][f["task_force"]["handle"]]["entity"]["ships"]] + [h for h in tm["entities"] if h.startswith("ship:")]
    in_port = [s["handle"] for b in tm["bases"] for s in tm["entities"][b["base"]["handle"]]["entity"]["ships_in_port"]]
    sea = tm["forces"][40:]
    handles = [x[k]["handle"] for k, group in (("base", tm["bases"]), ("task_force", tm["forces"]), ("air_group", tm["air"]), ("land_unit", tm["units"]), ("submarine", tm["boats"])) for x in group] + ship_handles
    check(len(tm["bases"]) == 60 and [b["base"]["name"] for b in tm["bases"]] == [f"Trial port {i}" for i in range(1, 61)] and len(ports) == 60 and [f["task_force"]["name"] for f in tm["forces"]] == [f"Trial force {i}" for i in range(1, 61)]
          and all(f["ships_afloat"] == 5 and len(tm["entities"][f["task_force"]["handle"]]["entity"]["ships"]) == 5 for f in tm["forces"])
          and [(f["place"]["q"], f["place"]["r"]) for f in tm["forces"][:40]] == [(b["place"]["q"], b["place"]["r"]) for b in tm["bases"][:40]] and len({(f["place"]["q"], f["place"]["r"]) for f in sea}) == 20 and not any((f["place"]["q"], f["place"]["r"]) in ports for f in sea),
          "G11: 60 ports named Trial port 1 to 60 at hexes of their own and 60 forces named Trial force 1 to 60 of five ships each, the first 40 lying one at each of the first 40 ports and the last 20 at sea, each at a hex of its own that is no port's")
    singles = [h for h in tm["entities"] if h.startswith("ship:")]
    check(len(ship_handles) == 400 and len(set(ship_handles)) == 400 and len(singles) == 100 and sorted(ship_handles, key=lambda h: int(h.split(":")[1])) == [f"ship:{i}" for i in range(1, 401)]
          and all(tm["entities"][h]["entity"]["cargo_capacity_t"] is not None for h in singles) and len(set(in_port)) == len(in_port) and set(singles) <= set(in_port)
          and all(sum(1 for s in tm["entities"][b["base"]["handle"]]["entity"]["ships_in_port"] if s["handle"] in singles) in (1, 2) for b in tm["bases"]) and len(tm["entities"]) == 60 + 60 + 100,
          f"G11: 400 ships in all and none twice, 100 of them single ships in port spread over the 60 ports in turn, with the entities a get_entity of each force, base and single ship would give ({len(tm['entities'])})")
    ashore = [u for u in tm["units"] if u["men_ashore"] > 0]; at_air = {}
    for a in tm["air"]: at_air[a["location"]["handle"]] = at_air.get(a["location"]["handle"], 0) + 1
    names_ok = (all(s["ship"]["name"] == "Trial ship " + s["ship"]["handle"].split(":")[1] for f in tm["forces"] for s in tm["entities"][f["task_force"]["handle"]]["entity"]["ships"])
                and [a["air_group"]["name"] for a in tm["air"]] == [f"Trial group {i}" for i in range(1, 121)] and [u["land_unit"]["name"] for u in tm["units"]] == [f"Trial unit {i}" for i in range(1, 81)] and [b["submarine"]["name"] for b in tm["boats"]] == [f"Trial boat {i}" for i in range(1, 41)])
    check(len(tm["air"]) == 120 and sorted(at_air, key=lambda h: int(h.split(":")[1])) == [f"base:{i}" for i in range(1, 31)] and set(at_air.values()) == {4} and len(tm["units"]) == 80 and len(ashore) == 70 and {(u["place"]["q"], u["place"]["r"]) for u in ashore} == {(b["place"]["q"], b["place"]["r"]) for b in tm["bases"][:20]}
          and all(u["place"] is None and u["men_aboard"] > 0 for u in tm["units"] if u["men_ashore"] == 0) and len([u for u in tm["units"] if u["men_ashore"] == 0]) == 10
          and len(tm["boats"]) == 40 and len({(b["place"]["q"], b["place"]["r"]) for b in tm["boats"]}) == 40 and all(b["state"] == "on_station" for b in tm["boats"]) and names_ok and len(handles) == len(set(handles)) and sorted(tm) == sorted(["forces", "bases", "air", "units", "boats", "entities"]),
          "G11: 120 air groups, four at each of the first 30 ports; 80 land units, 70 ashore over the first 20 ports and 10 aboard; 40 boats on station at hexes of their own; every ship, group, unit and boat named as the statement says, and every handle its own")
    an = r["answers"]
    check(an["entity"] == {"ok": tm["entities"]["task_force:1"]} and an["preview"] == {"ok": {"status": "refused", "reason": {"text": "This is a trial at size: nothing is asked of the staff."}}} and an["measure"] == {"ok": {"route_found": False}}
          and "refused" in an["other"] and "refused" in an["path"],
          f"G12: trialAnswer answers get_entity from the model, preview with the refusal, measure with no route and anything else with a refusal ({an['preview']}, {an['other']})")
    # G8: what the paper says of a head is as it was
    check("function limHead(name) { var h = el('div', 'limhead'); h.appendChild(el('span', 'fl', name)); return h; }" in text and p["unset"]["kids"][0] == "limhead" and "function itemCheck(id, it, on, change) {" in text,
          "G8: a line's head and its rows are drawn by the functions they were drawn by")


def a_read_that_fails():
    """A mend to the order paper's lists (decision 0252; the architect's ruling 2 on the build of stage 4b): a read of a force, a
    base or a ship that fails is asked again and then said, and is not kept as an empty answer for the life of the draft. With it,
    what a line says while its units are read, and a figure that left its unit on a line of its own. By the page's text and the
    page's own functions run in node. Written by the architect before the build; the words and figures here are his and are
    changed by nobody else.

    Every word a player reads that this adds: "Reading what is offered." (H3), "not all could be read"
    (H4), and READ AGAIN (H4). None goes.

    The read.
    H1. `limGet(h)` asks `get_entity` for a handle once for a draft, as now, and where the call fails asks again: three tries in
        all, the second 500 ms after the first fails and the third 1500 ms after the second fails. An answer that comes for a draft
        since put away is dropped, as now. While a try is awaited or to come, `limEnt[h]` is null, as now while the first is awaited.
        When the third fails `limEnt[h]` is `{ failed: true }`, which a list reads as it reads an entity with nothing in it. The
        page's text holds `var LIM_TRIES = 3;` and no `mine[h] = {}` in a `catch`.
    H2. Two pure functions over what is read: `limReading(ent)` is true where any value of `ent` is null; `limFailed(ent)` is the
        number of its values that have `failed`. Run in node: ({a: {}, b: null}) is reading, with 0 failed; ({a: {failed: true}, b:
        {ships: []}, c: {failed: true}}) is not reading, with 2 failed; ({}) is not reading, with 0.

    What a line says.
    H3. `countSays(named, offered, reading, failed)`, a new pure function, is what a line's count says: where `reading` is true it
        is "Reading what is offered."; else it is `countWords(named, offered)`, and where `failed` is above 0, that and " \u00b7 not
        all could be read". (0, 0, true, 0) is "Reading what is offered."; (0, 2, false, 0) is "0 named of 2 offered"; (1, 14,
        false, 1) is "1 named of 14 offered \u00b7 not all could be read"; (0, 13, false, 2) is "0 named of 13 offered \u00b7 not
        all could be read". So a line never says "0 named of 0 offered" while its forces are being read. (Mended by the architect
        on reading pull request 871, Nov 30, 2026: the statement first had the number that failed, "2 could not be read". What
        fails is a read of a force, a base or a ship, and what is offered is units: on a hold whose every read failed the line
        said "0 named of 15 offered \u00b7 16 could not be read", two counts of different things side by side.)
    H4. The two lines whose units are read through `limGet` say their count so, on the paper (`lim-KEY-count`) and in the list
        (`p-list-count` and `p-list-count-foot`): Ships and forces (and a supply order's Ships), and Protected ships, with
        `limReading(limEnt)` and `limFailed(limEnt)`. Every other line says `countWords` as it did. Where `limFailed(limEnt)` is
        above 0 each of the two has, after its count on the paper, a quiet button READ AGAIN (`lim-KEY-again`): it takes every
        failed answer out of `limEnt` and draws the lines again, which asks for each afresh, three tries as H1 has them. The
        sentence of what is not named yet, the rows, CHOOSE FROM THE LIST and what the order needs before it is signed are as they
        were: a read that failed does not by itself stop an order being signed.

    A figure and its unit.
    H5. What a ship carries is said with the figure and its "t" held together: `limSupplyShips` writes " · carries ", the
        figure and " t" (a space that does not break). In the page's text the old `' t'` after the figure of that label is
        gone. Nothing else of a label or a fact changes.

    What does not change.
    H6. What any order sends; what a list offers once its units are read; `listSync`, which draws the list again when what is
        offered changes; every other call the page makes. No tool is asked anything new."""
    print("-- a read that fails: asked three times, then said on the line with READ AGAIN; what a line says while it reads", flush=True)
    text = page_text()
    # H1 to H3: the page's own functions, run in node with a stand-in for the call and for the timers.
    code = "".join(cut_function(text, h) + "\n" for h in ["  function countWords(", "  function limReading(", "  function limFailed(", "  function countSays(", "  function lineSays(", "  function limGet("]) + "  var LIM_TRIES = 3;\n" + r"""
let limEnt = {}, limDraw = 0, drawn = 0; function drawLimits() { drawn += 1; }
const timers = []; function setTimeout(fn, ms) { timers.push({ fn: fn, ms: ms }); return timers.length; } function clearTimeout() {}
let script = [], asked = []; function api(tool, args) { asked.push([tool, args.handle]); const next = script.shift(); return next === 'fail' ? Promise.reject(new Error('down')) : Promise.resolve({ entity: next }); }
const flush = () => new Promise(r => setImmediate(r));
async function main() {
  const out = {};
  out.reading = [limReading({ a: {}, b: null }), limFailed({ a: {}, b: null }), limReading({ a: { failed: true }, b: { ships: [] }, c: { failed: true } }), limFailed({ a: { failed: true }, b: { ships: [] }, c: { failed: true } }), limReading({}), limFailed({})];
  out.says = [countSays(0, 0, true, 0), countSays(0, 2, false, 0), countSays(1, 14, false, 1), countSays(0, 13, false, 2), countSays(5, 6, true, 3)];
  // three tries, 500 ms then 1500 ms, then the answer is kept as failed
  script = ['fail', 'fail', 'fail']; asked = [];
  const first = limGet('task_force:1'), again = limGet('task_force:1');
  out.first = [first, again, limEnt['task_force:1'], asked.length];
  await flush(); out.after1 = [limEnt['task_force:1'], timers.map(t => t.ms)];
  timers.shift().fn(); await flush(); out.after2 = [limEnt['task_force:1'], asked.length, timers.map(t => t.ms)];
  timers.shift().fn(); await flush(); out.after3 = [limEnt['task_force:1'], asked.length, timers.map(t => t.ms), drawn];
  timers.length = 0; out.kept = limGet('task_force:1'); out.keptAsked = asked.length;
  // a second try that answers is kept as the answer
  script = ['fail', { ships: [1] }]; asked = []; timers.length = 0; limGet('base:1'); await flush(); const t = timers.shift(); t.fn(); await flush();
  out.recovered = [limEnt['base:1'], asked.length, t.ms];
  // an answer that comes for a draft put away is dropped, and no try is made for it
  script = ['fail', { ships: [9] }]; asked = []; timers.length = 0; limGet('base:2'); const old = limEnt; limEnt = {}; await flush();
  out.putAway = [timers.length, old['base:2'], 'base:2' in limEnt, asked.length];
  script = ['fail', 'fail']; asked = []; timers.length = 0; limGet('base:3'); await flush(); const pending = timers.shift(); limEnt = {}; pending.fn(); await flush();
  out.putAway2 = [asked.length, Object.keys(limEnt).length, timers.length];
  // lineSays: the two lines read through limGet say it so, every other line as it did
  limEnt = { a: null }; out.line = [lineSays('ships', 0, 0), lineSays('protected', 0, 0), lineSays('air_groups', 0, 0), lineSays('pl-3_3-ships', 0, 0)];
  limEnt = { a: { failed: true }, b: {} }; out.line2 = [lineSays('ships', 1, 14), lineSays('protected', 0, 2), lineSays('land_units', 1, 14), lineSays('source', 1, 3)];
  return out;
}
"""
    r = run_in_node(code, None)
    check(r["reading"] == [True, 0, False, 2, False, 0], f"H2: limReading is true where any value is null and limFailed counts the values that failed ({r['reading']})")
    check(r["says"] == ["Reading what is offered.", "0 named of 2 offered", "1 named of 14 offered \u00b7 not all could be read", "0 named of 13 offered \u00b7 not all could be read", "Reading what is offered."],
          f"H3: countSays says \"Reading what is offered.\" while reading, else the count and where a read failed \" \u00b7 not all could be read\" ({r['says']})")
    check(r["first"] == [None, None, None, 1] and r["after1"] == [None, [500]] and r["after2"] == [None, 2, [1500]] and r["after3"] == [{"failed": True}, 3, [40], 0] and r["kept"] == {"failed": True} and r["keptAsked"] == 3,
          f"H1: a failed get_entity is asked again, the second 500 ms after the first fails and the third 1500 ms after the second, three tries in all, then kept as failed and not asked a fourth time; null while a try is awaited or to come ({r['first']}, {r['after1']}, {r['after2']}, {r['after3']})")
    check(r["recovered"] == [{"ships": [1]}, 2, 500], f"H1: a try that answers is the answer ({r['recovered']})")
    check(r["putAway"] == [0, None, False, 1] and r["putAway2"] == [1, 0, 0],
          f"H1: an answer for a draft since put away is dropped and a retry that is due for it asks nothing ({r['putAway']}, {r['putAway2']})")
    check(r["line"] == ["Reading what is offered.", "Reading what is offered.", "0 named of 0 offered", "0 named of 0 offered"] and r["line2"] == ["1 named of 14 offered \u00b7 not all could be read", "0 named of 2 offered \u00b7 not all could be read", "1 named of 14 offered", "1 named of 3 offered"],
          f"H4: Ships and forces and Protected ships say their count by countSays and every other line by countWords ({r['line']}, {r['line2']})")
    # the page's text
    check("var LIM_TRIES = 3;" in text and not re.search(r"catch\(function \(\) \{ mine\[h\] = \{\}", text) and "mine[h] = { failed: true }" in text,
          "H1: the page holds LIM_TRIES = 3 and keeps a read that failed three times as { failed: true }, no empty answer in a catch")
    lb = cut_function(text, "  function lineBody(")
    check("lineSays(key, named.length, list.length)" in lb and "'READ AGAIN'" in lb and "again.id = P + '-again'" in lb and "(key === 'ships' || key === 'protected') && limFailed(limEnt) > 0" in lb
          and "if (limEnt[k] && limEnt[k].failed) delete limEnt[k]" in lb and lb.index("cnt.id = P + '-count'") < lb.index("'READ AGAIN'") < lb.index("'and ' + r.more"),
          "H4: a line of Ships or Protected ships that has a read failed has READ AGAIN (lim-KEY-again) after its count, which takes the failed answers out of limEnt and draws the lines again")
    lc = cut_function(text, "  function listCount() {")
    check("lineSays(listKey," in lc and "$('p-list-count').textContent = said; $('p-list-count-foot').textContent = said;" in lc, "H4: the list says its count in its head and foot by the same words")
    check("carries ' + commas(String(Math.round(it.cap))) + '\\u00a0t'" in text and "String(Math.round(it.cap))) + ' t'" not in text,
          "H5: what a ship carries is written with a non-breaking space before \"t\", and the old ' t' after the figure is gone")


def choosing_on_the_chart():
    """Decision 0252, stage 5a: a line that names units is answered on the chart as it is from the list (rule 3). The paper draws
    back to a slip, what the line offers is ringed on the chart and what is named is drawn whole, a touch names or takes off, and
    DONE brings the paper back. By the page's text and by the page's own pure functions run in node, over small lists and over
    `trialModel`'s side. Written by the architect before the build; the words and figures here are his and are changed by nobody
    else. This is the stage a script reads least of: what the chart looks like under a pick is judged by eye, by the list in the
    as-built file ("Stage 5, as planned"), on the 39 days and at size through `flagplotTrial()`.

    The stage is cut in two, and this is the first part: naming units and bases on the chart. Stage 5b moves the four picks of a
    place that the page already has (a course's points, a march's place, a boat's station, the middle of Keep within) to the slip,
    so that there is one way to pick, and mends three older faults of those picks. Until then those four are as they are.

    Every word a player reads that this stage adds: TAKE BACK THE LAST, ALL IN VIEW (K7); "Nothing offered lies there." (K9); and
    CHOOSE ON THE CHART on every line (it was on the source). Words that go: DONE ON THE CHART and "Touch the base the supply comes
    from." of the source's old pick, and "Touch one of the bases the list offers."

    Which lines.
    K1. Every line registered for the list (`listLine[id]`, G1) can be answered on the chart: ships and forces, air groups, land
        units, boats and the source of an order to the staff and of a change of limits; Protected ships; Wait for; and a written
        landing's four lines. Each item a line offers has `hex`, `{q, r}`, where it lies, or none: a task force its place; a single
        ship and a ship of a force her port's or her force's; an air group where `airPlace` has it; a land unit its place where it
        has one; a boat hers; a base its own. An item with no `hex` (a unit aboard with no place of its own) is not on the chart
        and is named from the list.
        (Amended Dec 1, 2026, by the architect on the first pass of the build: a land unit aboard ship has a place for this: the hex of the task force, or of the port, that
        holds the first ship she is aboard, where the page holds that force's ships (`u.aboard[0].ship` among the ships of a
        force read through `limGet`, or among a base's ships in port). On the first day of the 39 days the chart offered none of
        the ten units afloat; a player touches the transports and finds them in the slip. Where the page cannot tell where her
        ship lies she has no `hex`, as before. `itemHex` gives it and no tool is asked anything new.)
    K2. In the foot of each such line (`limfoot`, G9), after CHOOSE FROM THE LIST, a quiet button CHOOSE ON THE CHART
        (`P-chart`, P the line's id as `lineId` gives it: `lim-ships-chart`, `lim-source-chart`, `pl-3_3-ships-chart`), on every
        paper that has the line, at every count. Its click is `startPick(id)`.
    K3. The source's old pick is gone: `pickSource`, `stopSource`, `picking === 'source'` and `id="lim-source-pick"` are not in the
        page's text. The source is picked as every line is; it takes one, and K10 ends its pick at the first base named.

    The slip.
    K4. `<div id="slip" hidden>` is a child of the body, after the paper. `startPick(id)` sets `picking = 'units'` and `pickLine =
        id`, gives the canvas the class `picking` as every pick does, gives the paper the class `slipped`, shows the slip and draws
        the chart's marks. The style holds `#paper.slipped { display: none; }`. `endPick()` undoes each: `picking = false`, the
        classes off, the slip hidden and emptied, the paper shown, `drawLimits` or the plan drawn again with the focus on the
        line's CHOOSE ON THE CHART, the line brought into view, and the staff asked once (K12). `dropPaper` ends a pick.
        (Amended Dec 1, 2026, by the architect on the first pass of the build: while units are picked the body has the class `slipping`, set by `startPick` and taken off by
        `endPick`, and the style holds, outside any `@media`, `body.slipping #sheet { visibility: hidden; }`: a paper for reading
        that the order paper lay over, the plan's paper under a change of limits, is put by with it, since it would lie over the
        chart; it is there again when the pick ends. `startPick` also shuts the stop paper's drawer where it is open
        (`setDrawer(false)`).)
    K5. Where the slip lies, by the style: `#slip { position: fixed; z-index: 25; top: 0; left: 0; right: 0; }` and, in one block
        `@media (min-width: 1100px) {`, `#slip { top: 12px; left: calc(var(--sp-w) + 16px); right: 200px; }`. So from 1100 px it is
        a bar along the top of the chart, between the stop column and the menus; under 1100 px it runs the window's width along
        the top, over the stop paper's head and the menus, and the chart's own controls at the bottom right stay in reach. Under
        760 px the chart has the whole window but for it.
        (Amended Dec 1, 2026, by the architect on the first pass of the build: under 1100 px the stop paper and the menus are put by while units are picked: in the block
        `@media (max-width: 1099px) {` the style holds `body.slipping .stoppaper, body.slipping .menus { display: none; }`. The
        slip covered the stop paper's head and left NEXT DAY and CARRY ON showing under it. Under 1100 px the slip's three
        buttons are drawn before its names and its place's rows, by the style and not by the order of the page's elements, which
        is K7's: a port of six rows pushed them out of reach.)
    K6. `coverTop()`, a new function, is the slip's `offsetHeight` where it is shown and 0 where it is not, and `easeView` eases
        a second offset, `viewY`, to half of it, which `applyView` gives the camera with `viewX`: the chart's view is moved down so
        that what was at the middle of the window is at the middle of the part below the slip. `coverRight` counts a paper that
        is `slipped` as 0.
        (Amended Dec 1, 2026, by the architect on the first pass of the build: the view is moved by the slip's height as it is when the pick begins, kept in `slipBase` by
        `startPick` after the slip is first drawn and before `slip-here` holds anything; `coverTop()` gives `slipBase` while a pick
        is on and 0 otherwise, and does not read the slip's height again. The chart drifted each time the slip grew or shrank.
        And where, when the pick begins, no lit place is in view (`inView`, K11), the table is turned to the lit place nearest the
        order's place, by `turnTo`, as ON CHART turns it: leaned in on rung 2 both bases lay behind the slip.)
    K7. What the slip holds, in this order, each with the id given: `slip-title`, the order's heading and the line's name with
        " · " between ("Hold Espiritu Santo · Ships and forces"); `slip-count`, the count as the paper says it; `slip-named`,
        the labels of the first three named, in the list's order, with ", " between, and where more are named a quiet button "and
        N more" (`slip-more`), which ends the pick and opens the line's list; `slip-here`, what lies at the place last touched
        (K9); and three buttons, TAKE BACK THE LAST (`slip-undo`, disabled while nothing has been done in this pick), ALL IN VIEW
        (`slip-all`, not drawn where the line takes one) and DONE (`slip-done`). `slipNames(labels, most)`, a new pure function:
        (['A', 'B'], 3) is {said: 'A, B', more: 0}; (five labels, 3) is the first three and more 2; ([], 3) is {said: '', more: 0}.

    The chart under a pick.
        (Mended by the architect on reading the build of stage 5b, Dec 1, 2026: the slip's title says what is picked first and the order's heading after it, "Ships and
        forces \u00b7 Hold Espiritu Santo", for every pick: at 400 px a long heading cut the title short of the word that says
        what is being picked.)
    K8. `litPlaces(items, has)`, a new pure function, is what the chart draws and what a touch reads, from the same items the
        list draws: for each hex that holds an item with a `hex`, {q, r, n: how many items lie there, named: how many of them are
        named, items}, in the order each hex first comes in the list. `drawMarks`, while `picking === 'units'`, first lays a wash
        over the chart (`rgba(232, 226, 205, 0.45)`, the paper's colour, over the whole of it), then for each lit place a ring in
        the side's own blue `#1f4e8c`: dashed, of radius 10, where nothing there is named; whole and of width 3.4, of radius 12,
        with a disc of the same blue at 0.25 inside it, where all there are named; whole with no disc where some are. Beside a
        ring whose `n` is above 1, the count: "3" where none is named and "1/3" where one of three is. The pieces of the side's
        things that the line does not offer are drawn faint (their group's `visible` is not changed; their tile's material is set
        to 0.35 and put back by `endPick`), and those it offers are as they are. Nothing of the enemy is drawn differently.
        (Amended Dec 1, 2026, by the architect on the first pass of the build: a ring's radius is no more than fits its hex: the lesser of the figure above and 0.42 of the hex's
        radius on the chart for a dashed ring, 0.48 for a whole one, so that the rings of neighbouring hexes do not touch however
        far back the player sits. The rows `slip-here` shows for a place are the list's rows without a force's ships named under
        them.)
        (Amended Dec 1, 2026, by the architect on the second pass of the build: the marks are over the pieces and not under
        them. As built, a place's ring was painted on the chart, kept inside its hex, and a tile standing on the hex covered it:
        a force offered and not named looked as a force not offered does, and the chart did not say what a touch would name. This
        takes the place of the rings painted on the chart and of the note before it on their radius; the count stays painted,
        and `litPlaces` is what is drawn, as before.
        - A mark is a flat ring laid level over its hex, above the pieces, drawn after them and over them whatever stands on the
          hex (a mesh of `THREE.RingGeometry`, turned level, with a material that is `transparent`, has `depthTest: false` and a
          `renderOrder` above every piece's). The marks are the children of one group, `pickMarks`, made again by `drawPickMarks()`
          at every change of the pick and taken from the scene by `endPick`. Their colour is the side's blue, `0x1f4e8c`.
        - Offered and nothing there named: a ring from 0.50 to 0.64 of the hex's radius (`HEXR`), at 0.9.
        - Everything there named: a ring from 0.40 to 0.68 of the hex's radius at 1, and inside it a disc of 0.40 of the radius
          at 0.45 (`THREE.CircleGeometry`). Some there named and not all: that ring, and no disc.
        - So a mark stands round a tile and shows past its edges, a named place is filled and an offered one is open, and the
          rings of neighbouring hexes, whose centres are 1.73 of the radius apart, do not touch. `pickMarkOf(place)`, a new pure
          function, gives {inner, outer, ring, disc} in parts of the radius and the two strengths for a lit place: (n 1, named
          0) is {0.50, 0.64, 0.9, 0}; (n 1, named 1) is {0.40, 0.68, 1, 0.45}; (n 3, named 1) is {0.40, 0.68, 1, 0}; (n 3, named
          3) is {0.40, 0.68, 1, 0.45}.
        - The count is painted on the chart where it was, and stands past the ring: its left edge at 0.75 of the hex's radius
          right of the hex's centre and its foot as far above it.
        - What the line does not offer is plainly put by: its piece's tile is drawn at 0.25, where it was 0.35, and the wash
          over the chart is `rgba(232, 226, 205, 0.6)`, where it was 0.45. A piece the line offers, and every piece of a lit
          place, is at full strength. `endPick` puts every tile back as it was.)
        (Mended by the architect on the full reading, Dec 1, 2026, and built by him: the marks as the note above had them were
        found only by looking for them, thin rings in a blue that drew pale, among an order's plan marks drawn at full strength.
        What stands, and takes the place of that note's figures:
        - A mark is in the navy of the side's own lettering, `0x12335c`, at full strength, with a light edge round it, a ring of
          `0xf5efdc` at 0.95 from the mark's outer edge to 0.10 of the hex's radius beyond, so that it stands on sea, land and
          tile alike.
        - Offered and nothing there named: an open ring from 0.46 to 0.70 of the hex's radius. Everything there named: a whole
          disc of 0.70. Some there named and not all: a ring from 0.30 to 0.70. `pickMarkOf`: (n 1, named 0) is {inner 0.46,
          outer 0.70, ring 1, disc 0}; (n 1, named 1) and (n 3, named 3) are {inner 0, outer 0.70, ring 1, disc 1}; (n 3, named
          1) is {inner 0.30, outer 0.70, ring 1, disc 0}.
        - A mark is drawn larger the further back the player sits, so that it is found sat right back: `pickMarkScale()` is 1
          leaned right in and 2.4 sat right back, by `planZoom()`, as the plan's tags keep their size to the eye; each mark is
          scaled so when made and at every frame. Sat back, the marks of neighbouring hexes run into one another, as a chain;
          leaned in they part.
        - An order's plan is not drawn on the chart while units are chosen: `drawMarks` calls `drawPlanMarks` only where
          `picking !== 'units'`.)
    K9. A touch, while `picking === 'units'`: `up` hands the point to `pickUnits(p)`, which finds the hex nearest it as the other
        picks do and the lit place there. Where there is none, `slip-here` says "Nothing offered lies there." and nothing changes.
        Where one item lies there, it is named, or taken off if it was named, and `slip-here` shows it as a row with its tick and
        its facts, as the list shows a row. Where several lie there none is changed, and `slip-here` shows them all as rows with
        their ticks under a head that says the place ("At Saltmere", or its position where it has no name of ours), in the list's
        order, and a tick there names or takes off as a tick in the list does. A touch elsewhere replaces what `slip-here` shows.
        (Amended Dec 1, 2026, by the architect on the first pass of the build: a touch finds what the player sees, and not only the hex under his finger. `pickUnits` takes the
        point and the touch's place on the screen, and looks, in this order: for a piece or a base's tile under the touch
        (`tileAt`, as a touch with no paper open finds one), whose hex is then the place; else for the hex nearest the point, as
        before; and where that hex is not lit, for the lit place nearest it within one hex (`hexDist` of 1), the nearer to the
        point where two are. Only where none of the three finds a lit place does `slip-here` say "Nothing offered lies there."
        A touch on Espiritu Santo's mark, which sits off its hex's centre, named nothing. `pickHex(tile, hex, lit)`, a new pure
        function, holds the order: a tile with a lit hex gives that hex; a tile whose hex is not lit, or none, gives `hex` where
        it is lit; else the one lit place at distance 1, or the first of several in the list's order; else null.)
    K10. A line that takes one (`one`): naming a unit, by a touch or by a tick in `slip-here`, unticks any other and ends the pick
        (`endPick`), as the source's pick did. ALL IN VIEW is not offered.
    K11. ALL IN VIEW names every item of every lit place that is in view. `inView(x, y, box)`, a new pure function: a point of the
        window is in view where it is inside the window, right of `box.left`, below `box.top`, and left of `box.right` and above
        `box.bottom`; the page gives it each lit place's hex's centre as the camera has it and a box whose left is `coverLeft()`,
        whose top is the slip's bottom edge and whose right and bottom are the window's. (100, 100, {left: 0, top: 60, right: 800,
        bottom: 600}) is in view; (100, 40, the same) is not; (-5, 100) is not; (800, 100) is not. TAKE BACK THE LAST undoes the
        last thing done in this pick, whole: a touch, a tick in `slip-here`, or an ALL IN VIEW with every unit it named; pressed
        again it undoes the one before. `pickDone`, the list of what was done, each {h: [handles], was: [whether each was named]},
        is emptied by `startPick`.

    One draft.
    K12. A touch, a tick in the slip, ALL IN VIEW and TAKE BACK THE LAST change the draft through the line's `set` (G1), and so
        through `draftSet` (G7), which takes a fourth argument, `quiet`: while `picking === 'units'` the page passes true, and then
        the staff is not asked and no reading is drawn. `endPick` asks the staff once, by one `draftSet` of the line's scope with
        no change, where anything was done in the pick; where nothing was, it asks nothing. After each change the slip's count and
        names and the chart's marks are drawn again from the draft.
        (Amended Dec 1, 2026, by the architect on the first pass of the build: `endPick` asks the staff by a `draftSet` whose change does nothing, where anything was done in
        the pick, and makes no call where nothing was: `draftSet` asks only for a change, and DONE makes none.)
    K13. What is named on the chart is what is named: after `endPick` the line's rows on the paper are F3's of the draft, and the
        list opened then shows the same ticks. Run in node with stand-ins for the page: over a line of five items at three hexes,
        a touch on a hex of one names it, a second takes it off; a touch on a hex of three changes nothing and gives three rows;
        a tick of one of them names it; ALL IN VIEW with two of the three hexes in view names the items of those two and no other;
        TAKE BACK THE LAST then leaves what was named before it; and in each case `has` of the line answers as the draft does.

    Escape, the keys, the sizes.
    K14. Escape, while units are picked, ends the pick as DONE does and keeps what was named: the one listener answers "a place
        being picked" first, as now, and for `picking === 'units'` calls `endPick()`. Tab moves among the slip's buttons and the
        ticks of `slip-here`; Space ticks; Enter on a button presses it and signs nothing (the slip is not in the paper's form).
    K15. While units are picked the paper is not on the screen at any width (`slipped`), so the rule of stage 3 that makes the
        paper a 400 px card while `#scene.picking` holds does not show for this pick; it stands for the four picks of a place
        until stage 5b.

        (Amended Dec 1, 2026, decision 0252, stage 5b: K15 is ended: every pick puts the paper by, J2 of `one_way_to_pick`.)

    At size.
    K16. `litPlaces` over `trialModel`'s side, in node: for ships and forces, 80 lit places (the 60 ports and the 20 hexes of the
        forces at sea), 160 items in all and none twice; a port of the first 40 holds its force and its single ships; for air
        groups 30 places of four; for the source 60 places of one. Each call returns in under 50 ms.

    What does not change.
    K17. What any order sends; what a line offers and its order; the list, the rows and the count; the paper when no pick is on;
        the four picks of a place and their prompts (stage 5b); a touch on the chart when no paper is open; the cards; no tool is
        asked anything new."""
    print("-- choosing on the chart: the slip, what is ringed and what is named, a touch, all in view, one draft", flush=True)
    import re
    text = page_text()
    css = re.search(r"<style>(.*?)</style>", text, re.S).group(1)
    # ---- the page's own functions, run in node over a small side made here and over trialModel's
    heads = ["cleanName", "num", "nm", "itemHex", "aboardHex", "airPlace", "limPortShips", "limShips", "limSupplyShips", "limAir", "limUnits", "limBoats", "limTransportShips", "lineItems", "itemHex", "aboardHex", "baseAt", "byName", "byNear", "farFrom", "hexDist", "itemFacts", "commas", "shortType",
             "sourceChoices", "toggled", "litPlaces", "slipNames", "inView", "pickMarkOf"]
    items_code = "".join(cut_function(text, f"  function {h}(") + "\n" for h in heads) + cut_function(text, "  function trialModel(counts) {") + r"""
let trial = null, limCtx = null, draft = null; const hexes = [];
function limGet(h) { const e = trial.entities[h]; return e ? e.entity : null; }
const limEnt = new Proxy({}, { get: (t, k) => (trial.entities[k] ? trial.entities[k].entity : undefined) });
function draftPlace() { return { q: 0, r: 0 }; } function hexWords(pl) { return '(' + pl.q + ', ' + pl.r + ')'; }
function seat(counts) { trial = trialModel(counts); M.forces = trial.forces; M.bases = trial.bases; M.air = trial.air; M.units = trial.units; M.boats = trial.boats; M.names = {}; M.hexNames = {}; return trial; }
const hexKey = it => it.hex ? it.hex.q + ',' + it.hex.r : null;
function main() {
  const out = {}, times = [], timed = f => { const t = performance.now(); const r = f(); times.push(performance.now() - t); return r; };
  // K1: the small side
  seat({ ships: 20, forces: 3, ports: 3, air: 6, units: 4, boats: 2 });
  M.units[3].aboard = [{ ship: { handle: 'ship:1' }, men: 800 }]; const aboard1 = hexKey({ hex: aboardHex(M.units[3]) }); M.units[3].aboard = [{ ship: { handle: 'ship:999' }, men: 800 }]; const aboard2 = aboardHex(M.units[3]); M.units[3].aboard = [{ ship: { handle: 'ship:17' }, men: 800 }]; const aboard3 = hexKey({ hex: aboardHex(M.units[3]) }); M.units[3].aboard = [{ ship: { handle: 'ship:1' }, men: 800 }];
  const by = key => lineItems(key, 'hold').map(it => [it.h, hexKey(it)]);
  out.small = { forces: M.forces.map(f => f.place.q + ',' + f.place.r), bases: M.bases.map(b => b.place.q + ',' + b.place.r), ships: by('ships'), air: by('air_groups'), units: by('land_units'), boats: by('submarines'), source: by('source'),
    protected: lineItems('protected').map(it => [it.h, hexKey(it)]), wait_for: by('wait_for'), landing_ships: by('landing_ships'), landing_land_units: by('landing_land_units'), landing_source: by('landing_source'),
    aboard: [aboard1, aboard2, aboard3], unitPlaces: M.units.map(u => u.place ? u.place.q + ',' + u.place.r : null), airPlaces: M.air.map(a => airPlace(a) ? airPlace(a).q + ',' + airPlace(a).r : null) };
  // K16: the side at size
  seat();
  const none = () => false, big = {};
  const ships = timed(() => lineItems('ships', 'hold')), lit = timed(() => litPlaces(ships, none));
  big.ships = [ships.length, lit.length, lit.reduce((n, p) => n + p.n, 0), new Set([].concat(...lit.map(p => p.items.map(i => i.h)))).size, lit.every(p => p.named === 0)];
  const p0 = lit.filter(p => p.q === M.bases[0].place.q && p.r === M.bases[0].place.r)[0];
  big.port0 = [p0.n, p0.items.filter(i => /^task_force/.test(i.h)).length, p0.items.filter(i => /^ship/.test(i.h)).length];
  big.atSea = lit.filter(p => p.q >= 12).length;
  const air = timed(() => litPlaces(lineItems('air_groups', 'hold'), none)); big.air = [air.length, air.every(p => p.n === 4), air.reduce((n, p) => n + p.n, 0)];
  const src = timed(() => litPlaces(lineItems('source', 'hold'), none)); big.source = [src.length, src.every(p => p.n === 1)];
  const land = litPlaces(lineItems('land_units', 'hold'), none), boats = litPlaces(lineItems('submarines', 'hold'), none);
  big.land = [land.length, land.reduce((n, p) => n + p.n, 0)]; big.boats = [boats.length, boats.reduce((n, p) => n + p.n, 0)];
  big.slowest = Math.max.apply(null, times);
  out.big = big;
  // K8: litPlaces over a few items; K7: slipNames; K11: inView
  const its = [{ h: 'a', hex: { q: 1, r: 1 } }, { h: 'b', hex: { q: 1, r: 1 } }, { h: 'c', hex: { q: 2, r: 0 } }, { h: 'd' }, { h: 'e', hex: { q: 1, r: 1 } }];
  out.lit = litPlaces(its, h => h === 'a').map(p => [p.q, p.r, p.n, p.named, p.items.map(i => i.h).join('')]);
  out.names = [slipNames(['A', 'B'], 3), slipNames(['A', 'B', 'C', 'D', 'E'], 3), slipNames([], 3)];
  const box = { left: 0, top: 60, right: 800, bottom: 600 };
  out.marks = [[1, 0], [1, 1], [3, 1], [3, 3]].map(([n, named]) => pickMarkOf({ n, named }));
  out.view = [inView(100, 100, box), inView(100, 40, box), inView(-5, 100, box), inView(800, 100, box), inView(100, 600, box)];
  return out;
}
"""
    r = run_in_node(items_code, None)
    s = r["small"]
    check(s["forces"] == ["0,0", "1,0", "12,0"] and any(re.match(r"ship:", x[0]) for x in s["ships"]) and all(hx for h, hx in s["ships"]) and [x for x in s["ships"] if x[0] == "task_force:1"][0][1] == s["forces"][0]
          and [x for x in s["ships"] if x[0] == "task_force:3"][0][1] == s["forces"][2] and [x for x in s["ships"] if re.match(r"ship:", x[0])][0][1] in s["bases"],
          f"K1: a task force has its place and a single ship her port's ({s['ships']})")
    check(all(hx == s["airPlaces"][i] for i, (h, hx) in enumerate(sorted(s["air"], key=lambda x: int(x[0].split(":")[1])))) and all(hx in s["bases"] for h, hx in s["air"]),
          f"K1: an air group has the place airPlace has for her, her base's ({s['air']}, {s['airPlaces']})")
    check(sorted(s["units"], key=lambda x: int(x[0].split(":")[1])) == [["land_unit:%d" % (i + 1), s["unitPlaces"][i]] for i in range(3)] + [["land_unit:4", "0,0"]] and s["unitPlaces"][-1] is None and s["aboard"] == ["0,0", None, "1,0"],
          f"K1 (as amended): a land unit has its place where it has one; one aboard has the hex of the force or the port that holds her first ship where the page holds it, and none where it does not ({s['units']}, {s['aboard']})")
    check(all(hx is not None for h, hx in s["boats"]) and all(hx == s["bases"][int(h.split(":")[1]) - 1] for h, hx in s["source"]) and len(s["source"]) == 3
          and all(hx is not None for h, hx in s["wait_for"] if h != "land_unit:4") and dict(s["wait_for"])["land_unit:4"] == "0,0" and all(hx is not None for h, hx in s["landing_ships"] + s["landing_land_units"] + s["landing_source"]) and s["landing_land_units"][-1][1] == "0,0",
          f"K1: a boat has hers, a base its own, and Wait for and a landing's lines have the same ({s['boats']}, {s['source']}, {s['wait_for']})")
    check(all(hx is not None for h, hx in s["protected"]), f"K1: a ship of a transport force has her force's place and a ship in port her port's ({s['protected']})")
    check(r["lit"] == [[1, 1, 3, 1, "abe"], [2, 0, 1, 0, "c"]], f"K8: litPlaces gives {{q, r, n, named, items}} for each hex that holds an item with a hex, in the order each first comes, and leaves out an item with none ({r['lit']})")
    check(r["names"] == [{"said": "A, B", "more": 0}, {"said": "A, B, C", "more": 2}, {"said": "", "more": 0}], f"K7: slipNames ({r['names']})")
    check(r["marks"] == [{"inner": 0.46, "outer": 0.7, "ring": 1, "disc": 0}, {"inner": 0, "outer": 0.7, "ring": 1, "disc": 1}, {"inner": 0.3, "outer": 0.7, "ring": 1, "disc": 0}, {"inner": 0, "outer": 0.7, "ring": 1, "disc": 1}],
          f"K8 (as mended on the full reading): pickMarkOf gives an open ring from 0.46 to 0.70 where nothing is named, a ring from 0.30 to 0.70 where some are, and a whole disc of 0.70 where all are ({r['marks']})")
    check(r["view"] == [True, False, False, False, False], f"K11: inView is true inside the box and false at or beyond each edge ({r['view']})")
    b = r["big"]
    check(b["ships"] == [160, 80, 160, 160, True] and b["atSea"] == 20 and b["port0"] == [3, 1, 2], f"K16: ships and forces at size: 80 lit places, 20 of them at sea, 160 items and none twice; a port of the first 40 holds its force and its single ships ({b['ships']}, {b['atSea']}, {b['port0']})")
    check(b["air"] == [30, True, 120] and b["source"] == [60, True], f"K16: 30 places of four air groups and 60 places of one base ({b['air']}, {b['source']})")
    check(b["land"] == [20, 70] and b["boats"] == [40, 40] and b["slowest"] < 50, f"K16: of 80 land units the 70 ashore lie at 20 places (the 10 aboard have none) and 40 boats lie at 40, and each call returns in under 50 ms (the slowest took {b['slowest']:.2f} ms) ({b['land']}, {b['boats']})")
    # ---- K13 and K9 to K12: the page's own pick, run in node with stand-ins for the page, over a line of five items at three hexes
    pick_heads = ["cleanName", "num", "limRow", "limHead", "limRadio", "limCheck", "limBack", "toggled", "kindLine", "lineBody", "itemCheck", "handleId", "lineId", "listBys", "lineRows", "countWords", "limReading", "limFailed", "countSays", "lineSays", "staffOffered", "leftWords",
                  "litPlaces", "slipNames", "inView", "nearestHex", "hereHead", "slipBuild", "slipSync", "hereDraw", "pickSync", "pickName", "pickChange", "pickUndo", "pickAll", "pickUnits", "pickHex", "tileHex", "itemHex", "hexDist", "turnToLit", "turnToNearest", "startPick", "leavePick", "endPick", "pieceFaint", "fadePieces", "unfadePieces", "draftSet", "limSet", "coverTop"]
    pick = "".join(cut_function(text, f"  function {h}(") + "\n" for h in pick_heads) + re.search(r"^  var FROM_ABOVE = \{.*?\};$", text, re.M).group(0) + "\n" + text[text.index("  var LIMITS_OFFERED"):text.index("  // ---- end of the written plan model ----")] + r"""
Object.defineProperty(Node.prototype, 'dataset', { get() { return this._ds || (this._ds = {}); } }); Node.prototype.addEventListener = function (t, f) { this['on' + t] = f; }; Object.defineProperty(Node.prototype, 'firstChild', { get() { return this.kids[0]; } });
Node.prototype.focus = function () {}; Node.prototype.scrollIntoView = function () {}; Node.prototype.contains = function () { return false; };
Object.defineProperty(Node.prototype, 'id', { set(v) { this._id = v; made[v] = this; }, get() { return this._id; } });
Object.defineProperty(Node.prototype, 'classList', { get() { const s = this; return { add: c => { s.cls = (s.cls || new Set()).add(c); }, remove: c => { if (s.cls) s.cls.delete(c); }, contains: c => !!(s.cls && s.cls.has(c)) }; } });
const window = { innerWidth: 1000, innerHeight: 800 }; document.activeElement = null; document.body = new Node('body'); let slipBase = 0, tileNow = null; function drawPickMarks() {} function dropPickMarks() {} function setDrawer(o) { log.push('drawer:' + o); } function turnTo(pl) { log.push('turn:' + pl.q + ',' + pl.r); } function tileAt() { return tileNow; }
let lim, limCtx = null, draft = null, picking = false, here = { q: 0, r: 0 }, paper = { kind: 'staff' }, limKindName = 'hold', listLine = {}, limMarked = null, planMarked = null, g = null, ghosted = false, pieces = {}, statics = []; const limEnt = {};
const log = []; const canvas = { classList: { add(c) { log.push('canvas+' + c); }, remove(c) { log.push('canvas-' + c); } } };
function limKind() { return limKindName; } function supplyFloor() { return 30; } function draftForce() { return undefined; } function draftPlace() { return here; } function hexWords(pl) { return '(' + pl.q + ', ' + pl.r + ')'; }
function limSummary() { log.push('limSummary'); } function drawStrip() { log.push('drawStrip'); } function limAsk() { log.push('limAsk'); } function drawPlan(f) { log.push('drawPlan:' + f); } function drawLandingPaper(f) { log.push('drawLandingPaper:' + f); } function listSync() {} function showPrompt() {} function openList(k) { log.push('openList:' + k); }
let drawn = 0, lastRow = null; function drawLimits(f) { log.push('drawLimits:' + f); drawn += 1; if (lim && listLine.ships) lastRow = build(); }
// three hexes: A holds one item, B one, C three; the chart's hexes lie along a line and a touch is a point on it
const where = { A: [1, 0], B: [2, 0], C: [3, 0], E: [5, 0], F: [0, 0] };
const hexes = []; hexes.push(...Object.values(where).map(([q, r]) => [q, r, 'sea', q, r])); function world(lat, lon) { return { distanceTo: p => Math.hypot(lat - p.x, lon - p.y) }; }
const itemsOf = () => [{ h: 'task_force:1', label: 'Task Force 17', hex: { q: 1, r: 0 }, facts: ['3 ships'], ships: ['Hornet', 'Vincennes'] }, { h: 'task_force:2', label: 'Task Force 11', hex: { q: 2, r: 0 }, facts: ['1 ship'], ships: ['Lexington'] },
  { h: 'ship:3', label: 'Merrowdale, at Saltmere', hex: { q: 3, r: 0 }, facts: [], at: 'Saltmere' }, { h: 'ship:4', label: 'Thornwell, at Saltmere', hex: { q: 3, r: 0 }, facts: [] }, { h: 'ship:5', label: 'Orrin, at Saltmere', hex: { q: 3, r: 0 }, facts: [] }, { h: 'ship:6', label: 'Nobody, aboard', hex: null, facts: [] }];
let screens = { '1,0': [300, 200], '2,0': [350, 300], '3,0': [400, 40] }; function screenOf(q, r) { return screens[q + ',' + r] || null; } function pickBox() { return { left: 0, top: 60, right: 1000, bottom: 800 }; }
const touch = key => pickUnits({ x: where[key][0], y: where[key][1] }, { clientX: 0, clientY: 0 });
const have = () => ({ tf: lim.ships.task_forces.slice(), ships: lim.ships.ships.slice() });
const tickBy = id => { const o = []; (function w(n) { if (n.id === id) o.push(n); n.kids.forEach(w); })($('slip')); return o[0]; };
const idsOf = n => { const o = []; n.kids.forEach(function w(x) { if (x.id) o.push(x.id); x.kids.forEach(w); }); return o; };
const build = () => kindLine('ships', lim.ships.mode, m => { lim.ships.mode = m; }, () => itemsOf(), h => (/^task_force/.test(h) ? lim.ships.task_forces : lim.ships.ships).indexOf(num(h)) >= 0, (h, on) => toggled(/^task_force/.test(h) ? lim.ships.task_forces : lim.ships.ships, num(h), on));
const line = () => { lim = newLim(); limCtx = null; listLine = {}; return build(); };
function main() {
  const out = {}; $('p-title').textContent = 'Hold Espiritu Santo'; M.hexNames['3,0'] = 'Saltmere';
  line(); if (!paper) paper = { kind: 'staff' };
  // K4, K7: the pick begins
  $('slip').offsetHeight = 100; log.length = 0; startPick('ships');
  out.start = { slipBase, cover: coverTop(), body: document.body.classList.contains('slipping'), drawer: log.filter(x => /drawer/.test(x)), turned: log.filter(x => /turn:/.test(x)), picking, line: pickLine, canvas: log.filter(x => /canvas/.test(x)), paperSlipped: $('paper').classList.contains('slipped'), slipHidden: $('slip').hidden, done: pickDone.length };
  out.slip = { ids: $('slip').kids.map(k => k.id), btns: $('slip-btns').kids.map(k => k.id), words: $('slip-btns').kids.map(k => k.textContent), title: $('slip-title').textContent, count: $('slip-count').textContent, undoOff: $('slip-undo').disabled, btnType: $('slip-btns').kids.map(k => k.type) };
  // K9: a touch on a hex of one names it; a second takes it off
  touch('A'); out.t1 = [have(), $('slip-count').textContent, $('slip-named').textContent, $('slip-undo').disabled, idsOf($('slip-here')), tickBy('slip-here-task_force-1').checked];
  touch('A'); out.t2 = [have(), $('slip-named').textContent];
  // a touch on empty sea: nothing offered
  touch('E'); out.empty = [$('slip-here').textContent, have()];
  // a touch on a hex of three changes nothing and gives three rows; a tick of one names it
  touch('C'); out.three = { have: have(), rows: idsOf($('slip-here')), head: $('slip-here').kids[0].textContent, done: pickDone.length };
  tickBy('slip-here-ship-4').checked = true; tickBy('slip-here-ship-4').onchange(); out.tick = [have(), $('slip-count').textContent, tickBy('slip-here-ship-4').checked];
  // a touch elsewhere replaces what the slip shows
  touch('B'); out.elsewhere = [idsOf($('slip-here')), have()];
  // K11: all in view: A and C are in view, B (named just now) and nothing else; here C is out (y 40 above the slip's bottom 60), so A and B are in view
  out.before = have(); $('slip-all').onclick(); out.all = have();
  $('slip-undo').onclick(); out.undone = have(); $('slip-undo').onclick(); out.undone2 = have(); out.left = pickDone.length;
  screens['3,0'] = [400, 400]; screens['2,0'] = [350, 900]; pickDone.length = 0; lim.ships.task_forces.length = 0; lim.ships.ships.length = 0; pickAt = null; slipSync();
  touch('B'); out.pre = have(); $('slip-all').onclick(); out.all2 = have(); $('slip-undo').onclick(); out.undone3 = have();
  // K12: the staff is asked once, at DONE
  log.length = 0; const drawnBefore = drawn; endPick();
  out.ended = { log: log.slice(), picking, line: pickLine, slipHidden: $('slip').hidden, slipEmpty: $('slip').kids.length, paperSlipped: $('paper').classList.contains('slipped'), asked: log.filter(x => x === 'limAsk').length, drawn: drawn - drawnBefore };
  // the rows on the paper after: F3's of the draft
  out.rows = idsOf(lastRow).filter(i => /^lim-ships-(task_force|ship)/.test(i)); out.rowsTicked = lastRow ? true : false;
  // no pick: nothing was done, nothing is asked
  line(); startPick('ships'); log.length = 0; endPick(); out.quiet = log.filter(x => /^(limAsk|limSummary|drawStrip)$/.test(x)).length;
  // K12: through the page's own limSet, quietly while units are picked and not otherwise
  line(); log.length = 0; limSet('ships', () => log.push('change'), 'F'); out.loud = log.slice();
  line(); startPick('ships'); log.length = 0; limSet('ships', () => log.push('change'), 'F'); out.quietSet = log.slice(); leavePick();
  // K10: a line that takes one: naming a unit unticks any other and ends the pick; all in view is not offered
  lim = newLim(); listLine = {}; const bases = [{ h: 'base:1', label: 'Saltmere', hex: { q: 1, r: 0 } }, { h: 'base:2', label: 'Thornwick', hex: { q: 2, r: 0 } }];
  listLine.source = { name: 'From', items: () => bases, has: h => lim.source === num(h), apply: (h, on) => { if (on) lim.source = num(h); else lim.source = null; }, set: (change) => change(), one: true, bys: [] };
  lim.source = 1; startPick('source'); log.length = 0; const one = { btns: $('slip-btns').kids.map(k => k.id) }; touch('B'); one.after = [lim.source, picking, log.filter(x => /canvas-/.test(x)).length, $('slip').hidden];
  startPick('source'); $('slip-here').kids.length; touch('A'); one.again = [lim.source, picking]; out.one = one;
  // pieces: the side's own that the line does not offer are faint, put back by the end; the enemy's not touched
  const mats = () => [{ transparent: false, opacity: 1 }, { transparent: false, opacity: 1 }, { transparent: false, opacity: 1 }], grp = (side, thing) => ({ children: [{ material: mats() }], userData: { side, alpha: 1, thing } }), op = x => x.children[0].material.map(m => m.opacity).join();
  lim = newLim(); listLine = {}; line(); pieces = { 'task_force:1': { grp: grp('own') }, 'task_force:9': { grp: grp('own') } };
  statics = [grp('own', { kind: 'base', base: { base: { handle: 'base:1' }, place: { q: 3, r: 0 } } }), grp('own', { kind: 'base', base: { base: { handle: 'base:2' }, place: { q: 9, r: 9 } } }), grp('own', { kind: 'boat', boat: { submarine: { handle: 'submarine:1' } } }), grp('enemy', { kind: 'contact' })];
  startPick('ships'); out.faint = [op(pieces['task_force:1'].grp), op(pieces['task_force:9'].grp), op(statics[0]), op(statics[1]), op(statics[2]), op(statics[3])]; leavePick();
  out.back = [op(pieces['task_force:1'].grp), op(pieces['task_force:9'].grp), op(statics[1]), op(statics[2]), op(statics[3])];
  // K6
  out.cover = [coverTop(), document.body.classList.contains('slipping')];
  // K6: no lit place in view as the pick begins: the table is turned to the one nearest the order's place
  screens = { '1,0': [300, 20], '2,0': [350, 900], '3,0': [-40, 400] }; line(); log.length = 0; startPick('ships'); out.turn = log.filter(x => /turn:/.test(x)); leavePick();
  screens = { '1,0': [300, 200], '2,0': [350, 300], '3,0': [400, 400] };
  // K9: what the touch means: a tile under it, the hex under it, a lit place one hex off
  line(); startPick('ships');
  tileNow = { kind: 'force', force: { place: { q: 1, r: 0 } } }; touch('E'); out.byTile = [have(), pickAt]; touch('E'); out.byTile2 = have(); tileNow = null;
  touch('F'); out.oneOff = [have(), pickAt]; touch('F'); out.oneOff2 = have(); tileNow = { kind: 'contact' }; touch('E'); out.enemyTile = [$('slip-here').textContent, have()]; tileNow = null; leavePick();
  out.pick = [pickHex({ q: 1, r: 0 }, { q: 9, r: 9 }, [{ q: 1, r: 0 }]), pickHex({ q: 7, r: 7 }, { q: 5, r: 0 }, [{ q: 5, r: 0 }]), pickHex(null, { q: 2, r: 0 }, [{ q: 1, r: 0 }]), pickHex(null, { q: 2, r: 0 }, [{ q: 3, r: 0 }, { q: 1, r: 0 }]), pickHex(null, { q: 9, r: 0 }, [{ q: 1, r: 0 }]), pickHex(null, null, [{ q: 1, r: 0 }]), pickHex({ q: 1, r: 0 }, { q: 1, r: 0 }, [])];
  return out;
}
"""
    r = run_in_node(pick, None)
    s = r["start"]
    check(s["picking"] == "units" and s["line"] == "ships" and "canvas+picking" in s["canvas"] and s["paperSlipped"] and s["slipHidden"] is False and s["done"] == 0,
          f"K4: startPick(id) sets picking to 'units' and pickLine, gives the canvas the class picking and the paper the class slipped, shows the slip and empties the undo list ({s})")
    sl = r["slip"]
    check(sl["ids"] == ["slip-title", "slip-count", "slip-named", "slip-here", "slip-btns"] and sl["btns"] == ["slip-undo", "slip-all", "slip-done"] and sl["words"] == ["TAKE BACK THE LAST", "ALL IN VIEW", "DONE"] and sl["title"] == "Ships and forces · Hold Espiritu Santo" and sl["undoOff"] is True and sl["btnType"] == ["button"] * 3,
          f"K7: the slip holds, in order, the title, the count, the names, what lies at the place last touched, and TAKE BACK THE LAST (disabled until something is done), ALL IN VIEW and DONE ({sl})")
    check(sl["count"] == "0 named of 6 offered", f"K7: the count is the paper's own words ({sl['count']})")
    t1 = r["t1"]
    check(t1[0] == {"tf": [1], "ships": []} and t1[1] == "1 named of 6 offered" and t1[2] == "Task Force 17" and t1[3] is False and t1[4] == ["slip-here-task_force-1"] and t1[5] is True and r["t2"][0] == {"tf": [], "ships": []} and r["t2"][1] == "",
          f"K9: a touch on a hex of one item names it and shows it as a row with its tick; a second takes it off ({t1}, {r['t2']})")
    check(r["empty"][0] == "Nothing offered lies there." and r["empty"][1] == {"tf": [], "ships": []}, f"K9: a touch where nothing is offered says \"Nothing offered lies there.\" and changes nothing ({r['empty']})")
    th = r["three"]
    check(th["have"] == {"tf": [], "ships": []} and th["rows"] == ["slip-here-ship-3", "slip-here-ship-4", "slip-here-ship-5"] and th["head"] == "At Saltmere" and th["done"] == 2,
          f"K9: a touch on a hex of three changes none and shows them all as rows with their ticks, under the place's name ({th})")
    check(r["tick"][0] == {"tf": [], "ships": [4]} and r["tick"][1] == "1 named of 6 offered" and r["tick"][2] is True and r["elsewhere"][0] == ["slip-here-task_force-2"] and r["elsewhere"][1]["tf"] == [2],
          f"K9, K13: a tick of one of the three names it, and a touch elsewhere replaces what the slip shows ({r['tick']}, {r['elsewhere']})")
    check(r["before"] == {"tf": [2], "ships": [4]} and r["all"] == {"tf": [1, 2], "ships": [4]} and r["undone"] == r["before"] and r["undone2"] == {"tf": [], "ships": [4]} and r["left"] == 3,
          f"K11: ALL IN VIEW names every item of the lit places in view (here A, as B is named and C lies under the slip) and no other, and TAKE BACK THE LAST undoes it whole, pressed again the one before ({r['before']}, {r['all']}, {r['undone']}, {r['undone2']})")
    check(r["pre"] == {"tf": [2], "ships": []} and r["all2"] == {"tf": [1, 2], "ships": [3, 4, 5]} and r["undone3"] == r["pre"],
          f"K11, K13: with two of the three hexes in view (A and C, B being below the window) ALL IN VIEW names the items of those two, the three at C and the one at A, and TAKE BACK THE LAST leaves what was named before it ({r['pre']}, {r['all2']}, {r['undone3']})")
    en = r["ended"]
    check(en["picking"] is False and en["line"] is None and en["slipHidden"] is True and en["slipEmpty"] == 0 and en["paperSlipped"] is False and en["asked"] == 1 and en["drawn"] == 1 and "drawLimits:lim-ships-chart" in en["log"] and "canvas-picking" in en["log"] and r["quiet"] == 0,
          f"K4, K12: endPick undoes the pick, draws the line again with the focus on its CHOOSE ON THE CHART, and asks the staff once where anything was done and not at all where nothing was ({en}, {r['quiet']})")
    check(r["loud"] == ["change", "drawLimits:F", "limSummary", "drawStrip", "limAsk"] and r["quietSet"] == ["change"],
          f"K12: draftSet's quiet fourth argument: a change while units are picked is made and nothing is drawn or asked, and otherwise it draws and asks as it did ({r['loud']}, {r['quietSet']})")
    check(r["rows"] == ["lim-ships-task_force-2"], f"K13: after endPick the line's rows on the paper are F3's of the draft: the one force named on the chart, with its tick ({r['rows']})")
    o = r["one"]
    check(o["btns"] == ["slip-undo", "slip-done"] and o["after"] == [2, False, 1, True] and o["again"][0] == 1 and o["again"][1] is False, f"K10: a line that takes one offers no ALL IN VIEW, and naming a unit unticks any other and ends the pick ({o})")
    check(r["faint"] == ["1,1,1", "0.25,0.25,0.25", "1,1,1", "0.25,0.25,0.25", "0.25,0.25,0.25", "1,1,1"] and r["back"] == ["1,1,1"] * 5,
          f"K8: the side's own pieces that the line does not offer are drawn faint (0.25) and put back by endPick, those it offers as they are, the enemy's untouched ({r['faint']}, {r['back']})")
    check(s["slipBase"] == 100 and s["cover"] == 100 and r["cover"] == [0, False] and s["body"] is True and s["drawer"] == ["drawer:false"] and s["turned"] == [],
          f"K4, K6: startPick keeps the slip's height in slipBase and coverTop gives it while the pick is on and 0 after; startPick puts the class slipping on the body and shuts the drawer, endPick takes the class off ({s['slipBase']}, {s['cover']}, {r['cover']}, {s['drawer']})")
    check(r["turn"] == ["turn:1,0"], f"K6: where no lit place is in view as the pick begins the table is turned to the one nearest the order's place ({r['turn']})")
    check(r["pick"] == [{"q": 1, "r": 0}, {"q": 5, "r": 0}, {"q": 1, "r": 0}, {"q": 3, "r": 0}, None, None, None],
          f"K9: pickHex gives the tile's hex if lit, else the hex if lit, else the lit place one hex off (the first in the list's order where two), else none ({r['pick']})")
    check(r["byTile"][0] == {"tf": [1], "ships": []} and r["byTile"][1] == {"q": 1, "r": 0} and r["byTile2"] == {"tf": [], "ships": []} and r["oneOff"][0] == {"tf": [1], "ships": []} and r["oneOff2"] == {"tf": [], "ships": []} and r["enemyTile"] == ["Nothing offered lies there.", {"tf": [], "ships": []}],
          f"K9: a touch on a lit force's tile names it though the hex nearest the finger is another, a touch one hex off a lone force finds it, and an enemy's tile is no tile of the line's ({r['byTile']}, {r['oneOff']}, {r['enemyTile']})")
    # ---- K2, K3: the button on every line, and the source's old pick gone
    lb = cut_function(text, "  function lineBody(row, key, name, items, has, apply, least, how) {")
    chart_code = "".join(cut_function(text, f"  function {h}(") + "\n" for h in ["lineBody", "itemCheck", "limCheck", "handleId", "lineId", "listBys", "lineRows", "countWords", "limReading", "limFailed", "countSays", "lineSays"]) + r"""
Object.defineProperty(Node.prototype, 'dataset', { get() { return this._ds || (this._ds = {}); } }); Node.prototype.addEventListener = function (t, f) { this['on' + t] = f; };
const listLine = {}; const limEnt = {}; const started = []; function startPick(k) { started.push(k); } function openList() {} function limSet() {} function planSet() {}
const idsIn = n => { const o = []; (function w(x) { if (x.id) o.push(x.id); x.kids.forEach(w); })(n); return o; };
function main() {
  const out = {}, one = n => Array.from({ length: n }, (_, i) => ({ h: 'ship:' + (i + 1), label: 'Ship ' + (i + 1), facts: [] }));
  [['ships', 0], ['ships', 2], ['ships', 40], ['source', 3], ['pl-3_3-ships', 5], ['pl-3_3-wait_for', 0], ['protected', 1]].forEach(([key, n]) => {
    const row = el('div', ''); lineBody(row, key, 'Name', () => one(n), () => false, () => {}, 0, key === 'source' ? { one: true, bys: [] } : {});
    const foot = row.kids[row.kids.length - 1], btn = foot.kids.filter(k => /-chart$/.test(k.id || ''))[0]; btn.onclick();
    out[key + '/' + n] = [foot.className, foot.kids.map(k => k.id || k.className), btn.textContent, btn.attrs['aria-label'], started.slice(-1)[0]];
  });
  return out;
}
"""
    r = run_in_node(chart_code, None)
    for k_, id_, n_ in (("ships/0", "lim-ships", 0), ("ships/2", "lim-ships", 2), ("ships/40", "lim-ships", 40), ("source/3", "lim-source", 3), ("pl-3_3-ships/5", "pl-3_3-ships", 5), ("pl-3_3-wait_for/0", "pl-3_3-wait_for", 0), ("protected/1", "lim-protected", 1)):
        foot = r[k_]
        check(foot[0] == "limfoot" and foot[1][-1] == id_ + "-chart" and foot[1][-2] == id_ + "-list" and foot[2] == "CHOOSE ON THE CHART" and foot[3] == "Choose on the chart: Name" and foot[4] == k_.split("/")[0],
              f"K2: the foot of the line {k_.split('/')[0]} with {n_} offered ends with CHOOSE FROM THE LIST and then CHOOSE ON THE CHART ({id_}-chart), whose click is startPick of the line ({foot})")
    check(all(f in cut_function(text, "  function " + fn) for fn, f in (("kindLine(key, mode, setMode, items, has, toggle) {", "lineBody("), ("needLine(key, name, kind) {", "lineBody("), ("sourceLine(name, kind, face) {", "lineBody("), ("protectedLine() {", "lineBody("), ("planNamed(l, key, itemKey, any, has, apply, reset, one) {", "lineBody("), ("limLine(key, kind) {", "lineBody(wrow, 'wait_for'"))),
          "K2: every line that names a unit is drawn by lineBody: the forces lines, the supply order's ships and source, the source, Protected ships, Wait for, and a written landing's four")
    check("pickSource" not in text and "stopSource" not in text and "picking === 'source'" not in text and 'id="lim-source-pick"' not in text and "'lim-source-pick'" not in text,
          "K3: pickSource, stopSource, picking === 'source' and lim-source-pick are not in the page's text")
    check("Touch the base the supply comes from." not in text and "Touch one of the bases the list offers." not in text and "DONE ON THE CHART" not in cut_function(text, "  function sourceLine(")
          and "lineBody(row, 'source', name, items, has, apply, face && supply ? 3 : 0, { one: true, bys: [] })" in cut_function(text, "  function sourceLine("),
          "K3: the source's two prompts and its DONE ON THE CHART are gone, and it is a line that takes one like the rest")
    # ---- K4, K5: the slip and where it lies
    form_end = text.index("</form>", text.index('<form class="order gives" id="paper"'))
    check(text.count('<div id="slip" hidden></div>') == 1 and text[form_end:form_end + 40].startswith('</form>\n<div id="slip" hidden></div>') and text.index('<div id="slip"') < text.index('<aside class="order card" id="card"') and text.index('<div id="slip"') < text.index("</body>"),
          "K4: the slip is one div, hidden, a child of the body after the paper")
    sp = cut_function(text, "  function startPick(id) {"); ep = cut_function(text, "  function endPick() {"); lv = cut_function(text, "  function leavePick() {")
    check("picking = 'units'; pickLine = id; pickDone = [];" in sp and "canvas.classList.add('picking'); $('paper').classList.add('slipped'); document.body.classList.add('slipping'); setDrawer(false); $('slip').hidden = false;" in sp and "drawMarks()" in sp
          and "picking = false;" in lv and "canvas.classList.remove('picking'); $('paper').classList.remove('slipped'); document.body.classList.remove('slipping'); slipBase = 0; $('slip').hidden = true; $('slip').textContent = '';" in lv and "unfadePieces()" in lv
          and "lineId(key) + '-chart'" in ep and "draftSet(key === 'force' ? 'order' : /^pl-/.test(key) ? 'plan' : 'limit', did ? function () {} : null, id)" in ep and "scrollIntoView" in ep and ".focus(" in ep and "leavePick()" in ep
          and "if (picking) leavePick();" in cut_function(text, "  function dropPaper() {"),
          "K4: startPick and endPick set and undo the pick, the classes, the slip and the marks; endPick draws the line again with the focus on its CHOOSE ON THE CHART and dropPaper ends a pick")
    check("#paper.slipped { display: none; }" in css and css.count("#paper.slipped") == 1, "K4: the style holds #paper.slipped { display: none; }")
    narrow_css = css[css.index("@media (max-width: 1099px) {\n  :root { --sp-w: 0px; }"):]
    check(css.count("body.slipping #sheet { visibility: hidden; }") == 1 and "@media" not in css[css.index("body.slipping #sheet") - 40:css.index("body.slipping #sheet")].split("}")[-1]
          and "  body.slipping .stoppaper, body.slipping .menus { display: none; }" in narrow_css[:narrow_css.index("\n}\n")],
          "K4, K5 (as amended): a paper for reading is put by while units are picked (body.slipping #sheet, outside any @media), and under 1100 px so are the stop paper and the menus")
    check("#slip { position: fixed; z-index: 25; top: 0; left: 0; right: 0; }" in css and css.count("#slip { position: fixed;") == 1, "K5: the style holds #slip { position: fixed; z-index: 25; top: 0; left: 0; right: 0; }")
    media = css[css.index("@media (min-width: 1100px) {\n  #slip"):]
    media = media[:media.index("\n}\n") + 3]
    check("  #slip { top: 12px; left: calc(var(--sp-w) + 16px); right: 200px; }" in media and css.count("@media (min-width: 1100px) {") == 1,
          "K5: in one block @media (min-width: 1100px) { the slip lies between the stop paper and the menus: #slip { top: 12px; left: calc(var(--sp-w) + 16px); right: 200px; }")
    check(".stoppaper { position: fixed; left: 0; top: 0; bottom: 0; width: var(--sp-w); z-index: 12;" in css and ".menus { position: fixed; top: 12px; right: 16px; z-index: 20;" in css and ".view { position: fixed; bottom: 16px; right: 16px; z-index: 6;" in css,
          "K5: the stop paper (12), the menus (20, at the right, 12 px from the top) and the chart's controls (at the bottom right) are where they were, so that the slip (25) lies over the head of the stop paper and the menus under 1100 px and clear of them above it, and the controls are not under it")
    # ---- K6: the view
    ev = cut_function(text, "  function easeView() {")
    view_code = cut_function(text, "  function coverTop() {") + "\n" + cut_function(text, "  function applyView() {") + "\n" + cut_function(text, "  function coverRight() {") + "\n" + ev + r"""
let viewX = null, viewY = 0, picking = false, slipBase = 0; const camera = { setViewOffset(...a) { camera.offset = a; }, updateProjectionMatrix() {} }; const window = { innerWidth: 1000, innerHeight: 800 };
function coverLeft() { return left; } let left = 0;
Object.defineProperty(Node.prototype, 'classList', { get() { const s = this; return { contains: c => !!(s.cls && s.cls.has(c)) }; } });
function main() {
  const out = {}; const slip = $('slip'); slip.hidden = true; slip.offsetHeight = 0; $('card').hidden = true; $('card').offsetWidth = 0; $('paper').hidden = true; $('paper').offsetWidth = 0;
  const settle = () => { for (let i = 0; i < 120; i++) easeView(); return camera.offset.slice(2, 4).map(x => Math.round(x * 100) / 100); };
  out.rest = settle();
  picking = 'units'; slipBase = 120; slip.hidden = false; slip.offsetHeight = 300; out.down = settle(); slip.offsetHeight = 400; out.grown = settle();
  left = 360; out.leftAside = settle(); left = 0;
  picking = false; slip.hidden = true; out.back = settle();
  $('paper').hidden = false; $('paper').offsetWidth = 820; out.paper = settle(); $('paper').cls = new Set(['slipped']); out.slipped = [coverRight(), settle()]; $('paper').hidden = true;
  return out;
}
"""
    r = run_in_node(view_code, None)
    check("viewY" in ev and "-coverTop() / 2" in ev and "picking ? slipBase : 0" in cut_function(text, "  function coverTop() {") and "camera.setViewOffset(w, h, viewX || 0, viewY || 0, w, h)" in cut_function(text, "  function applyView() {") and "classList.contains('slipped')" in cut_function(text, "  function coverRight() {"),
          "K6: applyView gives the camera viewY beside viewX, and easeView eases viewY to half the slip's height, upward (a negative offset moves the picture down)")
    check(r["rest"] == [0, 0] and r["down"] == [0, -60] and r["grown"] == [0, -60] and r["leftAside"] == [-180, -60] and r["back"] == [0, 0] and r["paper"] == [208, 0] and r["slipped"] == [0, [0, 0]],
          f"K6 (as amended): with a pick on the chart is moved down by half the slip's height as it was when the pick began, and does not follow the slip as it grows, and sideways as before (a stop column 360 wide, a paper 820 wide counted as 400), and with it down the view is as it was; a paper that is slipped counts as 0 ({r})")
    # ---- K8: the chart's marks, run in node over a recording context
    marks_src = text[text.index("    if (picking === 'units' && listLine[pickLine]) {"):text.index("    chartTex.needsUpdate = true;", text.index("    if (picking === 'units' && listLine[pickLine]) {"))]
    marks_code = cut_function(text, "  function litPlaces(items, has) {") + "\n" + r"""
const calls = []; const g = { save() {}, restore() {}, beginPath() {}, arc(...a) { calls.push(['arc', a[2]]); }, fill() { calls.push(['fill', g.fillStyle]); }, strokeText(t) { calls.push(['strokeText', t]); }, fillText(t) { calls.push(['fillText', t, g.fillStyle]); } };
const u = 2, picking = 'units', pickLine = 'ships'; let HEXR = 1; const PX = 100; const listLine = { ships: { items: () => ITEMS, has: h => NAMED.indexOf(h) >= 0 } };
function placeOf(pl) { return { q: pl.q, r: pl.r }; } function cpx(v) { return [v.q * 100, v.r * 100]; }
function ring(v, r, colour, alpha, dash, width) { calls.push(['ring', v.q + ',' + v.r, r, colour, alpha, dash, width]); return cpx(v); }
let ITEMS = [], NAMED = [];
function draw() { calls.length = 0; """ + marks_src + r""" return calls.slice(); }
function main() {
  const at = (q, h) => ({ h, hex: { q, r: 0 } }), out = {};
  ITEMS = [at(1, 'a'), at(2, 'b'), at(2, 'c'), at(2, 'd'), at(3, 'e'), at(3, 'f'), at(4, 'g'), at(4, 'h'), at(4, 'i')]; NAMED = ['b', 'e', 'f', 'g', 'h', 'i']; const c = draw(); HEXR = 0.05; out.small = draw().filter(x => x[0] === 'ring').map(x => x[2]); HEXR = 1;
  out.rings = c.filter(x => x[0] === 'ring').map(x => x.slice(1)); out.discs = c.filter(x => x[0] === 'fill').length; out.counts = c.filter(x => x[0] === 'fillText').map(x => x[1]);
  return out;
}
"""
    r = run_in_node(marks_code, None)
    check(r["counts"] == ["1/3", "2/2", "3/3"], f"K8: beside a ring where more than one lies the count, \"1/3\" where one of three is named, and none beside a ring of one ({r['counts']})")
    dm = cut_function(text, "  function drawMarks() {")
    dpm = cut_function(text, "  function drawPickMarks() {")
    check("g.fillStyle = 'rgba(232, 226, 205, 0.6)'; g.fillRect(0, 0, baseCanvas.width, baseCanvas.height); }" in dm and dm.index("rgba(232, 226, 205, 0.6)") < dm.index("followRings") and "ring(v, some" not in dm and "setLineDash" not in dm[dm.index("picking === 'units' && listLine[pickLine]) {\n      var LP"):dm.index("chartTex.needsUpdate")]
          and "0.75 * HEXR * PX" in dm and "c[0] + off, c[1] - off" in dm,
          "K8 (as amended): drawMarks lays the wash rgba(232, 226, 205, 0.6) over the whole chart while units are chosen, paints no ring, and paints the count past the ring, 0.75 of the hex's radius right of the centre and as far above")
    check("new THREE.RingGeometry(k.inner * HEXR, k.outer * HEXR" in dpm and "new THREE.CircleGeometry(k.outer * HEXR" in dpm and "new THREE.RingGeometry(k.outer * HEXR, (k.outer + 0.10) * HEXR" in dpm and "0xf5efdc" in dpm and "0x12335c" in dpm and "m.scale.setScalar(pickMarkScale())" in dpm and "if (planMarks && picking !== 'units') drawPlanMarks(u, ring);" in dm and "transparent: true" in dpm and "depthTest: false" in dpm and "m.rotation.x = -Math.PI / 2" in dpm and "renderOrder = 5" in dpm
          and "pickMarks = new THREE.Group()" in dpm and "scene.add(pickMarks)" in dpm and "dropPickMarks();" in lv and "drawPickMarks()" in cut_function(text, "  function pickSync() {") and "drawPickMarks()" in sp,
          "K8 (as amended): the marks are meshes of one group, pickMarks, level, transparent, with depthTest false and a renderOrder above every piece's, in the side's blue, made again at every change of the pick and taken from the scene when it ends")
    pf = cut_function(text, "  function pieceFaint(grp, faint) {")
    check("mt.opacity = faint ? 0.25 :" in pf and "visible" not in pf and "visible" not in cut_function(text, "  function fadePieces() {") and "if (picking === 'units') fadePieces();" in cut_function(text, "  function layPieces() {") and "th.kind === 'base'" in cut_function(text, "  function fadePieces() {")
          and "grp.userData.side !== 'own'" in cut_function(text, "  function fadePieces() {"),
          "K8: the pieces the line does not offer are faint by their tile's material and not by their group's visible; pieces laid again while a pick is on are made faint again; the enemy's are not touched")
    # ---- K9, K10, K12, K14, K15: how a touch, DONE and Escape are wired
    check("units: pickUnits" in cut_function(text, "  function up(e) {") and "source: pickSource" not in text, "K9: up hands a touch to pickUnits while units are picked")
    esc = cut_function(text, "  function escapeOnce(e) {")
    check(esc.index("if (picking) endPick();") < esc.index("else if (listOver())") and esc.index("if (picking) endPick();") == esc.index("if (e.key !== 'Escape') return;") + len("if (e.key !== 'Escape') return;\n    "),
          "K14 (as amended Dec 1, 2026, stage 5b: J8): Escape answers a place being picked first, for every pick, with endPick, which keeps what was named, before the list, the paper and the rest")
    dss = cut_function(text, "  function draftSet(scope, change, focusId, quiet) {")
    check("if (quiet) {" in dss and dss.index("if (quiet) {") < dss.index("drawLimits(focusId)") and "limAsk()" not in dss[:dss.index("if (scope === 'limit') {")] and "picking === 'units'" in text[text.index("function limSet("):text.index("function limSet(") + 200] and "picking === 'units'" in text[text.index("function planSet("):text.index("function planSet(") + 200],
          "K12: draftSet takes a fourth argument quiet, which limSet and planSet pass as true while units are picked, and then it draws nothing and asks nothing")
    check(text.index("<form class=\"order gives\" id=\"paper\"") < form_end < text.index('<div id="slip"') and "'button'" in cut_function(text, "  function slipBuild() {") and "mk('slip-done', 'DONE'" in cut_function(text, "  function slipBuild() {"),
          "K14: the slip is not in the paper's form, and its buttons are of type button, so that Enter on one presses it and signs nothing")
    check(":has(#scene.picking)" not in css and css.count("#paper.slipped { display: none; }") == 1 and css.index("#paper.slipped { display: none; }") > css.index("@media (max-width: 760px) {\n  #paper {"),
          "K15 (ended Dec 1, 2026, stage 5b: J2, J9): no rule of the style waits for the pick to be off; a slipped paper is not shown at any width (K4), and the rule that hides it comes after the media blocks that size the paper, so that the grid of the wide paper cannot show it")
    # ---- K17: what does not change
    check(all(w in text for w in ("Touch the chart for the middle of the area.", "Touch open water on the chart for her station.", "Touch a marked place on the chart.", "Touch open water.", "Touch one of the marked places."))
          and "route: pickRoute, station: pickStation, area: pickArea, units: pickUnits" in text and "pickMarch" in text and "var LIMITS_OFFERED" in text and "var LINES = " in text and "var FACE_ORDER" in text
          and "else if (!picking && !paper && !playing && downAt" in text,
          "K17: the four picks of a place and their prompts, what a line offers and its order, and a touch on the chart with no paper open are as they were")


def one_way_to_pick():
    """Decision 0252, stage 5b: there is one way to pick on the chart. The four picks of a place that the page had before stage 5a (a
    course's points, a march's place, a boat's station, the middle of Keep within) take the slip that the pick of units has: the
    paper is put by, the slip says what is being picked, and DONE or Escape brings the paper back. By the page's text and by the
    page's own functions run in node. Written by the architect before the build; the words and figures here are his and are
    changed by nobody else. What each pick sends is not changed by a key.

    Every word a player reads, of those picks:
    - Stand, and are said in the slip and no longer in the paper or at the chart's top: "Touch the chart for the first waypoint.",
      "Touch the chart to add another.", "Touch open water on the chart for her station.", "Touch the chart for the middle of the
      area.", "Touch one of the marked places.", "Touch open water."
    - Stand, on the paper, as the buttons that begin a pick: ADD ON THE CHART (a course), CHOOSE ON THE CHART and CHOOSE AGAIN ON THE
      CHART (a station), MOVE ON THE CHART (Keep within).
    - New: CHOOSE ON THE CHART beside a march's places (J6), and "Touch a marked place on the chart." (J6).
    - Go: DONE ON THE CHART, everywhere (the slip's DONE ends every pick), and "Touch a marked place on the chart, or choose it
      from the list." (the list is on the paper, which is put by).

    One slip.
    J1. `picking` keeps its five values, 'route', 'march', 'station', 'area' and 'units', and `up` hands a touch to each pick's own
        function as it did. Each pick of a place begins through one new function, `startPlace(kind)`, and ends through `endPick()`,
        which serves every pick. `startRoute`, `startStation`, the click of MOVE ON THE CHART and the click of a march's CHOOSE ON THE
        CHART each call `startPlace` and set nothing of the slip themselves.
    J2. `startPlace(kind)` does for a place what `startPick` does for units, by the same lines (K4, K5, K6 as amended): `picking =
        kind`, the canvas's class `picking`, the paper's class `slipped`, the body's class `slipping`, the stop paper's drawer shut,
        the slip built and shown, `slipBase` kept for the view. It lays no wash, makes no piece faint and draws no mark of its own:
        the chart draws what it drew for that pick before (a course's line and points, a march's ringed places, a boat's station,
        the circle of Keep within). An order's plan stays on the chart for these four.
    J3. `placeSlip(kind, n)`, a new pure function, gives what the slip says for a place, {line, says}: ('route', 0) is {line:
        'Course', says: 'Touch the chart for the first waypoint.'}; ('route', 2) is {line: 'Course', says: 'Touch the chart to add
        another.'}; ('march', 0) is {line: 'March', says: 'Touch a marked place on the chart.'}; ('station', 0) is {line: 'Station',
        says: 'Touch open water on the chart for her station.'}; ('area', 0) is {line: 'Keep within', says: 'Touch the chart for the
        middle of the area.'}. The slip's `slip-title` is the paper's heading, " · " and `line`; `slip-count` holds `says`;
        `slip-named` is empty; ALL IN VIEW is not drawn; DONE is. TAKE BACK THE LAST is drawn for a course alone (J4).
        (Mended by the architect on reading the build of stage 5b, Dec 1, 2026: `slip-title` is `line`, " \u00b7 " and the paper's heading, in that order: "Course \u00b7
        Task Force 16". K7's note of this day has the reason.)
    J4. A course. ADD ON THE CHART, on the paper, begins the pick. Each touch adds a waypoint as it did (`pickRoute`), and the slip
        is drawn again: `slip-here` lists the waypoints, "1. " and the place's name and so on, each with the button that takes it
        out (the "✕" of the paper's list, with its label "Take waypoint N out"), and `slip-count` says the second sentence
        once there is one. TAKE BACK THE LAST takes out the last waypoint of the course, and is disabled where there is none. The
        ticks "act there" and "stand the night" are on the paper's list, as they were, and not in the slip. DONE and Escape end the
        pick and keep the course. The paper's list of waypoints no longer has the sentence of what to touch nor DONE ON THE CHART.
        (Mended by the architect on reading the build of stage 5b, Dec 1, 2026: ticking "Set a course on the chart" begins the pick, as it did before this stage, and ADD ON
        THE CHART begins it again for more. As first built the tick showed the button and waited, a press more than before for
        a tick whose own words say where the course is set. A boat's paper does not begin its pick by opening: it opens with its
        station not chosen and CHOOSE ON THE CHART, since a paper that is put by as it opens is a paper not seen.)
    J5. A boat's station and the middle of Keep within. CHOOSE ON THE CHART, CHOOSE AGAIN ON THE CHART and MOVE ON THE CHART begin the
        pick. One touch that the pick takes (open water for a station; any hex for the area) chooses and ends the pick
        (`endPick`), as each ended it before. A touch a station does not take says "Touch open water." in `slip-here`, and the
        pick goes on. DONE and Escape end it with nothing chosen.
    J6. A march. Choosing March on a land unit's paper no longer begins a pick: it shows the places the unit may march to, each a
        choice on the paper, as now, and rings them on the chart, as now. Beside them is a button, CHOOSE ON THE CHART
        (`l-march-chart`), which begins the pick. One touch on a ringed place chooses it, as the choice on the paper does, and
        ends the pick; a touch elsewhere says "Touch one of the marked places." in `slip-here`, and the pick goes on. Where no
        ringed place is in view when the pick begins, the table turns to the nearest, as K6's note has it for units. DONE and
        Escape end it and leave the march and its place as the paper has them: Escape no longer puts the march itself away
        (`endMarch` is called when the paper is put away or March is unchosen, and not by Escape in a pick).
    J7. `endPick()` serves the five: it takes the classes off, hides and empties the slip, shows the paper, draws what the pick's
        paper draws (for units as K4 has it; for a course `showRoute`; for a station and a march `paperShow`; for the area
        `drawLimits`), brings the control that began the pick into view and gives it the focus, and for units asks the staff as
        K12 has it. For the area it asks the staff once where the middle was moved, as moving it did. `stopRoute` and
        `stopStation` are one call of it. Nothing of the page writes `say('picking'`: the page's text holds neither that nor "DONE
        ON THE CHART".
    J8. Escape: the one listener's first answer is `if (picking) endPick();`, for every pick, in place of the three it had; the
        rest of its order is as it was.

    The paper under a pick.
    J9. While any pick is on the paper is `slipped` and is not on the screen, at every width, so the small card that the paper was
        made during a pick is gone: the style's rules for the paper's sizes begin `#paper` and none holds `:has(#scene.picking)`
        (T3 and T6 as amended). At 400 px nothing is cut off beside the chart, since nothing is beside it.
    J10. Under 1100 px the stop paper and the menus are put by for these picks as for units, and a paper for reading under the
        order paper at every width (`slipping`, K4's and K5's notes). Under 760 px the chart has the window but for the slip.

    The view.
    J11. The chart's view reaches its place sooner after a card or a paper opens or closes: in `easeView` each step moves the view
        0.35 of what is left, where it was 0.12, sideways and up and down alike, so that it is still within a third of a second
        and a touch made after that lands where it is aimed. Nothing else of the ease changes.

        (Mended by the architect on reading the build of stage 5b, Dec 1, 2026: the step is 0.35 of what is left at each frame the page draws, which is a fifth of a second at
        sixty frames a second and longer on a slow machine; "a third of a second" is of a machine that keeps its frames.)

    What does not change.
    J12. What a course, a march, a station and an area send, key for key; `pickRoute`, `pickMarch`, `pickStation` and `pickArea` but
        for where each says its words and how each ends; what the chart draws for each; the choices of a march's place on the
        paper; the pick of units, whole; a touch on the chart when no paper is open.

    At size.
    J13. Nothing of this stage is at size: a place is one touch. The trial is used only to see that a pick of a place begins and
        ends on a chart that is full."""
    print("-- one way to pick: a course, a march, a station and Keep within take the slip; the paper is put by; Escape ends any pick", flush=True)
    import re
    text = page_text()
    css = re.search(r"<style>(.*?)</style>", text, re.S).group(1)
    one = lambda name: cut_function(text, f"  function {name}(")
    # ---- J1: the picks, and what begins and ends each
    check("route: pickRoute, station: pickStation, area: pickArea, units: pickUnits }[picking] || pickMarch)(p, e)" in cut_function(text, "  function up(e) {"),
          "J1: up hands a touch to each pick's own function, as it did, and picking keeps its five values")
    check("function startRoute() { startPlace('route'); }" in text and "function startStation() { startPlace('station'); }" in text
          and "mv.addEventListener('click', function () { startPlace('area'); });" in text and "mc.addEventListener('click', function () { startPlace('march'); });" in text,
          "J1: startRoute, startStation, the click of MOVE ON THE CHART and the click of a march's CHOOSE ON THE CHART each call startPlace and set nothing of the slip themselves")
    check("function stopRoute" not in text and "function stopStation" not in text and "stopRoute(" not in text and "stopStation(" not in text and "say('picking'" not in text and "DONE ON THE CHART" not in text and 'say("picking"' not in text,
          "J7: stopRoute and stopStation are gone, and the page's text holds neither say('picking' nor DONE ON THE CHART")
    # ---- J2, J3, J4, J5, J6, J7, J8, J11: the page's own functions, run in node with stand-ins for the page
    heads = ["cleanName", "num", "hexDist", "placeSlip", "slipBuild", "slipSync", "placeSync", "slipSays", "startPlace", "endPick", "leavePick", "pickUndo", "routeOut", "wpName", "pickRoute", "pickStation", "pickArea", "pickMarch",
             "startRoute", "startStation", "turnToNearest", "endMarch", "nearestHex", "inView", "escapeOnce"]
    code = "".join(cut_function(text, f"  function {h}(") + "\n" for h in heads) + "var PLACE_CONTROL = " + re.search(r"var PLACE_CONTROL = (\{.*?\});", text).group(1) + ";\n" + r"""
Node.prototype.addEventListener = function (t, f) { this['on' + t] = f; };
Node.prototype.focus = function () { const s = this; log.push('focus:' + Object.keys(made).find(k => made[k] === s)); }; Node.prototype.scrollIntoView = function () {};
Object.defineProperty(Node.prototype, 'id', { set(v) { this._id = v; made[v] = this; }, get() { return this._id; } });
Object.defineProperty(Node.prototype, 'classList', { get() { const s = this; return { add: c => { s.cls = (s.cls || new Set()).add(c); }, remove: c => { if (s.cls) s.cls.delete(c); }, contains: c => !!(s.cls && s.cls.has(c)) }; } });
const window = { innerWidth: 1000, innerHeight: 800 }; document.activeElement = null; document.body = new Node('body');
const log = [], canvas = { classList: { add(c) { log.push('canvas+' + c); }, remove(c) { log.push('canvas-' + c); } } };
let picking = false, pickLine = null, pickDone = [], pickAt = null, pickDid = false, slipBase = 0, force = null, paper = { kind: 'force', dirty: false }, marchDraft = null, stationDraft = null, stationPicked = null, lim = null, g = true, listLine = {};
function setDrawer(o) { log.push('drawer:' + o); } function turnTo(pl) { log.push('turn:' + pl.q + ',' + pl.r); } function drawMarks() { log.push('drawMarks'); } function showRoute() { log.push('showRoute'); } function paperShow() { log.push('paperShow'); }
function drawLimits(f) { log.push('drawLimits:' + f); } function limSet(k, c, f) { log.push('limSet:' + f); c(); } function unfadePieces() {} function dropPickMarks() {} function showPrompt() {} function draftSet() { log.push('draftSet'); } function lineId(k) { return 'lim-' + k; } function limAsk() { log.push('limAsk'); }
let screens = {}; function screenOf(q, r) { return screens[q + ',' + r] || null; } function pickBox() { return { left: 0, top: 60, right: 1000, bottom: 800 }; } function draftPlace() { return { q: 0, r: 0 }; }
const hexes = [[0, 0, 'a', 0, 0, 0], [1, 0, 'b', 1, 0, 0], [2, 0, 'c', 2, 0, 0], [5, 0, 'land', 5, 0, 1]]; function world(lat, lon) { return { distanceTo: p => Math.hypot(lat - p.x, lon - p.y) }; }
function listOver() { return false; } function tearUpAsking() {} function closeList() {} function shutMenus() {} const MENUS = []; function forget() {} function shutDrawer() {} function paperDraft() { return { orders: [], words: [] }; }
const slipState = () => ({ picking, line: pickLine, canvas: log.filter(x => /canvas/.test(x)).slice(-1)[0], slipped: $('paper').classList.contains('slipped'), body: document.body.classList.contains('slipping'), hidden: $('slip').hidden, empty: $('slip').kids.length === 0 });
const ids = n => n.kids.map(k => k.id);
function main() {
  const out = {}; $('p-title').textContent = 'Task Force 16'; M.hexNames['1,0'] = 'Saltmere'; M.hexNames['2,0'] = 'Thornwick'; $('slip').hidden = true; $('slip').offsetHeight = 90;
  out.says = [placeSlip('route', 0), placeSlip('route', 2), placeSlip('march', 0), placeSlip('station', 0), placeSlip('area', 0)];
  // J2, J3, J4: a course
  force = { f: {}, route: [] }; log.length = 0; startPlace('route');
  out.route0 = { ...slipState(), base: slipBase, drawer: log.filter(x => /drawer/.test(x)), marks: log.filter(x => x === 'drawMarks').length, other: log.filter(x => /fade|wash|mark:/.test(x)).length, title: $('slip-title').textContent, count: $('slip-count').textContent, named: $('slip-named').textContent,
    btns: ids($('slip-btns')), words: $('slip-btns').kids.map(k => k.textContent), types: $('slip-btns').kids.map(k => k.type), undoOff: $('slip-undo').disabled, here: $('slip-here').kids.length, focus: log.filter(x => /focus/.test(x)) };
  pickRoute({ x: 1, y: 0 }); pickRoute({ x: 1, y: 0 }); pickRoute({ x: 2, y: 0 });
  out.route2 = { route: force.route.map(w => w.q + ',' + w.r), count: $('slip-count').textContent, here: $('slip-here').kids.map(r => r.textContent), outs: $('slip-here').kids.map(r => r.kids[1].textContent + '|' + r.kids[1].attrs['aria-label']), undoOff: $('slip-undo').disabled, dirty: paper.dirty, picking };
  $('slip-here').kids[0].kids[1].onclick(); out.takenOut = { route: force.route.map(w => w.q + ',' + w.r), here: $('slip-here').kids.map(r => r.textContent), count: $('slip-count').textContent };
  $('slip-undo').onclick(); out.undone = { route: force.route.length, here: $('slip-here').kids.length, count: $('slip-count').textContent, undoOff: $('slip-undo').disabled };
  pickRoute({ x: 2, y: 0 }); log.length = 0; endPick();
  out.routeEnd = { ...slipState(), log: log.filter(x => !/canvas/.test(x)), kept: force.route.length };
  // J2, J3, J5: a station
  stationDraft = { from: null, place: null }; stationPicked = function (hh) { stationDraft.place = { q: hh[0], r: hh[1] }; paper.dirty = true; endPick(); log.push('picked:' + hh[0] + ',' + hh[1]); };
  log.length = 0; startPlace('station');
  out.station0 = { ...slipState(), title: $('slip-title').textContent, count: $('slip-count').textContent, named: $('slip-named').textContent, btns: ids($('slip-btns')), words: $('slip-btns').kids.map(k => k.textContent) };
  pickStation({ x: 5, y: 0 }); out.stationLand = { picking, here: $('slip-here').textContent, place: stationDraft.place };
  log.length = 0; pickStation({ x: 1.2, y: 0 }); out.stationWater = { ...slipState(), place: stationDraft.place, log: log.filter(x => !/canvas/.test(x)) };
  log.length = 0; startPlace('station'); log.length = 0; endPick(); out.stationDone = { ...slipState(), place: stationDraft.place, log: log.filter(x => !/canvas/.test(x)) };
  // J2, J3, J5: the middle of Keep within; the staff is asked once, by limSet, where the middle was moved
  lim = { area: { q: 0, r: 0, dist: 3 } }; log.length = 0; startPlace('area');
  out.area0 = { ...slipState(), title: $('slip-title').textContent, count: $('slip-count').textContent, btns: ids($('slip-btns')) };
  log.length = 0; pickArea({ x: 2.1, y: 0 }); out.area1 = { ...slipState(), area: lim.area, log: log.filter(x => !/canvas|drawMarks/.test(x)) };
  startPlace('area'); log.length = 0; endPick(); out.area2 = { ...slipState(), area: lim.area, log: log.filter(x => !/canvas|drawMarks/.test(x)) };
  // J2, J6: a march
  marchDraft = { hexes: [{ q: 2, r: 0 }, { q: 1, r: 0 }], from: { q: 0, r: 0 }, chosen: '', choose: k => log.push('choose:' + k) };
  log.length = 0; startPlace('march');
  out.march0 = { ...slipState(), title: $('slip-title').textContent, count: $('slip-count').textContent, btns: ids($('slip-btns')), turn: log.filter(x => /turn:/.test(x)) };
  pickMarch({ x: 0, y: 0 }); out.marchOff = { picking, here: $('slip-here').textContent };
  log.length = 0; pickMarch({ x: 2, y: 0 }); out.marchOn = { ...slipState(), log: log.filter(x => !/canvas|drawMarks/.test(x)) };
  screens = { '1,0': [300, 300] }; log.length = 0; startPlace('march'); out.marchInView = { turn: log.filter(x => /turn:/.test(x)), picking }; endMarch(); out.marchEnded = { ...slipState(), draft: marchDraft };
  // J7, J8: Escape ends any pick
  const esc = {};
  for (const kind of ['route', 'station', 'area', 'march', 'units']) {
    force = { f: {}, route: [] }; lim = { area: { q: 0, r: 0, dist: 3 } }; marchDraft = { hexes: [{ q: 1, r: 0 }], from: { q: 0, r: 0 }, choose() {} }; screens = { '1,0': [300, 300] };
    if (kind === 'units') { picking = 'units'; pickLine = 'ships'; listLine = { ships: { name: 'Ships and forces' } }; } else startPlace(kind);
    let prevented = 0; log.length = 0; escapeOnce({ key: 'Escape', preventDefault() { prevented += 1; } });
    esc[kind] = [picking, prevented, marchDraft ? 'march kept' : 'march gone'];
  }
  out.esc = esc;
  return out;
}
"""
    r = run_in_node(code, None)
    # J2, J3: the slip of each place, through startPlace and placeSlip
    check(r["says"] == [{"line": "Course", "says": "Touch the chart for the first waypoint."}, {"line": "Course", "says": "Touch the chart to add another."}, {"line": "March", "says": "Touch a marked place on the chart."},
                        {"line": "Station", "says": "Touch open water on the chart for her station."}, {"line": "Keep within", "says": "Touch the chart for the middle of the area."}],
          f"J3: placeSlip gives the line and the sentence of each pick: a course's first waypoint and the next, a march, a station, the middle of Keep within ({r['says']})")
    r0 = r["route0"]
    check(r0["picking"] == "route" and "canvas+picking" in r0["canvas"] and r0["slipped"] and r0["body"] and r0["hidden"] is False and r0["base"] == 90 and r0["drawer"] == ["drawer:false"] and r0["other"] == 0 and r0["marks"] == 1,
          f"J2: startPlace sets picking, the canvas's class, the paper's class slipped, the body's class slipping, shuts the drawer, shows the slip and keeps slipBase, and draws the chart once, with no wash, no faint piece and no mark of its own ({r0})")
    check(r0["title"] == "Course · Task Force 16" and r0["count"] == "Touch the chart for the first waypoint." and r0["named"] == "" and r0["btns"] == ["slip-undo", "slip-done"] and r0["words"] == ["TAKE BACK THE LAST", "DONE"] and r0["undoOff"] is True and r0["here"] == 0 and set(r0["types"]) == {"button"},
          f"J3, J4: a course's slip has the paper's heading and \" · Course\", the sentence, no names, TAKE BACK THE LAST (off where there is no waypoint) and DONE, and no ALL IN VIEW ({r0})")
    check("focus:slip-done" in r0["focus"], "J2: the focus goes to DONE as for units")
    r2 = r["route2"]
    check(r2["route"] == ["1,0", "2,0"] and r2["count"] == "Touch the chart to add another." and r2["here"] == ["1. Saltmere✕", "2. Thornwick✕"] and r2["outs"] == ["✕|Take waypoint 1 out", "✕|Take waypoint 2 out"] and r2["undoOff"] is False and r2["dirty"] is True and r2["picking"] == "route",
          f"J4: each touch adds a waypoint as it did (not twice at the last one), and the slip says the second sentence and lists them, \"1. \" and the place's name, each with the button that takes it out, \"Take waypoint N out\" ({r2})")
    check(r["takenOut"] == {"route": ["2,0"], "here": ["1. Thornwick✕"], "count": "Touch the chart to add another."} and r["undone"] == {"route": 0, "here": 0, "count": "Touch the chart for the first waypoint.", "undoOff": True},
          f"J4: the button of one waypoint takes it out and the slip is drawn again; TAKE BACK THE LAST takes out the last, says the first sentence again, and is disabled where there is none ({r['takenOut']}, {r['undone']})")
    check(r["routeEnd"]["picking"] is False and r["routeEnd"]["slipped"] is False and r["routeEnd"]["body"] is False and r["routeEnd"]["hidden"] is True and r["routeEnd"]["empty"] is True and r["routeEnd"]["kept"] == 1
          and r["routeEnd"]["log"][:1] == ["showRoute"] and "focus:f-route-add" in r["routeEnd"]["log"] and "canvas-picking" in r["routeEnd"]["canvas"],
          f"J7, J4: endPick for a course takes the classes off, hides and empties the slip, keeps the course, draws the paper's list with showRoute and gives the focus to ADD ON THE CHART ({r['routeEnd']})")
    show = one("showRoute"); ps = one("placeSync")
    check("wphint" not in text and "DONE ON THE CHART" not in show and "Touch the chart" not in show and "act there" in show and "stand the night" in show and "'ADD ON THE CHART'" in show and "ch.id = 'f-route-add'" in show and "routeOut(n)" in show
          and "act there" not in ps and "stand the night" not in ps and "checkbox" not in ps,
          "J4: the paper's list of waypoints has the ticks \"act there\" and \"stand the night\" and ADD ON THE CHART, and no sentence of what to touch and no DONE ON THE CHART; the slip has no ticks")
    check("if ($('f-crs').checked) { var ch = el('button', 'wpchange', 'ADD ON THE CHART');" in show and "e.target.id === 'f-crs') { if (!$('f-crs').checked) force.route = []; showRoute(); if ($('f-crs').checked) startRoute(); }" in text,
          "J4: ticking Course shows the list and ADD ON THE CHART and begins no pick")
    # J3, J5: a station
    s0 = r["station0"]
    check(s0["picking"] == "station" and s0["slipped"] and s0["hidden"] is False and s0["title"] == "Station · Task Force 16" and s0["count"] == "Touch open water on the chart for her station." and s0["named"] == "" and s0["btns"] == ["slip-done"] and s0["words"] == ["DONE"],
          f"J3: a station's slip says the paper's heading, \" · Station\" and the sentence, and has DONE alone ({s0})")
    check(r["stationLand"] == {"picking": "station", "here": "Touch open water.", "place": None}, f"J5: a touch a station does not take says \"Touch open water.\" in slip-here and the pick goes on ({r['stationLand']})")
    w = r["stationWater"]
    check(w["picking"] is False and w["hidden"] is True and w["slipped"] is False and w["place"] == {"q": 1, "r": 0} and "paperShow" in w["log"] and "focus:b-station-chart" in w["log"] and w["log"][-1] == "picked:1,0",
          f"J5, J7: one touch on open water chooses the place and ends the pick with endPick, which draws the paper again and gives the focus to the station's button ({w})")
    d = r["stationDone"]
    check(d["picking"] is False and d["hidden"] is True and d["place"] == {"q": 1, "r": 0} and "paperShow" in d["log"] and "focus:b-station-chart" in d["log"],
          f"J5: DONE or Escape ends the pick with what was chosen before ({d})")
    # J3, J5: the middle of Keep within
    a0, a1, a2 = r["area0"], r["area1"], r["area2"]
    check(a0["picking"] == "area" and a0["title"] == "Keep within · Task Force 16" and a0["count"] == "Touch the chart for the middle of the area." and a0["btns"] == ["slip-done"],
          f"J3: the slip of the middle of Keep within says the heading, \" · Keep within\", the sentence, and has DONE alone ({a0})")
    check(a1["picking"] is False and a1["hidden"] is True and a1["area"] == {"q": 2, "r": 0, "dist": 3} and a1["log"] == ["drawLimits:lim-area-move", "focus:lim-area-move", "limSet:lim-area-move"],
          f"J5, J7: one touch moves the middle and ends the pick: the paper's limits are drawn, the focus goes to MOVE ON THE CHART, and the change goes through limSet, which asks the staff once ({a1})")
    check(a2["picking"] is False and a2["area"] == {"q": 2, "r": 0, "dist": 3} and a2["log"] == ["drawLimits:lim-area-move", "focus:lim-area-move"],
          f"J5, J7: DONE or Escape ends it with nothing moved, and asks nothing ({a2})")
    ep = one("endPick")
    check("limSet(" not in ep[:ep.index("var key")] and "draftSet(" not in ep[:ep.index("var key")] and "limAsk(" not in ep[:ep.index("var key")] and "lim.area = " not in ep,
          "J7: endPick for a place asks the staff nothing: where the middle was moved the one call is pickArea's own limSet")
    # J6: a march
    m0 = r["march0"]
    check(m0["picking"] == "march" and m0["slipped"] and m0["title"] == "March · Task Force 16" and m0["count"] == "Touch a marked place on the chart." and m0["btns"] == ["slip-done"] and m0["turn"] == ["turn:1,0"],
          f"J3, J6: a march's slip says the heading, \" · March\" and the sentence; where no ringed place is in view the table turns to the nearest ({m0})")
    check(r["marchInView"] == {"turn": [], "picking": "march"}, f"J6: where a ringed place is in view the table does not turn ({r['marchInView']})")
    check(r["marchOff"] == {"picking": "march", "here": "Touch one of the marked places."}, f"J6: a touch elsewhere says \"Touch one of the marked places.\" in slip-here, and the pick goes on ({r['marchOff']})")
    mo = r["marchOn"]
    check(mo["picking"] is False and mo["hidden"] is True and mo["log"][:1] == ["choose:2,0"] and "paperShow" in mo["log"] and "focus:l-march-chart" in mo["log"],
          f"J6, J7: one touch on a ringed place chooses it as the choice on the paper does and ends the pick, and the focus goes to the march's button ({mo})")
    check(r["marchEnded"]["picking"] is False and r["marchEnded"]["hidden"] is True and r["marchEnded"]["draft"] is None,
          f"J6: endMarch, called where the paper is put away or March is unchosen, ends a march's pick and puts the march away ({r['marchEnded']})")
    lc = cut_function(text, "  function landControls(form, u, held) {"); up = lc[lc.index("    function update() {"):]
    check("picking" not in up and "canvas.classList" not in up and "say(" not in up and "id = 'l-march-chart'" in lc and "'CHOOSE ON THE CHART'" in lc and "destRow.appendChild(mc); form.appendChild(destRow);" in lc.replace("\n        ", " ")
          and "marchDraft = { hexes: destList, from: u.place, chosen: pick('ldest'), choose:" in up and "else { endMarch(); }" in up,
          "J6: choosing March no longer begins a pick: update sets the march's choices and no pick, and the button l-march-chart, CHOOSE ON THE CHART, lies with the places, which are ringed as before")
    check("if (marchDraft && (!$('card').hidden || paper)) marchDraft.hexes.forEach(" in text and "c.name = 'ldest'" in lc and "marchDraft.choose(hh[0] + ',' + hh[1]); endPick();" in text,
          "J6, J12: a march's places are ringed on the chart whenever the paper or the card is open, with no pick on, and are chosen on the paper by the radio ldest as before")
    # J8: Escape
    check(r["esc"] == {k: [False, 1, "march kept"] for k in ("route", "station", "area", "march", "units")},
          f"J8: Escape ends any pick, once, and a march's pick leaves the march and its place as the paper has them ({r['esc']})")
    esc = one("escapeOnce")
    check(esc.index("if (picking) endPick();") < esc.index("else if (listOver())") and "endMarch" not in esc and "stopRoute" not in esc and "showPrompt" not in esc.split("else if (listOver())")[0],
          "J8: the listener's first answer is if (picking) endPick(); and Escape no longer puts the march itself away")
    # J9, J10: the paper under a pick
    sizing = [x for x in re.findall(r"^\s+(#paper[^{]*\{[^}]*\})", css, re.M)]
    check(":has(#scene.picking)" not in css and not re.search(r"body:not\(:has", css) and any(x.startswith("#paper:not(.single) {") for x in sizing) and any(x.startswith("#paper {") for x in sizing) and "#paper.slipped { display: none; }" in css,
          "J9: the style's rules for the paper's sizes begin #paper and none holds :has(#scene.picking); a slipped paper is not on the screen at any width")
    check("document.body.classList.add('slipping'); setDrawer(false);" in one("startPlace") and "body.slipping .stoppaper, body.slipping .menus { display: none; }" in css and "body.slipping #sheet { visibility: hidden; }" in css and r0["body"] is True and r0["drawer"] == ["drawer:false"],
          "J10: under 1100 px the stop paper and the menus are put by for these picks as for units, and a paper for reading under the order paper at every width: startPlace sets slipping and shuts the drawer")
    check("function coverTop() { return picking ? slipBase : 0; }" in text, "J10: under 760 px the chart has the window but for the slip: the view is put down by the slip's height for every pick")
    # J11: the ease
    ease = one("easeView") + "\n" + one("applyView") + "\n" + one("coverTop") + "\n" + one("coverRight")
    ev = r"""
let viewX = null, viewY = 0, picking = false, slipBase = 0; const camera = { setViewOffset() {}, updateProjectionMatrix() {} }; const window = { innerWidth: 1000, innerHeight: 800 }; let left = 0; function coverLeft() { return left; }
Object.defineProperty(Node.prototype, 'classList', { get() { const s = this; return { contains: c => !!(s.cls && s.cls.has(c)) }; } });
function main() {
  $('card').hidden = true; $('card').offsetWidth = 0; $('paper').hidden = true; $('paper').offsetWidth = 0; easeView(); const out = { first: [viewX, viewY] };
  picking = 'route'; slipBase = 120; left = 360; easeView(); out.one = [Math.round(viewX * 100) / 100, Math.round(viewY * 100) / 100];
  for (let i = 1; i < 20; i++) easeView(); out.twenty = [viewX, viewY];
  picking = false; easeView(); out.back = [Math.round(viewX * 100) / 100, Math.round(viewY * 100) / 100]; return out;
}
"""
    e = run_in_node(ease + ev, None)
    check("* 0.35" in one("easeView") and "* 0.12" not in one("easeView") and one("easeView").count("* 0.35") == 2 and e["first"] == [0, 0] and e["one"] == [-63.0, -21.0] and e["twenty"] == [-180, -60] and e["back"][1] == -39.0,
          f"J11: in easeView each step moves the view 0.35 of what is left, sideways and up and down alike, so that it has arrived within 20 steps, a third of a second ({e})")
    # J12: what each sends, key for key, and what is not changed
    check("{ kind: 'set_route', waypoints: force.route.map(function (w) { return [w.q, w.r]; }) }" in text and "ro.act_at = " in text and "ro.stand_at = " in text and "orders: [{ unit: h, order: { kind: 'station', hex: [stationDraft.place.q, stationDraft.place.r] } }]" in text
          and "orders.push({ unit: h, order: { kind: 'march', hex: [+hx[0], +hx[1]] } })" in text and "lim.area = { q: hh[0], r: hh[1], dist: lim.area.dist }" in text,
          "J12: a course, a march, a station and an area send what they sent, key for key")
    check("else if (!picking && !paper && !playing && downAt" in text and "var LIMITS_OFFERED" in text and "function pickUnits(p, at) {" in text,
          "J12: a touch on the chart when no paper is open, and the pick of units, are as they were")
    # J13: nothing at size
    check("litPlaces(" not in one("startPlace") and "litPlaces(" not in one("placeSync") and "items(" not in one("startPlace"),
          "J13: a place is one touch: no list of places is made to begin or draw it")


def every_order_has_a_paper():
    """Decision 0252, stage 6: every order to the staff is given on the paper (rule 5). An order against an enemy force, which was
    signed from the contact's card, opens the paper as every order does and is read by the staff before it is signed; and a
    carrier's order and a station order are offered once each on a card, with the force a blank of the paper. By the page's text
    and by the page's own functions run in node. Written by the architect before the build; the words and figures here are his
    and are changed by nobody else. What reaches the engine for each of these orders is what reached it.

    Found before the statements were written, through a bridge on the Eastern Solomons: `preview` takes `set_intent` of
    `destroy_force`, with `search_only` or without, as it takes any order, and where the contact is not held answers `status`
    "refused" with the reason "contact N is not held: the commander's picture holds no contact of that number". No crate changes.
    A preview of a contact that is held was not made (the game tried held none); V7 is the stop for it.

    Every word a player reads that this stage adds: "Round the force" (V4); "The force", "No force named yet." and "a force" in
    what is not yet given (V9, V10); "Operate carriers from here" and "Station a surface force here" on a card (V9); and the
    headings of V3 and V9. Words that go: a card's button for each force, "Operate Task Force 17 from here" and "Station Task Force
    44 here"; and the two sentences said when an order against a force was signed from its card, "Signed: destroy the enemy
    force. The staff takes it up at 1800." and "Signed: shadow the enemy force. The staff takes it up at 1800." (an order signed
    on the paper is said as every order is).

    An order against a contact.
    V1. The card of a contact the seat holds, where no order holds that contact, has the two buttons it had, DESTROY THIS FORCE and
        SHADOW IT, in that order, and no choice of the distance beside them. Each opens the order paper: `openPaper('staff',
        {target, first})` with the target {kind: 'contact', contact: the contact as the seat holds it, name: 'the enemy force', q,
        r: its place}, `first` 0 for destroy and 1 for shadow. `followOffer` calls no `act(`, and the page's text holds neither
        of the two sentences that go. Where an order holds the contact the card says it and links it, as it did.
    V2. `ends(target)` for a target of the kind 'contact' is exactly two entries: ['DESTROY THIS FORCE', {intent_kind:
        'destroy_force', contact: N, distance: 2, search_only: false}] and ['SHADOW IT', the same with search_only true], N the
        contact's number. For every other target it gives no entry of that kind.
    V3. The heading is A9's as amended: "Destroy the enemy force reported at " or "Shadow the enemy force reported at " and the
        place. It has no distance: the distance is a blank. The head line is "ORDER TO THE STAFF · DRAFT".
    V4. THE ORDER holds one row, `<div class="frow" id="o-follow" hidden>`: the label "Round the force" and two choices of which one
        is chosen, `o-follow-2` and `o-follow-4`, whose words are `round(2)` and `round(4)` ("within 80 miles", "within 160 miles"
        on a chart of 40 miles to the hex), 2 chosen when the paper opens. It is shown for an order against a contact and for no
        other. The choice is the order's `distance`; a change of it asks the staff again.
    V5. FORCES and LIMITS are the limits model's for 'destroy_force', which is not changed: ships and forces and air groups, each
        unanswered and answered as decision 0245 has it, from the paper, the list or the chart; then the risk, and the row of
        rank.
    V6. The strip, for a contact: `stripWords({kind: 'contact', ships: 3, taken: 'heavy_cruiser', age_pulses: 2})` is ["3 ships",
        "heaviest seen heavy cruiser", "Report 2 pulses old"]; ({kind: 'contact', ships: 1, taken: 'destroyer', age_pulses: 0}) is
        ["1 ship", "taken for destroyer", "Reported this pulse"]; with no `taken` the second piece is left out. They are the
        words of the contact's card (Reported, Taken for or Heaviest seen, Age), from the contact as the seat's `list_contacts`
        gives it, and nothing else of the enemy is said: no miles, no name, no class.
    V7. The staff reads it before it is signed, as every order: `askPreview` sends `command: 'set_intent'` with the end's keys and
        the distance chosen, and the limits the paper sets; SIGN AND SEND is one `approve` of that reading (`signStaff`), and DRY RUN
        is offered where the game has a trial. With every forces line left to the staff and the risk balanced, what is queued is
        one `set_intent` whose `intent_kind`, `contact`, `distance` and `search_only` are what the card's button sent, and no
        limit. On signing, `GIVEN_ON[N]` is set as the card set it ({place, distance, search_only}), so that an order refused at
        dusk is said as it was.
    V8. A contact lost. Where the staff's reading is refused because the contact is no longer held, the page says "The staff
        refuses it: We no longer hold the report of the force.": `refusalWords` of "contact 7 is not held: the commander's picture
        holds no contact of that number" is "We no longer hold the report of the force.", with no number in it. SIGN AND SEND
        waits, as for any refusal, and the paper stays to be torn up. An order signed and refused at dusk is said as it was
        (`refusalsAtDusk`).

    A carrier's order and a station order.
    V9. `ends(target)` for waters gives, after the patrol's entry: ['Operate carriers from here', {intent_kind: 'operate_carriers',
        hex: [q, r]}] once, where the side has a task force whose mission is 'carrier'; and ['Station a surface force here',
        {intent_kind: 'stand_at', hex: [q, r]}] once, where it has one whose mission is 'surface_combat'. Neither has a
        `task_force`. The headings are A9's as amended. THE ORDER holds the blank of the force, a line in the one form (F3, K2):
        its name is "The force"; its items are the side's task forces of that mission, by hex distance from the waters and then
        by name, each with the facts a force has; it takes one; it shows the three likeliest, since the order cannot do without
        it; it is answered from its rows, from the list and from the chart; and it is registered for the list as 'force'. The
        force named is the draft's own, `draft.force`, a number or null, and is no limit. So the paper has a left column and
        `showParts` no longer makes a station order `single`.
    V10. What the order needs: `missing(kind, lim, floor, force)` gives 'force' first for those two kinds while `draft.force` is
        null; beside the empty blank the paper says "No force named yet." (`need-force`); `needsWords` says it as "a force"
        ("Not yet given: a force."); and the staff is not asked and SIGN AND SEND waits until it is named. Named, `askPreview` sends
        `task_force: draft.force` with the end's keys, as the card's button sent it: an order to operate Task Force 17 from a hex
        sends {intent_kind: 'operate_carriers', task_force: 17, hex: [q, r]} and its limits, key for key as before.
    V11. A change of the force is a change of the draft through `draftSet`, with the scope 'order': it draws THE ORDER and what is
        not yet given, and asks the staff. The line's `set` is that call (G1, G7).
    V12. An order of either kind that is in force at those waters is said on the card as it was, a line for each with its link,
        and the kind is still offered, for another force.

    What does not change.
    V13. `LIMITS_OFFERED`; `sayIntent` and `destroyOrderWords`, which say an order once signed; what the staff does with any of
        these orders; the orders the other kinds of card offer; a contact's card but for V1; SIGNED, YOUR ORDERS and the plan's
        paper; no tool is asked anything new, and no crate changes."""
    print("-- every order has a paper: an order against a contact, a carrier's order and a station order", flush=True)
    check(False, "every_order_has_a_paper: the statements are written by the architect; the body is the developer's and is not written yet")


def the_readings_mends():
    """Four mends to the order paper's reading, found when stages A and B of decision 0240 were tried by hand and asked for by the
    designer on Nov 28, 2026 ("Fix the flaws then start stage C"). By the page's text and its own functions run in node. Written by
    the architect before the build; the expected words here are his and are changed by nobody else.

    A force the order itself would form is not said by its handle.
    M1. `readingUnit(h)`, a new pure function, run in node with `M.names` standing in as {'base:1': 'Saltmere', 'task_force:17':
        'Task Force 17', 'ship:1': 'Merrowdale'}: readingUnit('base:1') is 'base:1' and readingUnit('task_force:17') is
        'task_force:17' (each is left for the page's links to name, as now); readingUnit('task_force:1'), a force the side does not
        have, is 'The new force'; readingUnit('ship:9') is 'ship:9' and readingUnit('air_group:4') is 'air_group:4' (only a force
        can be new). `unitsView` builds each line from `readingUnit(u) + ' \u00b7 ' + ph`.
    M2. `planOrderLine({kind: 'form_task_force', ships: [1]})` is "Form a force of 1 ship"; with ships [1, 2, 3] it is "Form a force
        of 3 ships".

    The note under a reading speaks of limits only where a limit of the fold is set.
    M3. `limitsNote(kind, sent)`, a new pure function inside the limits model, where `sent` is what `sentLimits` gives (a list of
        {body, key}): ('keep_supplied', [{key: 'ships'}]) is ""; ('keep_supplied', [{key: 'source'}]) is ""; ('keep_supplied',
        [{key: 'ships'}, {key: 'risk'}]) is "This reading is worked with the limits you set."; ('hold', [{key: 'ships'}]) is that
        sentence; ('patrol', [{key: 'submarines'}]) is ""; ('hold', []) is "". (Amended Nov 28, 2026, decision 0245: a hold's ships
        stand on its face, so ('hold', [{key: 'ships'}]) is "" and the sentence is of ('hold', [{key: 'targets'}]).) `askPreview` says the note from `limitsNote(kind,
        sent)`, and the sentence is in the page's text once.

    A change of limits that brings no new order is not said as an order nothing can serve.
    M4. `readingTop(root, kind, own)`, run in node: with root {kids: [], units: []} and `own` false or left out it is {text:
        "Nothing can serve this order yet.", bad: true}, as now; with `own` true it is {text: "The staff would give no new order
        under it now."} and `bad` is not set. With one unit in `root.units` it is "The staff would give these orders:" whatever
        `own` is. `readingView` passes `!!own`.

    A supply order that needs no run yet is not said as an order nothing can serve.
    M6. `runsLine(w, dayWords)`, a new pure function, where `w` is the reading's `with_change` and `dayWords(n)` says a day of the
        game: with w.next_run = {days: {load: 3, sail: 4, arrive: 4, free: 7}, load_t: '25', ships: [1]} and dayWords giving "day
        3" and "day 4" it is "No run is needed yet. The first, of 25 t, would load on day 3 and be due on day 4."; with load_t
        '1250' the weight is said "1,250 t"; with no `next_run` it is "". Found on Nov 28, 2026, when stage C was tried by hand:
        rung 1's right answer (2 and 5, Merrowdale, Saltmere) read "Nothing can serve this order yet." in the warning ink, since
        the staff gives no order on day 1 for a place that holds five days against a floor of two.
    M7. `readingView`, for a draft (not a change of limits): where the tree has no task and no unit and `runsLine` of the reading is
        not empty, the head line is that sentence, in the paper's plain ink and not bold-red (`bad` not set); "Nothing can serve
        this order yet." is kept for a reading with no task, no unit and no next run. The page passes as `dayWords` the words it
        uses for a day elsewhere on the paper (a date where the game has dates, else "day N").

    The look.
    M5. The style sheet has a rule `#paper select` with `background: transparent`, `border: 0` and a `border-bottom`: a list in the
        paper is drawn as a blank, as a number is (stage A, A16)."""
    import re
    print("-- the reading's mends: a new force, a force formed, the note under a reading, a change that brings no order, the select", flush=True)
    text = page_text()
    model = text[text.index("  var LIMITS_OFFERED"):text.index("  // ---- end of the limits model ----")]
    code = "".join(cut_function(text, f"  function {h}(") + "\n" for h in ["cleanName", "num", "hexDist", "hexWords", "readingUnit", "planOrderLine", "readingTop", "runsLine"]) + model + r"""
function dateOf() { return ''; } const hexes = [];
function commas(n) { return String(n).replace(/\B(?=(\d{3})+(?!\d))/g, ','); }
function main() {
  M.names['base:1'] = 'Saltmere'; M.names['task_force:17'] = 'Task Force 17'; M.names['ship:1'] = 'Merrowdale';
  const out = {};
  out.unit = ['base:1', 'task_force:17', 'task_force:1', 'ship:9', 'air_group:4'].map(readingUnit);
  out.form = [planOrderLine({ kind: 'form_task_force', ships: [1] }), planOrderLine({ kind: 'form_task_force', ships: [1, 2, 3] })];
  out.note = [limitsNote('keep_supplied', [{ key: 'ships' }]), limitsNote('keep_supplied', [{ key: 'source' }]), limitsNote('keep_supplied', [{ key: 'ships' }, { key: 'risk' }]),
              limitsNote('hold', [{ key: 'targets' }]), limitsNote('patrol', [{ key: 'submarines' }]), limitsNote('hold', []), limitsNote('hold', [{ key: 'ships' }])];
  const bare = () => ({ kids: [], units: [] }), one = { kids: [], units: [{}] };
  out.top = [readingTop(bare(), 'hold', false), readingTop(bare(), 'hold'), readingTop(bare(), 'hold', true), readingTop(one, 'hold', true), readingTop(one, 'hold', false), readingTop(one, 'hold')];
  const dw = n => 'day ' + n, nr = load_t => ({ next_run: { days: { load: 3, sail: 4, arrive: 4, free: 7 }, load_t: load_t, ships: [1] } });
  out.runs = [runsLine(nr('25'), dw), runsLine(nr('1250'), dw), runsLine({}, dw), runsLine(null, dw)];
  return out;
}
"""
    r = run_in_node(code, None)
    check(r["unit"] == ["base:1", "task_force:17", "The new force", "ship:9", "air_group:4"], f"M1: a force the side does not have is \"The new force\"; every other handle is left for the links ({r['unit']})")
    units = cut_function(text, "  function unitsView(items) {")
    check("paperLine('punit', readingUnit(u) + ' \u00b7 ' + ph)" in units.replace("' · '", "' \u00b7 '"), "M1: unitsView builds each line from readingUnit(u) and the phrase")
    check(r["form"] == ["Form a force of 1 ship", "Form a force of 3 ships"], f"M2: a force the order forms is said as \"Form a force of N ships\" ({r['form']})")
    sentence = "This reading is worked with the limits you set."
    check(r["note"] == ["", "", sentence, sentence, "", "", ""], f"M3: the note under a reading speaks only where a limit outside the face is set ({r['note']})")
    ask = cut_function(text, "  function askPreview() {")
    check(text.count(sentence) == 1 and "limitsNote(kind, sent)" in ask and "function limitsNote(" in model, "M3: askPreview says the note from limitsNote(kind, sent) and the sentence is in the page's text once")
    nothing = "Nothing can serve this order yet."
    check(r["top"][0] == {"text": nothing, "bad": True} and r["top"][1] == {"text": nothing, "bad": True} and r["top"][2] == {"text": "The staff would give no new order under it now."}
          and all(t == {"text": "The staff would give these orders:"} for t in r["top"][3:]), f"M4: a bare reading of a change brings no new order, a bare reading of an order serves nothing yet ({r['top']})")
    check("readingTop(root, top.kind, !!own)" in cut_function(text, "  function readingView(out, p, e, own) {"), "M4: readingView passes !!own")
    check(r["runs"] == ["No run is needed yet. The first, of 25 t, would load on day 3 and be due on day 4.", "No run is needed yet. The first, of 1,250 t, would load on day 3 and be due on day 4.", "", ""],
          f"M6: runsLine says the first run's weight, load day and due day, and nothing where there is no next run ({r['runs']})")
    view = cut_function(text, "  function readingView(out, p, e, own) {")
    check("runsLine(w, " in view and "if (runs) lead = { text: runs }" in view and "lead.bad" in view and "dateOf(n - 1)" in view and "'day ' + n" in view and "bad" not in view[view.index("if (runs) lead"):view.index("if (runs) lead") + 30],
          "M7: a draft whose tree has no task and no unit but a next run is headed by runsLine in plain ink, with the date where the game has dates, else day N; otherwise \"Nothing can serve\" stays")
    css = re.search(r"#paper select \{([^}]*)\}", text)
    check(css is not None and "background: transparent" in css.group(1) and "border: 0" in css.group(1) and "border-bottom:" in css.group(1), "M5: a list in the paper is drawn as a blank: transparent, no border but one beneath")


def the_empty_floor():
    """Decision 0240, stage C: a supply order's days of supply start empty, and the paper says how many days the place holds. By the
    page's text and its own functions run in node. Written by the architect before the build; the expected words here are his and
    are changed by nobody else. NOT TO BE BUILT WITH THE MENDS: it is built after them, on its own branch.

    The blank.
    C1. `<input type="number" id="o-floor"` has `min="1"`, `max="99"` and no `value`. `openDraft` sets `$('o-floor').value = ''`. The
        end in `ends()` is `['Keep it supplied', { intent_kind: 'keep_supplied', base: n }` with no `floor_days`, and the page's text
        holds no `floor_days: 30`.
    C2. `supplyFloor()`, cut and run in node with the box standing in, as `the_supply_orders_two_numbers` runs it: an empty box
        gives null; "x" gives null; "0" gives 1; "2" gives 2; "150" gives 99.
    C3. `addSupplyNumbers(args)` for `intent_kind` 'keep_supplied': with the floor empty the answer has no key `floor_days`; with
        the floor 2 and the interval empty it has `floor_days` 2 and no `interval_days`; with 2 and 5 it has both. For any other
        kind it adds nothing.

    The need.
    C4. `missing(kind, lim, floor)` takes the floor as its third argument (the answer of `supplyFloor()`). For 'keep_supplied' with
        a new model: floor null gives ['floor', 'ships', 'source']; floor 2 gives ['ships', 'source']. With ship 1 and source 1
        named: floor null gives ['floor']; floor 2 gives []. For every other kind it is [] whatever the floor. (Stage B's B5 is
        restated to pass a floor of 30, and holds as it was.)
    C5. Beside the empty blank the paper says "No days of supply given yet." (`id="need-floor"`), in the paper's plain ink; the
        page's text holds the sentence once. While the floor is missing the staff is not asked and SIGN AND SEND and DRY RUN are
        disabled, by the same test as stage B's B11: `askPreview` passes `supplyFloor()` to `missing`.
    C6. On opening, the focus goes to `o-floor` where the order is a supply order (the first blank it needs).

    The fact of the place.
    C7. `holdsLine(name, dos)`, a new pure function, run in node with the page's own `dayCount` beside it; `dos` is the base's
        days of supply as the place's card reads it (the object whose `days` the card's "Days of supply" row says):
        holdsLine('Thornwick', {days: '5'}) is "Thornwick holds 5 days of supply."; with {days: '1'} it is "Thornwick holds 1 day of
        supply."; with {days: null} and with no `dos` it is "".
    C8. The line is the first thing in `o-supply` (`id="o-holds"`, before the row of `o-floor`), filled when a supply order's paper
        opens and hidden while it is empty.
        (Amended Nov 30, 2026, decision 0252, stage 2: C7 and C8 are ended. `holdsLine` and `id="o-holds"` are gone from the page: what the place holds is
        said in the strip (Q4 and Q5 of `one_paper_for_every_order`: "5 days at 5 t a day"), for every order about a base of ours
        and not for a supply order alone. The first thing in `o-supply` is the row of `o-floor`.)

    What it sends: a supply order signed with 2 and 5, Merrowdale and Saltmere sends what it sent before this stage, key for key.
    The one change is that a paper left untouched can no longer be signed, where it sent `floor_days` 30. The interval's row still
    says "left to the staff: 15 days" while it is empty.

    Restated with it: `the_supply_orders_two_numbers`, O1 to O6, wherever they hold the 30 (the box's `value`, `supplyFloor`'s
    answer for an empty box, the untouched paper's `floor_days`, the reset in `openDraft`, the end's own `floor_days: 30`): each
    to what C1 to C3 say, and nothing else."""
    import re
    print("-- the empty floor: days of supply start empty, the paper says what the place holds", flush=True)
    text = page_text()
    # C1
    tag = re.search(r'<input type="number" id="o-floor"[^>]*>', text).group(0)
    check('min="1"' in tag and 'max="99"' in tag and "value=" not in tag and "$('o-floor').value = ''" in cut_function(text, "  function openDraft(best, first) {")
          and "['Keep it supplied', { intent_kind: 'keep_supplied', base: n }" in cut_function(text, "  function ends(target) {") and "floor_days: 30" not in text,
          "C1: the floor's blank is 1 to 99 with no value, openDraft empties it, the end carries no floor_days, and the page holds no floor_days: 30")
    # C2, C3
    code = ("".join(cut_function(text, h) + "\n" for h in ("  function supplyFloor(", "  function supplyInterval(", "  function addSupplyNumbers("))
            + "function main(x) { made['o-floor'] = { value: x.floor }; made['o-interval'] = { value: x.interval };"
              " return x.floorOnly ? supplyFloor() : addSupplyNumbers(Object.assign({ command: 'set_intent' }, x.end)); }")
    keep = {"intent_kind": "keep_supplied", "base": 2}
    floors = [run_in_node(code, {"floor": v, "interval": "", "floorOnly": True}) for v in ("", "x", "0", "2", "150")]
    check(floors == [None, None, 1, 2, 99], f"C2: supplyFloor gives null for an empty box and for \"x\", 1 for 0, 2 for 2 and 99 for 150 ({floors})")
    adds = [run_in_node(code, {"floor": f, "interval": i, "end": e}) for f, i, e in (("", "", keep), ("2", "", keep), ("2", "5", keep), ("2", "5", {"intent_kind": "hold", "base": 2}))]
    base = {"command": "set_intent", "intent_kind": "keep_supplied", "base": 2}
    check(adds[0] == base and adds[1] == dict(base, floor_days=2) and adds[2] == dict(base, floor_days=2, interval_days=5) and adds[3] == {"command": "set_intent", "intent_kind": "hold", "base": 2},
          f"C3: an empty floor adds no floor_days, 2 adds floor_days 2, 2 and 5 add both, and another kind adds nothing ({adds})")
    # C4
    model = text[text.index("  var LIMITS_OFFERED"):text.index("  // ---- end of the limits model ----")]
    code = "".join(cut_function(text, f"  function {h}(") + "\n" for h in ["cleanName", "num", "hexDist", "hexWords"]) + model + r"""
function dateOf() { return ''; } const hexes = [];
function main() {
  const named = newLim(); named.ships = { mode: 'only', task_forces: [], ships: [1] }; named.source = 1;
  const others = {}; ['patrol', 'stand_at', 'hold', 'cover', 'deny', 'neutralise', 'operate_carriers', 'take_place', 'control_island', 'destroy_force'].forEach(k => others[k] = [missing(k, newLim(), null), missing(k, newLim(), 2)]);
  return { new: [missing('keep_supplied', newLim(), null), missing('keep_supplied', newLim(), 2)], named: [missing('keep_supplied', named, null), missing('keep_supplied', named, 2)], others };
}
"""
    r = run_in_node(code, None)
    LINES_OF = {"patrol": ["submarines"], "stand_at": [], "cover": ["air_groups"], "deny": ["ships", "air_groups"], "neutralise": ["ships", "air_groups"], "operate_carriers": [], "destroy_force": ["ships", "air_groups"],
                "hold": ["ships", "air_groups", "land_units", "source"], "take_place": ["ships", "air_groups", "land_units", "source"], "control_island": ["ships", "air_groups", "land_units", "source"]}
    check(r["new"] == [["floor", "ships", "source"], ["ships", "source"]] and r["named"] == [["floor"], []] and 
          all(v == [LINES_OF[k], LINES_OF[k]] for k, v in r["others"].items()),
          f"C4: a supply order needs its floor, then its ships and source; no other kind needs a floor, only its own unanswered forces lines and source, whatever the floor ({r['new']}, {r['named']}, {r['others']})")
    # C5
    ask = cut_function(text, "  function askPreview() {")
    need = re.search(r'<[^>]*id="need-floor"[^>]*>', text).group(0)
    check(text.count("No days of supply given yet.") == 1 and not re.search(r'class="[^"]*\b(bad|notsent)\b', need) and "missing(kind, lim, supplyFloor(), draftForce()).length" in ask[:ask.index("api('preview'")]
          and "$('p-sign').disabled = true" in ask[:ask.index("api('preview'")] and "$('p-dry').disabled = true" in ask[:ask.index("api('preview'")]
          and "missing(limKind(), lim, supplyFloor(), draftForce()).length" in cut_function(text, "  function limAsk() {") and "$('need-floor').hidden = supplyFloor() != null" in cut_function(text, "  function showSupply() {"),
          "C5: beside the empty blank the paper says \"No days of supply given yet.\" in plain ink, once; while the floor is missing the staff is not asked and signing waits")
    # C6
    check("$('o-floor')" in cut_function(text, "  function openPaper(kind, o) {") and "f.focus" in cut_function(text, "  function openPaper(kind, o) {"),
          "C6: opening a supply order's paper puts the focus on the days-of-supply blank")
    # C7 and C8, as amended on Nov 30, 2026 (decision 0252, stage 2): the line is ended; the strip says what the place holds (Q4 and Q5 of `one_paper_for_every_order`)
    check("holdsLine" not in text and 'id="o-holds"' not in text and "days_of_supply" in cut_function(text, "  function stripTarget() {") and "dos = b.days_of_supply || {}" in text and "dos.days != null ? dayCount(dos.days)" in text,
          "C7: holdsLine is gone; the strip reads the same days_of_supply of the place that the card's \"Days of supply\" row reads")
    supply = text[text.index('<div id="o-supply"'):text.index('id="p-forces"')]
    check(re.search(r'<div id="o-supply" hidden>\s*<div class="frow"><label class="fl" for="o-floor">', supply) is not None and 'id="o-holds"' not in supply,
          "C8: the first thing in o-supply is the row of the floor")


def the_fold_and_the_keys():
    """What stops the clock and the keys (decision 0221, stage 4), by the page's text: the fold in the foot with the
    table's ticks and the staff's standing interrupts; the ticks kept in the browser for the game, keyed as the directives
    are, and forgotten by New game and Restart; why the clock stopped kept across a reload; one Escape, in its order;
    the focus at a stop; SINCE's count while the clock runs; a card that is not a live region.

    (Amended Nov 30, 2026, decision 0252, stage 4a: Escape answers, in order: a place being picked; the list of an order paper
    that lies over a paper for reading (`listOver()`: the list is open and the paper is `abovesheet`); a paper for reading; the
    list of the order paper where it is open (it closes the list and the draft stands); a draft, a card, a menu, the fold, the
    drawer. The second was added by the architect on reading the build: a change of limits opened from the plan's paper lies
    over it, and Escape closed the plan's paper under the list and left the list open.)"""
    import re
    with open(os.path.join(HERE, "index.html"), encoding="utf-8") as page:
        text = page.read()
    foot = text[text.index('id="sp-foot"'):text.index("</footer>", text.index('id="sp-foot"'))]
    check('<details id="stopfold"' in foot and "WHAT STOPS THE CLOCK" in foot and foot.index('id="stopfold"') < foot.index('id="btn-day"'),
          "the fold WHAT STOPS THE CLOCK is in the stop paper's foot, above the controls that run time")
    for tick in ("contact", "attack", "submarine", "loss", "strike", "landing", "arrive", "evening"):
        check(f'id="stop-{tick}"' in foot, f"the fold holds the table's tick for {tick}")
    check("each evening" in foot and re.search(r"evening: false", text) and re.search(r"TICK_DEFAULT = \{[^}]*contact: true, attack: true, submarine: true, loss: true, strike: false, landing: false, arrive: false, evening: false", text),
          "each evening is in the fold and off by default; a contact, an attack, a submarine's attack and a loss are ticked, and the rest not")
    check("eveningStop()" in text and text.count("eveningStop()") >= 4 and "stopEvening" in text, "Carry on stops each evening where that is ticked, in the pulse, day and watched loops alike")
    check('id="stops-staff"' in foot and all(k in text for k in ("cannot_meet", "waits_for_leave", "ship_lost", "cannot_bring_enough", "lift_turned_back", "asks_leave_to_pursue")) and "var STAFF_STOP" in text,
          "the staff's six standing interrupts are listed in the fold")
    check("interrupts.switched_off" in text and "act('set_interrupt', { standing: k, on: c.checked }" in text,
          "each staff tick is read from command_state's switched_off and cleared and set by set_interrupt")
    check("'from 1800'" in text and "M.queue.at !== 'dusk'" in text, "a staff tick changed inside a day says from 1800")
    check("btn-stops" not in text and "id=\"stops\" hidden" not in text and "THE CLOCK STOPS WHEN I AM TOLD OF" not in text, "the old panel and its button are gone")
    check("button(a, 'DO NOT STOP ME FOR THIS'" in text and 'id="btn-leave' not in foot and "leave" not in foot.split('id="stops-staff"')[0].lower().replace("my leave", ""),
          "a slip's DO NOT STOP ME FOR THIS stays, and the leave to launch is not in the fold")
    check("function keptKey(name)" in text and "KEPT_ROOT.slice('flagplot-directives'.length)" in text and "localStorage.setItem(keptKey('stops')" in text,
          "the table's ticks are kept in the browser, keyed as the directives are")
    check(text.count("forgetKept();") >= 2 and "localStorage.removeItem(keptKey('stops'))" in text and "localStorage.removeItem(keptKey('why'))" in text,
          "New game and Restart forget the ticks and the kept WHY")
    check(all(re.search(fn + r"[^\n]*try \{", text) or "try {" in text[text.index("function " + fn):text.index("function " + fn) + 400] for fn in ("recallTicks", "keepTicks", "forgetKept", "keepWhy", "forgetWhy", "recallWhy")),
          "every access to the browser's storage for them is in a try, so a page that cannot keep them plays as before")
    check("function keepWhy()" in text and "function recallWhy()" in text and "k.day !== clock.day || k.at !== clock.at" in text and text.count("keepWhy();") >= 4 and "forgetWhy();" in text.split("function startRun()")[1][:300],
          "WHY is kept at each stop and read again at a reload at the same stop, and is dropped when the clock starts or has moved")
    escapes = re.findall(r"e\.key\s*[!=]==\s*'Escape'", text)
    check(len(escapes) == 1 and text.count("addEventListener('keydown', escapeOnce)") == 1, "exactly one listener answers Escape")
    body = text[text.index("function escapeOnce"):text.index("document.addEventListener('keydown', escapeOnce)")]
    order = ["if (picking) endPick();", "else if (listOver()) closeList();", "else if (!$('sheet').hidden)", "else if (!$('p-list').hidden) closeList();", "else if (paper)", "$('card').hidden", "MENUS.some", "$('stopfold').open", "drawer-open"]
    at = [body.find(o) for o in order]
    check(all(a >= 0 for a in at) and at == sorted(at), "Escape answers, in order: a place being picked, the list of a paper that lies over a paper for reading, a paper for reading, the list, a draft, a card, a menu, the fold, the drawer")
    check("function listOver() { return !$('p-list').hidden && $('paper').classList.contains('abovesheet'); }" in text, "the list is the topmost thing where its paper lies over a paper for reading")
    check("tearUpAsking(null, null, true)" in body and "wantCard = true" in text, "an empty draft goes back to the card it came from")
    check("function focusStop()" in text and "function atStop() { setDrawer(true); focusStop(); }" in text and "if (paper || playing" in text,
          "at a stop the focus goes to what waits or to WHY, and is never taken from a draft")
    check("addEventListener('focusin'" in text and "openedBy[id]" in text, "a card or paper that closes gives the focus back to what opened it")
    check('id="since-count" class="sr" aria-live="polite"' in text and "function sayCount()" in text and "sayCount(); if (!calm)" in text and 'id="since" aria-live="off"' in text,
          "while the clock runs SINCE says a count, once for each pulse, and not each line")
    check('id="clock-doing" aria-live' not in text and "function sayState()" in text and "stateSaid" in text, "the clock's state is said once at each change")
    card = re.search(r'<aside[^>]*id="card"[^>]*>', text).group(0)
    check("aria-live" not in card and "setAttribute('aria-label', String(title))" in text, "a card is not one live region: its title is its label, said once")
    check("e.ctrlKey || e.metaKey" in text and "p-sign').click()" in text, "an order paper is signed from the keyboard from anywhere in it")


# What the page's script is given to run its own wording in node: the page's own functions cut from its text, with the few
# things they read from the rest of the page stood in (the names the table holds, no map, a document that only collects text).
NODE_PRELUDE = r"""
const M = { names: { 'ship:1': 'USS Enterprise', 'base:1': 'Lunga' }, hexNames: {} }, hexAt = {}, showHexes = false;
function hexMiles() { return 40; } function whereIs() { return ''; }
class Node { constructor(tag, cls) { this.tag = tag; this.className = cls || ''; this.kids = []; this.own = ''; this.attrs = {}; }
  appendChild(k) { this.kids.push(k); return k; } setAttribute(k, v) { this.attrs[k] = v; }
  set textContent(v) { this.kids = []; this.own = v; } get textContent() { return this.own + this.kids.map(k => k.textContent).join(''); } }
const made = {}; const $ = id => made[id] || (made[id] = new Node('div'));
function el(tag, cls, text) { const n = new Node(tag, cls); if (text != null) n.own = text; return n; }
const document = { createTextNode: t => { const n = new Node('#text'); n.own = t; return n; } };
"""


def run_in_node(code, data):
    """Runs `code` (after the prelude) in node with `data` as its JSON argument and returns what it printed as JSON."""
    import shutil
    node = shutil.which("node")
    check(node is not None, "node is found, to run the page's own wording")
    with tempfile.TemporaryDirectory() as folder:
        path = os.path.join(folder, "run.js")
        with open(path, "w", encoding="utf-8") as out:
            out.write(NODE_PRELUDE + code + "\nconst input = JSON.parse(require('fs').readFileSync(process.argv[2], 'utf8')); Promise.resolve(main(input)).then(r => console.log(JSON.stringify(r)));\n")
        data_path = os.path.join(folder, "input.json")
        with open(data_path, "w", encoding="utf-8") as out:
            json.dump(data, out)
        done = subprocess.run([node, path, data_path], capture_output=True, text=True)
        check(done.returncode == 0, "the page's own wording runs in node" + ("" if done.returncode == 0 else ": " + done.stderr.strip()[-1500:]))
        return json.loads(done.stdout)


def page_text():
    with open(os.path.join(HERE, "index.html"), encoding="utf-8") as page:
        return page.read()


def the_words_and_what_the_papers_say():
    """The words (decision 0221, stage 4, the second half), by the page's text and by its own wording run in node: one word for
    each thing in every place; ACTS and SIGNED in one wording; no caption that explains a rule; the engine's text worded before it
    is shown; SINCE with a type short and a place with its hex; a place said once not said in full again in a list; the prompt at
    the chart's top centre; SIGNED never silently stale; an interrupt's reasons opened as a paper."""
    import re
    text = page_text()
    # 1. one word for each thing
    check("var HELD_BY_YOU = 'Yours: ' + STAFF_HANDS;" in text and "function handsHeld(hold)" in text and text.count("handsHeld(") >= 5,
          "a unit the player holds is \"Yours: you keep it out of the staff's plans\" on every card, in the paper and in the staff's menu")
    check(not any(w in text for w in ("kept out of the staff\\'s plans by you", "held by your direct order", "'Held from the staff", "': kept from the staff'", "'Released. ", "'Release'", "Yours: you hold it", "' from the staff.'")),
          "no other word names a unit that is held: not \"kept from the staff\", \"held from the staff\", \"released\" or \"you hold it\"")
    check("var RETURNED = 'Returned to the staff." in text and text.count("RETURNED") >= 5 and "'Return to the staff'" in text,
          "a unit given back is \"returned to the staff\", in the button, the line and the status")
    check("': withdrawn'" in text and "'The order is withdrawn from 1800.'" in text and "'The draft is torn up. Nothing was ordered.'" in text and "'TAKE BACK'" in text and "NOT TAKEN BACK" in text,
          "an order to the staff is withdrawn, a draft is torn up, a signed entry is taken back")
    # 2. ACTS and SIGNED say one wording
    check("var ACTS_TONIGHT = 'Acts at 1800, with tonight\\u2019s orders', ACTS_NOW = 'Acts at once', ACTS_DUSK = 'Acts at 1800, for the coming day'" in text
          and "'Waits for 1800'" not in text and "'Acts at once, at '" not in text and "hourNow" not in text,
          "ACTS and SIGNED say it in the same three sentences, and the old \"Waits for 1800\" and \"Acts at once, at 1800\" are gone")
    check("staff ? (clock.at === 'dusk' ? ACTS_TONIGHT : ACTS_DUSK)" in text and "was.acts" in text and "' Not yet in effect.'" not in text,
          "an order to the staff and the card's \"Ordered\" line say it in the same words")
    # 3. captions that explain a rule are gone
    gone = ["Capture its places, garrison and supply them", "Land men and capture the place. Nothing is ordered for afterwards", "Air raids on its airfield until it can fly no aircraft",
            "Its men defend it; it is kept supplied", "Supply runs keep 30 days of stock there. Nothing else.", "Fighters over it and searches round it. Nothing else.",
            "Search them and strike any enemy ship that enters", "The same, over a wider circle.", "The carrier force goes there and works from it", "The force goes there and waits, to meet enemy ships",
            "A course ends the fuelling", "your risk goes with the order", "The draft is not signed. Sign it on the order", "The game is as it was.", "Giving it frees every plan of yours that waits on it",
            "play it again with", "What was already ordered stands", "the units it would take lie idle in between", "A claim is what they believe", "Nothing is ordered until you sign"]
    check(not [g for g in gone if g in text] and "el('small', '', e[2])" not in text and "b.title = e[2]" not in text,
          "no caption explains a rule: the notes under each end of an order to the staff, the dry run's \"sign it on the order\", its foot and its sheet lines, and the preview's risk note are gone")
    # 4. the situation's text goes through the table's words
    check("function situationDoc(doc, text)" in text and "situationDoc($('sheet-doc')" in text and "$('sheet-text').textContent = b.text" not in text,
          "the situation is shown as a paper of its sections with each line through the table's words, not as the engine's raw text")
    # 5. SINCE: a type short, a place with its hex
    check("shortTypes(list.replace(" in text and "shortType(m[4])" in text and "function hexPlace(q, r)" in text and text.count("hexPlace(") >= 3,
          "SINCE, the war diary and the evening report say an aircraft type short and a position with its hex in brackets, linked")
    said = run_in_node(text[text.index("  function cleanName"):text.index("  function sayIntent")] + text[text.index("  // A list of \"12 Aichi"):text.index("  // ---- a force asks leave")]
                       + "\nfunction main(x) { return [shortTypes(x[0]), shortType(x[1])]; }",
                       ["12 Aichi D3A1 Type 99 Carrier Bomber Model 11, 3 Mitsubishi A6M2 Type 0 Carrier Fighter Model 21, 2 Douglas SBD-3 Dauntless, 1 unidentified", "Nakajima B5N2 Type 97 Carrier Attack Bomber Model 12"])
    check(said == ["12 D3A1, 3 A6M2, 2 SBD-3 Dauntless, 1 unidentified", "B5N2"], f"an aircraft type is said short as the slips say it ({said[0]})")
    # 6. a place said once is not said in full again
    check("function taskWords(tag, text, said)" in text and "(again ? 'there'" in text and "said = {}" in text and "taskWords('span', paperText(it, t.n), said)" in text and "placeSpan(a.hex, said)" in text
          and "typeof it === 'function' ? it()" in text,
          "in one task's WHY a place is said in full once, with its latitude, longitude and hex, and \"there\" afterwards, in the order the lists are drawn")
    # 7. the prompt at the chart's top centre
    css = re.search(r"#prompt \{([^}]*)\}", text).group(1)
    check("top: 12px" in css and "bottom: 76px" not in css and "margin: 0 auto" in css and "right: 200px" in css and "left: calc(var(--sp-w) + 16px)" in css
          and "body.papered #prompt { right: calc(min(400px, 100% - var(--sp-w) - 48px) + 32px); }" in text
          and "top: calc(var(--sp-h, 190px) + 8px)" in text and "setProperty('--sp-h'" in text and "body.prompting .order" in text,
          "the prompt lies at the chart's top centre between the stop paper and the order paper, and under the head and its strip in the drawer layout, clear of the order paper and the controls")
    # 8. SIGNED is never silently stale
    check("function staleSigned()" in text and "Could not read what is signed. " in text and "'READ AGAIN'" in text and "refresh().catch(function () { staleSigned(); })" in text
          and text.count("signedRefresh()") >= 8 and "return refresh();\n      })" not in text,
          "a failed read after a signing or a taking back says \"Could not read what is signed. READ AGAIN\" where SIGNED is, and READ AGAIN reads again")
    check("function signedRefresh() { return refresh().catch(function () { staleSigned(); }); }" in text and "}, function (e) { say('refused', e.message, home); return false; }); }" in text
          and "function (err) { b.disabled = false; backRefused" in text,
          "a read that fails is not taken for the order's refusal: a sign or a take back that went is not reported as NOT SENT or NOT TAKEN BACK")
    # 10. an interrupt's reasons opened as a paper
    check("function readFired(f)" in text and "api('why', { number: n })" in text and "button(a, 'WHY', true, function () { readFired(f); })" in text and "function firedWords(w)" in text,
          "a firing of the staff's, with reasons, opens them as a paper from its WHY, and its words are the table's")
    said = run_in_node(text[text.index("  function cleanName"):text.index("  function sayIntent")] + text[text.index("  // What the engine says of a firing"):text.index("  function showWhy() {")]
                       + "\nfunction main(x) { return x.map(firedWords); }",
                       ["standing ship_lost fired: ship:1 was lost", "standing cannot_meet fired: plan:2 cannot meet its intent", "interrupt:3 fired, base:1 at 8.3 days of supply, below 10",
                        "standing waits_for_leave fired: plan:1 waits for the commander's leave"])
    check(said == ["USS Enterprise was lost", "Plan 2 cannot meet its intent", "Lunga has 8.3 days of supply, below your 10", "Plan 1 waits for your leave"],
          f"what a firing says has no handle in it ({said})")


SUBMARINE_GAMES = "data/scenarios/table-submarines/"


def cut_function(text, header):
    """The text of one function of the page, from its header to its closing brace: a one-line function to the end of its line, any
    other to the next line that is a lone two-space brace (the page's functions are all laid out so)."""
    start = text.index(header)
    line_end = text.index("\n", start)
    if text[start:line_end].rstrip().endswith("}"):
        return text[start:line_end]
    return text[start:text.index("\n  }\n", start) + 4]


INTEL_SAMPLE = {
    "format": "flagplot-agent", "version": 52, "kind": "intelligence",
    "parts": ["seen", "lost_sight_of", "claimed", "enemy_has_done", "ashore", "enemy_bases", "enemy_submarines", "before_the_game"],
    "seen": [{"contact": {"handle": "contact:4", "name": None}, "place": {"q": 2, "r": 1}, "ship_count": 3, "taken_for": "cruiser", "age_pulses": 2},
             {"contact": {"handle": "contact:2", "name": None}, "place": {"q": 3, "r": 1}, "ship_count": 1, "taken_for": "carrier", "age_pulses": 0}],
    "lost_sight_of": [
        {"contact": {"handle": "contact:3", "name": None}, "last_report": {"day": 2, "pulse": "night", "place": {"q": 5, "r": 5}, "ship_count": 8, "taken_for": "cruiser", "event": 11},
         "dropped": {"day": 3, "pulse": "afternoon", "event": 40, "why": "no_report_since", "age_pulses": 5}},
        {"contact": {"handle": "contact:1", "name": None}, "last_report": {"day": 0, "pulse": None, "place": {"q": 6, "r": 6}, "ship_count": 2, "taken_for": "destroyer", "event": 1},
         "dropped": {"day": 1, "pulse": "afternoon", "event": 20, "why": "strike_found_nothing", "place": {"q": 6, "r": 6}}}],
    "claimed": {"days": [{"day": 2, "claims": [{"pulse": "morning", "place": {"q": 4, "r": 4}, "claimed_sunk": 1, "claimed_hits": 3, "taken_for": "cruiser", "claimed_shot_down": 0, "claimed_on_ground": 0, "from_air": True, "event": 9}]},
                         {"day": 1, "claims": [{"pulse": "night", "place": {"q": 0, "r": 0}, "claimed_sunk": 0, "claimed_hits": 0, "taken_for": None, "claimed_shot_down": 0, "claimed_on_ground": 29, "from_air": False, "from_bombardment": True, "event": 3}]}],
                "totals": {"sunk": 1, "hits": 3, "shot_down": 0, "on_ground": 29}},
    "enemy_has_done": [{"day": 2, "raids": [{"base": {"handle": "base:1", "name": "Lunga"}, "aircraft": "18", "weapon": "bombs", "recognised": "Mitsubishi G4M1 Type 1", "hits": 4, "event": 5}],
                        "attacks_on_ships": [{"by": "aircraft", "against": {"handle": "ship:1", "name": "USS Enterprise"}, "weapon": "torpedoes", "attacks": 2, "aircraft": "9", "recognised": [], "not_recognised": 2, "events": [7]}],
                        "submarine_attacks": [{"against": {"handle": "ship:1", "name": "USS Enterprise"}, "place": {"q": 5, "r": 0}, "pulse": "morning", "event": 8}],
                        "fights": [{"force": {"handle": "task_force:1", "name": "Task Group Able"}, "place": {"q": 1, "r": 2}, "rounds": 3, "ended": "slipped_away", "event": 6}]},
                       {"day": 1, "bombardments": [{"base": {"handle": "base:1", "name": "Lunga"}, "place": {"q": 0, "r": 0}, "shells": "1320", "hits": 37, "event": 4}]}],
    "ashore": {"estimates": [{"place": {"q": 8, "r": 0}, "men": 330, "came_from": "men in contact", "day": 1, "age_days": 1, "event": 16}],
               "found_empty": [{"day": 3, "place": {"q": 9, "r": 0}, "men": 39, "reported_day": 2, "event": 45}]},
    "enemy_bases": [{"base": {"handle": "base:3", "name": "Tulagi"}, "place": {"q": 8, "r": 0}, "held_by": "japanese",
                     "estimate": {"place": {"q": 8, "r": 0}, "men": 330, "came_from": "men in contact", "day": 1, "age_days": 1, "event": 16},
                     "claimed_on_ground_from_air": 12, "claims": [{"day": 2, "number": 12}]}],
    "enemy_submarines": {"reports": [{"place": {"q": 5, "r": -1}, "day": 1, "age_pulses": 4, "event": 6}],
                         "suspected_waters": [{"place": {"q": 5, "r": 0}, "distance_hexes": 3, "words": "Placeholder: the staff believes enemy submarines work in these waters.", "told_day": 1, "event": 1}]},
    "before_the_game": {"contacts": [{"contact": {"handle": "contact:1", "name": None}, "place": {"q": 6, "r": 6}, "ship_count": 2, "taken_for": "destroyer", "age_pulses": 2, "event": 1}],
                        "estimates": [{"place": {"q": 8, "r": 0}, "men": 300, "came_from": "told", "event": 1}]},
}

INTEL_HEADS = ["SEEN", "LOST SIGHT OF", "CLAIMED", "WHAT THE ENEMY HAS DONE", "ASHORE", "ENEMY BASES", "ENEMY SUBMARINES", "BEFORE THE GAME"]


def intelligence_code(text):
    """The paper's own functions and the few of the page's they use, with stubs for what draws, run in node."""
    start = text.index("  // ---- INTELLIGENCE SUMMARY")
    paper = text[start:text.index("  // What is known of how a contact was last reported", start)]
    helpers = "\n".join(cut_function(text, h) for h in ("function pulsesOld(n)", "function daysOld(e)", "function commas(n)", "function fig(x)", "function shortType(name)",
                                                           "function cleanName(s)", "function round(n)"))
    return """
Node.prototype.addEventListener = function (k, f) { (this.listeners = this.listeners || []).push(k); };
Object.defineProperty(Node.prototype, 'classList', { get() { const n = this; return { add(c) { n.className += ' ' + c; } }; } });
var config = { start: '1942-08-24' };
function dateOf(n) { return 'D' + (n + 1); } function num(h) { return parseInt(String(h).split(':')[1], 10); }
function refTo(h, given) { const b = el('button', 'ref', given || (/^contact:/.test(h) ? 'contact ' + num(h) : 'unnamed')); b.type = 'button'; return b; }
function placeLink(pl) { const s = el('span', ''); s.appendChild(el('button', 'ref', '<' + pl.q + ',' + pl.r + '>')); return s; }
""" + helpers + "\n" + paper + """
function all(node, f) { f(node); (node.kids || []).forEach(k => all(k, f)); }
function main(a) {
  const doc = el('div', ''); let hows = 0, directives = 0;
  drawIntelligence(a, doc, function (row, event) { hows += 1; row.how = event; }, function () { directives += 1; });
  const heads = [], text = [], refs = [], rows = [], buttons = [];
  doc.kids.forEach(k => { if (k.className === 'sub') heads.push(k.textContent); });
  all(doc, n => { if (n.className === 'ref') refs.push(n.textContent); if (n.className.indexOf('dline') >= 0) rows.push({ text: n.textContent, how: n.how === undefined ? null : n.how, cls: n.className }); if (n.tag === 'button') buttons.push(n.textContent); });
  return { heads, text: doc.textContent, refs, rows, buttons, hows };
}
"""


def the_bridge_reads_both_kinds_of_frame():
    """The bridge's reading of a map's header (decision 0242, rules 12 and 16): `read_frame` in `table/serve.py`, imported as the site script
    imports it. A map of one factor is served exactly the keys and values it always had (the south-west Pacific map and the Midway map); a map
    about a centre is served `kind` "about a centre" and `scale` in place of `factor`, with the centre and the west and east edges in the run; a
    hand-written map with no projection lines has no frame; and a map that has projection lines which cannot be read as either kind is an error
    that names the map, not a chart with no frame."""
    import importlib.util
    spec = importlib.util.spec_from_file_location("table_serve_for_check", os.path.join(HERE, "serve.py"))
    bridge = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(bridge)
    root = os.path.dirname(HERE)
    check(bridge.read_frame(os.path.join(root, "data/map/south_pacific.csv")) == {"centre_lat": -12.0, "centre_lon": 160.0, "factor": 0.978148, "west": 145.0, "east": 172.0}
          and list(bridge.read_frame(os.path.join(root, "data/map/south_pacific.csv"))) == ["centre_lat", "centre_lon", "factor", "west", "east"],
          "the south-west Pacific map's frame is served as it was: five keys, a factor and no kind")
    check(bridge.read_frame(os.path.join(root, "data/map/midway.csv")) == {"centre_lat": 28.5, "centre_lon": 178.5, "factor": 0.878817, "west": 163.0, "east": 194.0},
          "the Midway map's frame is served as it was, across the date line (163 to 194)")
    check(bridge.read_frame(os.path.join(root, "data/map/papua_to_midway.csv")) == {"centre_lat": 4.0, "centre_lon": 174.5, "kind": "about a centre", "scale": 0.964, "west": 142.0, "east": 207.0},
          "the map from Papua to Midway is served as of the kind about a centre, with its scale and its edges in the run (142 to 207)")
    check(bridge.read_frame(os.path.join(root, "data/map/placeholder_ladder.toml")) is None, "a hand-written map has no frame")
    with tempfile.TemporaryDirectory() as folder:
        path = os.path.join(folder, "broken.csv")
        with open(path, "w") as out:
            out.write("# A map.\n# Projection: about a centre. Hex (0,0) is centred at 4 N, 174.5 E.\n# Extent: every hex whose centre lies from 38 N to 30 S and from 142 E to 153 W.\nq,r,kind,land_percent,lat,lon,water_bodies,closed_sides\n")
        try:
            bridge.read_frame(path)
            named = None
        except ValueError as error:
            named = str(error)
        check(named is not None and path in named, "a header with projection lines that cannot be read is an error that names the map, not a chart with no frame")


def the_plane_agrees_with_the_shared_file():
    """The page lays the chart out in the map's plane (decision 0242, rules 17 and 18): its own `plane(lat, lon)` and `hexOfPlane(east, north)`,
    cut from the page's text and run in node, agree with every point of `table/chart/plane_fixture.json`, the file the map tool writes: east and
    north to 0.01 nm, and the same hex. The file has an entry for each of the three generated maps, with the frame as the bridge serves it; the
    longitude of a point is brought into the frame's run by the page's own `runLon`. A map with no frame (a hand-written one) has a degree of
    latitude and of longitude of the same length, 60 miles. The page has no factor of its own for longitude left (`FX`)."""
    text = page_text()
    with open(os.path.join(HERE, "chart", "plane_fixture.json"), encoding="utf-8") as handle:
        fixture = json.load(handle)
    check([m["file"] for m in fixture["maps"]] == ["data/map/south_pacific.csv", "data/map/midway.csv", "data/map/papua_to_midway.csv"],
          "the shared file of checked positions has an entry for each of the three generated maps")
    kinds = [m["frame"].get("kind", "one factor") for m in fixture["maps"]]
    check(kinds == ["one factor", "one factor", "about a centre"], "the frames in it are of the kinds the maps have")
    code = ("var mapFrame = null;\n" + text[text.index("  var MILES_RADIAN"):text.index("\n", text.index("  var MILES_RADIAN"))] + "\n"
            + "\n".join(cut_function(text, h) for h in ("function aboutCentre()", "function runLon(lon)", "function plane(lat, lon) {", "function hexOfPlane(east, north) {"))
            + """
function main(fixture) {
  const out = [];
  fixture.maps.forEach(function (m) {
    mapFrame = m.frame;
    m.points.forEach(function (p) {
      const e = plane(parseFloat(p.lat), runLon(parseFloat(p.lon))), h = hexOfPlane(e[0], e[1]);
      out.push([m.file, p.row, e[0] - p.east, e[1] - p.north, h[0] === p.q && h[1] === p.r]);
    });
  });
  mapFrame = null; const bare = plane(-4.5, 2.5);
  return { out: out, bare: bare };
}
""")
    done = run_in_node(code, fixture)
    rows = done["out"]
    total = sum(len(m["points"]) for m in fixture["maps"])
    check(len(rows) == total and total > 200, f"the page's plane is asked for every point of the file ({total})")
    worst = max(max(abs(r[2]), abs(r[3])) for r in rows)
    check(worst <= 0.01, f"the page's plane agrees with every point of the file to 0.01 nm (worst {worst:.4f})")
    bad = [r[:2] for r in rows if not r[4]]
    check(not bad, f"and the page's hexOfPlane gives the file's hex for each point {bad[:3]}")
    check(done["bare"] == [150.0, -270.0], "a map with no frame has a degree of latitude and of longitude of the same length, 60 miles")
    check(not re.search(r"\bFX\b", text) and "worldOff(a.lat, a.lon, d * Math.sin(rad), d * Math.cos(rad))" in text and "Math.cos(a[3] * Math.PI / 180)" not in text,
          "no factor for longitude (FX) is left in the page, a search arc's rim is laid off in the plane, and no bearing is worked with the cosine of a latitude")


def the_intelligence_paper():
    """The paper of what is known of the enemy (decision 0226, the page's statements 1 to 13): by the page's text and by its own
    functions run in node on an answer. The page is drawn in a browser and tried by hand."""
    import re
    print("-- the intelligence paper: the page's text and its own functions in node", flush=True)
    text = page_text()
    # 1. where it is, and that it asks once, when it is opened
    check("staffPaper('Intelligence', readIntelligence, true)" in text and "sheetAs('INTELLIGENCE SUMMARY')" in text,
          "the Staff menu has Intelligence, which opens a sheet titled INTELLIGENCE SUMMARY")
    opened = cut_function(text, "function readIntelligence()")
    check(opened.count("api('intelligence'") == 1 and text.count("api('intelligence'") == 1 and "refresh" not in opened,
          "the paper is drawn from one call of the tool intelligence, made when it is opened, and not at load or on a refresh")
    paper = text[text.index("  // ---- INTELLIGENCE SUMMARY"):text.index("  // What is known of how a contact was last reported")]
    check("api(" not in paper and "events" not in paper.replace("enemy_has_done", "") and not re.search(r"\.(test|exec|match|search)\(|\.replace\(/|\.split\(/", paper)
          and not re.search(r"[(=,] ?/[^/*\s][^/\n]*/[gimsu]*[.),;]", paper),
          "the functions that draw it call no other tool, read no events and match no pattern against words")
    # 13. a watched game
    check("if (WATCH) body.side = WATCH.side" in text and "staffPaper('Intelligence'" in text and "WATCH" not in text[text.index("staffPaper('Intelligence'") - 80:text.index("staffPaper('Intelligence'")],
          "the paper opens for the seat watched, by the same call, which carries the side watched")
    code = intelligence_code(text)
    said = run_in_node(code, INTEL_SAMPLE)
    flat = said["text"]
    # 2. order
    check(said["heads"] == INTEL_HEADS, f"given every part, the headings are in the paper's order, each once ({said['heads']})")
    some = dict(INTEL_SAMPLE, parts=["claimed", "ashore"])
    check(run_in_node(code, some)["heads"] == ["CLAIMED", "ASHORE"], "a part the answer does not name has no heading, and the order is the answer's own")
    reordered = dict(INTEL_SAMPLE, parts=["ashore", "seen"])
    check(run_in_node(code, reordered)["heads"] == ["ASHORE", "SEEN"], "the page takes the order from the answer's parts")
    none = run_in_node(code, {"parts": []})
    check(not none["heads"] and "We hold nothing of the enemy yet." in none["text"], "an answer with no part says We hold nothing of the enemy yet. and draws no heading")
    # 3. how known and how old
    check("3 ships" in flat and "heaviest seen cruiser" in flat and "Report 2 pulses old" in flat and "1 ship" in flat and "taken for carrier" in flat and "Reported this pulse" in flat,
          "a contact's line gives its ships, what the heaviest was taken for, its place and its age, in the card's words")
    check("About 330 men" in flat and "from men in contact" in flat and "Report 1 day old" in flat,
          "an estimate's line gives the men, the place, where it came from and its age in days, in the place's card's words")
    check("Report of a submarine" in flat and "Report 4 pulses old" in flat and "Placeholder: the staff believes enemy submarines work in these waters." in flat and "within 120 miles" in flat,
          "a report of a submarine gives its place and age, and suspected waters their place, their distance and the words as told")
    # 4. links
    check(not re.search(r"\b[a-z_]+:\d+\b", flat), "no handle of the form word:number is shown")
    check(all(n in said["refs"] for n in ("contact 4", "contact 2", "Lunga", "Tulagi", "USS Enterprise", "Task Group Able")) and any(r.startswith("<") for r in said["refs"]),
          "every contact held, base, own unit and place on the paper is a link made by the functions the cards use")
    # 5. lost sight of
    lost = [r for r in said["rows"] if "Last reported" in r["text"]]
    check(len(lost) == 2 and "D2, night" in lost[0]["text"] and "We have had no report since." in lost[0]["text"] and "Our strike found nothing there." in lost[1]["text"]
          and "before the game" in lost[1]["text"] and "8 ships" in lost[0]["text"],
          "each lost line says the day and part of the day of the last report, what it said, and one of two things")
    check(said["hows"] == 2 and [r["how"] for r in lost] == [11, 1], "a lost line is not a link to a contact: pressing it opens how it was last reported, by the event of that report")
    check("chart.hidden = !lost.length" in opened and "lostMarks = lost" in opened and "(lostMarks || []).forEach" in text and text.count("lostMarks = null") >= 2,
          "SHOW ON CHART is shown while the answer has a lost contact, marks the last place of each with a mark of its own, and is hidden with none")
    check("M.contacts.forEach(function (c) { var v = placeOf(c.place); if (!v) return; var a = Math.max(0.25" in text and "g.moveTo(c[0] - k, c[1] - k)" in text,
          "the mark of a lost contact is a cross, not a held contact's ring")
    # 6. claimed
    check(flat.index("Claimed 1 ship sunk, 3 hits on a cruiser") < flat.index("Claimed 29 aircraft destroyed on the ground by our guns") and "Claimed, not confirmed: 1 sunk, 3 hits, 29 aircraft on the ground." in flat,
          "claims by day, the latest first, a claim of ships says what the target was taken for, and one line of totals with the 0 left out")
    check(flat.count("Claimed, not confirmed") == 1 and not re.search(r"on (a|the) (carrier|cruiser|destroyer|battleship): \d", flat) and "contact" not in flat[flat.index("CLAIMED"):flat.index("WHAT THE ENEMY")].lower().replace("claimed, not confirmed", ""),
          "no total by kind of ship, and no claim is linked to a contact")
    # 7. what the enemy has done
    check("Raid on Lunga by 18 aircraft, recognised as G4M1, 4 hits." in flat and "type not made out" in flat and "attacked by a submarine at <5,0>, morning." in flat
          and "shelled from the sea" in flat and "Action at <1,2>: Task Group Able met the enemy, 3 rounds, the enemy slipped away." in flat
          and flat.index("D2", flat.index("WHAT THE ENEMY")) < flat.index("D1", flat.index("WHAT THE ENEMY")),
          "the enemy's raids, shellings, attacks on our ships, a submarine's among them, and the actions our forces met, by day, with the type where recognised")
    # 8. enemy bases
    check("Tulagi · About 330 men · reported D1 · 12 aircraft claimed destroyed on the ground from the air, D2" in flat, "an enemy base shows the estimate of men there and the aircraft claimed on the ground from the air, with the day of each")
    # 9. before the game
    check("The directives" in said["buttons"] and "told at the start" in flat and "given 2 pulses old" in flat and "directive" not in paper.lower().replace("opendirectives", "").replace("ondirectives", "").replace("directives", "").replace("the directives", ""),
          "BEFORE THE GAME shows the contacts and the estimates as given and one link that opens the directives, and reads no sentence of one")
    # 10. not kept
    kept = run_in_node(code, {"parts": ["seen", "ashore"], "seen": INTEL_SAMPLE["seen"], "ashore": INTEL_SAMPLE["ashore"], "not_kept": ["lost_sight_of", "enemy_has_done", "before_the_game"]})
    check(kept["heads"] == ["SEEN", "LOST SIGHT OF", "WHAT THE ENEMY HAS DONE", "ASHORE", "BEFORE THE GAME"] and kept["text"].count("Not kept at this command.") == 3,
          "each part named in not_kept has its heading and the one line Not kept at this command.")
    # 11 and 12. words, and no points or result
    low = flat.lower()
    check("report" in low and "contact" in low and "force" not in low and "intent" not in low and not re.search(r"\bhis\b", low) and "the enemy" in low and "we " in low,
          "the words: report or contact, never force of a contact, the enemy and never his, we for the staff, and no intent")
    check(not any(w in low for w in ("points", "victory", "margin", "score")) and "M.over" not in paper and "result" not in paper,
          "no points, victory, margin or score on the paper, and nothing of the game's result is read")
    check(not any(w in low for w in ("probably", "perhaps", "possibly", "might", "unconfirmed", "believed", "usually", "because", "can be wrong", "means")),
          "no sentence explains a rule and claimed, not confirmed is the only qualifier on the paper")


def the_intelligence_through_a_bridge(sim_cli, port):
    """The page's statement 14: on the table's game of scenario 128, the Allied seat, three days played, the call the page makes
    answers and the paper drawn from it has ENEMY SUBMARINES (a report and the waters in the words told) and WHAT THE ENEMY HAS DONE
    (the submarine's attacks on the carrier, one on each of days 1 and 2)."""
    print("-- the intelligence paper on a real game: the table's copy of scenario 128", flush=True)
    repo = os.path.dirname(HERE)
    with open(os.path.join(repo, SUBMARINE_GAMES, "128_a_submarine_in_the_way.toml"), encoding="utf-8") as f:
        original = f.read()
    with tempfile.TemporaryDirectory() as folder:
        path = os.path.join(folder, "game.toml")
        with open(path, "w", encoding="utf-8") as out:
            out.write(original.replace('"../../', '"' + os.path.join(repo, "data") + "/"))
        command = [sys.executable, os.path.join(HERE, "serve.py"), path, "--seat", "allied", "--start", "1942-08-24", "--port", str(port), "--sim-cli", sim_cli]
        process = subprocess.Popen(command, stdout=subprocess.PIPE, text=True)
        try:
            check(process.stdout.readline().startswith("The table is at "), "the bridge is up on the table's copy of scenario 128, the Allied seat")
            root = f"http://127.0.0.1:{port}"
            call = lambda tool, arguments=None: post(root + "/call", {"tool": tool, "arguments": arguments or {}})["ok"]
            for _ in range(3):
                call("end_day")
            answer = call("intelligence")
            check(answer["kind"] == "intelligence" and "enemy_submarines" in answer["parts"] and "enemy_has_done" in answer["parts"], f"the page's call answers: {answer['parts']}")
            said = run_in_node(intelligence_code(page_text()), answer)
            flat = said["text"]
            check("ENEMY SUBMARINES" in said["heads"] and "WHAT THE ENEMY HAS DONE" in said["heads"], f"the paper has ENEMY SUBMARINES and WHAT THE ENEMY HAS DONE ({said['heads']})")
            check("Report of a submarine" in flat and "the staff believes enemy submarines work in these waters" in flat, "ENEMY SUBMARINES gives a report and the suspected waters in the words told")
            check(flat.count("attacked by a submarine") == 2 and "D2" in flat and "D1" in flat, "WHAT THE ENEMY HAS DONE gives the submarine's attacks on the carrier, one on each of days 1 and 2")
        finally:
            process.send_signal(signal.SIGTERM)
            process.wait(30)


def the_intelligence_of_the_long_game(bridge):
    """The page's statement 14, second half: on the 39 days at the first evening the answer has BEFORE THE GAME, and the paper has the link
    to the directives."""
    print("-- the intelligence paper on the 39 days, at the first evening", flush=True)
    check(begin(bridge, "guadalcanal-39-days", "person", "engine") == {"ok": True}, "begun")
    person = Person(bridge.table)
    answer = person.call("intelligence")["ok"]
    check("before_the_game" in answer["parts"], f"the answer has BEFORE THE GAME ({answer['parts']})")
    said = run_in_node(intelligence_code(page_text()), answer)
    check("BEFORE THE GAME" in said["heads"] and "The directives" in said["buttons"], "the paper has BEFORE THE GAME with the link to the directives")
    check(post(bridge.table + "/new") == {"ok": True}, "the game is put away")


def the_submarines():
    """Submarines at the table (decision 0218, stage 3), by the page's text: a boat of the side's own as a piece and a card with
    the direct order through the one paper and the hold; a report of a submarine as a mark of its own with its card and HOW WE KNOW;
    suspected waters drawn faintly with no boat and a card; the patrol order with its distance, its stations drawn while drafted and
    in the plan's paper; the stop and its slips; the diary's and SINCE's words. (The page is drawn in a browser, tried by hand.)"""
    import re
    text = page_text()
    # 1. a boat of the player's own
    check("function boatTo(b, hex, i)" in text and "if (i.kind === 'patrol' && i.hex)" in text and "label: 'PATROL'" in text and "if (/^submarine:/.test(o.unit) && o.order.kind === 'station' && o.order.hex) boatTo(boatOf(o.unit), o.order.hex, i);" in text
          and "sub: 2.4 })[m.kind]" in text and "e.order.kind === 'station' && e.order.hex) signed[e.unit]" in text and "stationMark(cpx(s), u, open ? '' : boatName(b), open || !!signed[h]);" in text,
          "a patrol is drawn with the plans (its waters, each boat to her station, the staff's station orders), and every boat's station and a signed station order are drawn always")
    check("function cardBoat(t)" in text and "boat: cardBoat, subreport: cardSubReport, waters: cardWaters" in text and "tile('own', 'submarine', true, 0.15)" in text
          and "kind === 'submarine') { g.beginPath(); g.ellipse(" in text and "{ kind: 'boat', boat: b }" in text and "kind === 'submarine') { found = M.boats.filter(" in text,
          "a boat of the player's own has a piece of her own (a hull on the side's own rectangle) and a card, reached by touching the piece, stepping the pieces at her hex and a link to her")
    card = cut_function(text, "function cardBoat(t)")
    rows = ["['Class',", "['Where',", "['Her station',", "['Salvoes left',", "['Doing',", "['Condition',", "['Held down',", "['In whose hands', whose]"]
    at = [card.find(r) for r in rows]
    check(all(a >= 0 for a in at) and at == sorted(at), "her card says, in order: class, where, her station, salvoes left, what she is doing, sound or damaged, held down, in whose hands")
    cls = run_in_node(cut_function(text, "function cleanName(s)") + "\n" + cut_function(text, "function shipClass(c)")
                      + "\nfunction main(x) { return shipClass(x); }",
                      "I-168 to I-175, fleet submarines built 1934 on (the Technical Mission's block); the Japanese type code is not stated by the rows")
    check("['Class', shipClass(b.class)]" in card and cls == "I-168 to I-175",
          f"her class is shown as a ship's is, by the page's own short form of the class file's name ({cls})")
    check("'The staff\u2019s, under '" in card and "handsHeld(held)" in card and "'Free'" in card and "placeLink(b.place)" in card and "placeLink(b.station)" in card,
          "in whose hands is the staff's under the order named (linked to its paper), the player's as every held unit says it, or free; where she is and her station are places, linked, with the hex in brackets")
    check("'GIVE A DIRECT ORDER'" in card and "openPaper('boat', { unit: h, name: boatName(b), hold: { submarine: n }" in card
          and "'KEEP THIS BOAT OUT OF THE STAFF\\'S PLANS'" in card and "act('hold', { submarine: n }" in card and "'RETURN IT TO THE STAFF'" in card and "act('release', { submarine: n }, RETURNED" in card,
          "her card offers the direct order through the one order paper, keeping her out of the staff's plans, and returning her, as a force's card does")
    check("function boatOrderable(b) { return (b.state === 'on station' || b.state === 'on passage') && !b.damaged; }" in text and "if (boatOrderable(b))" in card,
          "the order is offered for a boat on station or on passage and sound, which the engine takes, and not for one going home, sunk or gone home")
    controls = cut_function(text, "function boatControls(form, b)")
    check("kind: 'station', hex: [stationDraft.place.q, stationDraft.place.r]" in controls and "'Take station at '" in controls and "startStation();" in controls
          and "'CHOOSE AGAIN ON THE CHART'" in controls and "if (hh[5] !== 0) { slipSays('Touch open water.'); return; }" in text and "({ route: pickRoute, station: pickStation, area: pickArea, units: pickUnits }[picking] || pickMarch)(p, e)" in text,
          "the paper's order is a station, touched on the chart and drawn there (open water only), with the way to choose again")
    check(re.search(r"var INSIDE_KINDS = \{[^}]*\}", text) and "station" not in re.search(r"var INSIDE_KINDS = \{[^}]*\}", text).group(0) and "station: 'Station'" in text,
          "a station is not an order that acts inside a day: the paper says when it acts as every such order does")
    acts = run_in_node(text[text.index("  var ACTS_TONIGHT"):text.index("\n", text.index("  var ACTS_TONIGHT"))] + "\n" + text[text.index("  var INSIDE_KINDS"):text.index("\n", text.index("  var INSIDE_KINDS"))]
                       + "\nvar ORDER_LABEL = { station: 'Station' }; var clock = { at: 'dusk' };\n" + cut_function(text, "function labelOf(o)") + "\n" + cut_function(text, "function actsText(orders)")
                       + "\nfunction main(x) { const o = [{ unit: 'submarine:1', order: { kind: 'station', hex: [1, 1] } }]; const out = [actsText(o)]; clock = { at: '1200' }; out.push(actsText(o)); return out; }", None)
    check(acts == ["Acts at 1800, with tonight’s orders", "Acts at 1800, for the coming day"],
          f"a station order says it acts at 1800: with tonight's orders at dusk, for the coming day inside a day ({acts})")
    # 2. a report of a submarine
    check("function subMark(c, u, alpha)" in text and "M.subReports || []).forEach(function (r) { var v = placeOf(r.place); if (v) subMark(" in text
          and "ring(" not in cut_function(text, "function subMark(c, u, alpha)") and "tile('enemy', 'submarine', false, 0.15" in text and "'SUBMARINE REPORTED'" in text,
          "a report of a submarine is a mark of its own (a dashed diamond with a hull, fainter as it ages) and an unsure enemy tile, not a ship contact's ring, with its card")
    how = cut_function(text, "function howWeKnowBoat(into, nodes)")
    check("'Reported after a salvo on '" in how and "'Sighted from the air by '" in how and "'Sighted from the air.'" in how and "rep.hidden_causes" in how and "api('explain', { event: r.event })" in text,
          "a report's HOW WE KNOW says it came after a salvo on a ship, or was sighted from the air, from the events that made it (`explain` of the report's event)")
    # 3. the suspected waters
    check("red: true }, true, u)" in text and "(w.distance_hexes + 0.5) * hexMiles()" in text and "g.fillStyle = a.red ? 'rgba(163,33,26,0.07)'" in text and "'SUSPECTED WATERS'" in text
          and "'Told '" in text and "kind: 'waters', waters: w" in text,
          "suspected waters are drawn faintly (a fill and a dashed edge in the enemy's red, no boat), and have a card with what is believed, round where, how far and the day told")
    sit = run_in_node(cut_function(text, "function situationLine(line, part, over)") + "\nfunction dateOf(n) { return 'D' + (n + 1); }\nfunction noPoints(l) { return l; }\n"
                      + "function main(x) { return x.map(l => situationLine(l, 'SUBMARINES', false)); }", [
        "- Report of an enemy submarine: at (5,-1), made day 1, 1 pulse old [event 6]",
        "- Waters where enemy submarines are thought to work: within 3 hexes of (5,0), told on day 1: Placeholder words. [event 1]"])
    check(sit == ["- A submarine is reported at (5,-1), made D1, 1 pulse old", "- Waters where enemy submarines are suspected: within 3 hexes of (5,0), told D1: Placeholder words."],
          f"the situation says a report and the suspected waters in words, with the day as a date and no event number ({sit})")
    # 4. the patrol order
    ends = cut_function(text, "function ends(target)")
    check("if (target.kind === 'waters' && (M.boats || []).some(function (b) { return b.state !== 'sunk' && b.state !== 'home'; })) list.push(['Patrol these waters with submarines', { intent_kind: 'patrol', hex: [target.q, target.r], distance: 2 }, null]);" in ends,
          "\"Patrol these waters with submarines\" is among the orders on waters, and only where the side has a boat on the map or coming")
    check('id="o-dist" min="1" max="6" step="1"' in text and "function patrolDistance()" in text and "if (e[1].intent_kind === 'patrol') args.distance = patrolDistance();" in text
          and "e.target.id === 'o-dist'" in text and "function showPatrol()" in text and "round(d)" in text,
          "the distance is a small whole-number control (1 to 6 hexes, said in miles) that asks the staff again when it changes")
    check("patrolStations = w.stations || p.stations || null;" in text and "patrolStations.forEach(function (s) { var v = placeOf(s.hex); if (v) stationMark(cpx(v), u, cleanName(s.name || s.submarine), true); })" in text
          and "stationDraft = null; patrolStations = null; stationPicked = null;" in text and "pd + 0.5) * hexMiles()" in text,
          "while a patrol is drafted the waters and the stations the staff would give are drawn, each named, from the preview, and are cleared when the paper closes")
    check("if (top.kind === 'patrol') (pr.stations || []).forEach(" in text and "if (i.kind === 'patrol') (M.boats || []).filter(function (b) { return b.hands && b.hands.by === 'staff' && b.hands.intent === i.number" in text
          and "if (k === 'station')" in text and "case 'station': text('take station at ')" in text and "patrol: 'PATROL WITH SUBMARINES'" in text and "'Patrol the waters within '" in text,
          "a patrol signed is in the plan's paper as the tree shows any task, each boat under it with her station, in YOUR ORDERS and SIGNED and on the chart as an order")
    check('<label class="fl" for="o-dist">Patrol these waters,</label><input type="number" id="o-dist"' in text
          and "' hex' : ' hexes') + ' of ' + where + ' with submarines'" in text,
          "the patrol paper labels its distance as the deny order's choices are labelled (\"these waters\"), and the signed line says it: within 2 hexes of <place>, 1 hex for 1")
    # A link to a boat, a force, a base, a contact, a hex or any other `#see=` kind goes through see(); at a narrow width the stop
    # paper is a drawer over the chart, and a card opened from a link in it lay under the drawer, so the first click seemed to do nothing.
    check("function see(h) {" in text and "if (document.body.classList.contains('drawer-open')) setDrawer(false);\n    if (paper)" in text
          and "refTo(h, given) { var b = el('button'" in text and "see(h); }); return b; }" in text and "see('hex:' + q + ',' + r)" in text
          and "var m = /^#see=(.+)$/.exec(location.hash); if (m) see(decodeURIComponent(m[1]))" in text,
          "every link to a card (a boat, a force, a base, a contact, a hex) goes through see(), which shuts the narrow layout's drawer so that the card opened is in sight")
    # 5. the stop and its slips
    check('id="stop-submarine"' in text and "a submarine attacks us" in text and "submarine: 'We are attacked by a submarine', boat: 'We have lost a boat'" in text,
          "the fold WHAT STOPS THE CLOCK has the tick \"a submarine attacks us\", and the general headings say \"we\"")
    toldhead = cut_function(text, "function toldHead(t)")
    check("'We are torpedoed: '" in toldhead and "', by a submarine'" in toldhead and "' was fired on by a submarine'" in toldhead and "'Lost: '" in toldhead,
          "a slip says \"We are torpedoed: <ship>, by a submarine\" for a hit, that a ship was fired on by a submarine and where for a salvo that missed, and \"Lost: <boat>\" for a boat lost")
    check("var subT = submarineTold(subEv); lastTold = lastTold.concat(subT);" in text and "evening || subT.length)" in text and "lastTold = subT;" in text and "|| subT.length) {" in text
          and "lastTold = toldOf(evs, stopOn()).concat(submarineTold(evs));" in text and "if (lost.length && ticks.loss)" in text and "if (salvos.length && ticks.submarine)" in text,
          "the clock stops on a submarine's attack in the pulse, day and watched loops alike, by a stop of the table's own (a boat lost rides the stop for a loss), and sends the engine no kind of stop it does not have")
    check("stop_on: stopOn()" in text and "'submarine'" not in text[text.index("function stopOn()"):text.index("\n", text.index("function stopOn()"))],
          "the stops sent to the engine are still its own five: nothing of the table's is asked of it")
    # 6. the diary's and SINCE's words
    kinds = ["submarine_entered", "submarine_on_station", "submarine_left_for_home", "submarine_reached_home", "own_submarine_fired", "own_submarine_hunted", "submarine_hunted_by",
             "own_submarine_attacked_from_air", "attacked_submarine_from_air", "submarine_sunk", "salvo_from_submarine", "submarine_reported", "submarine_report_dropped", "suspected_waters_told"]
    sayevent = cut_function(text, "function sayEvent(e, linked)")
    check(all(f"k === '{k}'" in sayevent for k in kinds) and "claim from a submarine at " in sayevent,
          "the war diary and SINCE have words for each event of the submarines: " + ", ".join(kinds))
    check("submarine_steamed: 1, submarine_ordered_to_station: 1 };" in text and text.count("submarine_steamed: 1") == 2,
          "a boat's steaming and being ordered to her station are routine: not plotted, and folded in the diary")


def the_submarines_through_the_page(sim_cli, port, hold):
    """The page's own wording on real events (decision 0218, stage 3): a bridge on the table's copies of scenarios 128 and 129
    (`data/scenarios/table-submarines/`), each side's events and contacts read through `/call` as the page reads them, and the page's
    own functions (`sayEvent`, `submarineTold`, `toldHead`) run in node on them. The seeds: 6 (the boat fires on the carrier on the
    first morning and is hunted), 8 (it fires and misses), 13 (it fires and is sunk)."""
    print("-- submarines through the page's own wording: the table's copies of scenarios 128 and 129", flush=True)
    import re
    text = page_text()
    repo = os.path.dirname(HERE)
    base = os.path.join(repo, SUBMARINE_GAMES, "128_a_submarine_in_the_way.toml")
    with open(base, encoding="utf-8") as f:
        original = f.read()
    check('seed = 6' in original and 'distance = 3' in original, "the table's copy of scenario 128 has seed 6 and the waters the Allied side is told of")
    code = cut_function(text, "function cleanName(s)") + "\n" + cut_function(text, "function sayEvent(e, linked)") + "\n" \
        + cut_function(text, "function salvoHits(salvo, evs)") + "\n" + cut_function(text, "function submarineTold(evs)") + "\n" + cut_function(text, "function toldHead(t)") + "\n" \
        + cut_function(text, "function kindWords(k, n)") + "\n" + cut_function(text, "function orderWords(t)") + """
var config = { seat: 'allied' }; var ticks = { submarine: true, loss: true };
function whereIs(pl) { return '<' + pl.q + ',' + pl.r + '>'; } function dateOf(n) { return 'D' + (n + 1); } function round(n) { return n + ' hexes round'; }
function fig(x) { return x; } function nameOf(h) { return h; }
function main(evs) { const told = submarineTold(evs); return { lines: evs.map(e => sayEvent(e, false)), told: told.map(t => ({ thing: t.thing, head: toldHead(t), n: t.lines.length })) }; }
"""
    def play(seed, seat, scenario_text=None):
        body = (scenario_text or original).replace("seed = 6", f"seed = {seed}")
        with tempfile.TemporaryDirectory() as folder:
            path = os.path.join(folder, "game.toml")
            with open(path, "w", encoding="utf-8") as out:
                out.write(body.replace('"../../', '"' + os.path.join(repo, "data") + "/"))
            command = [sys.executable, os.path.join(HERE, "serve.py"), path, "--seat", seat, "--start", "1942-08-24", "--port", str(port), "--sim-cli", sim_cli]
            process = subprocess.Popen(command, stdout=subprocess.PIPE, text=True)
            try:
                line = process.stdout.readline()
                check(line.startswith("The table is at "), f"the bridge is up on seed {seed} for the {seat} seat")
                root = f"http://127.0.0.1:{port}"
                call = lambda tool, arguments=None: post(root + "/call", {"tool": tool, "arguments": arguments or {}})["ok"]
                call("end_day")
                return call("events", {"day": 1})["events"], call("list_contacts"), call("list_forces"), call
            finally:
                process.send_signal(signal.SIGTERM)
                process.wait(30)

    def words(events):
        return run_in_node(code, events)

    # seed 6, the Allied side: a hit
    events, contacts, forces, _ = play(6, "allied")
    check("submarines" not in forces and contacts.get("submarine_reports") and contacts.get("suspected_waters"),
          "the Allied side has no boat, holds a report of a submarine and the waters it is told of (and nothing of the enemy boat)")
    said = words(events)
    check(said["told"] == [{"thing": "submarine", "head": "We are torpedoed: ship:1, by a submarine", "n": 4}]
          or (len(said["told"]) == 1 and said["told"][0]["head"] == "We are torpedoed: ship:1, by a submarine"),
          f"a salvo that hit is the slip \"We are torpedoed: <ship>, by a submarine\", the ship's own events under it ({said['told']})")
    joined = " | ".join(said["lines"])
    check("Carrier, of Allied force, was fired on from a submarine at <5,0>" in joined and "A submarine is reported at <5,-1>" in joined and "Allied force hunted a submarine at <5,0>" in joined,
          f"the events are said as the staff would: fired on from a submarine, a submarine reported, the force's hunt ({joined[:700]})")
    # The kinds this game does not give, as the engine writes them (the Display of EventKind and SideEventKind in sim-core).
    own = lambda handle, name: [{"handle": handle, "name": name}]
    synthetic = [
        {"event_kind": "submarine_entered", "text": "submarine:1 came onto the map at (12,0)", "entities": own("submarine:1", "Placeholder submarine 1")},
        {"event_kind": "submarine_on_station", "text": "submarine:7 reached her station at (7,0)", "entities": own("submarine:7", "Placeholder submarine 7")},
        {"event_kind": "submarine_left_for_home", "text": "submarine:1 left for base:1, her home: she was damaged", "entities": own("submarine:1", "Placeholder submarine 1") + own("base:1", "Placeholder submarine base")},
        {"event_kind": "submarine_reached_home", "text": "submarine:1 reached base:1, her home, and left the map", "entities": own("submarine:1", "Placeholder submarine 1") + own("base:1", "Placeholder submarine base")},
        {"event_kind": "own_submarine_attacked_from_air", "text": "submarine:1 was attacked from the air at (5,0), damaged", "entities": own("submarine:1", "Placeholder submarine 1")},
        {"event_kind": "attacked_submarine_from_air", "text": "air_group:2 attacked a submarine at (5,0)", "entities": own("air_group:2", "VS-3")},
        {"event_kind": "submarine_report_dropped", "text": "Allied dropped its report of a submarine at (5,-1), grown too old", "entities": []},
        {"event_kind": "submarine_reported", "text": "Allied report of a submarine at (5,-1), replacing the report held", "entities": []},
        {"event_kind": "suspected_waters_told", "text": "Allied told on day 1 of waters where enemy submarines are suspected, 3 hexes round (5,0): Placeholder: words", "entities": []},
    ]
    said = words(synthetic)["lines"]
    check(said == ["Submarine 1 came onto the map at <12,0>.", "Submarine 7 is on station at <7,0>.", "Submarine 1 left for Submarine base, her home: she is damaged.",
                   "Submarine 1 reached Submarine base, her home.", "Submarine 1 was attacked from the air at <5,0> and is damaged.", "VS-3 attacked a submarine at <5,0>.",
                   "The report of a submarine at <5,-1> is dropped: it grew too old.", "A submarine is reported at <5,-1>, replacing the earlier report.",
                   "We are told of waters where enemy submarines are suspected, 3 hexes round <5,0>: Placeholder: words."],
          f"a boat on the map or on station, left for home, reached home, attacked from the air, our own air attack on one, a report dropped or replaced and waters told are said in the staff's words ({said})")
    check(not re.search(r"\b\w+:\d+\b", joined), "no line of them carries a handle")
    # seed 8, the Allied side: a miss
    events, _, _, _ = play(8, "allied")
    said = words(events)
    check(len(said["told"]) == 1 and said["told"][0]["head"] == "ship:1 was fired on by a submarine at (5,0)",
          f"a salvo that missed is a slip that one of ours was fired on by a submarine, and where ({said['told']})")
    # seed 13, the Japanese side: the boat lost
    events, contacts, forces, _ = play(13, "japanese")
    said = words(events)
    check("submarine_reports" not in contacts and "suspected_waters" not in contacts and forces["submarines"][0]["state"] == "sunk",
          "the Japanese side holds no report and no waters, and its boat is sunk")
    check([t["head"] for t in said["told"]] == ["Lost: submarine:1"], f"a boat lost is the slip \"Lost: <boat>\" ({said['told']})")
    joined = " | ".join(said["lines"])
    check("Submarine 1 fired 4 torpedoes at <5,0>, at what she took for a carrier" in joined and "A submarine reports 4 hits on a carrier at <5,0>" in joined
          and "was hunted at <5,0> and is damaged; she is held down until the afternoon of D1" in joined and "Submarine 1 was sunk" in joined,
          f"the boat's own events are said: fired, a claim, hunted, sunk ({joined[:700]})")
    # seed 6, the Japanese side: held down
    events, contacts, forces, call = play(6, "japanese")
    boat = forces["submarines"][0]
    check(boat["state"] == "on station" and boat["hands"]["by"] == "free" and boat["salvoes_left"] == 1 and boat["held_down_until"]["pulse"], f"a boat's card has what it reads: {boat['state']}, free, one salvo left, held down")


def the_patrol_through_the_page(sim_cli, port):
    """The patrol and a boat's order through the bridge, as the page makes the calls (decision 0218, stage 3): a preview of a patrol
    gives each boat its station; a hold and a station order are queued, listed by `queued` as the page reads SIGNED and taken back; a
    patrol approved is the staff's, and a boat is in its hands under it."""
    print("-- the patrol and a boat's order, as the page makes the calls", flush=True)
    repo = os.path.dirname(HERE)
    path = os.path.join(repo, SUBMARINE_GAMES, "129_the_patrol.toml")
    command = [sys.executable, os.path.join(HERE, "serve.py"), path, "--seat", "japanese", "--start", "1942-08-24", "--port", str(port), "--sim-cli", sim_cli]
    process = subprocess.Popen(command, stdout=subprocess.PIPE, text=True)
    try:
        check(process.stdout.readline().startswith("The table is at "), "the bridge is up on the table's copy of scenario 129, the Japanese seat")
        root = f"http://127.0.0.1:{port}"
        call = lambda tool, arguments=None: post(root + "/call", {"tool": tool, "arguments": arguments or {}})["ok"]
        forces = call("list_forces")["submarines"]
        check(len(forces) == 7 and all(b["hands"]["by"] == "free" for b in forces), "seven boats, each in no one's hands")
        preview = call("preview", {"command": "set_intent", "intent_kind": "patrol", "hex": [5, 0], "distance": 2})
        stations = preview["with_change"]["stations"]
        check(len(stations) == 7 and stations[0]["hex"]["q"] == 5 and stations[0]["hex"]["r"] == 0 and all(s["name"] and s["submarine"].startswith("submarine:") for s in stations),
              "a preview of a patrol gives each boat its station, by name, as the page draws and says them")
        order = call("issue_orders", {"orders": [{"unit": "submarine:1", "order": {"kind": "station", "hex": [7, 0]}}]})
        check(order["results"][0]["status"] == "queued", "a direct order gives a boat a station")
        queued = call("queued")["entries"]
        station = [e for e in queued if e.get("order", {}).get("kind") == "station"][0]
        check(station["unit"] == "submarine:1" and station["order"]["hex"] == [7, 0] and station["acts"]["at"] == "dusk",
              "SIGNED reads it from queued: the boat, the hex, acting at dusk")
        back = call("take_back", {"queue": station["place"]["queue"], "number": station["place"]["number"], "as_of": call("queued")["as_of"]})
        check(not call("queued")["entries"], f"it is taken back, and nothing of it is left queued ({back.get('summary', '')[:60]})")
        call("hold", {"submarine": 1})
        holds = call("command_state")["holds"]
        check(len(holds) == 1 and holds[0]["target"] == {"submarine": 1}, "a hold on a boat is listed with its target, so that her card and the staff's menu read it")
        entry = call("queued")
        hold = [e for e in entry["entries"] if e.get("tool") == "hold"][0]
        call("take_back", {"queue": hold["place"]["queue"], "number": hold["place"]["number"], "as_of": entry["as_of"]})
        check(not call("queued")["entries"] and not call("command_state")["holds"], "a hold on a boat is taken back as any entry is")
        preview = call("preview", {"command": "set_intent", "intent_kind": "patrol", "hex": [5, 0], "distance": 2})
        approved = call("approve", {"preview": preview["preview"]})
        check(approved["command"]["intent_kind"] == "patrol", "a patrol is approved as an order")
        proposed = call("propose", {"intent": 1})
        check(len(proposed.get("stations", [])) == 7 and proposed["stations"][0]["name"], "a plan that waits is proposed with its stations, which the plan's paper lists under the order, each boat by name")
        call("set_leave", {"leave": "prepare", "given": True})
        call("set_leave", {"leave": "launch", "given": True})
        call("end_day")
        boats = call("list_forces")["submarines"]
        check(all(b["hands"]["by"] == "staff" and b["hands"]["intent"] == 1 for b in boats), "each boat is then the staff's, under the order named")
    finally:
        process.send_signal(signal.SIGTERM)
        process.wait(30)


def a_refusal_through_the_page(bridge):
    """A refusal shown as NOT SENT, forced (decision 0221, stage 4). The engine refuses a malformed order in a real issue_orders
    call through the bridge; the page's own way from that answer to its words, from `signUnit` (the expression it uses for a
    refused result), `refusalWords` with its table of refusals and `paperLines`, which draws the line, is cut from the page's text
    and run in node on that answer. What is chosen: the real engine's refusal, the page's real functions, a stand-in for the
    document that only collects text; the paper itself in a browser is tried by hand."""
    print("-- a refusal said as NOT SENT: a malformed order through the page's own functions", flush=True)
    check(begin(bridge, "guadalcanal-39-days", "person", "engine") == {"ok": True}, "begun")
    person = Person(bridge.table)
    answer = person.call("issue_orders", {"orders": [{"unit": "task_force:1", "order": {"kind": "set_route", "waypoints": [[300, 300]]}},
                                                     {"unit": "task_force:77", "order": {"kind": "set_speed", "speed": "full"}}]})["ok"]
    results = answer["results"]
    check(answer["queued"] == 0 and [r["status"] for r in results] == ["refused", "refused"] and all(r.get("reason") for r in results), f"the engine refuses both malformed orders: {results}")
    text = page_text()
    import re
    expression = re.search(r"why: (refusalWords\(r \? .*? : 'refused'\))", text)
    check(expression is not None, "the page words a refused result with refusalWords from its reason")
    code = (text[text.index("  function cleanName"):text.index("  function sayIntent")] + text[text.index("  function orderWords"):text.index("  function nameOf(")]
            + text[text.index("  function commas(n)"):text.index("  function commas(n)") + 400].split("\n  }\n")[0] + "\n  }\n"
            + text[text.index("  var REFUSALS = ["):text.index("  // What the status line says of orders taken in")]
            + text[text.index("  function paperLines(lines)"):text.index("  function signUnit()")]
            + "\nfunction main(results) { const lines = results.map((r, i) => ({ ok: false, label: ['Course', 'Speed'][i], why: " + expression.group(1) + " })); paperLines(lines); return $('p-says').kids.map(k => k.textContent); }")
    said = run_in_node(code, results)
    check(said[0] == "Course: NOT SENT — Waypoint (300,300) is off the map." and said[1] == "Speed: NOT SENT — It is not one of yours.",
          f"each refused line says NOT SENT with the engine's reason in the table's words ({said})")
    check(post(bridge.table + "/new") == {"ok": True}, "the game is put away")


def no_points_in_play(bridge):
    """No points while the game is in play (the designer's standing rule; decision 0221, the ruling after stage 4). The real
    situation of the 39 days, which carries the objectives' worth and the levels of victory, is put through the page's own
    `situationLine` and `noPoints`, cut from its text and run in node, line by line as `situationDoc` reads it; nothing shown says
    "points". The page itself writes the word only in HOW IT ENDED (`readEnd`)."""
    print("-- no points in play: the situation of the 39 days through the page's own functions", flush=True)
    check(begin(bridge, "guadalcanal-39-days", "person", "engine") == {"ok": True}, "begun")
    person = Person(bridge.table)
    text = person.call("get_briefing", {"text": True})["ok"]["text"]
    import re
    check(re.search(r"\bpoints\b", text) and "Levels:" in text and "These are estimates from reports" in text,
          "the engine's situation carries the objectives' worth, the levels and the note on estimates")
    page = page_text()
    code = (page[page.index("  function noPoints(line)"):page.index("  function situationDoc(doc, text)")]
            + "\nfunction main(text) { let part = '', shown = []; text.split('\\n').forEach(function (line) { if (/^[A-Z][A-Z ]+$/.test(line)) { part = line; shown.push(line); return; } const l = situationLine(line, part, false); if (l != null) shown.push(l); }); return shown; }")
    shown = run_in_node(code, text)
    check(not any(re.search(r"\bpoints\b", l, re.I) for l in shown) and not any("Levels:" in l for l in shown),
          f"no line of the situation shown in play says points or the levels ({[l for l in shown if 'point' in l.lower()][:3]})")
    check(any("Objective: " in l for l in shown) and any("What the enemy is after:" in l for l in shown),
          "each objective, and what the enemy is after, is still said in words")
    check(not any("These are estimates from reports" in l for l in shown), "the note on how estimates work is left out")
    check("line = situationLine(line, part, M.over); if (line == null) return;" in page,
          "the situation paper draws each line through situationLine, which keeps the worth for the game's end")
    end = page[page.index("  function readEnd"):]
    end = end[:end.index("\n  }\n") + 4]
    literals = [m.group(0) for m in re.finditer(r"'[^'\n]*\b[Pp]oints\b[^'\n]*'", page)]
    check(literals and all(l in end for l in literals), f"the page writes the word points only in HOW IT ENDED ({literals})")
    check(post(bridge.table + "/new") == {"ok": True}, "the game is put away")


def queue_through_the_bridge(bridge):
    """The two tools SIGNED rests on, as the page calls them: queued lists what was signed, with a unit's hold going with
    its order, and take_back withdraws one entry and what goes with it, refused with the token out of date."""
    print("-- queued and take_back, as the page calls them: the Eastern Solomons over five days, the person Allied", flush=True)
    check(begin(bridge, "eastern-solomons-five-days", "person", "engine") == {"ok": True}, "begun")
    person = Person(bridge.table)
    nothing = person.call("queued")["ok"]
    check(nothing["entries"] == [] and nothing["as_of"], "with nothing signed, queued lists no entry")
    person.call("hold", {"task_force": 1})
    person.call("issue_orders", {"orders": [{"unit": "task_force:1", "order": {"kind": "set_speed", "speed": "full"}}]})
    person.call("set_leave", {"leave": "launch", "given": True})
    listed = person.call("queued")["ok"]
    by = {(e["place"]["queue"], e["place"]["number"]): e for e in listed["entries"]}
    order = [e for e in listed["entries"] if e["what"] == "order"][0]
    hold = [e for e in listed["entries"] if e.get("tool") == "hold"][0]
    check(len(listed["entries"]) == 3 and hold["rests_on"] == [order["place"]] and hold["place"] in order["goes_with"],
          "queued lists the order, the hold that rests on it (which goes with it) and the leave")
    check("refused" in person.raw("take_back", {"queue": "dusk", "number": 1, "as_of": "not this"}), "a take back with an out of date token is refused")
    taken = person.call("take_back", {"queue": order["place"]["queue"], "number": order["place"]["number"], "as_of": listed["as_of"]})["ok"]
    check(len(taken["taken_back"]) == 2 and [e["tool"] for e in taken["queued"]] == ["set_leave"],
          "take_back withdraws the order and the hold that goes with it, and lists what is left")
    again = person.call("take_back", {"queue": "commands", "number": 1, "as_of": taken["as_of"]})["ok"]
    check(again["queued"] == [] and person.call("queued")["ok"]["entries"] == [], "and the leave is taken back too: nothing is queued")
    # A unit's order refused by the engine after the hold the paper sends first at dusk: the hold is taken back, nothing is left queued.
    person.call("hold", {"task_force": 1})
    refused = person.call("issue_orders", {"orders": [{"unit": "task_force:1", "order": {"kind": "join", "into": "task_force:99"}}]})["ok"]
    check(refused["results"][0]["status"] == "refused", "an order the engine refuses leaves the hold sent before it queued")
    queued = person.call("queued")["ok"]
    hold = [e for e in queued["entries"] if e.get("command", {}).get("kind") == "hold" and e["command"].get("task_force") == 1]
    check(len(hold) == 1, "the page finds that hold in queued, as a command of kind hold naming the force")
    person.call("take_back", {"queue": hold[0]["place"]["queue"], "number": hold[0]["place"]["number"], "as_of": queued["as_of"]})
    check(person.call("queued")["ok"]["entries"] == [], "and takes it back: nothing of the refused order is left queued")
    check(post(bridge.table + "/new") == {"ok": True}, "the game is put away")


FOLLOWED_GAMES = "data/scenarios/a-force-followed/"


def follow_code(text):
    """The page's own functions for an order against an enemy force (decision 0220) and the few of the page's they use, with stubs for
    what draws, run in node: the card's two orders, the order's paper, the rings, the slips and the stops."""
    helpers = "\n".join(cut_function(text, h) for h in ("function round(n)", "function pulsesOld(n)", "function kv(body, rows)", "function hexWords(pl)"))
    block = "\n".join(cut_function(text, h) for h in ("function heldContact(n)", "function destroyOrderWords(i)", "function followPaper(i)", "function followRings(st)",
                                                      "function noticesOfTold(told, day)", "function noticesOfReport(rep, day)", "function refusalsAtDusk(evs)", "function noticeSlips(box)", "function followOffer(c)", "function ends(target)"))
    stops = "\n".join(cut_function(text, h) for h in ("function stopOn()", "function noticeStops()"))
    tick_line = [line for line in text.split("\n") if line.strip().startswith("var TICK_DEFAULT")][0]
    notice_line = [line for line in text.split("\n") if line.strip().startswith("var NOTICE_STOPS")][0]
    return """
Object.defineProperty(Node.prototype, 'nodeType', { get() { return this.tag === '#text' ? 3 : 1; } });
Node.prototype.addEventListener = function (k, f) { (this.listeners = this.listeners || {})[k] = f; };
var WATCH = null, calls = [], placed = [], read = [], lastNotices = [], ticks = {}, GIVEN_ON = {}, REFUSED_SEEN = {};
function whereIs(pl) { return '<' + pl.q + ',' + pl.r + '>'; }
function num(h) { return parseInt(String(h).split(':')[1], 10); }
function placeLink(pl) { placed.push([pl.q, pl.r]); const s = el('span', ''); s.appendChild(el('button', 'ref', '<' + pl.q + ',' + pl.r + '>')); return s; }
function act(tool, args, done, home) { calls.push([tool, args]); return Promise.resolve(true); }
function readPlan(n) { read.push(n); }
var opened = []; function openPaper(kind, o) { opened.push([kind, o]); } function placeOf(pl) { return { x: pl.q, z: pl.r }; }
function slip(from, stamp, title, body, decide, into) { const a = el('article', 'slip'); a.appendChild(el('span', 'from', from)); (into || { appendChild() {} }).appendChild(a); return a; }
function rich(tag, cls, text) { return el(tag, cls, text); }
""" + helpers + "\n" + tick_line + "\n" + notice_line + "\n" + block + "\n" + stops + """
function all(node, f) { f(node); (node.kids || []).forEach(k => all(k, f)); }
function buttons(node) { const out = []; all(node, n => { if (n.tag === 'button') out.push(n); }); return out; }
function click(b) { b.listeners.click(); }
function shown(i) { const p = followPaper(i); return p ? p.textContent : null; }
function main(x) {
  M.contacts = x.contacts; M.state = x.state; const out = {};
  // the card's two orders
  const offer = followOffer(x.contacts[0]), bs = buttons(offer);
  out.offered = bs.map(b => b.textContent); out.pressed = bs.map(b => b.attrs['aria-pressed'] === undefined ? null : b.attrs['aria-pressed']);
  out.offerText = offer.textContent; out.disabledAfter = [];
  const destroy = bs.filter(b => b.textContent === 'DESTROY THIS FORCE')[0], shadow = bs.filter(b => b.textContent === 'SHADOW IT')[0];
  // Each button opens the paper (stage 6); what is signed with nothing set on it is the order its entry holds, which the staff reads and the page approves: the call as the card once made it.
  const sent = o => calls.push(['set_intent', ends(o[1].target)[o[1].first][1]]);
  click(destroy); out.opened = [JSON.parse(JSON.stringify(opened[0][1]))]; sent(opened[0]); out.afterDestroy = JSON.parse(JSON.stringify(calls));
  click(shadow); out.opened.push(JSON.parse(JSON.stringify(opened[1][1]))); sent(opened[1]); out.afterShadow = JSON.parse(JSON.stringify(calls));
  // the paper, the rings, the words
  out.papers = x.papers.map(i => shown(i)); out.placed = placed.slice();
  out.rings = x.states.map(s => followRings(s));
  out.words = x.papers.map(i => destroyOrderWords(i));
  out.told = x.told.map(t => noticesOfTold(t[0], t[1])); out.report = x.reports.map(r => noticesOfReport(r[0], r[1]));
  const box = el('div', ''); lastNotices = x.slips; noticeSlips(box); out.slips = box.kids.map(k => k.textContent);
  // an order given inside a day on a report, refused at the next dusk where the report was dropped
  GIVEN_ON['1'] = { place: x.contacts[0].place, distance: 2, search_only: false }; GIVEN_ON['4'] = { place: x.contacts[0].place, distance: 4, search_only: true };
  out.refusals = refusalsAtDusk(x.events); out.again = refusalsAtDusk(x.events);
  lastNotices = out.refusals; const rbox = el('div', ''); noticeSlips(rbox); out.refusalSlips = rbox.kids.map(k => k.textContent);
  lastNotices = x.slips;
  out.ticks = {};
  Object.keys(TICK_DEFAULT).forEach(k => { ticks[k] = TICK_DEFAULT[k]; }); out.defaultStops = noticeStops(); out.allStops = stopOn();
  ticks.contact_lost = false; out.untickedLost = noticeStops(); out.untickedAll = stopOn(); ticks.contact_lost = true;
  ticks.follows_other_sort = false; ticks.force_not_found = false; out.onlyLost = noticeStops();
  return out;
}
"""


REFUSAL_EVENTS = [
    {"day": 2, "event_kind": "command_refused", "number": 5, "pulse": None, "entities": [],
     "text": "Allied the commander's command refused (contact 1 is not held: the commander's picture holds no contact of that number): set intent:1 to destroy the force of contact 1, within 2 hexes"},
    {"day": 2, "event_kind": "command_refused", "number": 6, "pulse": None, "entities": [],
     "text": "Allied the commander's command refused (contact 4 is not held: the commander's picture holds no contact of that number): set intent:2 to shadow the force of contact 4, within 4 hexes"},
    {"day": 2, "event_kind": "command_refused", "number": 7, "pulse": None, "entities": [], "text": "Allied the commander's command refused (set_leave twice): set leave prepare"},
    {"day": 2, "event_kind": "command_taken", "number": 8, "pulse": None, "entities": [], "text": "Allied the commander's command taken: set intent:3 to destroy the force of contact 2, within 2 hexes"},
]


def follow_place(q, r):
    return {"lat": None, "lon": None, "name": None, "q": q, "r": r}


def follow_intent(contact, hex_, ships, taken_for, age, reported, takings=(), lost=False, last=None, search_only=False, carrier=False, distance=2, in_force=True):
    place = follow_place(*hex_)
    last = last or (hex_, reported["day"])
    return {"number": 1, "kind": "destroy_force", "in_force": in_force, "contact": contact, "distance": distance, "search_only": search_only,
            "following": {"contact": contact, "held": not lost, "place": place, "hex": list(hex_), "ships": ships, "taken_for": taken_for, "carrier": carrier, "age_pulses": age,
                          "reported": reported, "takings": list(takings), "lost": lost, "last_place": follow_place(*last[0]), "last_day": last[1], "distance": distance,
                          "search_only": search_only, "ring": {"place": place, "hex": list(hex_), "distance": distance, "dashed": lost}, "text": []}}


def a_force_ordered(report_sample=None):
    """The page's statements 1 to 14 (decision 0220, "The page's check"): an order against an enemy force, by the page's text and by its own
    functions run in node on answers of the tools' shapes. Statement 15 is the bridge, below."""
    import re
    text = page_text()
    held = {"contact": {"handle": "contact:1", "name": None}, "place": follow_place(8, 0), "ship_count": 2, "taken_for": "cruiser", "age_pulses": 0}
    taking = {"day": 3, "taken_from": 1, "contact": 2, "other_sort": False, "place": follow_place(14, 0), "ships": 2, "taken_for": "cruiser", "carrier": False}
    to_carrier = {"day": 5, "taken_from": 2, "contact": 3, "other_sort": True, "place": follow_place(9, 0), "ships": 3, "taken_for": "carrier", "carrier": True, "was_carrier": False}
    from_carrier = {"day": 6, "taken_from": 3, "contact": 4, "other_sort": True, "place": follow_place(10, 0), "ships": 2, "taken_for": "cruiser", "carrier": False, "was_carrier": True}
    followed = follow_intent(2, (14, 0), 2, "cruiser", 1, {"day": 3, "pulse": "morning"}, [taking])
    twice = follow_intent(4, (10, 0), 2, "cruiser", 1, {"day": 6, "pulse": "morning"}, [taking, to_carrier, from_carrier])
    carrier_now = follow_intent(2, (14, 0), 2, "carrier", 1, {"day": 3, "pulse": "morning"}, [taking], carrier=True)
    lost = follow_intent(3, (8, 0), 2, "cruiser", 7, {"day": 4, "pulse": "morning"}, [taking], lost=True)
    shadow = follow_intent(2, (14, 0), 2, "cruiser", 1, {"day": 3, "pulse": "morning"}, [taking], search_only=True)
    ended = follow_intent(3, (8, 0), 2, "cruiser", 7, {"day": 4, "pulse": "morning"}, [taking], in_force=False)
    ended["following"] = None
    papers = [followed, twice, carrier_now, lost, shadow, ended]
    states = [{"intents": [followed]}, {"intents": [follow_intent(2, (15, 1), 2, "cruiser", 1, {"day": 3, "pulse": "morning"}, [taking])]}, {"intents": [lost]}, {"intents": [ended]}, {"intents": []}]
    lost_words = "We have lost the force: it was last reported at (8,0) in the morning of day 4, and we are searching where it was."
    ended_words = "We have not found the force last reported at (8,0) in the morning of day 4: the order is ended."
    other_words = "We now take the force for a carrier force: we follow the force of 3 carriers last reported at (9,0) in the morning of day 4, where before we followed one that was not."
    told = [[[{"thing": "contact_lost", "events": [105], "words": [lost_words]}, {"thing": "force_not_found", "events": [110], "words": [ended_words]},
              {"thing": "follows_other_sort", "events": [90], "words": [other_words]}, {"thing": "contact", "events": [4]}], 6]]
    same_words = "We follow another report of the force: the force of 2 cruisers last reported at (8,0) in the morning of day 4."
    matters = [{"kind": "contact_lost", "history": [{"day": 6, "why": 102}], "words": lost_words}, {"kind": "force_not_found", "history": [{"day": 7, "why": 109}], "words": ended_words},
               {"kind": "follows", "history": [{"day": 5, "why": 85}], "words": other_words}]
    same_sort = [{"kind": "follows", "history": [{"day": 5, "why": 85}], "words": same_words}]
    reports = [[{"matters": matters}, 6], [{"matters": matters}, 7], [{"matters": matters}, 5], [{"matters": same_sort}, 5]]
    slips = [{"thing": "contact_lost", "day": 6, "words": lost_words}, {"thing": "force_not_found", "day": 7, "words": ended_words}, {"thing": "follows_other_sort", "day": 5, "words": other_words}]
    said = run_in_node(follow_code(text), {"events": REFUSAL_EVENTS, "contacts": [held], "state": states[0], "papers": papers, "states": states, "told": told, "reports": reports, "slips": slips})
    # 1. where it is
    check(said["offered"] == ["DESTROY THIS FORCE", "SHADOW IT"],
          f"the card of a held contact has DESTROY THIS FORCE and SHADOW IT and no choice of the distance beside them, which is chosen in the paper (stage 6) ({said['offered']})")
    check(said["opened"][0]["first"] == 0 and said["opened"][1]["first"] == 1 and all(o["target"]["kind"] == "contact" and o["target"]["name"] == "the enemy force" and (o["target"]["q"], o["target"]["r"]) == (8, 0) and o["target"]["contact"]["contact"]["handle"] == "contact:1" for o in said["opened"]),
          f"each button opens the paper of the contact, the first for destroy and the second for shadow ({said['opened']})")
    check("function followDistance() { return $('o-follow-4').checked ? 4 : 2; }" in text and "if (e[1].intent_kind === 'destroy_force') args.distance = followDistance();" in cut_function(text, "  function askPreview() {")
          and "$('o-follow-2').checked = true;" in cut_function(text, "  function openDraft(best, first) {"), "the distance chosen is 2 hexes until the player chooses 4 on the paper, and the staff is asked with the one chosen")
    wrapper = [line for line in text.split("\n") if "cardContact = function (t) { var r = c.apply" in line]
    check(len(wrapper) == 1 and wrapper[0].index("ordersHere(watersAt(t.contact.place))") < wrapper[0].index("insertBefore(followOffer(t.contact), kvs.nextSibling)")
          and "!WATCH && !M.over && !playing" in wrapper[0], "the two orders are put above the orders on the contact's waters, under the facts of the contact")
    check(text.count("followOffer(") == 2 and [line for line in text.split("\n") if "followOffer(t.contact)" in line] == wrapper,
          "no other card offers them: the call is in the card of a held contact alone, and not in the card of a contact no longer held, a place, a force or a base")
    # 2. what is sent
    check(said["afterDestroy"] == [["set_intent", {"intent_kind": "destroy_force", "contact": 1, "distance": 2, "search_only": False}]],
          f"DESTROY THIS FORCE's order, signed with nothing set on the paper, is one order, destroy a force, with the contact's number, 2 hexes and search only off ({said['afterDestroy']})")
    check(said["afterShadow"][1:] == [["set_intent", {"intent_kind": "destroy_force", "contact": 1, "distance": 2, "search_only": True}]],
          f"SHADOW IT's the same with search only on, at 2 hexes until 4 is chosen on the paper ({said['afterShadow'][1:]})")
    check(all("hex" not in c[1] for c in said["afterShadow"]), "neither sends a hex")
    offer_src = cut_function(text, "function followOffer(c)")
    check("act(" not in offer_src and "api(" not in offer_src and "approve" not in offer_src and "preview" not in offer_src and offer_src.count("openPaper('staff'") == 1, "the card makes no call: it opens the paper, which the staff reads and the one approve signs (stage 6)")
    # 3. at any hour
    check("clock" not in offer_src and "dusk" not in offer_src and "acts" not in offer_src.lower(), "both are shown at every stop, with no test of the hour")
    check(text.count("contact: c.contact, distance: c.distance, search_only: c.search_only") == 2, "an order signed is said, with the force it names, in SIGNED and in the orders, with the hour the staff acts on it")
    check("say('signed', done" in text and "function actsWords(e)" in text and "return clock.at === 'dusk' ? ACTS_TONIGHT : a.at === 'pulse' ? ACTS_NOW : ACTS_DUSK;" in text,
          "an order signed inside a day is drawn at once with the hour the staff acts on it, as the other orders are")
    check(said["words"][0] == "Destroy the enemy force reported at <14,0>, within 80 miles" and said["words"][4].startswith("Shadow the enemy force"),
          f"an order is said by the force's report ({said['words'][0]})")
    # 4. the paper names the force by its report
    paper = said["papers"][0]
    check(all(w in paper for w in ("Reported", "2 ships", "Taken for", "cruiser", "Where", "Report 1 pulse old")), f"the paper says what it follows now in the words of the card: {paper!r}")
    check(not re.search(r"\w+:\d+|\bcontact\b|\bintent\b", paper) and [14, 0] in said["placed"] and "placeLink(f.place)" in cut_function(text, "function followPaper(i)"),
          "it gives no contact number and no handle, and the place is a link made by the function the cards use")
    # 5. each taking, in order
    twice_text = said["papers"][1]
    days = [int(d) for d in re.findall(r"Day (\d+):", twice_text)]
    check(days == [3, 5, 6] and said["papers"][0].count("Day ") == 1, f"each taking is a line with its day, the earliest first ({days}), and a refresh adds none")
    check("Day 5: we now take the force for a carrier force; before, for one that was not, 3 ships taken for carrier" in twice_text
          and "Day 6: we no longer take the force for a carrier force; we now take it for cruiser, 2 ships taken for cruiser" in twice_text,
          "a taking of the other sort says what it is now taken for and what it was")
    # 6. a kind that changes
    check("Taken for" in said["papers"][2] and "carrier" in said["papers"][2].split("Taken for")[1][:12] and said["papers"][2].count("Day ") == said["papers"][0].count("Day "),
          "a kind that changes changes the words taken for on the paper and adds no line")
    check(said["report"][3] == [] and all("another report" not in s["words"] for r in said["report"] for s in r),
          "and no slip: a taking of the same sort is none")
    check("'Taken for'" in cut_function(text, "function cardContact(t)"), "the card of the contact says taken for as the contact is now taken")
    # 7. lost, and search only
    lost_text = said["papers"][3]
    check("We have lost the force. It was last reported at <8,0> on day 4; we are searching there." in lost_text and [8, 0] in said["placed"], f"a lost order's paper says the force is lost and where it was last reported, with the day ({lost_text!r})")
    check(not re.search(r"strike|carrier", said["papers"][4], re.I) and "only search" in said["papers"][4], f"a search-only order's paper lists no strike and no carrier force ({said['papers'][4]!r})")
    check(said["papers"][5] is None, "an order that is ended has no paper of what it follows")
    # 8. the chart
    check(said["rings"][0] == [{"hex": [14, 0], "distance": 2, "dashed": False, "order": 1, "label": "DESTROY"}], f"the order's waters are round the place of the report it follows ({said['rings'][0]})")
    check(said["rings"][1][0]["hex"] == [15, 1] and said["rings"][2][0]["hex"] == [8, 0] and said["rings"][2][0]["dashed"] is True,
          "the ring moves when the answer's place moves, and a lost order's is dashed round the last place")
    check(said["rings"][3] == [] and said["rings"][4] == [], "an order ended or withdrawn draws none")
    ring_src = cut_function(text, "function followRings(st)")
    check("i.following.ring" in ring_src and "Math" not in ring_src and "+" not in ring_src.replace("function", ""), "the ring is drawn from the order as the tool gives it: the page works no centre of its own")
    check("followRings(M.state).forEach(function (r) { var h = hexAt[r.hex[0] + ',' + r.hex[1]];" in text and "WATCH" not in [l for l in text.split("\n") if "followRings(M.state)" in l][0], "drawn for the seat watched as for the seat playing")
    # 9. the slips
    check(said["told"][0][0]["words"] == lost_words and said["told"][0][1]["words"] == ended_words and said["told"][0][2]["words"] == other_words and len(said["told"][0]) == 3,
          "each of the three notices that may stop the clock is a slip, in the staff's words as the tool gives them, and the other things told are not")
    check(all(s.startswith("FROM STAFF") for s in said["slips"]) and said["slips"][0].endswith(lost_words) and all(w in " ".join(said["slips"]) for w in ("We have lost the force", "We have not found the force", "We now take the force for a carrier force")),
          f"the slips are the staff's, as we ({said['slips'][0][:60]})")
    check(all("last reported at" in w for w in (lost_words, ended_words, other_words)), "each names the force as the paper does, by its report")
    # 9b. an order given inside a day on a report dropped by the dusk: refused there, and a slip from the staff at the dusk
    refused = said["refusals"]
    check(len(refused) == 2 and said["again"] == [] and said["refusalSlips"][0].startswith("FROM STAFF \u00b7 DAY 1"),
          f"a command refused as a contact not held is a slip, each once, and no other refusal or taking is ({said['refusalSlips']})")
    check(refused[0]["words"] == "We could not take up the order: destroy the enemy force reported at <8,0>, within 80 miles. We no longer hold the report of the force."
          and refused[1]["words"] == "We could not take up the order: shadow the enemy force reported at <8,0>, within 160 miles. We no longer hold the report of the force.",
          f"it names the force by the report the order was given on, as the paper does, and says we no longer hold it ({refused[0]['words']})")
    check(not re.search(r"\w+:\d+|\bcontact\b|\bintent\b|\d+ (hex|point)", " ".join(r["words"] for r in refused)) and re.search(r"\bWe\b", refused[0]["words"]),
          "it gives no number as a handle, no intent and no hex count, and the staff speaks as we")
    check("if (r.clock.at === '0600') lastNotices = lastNotices.concat(await duskRefusals(r.clock.day))" in text and "duskRefusals(M.day)" in text and "GIVEN_ON[ge[1].contact] = { place: draft.contact.place, distance: followDistance()" in text, "the page reads the dusk's refusal where the clock reaches the dusk, by a pulse or by a day, and keeps the report an order was given on")
    # 10. the stops
    for stop, words in (("follows_other_sort", "a carrier where there was none, or none where there was one"), ("contact_lost", "a force lost"), ("force_not_found", "an order against a force ended")):
        check(f'<label class="notice"><input type="checkbox" id="stop-{stop}"> {words}</label>' in text, f"the panel has the stop {stop}: {words}")
    check(said["defaultStops"] == ["follows_other_sort", "contact_lost", "force_not_found"] and said["untickedLost"] == ["follows_other_sort", "force_not_found"] and said["onlyLost"] == ["contact_lost"]
          and "force_not_found" in said["allStops"] and "contact_lost" not in said["untickedAll"], "each is ticked unless unticked; a call asks for the ones ticked and no other")
    check("api('run', { days: 1, stop_on: noticeStops() })" in text and "api('advance', { pulses: 1, stop_on: stopOn() })" in text, "the calls of time from the page send the stops ticked")
    check([r[0]["thing"] for r in said["report"][:3]] == ["contact_lost", "force_not_found", "follows_other_sort"] and [len(r) for r in said["report"]] == [1, 1, 1, 0],
          "the watcher's slips are read from the report, each on the day it was told, a taking of the same sort making none")
    # 11. nothing can serve it
    plan = cut_function(text, "function readPlan(root, focus, limitFocus)")
    check("t.nothing.push(x.r.worked || '')" in plan and "/cannot (meet|be met)/i.test(x.r.worked || '')" in plan and "destroy_force" not in plan,
          "where the staff says the order cannot be met, the paper says so in the staff's words as given, as a deny's paper does")
    # 12. words, 13. no points
    every = " ".join([p for p in said["papers"] if p] + said["slips"] + said["words"] + [said["offerText"]] + said["refusalSlips"])
    check("order" in every.lower() and not re.search(r"\bintents?\b", every, re.I), "the text drawn holds order and never intent")
    check("the enemy" in every and not re.search(r"\bhis\b", every), "it says the enemy and never his")
    check(re.search(r"\bWe\b", every) and all(re.search(r"\bwe\b", p, re.I) for p in (said["papers"][0], said["papers"][3], said["slips"][0])), "the staff speaks as we")
    check(not re.search(r"knots|\bfresh\b|steam|days (left|until|to go)|within the distance|where the force was|may have|same force because", every, re.I),
          "no sentence explains a rule, and no figure of a rule is given")
    check(not re.search(r"points|victory|margin|score", every + text[text.index("// ---- an order against an enemy force"):text.index("// ---- end of an order against an enemy force")], re.I), "no points and no result")
    # 14. a game watched
    check("!WATCH && !M.over && !playing && kvs" in text and "var following = followPaper(top);" in plan and "if (!WATCH)" not in plan.split("var following = followPaper(top);")[0].split("\n")[-1],
          "the paper, the ring and the slips are drawn for the seat watched; the buttons are not")
    check("noticesOfReport(await api('report'), day)" in text and "followPaper(" in plan, "the watcher's slips are read through the tool `report`, as the seat reads it")


def a_force_followed_through_a_bridge(sim_cli, port):
    """The page's statement 15: on the table's game of scenario 133's game A at the Allied seat (the frozen figures with the reports
    made exact, as the scenario's test has them), the page's own functions run in node on what the bridge answers."""
    import shutil
    print("-- an order against a force on a real game: the table's copy of scenario 133, game A", flush=True)
    repo = os.path.dirname(HERE)
    text = page_text()
    with open(os.path.join(repo, FOLLOWED_GAMES, "133_a_followed.toml"), encoding="utf-8") as f:
        original = f.read()
    with tempfile.TemporaryDirectory() as folder:
        reference = os.path.join(folder, "reference")
        os.makedirs(reference)
        frozen = os.path.join(repo, "data", "reference", "step1")
        for name in os.listdir(frozen):
            if not name.endswith(".md"):
                shutil.copy(os.path.join(frozen, name), os.path.join(reference, name))
        search = os.path.join(reference, "search.toml")
        with open(search, encoding="utf-8") as f:
            figures = f.read()
        for was, now in (('position_error_chance = "0.3"', 'position_error_chance = "0"'), ('count_over_chance = "0.2"', 'count_over_chance = "0"'), ('count_under_chance = "0.2"', 'count_under_chance = "0"')):
            check(figures.count(was) == 1, f"the figures have {was} once, to be made exact")
            figures = figures.replace(was, now)
        head, rows = figures.split("[kind_confusion.", 1)
        for block in ("[kind_confusion." + rows).split("[kind_confusion."):
            if "]" in block:
                kind = block.split("]")[0]
                head += f'[kind_confusion.{kind}]\n{kind} = "1"\n\n'
        with open(search, "w", encoding="utf-8") as f:
            f.write(head)
        # The game as the table plays it: the order is given by the page, so the scenario's own commands are left out.
        scenario = original[:original.index("# The Allied commander's commands")]
        scenario = scenario.replace('"../../reference/', '"' + reference + "/").replace('"../../map/', '"' + os.path.join(repo, "data", "map") + "/")
        path = os.path.join(folder, "game.toml")
        with open(path, "w", encoding="utf-8") as out:
            out.write(scenario)
        command = [sys.executable, os.path.join(HERE, "serve.py"), path, "--seat", "allied", "--start", "1942-08-24", "--port", str(port), "--sim-cli", sim_cli]
        process = subprocess.Popen(command, stdout=subprocess.PIPE, text=True)
        try:
            check(process.stdout.readline().startswith("The table is at "), "the bridge is up on the table's copy of scenario 133, game A, the Allied seat")
            root = f"http://127.0.0.1:{port}"
            call = lambda tool, arguments=None: post(root + "/call", {"tool": tool, "arguments": arguments or {}})["ok"]

            def played(contacts, state, papers=None):
                return run_in_node(follow_code(text), {"contacts": contacts, "state": state, "papers": papers or [], "states": [state], "told": [], "reports": [], "slips": []})

            contacts = call("list_contacts")["contacts"]
            at_start = [c for c in contacts if (c["place"]["q"], c["place"]["r"]) == (8, 0)]
            check(len(at_start) == 1, "on the first evening the Allied seat holds one contact, at (8,0)")
            first = played(at_start, {"intents": []})
            check(first["offered"][0] == "DESTROY THIS FORCE" and first["offered"][-1] == "SHADOW IT", f"on the first evening its card has both buttons ({first['offered']})")
            sent = first["afterDestroy"][0]
            check(sent[0] == "set_intent" and sent[1] == {"intent_kind": "destroy_force", "contact": 1, "distance": 2, "search_only": False}, "the order given at 2 hexes is the page's own call")
            answer = call(sent[0], sent[1])
            check(answer["status"] == "queued", f"the staff takes it in ({answer['summary']})")
            call("set_leave", {"leave": "prepare", "given": True})
            call("set_leave", {"leave": "launch", "given": True})
            stops = played(at_start, {"intents": []})["defaultStops"]
            check(stops == ["follows_other_sort", "contact_lost", "force_not_found"], "the three stops are ticked")
            runs = []
            for day in range(1, 8):
                runs.append(call("run", {"days": 1, "stop_on": stops}))
                if day not in (3, 6, 7):
                    continue
                state = call("command_state")
                order = [i for i in state["intents"] if i["kind"] == "destroy_force"][0]
                seen = played(at_start, state, [order])
                paper = seen["papers"][0]
                told = run_in_node(follow_code(text), {"contacts": at_start, "state": state, "papers": [order], "states": [state], "told": [[runs[-1].get("told", []), day]], "reports": [], "slips": []})
                if day == 3:
                    check("2 ships" in paper and "cruiser" in paper and paper.count("Day 3:") == 1 and paper.count("Day ") == 1 and [14, 0] in seen["placed"] and "Taken for" in paper,
                          f"after three days the paper says the force is followed at the place of (14,0), 2 ships, taken for cruisers, with one taking of day 3 ({paper!r})")
                    check(seen["rings"][0] == [{"hex": [14, 0], "distance": 2, "dashed": False, "order": 1, "label": "DESTROY"}], "and the chart's ring is round that place")
                if day == 6:
                    check("We have lost the force" in paper and [8, 0] in seen["placed"] and "day 4" in paper, f"after six days the paper says lost, with the place and the day ({paper!r})")
                    check(seen["rings"][0] == [{"hex": [8, 0], "distance": 2, "dashed": True, "order": 1, "label": "DESTROY"}], "the ring is dashed round the place of (8,0)")
                    check(len(told["told"][0]) == 1 and told["told"][0][0]["thing"] == "contact_lost" and told["told"][0][0]["words"].startswith("We have lost the force"), "and the slip of the loss was drawn, in the staff's words")
                if day == 7:
                    check(paper is None and seen["rings"][0] == [], "after seven days the order is ended, and no ring is drawn")
                    check(len(told["told"][0]) == 1 and told["told"][0][0]["thing"] == "force_not_found" and "the order is ended" in told["told"][0][0]["words"], "and its slip was drawn")
            check(all(r.get("stopped") != "told" and not r.get("told") for r in runs[:5]) and runs[5].get("stopped") == "told" and runs[6].get("told", [{}])[0].get("thing") == "force_not_found",
                  "run with the three stops ticked, the clock stopped for the loss and for the end and for nothing else of this order")
        finally:
            process.send_signal(signal.SIGTERM)
            process.wait(30)


def a_refusal_at_dusk_through_a_bridge(sim_cli, port):
    """The page's refusal slip on a real game: scenario 133's game B on the table's copy (the frozen figures with the reports made exact,
    a report dropped after 2 pulses and orders given inside a day), an order against contact 1 given at 0600 of day 1; the contact is
    dropped by the afternoon, and at the dusk the engine refuses the order. The page's own function runs in node on the day's events."""
    import shutil
    print("-- an order given inside a day on a report dropped by the dusk: the table's copy of scenario 133, game B", flush=True)
    repo = os.path.dirname(HERE)
    text = page_text()
    with open(os.path.join(repo, FOLLOWED_GAMES, "133_b_which_contact.toml"), encoding="utf-8") as f:
        original = f.read()
    with tempfile.TemporaryDirectory() as folder:
        reference = os.path.join(folder, "reference")
        os.makedirs(reference)
        frozen = os.path.join(repo, "data", "reference", "step1")
        for name in os.listdir(frozen):
            if not name.endswith(".md"):
                shutil.copy(os.path.join(frozen, name), os.path.join(reference, name))
        search = os.path.join(reference, "search.toml")
        with open(search, encoding="utf-8") as f:
            figures = f.read()
        for was, now in (('position_error_chance = "0.3"', 'position_error_chance = "0"'), ('count_over_chance = "0.2"', 'count_over_chance = "0"'), ('count_under_chance = "0.2"', 'count_under_chance = "0"'),
                         ("contact_drop_age_pulses = 5", "contact_drop_age_pulses = 2")):
            check(figures.count(was) == 1, f"the figures have {was} once, to be changed")
            figures = figures.replace(was, now)
        head, rows = figures.split("[kind_confusion.", 1)
        for block in ("[kind_confusion." + rows).split("[kind_confusion."):
            if "]" in block:
                kind = block.split("]")[0]
                head += f'[kind_confusion.{kind}]\n{kind} = "1"\n\n'
        with open(search, "w", encoding="utf-8") as out:
            out.write(head)
        scenario = original[:original.index("# The Allied commander's commands")]
        scenario = scenario.replace('"../../reference/', '"' + reference + "/").replace('"../../map/', '"' + os.path.join(repo, "data", "map") + "/")
        scenario = scenario.replace("days = 3", "days = 3\norders_inside_a_day = true", 1)
        path = os.path.join(folder, "game.toml")
        with open(path, "w", encoding="utf-8") as out:
            out.write(scenario)
        command = [sys.executable, os.path.join(HERE, "serve.py"), path, "--seat", "allied", "--start", "1942-08-24", "--port", str(port), "--sim-cli", sim_cli]
        process = subprocess.Popen(command, stdout=subprocess.PIPE, text=True)
        try:
            check(process.stdout.readline().startswith("The table is at "), "the bridge is up on the table's copy of scenario 133, game B, the Allied seat, with orders inside a day")
            call = lambda tool, arguments=None: post(f"http://127.0.0.1:{port}/call", {"tool": tool, "arguments": arguments or {}})["ok"]
            contacts = call("list_contacts")["contacts"]
            call("advance", {"pulses": 1})
            given = call("set_intent", {"intent_kind": "destroy_force", "contact": 1, "distance": 2, "search_only": False})
            check(given["status"] == "queued", f"inside the day the order is taken at once ({given['summary']})")
            said = None
            for _ in range(2):
                answer = call("advance", {"pulses": 1})
            check(answer["clock"]["at"] == "dusk" and call("list_contacts")["contacts"] == [], "by the dusk the report is dropped from the picture")
            answer = call("advance", {"pulses": 1})
            check(answer["clock"]["at"] == "0600" and answer["clock"]["day"] == 2, "the dusk is handed in, and the next day opens")
            events = call("events", {"day": answer["clock"]["day"]})["events"]
            said = run_in_node(follow_code(text), {"contacts": contacts, "state": {"intents": []}, "papers": [], "states": [], "told": [], "reports": [], "slips": [], "events": events})
            check([r["words"] for r in said["refusals"]] == ["We could not take up the order: destroy the enemy force reported at <2,0>, within 80 miles. We no longer hold the report of the force."],
                  f"the page's slip at the dusk, from the day's events as the tool gives them ({said['refusals']})")
            check(said["refusalSlips"][0].startswith("FROM STAFF") and said["again"] == [], "it is a slip from the staff, drawn once")
        finally:
            process.send_signal(signal.SIGTERM)
            process.wait(30)


def a_force_is_based_and_sent_to_the_yard_through_a_bridge(sim_cli, port):
    """The force card's two direct orders, base the force at a port and send it to the yard (the table's task, after decisions 0245 and 0219),
    on scenario 20a (an anchorage, a yard port, a bare anchorage and the enemy's): the page's text, then a game played with the calls the
    page makes, each order given and read back from the seat's own view."""
    print("-- a force based at a port and sent to the yard: scenario 20a, the Allied seat", flush=True)
    repo = os.path.dirname(HERE)
    text = page_text()
    # The paper. Nothing is chosen for him: no port ticked, no yard ticked; the list is by the sea's distance, each port with its miles; the
    # yard is asked of the tool (`measure`) and drawn only where the engine accepts it; the orders are the engine's two kinds.
    check('id="f-base"' in text and 'id="f-basefrom"' in text and 'id="f-yard"' in text and "Base the force at a port" in text and "Send to the yard" in text
          and "<legend>BASE THE FORCE AT</legend>" in text, "the force's paper has Base the force at a port and Send to the yard, the first with its list of ports")
    check("c.name = 'homeport'; c.value = num(r.b.base.handle); c.checked = false" in text and "$('f-base').checked = false" in text and "$('f-yard').checked = false" in text,
          "no port and no yard is ticked when the paper opens: nothing is chosen for him")
    check("question: 'sea_route', from: h, to: b.base.handle" in text and "question: 'yard', task_force: h" in text and "y.order === 'accepted'" in text,
          "the ports are ordered by what `measure` says of the way by sea, and the yard is offered where `measure` says the engine accepts it")
    check("port_size" not in cut_function(text, "  function setupBaseAndYard(fhere) {"), "the list of bases to base a force at asks for no port size: the engine asks only that the base be the side's")
    check("kind: 'set_home_port', base: +port.value" in text and "kind: 'send_to_yard'" in text and "case 'set_home_port'" in text and "case 'send_to_yard'" in text,
          "the paper sends the engine's two kinds, and an order in force of either is read in words")
    check("'Based at'" in text and "hp.handle" in text, "the force's card gives its present base")
    for name in ("setupBaseAndYard", "forceCosts"):
        check(text.count("function " + name + "(") == 1, f"the helper {name} is named once among the page's functions")
    check(len(re.findall(r"\bfunction (setupBaseAndYard|forceCosts)\b", text)) == 2 and not re.search(r"\bvar (setupBaseAndYard|forceCosts)\b", text),
          "neither new helper is also a variable of the page")
    # The game.
    command = [sys.executable, os.path.join(HERE, "serve.py"), os.path.join(repo, "data", "scenarios", "20a_ship_repair.toml"), "--seat", "allied", "--port", str(port), "--sim-cli", sim_cli]
    process = subprocess.Popen(command, stdout=subprocess.PIPE, text=True)
    try:
        check(process.stdout.readline().startswith("The table is at "), "the bridge is up on scenario 20a, the Allied seat")
        call = lambda tool, arguments=None: post(f"http://127.0.0.1:{port}/call", {"tool": tool, "arguments": arguments or {}})["ok"]
        ports = call("list_bases")["bases"]
        check([b["base"]["handle"] for b in ports] == ["base:1", "base:2", "base:3"], "the side's three bases are listed by the bases tool, the enemy's not among them")
        check(call("get_entity", {"handle": "task_force:1"})["entity"]["home_port"] is None, "the force's present base is told by get_entity: none yet")
        miles = {b["base"]["handle"]: call("measure", {"question": "sea_route", "from": "task_force:1", "to": b["base"]["handle"]})["distance_nm"] for b in ports}
        check(miles == {"base:1": 0, "base:2": 160, "base:3": 160}, f"the way by sea from Repair force 1 to each port, from measure ({miles})")
        yard_here = call("measure", {"question": "yard", "task_force": "task_force:1"})
        yard_port = call("measure", {"question": "yard", "task_force": "task_force:2"})
        check(yard_here["order"] == "refused" and yard_port["order"] == "accepted", "the yard is refused for a force at a base with no yard and accepted for one at the yard port: the second only is offered")
        check(yard_port["days_away"] == 34 and yard_port["return_day"] == 35 and yard_port["passage_days"] == 4
              and sorted((s["ship"]["handle"], s["days_of_repair"]) for s in yard_port["ships"]) == [("ship:3", 30), ("ship:4", 12)],
              "what the yard costs, as measure says it: 34 days away, back on day 35, 30 and 12 days of repair")
        given = call("issue_orders", {"orders": [{"unit": "task_force:1", "order": {"kind": "set_home_port", "base": 3}},
                                                 {"unit": "task_force:2", "order": {"kind": "send_to_yard"}}]})
        check([r["status"] for r in given["results"]] == ["queued", "queued"], "both direct orders are taken: set_home_port for Repair force 1, send_to_yard for Repair force 2")
        call("end_day")
        home = call("get_entity", {"handle": "task_force:1"})["entity"]["home_port"]
        check(home and home["handle"] == "base:3" and home["name"] == "Placeholder bare anchorage", "read back from the seat's view: Repair force 1 is based at the bare anchorage")
        force_two = [f for f in call("list_forces")["task_forces"] if f["task_force"]["handle"] == "task_force:2"][0]
        check(force_two["status"] == "away_at_yard", "read back: Repair force 2 is away at the yard")
        away = call("measure", {"question": "yard", "task_force": "task_force:2"})
        check(away["away"] is True and away["return_day"] == 35 and away["port"]["handle"] == "base:2", "read back: it is back on day 35, as the preview said")
        events = call("events", {"day": 1})["events"]
        check(any("back on day 35" in e["text"] for e in events), "the war diary of the day says the force left for the yard and is back on day 35")
    finally:
        process.send_signal(signal.SIGTERM)
        process.wait(30)


def a_force_is_based_at_a_base_of_port_size_nought(sim_cli, port):
    """On the map from Papua to Midway every hex has a port of size 0 (lighters only). The engine refuses a home port only if the base does not
    exist or is not the side's, so a base of size 0 is offered and accepted: the wide sea's placeholder game, the Allied seat."""
    print("-- a force based at a base of port size 0: the wide sea's placeholder game", flush=True)
    repo = os.path.dirname(HERE)
    scenario = os.path.join(repo, "data", "scenarios", "wide-map", "placeholder_the_wide_sea.toml")
    command = [sys.executable, os.path.join(HERE, "serve.py"), scenario, "--seat", "allied", "--port", str(port), "--sim-cli", sim_cli,
               "--map", os.path.join(repo, "data", "map", "papua_to_midway.csv")]
    process = subprocess.Popen(command, stdout=subprocess.PIPE, text=True)
    try:
        check(process.stdout.readline().startswith("The table is at "), "the bridge is up on the wide sea's placeholder game")
        call = lambda tool, arguments=None: post(f"http://127.0.0.1:{port}/call", {"tool": tool, "arguments": arguments or {}})["ok"]
        bases = call("list_bases")["bases"]
        check(bases and all(b["port_size"] == 0 for b in bases), f"every base of the side has a port of size 0 ({[b['port_size'] for b in bases]})")
        force = call("list_forces")["task_forces"][0]["task_force"]["handle"]
        far = [b["base"]["handle"] for b in bases if call("measure", {"question": "sea_route", "from": force, "to": b["base"]["handle"]})["distance_nm"]]
        check(far, "a base of port size 0 away from the force is measured by sea, as the list measures it")
        given = call("issue_orders", {"orders": [{"unit": force, "order": {"kind": "set_home_port", "base": int(far[0].split(":")[1])}}]})
        check(given["results"][0]["status"] == "queued", "set_home_port to a base of port size 0 is taken")
    finally:
        process.send_signal(signal.SIGTERM)
        process.wait(30)


def http(method, url, body=None):
    """(status, answer) of one request; an answer that is not JSON is its text."""
    data = None if body is None else json.dumps(body).encode()
    request = urllib.request.Request(url, data=data, method=method, headers={"Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(request, timeout=900) as reply:
            status, raw = reply.status, reply.read()
    except urllib.error.HTTPError as error:
        status, raw = error.code, error.read()
    try:
        return status, json.loads(raw)
    except ValueError:
        return status, raw.decode()


def get(url):
    return http("GET", url)[1]


def post(url, body=None):
    return http("POST", url, body if body is not None else {})[1]


def later(function, *arguments):
    """A request made on a thread of its own; `.join()` it, then read `.answer`."""
    thread = threading.Thread(target=lambda: setattr(thread, "answer", function(*arguments)))
    thread.start()
    return thread


def wait_until(test, seconds=30):
    end = time.monotonic() + seconds
    while time.monotonic() < end:
        if test():
            return True
        time.sleep(0.2)
    return False


class Bridge:
    """`table/serve.py` with no scenario, read until it has printed its address."""

    def __init__(self, port, sim_cli, hold, keep, scenarios=None):
        command = [sys.executable, os.path.join(HERE, "serve.py"), "--port", str(port), "--sim-cli", sim_cli, "--hold", str(hold)]
        if scenarios:
            command += ["--scenarios", scenarios]
        if keep:
            command += ["--keep", keep]
        self.process = subprocess.Popen(command, stdout=subprocess.PIPE, text=True)
        line = self.process.stdout.readline()
        if not line.startswith("The table is at "):
            raise AssertionError(f"the bridge printed {line!r}")
        self.table = line.split()[4].rstrip("/")
        self.root = f"http://127.0.0.1:{port}"

    def stop(self):
        if self.process.poll() is None:
            self.process.send_signal(signal.SIGTERM)
            try:
                self.process.wait(90)
            except subprocess.TimeoutExpired:
                self.process.kill()
                self.process.wait()


class Person:
    """The person's page, as its script calls the bridge."""

    def __init__(self, table):
        self.table = table

    def raw(self, tool, arguments=None, **extra):
        return post(self.table + "/call", dict({"tool": tool, "arguments": arguments or {}}, **extra))

    def call(self, tool, arguments=None):
        """A call, waiting as the page does while the answer says it waits."""
        answer = self.raw(tool, arguments)
        while isinstance(answer, dict) and answer.get("waiting"):
            answer = self.raw("wait")
        return answer


class Agent:
    def __init__(self, door):
        self.door = door

    def call(self, tool, arguments=None):
        return post(self.door + "/call", {"tool": tool, "arguments": arguments or {}})

    def through(self, tool, arguments=None):
        answer = self.call(tool, arguments)
        while isinstance(answer, dict) and answer.get("waiting"):
            answer = self.call("wait")
        return answer


def begin(bridge, scenario, allied, japanese):
    return post(bridge.table + "/begin", {"scenario": scenario, "allied": allied, "japanese": japanese})


def the_screen(bridge):
    print("-- the new game screen", flush=True)
    status, page = http("GET", bridge.root + "/")
    check(status == 200 and "<html" not in page, "the page is not served without the table's key")
    check(http("GET", bridge.root + "/table/not-a-key/config")[0] == 403, "a wrong key is refused (403)")
    check("<html" in get(bridge.table + "/"), "the page is served under the table's key")
    check(get(bridge.table + "/config") == {"screen": True}, "with no game in hand the page is told to show the screen")
    listed = get(bridge.table + "/scenarios")["scenarios"]
    check([s["id"] for s in listed] == ["ladder-1-one-ship", "ladder-2-two-mouths", "ladder-3-men-then-food", "eastern-solomons", "coral-sea", "midway", "eastern-solomons-five-days", "guadalcanal-39-days"],
          "the screen lists the scenarios simplest first: rung 1, rung 2, rung 3, the Eastern Solomons, the Coral Sea, Midway, the Eastern Solomons over five days and the 39 days")
    check(all("file" not in p for s in listed for p in s["pairings"]), "the list given to the screen names no file")
    check([len(s["pairings"]) for s in listed] == [1, 1, 1, 4, 7, 7, 7, 7],
          "rung 1 offers 1 game, rung 2 1 game, rung 3 1 game, the Eastern Solomons 4, the Coral Sea 7, Midway 7, the five-day Eastern Solomons 7 and the 39 days 7")
    # Every battle that has boats has them (decisions 0225 and 0227): one game of the battle, and it plays the copies with boats in
    # table-boats/; its directives name each side's boats in the situation's last sentence.
    entries = {e["id"]: e for e in json.load(open(os.path.join(HERE, "scenarios.json")))["scenarios"]}
    for gid, name, files, words in BOAT_GAMES:
        entry = entries[gid]
        check(entry["name"] == name and sorted({p["file"] for p in entry["pairings"]}) == sorted(("data/scenarios/table-rear-bases/" if gid == "guadalcanal-39-days" else "data/scenarios/table-boats/") + f for f in files),
              f"{name} is one game, and its pairings play the copies with submarines: " + ", ".join(files))
        for side in ("allied", "japanese"):
            situation = json.load(open(os.path.join(os.path.dirname(HERE), entry["directives"][side])))["directives"][0]["parts"][0]["text"]
            check(situation[-1].startswith(words[side]) and sum("submarine" in t for t in situation) == 1,
                  f"{name}: the {side} directive's situation ends with the one sentence naming the side's boats")
    seat = get(bridge.table + "/agent?side=allied&scenario=guadalcanal-39-days")["ok"]
    program = os.path.join(HERE, "seat_mcp.py")
    check(seat["claude"].startswith("claude mcp add flag-plot-allied -- python3 " + program + " --url " + bridge.root + "/seat/"),
          "the agent's seat gives the claude mcp add line with the whole path")
    settings = json.loads(seat["settings"])["mcpServers"]["flag-plot-allied"]
    check(settings["args"] == [program, "--url", seat["door"]], "and the same as an entry of tool-server settings")
    check("Seize and hold Tulagi" in seat["brief"] and "to its end" in seat["brief"] and "Read nothing but" in seat["brief"],
          "the brief gives the side, its directive, to play to the end and to read nothing else")
    check(len(seat["notes"]) == 3 and "fifty seconds" in seat["notes"][2], "the person is told the three things beside them")
    jap = get(bridge.table + "/agent?side=japanese&scenario=guadalcanal-39-days")["ok"]
    check("Hold Lunga Point and Tulagi, or retake them" in jap["brief"] and "Commander in Chief, Combined Fleet" in jap["brief"],
          "the other side's brief gives its own directive, from its own commander above")
    for entry in json.load(open(os.path.join(HERE, "scenarios.json")))["scenarios"]:
        for side in ("allied", "japanese"):
            # A side only the engine ever holds needs no directive (decision 0237).
            if not any(p[side] in ("person", "agent") for p in entry["pairings"]):
                continue
            file = entry.get("directives", {}).get(side)
            first = json.load(open(os.path.join(os.path.dirname(HERE), file)))["directives"][0] if file else {}
            check(first.get("when") == "start" and any("mission" in p["heading"].lower() for p in first.get("parts", [])),
                  entry["id"] + ": the " + side + " side has a directive at the start, with a mission")
    check("no game is in hand" in Agent(seat["door"]).call("list_forces")["refused"], "a door with no game in hand refuses")
    check("not offered" in begin(bridge, "eastern-solomons", "person", "agent")["refused"],
          "a game the list does not offer is refused (the Eastern Solomons, a person against an agent)")
    return listed


def every_game(bridge, listed):
    """Each game the list offers begins and plays: its file loads and plays."""
    print("-- every game offered begins and plays", flush=True)
    doors = {side: get(bridge.table + f"/agent?side={side}&scenario=eastern-solomons")["ok"]["door"] for side in SIDES}
    for entry in listed:
        for pairing in entry["pairings"]:
            name = f"{entry['id']}: allied {pairing['allied']}, japanese {pairing['japanese']}"
            check(begin(bridge, entry["id"], pairing["allied"], pairing["japanese"]) == {"ok": True}, f"{name}: begun")
            config = get(bridge.table + "/config")
            person = next((s for s in SIDES if pairing[s] == "person"), None)
            agents = [s for s in SIDES if pairing[s] == "agent"]
            if person and not agents:
                brief = Person(bridge.table).call("get_briefing", {"text": False})["ok"]
                end = Person(bridge.table).call("end_day")["ok"]
                check(brief["heading"]["side"] == person and end["resolved"] is True and config["seat"] == person,
                      f"{name}: the person's briefing, and a day resolved")
                page = Person(bridge.table)
                if end.get("game_over"):
                    # A page loaded after the end reads the umpire's result from the final briefing.
                    final = page.call("get_briefing", {"text": False})["ok"]
                    check(final["objectives"].get("result") == end.get("result"),
                          f"{name}: after the end the briefing carries end_day's result, as a page loaded then reads it")
                elif "advance" in get(bridge.table + "/tools"):
                    # A page loaded inside a day, with no briefing, reads the game's last day from a yard measure.
                    page.call("advance", {"pulses": 1})
                    handle = page.call("list_forces")["ok"]["task_forces"][0]["task_force"]["handle"]
                    yard = page.call("measure", {"question": "yard", "task_force": handle})["ok"]
                    check("refused" in page.raw("get_briefing", {"text": False}) and yard["last_day"] == brief["heading"]["last_day"],
                          f"{name}: inside a day a yard measure gives the last day ({yard['last_day']}), as a page loaded then reads it")
            elif person:
                agent = Agent(doors[agents[0]])
                a = later(agent.through, "end_day")
                answer = Person(bridge.table).call("end_day")["ok"]
                a.join(60)
                check(answer["resolved"] is True and a.answer["ok"]["resolved"] is True and "versus" in config,
                      f"{name}: both finish, the bridge steps, both are answered")
            else:
                held = [later(Agent(doors[side]).through, "end_day") for side in agents]
                check(wait_until(lambda: get(bridge.table + "/standing")["ok"]["waiting_for"] == []), f"{name}: the agents are ready")
                step = post(bridge.table + "/step")["ok"]
                check(step["resolved"]["day"] == 1, f"{name}: the watcher steps day 1")
                # A game with orders inside a day is stepped a pulse at a time: step on until the day is resolved.
                for _ in range(6):
                    if not config["watch"]["inside_day"] or wait_until(lambda: not any(t.is_alive() for t in held), 5):
                        break
                    post(bridge.table + "/step")
                for t in held:
                    t.join(60)
                check(all(t.answer["ok"]["resolved"] is True for t in held) and config["watch"]["agents"] == agents,
                      f"{name}: the watcher steps, each agent's end_day answered")
    check(post(bridge.table + "/new") == {"ok": True} and get(bridge.table + "/config") == {"screen": True},
          "New game ends the game in hand and the screen is shown again")


def orders_on_the_card(bridge):
    """What the page reads to show an order in force on a place's card, and to
    tell the commander's own direct order from a staff order in the diary."""
    print("-- orders in force, and whose an accepted order was: the 39 days, the person Allied", flush=True)
    check(begin(bridge, "guadalcanal-39-days", "person", "engine") == {"ok": True}, "begun")
    person = Person(bridge.table)
    page = get(bridge.table + "/")
    check("OR ONLY" in page and "Your direct order to " in page and "Staff order to " in page,
          "the page groups a wider order above its parts, and words a direct order as the commander's")
    person.call("set_leave", {"leave": "launch", "given": True})
    person.call("set_intent", {"intent_kind": "hold", "base": 3})
    person.call("set_intent", {"intent_kind": "operate_carriers", "task_force": 2, "hex": [6, -3]})
    held = [i for i in person.call("command_state")["ok"]["intents"] if i["kind"] == "hold"]
    check(len(held) == 1 and held[0]["base"]["handle"] == "base:3" and held[0]["in_force"] is True
          and held[0]["maker"] == "commander" and held[0]["parent"] is None,
          "a signed hold is in command_state at once, in force, by its kind, base, maker and parent, as the card reads it")
    person.call("end_day")
    queued = person.call("issue_orders", {"orders": [{"unit": "task_force:1", "order": {"kind": "set_speed", "speed": "cruise"}}]})["ok"]
    check(queued["results"][0]["status"] == "queued", "a direct order to Task Force 16 is queued")
    person.call("end_day")
    events = person.call("events", {"day": 2})["ok"]["events"]
    accepted = [(e, events[k + 1] if k + 1 < len(events) else None) for k, e in enumerate(events) if e["event_kind"] == "order_accepted"]
    staffs = lambda nx: nx is not None and nx["event_kind"] == "staff_reason" and "staff's reason for order:" in nx["text"] and "[serves intent " in nx["text"]
    own = [e for e, nx in accepted if "task_force:1" in e["text"] and "set_speed" in e["text"]]
    check(len(own) == 1 and not any(staffs(nx) for e, nx in accepted if e is own[0]),
          "the commander's direct order is accepted with no staff's reason after it")
    check(any(staffs(nx) for e, nx in accepted if "task_force:2" in e["text"]),
          "each staff order to Task Force 11 is accepted with the staff's reason straight after it, naming the order it serves")
    # The men put ashore at Lunga, and a hold signed as the page signs it, with no source named: the staff chooses one, the page does
    # not (decision 0228). The tool says where the order is supplied from, and who chose it.
    person.call("issue_orders", {"orders": [
        {"unit": "task_force:9", "order": {"kind": "set_route", "waypoints": [[2, -4]], "act_at": [[2, -4]]}},
        {"unit": "task_force:9", "order": {"kind": "unload"}}]})
    person.call("end_day")
    signed = person.call("set_intent", {"intent_kind": "hold", "base": 1})["ok"]
    person.call("end_day")
    state = person.call("command_state")["ok"]
    mine = [i for i in state["intents"] if i["number"] == signed["intent"]]
    check(len(mine) == 1 and "supplied_from" in mine[0],
          "command_state gives a hold where it is supplied from (decision 0228, rule 18)")
    said_from = mine[0]["supplied_from"] if mine else None
    check(said_from is not None and said_from["chosen_by"] == "staff" and said_from["base"] == 3,
          f"the staff chose Espiritu Santo, the one base with supply to spare, as the source of the hold of Lunga ({said_from})")
    land_unit_orders(bridge, person)
    check(post(bridge.table + "/new") == {"ok": True}, "the game is put away")


def land_unit_orders(bridge, person):
    """The order form on a land unit's card (decision 0216), as far as a script can reach it: the page
    holds the form and its words, and the three orders go to the tool in the shapes the form sends them,
    after the hold the form sends first. The form itself is drawn in a browser and is not run here."""
    page = get(bridge.table + "/")
    check("function landControls(form, u, held)" in page and "NOT SENT" in page and "Acts at 1800, for the coming day" in page,
          "the page holds the land unit's controls for the one order paper, the line for a refusal and the line for an order kept to dusk")
    units = person.call("list_forces")["ok"]["land_units"]
    fighting = [u for u in units if u["men_ashore"] and u.get("march_to") and not u.get("working")]
    check(fighting, "a fighting unit with men ashore lists the places it can march to (march_to)")
    unit = fighting[0]
    handle, number, hex_to = unit["land_unit"]["handle"], int(unit["land_unit"]["handle"].split(":")[1]), unit["march_to"][0]
    check(person.call("hold", {"land_unit": number})["ok"]["status"] == "queued", "the hold the form sends first is taken for a land unit")
    sent = person.call("issue_orders", {"orders": [
        {"unit": handle, "order": {"kind": "set_posture", "posture": "attack", "when_spent": "hold"}},
        {"unit": handle, "order": {"kind": "march", "hex": [hex_to["q"], hex_to["r"]]}},
        {"unit": handle, "order": {"kind": "set_activity", "activity": "work", "job": "port"}}]})["ok"]
    check([r["status"] for r in sent["results"]] == ["queued"] * 3, "a posture with when spent, a march and a work order with a job are taken, as the form sends them")
    held = [h for h in person.call("command_state")["ok"]["holds"] if h["target"].get("land_unit") == number]
    check(len(held) == 1, "the unit is held from the staff, as its card says")
    refused = person.call("issue_orders", {"orders": [{"unit": handle, "order": {"kind": "march", "hex": [unit["place"]["q"] + 50, unit["place"]["r"]]}}]})["ok"]["results"][0]
    check(refused["status"] == "refused", "a march to a place no land link joins is refused, for the form to show as NOT SENT")
    check(person.call("release", {"land_unit": number})["ok"]["status"] == "queued", "the unit is released to the staff by the button the card has")


def the_paper_in_words(bridge):
    """The plan's paper, as its words are made from a real proposal (the 39 days, the order to control Guadalcanal):
    the tree is given by the tool, each task with its parent and each order with the task it serves, and the staff's
    words, run through the page's own cleaning in node, hold no engine phrase (a hex count, "nearest hex", a raw
    fatigue figure, a plural in brackets)."""
    import re
    import shutil
    print("-- the plan's paper: the tree from propose, and the staff's words made plain", flush=True)
    check(begin(bridge, "guadalcanal-39-days", "person", "engine") == {"ok": True}, "begun")
    person = Person(bridge.table)
    shown = person.call("preview", {"command": "set_intent", "intent_kind": "control_island", "island": 1})["ok"]
    person.call("approve", {"preview": shown["preview"]})
    proposal = person.call("propose", {"intent": 1})["ok"]
    tree = proposal["tree"]
    numbers = {1} | {s["number"] for s in tree["sub_intents"]}
    check(tree["sub_intents"] and all(isinstance(s["parent"], int) and s["parent"] in numbers for s in tree["sub_intents"]),
          f"propose gives the tree: {len(tree['sub_intents'])} tasks, each with its parent in the tree")
    hand = proposal["would_hand_in"]["orders"]
    check(hand and all(x["intent"] in numbers and x["unit"] and x["order"]["kind"] for x in hand),
          f"each of the {len(hand)} orders it would hand in names the task it serves, the unit and the order")
    check(any(a["from_deg"] is not None and a["range_nm"] for a in tree["arcs"]) and all(a["intent"] in numbers for a in tree["arcs"]),
          "a search arc is a bearing range and a range, with the task it serves")
    texts = [proposal["reason"]["worked"]] + list(tree["no_orders"]) + [a["how"] for a in tree["arcs"]]
    for sub in tree["sub_intents"]:
        r = sub["reason"]
        texts += [r["worked"]] + [e["what"] for e in r["evidence"]] + r["binding"] + r["would_change"]
    for x in hand:
        texts += [x["reason"]["worked"]] + [e["what"] for e in x["reason"]["evidence"]] + x["reason"]["binding"]
    for g in tree["groups"]:
        texts += [o["worked"] for o in g["orders"]]
    node = shutil.which("node")
    with open(os.path.join(HERE, "index.html"), encoding="utf-8") as page:
        text = page.read()
    code = text[text.index("  function shareWords"):text.index("  function paperText")] + text[text.index("  function cutTop"):text.index("  function workedView")]
    with tempfile.TemporaryDirectory() as folder:
        path = os.path.join(folder, "words.js")
        with open(path, "w", encoding="utf-8") as out:
            out.write(code + "\nconst t = JSON.parse(require('fs').readFileSync(process.argv[2], 'utf8')); console.log(JSON.stringify(t.map(x => tidyWorked(paperPre(x)))));\n")
        data = os.path.join(folder, "texts.json")
        with open(data, "w", encoding="utf-8") as out:
            json.dump(texts, out)
        done = subprocess.run([node, path, data], capture_output=True, text=True)
        check(done.returncode == 0, "the page's cleaning of the staff's words runs in node" + ("" if done.returncode == 0 else ": " + done.stderr.strip()[:300]))
        said = json.loads(done.stdout)
    phrases = r"hex\(es\)|nearest hex|\bfatigue \d|\w\(s\)"
    raw = [t for t in texts if re.search(phrases, t)]
    check(raw, f"the staff's own words do hold the phrases the paper replaces ({len(raw)} of {len(texts)} texts)")
    left = [t for t in said if re.search(phrases + r"|\b(25|50|75) in 100\b", t)]
    check(not left, "made plain, none holds a hex count, \"nearest hex\", a raw fatigue figure, a plural in brackets or a share as N in 100 where a word says it" + (": " + left[0][:160] if left else ""))
    check(post(bridge.table + "/new") == {"ok": True}, "the game is put away")


def the_staffs_reading(bridge):
    """The staff's reading in the order paper is the plan's tree (decision 0221, "As built: the staff's reading"). Real `preview`
    answers, as the paper asks them, are put through the page's own functions cut from its text and run in node: `proposedTree`, the
    plan paper's tree, with `readingTop` for the one line at the head, and `paperText`, which words every line of the tree. What is
    chosen: the real engine's answers and the page's real functions, with the few things they read from the rest of the page stood in
    (the forces by name, no map); the paper itself in a browser is tried by hand. Three orders: to deny waters near Port Moresby in the
    Coral Sea, the same with Task Force 17 already given an order, so that nothing can serve it, and to seize and hold Guadalcanal."""
    import re
    print("-- the staff's reading is the plan's tree: real previews through the page's own functions", flush=True)
    text = page_text()
    ask = text[text.index("  function askPreview() {"):text.index("  $('p-dry').addEventListener('click'")]
    check("It cannot yet" not in text and "commands of its own" not in text and "It would ' + p.shown" not in text and "countOf((w.orders" not in text,
          "the page no longer words the engine's paragraph: no \"It cannot yet\", no count of orders and commands of its own")
    check("readingView(out, p, e);" in ask and "proposedTree(top, {}, pr)" in text and "paperNode(root, true)" in text,
          "the reading is drawn by readingView from proposedTree and paperNode, the plan paper's own functions")
    check("This reading is worked with the limits you set." in text and "limitsNote(kind, sent)" in ask and "args.limits" in ask and "limit: 'risk', risk: risk" in text and "Played at balanced risk" not in text and "worked at balanced risk" not in text,
          "the reading is worked with the limits and the risk chosen, and says so where any is sent; nothing says it is worked at balanced risk")
    check("'THE STAFF\\'S WORKING IN FULL'" in text[text.index("  function readingView"):text.index("  function askPreview() {")], "the staff's working in full is the reading's last fold")
    heads = ["commas", "cleanName", "orderWords", "plainCounts", "plainWords", "nameText", "intentWords", "reasonWords", "tidyWorked", "paperPre", "shareWords", "tiredBit",
             "paperText", "plainFact", "cautionPart", "cautionWords", "cautionTexts", "cutTop", "sayIntent", "newTask", "taskHex", "labelPlain", "arcsFrom", "finishTask",
             "threatsOf", "proposedTree", "draftTop", "readingTop"]
    code = "const config = { islands: [{ number: 1, name: 'New Guinea' }] }; let hexRaw = false, PAPER_TASKS = null; M.forces = [{ task_force: { handle: 'task_force:1', name: 'Task Force 17' } }]; M.bases = []; M.enemyBases = []; M.names['task_force:1'] = 'Task Force 17'; M.names['base:1'] = 'Port Moresby';\n"
    code += "function dateOf() { return ''; } function num(h) { return parseInt(String(h).split(':')[1], 10); }\n" + re.search(r"  var WORD = .*\n", text).group(0)
    code += "".join(cut_function(text, f"  function {h}(") + "\n" for h in heads)
    code += r"""
function main(input) {
  const out = [];
  input.forEach(function (a) {
    const w = a.preview.with_change, pr = { tree: w.tree, would_hand_in: w.would_hand_in, stations: null, reason: w.reason }, e = [a.preview.shown, a.end];
    const top = draftTop(e, a.preview), root = proposedTree(top, {}, pr); PAPER_TASKS[top.number] = 'this order';
    const lead = readingTop(root, top.kind), lines = [], all = [root];
    for (let i = 0; i < all.length; i++) { all[i].kids.forEach(k => all.push(k)); }
    all.forEach(t => { t.facts.forEach(f => lines.push(paperText(f, t.n))); t.reasons.forEach(r => (r.binding || []).concat(r.would_change || []).forEach(s => lines.push(paperText(s, t.n)))); t.nothing.forEach(s => lines.push(paperText(s, t.n))); });
    lines.push(paperText(w.reason.worked, null));
    out.push({ name: a.name, lead: lead.text, bad: !!lead.bad, lines: lines, root: top.number, kids: root.kids.map(k => k.label) });
    PAPER_TASKS = null;
  });
  return out;
}
"""
    previews = []
    for name, scenario, first, end in [
        ("coral", "coral-sea", None, {"intent_kind": "deny", "hex": [-18, -1], "distance": 4}),
        ("coral-taken", "coral-sea", {"intent_kind": "operate_carriers", "task_force": 1, "hex": [-14, -2]}, {"intent_kind": "deny", "hex": [-18, -1], "distance": 4}),
        ("days", "guadalcanal-39-days", None, {"intent_kind": "control_island", "island": 1}),
    ]:
        check(begin(bridge, scenario, "person", "engine") == {"ok": True}, f"begun: {name}")
        person = Person(bridge.table)
        if first:
            shown = person.call("preview", dict(command="set_intent", **first))["ok"]
            check(person.call("approve", {"preview": shown["preview"]})["ok"].get("kind") == "command", "an order for Task Force 17 is given first, so that it is not free")
        answer = person.call("preview", dict(command="set_intent", **end))["ok"]
        w = answer["with_change"]
        check(w.get("tree") and "would_hand_in" in w and "reason" in w, f"{name}: the engine's preview carries the tree, what it would hand in and its reason")
        previews.append({"name": name, "preview": answer, "end": end})
        check(post(bridge.table + "/new") == {"ok": True}, "the game is put away")
    said = run_in_node(code, previews)
    banned = r"miles\(es\)|hex\(es\)|nm from the nearest|commands of its own|It cannot yet|\border \d+\b|\bintent\b|\bintent:\d+"
    for a in said:
        every = [a["lead"]] + a["lines"]
        bad = [t for t in every if re.search(banned, t)]
        check(not bad, f"{a['name']}: nothing in the reading says \"miles(es)\", \"hex(es)\", \"nm from the nearest\", a count of commands, \"It cannot yet\" or an order number the draft does not have" + (f": {bad[0][:160]}" if bad else ""))
    coral, taken, days = said
    check(coral["lead"].startswith("Task Force 17 would work these waters from ") and not coral["bad"], f"coral: the line at the head says what would serve the order ({coral['lead']})")
    check(any(t.startswith("No air base can reach these waters: ") and "in these waters" in t for t in coral["lines"]),
          "coral: Port Moresby, inside the waters, is said as in these waters, once, in a fact about what cannot be done")
    check(taken["lead"] == "Nothing can serve this order yet." and taken["bad"], f"coral with the force given an order: the head says nothing can serve it ({taken['lead']})")
    check(any("Task Force 17 is not free: it serves ⟦1⟧" in t for t in taken["lines"]),
          "that reason names the order the force serves, as a mark the page draws as a link to its paper")
    check(any("⟦1⟧ withdrawn" in t for t in taken["lines"]), "what would change it includes that order withdrawn")
    check(days["lead"] == "The staff would take it up in these tasks:" and len(days["kids"]) >= 3, f"the 39 days: the tasks are the tree under the order ({days['lead']}, {len(days['kids'])} under it)")
    check(any(t.startswith("No air base can reach ") for t in days["lines"]), "the 39 days: a raid the staff cannot form is said as a fact, in words")
    check("function orderLink(n)" in text and "orderFound(n)" in text and "orderLink(+m[5])" in text and "readPlan(found.root, found.task" in text,
          "the order a unit is not free for is found by its number, walked up to its root in command_state, and opens that order's paper at the task")
    check("serves ⟦" in text and "has a carrier task, intent:" in text, "the page reads the engine's phrase for a carrier task and for a task an order higher in priority holds")


# The games with submarines at the table (decisions 0225 and 0227): the game's id, its name, the files its pairings play, and the first
# words of the sentence that ends each side's directive.
BOAT_GAMES = [
    ("coral-sea", "The Coral Sea", ["03" + l + "_coral_sea_both_oilers_submarines.toml" for l in "bcd"],
     {"allied": "One of our submarines, S-42, is on patrol south-east of Cape St George", "japanese": "Three of our submarines are at sea and under your command"}),
    ("midway", "Midway", ["01" + l + "_midway_submarines.toml" for l in "bcd"],
     {"allied": "Fourteen of our submarines are on station", "japanese": "The submarine I-168 is off Midway"}),
    ("eastern-solomons-five-days", "The Eastern Solomons: five days", ["02" + l + "_eastern_solomons_oilers_submarines.toml" for l in "bcd"],
     {"allied": "One of our submarines, S-42, is due on station off Savo Island", "japanese": "Four of our submarines are under your command"}),
    ("guadalcanal-39-days", "Guadalcanal: the first thirty-nine days", ["07b_slice_submarines.toml", "07c_slice_submarines.toml", "07_full_slice_submarines.toml"],
     {"allied": "One of our submarines, S-38, is on patrol off Cape St George", "japanese": "No submarine of ours is on station yet"}),
]

# What each seat holds of its own boats on the first day, as list_forces gives them: the game, then each side's boats in the side's own
# order as (name, state). A boat that enters on a later day is listed, held apart, until her day.
ON, HELD = "on station", "held apart"
BOATS_ON_DAY_1 = [
    ("coral-sea", [("USS S-42", ON)], [("I-21", ON), ("RO-33", ON), ("RO-34", ON)]),
    ("midway", [(n, ON) for n in ("USS Tambor", "USS Trout", "USS Nautilus", "USS Gato", "USS Grayling", "USS Grouper", "USS Gudgeon", "USS Grenadier",
                                  "USS Flying Fish", "USS Narwhal", "USS Trigger", "USS Dolphin", "USS Cachalot", "USS Cuttlefish")], [("I-168", ON)]),
    ("eastern-solomons-five-days", [("USS S-42", HELD)], [("I-19", ON), ("I-17", ON), ("I-33", HELD), ("RO-34", ON)]),
    ("guadalcanal-39-days", [("USS S-38", ON), ("USS S-44", HELD), ("USS S-37", HELD), ("USS S-42", HELD), ("USS S-45", HELD)],
     [(n, HELD) for n in ("I-122", "I-123", "RO-34", "I-19", "I-17", "I-33", "I-26", "I-11")]),
]


LIMITS_IN_NODE = r"""
function whereIs() { return ''; } function dateOf(d) { return d === 10 ? '12 May' : ''; } function sayIntent(i) { return 'Capture Lunga'; }
const hexes = []; for (let q = -4; q <= 4; q++) for (let r = -4; r <= 4; r++) hexes.push([q, r, 0, 0, 0, 0]);
function main() {
  M.names['task_force:1'] = 'Task Force 17'; M.names['task_force:2'] = 'Task Force 11'; M.names['ship:7'] = 'USS Hornet'; M.names['air_group:3'] = 'VB-6'; M.names['base:2'] = 'Lunga'; M.names['land_unit:4'] = 'the 1st Marines'; M.names['submarine:1'] = 'USS Tambor';
  M.hexNames['0,0'] = 'Lunga'; M.state = { intents: [{ number: 5, kind: 'take_place', in_force: true }] };
  const out = {};
  const deny = newLim(); deny.ships = { mode: 'only', task_forces: [1], ships: [] }; deny.in_place = true; deny.air_groups.mode = 'none'; deny.targets = { kinds: ['carrier', 'cruiser'], waters_first: true };
  out.deny = limitBodies('deny', deny); out.denyLine = limitsLine('deny', deny); out.denyPlan = limitPlan('deny', deny).map(p => p.key);
  const lone_ = newLim(); lone_.ships = { mode: 'only', task_forces: [1], ships: [] }; out.coverShips = limitBodies('cover', lone_); out.coverOffers = LIMITS_OFFERED.cover; out.patrolOffers = LIMITS_OFFERED.patrol;
  out.back = limitsLine('deny', limFromBodies(out.deny.map(b => Object.assign({ intent: 3 }, b)))) === out.denyLine;
  out.backBodies = limitBodies('deny', limFromBodies(out.deny.map(b => Object.assign({ intent: 3 }, b))));
  out.none = limitBodies('hold', newLim()); out.noneLine = limitsLine('hold', newLim());
  const src = newLim(); src.source = 2; out.source = limitBodies('keep_supplied', src); out.sourceLine = limitsLine('keep_supplied', src);
  const lone = newLim(); lone.ships = { mode: 'only', task_forces: [], ships: [7] }; lone.ships.mode = 'only'; out.single = limitBodies('hold', lone); out.singleLine = limitsLine('hold', lone);
  const empty = newLim(); empty.ships.mode = 'only'; out.emptyOnly = limitBodies('hold', empty);
  const area = newLim(); area.area = { q: 0, r: 0, dist: 1 }; out.area = limitBodies('keep_supplied', area); out.areaLine = limitsLine('keep_supplied', area); out.hold_area = limitBodies('hold', area);
  const land = newLim(); land.not_before = 11; land.wait_for = { task_force: 2 }; land.after = 5; land.knowledge = { knowledge: 'recent_count', within_days: 3 }; land.risk = 'press';
  out.land = limitBodies('take_place', land); out.landLine = limitsLine('take_place', land); out.landOnHold = limitBodies('hold', land);
  out.landBack = limitBodies('take_place', limFromBodies(out.land.map(b => Object.assign({ intent: 3 }, b))));
  out.riskLine = limitsLine('hold', limFromBodies([{ limit: 'risk', risk: 'press', intent: 1 }]));
  // An After on a landing signed and not yet in force names it from `queued`, as the paper does, and not as "another order".
  M.queue = { entries: [{ command: { kind: 'set_intent', intent: 9, parent: 1, intent_kind: 'take_place', hex: [0, 0] } }] };
  const qAfter = newLim(); qAfter.after = 9; out.queuedAfter = limitsLine('take_place', qAfter);
  const gone = newLim(); gone.after = 77; out.unknownAfter = limitsLine('take_place', gone);
  // A signed order that is no landing is not called one, though it names a hex.
  M.queue = { entries: [{ command: { kind: 'set_intent', intent: 9, intent_kind: 'operate_carriers', hex: [0, 0] } }] }; out.noLandingAfter = limitsLine('take_place', qAfter); M.queue = null;
  const st = limFromState({ forces: { ships: [], task_forces: [1], air_groups: [], land_units: [], source: 'base:2', none_of: ['air_groups'], in_place: true }, area: [[0, 0], [1, 0], [0, 1], [-1, 1], [-1, 0], [0, -1], [1, -1]], targets: { kinds: ['carrier'], waters_first: false }, protected: [{ handle: 'ship:7' }], risk: 'preserve', knowledge: { setting: 'count', within_days: null }, wait_for: { land_unit: 4 } });
  out.state = limitsLine('take_place', st); out.stateArea = st.area;
  return out;
}
"""


def the_limits_on_the_paper(bridge):
    """The LIMITS part of the order paper (decision 0222, "As built: step 4, the table"): the page holds it and sends the order with
    its limits as one preview and one approval; the model that says what each kind offers, what a draft sends and how it is said is
    cut from the page's text and run in node; and the engine takes what the model sends, as one order with its limits, and refuses
    one of them by its place in the batch."""
    import re
    print("-- the limits on the order paper: the page's model in node, and the engine taking what it sends", flush=True)
    text = page_text()
    sign = cut_function(text, "  function signStaff() {")
    check("var LIMITS_OFFERED" in text and "function limitBodies(" in text and "function limitsLine(" in text and "function limFromBodies(" in text and "function limFromState(" in text and 'id="p-limits"' in text and "args.limits" in text,
          "the page holds the limits model, the LIMITS part of the paper and the order's limits sent with its preview")
    check("set_limit" not in sign and "supplyForces" not in sign and "api('approve', { preview: no })" in sign and "limits_queued" in sign,
          "signing is one approval of the preview: it sends no limit and no risk itself, and checks the count of limits that went")
    check("operate_carriers: ['targets', 'risk']," in text and "patrol: ['submarines']" in text,
          "a carrier force's own order offers no air groups (the groups aboard go with their force) and a patrol only its boats")
    check("if (t && !f && (r.limits || []).length) t.reasons.push(" in text,
          "a reason the reading has no plain words for keeps its list of limits, so a rank it speaks of is still a link")
    check("supplyForces" not in text and "WE CHOSE IT FOR YOU" not in text and "lim.chosen" not in text and "limit.air_groups" not in text,
          "the page chooses no source of its own (decision 0228, rule 21): an order from a base's card is sent with no source unless the player sets one")
    check("top.supplied_from && top.supplied_from.chosen_by === 'staff'" in text and "', our choice'" in text,
          "the plan's paper says of the base the staff chose that it is our choice, with the CHANGE the line has (decision 0228, rule 19)")
    check("area: pickArea" in text and "if (picking) leavePick();" in cut_function(text, "  function dropPaper() {") and "MOVE ON THE CHART" in text,
          "the chart's touch moves the area's middle, and tearing the paper up ends it")
    check("LEAVE TO THE STAFF" in text and "CLEAR IT" in text and "CHOOSE UNITS" in text and "'Strike ' + word + ' ' + m[2]" in text and "These waters first" in text, "each set line has its way back (LEAVE TO THE STAFF on the plan's paper, CLEAR IT on a narrowing line, CHOOSE UNITS on a forces line), and the strike order has its up and down")
    model = text[text.index("  var LIMITS_OFFERED"):text.index("  // ---- end of the limits model ----")]
    code = "".join(cut_function(text, f"  function {h}(") + "\n" for h in ["cleanName", "num", "hexDist", "hexWords"]) + model + LIMITS_IN_NODE
    said = run_in_node(code, None)
    deny = [{"limit": "forces", "task_forces": [1], "ships": [], "none_of": ["air_groups"], "in_place": True},
            {"limit": "targets", "kinds": ["carrier", "cruiser"], "waters_first": True}]
    check(said["deny"] == deny, f"a Coral Sea deny with Task Force 17 only, from where it lies, no air groups, carriers then cruisers first and these waters first sends exactly those two limits ({said['deny']})")
    check(said["denyPlan"] == ["ships", "targets"], "each limit sent knows the line it belongs to")
    check(said["coverShips"] == [] and "ships" not in said["coverOffers"] and "air_groups" in said["coverOffers"], "a cover offers no ships control, and a ships limit set on it is not sent")
    check("risk" not in said["patrolOffers"] and said["patrolOffers"] == ["submarines"], "a patrol offers the boats and no risk")
    line = said["denyLine"]
    check("Task Force 17" in line and "from where they lie" in line and "Air groups: None" in line and "carriers, then cruisers" in line and not re.search(r"\b(task_force|ship|base|air_group|land_unit|submarine)[: ]?\d|\b\d{2,}\b", line.replace("17", "")) and not re.search(r"\b[a-z_]+:\d+", line),
          f"the deny's limits are said by name and in the table's words, with no handle or number of the engine's ({line})")
    check(said["back"] and said["backBodies"] == deny, "what a draft sends reads back, from the limits queued, as the same draft")
    check(said["none"] == [] and said["noneLine"] == "Left to the staff in all.", "a draft with every line unanswered or left to the staff sends no limit and says so")
    check(said["source"] == [{"limit": "forces", "source": 2}] and said["sourceLine"] == "Supplied from: Lunga", "a source alone is a forces limit naming it, said by the base's name")
    check(said["single"] == [{"limit": "forces", "task_forces": [], "ships": [7]}] and "USS Hornet" in said["singleLine"], "a single ship is named by its name and sent in ships")
    check(said["emptyOnly"] == [], "\"use only these\" with nothing ticked sends nothing, not a limit that uses nothing")
    check(len(said["area"]) == 1 and said["area"][0]["limit"] == "area" and sorted(map(tuple, said["area"][0]["hexes"])) == sorted([(0, 0), (1, 0), (0, 1), (-1, 1), (-1, 0), (0, -1), (1, -1)])
          and said["areaLine"] == "Keep within: within 40 miles of Lunga" and said["hold_area"] == [], "an area is every hex of the map within its distance of its middle, and a hold is not offered one")
    check([b["limit"] for b in said["land"]] == ["not_before", "wait_for", "after", "knowledge"] and said["land"][0]["from_day"] == 11 and said["land"][1] == {"limit": "wait_for", "task_force": 2}
          and said["land"][2] == {"limit": "after", "other_intent": 5} and said["land"][3] == {"limit": "knowledge", "knowledge": "recent_count", "within_days": 3} and said["landOnHold"] == [],
          "a landing's four are sent as their own limits and only on a take or an island")
    check(said["landLine"] == "Not before: 12 May · Wait for: Task Force 11 · After: Capture Lunga · Knowledge: a count no older than 3 days · Risk: press", f"the landing's four are said as a date, names and a count's age, with the risk ({said['landLine']})")
    check(said["queuedAfter"] == "After: the landing at Lunga" and said["unknownAfter"] == "After: another order" and said["noLandingAfter"] == "After: another order",
          f"an After on a landing signed and not yet in force names the landing from the queue, as the paper does ({said['queuedAfter']}, {said['unknownAfter']})")
    check(said["landBack"] == said["land"] and said["riskLine"] == "Risk: press", "the landing's four read back from the queue; a risk read back is said")
    check("Task Force 17" in said["state"] and "Air groups: None" in said["state"] and "Supplied from: Lunga" in said["state"] and "Keep within: within 40 miles of Lunga" in said["state"] and "Wait for: the 1st Marines" in said["state"]
          and "Knowledge: a count" in said["state"] and "Risk: preserve" in said["state"] and said["stateArea"] == {"q": 0, "r": 0, "dist": 1},
          f"the limits an order in force shows are said as a draft's are, an area as its middle and its reach ({said['state']})")
    # The engine takes what the model sends, as one order with its limits.
    check(begin(bridge, "coral-sea", "person", "engine") == {"ok": True}, "begun: the Coral Sea, the person Allied")
    person = Person(bridge.table)
    order = {"command": "set_intent", "intent_kind": "deny", "hex": [-18, -1], "distance": 4}
    shown = person.call("preview", dict(order, limits=deny))["ok"]
    check(shown.get("status") != "refused" and len(shown.get("shown_limits", [])) == 2, f"the preview of that deny with those limits is not refused and shows its two limits ({shown.get('status')})")
    hold = person.call("preview", {"command": "set_intent", "intent_kind": "hold", "base": 1, "limits": [{"limit": "targets", "kinds": ["carrier"]}]})["ok"]
    check(hold.get("status") != "refused" and len(hold.get("shown_limits", [])) == 1, "a targets limit without waters_first is taken, as a hold's is sent")
    signed = person.call("approve", {"preview": shown["preview"]})["ok"]
    check(signed.get("limits_queued") == 2, f"approving it queues the order and its two limits ({signed.get('limits_queued')})")
    queued = person.call("queued")["ok"]
    intents = [e for e in queued["entries"] if e["command"]["kind"] == "set_intent"]
    check(len(intents) == 1 and len(intents[0].get("goes_with", [])) == 2, "the queue holds one set_intent with the two limits going with it")
    entries = {(e["place"]["queue"], e["place"]["number"]): e for e in queued["entries"]}
    goes = [entries[(w["queue"], w["number"])]["command"] for w in intents[0]["goes_with"]]
    check(all(c["kind"] == "set_limit" for c in goes), "what goes with the order is its limits")
    taken = person.call("take_back", {"queue": intents[0]["place"]["queue"], "number": intents[0]["place"]["number"], "as_of": queued["as_of"]})["ok"]
    check(taken.get("status") != "refused" and person.call("queued")["ok"]["entries"] == [], f"taking the order back takes its limits with it and leaves the queue empty")
    refused = person.call("preview", dict(order, limits=[{"limit": "forces", "task_forces": [1], "none_of": ["ships"]}]))["ok"]
    check(refused.get("status") == "refused" and (refused.get("of_batch") or {}).get("position") == 2, f"a limit the engine refuses is answered with its place in the batch ({refused.get('of_batch')})")
    check(post(bridge.table + "/new") == {"ok": True}, "the game is put away")


LIMITS_FORCE_IN_NODE = r"""
function whereIs() { return ''; } function dateOf() { return ''; } function sayIntent() { return 'Hold Port Moresby'; }
const hexes = [];
function main() {
  M.names['task_force:1'] = 'Task Force 17'; M.names['base:1'] = 'Port Moresby'; M.state = { intents: [] };
  const out = {};
  out.cleared = limitSignedPart('hold', { limit: 'forces', cleared: true, intent: 1 });
  out.forces = limitSignedPart('deny', { limit: 'forces', task_forces: [1], ships: [], none_of: ['air_groups'], in_place: true, intent: 1 });
  out.rank = [limitSignedPart('hold', { limit: 'priority', rank: 1 }), limitSignedPart('hold', { limit: 'priority', rank: 3 }), limitSignedPart('hold', { limit: 'priority', rank: null })];
  out.targets = limitSignedPart('deny', { limit: 'targets', kinds: [] });
  out.risk = limitSignedPart('hold', { limit: 'risk', risk: 'press' });
  out.area = limitSignedPart('keep_supplied', { limit: 'area', cleared: true });
  const none = newLim();
  out.bodies = ['forces', 'area', 'protected', 'targets', 'risk'].map(g => limGroupBody('keep_supplied', none, g));
  const set = newLim(); set.ships = { mode: 'only', task_forces: [1], ships: [] }; set.in_place = true; set.source = 1;
  out.partsBefore = [limPart('deny', set, 'ships'), limPart('hold', set, 'source'), limPart('deny', set, 'air_groups')];
  limReset(set, 'ships'); out.afterReset = limGroupBody('hold', set, 'forces'); limReset(set, 'source'); out.afterBoth = limGroupBody('hold', set, 'forces');
  out.groups = [limGroup('source'), limGroup('in_place'), limGroup('area'), limGroup('risk')];
  out.offered = { deny: PLAN_LINES.filter(k => k === 'risk' ? offers('deny', 'risk') : lineOffered('deny', k)), take: PLAN_LINES.filter(k => lineOffered('take_place', k)), patrol: PLAN_LINES.filter(k => lineOffered('patrol', k)) };
  return out;
}
"""


def limits_in_force(bridge):
    """The limits of an order in force, on its plan's paper (decision 0222, "As built: step 4, the table"): the page holds the
    LIMITS part of the plan's paper, its own paper for a limit changed, the way to open the plan at a limit, a base's reserve and
    SIGNED's words; the pure pieces (what a signed limit says, the body a line sends) are run in node; and the engine takes what
    the page sends, a limit changed or cleared on an order in force, one by itself, and a base's reserve."""
    import re
    print("-- the limits of an order in force: the plan's paper, the paper for a change, and the engine taking it", flush=True)
    text = page_text()
    plan = text[text.index("// ---- the plan's paper as one tree ----"):text.index("// ---- the dry run (decisions")]
    check("function planLimits(top)" in plan and "function limitJump(kind)" in plan and "function readPlan(root, focus, limitFocus)" in plan and "limitFocus.kind" in plan and "'LIMITS'" in plan
          and "doc.appendChild(planLimits(top))" in plan and "'Order ' + top.number + ' · given day ' + top.set_day" in plan and "limited by you" not in plan and "of the staff\\'s choosing" not in plan,
          "the plan's paper has a LIMITS part after its head line, which no longer says the risk or whether the forces are limited, and opens at a limit (readPlan's third argument)")
    check("'SET IT'" not in plan and "TRY IT FIRST" in plan and "'Not before day'" in plan and "'Pursuit'" in plan,
          "the plan's RISK AND TIMING keeps TRY IT FIRST, the not-before what-if and the pursuit, and has no SET IT: the risk is changed in LIMITS")
    check("openPaper('limit'" in text and "function openLimitPaper(root, key, back)" in text and "function askLimitPreview()" in text and "paper.kind === 'limit'" in text and "'Change the limits of '" in text and "limReset(l, key)" in text,
          "a limit is changed on the one order paper, as its own kind: the order named by its words and linked, the line, the staff's reading, a signature")
    check("data-key" in plan or "row.dataset.key = key" in plan, "each line of LIMITS is a row with its key, so that a link can scroll to it and mark it")
    check("'Set by us: '" in plan and "'From your order: '" in text and "limitJump(x.group" in text and "limitNotes(t, i, byNum)" in plan,
          "a task says what the staff set on it, and what it reads from the order, linked to that order's LIMITS line")
    check("function reserveLine(body, b)" in text and "Kept in reserve: " in text and "limit: 'reserve', base: n, supply_t: String(sv), fuel_t: String(fv)" in text and "reserveLine(body, b);" in text
          and "'Change what is kept in reserve at '" in text and "'Sign the reserve at '" in text, "an own base's card says what it keeps in reserve, with CHANGE and two whole-number fields in tons and SIGN, labelled")
    signed = cut_function(text, "  function signedLine(e) {")
    check("orderCap(c.intent)" in signed and "limitSignedPart(intentKindOf(c.intent), c)" in signed and "'Order ' + c.intent" not in signed and "kept in reserve" in signed and "pursuit " in signed and "': withdrawn'" in signed,
          "SIGNED says a limit, a pursuit and a withdrawal by the order's words, never by its number, and a reserve by the base's name")
    model = text[text.index("  var LIMITS_OFFERED"):text.index("  // ---- end of the limits model ----")]
    code = "".join(cut_function(text, f"  function {h}(") + "\n" for h in ["cleanName", "num", "hexDist", "hexWords"]) + model + LIMITS_FORCE_IN_NODE
    said = run_in_node(code, None)
    check(said["cleared"] == "Forces: left to the staff" and said["area"] == "Keep within: not set" and said["targets"] == "Strike first: not set",
          f"a limit cleared is said as left to the staff (the forces) or not set (any other) ({said['cleared']}; {said['area']}; {said['targets']})")
    check(said["forces"] == "Ships and forces: Task Force 17, from where they lie · Air groups: None" and said["risk"] == "Risk: press" and said["rank"] == ["ranked first", "ranked third", "not ranked"],
          f"a limit set is said in the table's words, a rank as first, second and so on ({said['forces']}; {said['rank']})")
    check(said["bodies"] == [{"limit": "forces", "cleared": True}, {"limit": "area", "cleared": True}, {"limit": "protected", "ships": []}, {"limit": "targets"}, {"limit": "risk", "risk": "balanced"}],
          f"a limit wholly left to the staff or not set sends the body that clears it ({said['bodies']})")
    check(said["partsBefore"] == ["Ships and forces: Task Force 17, from where they lie", "Supplied from: Port Moresby", None] and said["afterReset"] == {"limit": "forces", "source": 1} and said["afterBoth"] == {"limit": "forces", "cleared": True},
          f"one forces line put back leaves the others, and all of them put back clears the limit ({said['afterReset']}; {said['afterBoth']})")
    check(said["groups"] == ["forces", "forces", "area", "risk"], "the forces lines are one limit, and every other line is its own")
    check(said["offered"]["deny"] == ["ships", "air_groups", "targets", "risk"] and "area" in said["offered"]["take"] and "knowledge" in said["offered"]["take"] and said["offered"]["patrol"] == ["submarines"],
          f"each kind of order shows the lines it offers ({said['offered']})")
    # The engine takes what the page sends.
    check(begin(bridge, "coral-sea", "person", "engine") == {"ok": True}, "begun: the Coral Sea, the person Allied")
    person = Person(bridge.table)
    deny = [{"limit": "forces", "task_forces": [1], "ships": [], "none_of": ["air_groups"], "in_place": True}]
    order = {"command": "set_intent", "intent_kind": "deny", "hex": [-18, -1], "distance": 4, "limits": deny}
    shown = person.call("preview", order)["ok"]
    check(person.call("approve", {"preview": shown["preview"]})["ok"].get("limits_queued") == 1, "a deny with Task Force 17 in place is signed")
    check(person.call("end_day")["ok"].get("resolved"), "the day ends and the order is in force")
    state = person.call("command_state")["ok"]
    mine = [i for i in state["intents"] if i["number"] == 1][0]
    check(mine["limits"]["forces"]["task_forces"] == [1] and mine["limits"]["forces"]["in_place"] is True and mine["limits_read_up"]["forces_from"] == 1,
          "the order in force shows its forces limit, and that it is read from itself")
    clear = person.call("preview", {"command": "set_limit", "limit": "forces", "intent": 1, "cleared": True})["ok"]
    check(clear.get("status") != "refused" and "tree" in (clear.get("with_change") or {}), f"clearing the forces limit of an order in force is read by the staff and not refused ({clear.get('status')})")
    given = person.call("approve", {"preview": clear["preview"]})["ok"]
    check(given.get("status") == "queued", f"and is signed ({given.get('status')})")
    check(person.call("end_day")["ok"].get("resolved"), "the day ends")
    after = [i for i in person.call("command_state")["ok"]["intents"] if i["number"] == 1][0]
    check(after["limits"]["forces"] is None, f"the order's forces limit is left to the staff ({after['limits']['forces']})")
    targets = person.call("preview", {"command": "set_limit", "limit": "targets", "intent": 1, "kinds": ["carrier"], "waters_first": True})["ok"]
    check(targets.get("status") != "refused", f"strike first, with these waters first, is read on an order in force ({targets.get('status')})")
    queued = person.call("set_limit", {"limit": "reserve", "base": 1, "supply_t": "100", "fuel_t": "0"})["ok"]
    check(queued.get("status") == "queued", f"a base's reserve is signed ({queued.get('status')})")
    held = person.call("queued")["ok"]
    mine = [e for e in held["entries"] if e["command"]["kind"] == "set_limit" and e["command"]["limit"] == "reserve"]
    check(len(mine) == 1, "and is under SIGNED")
    taken = person.call("take_back", {"queue": mine[0]["place"]["queue"], "number": mine[0]["place"]["number"], "as_of": held["as_of"]})["ok"]
    check(taken.get("status") != "refused" and person.call("queued")["ok"]["entries"] == [], "and taken back")
    check(post(bridge.table + "/new") == {"ok": True}, "the game is put away")


RANKS_IN_NODE = r"""
function main() {
  const out = {};
  // Case 1: three ranked, the third moved to the top.
  out.third_up = rankSends([1, 2, 3], [3, 1, 2], { 1: 1, 2: 2, 3: 3 });
  // Case 2: two ranked and one not; the first two swap, the unranked stays below.
  out.swap = rankSends([1, 2, 3], [2, 1, 3], { 1: 1, 2: 2, 3: null });
  // Case 3: an unranked one moved to the top of those ranked.
  out.unranked_up = rankSends([1, 2, 3], [3, 1, 2], { 1: 1, 2: null, 3: null });
  // Case 4: nothing moved.
  out.none = rankSends([1, 2], [1, 2], { 1: 1, 2: 2 });
  // Case 5: moved and moved back.
  out.back = rankSends([4, 5, 6], [4, 5, 6], { 4: null, 5: null, 6: null });
  return out;
}
"""


def the_orders_paper(bridge):
    """THE ORDERS (decision 0222, step 4, the designer's answer 3), by the page's text, by the pure ordering run in node, and through
    the bridge: the paper opens from YOUR ORDERS and lists the orders in rank; each rank is its own `priority` limit under one
    SIGN AND SEND (a preview takes no batch of them, so no reading of the whole is shown); SIGNED groups the ranks as one entry with
    one TAKE BACK; and the engine takes the ranks, takes them back and puts them in force."""
    print("-- THE ORDERS: the paper, the ranks sent one by one, and the engine taking them", flush=True)
    text = page_text()
    orders = cut_function(text, "  function readOrders(focus) {")
    draw = cut_function(text, "  function drawOrders(focus) {")
    signed = cut_function(text, "  function showSigned() {")
    check("readOrders = tracked('orders', readOrders)" in text and "sheetAs('THE ORDERS')" in orders and "api('staff_orders')" in orders and "'THE ORDERS'" in cut_function(text, "  function showOrders() {")
          and "readOrders();" in cut_function(text, "  function showOrders() {"),
          "YOUR ORDERS has a THE ORDERS button, which opens the paper in the sheet; the staff's orders are read once when it opens")
    check("'Waits for your leave'" in text and "'Launched'" in text and "'Cannot be met'" in text and "'Preparing'" in text and "'In force'" in text and "el('span', 'state', 'Signed')" in draw and "el('div', 'work', actsWords(e))" in draw
          and "limitsLine(i.kind, limFromState(i.limits))" in draw and "limFromBodies(lims)" in draw and "readPlan(n)" in draw and "openOrder(c.intent)" in draw,
          "each line has its state, its limits in a line and a link to its plan, or for one signed its entry under SIGNED")
    check("'Rank ' + lowerFirst(words) + ' ' + d[2]" in draw and "'higher'" in draw and "'lower'" in draw and "e.altKey" in draw and "'ArrowUp'" in draw and "'ArrowDown'" in draw
          and "focus.at" in draw and "'WITHDRAW'" in draw and "act('withdraw_intent', { intent: n }" in draw and "'Ranks changed'" in draw and "'SIGN AND SEND'" in draw and "'PUT BACK'" in draw,
          "an order in force is ranked with two labelled buttons or with Alt and the arrow keys, the focus staying where it was, and withdrawn; a change shows SIGN AND SEND and PUT BACK")
    check("'Not ranked'" not in draw and "rankNow(a) - rankNow(b) || a - b" in draw and "pend.length" in draw and "ro.before.slice().sort" in draw and "takeBackEntries(pend.slice().reverse())" in draw and "'Signed · ' + actsWords(pend[pend.length - 1])" in draw,
          "ranks signed and not in force show the one list in the signed order with Signed at its head and one TAKE BACK, without the buttons that move a line")
    # One list (the designer, Nov 29, 2026): every order of the commander's, signed ones in their place, numbered in the order served
    check("(all || !soon[i.number])" in cut_function(text, "  function ordersOfCommander(all) {") and "!soon[i.number]" in cut_function(text, "  function showOrders() {")
          and "signedOrders().forEach" in cut_function(text, "  function signedNumbers() {") and "mine = ordersOfCommander(true)" in draw
          and "'ordrule'" not in draw and "(k + 1) + '.'" in draw and "'TAKE BACK'" in draw and "'RANK HIGHER'" in draw and "'RANK LOWER'" in draw
          and "a.number - b.number" in cut_function(text, "  function readRanks() {"),
          "THE ORDERS is one list under no heading, each line numbered by its place: by rank, then the rest by number, an order signed and not yet acted on in its place with TAKE BACK; YOUR ORDERS leaves that one to SIGNED")
    drag = cut_function(text, "  function dragOrder(grip, row, n, doc) {")
    check("dragOrder(grip, row, n, doc)" in draw and "'pointerdown'" in drag and "setPointerCapture" in drag and "dropPlace(" in drag and "moveOrderTo(n, put)" in drag and "'pointercancel'" in drag
          and "touch-action: none" in text and "drawOrders({ n: n, at: 'line' })" in cut_function(text, "  function moveOrderTo(n, to) {") and "api(" not in drag,
          "a line is dragged by its grip to another place with the pointer; letting go moves it as the buttons do and sends nothing")
    got = run_in_node(cut_function(text, "  function dropPlace(mids, y) {") + "\nfunction main() { return [dropPlace([10, 30, 50], 0), dropPlace([10, 30, 50], 20), dropPlace([10, 30, 50], 60), dropPlace([], 5)]; }", None)
    check(got == [0, 1, 3, 0], f"a line dropped above every other goes first, between two goes between them, below all goes last ({got})")
    send = cut_function(text, "  function sendRanks(go, back) {")
    check("api('set_limit', b)" in send and "rankSends(ro.before, ro.now, ro.rankOf)" in send and "'NOT SENT'" in draw and "preview" not in send and "propose" not in send and "staff" not in send.lower(),
          "SIGN AND SEND sends each rank as its own set_limit, says NOT SENT for one refused, and asks the staff for no reading of the whole")
    check("isRankEntry(e)" in signed and "rankLine(ranksOf[" in signed and "takeBackEntries(group)" in signed and "'Ranks: '" in text and "ORDINAL[rank - 1]" in text,
          "SIGNED groups the priority limits queued together as one line, \"Ranks: first: ...; second: ...\", with one TAKE BACK that takes each back")
    check("limit: 'priority'" in text and "draft.priority" not in text, "THE ORDERS sends limit: 'priority'")
    # the pure ordering, in node
    code = cut_function(text, "  function rankSends(before, after, rankOf) {") + "\n" + RANKS_IN_NODE
    got = run_in_node(code, None)
    check(got["third_up"] == [{"limit": "priority", "intent": 3, "rank": 1}, {"limit": "priority", "intent": 1, "rank": 2}, {"limit": "priority", "intent": 2, "rank": 3}],
          f"the third of three ranked orders put first sends all three ranks ({got['third_up']})")
    check(got["swap"] == [{"limit": "priority", "intent": 2, "rank": 1}, {"limit": "priority", "intent": 1, "rank": 2}] and got["none"] == [] and got["back"] == [],
          f"two swapped sends two ranks and the unranked one below is left alone; nothing moved sends nothing ({got['swap']})")
    check(got["unranked_up"] == [{"limit": "priority", "intent": 3, "rank": 1}, {"limit": "priority", "intent": 1, "rank": 2}, {"limit": "priority", "intent": 2, "rank": 3}],
          f"an unranked order moved to the top is ranked first, the ranked one it passed moves to second, and the unranked one it passed is ranked third ({got['unranked_up']})")
    # through the bridge, on the 39 days
    check(begin(bridge, "guadalcanal-39-days", "person", "engine") == {"ok": True}, "begun: the 39 days, the person Allied")
    person = Person(bridge.table)
    for order in ({"command": "set_intent", "intent_kind": "control_island", "island": 1},
                  {"command": "set_intent", "intent_kind": "deny", "hex": [2, -4], "distance": 3}):
        shown = person.call("preview", order)["ok"]
        check(shown.get("status") != "refused", f"{order['intent_kind']}: the order is read ({shown.get('status')})")
        check(person.call("approve", {"preview": shown["preview"]})["ok"].get("status") == "queued", f"{order['intent_kind']}: and signed")
    check(person.call("end_day")["ok"].get("resolved"), "the day ends and both orders are in force")
    mine = [i for i in person.call("command_state")["ok"]["intents"] if i["in_force"] and i.get("parent") is None and i.get("maker") == "commander"]
    first, second = sorted(i["number"] for i in mine)[:2]
    check(len(mine) >= 2 and all(i["limits"]["priority"] is None for i in mine), f"two orders of the commander's are in force, neither ranked ({[i['number'] for i in mine]})")
    for body in ({"limit": "priority", "intent": second, "rank": 1}, {"limit": "priority", "intent": first, "rank": 2}):
        sent = person.call("set_limit", body)["ok"]
        check(sent.get("status") == "queued", f"the rank {body['rank']} of order {body['intent']} is signed ({sent.get('status')})")
    held = person.call("queued")["ok"]
    ranks = [e for e in held["entries"] if e["command"].get("limit") == "priority"]
    check(len(ranks) == 2, "the queue holds both ranks, each its own entry")
    for entry in reversed(ranks):
        held = person.call("queued")["ok"]
        taken = person.call("take_back", {"queue": entry["place"]["queue"], "number": entry["place"]["number"], "as_of": held["as_of"]})["ok"]
        check(taken.get("status") != "refused", "a rank is taken back, the later first, then the earlier")
    check(person.call("queued")["ok"]["entries"] == [], "the queue is empty after both are taken back")
    for body in ({"limit": "priority", "intent": second, "rank": 1}, {"limit": "priority", "intent": first, "rank": 2}):
        check(person.call("set_limit", body)["ok"].get("status") == "queued", f"the rank {body['rank']} is signed again")
    check(person.call("end_day")["ok"].get("resolved"), "the day ends and the ranks are in force")
    state = person.call("command_state")["ok"]["intents"]
    rank = {i["number"]: i["limits"]["priority"] for i in state if i["number"] in (first, second)}
    check(rank == {second: 1, first: 2}, f"the command state shows the ranks on the right orders ({rank})")
    # what the staff said of it: any reason that lists a priority among its limits, over the days that follow (none is required)
    found = total = 0
    for _ in range(5):
        check(person.call("end_day")["ok"].get("resolved"), "a day ends")
        so = person.call("staff_orders")["ok"]
        reasons = [o["reason"] for o in (so.get("orders") or []) + (so.get("commands") or []) if o.get("reason")] + list(so.get("no_orders") or [])
        total += len(reasons)
        found += sum(1 for r in reasons if any((l or {}).get("kind") == "priority" for l in (r.get("limits") or [])))
    print(f"   found: {found} of {total} reasons over five days list a priority limit", flush=True)
    check(post(bridge.table + "/new") == {"ok": True}, "the game is put away")


def reason_limits_as_links(bridge):
    """A reason's limits are links (decision 0222, rules 11, 12 and 17): by the page's text, by the words of each kind run in node, and
    through the bridge, where the engine's real reasons are asked for and put through the page's own `proposedTree`. What is chosen: the
    engine's `limits` list on a reason is what the page reads (nothing in the page reads limit words out of a reason's text); the link
    in a browser is tried by hand."""
    import re
    print("-- a reason's limits are links: the words, where a link goes, and the engine's reasons through proposedTree", flush=True)
    text = page_text()
    words = text[text.index("  var LIMIT_LINK ="):text.index("  function limitLinkWords(")] + cut_function(text, "  function limitLinkWords(") + "\n" + cut_function(text, "  function limitInState(")
    blocks = [cut_function(text, h) for h in ("  function limitLinks(", "  function openLimit(", "  function limitSetOn(")]
    check("function limitLinkWords(" in text and "function openLimit(" in text and "'YOUR LIMITS'" in text and "block('YOUR LIMITS', limitLinks(t.reasons, PAPER_ROOT, t.n))" in cut_function(text, "  function whyView("),
          "the page has limitLinkWords, openLimit and a YOUR LIMITS block in WHY, which gives limitLinks the task's own number")
    check("'YOUR LIMITS'" in cut_function(text, "  function reasonView(") and "limitLinks([r], null, null)" in cut_function(text, "  function reasonView("),
          "a reason laid out for an interrupt or the war diary has the same YOUR LIMITS block, under no task's line")
    check("  function limitLinks(reasons, intoRoot, own) {" in text and "WHY_OWN" not in text,
          "limitLinks is given the number of the line it is drawn under as its third argument: the page keeps no variable for it")
    check(not any(re.search(r"\.exec\(|\.test\(|\.match\(|\.replace\(", b) for b in blocks) and all("worked" not in b and "binding" not in b and "would_change" not in b for b in blocks),
          "the code that makes the links reads the engine's `limits` list: no pattern is run on a reason's words")
    check("readPlan(found.root, found.task !== found.root ? found.task : null, { kind: l.kind })" in blocks[1] and "readOrders({ n: l.intent" in blocks[1] and "see(" in blocks[1]
          and "openOrder(l.intent)" in blocks[1] and "Tear up this order to read about your other order?" in blocks[1] and "isDraftNo(l.intent)" in blocks[1],
          "a link goes to the draft's LIMITS part, THE ORDERS, the base's card, the plan of an order in force at that limit, or the order's entry under SIGNED, and asks before tearing up a draft")
    code = "function nm(h) { return M.names[h] || h; }\n" + words + r"""
function main() {
  const kinds = ['forces', 'source', 'area', 'targets', 'risk', 'priority', 'protected', 'not_before', 'wait_for', 'after', 'knowledge'], out = {};
  kinds.forEach(k => { out[k] = [limitLinkWords(k, true), limitLinkWords(k, false)]; });
  out.reserve = [limitLinkWords('reserve', true, 1), limitLinkWords('reserve', true, 'base:1')];
  out.state = [limitInState('forces', { forces: { none_of: ['ships'] } }), limitInState('forces', { forces: {} }), limitInState('forces', null), limitInState('source', { forces: { source: 3 } }),
               limitInState('area', { area: [] }), limitInState('priority', { priority: 0 }), limitInState('protected', { protected: [] }), limitInState('targets', { targets: { kinds: ['carrier'] } })];
  return out;
}
"""
    got = run_in_node(code, None)
    want = {"forces": ["the forces you named", "the forces it may use"], "source": ["the base it is supplied from", "a base to supply it from"],
            "area": ["the waters you kept it within", "waters to keep it within"], "targets": ["what it strikes first", "what it strikes first"],
            "risk": ["the risk you set", "its risk"], "priority": ["its rank", "its rank"], "protected": ["the ships you protected", "ships to protect"],
            "not_before": ["the day it waits for", "a day to wait for"], "wait_for": ["what it waits for", "a force or unit to wait for"],
            "after": ["the order it waits on", "an order to wait on"], "knowledge": ["what must be known first", "what must be known first"],
            "reserve": ["the reserve kept at Lunga", "the reserve kept at Lunga"]}
    check(all(got[k] == v for k, v in want.items()), "each kind of limit is said in the table's words, set and not set, and a reserve by the base's name")
    check(not any(re.search(r"limit|intent|\d", w, re.I) for v in want.values() for w in v), "and none of those words says \"limit\", \"intent\" or a number")
    check(got["state"] == [True, False, False, True, False, True, False, True], f"whether a limit is set is read from the command state's own shape ({got['state']})")
    # through the bridge: the engine's reasons, with what each carries
    heads = ["commas", "cleanName", "orderWords", "plainCounts", "plainWords", "nameText", "intentWords", "reasonWords", "tidyWorked", "paperPre", "shareWords", "tiredBit",
             "paperText", "plainFact", "cautionPart", "cautionWords", "cautionTexts", "cutTop", "sayIntent", "newTask", "taskHex", "labelPlain", "arcsFrom", "finishTask",
             "threatsOf", "proposedTree", "draftTop", "readingTop"]
    code = "const config = { islands: [{ number: 1, name: 'New Guinea' }] }; let hexRaw = false, PAPER_TASKS = null; M.forces = [{ task_force: { handle: 'task_force:1', name: 'Task Force 17' } }]; M.bases = []; M.enemyBases = []; M.names['task_force:1'] = 'Task Force 17'; M.names['base:1'] = 'Port Moresby';\n"
    code += "function dateOf() { return ''; } function num(h) { return parseInt(String(h).split(':')[1], 10); }\n" + re.search(r"  var WORD = .*\n", text).group(0)
    code += "".join(cut_function(text, f"  function {h}(") + "\n" for h in heads)
    code += r"""
function main(input) {
  const w = input.with_change, pr = { tree: w.tree, would_hand_in: w.would_hand_in, stations: null, reason: w.reason }, e = [input.shown, input.end];
  const top = draftTop(e, input), root = proposedTree(top, {}, pr), all = [root], kept = [];
  for (let i = 0; i < all.length; i++) { all[i].kids.forEach(k => all.push(k)); }
  all.forEach(t => t.reasons.forEach(r => (r.limits || []).forEach(l => kept.push(l))));
  return { kept: kept, tasks: all.length, number: top.number };
}
"""

    def reasons_of(answer):
        w = answer["with_change"]
        found = [("the reason", w.get("reason"))]
        found += [("a reason of no order", r) for r in (w.get("would_hand_in") or {}).get("no_orders") or []]
        found += [("an order's reason", o.get("reason")) for o in (w.get("would_hand_in") or {}).get("orders") or []]
        found += [("a task's reason", s.get("reason")) for s in (w.get("tree") or {}).get("sub_intents") or []]
        return [(k, r) for k, r in found if isinstance(r, dict)]

    check(begin(bridge, "coral-sea", "person", "engine") == {"ok": True}, "begun: the Coral Sea, the person Allied")
    person = Person(bridge.table)
    end = {"intent_kind": "deny", "hex": [-18, -1], "distance": 4}
    attempts = [[{"limit": "forces", "none_of": ["ships", "air_groups"]}], [{"limit": "forces", "none_of": ["air_groups"]}]]
    answer, mine = None, []
    for limits in attempts:
        answer = person.call("preview", dict(command="set_intent", limits=limits, **end))["ok"]
        check(answer.get("status") != "refused" and answer.get("with_change"), f"the deny is read with {limits[0]['none_of']} none")
        mine = [l for _, r in reasons_of(answer) for l in (r.get("limits") or []) if l.get("kind") == "forces" and l.get("intent") == answer["intent"]]
        if mine:
            break
    every = reasons_of(answer)
    carrying = [(k, [l.get("kind") for l in r.get("limits") or []]) for k, r in every if r.get("limits")]
    kinds = sorted({l.get("kind") for _, r in every for l in r.get("limits") or []})
    print(f"   found: {len(carrying)} of {len(every)} reasons carry limits; kinds {kinds}; the draft is order {answer['intent']}", flush=True)
    check(mine, "the engine's reasons name the forces limit on the draft's own number: {kind: forces, intent: <the draft>}")
    check(all(set(l) <= {"kind", "intent", "base"} for _, r in every for l in r.get("limits") or []), "every limit a reason carries is {kind, intent} or {kind: reserve, base}")
    seen = run_in_node(code, dict(answer, end=end))
    check(seen["number"] == answer["intent"] and {"kind": "forces", "intent": answer["intent"]} in seen["kept"],
          f"proposedTree keeps the forces limit in a task's reasons ({len(seen['kept'])} limits over {seen['tasks']} tasks)")
    check(post(bridge.table + "/new") == {"ok": True}, "the game is put away")
    # the hold of Lunga: its reason, where it names no source, says which limit would give it one
    check(begin(bridge, "eastern-solomons-five-days", "person", "engine") == {"ok": True}, "begun: the Eastern Solomons in five days, the person Allied")
    person = Person(bridge.table)
    lunga = [b["base"]["handle"] for b in person.call("list_bases")["ok"]["bases"] if b["base"]["name"] == "Lunga"]
    check(lunga, "Lunga is among the side's bases")
    held = person.call("preview", {"command": "set_intent", "intent_kind": "hold", "base": int(lunga[0].split(":")[1])})["ok"]
    check(held.get("status") != "refused" and held.get("with_change"), "the hold of Lunga is read")
    every = reasons_of(held)
    sources = [(k, l) for k, r in every for l in r.get("limits") or [] if l.get("kind") == "source"]
    print(f"   found: the hold of Lunga: {sum(1 for _, r in every if r.get('limits'))} of {len(every)} reasons carry limits; "
          f"kinds {sorted({l.get('kind') for _, r in every for l in r.get('limits') or []})}; source on {[k for k, _ in sources]}", flush=True)
    texts = [r.get("worked", "") for _, r in every]
    print("   found: " + " | ".join(t[:160] for t in texts if "source" in t or "supply" in t), flush=True)
    check(sources and all(l.get("intent") == held["intent"] for _, l in sources) or any("chose the source of supply" in t or "lives on what it has" in t for t in texts),
          "the hold with no source named: the table's game has the staff choose its sources (decision 0228), so its reasons say which base it chose, or that the place lives on what it has")
    check(post(bridge.table + "/new") == {"ok": True}, "the game is put away")


def midway_on_its_chart(bridge):
    """What the Midway game gives the page that the old map's games did not, and
    that the page words as it should (the mends of "Table: Midway on its own chart").
    The words themselves are the page's, seen in a browser; here the game is checked to
    give each case, and the page to hold the wording that answers it."""
    print("-- Midway: the cases its cards and papers meet", flush=True)
    page = get(bridge.table + "/")
    check(begin(bridge, "midway", "person", "engine") == {"ok": True}, "Midway begun, the person Allied")
    frame = get(bridge.table + "/frame")
    check(frame and frame["west"] == 163 and frame["east"] == 194, "the bridge serves the Midway map's frame, across the date line (163 to 194)")
    names = {n["name"]: n for n in get(bridge.table + "/names")}
    check(-166.211 + 360 > frame["east"] - 0.5, "French Frigate Shoals lies within half a degree of the chart's eastern edge")
    check("edge = 80" in page and "c = [Math.max(edge + half, Math.min(W - edge - half, c[0])), c[1]]" in page and "French Frigate Shoals" in names,
          "and the page sets a name near the edge inside the chart, not cut by its border")
    person = Person(bridge.table)
    bases = person.call("list_bases")["ok"]["bases"]
    air = [g for g in person.call("get_briefing", {"text": False})["ok"]["air_groups"] if (g.get("location") or {}).get("handle") == "base:1"]
    check(bases[0]["base"]["name"] == "Midway" and bases[0]["airfield_size"] == 0 and len(air) == 7,
          "Midway has no airfield size on the map and seven air groups flying from it")
    check("M.air.some(function (x) { return x.location && x.location.handle === h; }) ? null : 'none'" in page,
          "and the page's base card says no 'Airfield: none' for a base with aircraft flying from it")
    check(begin(bridge, "midway", "engine", "person") == {"ok": True}, "Midway begun, the person Japanese")
    person = Person(bridge.table)
    shown = json.dumps(person.call("preview", {"command": "set_intent", "intent_kind": "take_place", "base": 1}))
    check("land_unit:2 (2nd Combined Special Naval Landing Force)" in shown and "8.8 kn" in shown,
          "the staff's words for the take name a unit whose name begins with a figure, and give a speed with a decimal")
    check("([A-Z0-9][\\w .'’-]*?) \\(\\1\\)" in page and "(\\d+\\.\\d+)(?!\\w|\\.\\d)" in page,
          "and the page says such a name once and shows every figure whole")
    carriers = person.call("get_entity", {"handle": "task_force:1"})["ok"]["entity"]["ships"]
    check(any(" (" in str(s.get("class")) for s in carriers), "a Japanese carrier's class carries a note in brackets")
    check(".replace(/ \\([^()]*\\)/g, '')" in page, "and the page names the class without it")
    # The boats of each game (decisions 0225 and 0227): each seat has its own boats and none of the other's, and a boat takes a
    # station order.
    for gid, allied, japanese in BOATS_ON_DAY_1:
        for seat, want in (("allied", allied), ("japanese", japanese)):
            check(begin(bridge, gid, "person" if seat == "allied" else "engine", "engine" if seat == "allied" else "person") == {"ok": True},
                  f"{gid} begun, the person {seat.capitalize()}, for the boats")
            boats = Person(bridge.table).call("list_forces")["ok"].get("submarines", [])
            check([(b["submarine"].get("name"), b["state"]) for b in boats] == want,
                  f"{gid}: the {seat.capitalize()} seat has its own {len(want)} boats, those that have entered on station, and nothing of the other side's ({[b['submarine'] for b in boats]})")
    check(begin(bridge, "midway", "person", "engine") == {"ok": True}, "Midway begun again, the person Allied, for a station order")
    order = Person(bridge.table).call("issue_orders", {"orders": [{"unit": "submarine:3", "order": {"kind": "station", "hex": [5, -3]}}]})["ok"]
    check(order["results"][0]["status"] == "queued", "a direct order gives a boat of Midway's a station")
    check("base_attacked_against: 'bombing of a base'" in page and "(n === 1 ? 'report' : 'reports')" in page,
          "the plot folds the rest of a kind of report under a plain name, not the event's own")


def person_against_agent(bridge, hold):
    print("-- a person against an agent: the 39 days, the person Allied", flush=True)
    check(begin(bridge, "guadalcanal-39-days", "person", "agent") == {"ok": True}, "begun")
    person = Person(bridge.table)
    door = get(bridge.table + "/agent?side=japanese")["ok"]["door"]
    agent = Agent(door)
    config = get(bridge.table + "/config")
    check(config["versus"] == {"other": "japanese", "inside_day": False} and "watch" not in config,
          "the page is told it is a game against an agent, and of no watcher")
    check(config["directives"] and config["directives"][0]["from"].startswith("Commander in Chief, U.S."),
          "the page is given its own side's directives")

    # Not yet at its seat, until the door's first call.
    standing = get(bridge.table + "/standing")["ok"]
    other = [s for s in standing["seats"] if s["seat"] == "japanese"][0]
    check(other == {"seat": "japanese", "at_seat": False, "waited_for": True},
          "the other side is \"not yet at its seat\", and nothing more is said of it")
    words = get(door + "/instructions")["ok"]["instructions"]
    check("no one else at the clock" in words and "any call, not only a call of time, may be held" in words
          and "watcher" not in words, "the door's opening words: both commanders, any call may be held, no watcher")
    tools = [t["name"] for t in get(door + "/tools")["ok"]["tools"]]
    check("wait" in tools and "run" in tools, f"the door lists its seat's tools and wait ({len(tools)})")
    other = [s for s in get(bridge.table + "/standing")["ok"]["seats"] if s["seat"] == "japanese"][0]
    check(other["at_seat"] is True, "after the door's first call the agent is at its seat")

    # The sides kept apart: every watcher request refused, nothing of the agent's side.
    mine = {f["task_force"]["name"] for f in person.call("list_forces")["ok"]["task_forces"]}
    theirs = {f["task_force"]["name"] for f in agent.call("list_forces")["ok"]["task_forces"]}
    check(mine and theirs and not mine & theirs, f"the person's forces and the agent's are apart ({len(mine)} and {len(theirs)})")
    check(http("GET", bridge.table + "/seat_calls?side=japanese")[0] == 403, "the watcher's seat_calls is refused")
    check(http("GET", bridge.table + "/seat_calls?side=allied")[0] == 403, "the watcher's seat_calls of his own side is refused too")
    check(http("POST", bridge.table + "/step", {})[0] == 403, "the watcher's step is refused")
    for side in SIDES:
        answer = person.raw("get_briefing", {"text": False}, side=side)
        check("refused" in answer and "no watcher" in answer["refused"], f"a watcher's read from the {side} side is refused")
    check(get(bridge.table + "/tools?side=japanese") == get(bridge.table + "/tools"), "/tools gives the seat's own list whatever is asked")
    check(person.call("get_briefing", {"text": False})["ok"]["heading"]["side"] == "allied", "the person's briefing is his own side's")
    text = json.dumps(get(bridge.table + "/config")) + json.dumps(get(bridge.table + "/standing"))
    check(not any(name in text for name in theirs), "neither the config nor the standing names anything of the agent's side")

    # A call of time held: from the moment it is sent, every call the page makes on load and on refresh
    # is answered (as his own side), before the door's wait is up and after.
    t = later(person.raw, "run", {"days": 1})
    check(wait_until(lambda: [s for s in get(bridge.table + "/standing")["ok"]["seats"] if s["seat"] == "allied"][0].get("held")),
          "the standing tells the page its call is held")
    for when in ("at once", "after the door's wait"):
        if when != "at once":
            t.join(hold + 30)
        for path in ("/config", "/map", "/standing", "/tools"):
            check(http("GET", bridge.table + path)[0] == 200, f"on load while held ({when}): {path} answered")
        for tool, arguments in PAGE_LOAD_CALLS:
            answer = person.raw(tool, arguments)
            if tool in NOT_WHILE_HELD:
                # Not a watcher's read: refused while held, and the page does without (SIGNED is empty then; nothing can be signed).
                check("refused" in answer, f"on load and refresh while held ({when}): {tool} is refused, and the page does without it")
            else:
                check("ok" in answer, f"on load and refresh while held ({when}): {tool} answered")
    check(t.answer.get("waiting") is True, f"the person's run, the agent not finished, answers that it waits after {min(hold, 20)} s")
    # A page loaded again picks the wait up, and is answered when the clock moves.
    reloaded = later(person.call, "wait")
    time.sleep(0.5)
    check(reloaded.is_alive() or reloaded.answer.get("ok") is None, "a reloaded page's wait is held")
    standing = get(bridge.table + "/standing")["ok"]
    check(standing["waiting_for"] == ["japanese"], "the standing says the other commander is waited for")
    while_held = {f["task_force"]["name"] for f in person.raw("list_forces")["ok"]["task_forces"]}
    check(while_held == mine, "while held, the person reads his own forces (the watcher's read of his side)")
    check("refused" in person.raw("preview", {"command": "set_leave", "leave": "launch", "given": True}),
          "while held, a preview is refused")
    check("refused" in person.raw("issue_orders", {"orders": []}), "while held, an order is refused")
    check(get(bridge.table + "/standing")["ok"]["clock"]["day"] == 1, "the clock has not moved")
    agent_end = agent.through("end_day", {"reason": "nothing yet"})
    check(agent_end["ok"]["resolved"] is True and agent_end["ok"]["day"] == 1, "the agent finishes; the bridge steps; its end_day answered")
    reloaded.join(60)
    answer = reloaded.answer["ok"]
    check(answer["kind"] == "run" and answer["days_resolved"]["count"] == 1,
          "the reloaded page's wait is answered when the clock moves: his run's answer, one day")
    check("refused" in person.raw("wait"), "once given, nothing waits")

    # A few days: the agent ready for three, the person a day at a time.
    a = later(agent.through, "run", {"days": 3})
    for day in (2, 3, 4):
        r = person.call("run", {"days": 1})["ok"]
        check(r["days_resolved"]["last"] == day, f"day {day} resolved at the person's word, the agent still ready")
    a.join(60)
    check(a.answer["ok"]["days_resolved"]["count"] == 3, "the agent's run of three days answered after the third")
    check(get(bridge.table + "/standing")["ok"]["clock"]["day"] == 5, "the clock stands at day 5")
    check("refused" in post(bridge.table + "/restart"), "begin again is refused while the agent has lately called")

    # The agent's call held when a new game begins.
    held = agent.call("end_day")
    check(held.get("waiting") is True, "the agent's end_day, the person not finished, answers that it waits")
    inflight = later(agent.call, "wait")
    time.sleep(0.5)
    check(begin(bridge, "guadalcanal-39-days", "person", "agent") == {"ok": True}, "a new game is begun while the agent's call is held")
    inflight.join(30)
    check("ended" in inflight.answer.get("refused", "") and "new one" in inflight.answer["refused"],
          "the held call is answered that the game has ended and a new one begun")
    other = [s for s in get(bridge.table + "/standing")["ok"]["seats"] if s["seat"] == "japanese"][0]
    check(other["at_seat"] is False, "in the new game the agent is not yet at its seat")
    check(get(door + "/instructions")["ok"]["instructions"], "the same door serves the new game")
    check(get(bridge.table + "/standing")["ok"]["clock"]["day"] == 1, "the new game stands at day 1")
    check(agent.call("list_forces")["ok"]["task_forces"], "the agent reads its forces in the new game")

    # A held call answered "waiting", then a new game: its wait is told.
    check(agent.call("end_day").get("waiting") is True, "the agent's end_day waits again")
    check(post(bridge.table + "/new") == {"ok": True}, "New game ends it (the agent has lately called: New game is not bound)")
    told = agent.call("wait")
    check("ended" in told.get("refused", ""), "the agent's next wait is told the game has ended")
    check("no game is in hand" in agent.call("list_forces")["refused"], "and with no game in hand the door refuses")


def seat_mcp(bridge):
    print("-- seat_mcp.py at a door of a game against an agent", flush=True)
    check(begin(bridge, "eastern-solomons", "agent", "engine") == {"ok": True}, "the Eastern Solomons, an agent Allied, watched")
    door = get(bridge.table + "/agent?side=allied")["ok"]["door"]
    standing = get(bridge.table + "/standing")["ok"]
    check([s.get("at_seat") for s in standing["seats"] if s["seat"] == "allied"] == [False],
          "the watcher is told the agent is not yet at its seat")
    mcp = subprocess.Popen([sys.executable, os.path.join(HERE, "seat_mcp.py"), "--url", door],
                           stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True)
    try:
        def rpc(n, method, params):
            mcp.stdin.write(json.dumps({"jsonrpc": "2.0", "id": n, "method": method, "params": params}) + "\n")
            mcp.stdin.flush()
            return json.loads(mcp.stdout.readline())
        init = rpc(1, "initialize", {"protocolVersion": "2025-06-18", "capabilities": {}, "clientInfo": {"name": "check", "version": "0"}})
        check("any call, not only a call of time, may be held" in init["result"]["instructions"],
              "seat_mcp.py gives the door's words: any call may be held")
        names = [t["name"] for t in rpc(2, "tools/list", {})["result"]["tools"]]
        check("wait" in names, f"seat_mcp.py lists the door's tools ({len(names)}, wait among them)")
        brief = rpc(3, "tools/call", {"name": "get_briefing", "arguments": {}})["result"]
        check(brief["isError"] is False and "FLAG PLOT BRIEFING" in brief["content"][0]["text"], "seat_mcp.py gives the briefing as text")
    finally:
        mcp.stdin.close()
        mcp.wait(10)
    standing = get(bridge.table + "/standing")["ok"]
    check([s.get("at_seat") for s in standing["seats"] if s["seat"] == "allied"] == [True], "then it is at its seat")
    check(post(bridge.table + "/new") == {"ok": True}, "New game ends it")


# ---- decision 0232, step 3: the table of a plan the commander writes ----
#
# THE ARCHITECT'S STATEMENTS, written on Nov 27, 2026, before any code of step 3 (decision 0233, A, item 3), and amended the same day on
# the plan's review and the designer's answers ("Amended on review (Nov 27, 2026)" in the file named next). The plan they are of is in
# docs/decisions/as-built/0232-a-plan-the-commander-writes.md, "Planned: step 3"; "item N" below is an item of that section, and "rule N" a
# rule of decision 0232. Each function below is empty and fails "not built". A developer fills its body to the statements in its doc
# comment and changes no statement, no word in quotes and no expected value: one that cannot be filled as written goes back to the
# architect. `the_island_of_two_places` is called from main() from the island's pull request on; the five after it are called from main(),
# in the order they stand here and after it, from the first commit of the screen's pull request (item 2), which is begun once the
# preview of a withdrawal (item 10, agent interface 58) is merged: W8 needs it.
#
# The game they play is the 39 days as the list offers it, begin(bridge, "guadalcanal-39-days", "person", "engine"): the Allied seat, the
# first evening, where Lunga (base 1) and Tulagi (base 4) are the enemy's. H1 is the hex of base 1 and H4 the hex of base 4, each read from
# `list_bases` and never written into the check. N is the number the reading of the bare order gives it (`intent`).
#
# THE WORKED DRAFT, used by statements below. The order: seize and hold island 3, nothing set on it. Under it two landings written:
#   the landing at Lunga:  After: the landing at Tulagi. Not before: day 3. By the end of: day 6. Risk: preserve.
#   the landing at Tulagi: Ships and forces: use only the task force numbered 10 (the transports that lie loaded for Tulagi).
# Its lines stand Lunga, then Tulagi (the island's order); it is sent Tulagi first, since Lunga waits for it (item 15).


def worked_under(n, h1, h4):
    """What the worked draft sends as `under` for an order numbered `n` (item 15). The architect's: not to be changed."""
    return [
        {"intent_kind": "take_place", "hex": list(h4), "intent": n + 1, "limits": [{"limit": "forces", "task_forces": [10], "ships": []}]},
        {"intent_kind": "take_place", "hex": list(h1), "intent": n + 2, "by_day": 6,
         "limits": [{"limit": "not_before", "from_day": 3}, {"limit": "after", "other_intent": n + 1}, {"limit": "risk", "risk": "preserve"}]},
    ]


def _spread(lowest, middle, highest):
    return {"lowest": lowest, "middle": middle, "highest": highest}


def _costs(men, unfed, sunk, out, aircraft):
    return {"men_lost_to_the_enemy": _spread(*men), "men_lost_unfed": _spread(*unfed), "ships_sunk": _spread(*sunk),
            "ships_out_of_action": _spread(*out), "aircraft_lost": _spread(*aircraft)}


_RUNS = [1, 2, 3, 4, 5, 6, 7, 8]
_YOURS = {"worlds": _RUNS, "met_and_kept": [1, 2, 3, 5, 8], "met_days": {"earliest": 6, "middle": 8, "latest": 11}, "met_and_lost_again": [4], "not_met": [6, 7]}
_STAFFS = {"worlds": _RUNS, "met_and_kept": [1, 2, 3, 4, 5, 6, 8], "met_days": {"earliest": 9, "middle": 9, "latest": 9}, "met_and_lost_again": [], "not_met": [7]}

# A trial's answer, made up by the architect for the check (no game gave it): an order tried with its landings written, 8 runs of 14 days.
# Your plan wins and holds the island in runs 1, 2, 3, 5 and 8; the staff's in those and in runs 4 and 6; neither in run 7.
TWO_PLANS_ANSWER = {
    "kind": "trial", "estimate": 3, "first_day": 1, "last_day": 14, "has_end": True, "could_not_be_played": [],
    "asked": {"worlds": 8, "days": 14, "preview": 1, "intent": None, "tried_intent": 1, "beside": "left_to_the_staff", "inside_day": None},
    "how_it_went": _YOURS,
    "cost": _costs((485, 1660, 1960), (0, 0, 0), (0, 0, 1), (0, 0, 7), (10, 16, 19)),
    "enemy_lost": _costs((20, 2453, 2568), (0, 0, 0), (0, 0, 3), (0, 0, 0), (0, 0, 36)),
    "beside": {
        "of": "left_to_the_staff", "order": 1, "last_day": 14, "could_not_be_played": [],
        "with_your_plan": _YOURS, "how_it_went": _STAFFS,
        "cost": _costs((1640, 1720, 2120), (0, 0, 0), (0, 0, 1), (0, 0, 0), (13, 16, 19)),
        "enemy_lost": _costs((796, 2646, 2844), (0, 0, 0), (0, 0, 2), (0, 0, 2), (0, 0, 36)),
        "world_for_world": {"both": [1, 2, 3, 5, 8], "with_your_plan_alone": [], "with_the_staffs_alone": [4, 6], "neither": [7], "apart": []},
    },
    "other_plans": [], "assumed": [], "partings": [], "leaves_given_to_the_side": [], "text": [],
}
# What the page shows of it (item 21): the heading, the line under it, the two columns, each row as (its name, your plan, the staff's
# plan), and the line run for run. It has these five keys and no other: `left_out` and `no_cost` are absent, not empty (D4, D5). A cost's
# row is named "Your " or "The enemy’s " and the page's own name for the cost with its first letter small, the enemy's ending
# ", in the dry run"; the row for men unfed, where it has one, is "Your men lost unfed" and "The enemy’s men lost unfed, in the dry run".
# One exception (item 21, amended Nov 27, 2026): the enemy's first row is "The enemy’s men lost, in the dry run", not "men lost to the
# enemy": the enemy's men are not lost to the enemy.
# The architect's working: 5 and 7 of 8 runs kept, on days 6 to 11 and on day 9; 1 and 0 lost again; 2 and
# 1 not won; a cost's row only where either column's highest is above nothing, so no row for men unfed on either side; a spread whose
# lowest and highest are one figure is said as that figure.
TWO_PLANS_SHOWN = {
    "heading": "Your plan beside the staff’s",
    "staffs_is": "The staff’s plan is this order with every landing left to the staff.",
    "columns": ["Your plan", "The staff’s plan"],
    "rows": [
        ["Island won and held", "5 of 8 runs, days 6 to 11", "7 of 8 runs, day 9"],
        ["Won and lost again", "1 of 8 runs", "no run"],
        ["Not won by day 14", "2 of 8 runs", "1 of 8 runs"],
        ["Your men lost to the enemy", "485 to 1,960, the middle 1,660", "1,640 to 2,120, the middle 1,720"],
        ["Your ships sunk", "0 to 1, the middle 0", "0 to 1, the middle 0"],
        ["Your ships out of action at the end", "0 to 7, the middle 0", "0"],
        ["Your aircraft lost", "10 to 19, the middle 16", "13 to 19, the middle 16"],
        ["The enemy’s men lost, in the dry run", "20 to 2,568, the middle 2,453", "796 to 2,844, the middle 2,646"],
        ["The enemy’s ships sunk, in the dry run", "0 to 3, the middle 0", "0 to 2, the middle 0"],
        ["The enemy’s ships out of action at the end, in the dry run", "0", "0 to 2, the middle 0"],
        ["The enemy’s aircraft lost, in the dry run", "0 to 36, the middle 0", "0 to 36, the middle 0"],
    ],
    "run_for_run": "Run for run: won and held with both plans in 5; with your plan alone in 0; with the staff’s plan alone in 2; with neither in 1.",
}

# Reasons of the staff's, made up by the architect in the shapes `staff_orders` gave on the 39 days on Nov 27, 2026, and for each the
# numbers of the commander's nodes it turns on (item 27), his nodes being intents 2 and 3. D turns on none: the words "the commander's"
# alone make no reason his, and intent:30 is not intent:3. A real reason with no limit has no `limits` key at all: `hisNodesIn` reads a
# missing key as it reads None (R1).
HIS_NODES = [2, 3]
REASONS_AND_HIS_NODES = [
    ({"serves": {"intent": 1}, "limits": None, "worked": "intent:3, the commander's, plans the place at (2,-4): the staff forms no take beside it."}, [3]),
    ({"serves": {"intent": 3}, "limits": [{"intent": 3, "kind": "risk"}], "worked": "the side's estimate is 5275 enemy men at (2,-4); at preserve the staff wants 3 men for each."}, [3]),
    ({"serves": {"intent": 5}, "limits": None, "worked": "task_force:9 has fighting men aboard and intent:3 is in force for a place not yet the side's: it is the takes'."}, [3]),
    ({"serves": {"intent": 4}, "limits": [{"intent": 1, "kind": "forces"}], "worked": "intent:4 holds base:1 (Lunga) under intent:1 (the commander's); intent:30 has the force."}, []),
    ({"serves": {"intent": 1}, "limits": [{"intent": 2, "kind": "forces"}], "worked": "intent:3 waits for intent:2."}, [2, 3]),
]


# What the page says of a reason's words where they name a landing of his (item 28 as amended on Nov 27, 2026; R2). The engine's
# sentences are as `sim-staff` writes them (island.rs, air.rs, cover.rs), read by the architect in the code; intent 3 is his landing and
# intent 1 the order above it. ⟦3⟧ is the mark the page already makes a link from. Whose intent 3 is, is decided by its number before
# any of this is read (item 27): the words after a handle known to be his are dropped, for the link says whose it is, and without it
# the page's own "the commander's" to "your" would say "your landing at Lunga, your, is in force". The architect's: not to be changed.
HIS_LANDING_READ = [
    ("intent:3, the commander's, plans the place at (2,-4): the staff forms no take beside it.",
     "⟦3⟧ stands: the staff forms no take beside it."),
    ("intent:3, the commander's, plans the place at (2,-4), and its plan is cancelled: the staff forms no take beside it, and intent:1 cannot be controlled while the place is his to take.",
     "⟦3⟧ stands, and its plan is cancelled: the staff forms no take beside it, and intent:1 cannot be controlled while the place is yours to take."),
    ("intent:1 is to be done by the end of day 6; intent:3, the commander's take of the place at (2,-4), is to be done by the end of day 9, 3 days later. The staff carries out his date.",
     "intent:1 is to be done by the end of day 6; ⟦3⟧ is to be done by the end of day 9, 3 days later. The staff carries out your date."),
    ("intent:3, the commander's take under intent:1, waits for the plan of intent:1: it is preparing, and a take under an island is served once the island's plan is released, so the staff gives no order under intent:3 and its plan stays a draft.",
     "⟦3⟧ waits for the plan of intent:1: it is preparing, and a take under an island is served once the island's plan is released, so the staff gives no order under ⟦3⟧ and its plan stays a draft."),
    ("intent:3 is the commander's take under an island", "⟦3⟧ is your landing under an island"),
    ("intent:3, the commander's, is in force and its plan is preparing", "⟦3⟧ is in force and its plan is preparing"),
    ("intent:3, the commander's, is to be done by the end of day 9", "⟦3⟧ is to be done by the end of day 9"),
    ("task_force:9 has fighting men aboard and intent:3 is in force for a place not yet the side's: it is the takes'.",
     "task_force:9 has fighting men aboard and ⟦3⟧ is in force for a place not yet the side's: it is the takes'."),
    ("intent:3 stands", "⟦3⟧ stands"),
    # No landing of his is named: nothing is read, and "is his to take" is left as it is. intent:30 is not intent:3.
    ("intent:4 holds base:1 (Lunga) under intent:1 (the commander's); intent:30 has the force.",
     "intent:4 holds base:1 (Lunga) under intent:1 (the commander's); intent:30 has the force."),
    ("intent:30, the commander's, plans the place at (5,5): the place is his to take.", "intent:30, the commander's, plans the place at (5,5): the place is his to take."),
]


def the_island_of_two_places(bridge):
    """The island "Guadalcanal and Tulagi" in the table's 39 days (decision 0232, the designer's answer 2; items 5 to 8). Called from
    main() from the island's pull request on. The generator's `--check` and `tests/table_rear_bases_files.rs` hold the files; this holds
    the list and the games.

    I1. The list's entry `guadalcanal-39-days` has three islands in this order: {number 1, "Guadalcanal", base 1}, {number 2, "Tulagi",
        base 4} and {number 3, "Guadalcanal and Tulagi", base 1, places [1, 4]}. No other entry has an island numbered 3 or the key
        `places`.
    I2. In the page's text, an island is offered on a base's card where the base is the island's `base` or is in its `places`.
    I3. In each game of the 39 days a person can sit in (the person Allied against the engine; the person Japanese against the engine; the
        person Allied against an agent), a preview of `{"command": "set_intent", "intent_kind": "control_island", "island": 3}` is not
        refused.
    I4. (Item 6, on the designer's yes of Nov 27, 2026.) In the person Allied against an agent, previews of islands 1 and 2 are not
        refused either.
    I5. The person Allied against the engine: the tree of that preview (`with_change.tree.sub_intents`) has exactly two entries of kind
        `take_place` whose parent is the order, both with `maker` "staff", at H1 and then at H4.
    I6. (Item 7, on the designer's yes of Nov 27, 2026.) In that game the seat is offered the tool `trial`: a call of it with that
        preview and `describe` true is answered and not refused.
    Each game is put away after it."""
    print("-- the island of two places: the list, the card and the games of the 39 days", flush=True)
    entries = {e["id"]: e for e in json.load(open(os.path.join(HERE, "scenarios.json")))["scenarios"]}
    islands = entries["guadalcanal-39-days"]["islands"]
    check(islands == [{"number": 1, "name": "Guadalcanal", "base": 1}, {"number": 2, "name": "Tulagi", "base": 4},
                      {"number": 3, "name": "Guadalcanal and Tulagi", "base": 1, "places": [1, 4]}],
          f"I1: the 39 days lists three islands in order, the third of two places ({islands})")
    check(all(i["number"] != 3 and "places" not in i for gid, e in entries.items() if gid != "guadalcanal-39-days" for i in e.get("islands", [])),
          "I1: no other entry has an island numbered 3 or the key places")
    page = page_text()
    check("config.islands.forEach(function (i) { if (i.base === n || (i.places && i.places.indexOf(n) >= 0)) {" in page,
          "I2: the page offers an island on the card of its base and of each base in its places")
    command = {"command": "set_intent", "intent_kind": "control_island", "island": 3}
    for allied, japanese in (("person", "engine"), ("engine", "person"), ("person", "agent")):
        check(begin(bridge, "guadalcanal-39-days", allied, japanese) == {"ok": True}, f"begun: the 39 days, {allied} Allied against {japanese} Japanese")
        person = Person(bridge.table)
        answer = person.call("preview", command)
        check("ok" in answer and answer["ok"].get("status") != "refused" and answer["ok"].get("valid") is True,
              f"I3: a preview of island 3 is not refused and is valid ({allied} against {japanese}): {str(answer)[:120]}")
        if (allied, japanese) == ("person", "agent"):
            for number in (1, 2):
                answer = person.call("preview", dict(command, island=number))
                check("ok" in answer and answer["ok"].get("status") != "refused" and answer["ok"].get("valid") is True,
                      f"I4: in the person Allied against an agent a preview of island {number} is not refused and is valid: {str(answer)[:120]}")
        check(post(bridge.table + "/new") == {"ok": True}, "the game is put away")
    # H1 and H4, read from a seat that holds the bases (the Japanese, who hold Lunga and Tulagi on the first evening)
    check(begin(bridge, "guadalcanal-39-days", "engine", "person") == {"ok": True}, "begun: the person Japanese, to read the hexes of Lunga and Tulagi")
    placed = {b["base"]["handle"]: [b["place"]["q"], b["place"]["r"]] for b in Person(bridge.table).call("list_bases")["ok"]["bases"]}
    h1, h4 = placed["base:1"], placed["base:4"]
    check(post(bridge.table + "/new") == {"ok": True}, "the game is put away")
    check(begin(bridge, "guadalcanal-39-days", "person", "engine") == {"ok": True}, "begun: the person Allied against the engine")
    person = Person(bridge.table)
    shown = person.call("preview", command)["ok"]
    takes = [i for i in shown["with_change"]["tree"]["sub_intents"] if i["kind"] == "take_place" and i["parent"] == shown["intent"]]
    check([(t["maker"], t["hex"]) for t in takes] == [("staff", h1), ("staff", h4)],
          f"I5: the tree of that preview has two takes under the order, the staff's, at the hex of Lunga then of Tulagi ({[(t['maker'], t['hex']) for t in takes]} for {h1}, {h4})")
    tried = person.call("trial", {"preview": shown["preview"], "describe": True})
    check("ok" in tried and tried["ok"].get("status") != "refused", f"I6: a dry run of that preview, described, is answered and not refused: {str(tried)[:120]}")
    check(post(bridge.table + "/new") == {"ok": True}, "the game is put away")


def your_plan_on_the_order_paper(bridge):
    """Rule 27: YOUR PLAN on the order's paper (items 11 to 16).

    In the page's text:
    P1. The paper has a fold with the id `p-plan` after `p-limits` and before `p-acts`, whose head begins "YOUR PLAN". It is shown for a
        new order to the staff whose end is `control_island` and for no other kind of paper, and not in a watched game.
        (Amended Nov 30, 2026, decision 0252, stage 1: it is a part and not a fold: `<div class="pp" id="p-plan" hidden>`, after `p-limits` and before
        `p-acts-t`, whose first child is its label, `<span class="pl" id="p-plan-sum">YOUR PLAN</span>`. The page's text holds no
        `<details` with the id `p-plan` and no `$('p-plan').open`. `planHead` still says "YOUR PLAN \u00b7 " and the model's words
        in `p-plan-sum`, and when it is shown is as it was.)
        (Amended Nov 30, 2026, decision 0252, stage 2: `p-plan` comes before `p-limits`, after `p-forces`: the order is Q1's.)
    P2. The page holds the functions `planLines(`, `writtenUnder(` and `planSummary(` and the words "WRITE IT", "LEAVE IT TO THE STAFF",
        "left to the staff" and "By the end of". It does not hold "Sails from": the forces' source is "Supplied from", as LIMITS has it.

    The page's own functions, cut from its text and run in node:
    P3. `planLines` of the tree of a bare reading (the shape I5 reads: takes of the staff's at two hexes, holds, a deny, and a
        `ready_landing` under each take) and the order's number gives two lines, at those hexes, in the tree's order; an entry that is
        not a `take_place`, or whose parent is not the order, gives no line. A tree with no such take gives an empty list; no tree
        (null, or a reading that was refused and has none) gives null.
    P4. `planSummary` says "The staff plans every landing." with nothing written; "Yours: the landing at Tulagi, the landing at Lunga."
        for the worked draft; "The staff plans no landing under this order: there is none to write." for an empty list of lines; and
        nothing (an empty string) for null. The page's text holds "There is no reading of this order to take its landings from." and
        does not hold "Every place is ours".
    P5. `writtenUnder` of the worked draft, the order numbered 1, the hexes (2,-4) for Lunga and (3,-5) for Tulagi, is exactly
        `worked_under(1, (2, -4), (3, -5))`. With the "After" of Lunga taken off, the entries stand in the lines' order: Lunga numbered 2,
        Tulagi numbered 3. A landing with nothing set is sent with `limits` empty and no `by_day`. Risk (item 14): a landing whose risk
        was never set sends no risk; with Tulagi's risk set to balanced its limits end with {"limit": "risk", "risk": "balanced"}; put
        back to the order above (as the order above), it sends none again.
    P6. What a written landing offers is, in this order, and nothing else: Ships and forces, Land units, Supplied from, Not before,
        Wait for, After, Knowledge, Risk, By the end of. It offers no single ship, no air group, no area, no targets, no protected ships
        and no "none of" for its ships or its land units, and a draft that has any of those set on a landing sends none of them (no
        `none_of` among them). Risk offers four choices: as the order above, preserve, balanced, press.
    P7. With Lunga after Tulagi, the "After" of Tulagi does not offer the landing at Lunga; it offers it again once Lunga's is put back.
    P8. No words the model gives hold a handle or a number of the engine's (no "intent", no "task_force:", no number of an intent).

    Through the bridge:
    P9. `planLines` of the real bare reading of island 3 gives two lines, at H1 and then at H4.
    P10. A preview of the order with `under` as `worked_under(N, H1, H4)` is not refused; its `intent` is N; its `under` numbers are N + 1
         and N + 2; its tree has a `take_place` of the commander's, `standing`, at H4 and at H1, and no `take_place` of the staff's.
         The lines the page shows are still Lunga, then Tulagi.
    P11. The same with Tulagi's landing given "Risk: press" (the order at balanced) is refused with `of_batch.position` 4 (the order, the
         landing at Tulagi, its forces, its risk), the engine's reason being "the limit is wider than what its parent intent:N
         allows" (`CommandRefusal::WiderThanParent`, crates/sim-core/src/command.rs). The page's words for it are exactly "The landing
         at Tulagi: Risk: It is wider than the order above it allows.": `refusalWords` of the engine's reason gives "It is wider than
         the order above it allows.", with no handle and no number in it (amended Nov 27, 2026: the engine's sentence names its parent
         by handle, which the page's refusal words would have said as a number).
    Nothing is signed, and the game is put away."""
    import re
    print("-- YOUR PLAN on the order paper: the part, its model in node, and the engine taking what it sends", flush=True)
    text = page_text()
    # P1
    at = lambda i: text.index(f'id="{i}"')
    check(at("p-forces") < at("p-plan") < at("p-limits") < at("p-acts-t") and '<div class="pp" id="p-plan" hidden><span class="pl" id="p-plan-sum">YOUR PLAN</span><div id="p-plan-body"></div></div>' in text
          and not re.search(r'<details[^>]*id="p-plan"', text) and "$('p-plan').open" not in text,
          "P1: the order paper has the part p-plan, not a fold, after p-forces and before p-limits, whose label begins YOUR PLAN")
    end = cut_function(text, "  function planEnd() {")
    check("'control_island'" in end and "paper.kind !== 'staff'" in end and "WATCH" in end and "part.hidden = !end" in cut_function(text, "  function drawPlan(focusId) {"),
          "P1: it is shown for a new order to the staff whose end is control_island, and for no other paper and not in a watched game")
    check("'YOUR PLAN · '" in cut_function(text, "  function planHead() {") and "$('p-plan').hidden = true" in cut_function(text, "  function dropPaper() {") and "planReset();" in cut_function(text, "  function dropPaper() {"),
          "P1: the head is YOUR PLAN and then what the model says of it; a paper put away puts it away")
    # P2
    check(all(w in text for w in ("function planLines(", "function writtenUnder(", "function planSummary(", "WRITE IT", "LEAVE IT TO THE STAFF", "left to the staff", "By the end of")),
          "P2: the page holds planLines, writtenUnder and planSummary, and the words WRITE IT, LEAVE IT TO THE STAFF, left to the staff and By the end of")
    check("Sails from" not in text, "P2: the page does not hold \"Sails from\": the forces' source is \"Supplied from\", as LIMITS has it")
    # P4, in the page's text
    check("There is no reading of this order to take its landings from." in text and "Every place is ours" not in text,
          "P4: the page says there is no reading to take the landings from where there is none, and never that every place is ours")
    ask = cut_function(text, "  function askPreview() {")
    check("args.under = writtenUnder(previewIntent, planState.written)" in ask and "if (planEnd() && !landings.length) planState.lines = planLines(" in ask and "p.intent !== asked" in ask,
          "P10: the staff is asked with the landings numbered from the order's number, the lines are taken from a reading of the bare order alone, and a changed number is asked again")
    # The model in node
    helpers = "".join(cut_function(text, f"  function {h}(") + "\n" for h in ("cleanName", "num", "hexDist", "hexWords"))
    model = text[text.index("  var LIMITS_OFFERED"):text.index("  // ---- end of the written plan model ----")]
    refusal = (text[text.index("  function cleanName"):text.index("  function sayIntent")] + text[text.index("  function orderWords"):text.index("  function nameOf(")]
               + cut_function(text, "  function commas(n)") + "\n" + text[text.index("  var REFUSALS = ["):text.index("  // What the status line says of orders taken in")])
    code = helpers + model + refusal + r"""
const hexes = []; function dateOf(d) { return 'day ' + d; }
let HX = [[2, -4], [3, -5]];
function worked() {
  const lunga = newLanding(HX[0]), tulagi = newLanding(HX[1]);
  tulagi.lim.ships = { mode: 'only', task_forces: [10], ships: [] };
  lunga.lim.not_before = 3; lunga.lim.after = { landing: HX[1] }; lunga.lim.risk = 'preserve'; lunga.by_day = 6;
  return { lunga: lunga, tulagi: tulagi, written: [lunga, tulagi] };
}
function main(x) {
  HX = [x.h1, x.h4]; M.hexNames[x.h1[0] + ',' + x.h1[1]] = 'Lunga'; M.hexNames[x.h4[0] + ',' + x.h4[1]] = 'Tulagi';
  const out = {}, n = x.n;
  out.lines = planLines(x.tree, 1); out.none = planLines(x.bare, 1); out.noTree = [planLines(null, 1), planLines(undefined, 1), planLines({}, 1)];
  out.realLines = x.real ? planLines(x.real, n) : null; out.underLines = x.under_tree ? planLines(x.under_tree, n) : null;
  let w = worked(), lines = [{ hex: HX[0] }, { hex: HX[1] }];
  out.summary = { empty: planSummary(lines, []), worked: planSummary(lines, w.written), none: planSummary([], []), null_: planSummary(null, []), nullWritten: planSummary(null, w.written) };
  out.under = writtenUnder(n, w.written);
  w = worked(); w.lunga.lim.after = null; out.noAfter = writtenUnder(1, w.written).map(u => [u.hex, u.intent]);
  w = worked(); w.tulagi.lim.risk = 'balanced'; out.balanced = writtenUnder(1, w.written)[0].limits; w.tulagi.lim.risk = null; out.balancedBack = writtenUnder(1, w.written)[0].limits;
  out.bare = writtenUnder(1, [newLanding(HX[0])]);
  // what a landing does not offer is not sent, if it is set
  const odd = newLanding(HX[0]); odd.by_day = 5;
  odd.lim.ships = { mode: 'none', task_forces: [], ships: [7] }; odd.lim.land_units = { mode: 'none', list: [4] }; odd.lim.air_groups = { mode: 'only', list: [3] }; odd.lim.submarines = { mode: 'only', list: [1] };
  odd.lim.area = { q: 0, r: 0, dist: 2 }; odd.lim.targets = { kinds: ['carrier'], waters_first: true }; odd.lim.protected = [7]; odd.lim.in_place = true;
  out.odd = writtenUnder(1, [odd]);
  const odd2 = newLanding(HX[0]); odd2.lim.ships = { mode: 'only', task_forces: [10], ships: [7] }; odd2.lim.land_units = { mode: 'only', list: [4] }; odd2.lim.source = 1; out.odd2 = writtenUnder(1, [odd2]);
  out.offered = LANDING_LINES.map(landingLineName); out.risks = LANDING_RISKS; out.offers = LIMITS_OFFERED.written_landing;
  // After
  w = worked(); out.afterTulagi = afterOptions(w.written, w.tulagi).map(o => o[1]); out.afterLunga = afterOptions(w.written, w.lunga).map(o => o[1]);
  w.lunga.lim.after = null; out.afterTulagiBack = afterOptions(w.written, w.tulagi).map(o => o[1]);
  const three = [newLanding(HX[0]), newLanding(HX[1]), newLanding([4, 4])]; three[0].lim.after = { landing: HX[1] }; three[1].lim.after = { landing: [4, 4] };
  out.afterThree = afterOptions(three, three[2]).map(o => o[1]);
  // The words the model gives
  w = worked(); const landings = landingsSent(n, w.written);
  out.words = [out.summary.worked, out.summary.none, out.summary.empty, landingCap(HX[0]), out.offered.join('|')].concat(out.afterTulagi, out.afterLunga, out.risks);
  if (x.reason) {
    const tul = newLanding(HX[1]); tul.lim.ships = { mode: 'only', task_forces: [10], ships: [] }; tul.lim.risk = 'press';
    const sent = landingsSent(n, [tul]);
    out.refusedWhy = refusalWords(x.reason); out.refusedAt = batchAt([], sent, x.position); out.refusedWords = batchWords(out.refusedAt, out.refusedWhy);
    out.refusedOrder = batchWords(batchAt([], sent, 1), 'x'); out.refusedLanding = batchWords(batchAt([], sent, 2), 'x'); out.refusedLimit = batchWords(batchAt([{ key: 'risk' }], [], 2), 'x');
    out.words.push(out.refusedWords);
  }
  return out;
}
"""
    sub = lambda number, kind, parent, hex_=None, maker="staff": {"number": number, "kind": kind, "parent": parent, "hex": hex_, "maker": maker}
    tree = {"sub_intents": [sub(2, "take_place", 1, [2, -4]), sub(3, "hold", 1), sub(4, "hold", 1), sub(5, "take_place", 1, [3, -5]), sub(6, "deny", 1, [2, -4]),
                            sub(7, "ready_landing", 2, [2, -4]), sub(8, "ready_landing", 5, [3, -5]), sub(9, "take_place", 3, [9, 9])]}
    bare = {"sub_intents": [sub(3, "hold", 1), sub(9, "take_place", 3, [9, 9])]}
    said = run_in_node(code, {"tree": tree, "bare": bare, "n": 1, "h1": [2, -4], "h4": [3, -5], "reason": None, "position": 4})
    # P3
    check(said["lines"] == [{"hex": [2, -4]}, {"hex": [3, -5]}], f"P3: the bare reading's tree gives two lines, at those hexes, in the tree's order, and a hold, a deny, a ready_landing or a take under another gives none ({said['lines']})")
    check(said["none"] == [] and said["noTree"] == [None, None, None], f"P3: a tree with no such take gives an empty list, and no tree gives null ({said['none']}, {said['noTree']})")
    # P4
    s = said["summary"]
    check(s["empty"] == "The staff plans every landing." and s["worked"] == "Yours: the landing at Tulagi, the landing at Lunga." and s["none"] == "The staff plans no landing under this order: there is none to write."
          and s["null_"] == "" and s["nullWritten"] == "", f"P4: the summary says every landing is the staff's, the worked draft's two in the order sent, that there is none to write, and nothing for no reading ({s})")
    # P5
    check(said["under"] == worked_under(1, (2, -4), (3, -5)), f"P5: writtenUnder of the worked draft is exactly the architect's `under` ({said['under']})")
    check(said["noAfter"] == [[[2, -4], 2], [[3, -5], 3]], f"P5: with Lunga's After taken off the entries stand in the lines' order, Lunga numbered 2 and Tulagi 3 ({said['noAfter']})")
    check(said["bare"] == [{"intent_kind": "take_place", "hex": [2, -4], "intent": 2, "limits": []}], f"P5: a landing with nothing set is sent with limits empty and no by_day ({said['bare']})")
    check(not any(l["limit"] == "risk" for l in said["balancedBack"]) and said["balanced"][-1] == {"limit": "risk", "risk": "balanced"} and said["balanced"][:-1] == said["balancedBack"],
          f"P5: a risk never set sends none; set to balanced it ends the landing's limits; put back to the order above it sends none again ({said['balanced']})")
    # P6
    check(said["offered"] == ["Ships and forces", "Land units", "Supplied from", "Not before", "Wait for", "After", "Knowledge", "Risk", "By the end of"],
          f"P6: a written landing offers these lines in this order ({said['offered']})")
    unoffered = {"air_groups", "submarines", "area", "targets", "protected", "in_place"}
    odd = said["odd"][0]
    check(odd["limits"] == [] and odd["by_day"] == 5 and "none_of" not in json.dumps(said["odd"]) and not any(k in json.dumps(said["odd"]) for k in unoffered),
          f"P6: single ships, air groups, boats, an area, targets, protected ships, from where they lie and \"none of\" set on a landing are not sent ({odd})")
    check(said["odd2"][0]["limits"] == [{"limit": "forces", "task_forces": [10], "ships": [], "source": 1, "land_units": [4]}],
          f"P6: a forces limit of a landing carries task forces, land units and a base, and no single ship ({said['odd2']})")
    rows = cut_function(text, "  function landingRows(l) {") + cut_function(text, "  function planNamed(l, key, itemKey, any, has, apply, reset, one) {")
    check(not any(k in rows for k in ("'air_groups'", "'submarines'", "'area'", "'targets'", "'protected'", "'in_place'", "'None'", "none_of", "limShips", "limAir", "M.air")) and "'landing_ships'" in rows and "'landing_land_units'" in rows and "Use only these" not in text and "LANDING_RISKS.map" in rows,
          "P6 (restated in stage 4b): the lines drawn offer no single ship, no air group, no area, no targets, no protected ships and no \"none of\": a line is as the order above or names a unit from the list")
    check(said["risks"] == ["preserve", "balanced", "press"] and "[['', blank || ABOVE]].concat(options)" in cut_function(text, "  function planChoose(l, key, options, value, change, reset, more, blank) {"),
          "P6: Risk offers four choices: as the order above, preserve, balanced and press")
    check(said["offers"] == ["ships", "land_units", "source", "landing", "risk"], f"P6: the limits model's kind for a written landing offers these ({said['offers']})")
    # P7
    check(said["afterTulagi"] == [] and said["afterLunga"] == ["The landing at Tulagi"] and said["afterTulagiBack"] == ["The landing at Lunga"] and said["afterThree"] == [],
          f"P7: a landing that waits for another, directly or through a third, is not offered to it, and is again once put back ({said['afterTulagi']}, {said['afterTulagiBack']}, {said['afterThree']})")
    # P8
    bad = [w for w in said["words"] if re.search(r"intent|task_force|\w:\d|\d", w)]
    check(not bad, f"P8: no words the model gives hold a handle or a number of the engine's ({bad})")
    # The engine
    begin_ok = begin(bridge, "guadalcanal-39-days", "engine", "person") == {"ok": True}
    check(begin_ok, "begun: the person Japanese, to read the hexes of Lunga and Tulagi")
    placed = {b["base"]["handle"]: [b["place"]["q"], b["place"]["r"]] for b in Person(bridge.table).call("list_bases")["ok"]["bases"]}
    h1, h4 = placed["base:1"], placed["base:4"]
    check(post(bridge.table + "/new") == {"ok": True}, "the game is put away")
    check(begin(bridge, "guadalcanal-39-days", "person", "engine") == {"ok": True}, "begun: the person Allied against the engine")
    person = Person(bridge.table)
    command = {"command": "set_intent", "intent_kind": "control_island", "island": 3}
    shown = person.call("preview", command)["ok"]
    n = shown["intent"]
    # P9
    real = run_in_node(code, {"tree": tree, "bare": bare, "n": n, "h1": h1, "h4": h4, "real": shown["with_change"]["tree"], "reason": None, "position": 4})
    check(real["realLines"] == [{"hex": h1}, {"hex": h4}], f"P9: planLines of the real bare reading of island 3 gives two lines, at the hex of Lunga and then of Tulagi ({real['realLines']})")
    # P10
    under = worked_under(n, h1, h4)
    drafted = person.call("preview", dict(command, under=under))["ok"]
    sub_ = drafted["with_change"]["tree"]["sub_intents"]
    takes = [(i["maker"], i.get("standing"), i["hex"]) for i in sub_ if i["kind"] == "take_place"]
    check(drafted.get("status") != "refused" and drafted["intent"] == n and [u["intent"] for u in drafted["under"]] == [n + 1, n + 2],
          f"P10: a preview of the order with the worked draft under it is not refused; its intent is {n}, its under numbers {n + 1} and {n + 2}")
    check(sorted(takes) == sorted([("commander", True, h4), ("commander", True, h1)]) and not any(t[0] == "staff" for t in takes), f"P10: its tree has his takes standing at the hex of Tulagi and of Lunga, and none of the staff's ({takes})")
    lines = run_in_node(code, {"tree": tree, "bare": bare, "n": n, "h1": h1, "h4": h4, "real": shown["with_change"]["tree"], "under_tree": drafted["with_change"]["tree"], "reason": None, "position": 4})
    check(lines["underLines"] == [{"hex": h4}, {"hex": h1}] and lines["realLines"] == [{"hex": h1}, {"hex": h4}] and lines["under"] == worked_under(n, h1, h4),
          f"P10: the reading with his landings under it gives its takes in the order sent, Tulagi and then Lunga ({lines['underLines']}); the lines the page shows are still those of the bare reading, Lunga and then Tulagi, and the page sends what the architect's `under` is")
    # P11
    press = [{"intent_kind": "take_place", "hex": h4, "intent": n + 1, "limits": [{"limit": "forces", "task_forces": [10], "ships": []}, {"limit": "risk", "risk": "press"}]}]
    refused = person.call("preview", dict(command, under=press))["ok"]
    check(refused.get("status") == "refused" and refused["of_batch"]["position"] == 4 and refused["reason"] == f"the limit is wider than what its parent intent:{n} allows",
          f"P11: a landing at press under an order at balanced is refused at position 4, the engine's reason being the limit is wider than what its parent allows ({refused.get('of_batch')}, {refused.get('reason')})")
    words = run_in_node(code, {"tree": tree, "bare": bare, "n": n, "h1": h1, "h4": h4, "reason": refused["reason"], "position": refused["of_batch"]["position"]})
    check(words["refusedWhy"] == "It is wider than the order above it allows." and not re.search(r"\d|intent|:", words["refusedWhy"]),
          f"P11: refusalWords of the engine's reason gives It is wider than the order above it allows., with no handle or number ({words['refusedWhy']})")
    check(words["refusedWords"] == "The landing at Tulagi: Risk: It is wider than the order above it allows.", f"P11: the page's words for it are exactly that line, said at the landing's line ({words['refusedWords']})")
    check(words["refusedOrder"] == "x" and words["refusedLanding"] == "The landing at Tulagi: x" and words["refusedLimit"] == "Risk: x",
          f"P11: position 1 is the order, 2 the landing and a limit of the order its own line ({words['refusedOrder']}, {words['refusedLanding']}, {words['refusedLimit']})")
    check(post(bridge.table + "/new") == {"ok": True}, "nothing was signed, and the game is put away")


def the_draft_is_read_and_signed_as_one(bridge):
    """Rule 28: one reading, one approval, one entry under SIGNED, one TAKE BACK (items 17 to 19).

    In the page's text:
    S1. The reading is asked with `under` where a landing is written, by the one function that asks a reading today; signing is still
        one `approve` of the preview and sends no `set_intent`, `set_limit` or `form_intent` of its own; after it the page checks
        `under_queued`.

    Through the bridge, the worked draft:
    S2. `approve` of its preview answers `status` "queued", `limits_queued` 0, and `under_queued` of two: {intent N + 1, limits_queued 1}
        and {intent N + 2, limits_queued 3}.
    S3. `queued` then holds seven entries (the order; each landing; one limit of Tulagi's and three of Lunga's): one `set_intent` with
        no `parent`, whose `goes_with` names the other six. The page's own
        function for SIGNED, run in node on that answer, makes one line of them: it says the order as the page says it, then
        "Yours: the landing at Tulagi, the landing at Lunga.", and holds no handle or number of the engine's. No entry with a `parent`,
        and no limit of one, is a line of its own. The limits the line says are the order's own and no other: those `set_limit`
        entries whose `intent` is N. This order has none, so nothing stands between the order's words and "Yours:" but the page's
        mark between two parts of a line: no limit of a landing (Tulagi's forces; Lunga's Not before, After and Risk) is said as
        the order's (made exact Nov 27, 2026: `goes_with` of the order names the landings' limits too).
    S4. One `take_back` of that entry's place leaves `queued` empty.
    S5. The worked draft with the order's own risk at press: `limits_queued` is 1, and SIGNED's line says the risk before "Yours:",
        once, as press, and says no other limit before it (Lunga's "Risk: preserve" is not the order's).
    S6. (New, Nov 27, 2026.) THE ORDERS' Signed list holds no entry with a `parent`: a landing is not listed as an order. The page's
        `signedOrders`, in node on S3's queue, gives one entry, the order's; and that order's row in THE ORDERS says, as its limits,
        the order's own alone, as S3 and S5 have SIGNED say them.
    The game is put away."""
    import re
    print("-- the draft read and signed as one: one preview, one approval, one line under SIGNED, one TAKE BACK", flush=True)
    text = page_text()
    # S1
    ask = cut_function(text, "  function askPreview() {")
    sign = cut_function(text, "  function signStaff() {")
    check(ask.count("api('preview'") == 1 and "args.under = writtenUnder(" in ask and text.count("function askPreview(") == 1,
          "S1: the reading of a draft with a landing written is asked with under, by the one function that asks a reading")
    check(sign.count("api('approve', { preview: no })") == 1 and not any(f"api('{t}'" in sign for t in ("set_intent", "set_limit", "form_intent", "withdraw_intent")) and "under_queued" in sign and "limits_queued" in sign,
          "S1: signing is one approve of the preview, sends no set_intent, set_limit or form_intent of its own, and checks limits_queued and under_queued after it")
    # The engine: the worked draft, signed
    check(begin(bridge, "guadalcanal-39-days", "engine", "person") == {"ok": True}, "begun: the person Japanese, to read the hexes of Lunga and Tulagi")
    placed = {b["base"]["handle"]: [b["place"]["q"], b["place"]["r"]] for b in Person(bridge.table).call("list_bases")["ok"]["bases"]}
    h1, h4 = placed["base:1"], placed["base:4"]
    check(post(bridge.table + "/new") == {"ok": True}, "the game is put away")
    check(begin(bridge, "guadalcanal-39-days", "person", "engine") == {"ok": True}, "begun: the person Allied against the engine")
    person = Person(bridge.table)
    command = {"command": "set_intent", "intent_kind": "control_island", "island": 3}
    n = person.call("preview", command)["ok"]["intent"]
    # The page's own function for SIGNED, and THE ORDERS' list, in node
    helpers = "".join(cut_function(text, f"  function {h}(") + "\n" for h in ("cleanName", "num", "hexDist", "hexWords", "nm", "unitNo", "nameText", "sayIntent", "signedWith", "signedOwnLimits",
                                                                                "signedPlanWords", "signedLine", "signedOrders"))
    word = re.search(r"^  var WORD = \{.*?\};$", text, re.M).group(0)
    model = text[text.index("  var LIMITS_OFFERED"):text.index("  // ---- end of the written plan model ----")]
    code = helpers + word + "\n" + model + r"""
const hexes = [], config = { islands: [{ number: 3, name: 'Guadalcanal and Tulagi', base: 1, places: [1, 4] }] }; let hexRaw = false;
function dateOf(d) { return 'day ' + d; } function rich(tag, cls, w) { return el(tag, cls, w); } function placeLink() { return el('span', '', '?'); } function refTo() { return el('span', '', '?'); }
function baseByNumber() { return null; } function plainWords(t) { return t; }
function main(x) {
  M.hexNames[x.h1[0] + ',' + x.h1[1]] = 'Lunga'; M.hexNames[x.h4[0] + ',' + x.h4[1]] = 'Tulagi';
  const out = {};
  x.queues.forEach(function (q, k) {
    M.queue = { entries: q };
    const order = q.filter(function (e) { return e.command.kind === 'set_intent' && e.command.parent == null; })[0];
    out['line' + k] = signedLine(order).textContent;
    out['signed' + k] = signedOrders().map(function (e) { return e.place.number; });
    out['own' + k] = limitsLine('control_island', limFromBodies(signedOwnLimits(order, q)));
    out['said' + k] = signedOwnLimits(order, q).length;
    out['saidOrder' + k] = 'Order: ' + sayIntent({ number: 'signed 1', kind: 'control_island', island: 3 }, {});
  });
  return out;
}
"""
    # S2
    drafted = person.call("preview", dict(command, under=worked_under(n, h1, h4)))["ok"]
    approved = person.call("approve", {"preview": drafted["preview"]})["ok"]
    check(approved["status"] == "queued" and approved["limits_queued"] == 0 and approved["under_queued"] == [{"intent": n + 1, "limits_queued": 1}, {"intent": n + 2, "limits_queued": 3}],
          f"S2: approve of the worked draft's preview answers queued, limits_queued 0 and under_queued of two ({approved.get('status')}, {approved.get('limits_queued')}, {approved.get('under_queued')})")
    # S3
    held = person.call("queued")["ok"]
    entries = held["entries"]
    top = [e for e in entries if e["command"]["kind"] == "set_intent" and "parent" not in e["command"]]
    others = [e for e in entries if e not in top]
    check(len(entries) == 7 and len(top) == 1 and len(top[0]["goes_with"]) == 6 and all({"queue": e["place"]["queue"], "number": e["place"]["number"]} in top[0]["goes_with"] for e in others),
          f"S3: queued holds seven entries, one set_intent with no parent whose goes_with names the other six ({len(entries)} entries, {len(top)} orders)")
    check(sum(1 for e in entries if e["command"]["kind"] == "set_limit") == 4 and sum(1 for e in entries if e["command"]["kind"] == "set_intent" and "parent" in e["command"]) == 2,
          "S3: they are the order, each landing, one limit of Tulagi's and three of Lunga's")
    first = run_in_node(code, {"queues": [entries], "h1": h1, "h4": h4})
    line, expect = first["line0"], first["saidOrder0"]
    check(line == expect + " · Yours: the landing at Tulagi, the landing at Lunga." and not re.search(r"intent|\w:\d|\d", line[len("Order: "):]),
          f"S3: the page's own function for SIGNED makes one line of them: the order as the page says it, then Yours: the landing at Tulagi, the landing at Lunga., with no handle or number ({line})")
    check(not [e for e in entries if e["command"]["kind"] == "set_limit" and e["command"]["intent"] == n] and first["said0"] == 0
          and not any(w in line for w in ("Not before", "After", "Risk", "Ships and forces", "forces", "preserve")) and line.index(" · Yours:") == len(expect),
          f"S3: the limits the line says are the order's own, which this order has none of: nothing stands between the order's words and Yours: but the page's mark between two parts of a line ({line})")
    check(all(sum(1 for e in entries if e["command"]["kind"] == "set_limit" and e["command"]["intent"] == i) >= 1 for i in (n + 1, n + 2)),
          "S3: the landings' limits are on their own numbers, and none of them is said as the order's")
    # S6, on this queue
    check(first["signed0"] == [top[0]["place"]["number"]] and first["own0"] == "Left to the staff in all.",
          f"S6: THE ORDERS' Signed list, in node on this queue, holds the order alone, and its row says no limit of the order's, none of a landing's ({first['signed0']}, {first['own0']})")
    # S4
    taken = person.call("take_back", {"queue": top[0]["place"]["queue"], "number": top[0]["place"]["number"], "as_of": held["as_of"]})["ok"]
    check(taken.get("status") != "refused" and person.call("queued")["ok"]["entries"] == [], f"S4: one take_back of that entry's place leaves queued empty ({taken.get('status')})")
    # S5
    risk = {"limit": "risk", "risk": "press"}
    pressed = person.call("preview", dict(command, limits=[risk], under=worked_under(n, h1, h4)))["ok"]
    approved = person.call("approve", {"preview": pressed["preview"]})["ok"]
    check(approved["status"] == "queued" and approved["limits_queued"] == 1, f"S5: the worked draft with the order's own risk at press: limits_queued is 1 ({approved.get('status')}, {approved.get('limits_queued')})")
    entries = person.call("queued")["ok"]["entries"]
    second = run_in_node(code, {"queues": [entries], "h1": h1, "h4": h4})
    line, expect = second["line0"], second["saidOrder0"]
    check(line == expect + " · Risk: press · Yours: the landing at Tulagi, the landing at Lunga." and line.count("Risk") == 1 and "preserve" not in line,
          f"S5: SIGNED's line says the risk before Yours:, once, as press, and says no other limit before it ({line})")
    check(second["signed0"] == [entries[0]["place"]["number"]] and second["own0"] == "Risk: press" and second["said0"] == 1,
          f"S6: the order's row in THE ORDERS says the order's own risk alone ({second['own0']}); the page's signedOrders gives one entry ({second['signed0']})")
    # S6: a landing is no order of its own, and both of THE ORDERS' and SIGNED's words are one function's
    draw = cut_function(text, "  function drawOrders(focus) {")
    check("signedOwnLimits(e, (M.queue && M.queue.entries) || [])" in draw and "limFromBodies(lims)" in draw and "signedOwnLimits(e, (M.queue && M.queue.entries) || [])" in cut_function(text, "  function signedLine(e) {")
          and "e.command.parent == null" in cut_function(text, "  function signedOrders() {"),
          "S6: THE ORDERS' Signed list holds no entry with a parent, and its row and SIGNED's line say the order's limits by one function, the limits on the order's own number")
    check(post(bridge.table + "/new") == {"ok": True}, "the game is put away")


def the_dry_run_shows_two_plans(bridge):
    """Rule 29: the dry run's two columns (items 20 to 22).

    The page's own function `twoPlans(j, landing)`, cut from its text and run in node. `landing` is the name of the place of the landing
    tried, which the page gives it from `command_state` (the hex of the intent `asked.tried_intent`), or null where the order itself was
    tried; the function reads no word of the answer for it (item 21):
    D1. `twoPlans(TWO_PLANS_ANSWER, null)` is exactly `TWO_PLANS_SHOWN`: the keys `heading`, `staffs_is`, `columns`, `rows` and
        `run_for_run`, with those values, and no other key (no `left_out`, no `no_cost`).
    D2. Of the same answer with `beside.of` "given_back_to_the_staff" and `asked.tried_intent` 3, `twoPlans(that, "Lunga")` has
        `staffs_is` "The staff’s plan is this order with the landing at Lunga given back to the staff from 1800." and the rest is as D1.
    D2a. Of the same answer with `beside.of` "left_to_the_staff" and `asked.tried_intent` 3, `twoPlans(that, "Lunga")` has `staffs_is`
        "The staff’s plan is this order with the landing at Lunga left to the staff." and the rest is as D1.
    D3. Of the same answer with `beside.of` "without_it", "withdrawn" or "as_it_stands", or with no `beside`, it gives nothing, and the
        sheet is as it is today.
    D4. With `world_for_world.apart` [8] (and 8 taken out of `both`) it gains the key `left_out`, "1 run is left out: it was not played
        under both plans.", shown after the line run for run; with two in `apart`, "2 runs are left out: they were not played under both
        plans." (`apart` holds a run that could not be played under one plan, or under either.)
    D5. With every cost of both sides at nothing in both columns the rows are the island's alone, and it gains the key `no_cost`, "No
        man, ship or aircraft is lost in any run."
    D6. With every string of `text` in the answer changed to other words, what `twoPlans` gives does not change.

    In the page's text:
    D7. The body of `twoPlans` does not name `text`. The sheet for these two kinds does not say "Beside your side without this order",
        and holds none of the words "better", "worse", "best", "recommend", "advise", "should", "per cent", "%", "points", "chance" in
        what it writes; neither column is given a class or a colour the other is not.
    D8. The order paper's DRY RUN sends `trial` with the preview and the size and no `compare`.

    Through the bridge, on the 39 days, which have a trial from the island's pull request on (item 7):
    D9. `trial` of the worked draft's preview at the size small (a size the table offers on the 39 days: D11) is answered with `beside.of` "left_to_the_staff", `beside.order` N,
        `asked.compare` true, and `beside.with_your_plan` equal to `how_it_went`. Whatever counts it gives, what `twoPlans` makes of it
        says them: each cell of the first row begins with the page's words for the count of `met_and_kept` of its column, the four
        counts run for run are those of `world_for_world`, and together with `apart` they are the answer's `asked.worlds`.
    D10. The preview tried is not spent: it is approved after the trial. The game is put away.

    The sizes offered (item 22a as amended a second time; restated by the architect on Nov 29, 2026, before the build, on the
    designer's word of that day, "Yes, put full back on the table too", which takes back his ruling of Nov 28, 2026 that a
    player is offered the small and standard sizes only; no size says a time: "Planned: the full size back on the table" in
    docs/decisions/as-built/0232-a-plan-the-commander-writes.md):
    D11. In `table/scenarios.json` the entry `guadalcanal-39-days` has the key `dry_run`, exactly
        {"sizes": ["small", "standard", "full"]}, with no `seconds`, and no other entry has the key.
    D12. The page's pure function `sizesOffered(dry)`, in node. Of {"sizes": ["small", "standard", "full"]}, the 39 days'
        value, it gives exactly {"sizes": ["small", "standard", "full"], "says": []}. Of
        {"sizes": ["small", "standard"], "seconds": {"standard": 45}} it gives exactly
        {"sizes": ["small", "standard"], "says": ["Standard takes about 45 seconds."]}: an entry may still narrow the sizes.
        Of {"sizes": ["full"]} it gives exactly {"sizes": ["full"], "says": []}. Of undefined, of null, of {}, of
        {"sizes": []}, of {"sizes": ["huge"]} and of {"sizes": ["huge"], "seconds": {"standard": 45}} it gives
        {"sizes": ["small", "standard", "full"], "says": []}: an entry with no `dry_run`, or one that names no size the
        page knows, offers the three and says no time. Of
        {"sizes": ["full", "huge", "small"], "seconds": {"small": 2, "full": 1, "standard": 45}} it gives
        {"sizes": ["small", "full"], "says": ["Small takes about 2 seconds.", "Full takes about 1 second."]}: the order is
        always small, standard, full; a size the page does not know is left out; a time is said only of a size offered.
    D13. In the page's text: the three sizes are listed in the body of `sizesOffered`, as 'small', 'standard', 'full', and
        nowhere else; `dryBox` draws its size buttons from `sizesOffered(config.dry_run).sizes` and a line for each of its `says`
        under them; `drySize` begins as "small", and a DRY RUN sends the first size offered where the size in hand is not
        offered. Neither function names a game ("guadalcanal", "39"). Through the bridge: `/config` of a game of the 39 days
        has `dry_run` equal to the entry's, and `/config` of a game of the Eastern Solomons over five days has no such key.
    No count from a real trial is an expected value here (item 30): the developer reports them to the architect in "Built: step 3"."""
    import copy
    import re
    print("-- the dry run's two columns: twoPlans in node on the architect's answer, and on a real trial of the worked draft", flush=True)
    text = page_text()
    helpers = "".join(cut_function(text, f"  function {h}(") + "\n" for h in ("commas", "lowerFirst", "spreadOf", "runsIn", "twoPlans"))
    code = helpers + text[text.index("  var COSTS ="):text.index("  function spreadOf")] + r"""
function main(x) {
  return { shown: x.cases.map(function (c) { return twoPlans(c.answer, c.landing); }),
           runs: x.cases.map(function (c) { var b = c.answer.beside; return b ? [runsIn(b.with_your_plan.met_and_kept, b.with_your_plan.worlds.length), runsIn(b.how_it_went.met_and_kept, b.how_it_went.worlds.length)] : null; }) };
}
"""
    def ask(*cases):
        return run_in_node(code, {"cases": [{"answer": a, "landing": l} for a, l in cases]})
    answer = TWO_PLANS_ANSWER
    def varied(beside_of=None, tried=None, mend=None):
        a = copy.deepcopy(answer)
        if beside_of is not None:
            a["beside"]["of"] = beside_of
        if tried is not None:
            a["asked"]["tried_intent"] = tried
        if mend:
            mend(a)
        return a
    def apart_one(a):
        w = a["beside"]["world_for_world"]; w["both"] = [1, 2, 3, 5]; w["apart"] = [8]
    def apart_two(a):
        w = a["beside"]["world_for_world"]; w["both"] = [1, 2, 3]; w["apart"] = [5, 8]
    def no_cost(a):
        for holder in (a, a["beside"]):
            holder["cost"] = _costs((0, 0, 0), (0, 0, 0), (0, 0, 0), (0, 0, 0), (0, 0, 0))
            holder["enemy_lost"] = _costs((0, 0, 0), (0, 0, 0), (0, 0, 0), (0, 0, 0), (0, 0, 0))
    given = varied("given_back_to_the_staff", 3)
    left = varied("left_to_the_staff", 3)
    said = ask((answer, None), (given, "Lunga"), (left, "Lunga"), (varied("without_it"), None), (varied("withdrawn"), None), (varied("as_it_stands"), None),
               (dict((k, v) for k, v in answer.items() if k != "beside"), None), (varied(mend=apart_one), None), (varied(mend=apart_two), None), (varied(mend=no_cost), None),
               (varied(mend=lambda a: a.update(text=["Tried: preview 1, the whole order.", "How it went: met and held in 5 of 8 worlds."])), None),
               (varied(mend=lambda a: a.update(text=["Quite other words, none of them the first's.", "Nor is this one."])), None),
               (given, None))
    shown = said["shown"]
    # D1
    check(shown[0] == TWO_PLANS_SHOWN and set(shown[0]) == {"heading", "staffs_is", "columns", "rows", "run_for_run"},
          f"D1: twoPlans of the architect's answer is exactly the architect's table, with no left_out and no no_cost ({shown[0]})")
    # D2, D2a
    check(shown[1] == dict(TWO_PLANS_SHOWN, staffs_is="The staff’s plan is this order with the landing at Lunga given back to the staff from 1800."),
          f"D2: a landing given back is said as given back to the staff from 1800, the rest as D1 ({shown[1]['staffs_is']})")
    check(shown[12] == dict(TWO_PLANS_SHOWN, staffs_is="The staff’s plan is this order with the landing given back to the staff from 1800."),
          f"D2: a landing given back and no place for it to name says the landing given back to the staff from 1800 ({shown[12]['staffs_is']})")
    check(shown[2] == dict(TWO_PLANS_SHOWN, staffs_is="The staff’s plan is this order with the landing at Lunga left to the staff."),
          f"D2a: a landing left to the staff is said as left to the staff, the rest as D1 ({shown[2]['staffs_is']})")
    # D3
    check(shown[3] is None and shown[4] is None and shown[5] is None and shown[6] is None, "D3: beside of without_it, withdrawn, as_it_stands, or none gives nothing: the sheet is as it is today")
    # D4
    four = "Run for run: won and held with both plans in 4; with your plan alone in 0; with the staff’s plan alone in 2; with neither in 1."
    check(shown[7] == dict(TWO_PLANS_SHOWN, run_for_run=four, left_out="1 run is left out: it was not played under both plans.") and list(shown[7]).index("left_out") > list(shown[7]).index("run_for_run"),
          f"D4: with one run apart it gains left_out, after the line run for run ({shown[7].get('left_out')})")
    three = "Run for run: won and held with both plans in 3; with your plan alone in 0; with the staff’s plan alone in 2; with neither in 1."
    check(shown[8] == dict(TWO_PLANS_SHOWN, run_for_run=three, left_out="2 runs are left out: they were not played under both plans."),
          f"D4: with two apart it says 2 runs are left out: they were not played under both plans. ({shown[8].get('left_out')})")
    # D5
    check(shown[9] == dict(TWO_PLANS_SHOWN, rows=TWO_PLANS_SHOWN["rows"][:3], no_cost="No man, ship or aircraft is lost in any run."),
          f"D5: with every cost at nothing the rows are the island's alone and it gains no_cost ({shown[9]['rows'] if shown[9] else None})")
    # D6
    check(shown[10] == TWO_PLANS_SHOWN and shown[11] == TWO_PLANS_SHOWN, "D6: with every string of text changed to other words what twoPlans gives does not change")
    # D7
    body = cut_function(text, "  function twoPlans(j, landing) {")
    sheet = body + cut_function(text, "  function twoPlansSheet(box, two) {")
    drawn = cut_function(text, "  function twoPlansSheet(box, two) {")
    check(not re.search(r"\btext\b", body), "D7: the body of twoPlans does not name text")
    check(not re.search(r"better|worse|best|recommend|advise|should|per cent|%|points|chance", sheet, re.I) and "Beside your side without this order" not in sheet
          and not any(w in drawn for w in ("className", "classList", ".style", "setAttribute")) and drawn.count("el('td', ''") == 2 and drawn.count("el('th', ''") == 3,
          "D7: the sheet for the two plans says none of better, worse, best, recommend, advise, should, per cent, a per cent sign, points or chance; neither column is given a class or a colour the other is not")
    # D8
    dry = text[text.index("$('p-dry').addEventListener('click'"):]
    dry = dry[:dry.index("\n  });") + 6]
    check("playDry({ preview: previewNo, size: drySize }" in dry and "compare" not in dry, "D8: the order paper's DRY RUN sends trial with the preview and the size and no compare")
    # The engine, on the 39 days
    check(begin(bridge, "guadalcanal-39-days", "engine", "person") == {"ok": True}, "begun: the person Japanese, to read the hexes of Lunga and Tulagi")
    placed = {b["base"]["handle"]: [b["place"]["q"], b["place"]["r"]] for b in Person(bridge.table).call("list_bases")["ok"]["bases"]}
    h1, h4 = placed["base:1"], placed["base:4"]
    check(post(bridge.table + "/new") == {"ok": True}, "the game is put away")
    check(begin(bridge, "guadalcanal-39-days", "person", "engine") == {"ok": True}, "begun: the person Allied against the engine")
    person = Person(bridge.table)
    command = {"command": "set_intent", "intent_kind": "control_island", "island": 3}
    n = person.call("preview", command)["ok"]["intent"]
    drafted = person.call("preview", dict(command, under=worked_under(n, h1, h4)))["ok"]
    tried = person.call("trial", {"preview": drafted["preview"], "size": "small"})["ok"]
    b = tried.get("beside") or {}
    # D9
    check(b.get("of") == "left_to_the_staff" and b.get("order") == n and tried["asked"].get("compare") is True and b.get("with_your_plan") == tried["how_it_went"],
          f"D9: trial of the worked draft at the size small is answered with beside of left_to_the_staff, beside.order {n}, asked.compare true and with_your_plan equal to how_it_went ({b.get('of')}, {b.get('order')}, {tried['asked'].get('compare')})")
    real = ask((tried, None))
    two, runs = real["shown"][0], real["runs"][0]
    w = b["world_for_world"]
    counts = [int(c) for c in re.findall(r"in (\d+)", two["run_for_run"])]
    check(two is not None and two["rows"][0][1].startswith(runs[0]) and two["rows"][0][2].startswith(runs[1]) and two["rows"][0][0] == "Island won and held",
          f"D9: each cell of the first row begins with the page's words for the count of met_and_kept of its column ({two['rows'][0]}, {runs})")
    check(counts == [len(w["both"]), len(w["with_your_plan_alone"]), len(w["with_the_staffs_alone"]), len(w["neither"])] and sum(counts) + len(w["apart"]) == tried["asked"]["worlds"],
          f"D9: the four counts run for run are those of world_for_world, and with apart they are the answer's {tried['asked']['worlds']} runs ({counts}, {len(w['apart'])} apart)")
    # D10
    approved = person.call("approve", {"preview": drafted["preview"]})["ok"]
    check(approved.get("status") == "queued", f"D10: the preview tried is not spent: it is approved after the trial ({approved.get('status')})")
    check(post(bridge.table + "/new") == {"ok": True}, "the game is put away")
    # D11
    with open(os.path.join(HERE, "scenarios.json"), encoding="utf-8") as entries_file:
        entries = json.load(entries_file)["scenarios"]
    holders = [e["id"] for e in entries if "dry_run" in e]
    check(holders == ["guadalcanal-39-days"] and [e for e in entries if e["id"] == "guadalcanal-39-days"][0]["dry_run"] == {"sizes": ["small", "standard", "full"]},
          f"D11: the entry guadalcanal-39-days has dry_run exactly small, standard and full with no seconds, and no other entry has the key ({holders})")
    # D12
    offered = run_in_node(cut_function(text, "  function sizesOffered(dry) {") + "\nfunction main(x) { return x.map(function (d) { return sizesOffered(d === 'undefined' ? undefined : d); }); }\n",
                          ["undefined", None, {}, {"sizes": []}, {"sizes": ["huge"]}, {"sizes": ["huge"], "seconds": {"standard": 45}},
                           {"sizes": ["small", "standard", "full"]}, {"sizes": ["small", "standard"], "seconds": {"standard": 45}}, {"sizes": ["full"]},
                           {"sizes": ["full", "huge", "small"], "seconds": {"small": 2, "full": 1, "standard": 45}}])
    every = {"sizes": ["small", "standard", "full"], "says": []}
    check(offered[6] == every, f"D12: the 39 days' value gives small, standard and full and no line ({offered[6]})")
    check(offered[7] == {"sizes": ["small", "standard"], "says": ["Standard takes about 45 seconds."]},
          f"D12: a value that names small and standard, with a time for standard, gives those two and the line for standard ({offered[7]})")
    check(offered[8] == {"sizes": ["full"], "says": []}, f"D12: a value that names full alone gives full alone and no line ({offered[8]})")
    check(all(o == every for o in offered[:6]),
          f"D12: undefined, null, {{}}, {{sizes: []}} and a value that names no size the page knows, with a time or without, give the three sizes and no line ({offered[:6]})")
    check(offered[9] == {"sizes": ["small", "full"], "says": ["Small takes about 2 seconds.", "Full takes about 1 second."]},
          f"D12: the order is small, standard, full; an unknown size is left out; a time is said only of a size offered ({offered[9]})")
    # D13
    sizes_body = cut_function(text, "  function sizesOffered(dry) {")
    box = cut_function(text, "  function dryBox(doc, root) {")
    outside = text.replace(sizes_body, "")
    check("'small', 'standard', 'full'" in sizes_body and not re.search(r"'standard'|'full'|\"standard\"|\"full\"", outside.replace("value=\"full\"", "").replace("=== 'full'", "").replace("speed: 'full'", "").replace("'full' ?", "")),
          "D13: the three sizes are listed in the body of sizesOffered and nowhere else")
    check("sizesOffered(config.dry_run).sizes" in box.replace("offered.sizes", "sizesOffered(config.dry_run).sizes") and "var offered = sizesOffered(config.dry_run);" in box and "offered.sizes.forEach" in box
          and "offered.says.forEach" in box and "'small', 'standard', 'full'" not in box,
          "D13: dryBox draws its size buttons from sizesOffered(config.dry_run).sizes and a line for each of its says under them")
    play = cut_function(text, "  function playDry(args, says, lock, done) {")
    check("var drySize = 'small'" in text and "offeredNow.indexOf(drySize) < 0" in play and "drySize = offeredNow[0]" in play and "args.size = drySize" in play,
          "D13: drySize begins as small, and a DRY RUN sends the first size offered where the size in hand is not offered")
    check(not re.search(r"guadalcanal|39", sizes_body + box, re.I), "D13: neither sizesOffered nor dryBox names a game")
    check(post(bridge.table + "/new") == {"ok": True}, "the game is put away")
    check(begin(bridge, "guadalcanal-39-days", "person", "engine") == {"ok": True}, "begun: the 39 days, the person Allied")
    check(get(bridge.table + "/config").get("dry_run") == {"sizes": ["small", "standard", "full"]},
          "D13: /config of a game of the 39 days has dry_run equal to the entry's")
    check(post(bridge.table + "/new") == {"ok": True}, "the game is put away")
    check(begin(bridge, "eastern-solomons-five-days", "person", "engine") == {"ok": True}, "begun: the Eastern Solomons over five days")
    check("dry_run" not in get(bridge.table + "/config"), "D13: /config of a game of the Eastern Solomons has no dry_run")
    check(post(bridge.table + "/new") == {"ok": True}, "the game is put away")


def the_plan_paper_marks_whose_line(bridge):
    """Rule 30: the plan's paper marks every line YOURS or THE STAFF’S (items 23 to 26).

    The page's own functions, in node:
    W1. `whoseLine` of {maker "commander", parent 1} is "YOURS"; of {maker "staff", parent 1} and of {maker "staff", parent 2} it is
        "THE STAFF’S"; of {maker "commander", parent null} it is ""; of {maker "staff", parent 1, text "the commander's take"} it is
        "THE STAFF’S": the mark is the field and never the words.
    W2. The page's function for SIGNED says a queued `withdraw_intent` of a landing of his at Lunga as "The landing at Lunga: given back
        to the staff", and a withdrawal of a root as it says it today.

    In the page's text:
    W3. The plan's paper marks a task from `maker`, of `command_state`'s intent for a plan in force and of `propose`'s entry for a plan
        that waits; the page matches or cuts no text for it: the body of `whoseLine` names `maker` and `parent` and no other field,
        and holds neither "commander's" nor "Yours:" (amended Nov 27, 2026: the page as it stood already held both elsewhere, in
        its words for a stop and for a hold; the readings of R2 are a reason's words and mark no line).
    W4. GIVE IT BACK TO THE STAFF opens the order paper and asks the staff's reading: `preview` with `command` "withdraw_intent" and
        the landing's number (item 25; agent interface 58). Nothing is queued until SIGN AND SEND, which is one `approve` of that
        preview and nothing else: the page calls the tool `withdraw_intent` nowhere. Its DRY RUN sends `trial` with `intent`, the
        landing's number, and never that preview's. THE ORDER says "Give the landing at Lunga back to the staff." (the place by its
        name).

    Through the bridge: the worked draft signed, leave to launch given, one day resolved:
    W5. In `command_state` the intents under the order are intents N + 1 and N + 2 with `maker` "commander" and the rest with `maker`
        "staff"; the page marks N + 1 and N + 2 YOURS, every other task under the order THE STAFF’S, the `ready_landing` beneath a
        landing of his among them, and the order's own line not at all. The tool `order` for N gives each task the same `maker`.
    W6. His landing at Lunga shows its limits: After and Not before, each with CHANGE and LEAVE TO THE STAFF; Risk with CHANGE
        alone (no tool unsets a risk: item 24); and its day ("By the end of") with neither. What CHANGE sends for "Not before: day 5"
        (`preview` of a `set_limit` `not_before` on N + 2) is not refused and is approved; what LEAVE TO THE STAFF sends for
        its "Not before" is not refused; what CHANGE sends for "Risk: balanced" (`preview` of a `set_limit` `risk` on N + 2) is not
        refused.
    W7. Before W8, nothing being queued: `trial` with `intent` N + 2 at the size small (a size the table offers there: D11) is answered with `beside.of`
        "given_back_to_the_staff" and `beside.order` N, and `twoPlans` of it and "Lunga", the name the page gives from the hex of
        intent N + 2 in `command_state`, says "the landing at Lunga given back to the staff from 1800".
    W8. `preview` of {"command": "withdraw_intent", "intent": N + 2} is valid and its `intent` is N: its tree has a `take_place` at H1
        with `maker` "staff" and none of the commander's there, and the landing at Tulagi, N + 1, still the commander's and `standing`;
        the page's reading of it marks the take at H1 THE STAFF’S and the landing at Tulagi YOURS. `approve` of it answers `status`
        "queued"; `queued` then holds one entry, a `withdraw_intent` of N + 2, which is one line under SIGNED in the words of W2, and
        is taken back by one `take_back`.
    W9. Signed again and a day resolved: no intent N + 2 is in force; a `take_place` at H1 stands under the order with `maker` "staff";
        the page marks it THE STAFF’S, and its line has no GIVE IT BACK TO THE STAFF, no WRITE IT and no CHANGE of a landing's lines.
        (Amended Nov 27, 2026, for pull request C: this held the whole plan's paper to no WRITE IT, which was item 26 for B. A take
        the staff has yet to form, in a plan that waits, is offered it by C; a line of his and a take of the staff's in force are
        still offered none, and the check reads `hisBlock`, `hisLine` and `hisLineRows`, no longer `paperNode`.)
    W10. (New, Nov 27, 2026.) Between W8's `approve` and its `take_back`, the give-back of N + 2 being queued: the line of his
        landing at Lunga, drawn by the page's own functions in node from `command_state` and `queued` as they then stand, is still
        marked YOURS and offers no GIVE IT BACK TO THE STAFF, no CHANGE and no LEAVE TO THE STAFF; the line of his landing at
        Tulagi offers them as W6 has it. After the `take_back` Lunga's line offers them again. The page learns that a give-back is
        queued from `queued` alone: an entry whose command is a `withdraw_intent` of that landing's number.
    The game is put away."""
    import re
    print("-- the plan's paper marks whose line: whoseLine in node, the lines of his, the give-back, and the engine's plan before and after", flush=True)
    text = page_text()
    # In the page's text: W3, W4, W9
    body = cut_function(text, "  function whoseLine(t) {")
    fields = set(re.findall(r"\bt\.(\w+)", body))
    check(fields == {"maker", "parent"} and "commander's" not in body and "Yours:" not in body,
          f"W3: the body of whoseLine names maker and parent and no other field, and holds neither \"commander's\" nor \"Yours:\" ({sorted(fields)})")
    check("t.maker = i.maker; t.parent = i.parent;" in cut_function(text, "  function readPlan(") and "by[s.number].maker = s.maker; by[s.number].parent = s.parent;" in cut_function(text, "  function proposedTree(")
          and "var mark = whoseLine(t); if (mark) who.appendChild(el('span', 'whose', mark))" in cut_function(text, "  function paperNode("),
          "W3: the plan's paper marks a task from maker, of command_state's intent for a plan in force and of propose's entry for a plan that waits, and the line says it")
    ask, dry, sign, openg = (cut_function(text, f"  function {h}(") for h in ("askGiveBack", "giveBackDry", "signGiveBack", "openGiveBack"))
    check("api('preview', { command: 'withdraw_intent', intent: g_.number })" in ask and "api('approve', { preview: no })" in sign and sign.count("api('") == 1,
          "W4: GIVE IT BACK TO THE STAFF asks the staff's reading, preview of withdraw_intent with the landing's number, and SIGN AND SEND is one approve of it")
    check(not any(re.search(r"api\('(withdraw_intent|set_intent|set_limit|form_intent)'|act\('withdraw_intent'", f) for f in (ask, dry, sign, openg, cut_function(text, "  function hisBlock("))),
          "W4: the page's give-back calls the tool withdraw_intent nowhere, and sends no set_intent, set_limit or form_intent")
    check("playDry({ intent: g_.number, size: drySize }" in dry and "preview" not in dry and "compare" not in dry,
          "W4: its DRY RUN sends trial with the landing's number, and never the reading's preview")
    check("giveBackWords(hex)" in openg and "paper.kind === 'giveback'" in cut_function(text, "  function askPreview(") and "signGiveBack()" in text[text.index("$('paper').addEventListener('submit'"):][:300],
          "W4: the order paper opens as a give-back whose ORDER is giveBackWords, is asked again where the draft is, and is signed by signGiveBack")
    nodes = "".join(cut_function(text, f"  function {h}(") for h in ("hisBlock", "hisLine", "hisLineRows"))
    check("WRITE IT" not in nodes and "LEAVE IT TO THE STAFF" not in nodes and "LEAVE IT TO THE STAFF" not in cut_function(text, "  function paperNode("),
          "W9: a line of his on the plan's paper holds no WRITE IT, and no line of it LEAVE IT TO THE STAFF, which is the order paper's")
    # The page's own functions in node
    helpers = "".join(cut_function(text, f"  function {h}(") + "\n" for h in ("cleanName", "num", "hexDist", "hexWords", "nameText", "sayIntent", "signedWith", "signedOwnLimits", "signedPlanWords", "signedLine",
                                                                              "whoseLine", "marksOf", "giveBackQueued", "hisLineRows", "hisLine", "giveBackWords", "hisLanding", "landingTried", "twoPlans",
                                                                              "commas", "lowerFirst", "spreadOf", "runsIn"))
    word = re.search(r"^  var WORD = \{.*?\};$", text, re.M).group(0)
    model = text[text.index("  var LIMITS_OFFERED"):text.index("  // ---- end of the written plan model ----")]
    code = helpers + word + "\n" + model + text[text.index("  var COSTS ="):text.index("  function spreadOf")] + r"""
const hexes = [], config = { islands: [{ number: 3, name: 'Guadalcanal and Tulagi', base: 1, places: [1, 4] }] }; let hexRaw = false;
function dateOf(d) { return 'day ' + d; } function rich(tag, cls, w) { return el(tag, cls, w); } function placeLink() { return el('span', '', '?'); } function refTo() { return el('span', '', '?'); }
function baseByNumber() { return null; } function plainWords(t) { return t; } function orderCap(n) { return 'Order ' + n + ' words'; } function intentKindOf() { return null; }
function intentWords(n) { return 'take the place at (2,-4)'; }
function main(x) {
  M.hexNames[x.h1[0] + ',' + x.h1[1]] = 'Lunga'; M.hexNames[x.h4[0] + ',' + x.h4[1]] = 'Tulagi';
  const out = {};
  out.w1 = [whoseLine({ maker: 'commander', parent: 1 }), whoseLine({ maker: 'staff', parent: 1 }), whoseLine({ maker: 'staff', parent: 2 }), whoseLine({ maker: 'commander', parent: null }),
            whoseLine({ maker: 'staff', parent: 1, text: "the commander's take" }), whoseLine({ maker: 'commander', parent: 1, text: 'a hold of the staff' })];
  M.state = { intents: [{ number: 5, maker: 'commander', parent: 4, hex: x.h1, kind: 'take_place' }] };
  const root = (c, k) => ({ command: c, place: { queue: 'commands', number: k }, goes_with: [], acts: { at: 'dusk' } });
  out.w2 = [signedLine(root({ kind: 'withdraw_intent', intent: 5 }, 1)).textContent, signedLine(root({ kind: 'withdraw_intent', intent: 4 }, 2)).textContent, signedLine(root({ kind: 'withdraw_intent', intent: 9 }, 3)).textContent];
  out.words = giveBackWords(x.h1);
  if (!x.state) return out;
  M.state = x.state; M.queue = { entries: x.queue }; const st = x.state.intents, by = {}; st.forEach(i => { by[i.number] = i; });
  out.marks = marksOf(st); out.tree = x.tree ? marksOf(x.tree) : null;
  const rows = i => { const h = hisLine(by[i], x.queue, true); return h && { mark: h.mark, giveBack: h.giveBack, held: h.held, rows: h.rows.map(r => [r.key, r.set, r.change, r.back, r.said]) }; };
  out.lunga = rows(x.lunga); out.tulagi = rows(x.tulagi); out.staff = x.staff.map(n => hisLine(by[n], x.queue, true));
  out.cantSign = hisLine(by[x.lunga], x.queue, false);
  out.signed = x.queue.map(e => signedLine(e).textContent);
  // What CHANGE and LEAVE TO THE STAFF send for the landing's lines
  const top = by[x.lunga], bodyOf = (key, change, back) => { const l = limFromState(top.limits); if (back) limReset(l, key); if (change) change(l); return limGroupBody(top.kind, l, limGroup(key)); };
  out.sends = { not_before: bodyOf('not_before', l => { l.not_before = 5; }, false), not_before_back: bodyOf('not_before', null, true), after_back: bodyOf('after', null, true), risk: bodyOf('risk', l => { l.risk = 'balanced'; }, false) };
  if (x.trial) { M.queue = { entries: [] }; const land = landingTried(x.trial); out.landing = land; out.two = twoPlans(x.trial, land); }
  return out;
}
"""
    def hex_of(person):
        placed = {b["base"]["handle"]: [b["place"]["q"], b["place"]["r"]] for b in person.call("list_bases")["ok"]["bases"]}
        return placed["base:1"], placed["base:4"]
    check(begin(bridge, "guadalcanal-39-days", "engine", "person") == {"ok": True}, "begun: the person Japanese, to read the hexes of Lunga and Tulagi")
    h1, h4 = hex_of(Person(bridge.table))
    check(post(bridge.table + "/new") == {"ok": True}, "the game is put away")
    # W1, W2
    first = run_in_node(code, {"h1": h1, "h4": h4})
    check(first["w1"] == ["YOURS", "THE STAFF’S", "THE STAFF’S", "", "THE STAFF’S", "YOURS"], f"W1: whoseLine is the field and never the words ({first['w1']})")
    check(first["w2"][0] == "The landing at Lunga: given back to the staff" and first["w2"][1] == "Order 4 words: withdrawn" and first["w2"][2] == "Order 9 words: withdrawn",
          f"W2: SIGNED says a withdrawal of a landing of his as given back to the staff, and a root's as it says it today ({first['w2']})")
    check(first["words"] == "Give the landing at Lunga back to the staff.", f"W4: THE ORDER says Give the landing at Lunga back to the staff. ({first['words']})")
    # The engine: the worked draft signed, leave to launch given, one day resolved
    check(begin(bridge, "guadalcanal-39-days", "person", "engine") == {"ok": True}, "begun: the person Allied against the engine")
    person = Person(bridge.table)
    command = {"command": "set_intent", "intent_kind": "control_island", "island": 3}
    n = person.call("preview", command)["ok"]["intent"]
    drafted = person.call("preview", dict(command, under=worked_under(n, h1, h4)))["ok"]
    check(person.call("approve", {"preview": drafted["preview"]})["ok"]["status"] == "queued", "the worked draft is signed")
    person.call("set_leave", {"leave": "launch", "given": True})
    person.call("end_day")
    state = person.call("command_state")["ok"]
    tulagi, lunga = n + 1, n + 2
    # W5
    marks = run_in_node(code, {"h1": h1, "h4": h4, "state": state, "queue": [], "lunga": lunga, "tulagi": tulagi, "staff": [], "tree": None})["marks"]
    mine = {i["number"] for i in state["intents"] if i["parent"] == n and i["maker"] == "commander"}
    under = [i for i in state["intents"] if i["number"] != n]
    check(mine == {tulagi, lunga} and all(i["maker"] == ("commander" if i["number"] in (tulagi, lunga) else "staff") for i in under),
          f"W5: in command_state the intents under the order are {tulagi} and {lunga} with maker commander and the rest staff")
    check(all(marks[str(i["number"])] == ("YOURS" if i["number"] in (tulagi, lunga) else "THE STAFF’S") for i in under) and marks[str(n)] == "",
          f"W5: the page marks {tulagi} and {lunga} YOURS, every other task under the order THE STAFF’S and the order's own line not at all ({sorted(marks.items(), key=lambda kv: int(kv[0]))})")
    ready = [i for i in under if i["kind"] == "ready_landing" and i["parent"] == tulagi]
    check(ready and marks[str(ready[0]["number"])] == "THE STAFF’S", "W5: the ready_landing beneath a landing of his is THE STAFF’S")
    ordered = person.call("order", {"intent": n})["ok"]["tasks"]
    check(ordered and all(t["maker"] == next(i["maker"] for i in state["intents"] if i["number"] == t["intent"]) for t in ordered) and {t["intent"] for t in ordered} >= {tulagi, lunga},
          f"W5: the tool order for {n} gives each task the same maker ({len(ordered)} tasks)")
    # W6
    full = run_in_node(code, {"h1": h1, "h4": h4, "state": state, "queue": [], "lunga": lunga, "tulagi": tulagi, "staff": [], "tree": None})
    got = {r[0]: r[1:4] for r in full["lunga"]["rows"]}
    check(got.get("not_before") == [True, True, True] and got.get("after") == [True, True, True] and got.get("risk") == [True, True, False] and got.get("by_day") == [True, False, False]
          and full["lunga"]["mark"] == "YOURS" and full["lunga"]["giveBack"] is True,
          f"W6: his landing at Lunga shows After and Not before with CHANGE and BACK, Risk with CHANGE alone and its day with neither ({got})")
    check([r[0] for r in full["lunga"]["rows"]] == ["ships", "land_units", "source", "not_before", "wait_for", "after", "knowledge", "risk", "by_day"]
          and all(r[2] for r in full["lunga"]["rows"] if r[0] != "by_day") and all(not r[3] for r in full["lunga"]["rows"] if r[1] is False),
          "W6: every line of item 14 is shown with CHANGE (the day apart), and LEAVE TO THE STAFF only where the line is set")
    tg = {r[0]: r[1:4] for r in full["tulagi"]["rows"]}
    check(tg["ships"] == [True, True, True] and tg["risk"] == [False, True, False] and tg["not_before"] == [False, True, False] and "by_day" not in tg, f"W6: the landing at Tulagi offers its set forces with both and the lines unset with CHANGE ({tg})")
    sends = full["sends"]
    check(sends["not_before"] == {"limit": "not_before", "from_day": 5} and sends["risk"] == {"limit": "risk", "risk": "balanced"} and sends["not_before_back"] == {"limit": "not_before"},
          f"W6: what CHANGE sends for Not before: day 5, for Risk: balanced, and BACK for Not before ({sends['not_before']}, {sends['risk']}, {sends['not_before_back']})")
    for words, body in (("CHANGE of Not before: day 5", sends["not_before"]), ("LEAVE TO THE STAFF of Not before", sends["not_before_back"]), ("CHANGE of Risk: balanced", sends["risk"])):
        seen = person.call("preview", dict(body, command="set_limit", intent=lunga))["ok"]
        check(seen.get("status") != "refused" and seen.get("valid") is True, f"W6: what {words} sends is not refused ({seen.get('status')}, {str(seen.get('reason'))[:80]})")
    seen = person.call("preview", dict(sends["not_before"], command="set_limit", intent=lunga))["ok"]
    check(person.call("approve", {"preview": seen["preview"]})["ok"]["status"] == "queued", "W6: what CHANGE sends for Not before: day 5 is approved")
    held = person.call("queued")["ok"]
    check(len(held["entries"]) == 1 and held["entries"][0]["command"]["kind"] == "set_limit" and held["entries"][0]["command"]["intent"] == lunga, "W6: it stands as one set_limit of the landing under SIGNED")
    person.call("take_back", {"queue": held["entries"][0]["place"]["queue"], "number": held["entries"][0]["place"]["number"], "as_of": held["as_of"]})
    check(person.call("queued")["ok"]["entries"] == [], "W6: and one take_back leaves nothing queued")
    # W7
    trial = person.call("trial", {"intent": lunga, "size": "small"})["ok"]
    b = trial.get("beside") or {}
    check(trial.get("status") != "refused" and b.get("of") == "given_back_to_the_staff" and b.get("order") == n,
          f"W7: trial with intent {lunga} at the size small is answered with beside.of given_back_to_the_staff and beside.order {n} ({b.get('of')}, {b.get('order')})")
    said = run_in_node(code, {"h1": h1, "h4": h4, "state": state, "queue": [], "lunga": lunga, "tulagi": tulagi, "staff": [], "tree": None, "trial": trial})
    check(said["landing"] == "Lunga" and "the landing at Lunga given back to the staff from 1800" in said["two"]["staffs_is"],
          f"W7: twoPlans of it and {said['landing']}, the name the page gives from the hex of intent {lunga}, says the landing at Lunga given back to the staff from 1800 ({said['two']['staffs_is']})")
    # W8
    withdrawal = person.call("preview", {"command": "withdraw_intent", "intent": lunga})["ok"]
    sub = withdrawal["with_change"]["tree"]["sub_intents"]
    at_h1 = [i for i in sub if i["kind"] == "take_place" and i["hex"] == h1]
    tul = [i for i in sub if i["number"] == tulagi]
    check(withdrawal.get("valid") is True and withdrawal["intent"] == n and at_h1 and all(i["maker"] == "staff" for i in at_h1) and tul and tul[0]["maker"] == "commander" and tul[0].get("standing") is True,
          f"W8: the preview of withdraw_intent {lunga} is valid, its intent is {n}, its tree has the staff's take at the hex of Lunga and none of the commander's there, and Tulagi's landing still his and standing")
    seen = run_in_node(code, {"h1": h1, "h4": h4, "state": state, "queue": [], "lunga": lunga, "tulagi": tulagi, "staff": [], "tree": sub})
    check(seen["tree"][str(at_h1[0]["number"])] == "THE STAFF’S" and seen["tree"][str(tulagi)] == "YOURS",
          f"W8: the page's reading marks the take at the hex of Lunga THE STAFF’S and the landing at Tulagi YOURS ({seen['tree'][str(at_h1[0]['number'])]}, {seen['tree'][str(tulagi)]})")
    approved = person.call("approve", {"preview": withdrawal["preview"]})["ok"]
    held = person.call("queued")["ok"]
    check(approved["status"] == "queued" and len(held["entries"]) == 1 and held["entries"][0]["command"] == {"kind": "withdraw_intent", "intent": lunga} and held["entries"][0]["goes_with"] == [],
          f"W8: approve of it answers queued, and queued holds one entry, a withdraw_intent of {lunga} ({approved.get('status')}, {len(held['entries'])})")
    # W10: while it is queued
    queued = run_in_node(code, {"h1": h1, "h4": h4, "state": state, "queue": held["entries"], "lunga": lunga, "tulagi": tulagi, "staff": [], "tree": None})
    check(queued["signed"] == ["The landing at Lunga: given back to the staff"], f"W8: it is one line under SIGNED in the words of W2 ({queued['signed']})")
    lq = queued["lunga"]
    check(lq["mark"] == "YOURS" and lq["held"] is True and lq["giveBack"] is False and not any(r[2] or r[3] for r in lq["rows"]),
          f"W10: with the give-back queued the line of his landing at Lunga is still YOURS and offers no GIVE IT BACK, no CHANGE and no LEAVE TO THE STAFF ({lq['mark']}, {lq['giveBack']})")
    tq = queued["tulagi"]
    check(tq["giveBack"] is True and {r[0]: r[1:4] for r in tq["rows"]} == tg, "W10: the line of his landing at Tulagi offers them as W6 has it")
    check(text.count("giveBackQueued(") >= 2 and "e.command.kind === 'withdraw_intent' && e.command.intent === n" in cut_function(text, "  function giveBackQueued("),
          "W10: the page learns that a give-back is queued from the queue alone: an entry whose command is a withdraw_intent of that landing's number")
    taken = person.call("take_back", {"queue": held["entries"][0]["place"]["queue"], "number": held["entries"][0]["place"]["number"], "as_of": held["as_of"]})["ok"]
    check(taken.get("status") != "refused" and person.call("queued")["ok"]["entries"] == [], "W8: one take_back of it leaves nothing queued")
    after = run_in_node(code, {"h1": h1, "h4": h4, "state": state, "queue": [], "lunga": lunga, "tulagi": tulagi, "staff": [], "tree": None})["lunga"]
    check(after["giveBack"] is True and {r[0]: r[1:4] for r in after["rows"]} == got, "W10: after the take_back Lunga's line offers them again")
    # W9: signed again, and a day resolved
    again = person.call("preview", {"command": "withdraw_intent", "intent": lunga})["ok"]
    check(person.call("approve", {"preview": again["preview"]})["ok"]["status"] == "queued", "W9: the give-back is signed again")
    person.call("end_day")
    later_ = person.call("command_state")["ok"]
    gone = [i for i in later_["intents"] if i["number"] == lunga and i["in_force"]]
    took = [i for i in later_["intents"] if i["kind"] == "take_place" and i["parent"] == n and i["hex"] == h1 and i["in_force"]]
    check(not gone and took and all(i["maker"] == "staff" for i in took), f"W9: no intent {lunga} is in force; a take_place at the hex of Lunga stands under the order with maker staff ({[i['number'] for i in took]})")
    last = run_in_node(code, {"h1": h1, "h4": h4, "state": later_, "queue": [], "lunga": lunga, "tulagi": tulagi, "staff": [t["number"] for t in took], "tree": None})
    check(all(last["marks"][str(t["number"])] == "THE STAFF’S" for t in took) and all(x is None for x in last["staff"]),
          "W9: the page marks it THE STAFF’S, and its line has no GIVE IT BACK TO THE STAFF and no CHANGE of a landing's lines")
    check(post(bridge.table + "/new") == {"ok": True}, "the game is put away")


def a_reason_leads_to_his_line(bridge):
    """Rule 31: a reason that turns on a node of his leads to that node's line (items 27 and 28).

    The page's own functions, in node:
    R1. `hisNodesIn(reason, HIS_NODES)` gives, for each pair of `REASONS_AND_HIS_NODES`, the numbers beside it, ascending; and the
        same for each with its `limits` key taken out where that is None.
    R2. (Amended Nov 27, 2026.) The page's pure function `writtenMarks(text, his)`, `his(n)` saying whether intent n is a node of
        his (decided by number, item 27, before any word is read): for each pair of `HIS_LANDING_READ`, with his nodes [3], it gives
        exactly the second of the pair. With no node of his it gives every text back unchanged. It reads these and no other, each
        only where K is a node of his: "intent:K, the commander's, plans the place at (q,r)" is "⟦K⟧ stands"; "intent:K, the
        commander's take of the place at (q,r)," and "intent:K, the commander's take under intent:M," are "⟦K⟧"; "intent:K is the
        commander's take under an island" is "⟦K⟧ is your landing under an island"; any other "intent:K, the commander's," is "⟦K⟧";
        any other "intent:K" is "⟦K⟧"; and, in a text so marked, "is his to take" is "is yours to take" and "carries out his date"
        "carries out your date". Every string of a reason the page shows (its words, what it rests on, what binds, what would change
        it) goes through it before the page's other words for a reason. A reason shown under his own node's line says that node as
        the page says it today ("this task"): there the page gives `his` as false for that one number.
    R2a. The first of those reasons, shown under the order's line with his landing 3 at Lunga: its words are, but for the case of the
        first letter, "your landing at Lunga stands: the staff forms no take beside it.", where "your landing at Lunga" is a link;
        no "intent:", no "the commander" and no ", your," is left in what is shown; its WHY ends with "YOUR PLAN" and one link, "The
        landing at Lunga". The fifth says "your landing at Lunga waits for your landing at Tulagi" (his landing 2 at Tulagi), each
        a link.
    R3. The second, shown under his own landing's line: no YOUR PLAN link to the line it stands under; its limit is under YOUR LIMITS as
        today, and that link leads to the Risk line of his landing.
    R4. The fourth has no YOUR PLAN.

    In the page's text:
    R5. A YOUR PLAN link in a plan's paper opens that plan's paper at his node's line (`readPlan` with the node as its focus); in the
        reading of a draft it opens the fold `p-plan` at that landing.
        (Amended Nov 30, 2026, decision 0252, stage 1: in the reading of a draft it brings that landing's row of YOUR PLAN into view and marks it:
        `planFocus` draws the plan, gives the row the class `focus` and calls `scrollIntoView`, and sets no `.open`.)

    Through the bridge: the worked draft signed, leave to launch given, one day resolved:
    R6. Among the reasons `staff_orders` gives, at least one serves the order N and carries the handle of N + 2 in its words, and at
        least one serves N + 2 itself. For every reason given, `hisNodesIn(reason, [N + 1, N + 2])` is what the three tests of item 27
        give when the check works them itself from `serves.intent`, `limits` and the handles in `worked`.
    R7. The page's view of the first kind, in node on the real reason, ends its WHY with YOUR PLAN and the link "The landing at Lunga",
        and shows no handle, no "the commander" and no ", your,": the engine's evidence there is "intent:K, the commander's, is in
        force and its plan is ..." (crates/sim-staff/src/island.rs).
    The game is put away."""
    import copy
    import re
    print("-- a reason that leads to his line: hisNodesIn and writtenMarks in node, the page's view of a reason, and the engine's reasons", flush=True)
    text = page_text()
    # R5, in the page's text
    check("openOrder(n)" in cut_function(text, "  function goToHis(") and "planFocus(hex)" in cut_function(text, "  function goToHis(") and "$('p-plan').open" not in text and "scrollIntoView" in cut_function(text, "  function planFocus(")
          and "readPlan(found.root, found.task !== found.root ? found.task : null)" in cut_function(text, "  function openOrder(") and "limitJump(limitFocus.kind, focus)" in cut_function(text, "  function readPlan("),
          "R5: a YOUR PLAN link in a plan's paper opens that plan's paper at his node's line (readPlan with the node as its focus); in the reading of a draft it brings that landing's row of YOUR PLAN into view and marks it")
    check("block('YOUR PLAN', planLinks(t.reasons, t.n))" in cut_function(text, "  function whyView(") and "writtenMarks(t," in cut_function(text, "  function markHis(")
          and all("markHis(" in cut_function(text, f"  function {f}(") for f in ("whyView", "paperLine")) and "reasonMarked(" in cut_function(text, "  function workedView(") and "reasonMarked(" in cut_function(text, "  function reasonView("),
          "R2: every string of a reason goes through writtenMarks before the page's other words for a reason, and a WHY ends with YOUR PLAN")
    check(not re.search(r"commander's|the commander|\.test\(|\.exec\(", cut_function(text, "  function hisNodesIn(")) and not re.search(r"commander's", cut_function(text, "  function hisNumbers(")),
          "R1: whose a node is is decided by numbers and `maker`: no word of a reason is read to say it, and not the words \"the commander's\"")
    helpers = "".join(cut_function(text, f"  function {h}(") + "\n" for h in ("hisNodesIn", "writtenMarks"))
    heads = ["orderWords", "plainCounts", "shareWords", "tiredBit", "plainFact", "cautionPart", "cautionWords", "cautionTexts", "cleanName", "num", "hexDist", "hexWords", "nameText", "intentWords", "plainWords",
             "tidyWorked", "paperPre", "paperText", "reasonWords", "cutTop", "oneFact", "threatsOf", "placeSpan", "taskWords", "rich", "plainLinks", "refTo", "nameOf", "hexRef", "hexPlace", "whyView",
             "newTask", "hisNumbers", "hisNodesIn", "writtenMarks", "hisHex", "hisLanding", "hisLink", "planLinks", "goToHis", "draftHis", "landingWords", "landingCap", "limitLinks", "limitSetOn",
             "limitLinkWords", "limitInState", "isDraftNo", "markHis", "paperLine", "orderWordsOf", "orderLink", "orderFound", "commas", "sayIntent", "sameHex", "limitJump"]
    word = re.search(r"^  var WORD = \{.*?\};$", text, re.M).group(0)
    code = "".join(cut_function(text, f"  function {h}(") + "\n" for h in heads) + word + "\n" + re.search(r"  var MENTION = .*\n", text).group(0)
    code += text[text.index("  var LIMIT_LINK ="):text.index("  function limitLinkWords(")] + r"""
Node.prototype.addEventListener = function () {}; document.createElement = function (t) { return new Node(t); };
const hexes = [], config = { islands: [] }; let hexRaw = false, PAPER_TASKS = null, PAPER_ROOT = null, PLACE_HEX = null, paper = null, previewIntent = null, planState = { written: [] };
const paperOpen = {}; function paperArcsDraw() {} function paperArc() { return null; } function planEnd() { return null; } function dateOf() { return ''; }
M.contacts = []; M.bases = []; M.enemyBases = []; M.forces = []; M.units = [];
function walk(n, f) { f(n); (n.kids || []).forEach(k => walk(k, f)); }
// A reason shown under the line of task `own`, as the plan's paper shows it: through whyView, a block at a time.
function view(state, hexNames, own, reason) {
  M.state = state; M.queue = { entries: [] }; M.hexNames = hexNames; Object.keys(hexNames).forEach(k => { hexAt[k] = [0, 0, 0, 0, 0]; });
  const t = newTask(own, 'Order'); t.reasons = [reason]; t.nothing = [reason.worked];
  const w = whyView(t), blocks = [];
  if (!w) return { blocks: [] };
  w.kids.forEach(k => {
    if (k.className === 'wsub') blocks.push({ title: k.textContent, items: [] });
    else if (k.className === 'rpoints' && blocks.length) k.kids.forEach(li => { const links = []; walk(li, n => { if (n.className && /\bref\b/.test(n.className)) links.push(n.textContent); }); blocks[blocks.length - 1].items.push({ text: li.textContent, links: links }); });
  });
  return { blocks: blocks, text: w.textContent };
}
function main(x) {
  const out = {};
  if (x.his_in) out.his_in = x.his_in.map(r => hisNodesIn(r, x.his));
  if (x.marks) out.marks = x.marks.map(p => [writtenMarks(p[0], n => x.mine.indexOf(n) >= 0), writtenMarks(p[0], () => false)]);
  if (x.views) out.views = x.views.map(v => view(x.state, x.hexNames, v.own, v.reason));
  if (x.jump) {
    M.state = x.state; const rows = {}, picked = [], fake = k => ({ k: k, closest: () => null, scrollIntoView() {}, classList: { add() { picked.push(k); } }, querySelector: () => null });
    $('sheet-doc').querySelector = sel => { const m = /data-his="(\d+)"\]\[data-key="(\w+)"/.exec(sel), p = /^\.limrow\[data-key="(\w+)"\]$/.exec(sel); const k = m ? 'his:' + m[1] + ':' + m[2] : p ? 'order:' + p[1] : null; return k && x.jump.rows.indexOf(k) >= 0 ? fake(k) : null; };
    limitJump(x.jump.kind, x.jump.at); out.picked = picked;
  }
  return out;
}
"""
    his_nodes = HIS_NODES
    pairs = REASONS_AND_HIS_NODES
    bare = [{k: v for k, v in r.items() if not (k == "limits" and v is None)} for r, _ in pairs]
    first = run_in_node(code, {"his": his_nodes, "his_in": [r for r, _ in pairs] + bare, "marks": [[a, b] for a, b in HIS_LANDING_READ], "mine": [3]})
    want = [nodes for _, nodes in pairs]
    check(first["his_in"] == want + want, f"R1: hisNodesIn gives, for each reason, the numbers beside it, ascending, and the same with its limits key taken out ({first['his_in']})")
    check([m[0] for m in first["marks"]] == [b for _, b in HIS_LANDING_READ], f"R2: writtenMarks of each of HIS_LANDING_READ's first, with his nodes [3], is exactly its second ({[m[0] for m in first['marks'] if m[0] not in [b for _, b in HIS_LANDING_READ]]})")
    check([m[1] for m in first["marks"]] == [a for a, _ in HIS_LANDING_READ], "R2: with no node of his it gives every text back unchanged")
    # R2a, R3, R4: a reason as the plan's paper shows it
    lunga_hex, tulagi_hex = [2, -4], [3, -5]
    state = {"intents": [{"number": 1, "kind": "control_island", "maker": "commander", "parent": None, "hex": None, "in_force": True, "island": 3},
                         {"number": 2, "kind": "take_place", "maker": "commander", "parent": 1, "hex": tulagi_hex, "in_force": True},
                         {"number": 3, "kind": "take_place", "maker": "commander", "parent": 1, "hex": lunga_hex, "in_force": True},
                         {"number": 4, "kind": "hold", "maker": "staff", "parent": 1, "hex": None, "in_force": True, "base": {"handle": "base:1", "name": "Lunga"}},
                         {"number": 30, "kind": "hold", "maker": "staff", "parent": 1, "hex": None, "in_force": True, "base": {"handle": "base:1", "name": "Lunga"}}]}
    names = {"2,-4": "Lunga", "3,-5": "Tulagi"}
    reasons = [r for r, _ in pairs]
    said = run_in_node(code, {"state": state, "hexNames": names, "views": [{"own": 1, "reason": reasons[0]}, {"own": 3, "reason": reasons[1]}, {"own": 4, "reason": reasons[3]}, {"own": 1, "reason": reasons[4]}]})["views"]
    one, two, four, five = said
    lower = lambda s: s[:1].lower() + s[1:]
    held = [i for b in one["blocks"] if b["title"] == "HOLDS IT BACK" for i in b["items"]]
    check(held and lower(held[0]["text"]) == "your landing at Lunga stands: the staff forms no take beside it." and held[0]["links"] and lower(held[0]["links"][0]) == "your landing at Lunga",
          f"R2a: the first reason under the order's line says your landing at Lunga stands: the staff forms no take beside it., where your landing at Lunga is a link ({held[:1]})")
    check(not re.search(r"intent:|the commander|, your,", one["text"]) and one["blocks"][-1]["title"] == "YOUR PLAN" and [i["links"] for i in one["blocks"][-1]["items"]] == [["The landing at Lunga"]],
          f"R2a: no intent:, no the commander and no , your, is left in what is shown, and its WHY ends with YOUR PLAN and one link, The landing at Lunga ({one['blocks'][-1]})")
    waits = [i for b in five["blocks"] if b["title"] == "HOLDS IT BACK" for i in b["items"]]
    check(waits and lower(waits[0]["text"]) == "your landing at Lunga waits for your landing at Tulagi." and [lower(l) for l in waits[0]["links"]] == ["your landing at Lunga", "your landing at Tulagi"],
          f"R2a: the fifth says your landing at Lunga waits for your landing at Tulagi, each a link ({waits[:1]})")
    check([b["title"] for b in two["blocks"]].count("YOUR PLAN") == 0 and any(b["title"] == "YOUR LIMITS" for b in two["blocks"]),
          f"R3: the second, under his own landing's line, has no YOUR PLAN link to the line it stands under, and its limit is under YOUR LIMITS ({[b['title'] for b in two['blocks']]})")
    jump = run_in_node(code, {"state": state, "jump": {"kind": "risk", "at": 3, "rows": ["order:risk", "his:3:risk"]}})["picked"]
    plain = run_in_node(code, {"state": state, "jump": {"kind": "risk", "at": None, "rows": ["order:risk", "his:3:risk"]}})["picked"]
    check(jump == ["his:3:risk"] and plain == ["order:risk"], f"R3: that limit's link leads to the Risk line of his landing, and a limit of an order itself to the order's ({jump}, {plain})")
    check(not any(b["title"] == "YOUR PLAN" for b in four["blocks"]), f"R4: the fourth has no YOUR PLAN ({[b['title'] for b in four['blocks']]})")
    # Through the bridge: the worked draft signed, leave to launch given, one day resolved
    check(begin(bridge, "guadalcanal-39-days", "engine", "person") == {"ok": True}, "begun: the person Japanese, to read the hexes of Lunga and Tulagi")
    placed = {b["base"]["handle"]: [b["place"]["q"], b["place"]["r"]] for b in Person(bridge.table).call("list_bases")["ok"]["bases"]}
    h1, h4 = placed["base:1"], placed["base:4"]
    check(post(bridge.table + "/new") == {"ok": True}, "the game is put away")
    check(begin(bridge, "guadalcanal-39-days", "person", "engine") == {"ok": True}, "begun: the person Allied against the engine")
    person = Person(bridge.table)
    command = {"command": "set_intent", "intent_kind": "control_island", "island": 3}
    n = person.call("preview", command)["ok"]["intent"]
    drafted = person.call("preview", dict(command, under=worked_under(n, h1, h4)))["ok"]
    check(person.call("approve", {"preview": drafted["preview"]})["ok"]["status"] == "queued", "the worked draft is signed")
    person.call("set_leave", {"leave": "launch", "given": True})
    person.call("end_day")
    given = person.call("staff_orders")["ok"]
    every = [o["reason"] for o in given.get("orders", [])] + [c["reason"] for c in given.get("commands", [])] + list(given.get("no_orders", []))
    every = [r for r in every if isinstance(r, dict)]
    tulagi, lunga = n + 1, n + 2
    # R6
    check(any((r.get("serves") or {}).get("intent") == n and f"intent:{lunga}" in str(r.get("worked")) for r in every) and any((r.get("serves") or {}).get("intent") == lunga for r in every),
          f"R6: among the {len(every)} reasons staff_orders gives, one serves the order and carries the handle of intent {lunga} in its words, and one serves intent {lunga} itself")

    def by_the_three_tests(r):
        found = set()
        if (r.get("serves") or {}).get("intent") in (tulagi, lunga):
            found.add(r["serves"]["intent"])
        found |= {l["intent"] for l in (r.get("limits") or []) if l.get("intent") in (tulagi, lunga)}
        found |= {int(k) for k in re.findall(r"\bintent:(\d+)\b", str(r.get("worked"))) if int(k) in (tulagi, lunga)}
        return sorted(found)
    real = run_in_node(code, {"his": [tulagi, lunga], "his_in": every})["his_in"]
    check(real == [by_the_three_tests(r) for r in every], f"R6: for each of the {len(every)} reasons hisNodesIn gives what the three tests of item 27 give when worked from serves.intent, limits and the handles in worked")
    # R7
    state_now = person.call("command_state")["ok"]
    first_kind = [r for r in every if (r.get("serves") or {}).get("intent") == n and f"intent:{lunga}" in str(r.get("worked"))][0]
    seen = run_in_node(code, {"state": state_now, "hexNames": {f"{h1[0]},{h1[1]}": "Lunga", f"{h4[0]},{h4[1]}": "Tulagi"}, "views": [{"own": n, "reason": first_kind}]})["views"][0]
    check(seen["blocks"] and seen["blocks"][-1]["title"] == "YOUR PLAN" and [i["links"] for i in seen["blocks"][-1]["items"]] == [["The landing at Lunga"]],
          f"R7: the page's view of the real reason ends its WHY with YOUR PLAN and the link The landing at Lunga ({seen['blocks'][-1:] })")
    check(not re.search(r"intent:\d|the commander|, your,", seen["text"]), f"R7: and shows no handle, no the commander and no , your, ({seen['text'][:200]})")
    check(post(bridge.table + "/new") == {"ok": True}, "the game is put away")


# ---- Decision 0232, step 3, pull request C: a landing written under an order already in force ("Planned: step 3, C" of
# docs/decisions/as-built/0232-a-plan-the-commander-writes.md, items C1 to C12). Written by the architect before any code of C, on main
# at 100a748c and agent interface 58. The function below is empty and fails "not built"; it is not called from main() until C's first
# commit adds its call, after `a_reason_leads_to_his_line(bridge)`. A developer fills its body to the statements in its doc comment and
# changes no word of them, of the two functions here, or of B's five functions and their fixtures: a statement that cannot be filled
# as written comes back to the architect.
#
# THE WORKED LANDINGS, each written alone under the order N in force (seize and hold island 3, signed alone and a day resolved):
#   the landing at Tulagi: Ships and forces: use only the task force numbered 10. Not before: day 5.
#   the landing at Lunga:  After: the landing at Tulagi (numbered K). Risk: preserve. By the end of: day 9.


def worked_tulagi_alone(n, h4):
    """What the worked landing at Tulagi sends to `preview`, under an order numbered `n` (item C7). The architect's: not to be changed."""
    return {"command": "set_intent", "parent": n, "intent_kind": "take_place", "hex": list(h4),
            "limits": [{"limit": "forces", "task_forces": [10], "ships": []}, {"limit": "not_before", "from_day": 5}]}


def worked_lunga_alone(n, k, h1):
    """What the worked landing at Lunga sends, his landing at Tulagi being numbered `k` (item C7). The architect's: not to be changed."""
    return {"command": "set_intent", "parent": n, "intent_kind": "take_place", "hex": list(h1), "by_day": 9,
            "limits": [{"limit": "after", "other_intent": k}, {"limit": "risk", "risk": "preserve"}]}


def a_landing_written_under_an_order_in_force(bridge):
    """Rule 22 on the table: a landing written under an order already in force, from the plan's paper (items C1 to C12).

    Lunga is at (2,-4) and Tulagi at (3,-5) in the node checks; through the bridge H1 and H4 are read from `list_bases` as B's checks
    read them. "The fixture" is this tree, as `propose` gives one for the order numbered 1 whose plan waits:
        sub_intents: {2, take_place, hex (3,-5), parent 1, maker "commander", standing true};
                     {3, take_place, hex (2,-4), parent 1, maker "staff"}; {4, hold, parent 1, maker "staff"};
                     {12, ready_landing, hex (3,-5), parent 2, maker "staff"}; {13, ready_landing, hex (2,-4), parent 3, maker "staff"};
                     {14, take_place, hex (9,9), parent 3, maker "staff"}.

    In the page's text:
    U1. The page holds the functions `writeLines(`, `writtenAlone(`, `hisOtherLandings(` and `readingOfLanding(`, and a paper of the
        kind 'landing'. WRITE IT is put on a line of the plan's paper only for a line `writeLines` gives of the tree `propose` gave
        (a plan that waits), and only where the seat may sign (`canSign()`): never for a plan drawn from the command state. The
        bodies of `hisBlock`, `hisLine` and `hisLineRows` hold no "WRITE IT".
    U2. The paper's reading is `preview` with the body `writtenAlone` gives and nothing added. Its SIGN AND SEND is one `approve` of
        that preview, and the function that signs makes no other call. Its DRY RUN sends `trial` with `preview` and `size` and holds
        no `compare`, `dates` or `intent`. The functions of this paper call the tools `set_intent`, `set_limit`, `form_intent` and
        `withdraw_intent` nowhere.

    The page's own functions, cut from its text and run in node:
    U3. `writeLines(tree, order)` of the fixture and 1 gives exactly one line, the hex (2,-4): the standing landing of his gives none,
        nor does an entry that is not a `take_place`, nor a `take_place` whose parent is not the order (14). With entry 2 made the
        staff's and not standing it gives (3,-5) and then (2,-4), in the tree's order. Of null, of a tree with no `sub_intents` and
        of a tree with no such entry it gives an empty list.
    U4. `writtenAlone(1, landing)`, the landing being the model's own (`newLanding`) set as the worked landing at Tulagi, is exactly
        `worked_tulagi_alone(1, (3, -5))`; set as the worked landing at Lunga with its After the number 2, exactly
        `worked_lunga_alone(1, 2, (2, -4))`. Neither carries `intent`. A landing with nothing set sends `limits` empty and no
        `by_day`. For every landing, what it gives is `writtenUnder(1, [landing])[0]` less its `intent`, with `command` and
        `parent`: a risk never set sends none, balanced once set is sent, and no `none_of`, single ship, air group, area, target
        or protected ship is ever sent (P5 and P6 hold of this paper).
    U5. `hisOtherLandings(order, hex, intents, entries)`, for the order 1 and the paper's hex (2,-4), with `intents`
        [{1, control_island, commander, parent null, in force}, {2, take_place, commander, parent 1, hex (3,-5), in force},
         {5, take_place, commander, parent 1, hex (2,-4), in force}, {6, take_place, commander, parent 1, hex (8,8), not in force},
         {7, take_place, staff, parent 1, hex (7,7), in force}, {8, take_place, commander, parent null, hex (6,6), in force},
         {9, take_place, commander, parent 20, hex (4,4), in force}]
        and `entries` holding one queued `set_intent` {intent 12, take_place, parent 1, hex (5,-5)}, one {intent 13, take_place,
        parent 20, hex (4,5)} and one `set_limit` of intent 12, gives exactly [{number 2, hex (3,-5)}, {number 12, hex (5,-5)}]:
        his landings under this order, in force or queued, by number, and not the one at the paper's own place, one not in force,
        the staff's, a root, or one under another order.
    U6. The words. THE ORDER's text for a landing at Tulagi under an order the page says as "your order to seize and hold
        Guadalcanal and Tulagi" is exactly "Write the landing at Tulagi under your order to seize and hold Guadalcanal and
        Tulagi." `refusalWords("intent:2 already plans the place at (3,-5)")` is exactly "It is already planned.", and
        `refusalWords("the limit is wider than what its parent intent:1 allows")` is still "It is wider than the order above it
        allows." A refusal at `of_batch.position` 1 is said as the reason alone; at position 4 of the worked landing at Tulagi
        with Risk press, exactly "Risk: It is wider than the order above it allows."; at position 2 of the same, "Ships and
        forces: " and the reason. The status line once signed is exactly "Signed: the landing at Tulagi is yours. The staff takes
        it up at 1800."
    U7. The page's function for SIGNED, given the queue of U14 as the engine gives it for an order numbered 1 (the `set_intent` with
        `parent` 1 at (3,-5), which `goes_with` its two `set_limit`), the order said as in U6 and task force 10 named "Transport
        Group Yoke", begins "The landing at Tulagi: written under your order to seize and hold Guadalcanal and Tulagi · Ships and
        forces: Transport Group Yoke · Not before: " and then the day as the page says a day; with no limit queued it is exactly
        "The landing at Tulagi: written under your order to seize and hold Guadalcanal and Tulagi". It holds no "Order:" and no
        "Capture". A queued `set_intent` with no parent is said as today, and `signedOrders` still gives no entry with a parent.
    U8. `readingOfLanding(p, known)`, for p with `intent` 3, `command` {hex (2,-4), parent 1} and the tree
        [{4, hold, parent 1, staff}, {12, ready_landing, parent 2, staff}, {13, ready_landing, parent 3, staff}], and `known`
        [{1, control_island, commander, parent null}, {2, take_place, commander, parent 1, hex (3,-5)},
         {7, take_place, staff, parent 1, hex (7,7)}, {9, take_place, commander, parent 20, hex (4,4)}],
        gives five entries numbered 3, 2, 4, 12, 13 in that order: the first {number 3, kind "take_place", hex (2,-4), parent 1,
        maker "commander"}; the second his landing 2 with `standing` true; the rest the tree's own, unchanged. `marksOf` of it is
        YOURS for 3 and 2 and THE STAFF’S for 4, 12 and 13. With `known` empty it gives 3, 4, 12, 13. Where the tree already lists
        2 it is not added again. For p with no tree it gives null.
    U9. `landingTried(j, hex)`, for an answer j with `asked.tried_intent` 9 and `beside.order` 1, intent 9 being in neither
        `command_state` nor `queued`: with the hex (3,-5) it gives "Tulagi"; with no second argument "that place", as today; where
        `asked.tried_intent` is `beside.order` it gives null whatever the hex. `twoPlans(j, "Tulagi")` of that answer with
        `beside.of` "left_to_the_staff" says exactly "The staff’s plan is this order with the landing at Tulagi left to the staff."
    U10. YOUR LIMITS (item C12), by the view of B's check of a reason (`a_reason_leads_to_his_line`, its state and names): the
        second of `REASONS_AND_HIS_NODES`, shown under his own landing's line (3), lists its limit as exactly "its risk", one link
        and no " on "; the fifth, shown under the order's line (1), lists exactly "the forces it may use on your landing at
        Tulagi", whose links are "the forces it may use" and "your landing at Tulagi"; no item of either holds "your order to".
        The fourth, a limit of the order itself shown under a task of the staff's, is said exactly as the page on main says it.
    U11. The reading of the paper in hand (item C8): with the paper writing the landing at Tulagi and its reading numbered 2, the
        line "intent:2, the commander's, plans the place at (3,-5): the staff forms no take beside it." is shown, but for the case
        of its first letter, as "your landing at Tulagi stands: the staff forms no take beside it.", where "your landing at
        Tulagi" is a link; no "intent:", no "the commander" and no ", your," is left; and its WHY has no YOUR PLAN link to the
        landing whose paper it is.

    Through the bridge: the 39 days, the person Allied against the engine; `preview` of {"command": "set_intent", "intent_kind":
    "control_island", "island": 3} alone gives the order its number N and is approved; one day is resolved, leave to launch being
    as the game gives it:
    U12. In `command_state` the order N is in force, leave to launch is not given, its plan is preparing or a draft and no intent
        stands under it. `propose` for N gives a `take_place` at H1 and at H4, each with `maker` "staff" and not `standing`, and
        `writeLines` of that tree and N gives two lines, at H1 and H4.
    U13. `preview` of `worked_tulagi_alone(N, H4)` is valid: its `command` has `parent` N and `hex` H4, its `intent` is a number K
        above N, its `under` is empty. Its tree lists no entry numbered K, no `take_place` at H4, a `take_place` at H1 with `maker`
        "staff" and `parent` N, and a `ready_landing` whose `parent` is K; among its `no_orders` is a line that begins "intent:K,
        the commander's, plans the place at". `marksOf(readingOfLanding(p, known))`, `known` from that `command_state` and
        `queued`, is YOURS for K and THE STAFF’S for every other entry.
    U14. The same with {"limit": "risk", "risk": "press"} added to its limits is refused with `of_batch` {position 4, size 4}, the
        engine's reason "the limit is wider than what its parent intent:N allows".
    U15. `trial` of U13's preview at the size small, with no `compare`, is answered with `asked.second_trial` true,
        `asked.tried_intent` K, `beside.of` "left_to_the_staff" and `beside.order` N; `twoPlans` of it and "Tulagi", the name the
        page gives from the paper's own hex, says "the landing at Tulagi left to the staff". `trial` of the same preview with
        `dates` "chosen" is refused in words that hold 'A written landing is held to a day by its "not before"'. The preview is
        still approved after it.
    U16. `approve` of U13's preview answers `status` "queued" and `limits_queued` 2. `queued` then holds three entries: a
        `set_intent` with `parent` N and `hex` H4 whose `goes_with` names the other two, a `set_limit` `forces` and a `set_limit`
        `not_before` of K. The page's function for SIGNED says the first in the words of U7 and `signedOrders` of that queue is
        empty. `propose` for N now gives the `take_place` at H4 as number K, `maker` "commander", `standing`, and the staff's at H1:
        `writeLines` gives H1 alone. `preview` of `worked_tulagi_alone(N, H4)` again is refused, the engine's reason "intent:K
        already plans the place at " and H4 as the engine writes a hex, which the page says "It is already planned."
    U17. One `take_back` of the first entry is not refused and leaves nothing queued; `propose` gives both takes as the staff's again
        and `writeLines` both lines.
    U18. Previewed and approved again, and a day resolved: intent K is in force under N with `maker` "commander", its plan a draft
        or preparing while the order's plan still waits; `hisLine` of it, from `command_state` with nothing queued and the seat
        able to sign, is marked YOURS, offers GIVE IT BACK TO THE STAFF, and shows "Ships and forces" and "Not before" each with
        CHANGE and LEAVE TO THE STAFF and every other line but the day with CHANGE (item C5). `hisOtherLandings` for N and
        H1 gives K at H4 alone. `preview` of `worked_lunga_alone(N, K, H1)` is valid, with `parent` N and a number above K;
        nothing is approved. `preview` of {"command": "withdraw_intent", "intent": K} is valid with `intent` N.
    U19. Leave to launch given and a day resolved: a `take_place` at H1 with `maker` "staff" is in force under N and the order's plan
        is released; `preview` of `worked_lunga_alone(N, K, H1)` is now refused, the engine's reason beginning "intent:" and
        ending " already plans the place at " and H1; the page says "It is already planned." The page's paper for N is then
        drawn from the command state, where no line is offered WRITE IT (U1).
    The game is put away."""
    import re
    print("-- a landing written under an order in force: the page's functions in node, its text, and the engine taking what it sends", flush=True)
    text = page_text()
    tool_calls = r"api\('(set_intent|set_limit|form_intent|withdraw_intent)'|act\('(set_intent|set_limit|form_intent|withdraw_intent)'"
    # U1, U2: in the page's text
    check(all(f"function {f}(" in text for f in ("writeLines", "writtenAlone", "hisOtherLandings", "readingOfLanding")) and "openPaper('landing'" in text and "paper.kind === 'landing'" in text,
          "U1: the page holds writeLines, writtenAlone, hisOtherLandings and readingOfLanding, and a paper of the kind 'landing'")
    plan = cut_function(text, "  function readPlan(")
    waits = plan[plan.index("if (proposed) {"):plan.index("PAPER_TASKS = {};\n        var make")]
    nodes = "".join(cut_function(text, f"  function {h}(") for h in ("hisBlock", "hisLine", "hisLineRows"))
    check("writeLines(pr.tree, root)" in waits and "canSign()" in waits and "t.write = {" in waits and plan.count("t.write = {") == 1 and "WRITE IT" not in nodes
          and "t.write && !bare" in cut_function(text, "  function paperNode(") and "WRITE IT" in cut_function(text, "  function writeBlock(") and "WRITE IT" not in cut_function(text, "  function paperNode("),
          "U1: WRITE IT is put on a line only for a line writeLines gives of the tree propose gave (a plan that waits), only where canSign(), and the bodies of hisBlock, hisLine and hisLineRows hold none")
    ask, dry, sign = (cut_function(text, f"  function {h}(") for h in ("askLanding", "landingDry", "signLanding"))
    check("body = writtenAlone(c.order, c.l)" in ask and ask.count("api('preview', body)") == 1 and ask.count("api(") == 1, "U2: the paper's reading is preview with the body writtenAlone gives, and nothing added")
    check(sign.count("api('approve', { preview: no })") == 1 and sign.count("api(") == 1 and "askLanding" in cut_function(text, "  function askPreview(") and "signLanding()" in text[text.index("$('paper').addEventListener('submit'"):][:400],
          "U2: SIGN AND SEND is one approve of that preview, and the function that signs makes no other call")
    check("playDry({ preview: previewNo, size: drySize }" in dry and not any(w in dry for w in ("compare", "dates", "intent:", "intent =", "{ intent")) and "landingDry()" in text[text.index("$('p-dry').addEventListener('click'"):][:400],
          "U2: its DRY RUN sends trial with preview and size, and holds no compare, dates or intent")
    own = "".join(cut_function(text, f"  function {h}(") for h in ("writeBlock", "openLanding", "landingHead", "drawLandingPaper", "landingFocus", "knownLandings", "askLanding", "landingDry", "signLanding"))
    check(not re.search(tool_calls, own), "U2: the functions of this paper call the tools set_intent, set_limit, form_intent and withdraw_intent nowhere")
    # The page's own functions, in node
    helpers = "".join(cut_function(text, f"  function {h}(") + "\n" for h in ("cleanName", "num", "hexDist", "hexWords", "nm", "unitNo", "nameText", "sayIntent", "signedWith", "signedOwnLimits", "signedPlanWords", "signedLine",
                                                                              "signedOrders", "whoseLine", "marksOf", "landingTried", "twoPlans", "commas", "lowerFirst", "spreadOf", "runsIn", "orderWordsOf", "orderFound",
                                                                              "intentWords", "knownLandings", "hisLineRows", "hisLine", "giveBackQueued"))
    word = re.search(r"^  var WORD = \{.*?\};$", text, re.M).group(0)
    model = text[text.index("  var LIMITS_OFFERED"):text.index("  // ---- end of the written plan model ----")]
    refusal = (text[text.index("  function cleanName"):text.index("  function sayIntent")] + text[text.index("  function orderWords"):text.index("  function nameOf(")]
               + cut_function(text, "  function commas(n)") + "\n" + text[text.index("  var REFUSALS = ["):text.index("  // What the status line says of orders taken in")])
    code = helpers + word + "\n" + model + refusal + text[text.index("  var COSTS ="):text.index("  function spreadOf")] + r"""
const hexes = [], config = { islands: [{ number: 3, name: 'Guadalcanal and Tulagi', base: 1, places: [1, 4] }] }; let hexRaw = false, PAPER_TASKS = null, paper = null;
function dateOf(d) { return 'AUG ' + (d + 1); } function rich(tag, cls, w) { return el(tag, cls, w); } function placeLink() { return el('span', '', '?'); } function refTo() { return el('span', '', '?'); }
function baseByNumber() { return null; } function plainWords(t) { return t; }
function tulagi(h) { const l = newLanding(h); l.lim.ships = { mode: 'only', task_forces: [10], ships: [] }; l.lim.not_before = 5; return l; }
function lunga(h, after) { const l = newLanding(h); l.lim.after = after; l.lim.risk = 'preserve'; l.by_day = 9; return l; }
function main(x) {
  const out = {}; M.hexNames[x.h1[0] + ',' + x.h1[1]] = 'Lunga'; M.hexNames[x.h4[0] + ',' + x.h4[1]] = 'Tulagi'; M.names['task_force:10'] = 'Transport Group Yoke';
  M.state = x.state || { intents: [] }; M.queue = { entries: x.queue || [] };
  if (x.pure) {
    const fx = x.pure.fixture, clone = o => JSON.parse(JSON.stringify(o));
    // U3
    const staffs = clone(fx); staffs.sub_intents[0].maker = 'staff'; delete staffs.sub_intents[0].standing;
    out.u3 = { fixture: writeLines(fx, 1), staffs: writeLines(staffs, 1), nulls: [writeLines(null, 1), writeLines(undefined, 1), writeLines({}, 1), writeLines({ sub_intents: [fx.sub_intents[0], fx.sub_intents[2]] }, 1)] };
    // U4
    const odd = newLanding(x.h4); odd.by_day = 5; odd.lim.ships = { mode: 'none', task_forces: [], ships: [7] }; odd.lim.land_units = { mode: 'none', list: [4] }; odd.lim.air_groups = { mode: 'only', list: [3] };
    odd.lim.submarines = { mode: 'only', list: [1] }; odd.lim.area = { q: 0, r: 0, dist: 2 }; odd.lim.targets = { kinds: ['carrier'], waters_first: true }; odd.lim.protected = [7]; odd.lim.in_place = true;
    const both = newLanding(x.h4); both.lim.ships = { mode: 'only', task_forces: [10], ships: [7] }; both.lim.land_units = { mode: 'only', list: [4] }; both.lim.source = 1;
    const bal = tulagi(x.h4); bal.lim.risk = 'balanced';
    const set = [tulagi(x.h4), lunga(x.h1, 2), newLanding(x.h1), odd, both, bal, tulagi(x.h4)];
    out.u4 = { tulagi: writtenAlone(1, set[0]), lunga: writtenAlone(1, set[1]), bare: writtenAlone(1, set[2]), odd: writtenAlone(1, set[3]), both: writtenAlone(1, set[4]), balanced: writtenAlone(1, set[5]),
               everyone: set.map(l => { const u = writtenUnder(1, [l])[0]; delete u.intent; return [writtenAlone(1, l), Object.assign({ command: 'set_intent', parent: 1 }, u)]; }) };
    // U5
    out.u5 = hisOtherLandings(1, x.h1, x.pure.u5.intents, x.pure.u5.entries);
    // U6
    const press = tulagi(x.h4); press.lim.risk = 'press'; const why = refusalWords('the limit is wider than what its parent intent:1 allows');
    out.u6 = { planned: refusalWords("intent:2 already plans the place at (3,-5)"), wider: why, said: orderWordsOf(1, orderFound(1)), refused: [1, 2, 4].map(k => refusedAlone(press, k, why)), signed: signedAloneWords(x.h4),
               write: writeWords(x.h4, 'your order to seize and hold Guadalcanal and Tulagi') };
    // U8
    const p = x.pure.u8.p, known = x.pure.u8.known, listed = clone(p); listed.with_change.tree.sub_intents.push({ number: 2, kind: 'take_place', hex: [3, -5], parent: 1, maker: 'commander', standing: true });
    const r = readingOfLanding(p, known), bare = readingOfLanding(p, []), twice = readingOfLanding(listed, known);
    out.u8 = { r: r, marks: marksOf(r), bare: bare && bare.map(e => e.number), twice: twice && twice.map(e => e.number), none: [readingOfLanding({ intent: 3, command: p.command, with_change: {} }, known), readingOfLanding({ intent: 3, command: p.command }, known), readingOfLanding(null, known)] };
    // U9
    M.state = { intents: [] }; M.queue = { entries: [] }; const j = x.pure.u9.j, same = clone(j); same.asked.tried_intent = 1;
    out.u9 = { named: landingTried(j, x.h4), bare: landingTried(j), same: [landingTried(same, x.h4), landingTried(same)], two: twoPlans(j, landingTried(j, x.h4)).staffs_is };
  }
  if (x.signed) {
    M.state = x.state; const q = x.signed.queue; M.queue = { entries: q }; const first = q.filter(e => e.command.kind === 'set_intent' && e.command.parent != null)[0];
    out.signed = { line: signedLine(first).textContent, orders: signedOrders().length, order_line: x.signed.order ? signedLine(q.filter(e => e.command.kind === 'set_intent' && e.command.parent == null)[0]).textContent : null };
    M.queue = { entries: [first] }; out.signed.bare = signedLine(Object.assign({}, first, { goes_with: [] })).textContent;
  }
  if (x.lines) out.lines = writeLines(x.lines.tree, x.lines.order).map(l => l.hex);
  if (x.reading) {
    const rd = readingOfLanding(x.reading.p, knownLandings()); out.reading = { marks: marksOf(rd), numbers: rd.map(e => e.number) };
  }
  if (x.his) {
    const by = {}; x.state.intents.forEach(i => { by[i.number] = i; }); const h = hisLine(by[x.his.k], x.queue || [], true);
    out.his = h && { mark: h.mark, giveBack: h.giveBack, rows: h.rows.map(r => [r.key, r.set, r.change, r.back]) };
    out.others = hisOtherLandings(x.his.n, x.his.hex, x.state.intents, x.queue || []);
  }
  if (x.trial) { const ct = landingTried(x.trial, x.h4); out.trial = { land: ct, two: twoPlans(x.trial, ct).staffs_is }; }
  return out;
}
"""
    # The engine's names for the places, and the architect's fixtures
    check(begin(bridge, "guadalcanal-39-days", "engine", "person") == {"ok": True}, "begun: the person Japanese, to read the hexes of Lunga and Tulagi")
    placed = {b["base"]["handle"]: [b["place"]["q"], b["place"]["r"]] for b in Person(bridge.table).call("list_bases")["ok"]["bases"]}
    h1, h4 = placed["base:1"], placed["base:4"]
    check(post(bridge.table + "/new") == {"ok": True}, "the game is put away")
    sub = lambda number, kind, parent, hex_=None, maker="staff", **more: dict({"number": number, "kind": kind, "parent": parent, "hex": hex_, "maker": maker}, **more)
    fixture = {"sub_intents": [sub(2, "take_place", 1, [3, -5], "commander", standing=True), sub(3, "take_place", 1, [2, -4]), sub(4, "hold", 1), sub(12, "ready_landing", 2, [3, -5]),
                               sub(13, "ready_landing", 3, [2, -4]), sub(14, "take_place", 3, [9, 9])]}
    intents5 = [{"number": 1, "kind": "control_island", "maker": "commander", "parent": None, "hex": None, "in_force": True},
                {"number": 2, "kind": "take_place", "maker": "commander", "parent": 1, "hex": [3, -5], "in_force": True},
                {"number": 5, "kind": "take_place", "maker": "commander", "parent": 1, "hex": [2, -4], "in_force": True},
                {"number": 6, "kind": "take_place", "maker": "commander", "parent": 1, "hex": [8, 8], "in_force": False},
                {"number": 7, "kind": "take_place", "maker": "staff", "parent": 1, "hex": [7, 7], "in_force": True},
                {"number": 8, "kind": "take_place", "maker": "commander", "parent": None, "hex": [6, 6], "in_force": True},
                {"number": 9, "kind": "take_place", "maker": "commander", "parent": 20, "hex": [4, 4], "in_force": True}]
    entries5 = [{"command": {"kind": "set_intent", "intent": 12, "intent_kind": "take_place", "parent": 1, "hex": [5, -5]}}, {"command": {"kind": "set_intent", "intent": 13, "intent_kind": "take_place", "parent": 20, "hex": [4, 5]}},
                {"command": {"kind": "set_limit", "intent": 12, "limit": "risk", "risk": "preserve"}}]
    p8 = {"intent": 3, "command": {"hex": [2, -4], "parent": 1}, "with_change": {"tree": {"sub_intents": [sub(4, "hold", 1), sub(12, "ready_landing", 2), sub(13, "ready_landing", 3)]}}}
    known8 = [sub(1, "control_island", None, None, "commander"), sub(2, "take_place", 1, [3, -5], "commander"), sub(7, "take_place", 1, [7, 7], "staff"), sub(9, "take_place", 20, [4, 4], "commander")]
    spread = {"lowest": 0, "middle": 0, "highest": 0}
    world = lambda: {"worlds": [1, 2], "met_and_kept": [], "met_and_lost_again": [], "not_met": [1, 2], "met_days": None}
    j9 = {"asked": {"tried_intent": 9}, "last_day": 8, "cost": {}, "enemy_lost": {}, "beside": {"of": "left_to_the_staff", "order": 1, "with_your_plan": world(), "how_it_went": world(), "cost": {}, "enemy_lost": {},
                                                                                              "world_for_world": {"apart": [], "both": [], "neither": [1, 2], "with_the_staffs_alone": [], "with_your_plan_alone": []}}}
    state7 = {"intents": [{"number": 1, "kind": "control_island", "island": 3, "maker": "commander", "parent": None, "hex": None, "in_force": True}]}
    queue7 = [{"command": {"kind": "set_intent", "intent": 2, "intent_kind": "take_place", "parent": 1, "hex": h4}, "place": {"queue": "commands", "number": 1}, "goes_with": [{"queue": "commands", "number": 2}, {"queue": "commands", "number": 3}], "acts": {"at": "dusk"}},
              {"command": {"kind": "set_limit", "intent": 2, "limit": "forces", "task_forces": [10], "ships": []}, "place": {"queue": "commands", "number": 2}, "goes_with": [], "acts": {"at": "dusk"}},
              {"command": {"kind": "set_limit", "intent": 2, "limit": "not_before", "from_day": 5}, "place": {"queue": "commands", "number": 3}, "goes_with": [], "acts": {"at": "dusk"}}]
    pure = run_in_node(code, {"h1": h1, "h4": h4, "state": state7, "queue": queue7, "pure": {"fixture": fixture, "u5": {"intents": intents5, "entries": entries5}, "u8": {"p": p8, "known": known8}, "u9": {"j": j9}}, "signed": {"queue": queue7}})
    # U3
    u3 = pure["u3"]
    check(u3["fixture"] == [{"hex": [2, -4], "number": 3}] and u3["staffs"] == [{"hex": [3, -5], "number": 2}, {"hex": [2, -4], "number": 3}] and u3["nulls"] == [[], [], [], []],
          f"U3: writeLines gives the one line at (2,-4) of the fixture (not the standing landing of his, a hold, or a take under another task), both once entry 2 is the staff's, and none of no tree ({u3})")
    # U4
    u4 = pure["u4"]
    check(u4["tulagi"] == worked_tulagi_alone(1, (3, -5)) and u4["lunga"] == worked_lunga_alone(1, 2, (2, -4)) and all("intent" not in u4[k] for k in ("tulagi", "lunga", "bare")),
          f"U4: writtenAlone of the worked landings is exactly the architect's bodies, and carries no intent ({u4['tulagi']}, {u4['lunga']})")
    check(u4["bare"] == {"command": "set_intent", "parent": 1, "intent_kind": "take_place", "hex": [2, -4], "limits": []} and "by_day" not in u4["bare"],
          f"U4: a landing with nothing set sends limits empty and no by_day ({u4['bare']})")
    check(all(a == b for a, b in u4["everyone"]) and not any(k in json.dumps([u4["odd"]]) for k in ("none_of", "air_groups", "submarines", "area", "targets", "protected", "in_place")) and u4["odd"]["limits"] == []
          and u4["both"]["limits"] == [{"limit": "forces", "task_forces": [10], "ships": [], "source": 1, "land_units": [4]}] and u4["balanced"]["limits"][-1] == {"limit": "risk", "risk": "balanced"}
          and not any(l["limit"] == "risk" for l in u4["tulagi"]["limits"]),
          "U4: for every landing writtenAlone is writtenUnder less its intent, with command and parent: a risk never set sends none, balanced once set is sent, and no none_of, single ship, air group, area, target or protected ship is sent")
    # U5
    check(pure["u5"] == [{"number": 2, "hex": [3, -5]}, {"number": 12, "hex": [5, -5]}], f"U5: hisOtherLandings gives his landings under the order, in force or queued, by number, and no other ({pure['u5']})")
    # U6
    u6 = pure["u6"]
    check(u6["said"] == "your order to seize and hold Guadalcanal and Tulagi" and u6["write"] == "Write the landing at Tulagi under your order to seize and hold Guadalcanal and Tulagi."
          and "writeWords(hex, said)" in cut_function(text, "  function openLanding(") and "orderLink(order)" in cut_function(text, "  function openLanding("),
          f"U6: THE ORDER's text is exactly Write the landing at Tulagi under your order to seize and hold Guadalcanal and Tulagi. ({u6['write']})")
    check(u6["planned"] == "It is already planned." and u6["wider"] == "It is wider than the order above it allows.", f"U6: refusalWords says It is already planned. and, as ever, that a limit is wider than the order above it allows ({u6['planned']}, {u6['wider']})")
    check(u6["refused"][0]["words"] == u6["wider"] and u6["refused"][1]["words"] == "Ships and forces: " + u6["wider"] and u6["refused"][2]["words"] == "Risk: It is wider than the order above it allows." and u6["refused"][2]["key"] == "risk",
          f"U6: a refusal at position 1 is said as the reason alone, at position 2 as Ships and forces: and the reason, at position 4 of the Tulagi landing with Risk press exactly Risk: It is wider than the order above it allows. ({u6['refused']})")
    check(u6["signed"] == "Signed: the landing at Tulagi is yours. The staff takes it up at 1800." and "signedAloneWords(c.hex)" in cut_function(text, "  function signLanding("),
          f"U6: the status line once signed is exactly Signed: the landing at Tulagi is yours. The staff takes it up at 1800. ({u6['signed']})")
    # U7
    s7 = pure["signed"]
    begins = "The landing at Tulagi: written under your order to seize and hold Guadalcanal and Tulagi · Ships and forces: Transport Group Yoke · Not before: "
    check(s7["line"] == begins + "AUG 5" and not re.search(r"Order:|Capture", s7["line"]) and s7["orders"] == 0,
          f"U7: SIGNED says the landing as The landing at Tulagi: written under your order to seize and hold Guadalcanal and Tulagi, then its limits, with no Order: and no Capture, and signedOrders gives none ({s7['line']})")
    check(s7["bare"] == "The landing at Tulagi: written under your order to seize and hold Guadalcanal and Tulagi", f"U7: with no limit queued it is exactly that ({s7['bare']})")
    own_orders = run_in_node(code, {"h1": h1, "h4": h4, "state": state7, "queue": [], "signed": {"order": True, "queue": [{"command": {"kind": "set_intent", "intent": 1, "intent_kind": "control_island", "island": 3}, "place": {"queue": "commands", "number": 1}, "goes_with": [], "acts": {"at": "dusk"}},
                                                                                                                            queue7[0]]}})["signed"]
    check(own_orders["order_line"].startswith("Order: ") and own_orders["orders"] == 1, f"U7: a queued set_intent with no parent is said as today, and signedOrders still gives no entry with a parent ({own_orders['order_line']})")
    # U8
    u8 = pure["u8"]
    check([e["number"] for e in u8["r"]] == [3, 2, 4, 12, 13] and u8["r"][0] == {"number": 3, "kind": "take_place", "hex": [2, -4], "parent": 1, "maker": "commander"}
          and u8["r"][1] == {"number": 2, "kind": "take_place", "hex": [3, -5], "parent": 1, "maker": "commander", "standing": True} and u8["r"][2:] == p8["with_change"]["tree"]["sub_intents"],
          f"U8: readingOfLanding gives five entries numbered 3, 2, 4, 12, 13: his landing, his other landing standing, and the tree's own unchanged ({[e['number'] for e in u8['r']]})")
    check(u8["marks"] == {"3": "YOURS", "2": "YOURS", "4": "THE STAFF’S", "12": "THE STAFF’S", "13": "THE STAFF’S"} and u8["bare"] == [3, 4, 12, 13] and u8["twice"] == [3, 4, 12, 13, 2] and u8["none"] == [None, None, None],
          f"U8: marksOf of it is YOURS for 3 and 2 and THE STAFF’S for the rest; with known empty 3, 4, 12, 13; a landing the tree lists is not added again; no tree gives null ({u8['marks']}, {u8['bare']}, {u8['twice']}, {u8['none']})")
    # U9
    u9 = pure["u9"]
    check(u9["named"] == "Tulagi" and u9["bare"] == "that place" and u9["same"] == [None, None], f"U9: landingTried names the paper's own place, says that place with none given, and is null for the order itself ({u9})")
    check(u9["two"] == "The staff’s plan is this order with the landing at Tulagi left to the staff.", f"U9: twoPlans says exactly The staff’s plan is this order with the landing at Tulagi left to the staff. ({u9['two']})")
    # U10, U11: a reason as the plan's paper shows it (the view of B's check of a reason)
    heads = ["orderWords", "plainCounts", "shareWords", "tiredBit", "plainFact", "cautionPart", "cautionWords", "cautionTexts", "cleanName", "num", "hexDist", "hexWords", "nameText", "intentWords", "plainWords",
             "tidyWorked", "paperPre", "paperText", "reasonWords", "cutTop", "oneFact", "threatsOf", "placeSpan", "taskWords", "rich", "plainLinks", "refTo", "nameOf", "hexRef", "hexPlace", "whyView",
             "newTask", "hisNumbers", "hisNodesIn", "writtenMarks", "hisHex", "hisLanding", "hisLink", "planLinks", "goToHis", "draftHis", "landingWords", "landingCap", "limitLinks", "limitSetOn",
             "limitLinkWords", "limitInState", "isDraftNo", "markHis", "paperLine", "orderWordsOf", "orderLink", "orderFound", "commas", "sayIntent", "sameHex", "limitJump"]
    vcode = "".join(cut_function(text, f"  function {h}(") + "\n" for h in heads) + word + "\n" + re.search(r"  var MENTION = .*\n", text).group(0)
    vcode += text[text.index("  var LIMIT_LINK ="):text.index("  function limitLinkWords(")] + r"""
Node.prototype.addEventListener = function () {}; document.createElement = function (t) { return new Node(t); };
const hexes = [], config = { islands: [] }; let hexRaw = false, PAPER_TASKS = null, PAPER_ROOT = null, PLACE_HEX = null, paper = null, previewIntent = null, planState = { written: [] };
const paperOpen = {}; function paperArcsDraw() {} function paperArc() { return null; } function planEnd() { return null; } function dateOf() { return ''; }
M.contacts = []; M.bases = []; M.enemyBases = []; M.forces = []; M.units = [];
function walk(n, f) { f(n); (n.kids || []).forEach(k => walk(k, f)); }
function view(state, hexNames, own, reason, landing) {
  M.state = state; M.queue = { entries: [] }; M.hexNames = hexNames; Object.keys(hexNames).forEach(k => { hexAt[k] = [0, 0, 0, 0, 0]; }); paper = landing ? { kind: 'landing', write: landing } : null;
  const t = newTask(own, 'Order'); t.reasons = [reason]; t.nothing = [reason.worked];
  const w = whyView(t), blocks = [];
  if (!w) return { blocks: [] };
  w.kids.forEach(k => {
    if (k.className === 'wsub') blocks.push({ title: k.textContent, items: [] });
    else if (k.className === 'rpoints' && blocks.length) k.kids.forEach(li => { const links = []; walk(li, n => { if (n.className && /\bref\b/.test(n.className)) links.push(n.textContent); }); blocks[blocks.length - 1].items.push({ text: li.textContent, links: links }); });
  });
  return { blocks: blocks, text: w.textContent };
}
function main(x) { return x.views.map(v => view(x.state, x.hexNames, v.own, v.reason, v.landing)); }
"""
    state = {"intents": [{"number": 1, "kind": "control_island", "maker": "commander", "parent": None, "hex": None, "in_force": True, "island": 3},
                         {"number": 2, "kind": "take_place", "maker": "commander", "parent": 1, "hex": [3, -5], "in_force": True},
                         {"number": 3, "kind": "take_place", "maker": "commander", "parent": 1, "hex": [2, -4], "in_force": True},
                         {"number": 4, "kind": "hold", "maker": "staff", "parent": 1, "hex": None, "in_force": True, "base": {"handle": "base:1", "name": "Lunga"}},
                         {"number": 30, "kind": "hold", "maker": "staff", "parent": 1, "hex": None, "in_force": True, "base": {"handle": "base:1", "name": "Lunga"}}]}
    reasons = [r for r, _ in REASONS_AND_HIS_NODES]
    kept = {"intent": 2, "hex": [3, -5]}
    said = run_in_node(vcode, {"state": state, "hexNames": {"2,-4": "Lunga", "3,-5": "Tulagi"}, "views": [
        {"own": 3, "reason": reasons[1]}, {"own": 1, "reason": reasons[4]}, {"own": 4, "reason": reasons[3]},
        {"own": 2, "reason": {"serves": {"intent": 1}, "limits": None, "worked": "intent:2, the commander's, plans the place at (3,-5): the staff forms no take beside it."}, "landing": {"number": 2, "hex": [3, -5]}},
        {"own": 4, "reason": {"serves": {"intent": 4}, "limits": None, "worked": "intent:2, the commander's, plans the place at (3,-5): the staff forms no take beside it."}, "landing": {"number": 2, "hex": [3, -5]}}]})
    two, five, four, line_own, line_other = said
    limits = lambda v: [i for b in v["blocks"] if b["title"] == "YOUR LIMITS" for i in b["items"]]
    check([(i["text"], i["links"]) for i in limits(two)] == [("its risk", ["its risk"])] and " on " not in limits(two)[0]["text"],
          f"U10: the second reason, under his own landing's line, lists its limit as exactly its risk, one link and no on ({limits(two)})")
    check([(i["text"], i["links"]) for i in limits(five)] == [("the forces it may use on your landing at Tulagi", ["the forces it may use", "your landing at Tulagi"])]
          and not any("your order to" in i["text"] for v in (two, five) for i in limits(v)), f"U10: the fifth, under the order's line, lists exactly the forces it may use on your landing at Tulagi, two links, and no your order to ({limits(five)})")
    check([(i["text"], i["links"]) for i in limits(four)] == [("the forces it may use on your order to seize and hold", ["the forces it may use", "your order to seize and hold"])], f"U10: the fourth, a limit of the order itself under a task of the staff's, is said as the page on main says it ({limits(four)})")
    # U11
    held = [i for b in line_own["blocks"] if b["title"] == "HOLDS IT BACK" for i in b["items"]]
    lower = lambda s: s[:1].lower() + s[1:]
    check(held and lower(held[0]["text"]) == "your landing at Tulagi stands: the staff forms no take beside it." and [lower(l) for l in held[0]["links"]] == ["your landing at Tulagi"]
          and not re.search(r"intent:|the commander|, your,", line_own["text"] + line_other["text"]), f"U11: the engine's line about the landing in hand is shown as your landing at Tulagi stands: the staff forms no take beside it., the place a link ({held[:1]})")
    check(not any(b["title"] == "YOUR PLAN" for v in (line_own, line_other) for b in v["blocks"]), f"U11: its WHY has no YOUR PLAN link to the landing whose paper it is ({[b['title'] for v in (line_own, line_other) for b in v['blocks']]})")
    # Through the bridge: the 39 days, the person Allied against the engine; the order alone signed, one day resolved
    check(begin(bridge, "guadalcanal-39-days", "person", "engine") == {"ok": True}, "begun: the person Allied against the engine")
    person = Person(bridge.table)
    command = {"command": "set_intent", "intent_kind": "control_island", "island": 3}
    n = person.call("preview", command)["ok"]["intent"]
    check(person.call("approve", {"preview": person.call("preview", command)["ok"]["preview"]})["ok"]["status"] == "queued", "the order to seize and hold island 3 is signed alone")
    person.call("end_day")

    def island(**more):
        return dict({"h1": h1, "h4": h4, "state": person.call("command_state")["ok"], "queue": person.call("queued")["ok"]["entries"]}, **more)

    # U12
    st = person.call("command_state")["ok"]
    mine = [i for i in st["intents"] if i["number"] == n][0]
    plan_of = {p_["number"]: p_ for p_ in st["plans"]}
    check(mine["in_force"] and not st["leaves"]["launch"] and plan_of[mine["plan"]]["state"] in ("preparing", "draft") and not [i for i in st["intents"] if i["parent"] == n],
          f"U12: the order {n} is in force, leave to launch is not given, its plan is {plan_of[mine['plan']]['state']} and no intent stands under it")
    tree = person.call("propose", {"intent": n})["ok"]["tree"]
    takes = [(i["hex"], i["maker"], i.get("standing")) for i in tree["sub_intents"] if i["kind"] == "take_place" and i["parent"] == n]
    check(sorted(t[0] for t in takes) == sorted([h1, h4]) and all(t[1] == "staff" and not t[2] for t in takes),
          f"U12: propose for {n} gives a take_place at the hex of Lunga and of Tulagi, each the staff's and not standing ({takes})")
    lines = run_in_node(code, island(lines={"tree": tree, "order": n}))["lines"]
    check(sorted(lines) == sorted([h1, h4]) and len(lines) == 2, f"U12: writeLines of that tree and {n} gives two lines, at the hex of Lunga and of Tulagi ({lines})")
    # U13
    shown = person.call("preview", worked_tulagi_alone(n, h4))["ok"]
    k = shown["intent"]
    sub_ = shown["with_change"]["tree"]["sub_intents"]
    check(shown.get("valid") is True and shown["command"]["parent"] == n and shown["command"]["hex"] == h4 and k > n and shown["under"] == [],
          f"U13: preview of the worked landing at Tulagi is valid: its command has parent {n} and the hex of Tulagi, its intent is {k}, its under is empty")
    check(not [i for i in sub_ if i["number"] == k] and not [i for i in sub_ if i["kind"] == "take_place" and i["hex"] == h4]
          and [i for i in sub_ if i["kind"] == "take_place" and i["hex"] == h1 and i["maker"] == "staff" and i["parent"] == n] and [i for i in sub_ if i["kind"] == "ready_landing" and i["parent"] == k]
          and [t for t in shown["with_change"]["tree"]["no_orders"] if t.startswith(f"intent:{k}, the commander's, plans the place at")],
          f"U13: its tree lists no entry numbered {k}, no take_place at the hex of Tulagi, the staff's take at the hex of Lunga and a ready_landing under {k}; among its no_orders is the line about intent:{k}")
    got = run_in_node(code, island(reading={"p": shown}))["reading"]
    check(got["marks"][str(k)] == "YOURS" and all(v == "THE STAFF’S" for key, v in got["marks"].items() if key != str(k)) and got["numbers"][0] == k,
          f"U13: marksOf of readingOfLanding is YOURS for {k} and THE STAFF’S for every other entry ({got['marks']})")
    # U14
    press = [{"limit": "forces", "task_forces": [10], "ships": []}, {"limit": "not_before", "from_day": 5}, {"limit": "risk", "risk": "press"}]
    refused = person.call("preview", dict(worked_tulagi_alone(n, h4), limits=press))["ok"]
    check(refused.get("status") == "refused" and refused["of_batch"] == {"position": 4, "size": 4} and refused["reason"] == f"the limit is wider than what its parent intent:{n} allows",
          f"U14: the same with Risk press is refused with of_batch position 4, size 4, the engine's reason being the limit is wider than what its parent allows ({refused.get('of_batch')}, {refused.get('reason')})")
    shown = person.call("preview", worked_tulagi_alone(n, h4))["ok"]
    # U15
    trial = person.call("trial", {"preview": shown["preview"], "size": "small"})["ok"]
    asked, beside = trial.get("asked") or {}, trial.get("beside") or {}
    check(asked.get("second_trial") is True and asked.get("tried_intent") == k and beside.get("of") == "left_to_the_staff" and beside.get("order") == n,
          f"U15: trial of that preview at the size small is answered with second_trial true, tried_intent {k}, beside.of left_to_the_staff and beside.order {n} ({asked.get('second_trial')}, {asked.get('tried_intent')}, {beside.get('of')}, {beside.get('order')})")
    said_two = run_in_node(code, island(trial=trial))["trial"]
    check(said_two["land"] == "Tulagi" and "the landing at Tulagi left to the staff" in said_two["two"], f"U15: twoPlans of it and Tulagi says the landing at Tulagi left to the staff ({said_two})")
    dated = person.call("trial", {"preview": shown["preview"], "size": "small", "dates": "chosen"})
    check('A written landing is held to a day by its "not before"' in str(dated.get("refused", "")), f"U15: trial of the same preview with dates chosen is refused in the words of the tool ({str(dated.get('refused', ''))[:120]})")
    # U16
    approved = person.call("approve", {"preview": shown["preview"]})["ok"]
    check(approved["status"] == "queued" and approved["limits_queued"] == 2, f"U16: approve of that preview answers queued and limits_queued 2 ({approved.get('status')}, {approved.get('limits_queued')})")
    held = person.call("queued")["ok"]
    top = [e for e in held["entries"] if e["command"]["kind"] == "set_intent"]
    check(len(held["entries"]) == 3 and len(top) == 1 and top[0]["command"].get("parent") == n and top[0]["command"]["hex"] == h4 and len(top[0]["goes_with"]) == 2
          and sorted(e["command"]["limit"] for e in held["entries"] if e["command"]["kind"] == "set_limit" and e["command"]["intent"] == k) == ["forces", "not_before"],
          f"U16: queued then holds a set_intent with parent {n} and the hex of Tulagi whose goes_with names a forces and a not_before limit of {k}")
    signed = run_in_node(code, island(signed={"queue": held["entries"]}))["signed"]
    check(signed["line"].startswith("The landing at Tulagi: written under your order to seize and hold Guadalcanal and Tulagi · Ships and forces: ") and " · Not before: " in signed["line"] and signed["orders"] == 0 and not re.search(r"Order:|Capture", signed["line"]),
          f"U16: the page's function for SIGNED says the first in the words of U7, and signedOrders of that queue is empty ({signed['line']})")
    after = person.call("propose", {"intent": n})["ok"]["tree"]
    takes = {i["number"]: i for i in after["sub_intents"] if i["kind"] == "take_place" and i["parent"] == n}
    check(takes[k]["maker"] == "commander" and takes[k].get("standing") and takes[k]["hex"] == h4 and [i for i in takes.values() if i["maker"] == "staff" and i["hex"] == h1],
          f"U16: propose for {n} now gives the take_place at the hex of Tulagi as number {k}, the commander's and standing, and the staff's at the hex of Lunga")
    check(run_in_node(code, island(lines={"tree": after, "order": n}))["lines"] == [h1], "U16: writeLines gives the hex of Lunga alone")
    again = person.call("preview", worked_tulagi_alone(n, h4))["ok"]
    check(again.get("status") == "refused" and again["reason"] == f"intent:{k} already plans the place at ({h4[0]},{h4[1]})" and pure["u6"]["planned"] == "It is already planned.",
          f"U16: previewing the worked landing at Tulagi again is refused, the engine's reason being intent:{k} already plans the place at that hex, which the page says It is already planned. ({again.get('reason')})")
    # U17
    entry = top[0]
    taken = person.call("take_back", {"queue": entry["place"]["queue"], "number": entry["place"]["number"], "as_of": held["as_of"]})["ok"]
    back = person.call("propose", {"intent": n})["ok"]["tree"]
    check(taken.get("status") != "refused" and person.call("queued")["ok"]["entries"] == [] and all(i["maker"] == "staff" for i in back["sub_intents"] if i["kind"] == "take_place" and i["parent"] == n)
          and sorted(run_in_node(code, island(lines={"tree": back, "order": n}))["lines"]) == sorted([h1, h4]),
          "U17: one take_back of the first entry is not refused and leaves nothing queued; propose gives both takes as the staff's again and writeLines both lines")
    # U18
    shown = person.call("preview", worked_tulagi_alone(n, h4))["ok"]
    k = shown["intent"]
    check(person.call("approve", {"preview": shown["preview"]})["ok"]["status"] == "queued", "U18: the landing at Tulagi is previewed and approved again")
    person.call("end_day")
    st = person.call("command_state")["ok"]
    his = [i for i in st["intents"] if i["number"] == k]
    plans = {p_["number"]: p_ for p_ in st["plans"]}
    check(his and his[0]["in_force"] and his[0]["maker"] == "commander" and his[0]["parent"] == n and plans[his[0]["plan"]]["state"] in ("draft", "preparing") and plans[[i for i in st["intents"] if i["number"] == n][0]["plan"]]["state"] in ("draft", "preparing"),
          f"U18: intent {k} is in force under {n}, the commander's, its plan {plans[his[0]['plan']]['state']} while the order's plan still waits")
    line = run_in_node(code, island(his={"k": k, "n": n, "hex": h1}))
    rows = {r[0]: r[1:] for r in line["his"]["rows"]}
    check(line["his"]["mark"] == "YOURS" and line["his"]["giveBack"] is True and rows["ships"] == [True, True, True] and rows["not_before"] == [True, True, True]
          and all(v[1] for key, v in rows.items() if key != "by_day") and all(not v[2] for key, v in rows.items() if v[0] is False) and "by_day" not in rows,
          f"U18: hisLine of it is YOURS, offers GIVE IT BACK TO THE STAFF, and shows Ships and forces and Not before with CHANGE and LEAVE TO THE STAFF and every other line with CHANGE ({rows})")
    check("t.his = hisLine(byNum[t.n]" in waits, "U18 (C5): the plan's paper of a plan that waits gives a landing of his the lines of one in force")
    check(line["others"] == [{"number": k, "hex": h4}], f"U18: hisOtherLandings for the order and the hex of Lunga gives {k} at the hex of Tulagi alone ({line['others']})")
    lu = person.call("preview", worked_lunga_alone(n, k, h1))["ok"]
    check(lu.get("valid") is True and lu["command"]["parent"] == n and lu["intent"] > k and person.call("queued")["ok"]["entries"] == [],
          f"U18: preview of the worked landing at Lunga is valid, with parent {n} and a number above {k}, and nothing is approved")
    wd = person.call("preview", {"command": "withdraw_intent", "intent": k})["ok"]
    check(wd.get("valid") is True and wd["intent"] == n, f"U18: preview of withdraw_intent {k} is valid with intent {n}")
    # U19
    person.call("set_leave", {"leave": "launch", "given": True})
    person.call("end_day")
    st = person.call("command_state")["ok"]
    plans = {p_["number"]: p_ for p_ in st["plans"]}
    took = [i for i in st["intents"] if i["kind"] == "take_place" and i["parent"] == n and i["hex"] == h1 and i["in_force"]]
    check(took and all(i["maker"] == "staff" for i in took) and plans[[i for i in st["intents"] if i["number"] == n][0]["plan"]]["state"] == "released",
          f"U19: a take_place at the hex of Lunga with maker staff is in force under {n} and the order's plan is released")
    late = person.call("preview", worked_lunga_alone(n, k, h1))["ok"]
    check(late.get("status") == "refused" and re.fullmatch(r"intent:\d+ already plans the place at \(%d,%d\)" % tuple(h1), late["reason"]) and pure["u6"]["planned"] == "It is already planned.",
          f"U19: preview of the worked landing at Lunga is now refused, the engine's reason beginning intent: and ending already plans the place at that hex, which the page says It is already planned. ({late.get('reason')})")
    check(plans[[i for i in st["intents"] if i["number"] == n][0]["plan"]]["state"] == "released" and any(i["parent"] == n for i in st["intents"])
          and "mp.state === 'released' && !(a[0].intents || []).some(function (i) { return i.parent === root; })" in plan,
          "U19: the page's paper for the order is then drawn from the command state (its plan is released and has tasks), where no line is offered WRITE IT")
    check(post(bridge.table + "/new") == {"ok": True}, "the game is put away")


# ---- Rung 1 on the table (decision 0237). The statements are the architect's, written before the code with
# docs/decisions/as-built/0237-the-first-three-rungs.md, "Planned: rung 1 on the table", which has the entry, the directive and the
# verdict's words in full. None of the four is called from main() until it is built. An expected value below that the build cannot
# meet goes back to the architect: it is not changed to pass.

RUNG_ONE = "ladder-1-one-ship"
RUNG_ONE_MISSION = {"measure": "every_night_fed", "last_day": 14,
                    "places": [{"q": 0, "r": 0, "name": "Saltmere"}, {"q": 5, "r": 0, "name": "Thornwick"}]}
RUNG_ONE_MET = ["Mission met.", "Every man was fed every night to the end of day 14, at Saltmere and at Thornwick."]


def rung_one_order(floor, interval):
    """The supply order as the paper sends it for a reading: base 2 (T), with ship 1 and base 1 (S) as its forces."""
    return {"command": "set_intent", "intent_kind": "keep_supplied", "base": 2, "floor_days": floor, "interval_days": interval,
            "limits": [{"limit": "forces", "ships": [1], "task_forces": [], "source": 1}]}


def rung_one_on_the_list(bridge):
    """Rung 1 on the list, its directive, the screen and a game with no date.

    In the files:
    L1. The first entry of `table/scenarios.json` has the id "ladder-1-one-ship", the name "Rung 1: One ship", `dates` "An invented
        sea", `days` 14, `placeholder` true, the map "data/map/placeholder_ladder.toml", no key `start`, `islands` empty, three `lines`
        of which the last begins "A fictional scenario", `sides` with the key `allied` alone, `directives` with the key `allied` alone,
        `mission` equal to RUNG_ONE_MISSION, and one pairing: {allied "person", japanese "engine", engine "absent", file
        "data/scenarios/ladder/138_one_ship.toml"}. The whole entry is the one written in the as-built section.
    L2. Every other entry is what it was: none has the key `mission` or `placeholder`, none has a pairing whose `engine` is "absent",
        and each has a `start`.
    L3. `table/directives/ladder_1_allied.json` has one directive, number 1, `when` "start", from "Area Commander", to "Commander,
        Saltmere", subject "Both garrisons fed", with three parts headed "1. Situation", "2. Mission" and "3. Guidance". The text of its mission
        is one paragraph and begins with the entry's `sides.allied`, which is its first sentence, "Keep both garrisons fed." (the card on
        the new game screen says the mission in brief and the directive says it in full: as-built, "The card on the new game screen, cut short"). Its guidance names "Thornwick", "Saltmere" and "two numbers", and its second paragraph is "Then tell the staff that plans launch when ready, under YOUR ORDERS,
        and carry on: it will not sail the ship without that leave."

    In the page's text:
    L4. `ENGINE_IS` has the key `absent`, whose words are "There is no enemy in this game: the Japanese side has nothing." for the
        Japanese side, and keeps `staff`, `script` and `none` as they were.
    L5. `dateOf`, cut from the page and run in node with a config whose `start` is the empty string, gives the empty string for days 0,
        1 and 13. No place where the page writes a day shows nothing for it: each use of `dateOf` whose result is shown has a fallback
        in words ("day 3", "Day 3"), the three that had none included ("Not before" on a force's card, and the two lines of what comes
        within the week in the staff's summary).

    Through the bridge:
    L6. The screen's list has the rung first, with one pairing, and names no file and no `mission` (what the screen is given of a
        scenario is unchanged). The game begins: `/config` has `seat` "allied", `start` the empty string, `islands` empty, the one
        directive, and `mission` equal to RUNG_ONE_MISSION. The seat's `list_bases` has two bases; for each place of the mission, the
        page's `cleanName` (in node) of the name of the base in that hex is the place's `name`.
    L7. The seat's tools do not include `trial`. `get_briefing` gives `heading.last_day` 14.
    L8. A game of another scenario begun after it (the Eastern Solomons, a person Allied against the engine) has no key `mission` in
        its `/config`.
    L9. (The designer's answer of Nov 27, 2026: leave to launch is his to give on the first evening, by the page's own switch.) In the
        page's text, YOUR ORDERS has the line "Plans launch: " with a button that reads "WHEN READY" while the leave is withheld and
        sends `set_leave` {leave "launch", given true}; it is disabled only where `canSign()` is false, and `canSign` is false only in
        a watched game, a game that is over, or while time runs. In the game of L6, before any day is fought, `command_state` gives
        `leaves.launch` false and `leaves.prepare` true; `set_leave` {leave "launch", given true} is answered `status` "queued"; and
        `command_state` then gives `leaves.launch` true.
    Each game is put away after it."""
    print("-- rung 1 on the list", flush=True)
    root = os.path.dirname(HERE)
    entries = json.load(open(os.path.join(HERE, "scenarios.json")))["scenarios"]
    first = entries[0]
    check(first["id"] == RUNG_ONE and first["name"] == "Rung 1: One ship" and first["dates"] == "An invented sea" and first["days"] == 14 and first["placeholder"] is True
          and first["map"] == "data/map/placeholder_ladder.toml" and "start" not in first and first["islands"] == [],
          "L1: the first entry is rung 1, with its id, name, dates, days, placeholder and map, no start and no islands")
    check(len(first["lines"]) == 3 and first["lines"][2].startswith("A fictional scenario") and list(first["sides"]) == ["allied"] and list(first["directives"]) == ["allied"]
          and first["directives"]["allied"] == "table/directives/ladder_1_allied.json" and first["mission"] == RUNG_ONE_MISSION
          and first["pairings"] == [{"allied": "person", "japanese": "engine", "engine": "absent", "file": "data/scenarios/ladder/138_one_ship.toml"}]
          and sorted(first) == sorted(["id", "map", "name", "dates", "days", "placeholder", "lines", "sides", "islands", "directives", "mission", "pairings"]),
          "L1: three lines, the Allied side alone in `sides` and `directives`, the mission, and the one pairing with no agent and the engine absent")
    check(all("mission" not in e and "placeholder" not in e and "start" in e and all(p.get("engine") != "absent" for p in e["pairings"]) for e in entries[3:]),
          "L2: every entry but the first three has no `mission` or `placeholder`, no pairing with the engine absent, and a start")
    directive = json.load(open(os.path.join(root, first["directives"]["allied"])))["directives"]
    d = directive[0]
    check(len(directive) == 1 and d["number"] == 1 and d["when"] == "start" and d["from"] == "Area Commander" and d["to"] == "Commander, Saltmere" and d["subject"] == "Both garrisons fed"
          and [p["heading"] for p in d["parts"]] == ["1. Situation", "2. Mission", "3. Guidance"],
          "L3: the directive is number 1, at the start, from the Area Commander to the Commander, Saltmere, in three parts")
    guidance = " ".join(d["parts"][2]["text"])
    check(len(d["parts"][1]["text"]) == 1 and first["sides"]["allied"] == "Keep both garrisons fed." and d["parts"][1]["text"][0].startswith(first["sides"]["allied"] + " "),
          "L3: the mission is one paragraph and begins with the entry's words for the side, its first sentence")
    check(all(w in guidance for w in ("Thornwick", "Saltmere", "two numbers")) and d["parts"][2]["text"][1] == "Then tell the staff that plans launch when ready, under YOUR ORDERS, and carry on: it will not sail the ship without that leave.",
          "L3: the guidance names Thornwick, Saltmere and the two numbers, and its second paragraph is the designer's")
    # L1a. Decision 0241: rung 1's scenario names its two bases "Saltmere" and "Thornwick", its land units "Thornwick garrison" and
    # "Saltmere garrison" and its ship "Merrowdale", in that order in the file; it is marked `placeholder = true`; and none of the
    # words Saltmere, Thornwick and Merrowdale is in any file of `data/oob`, whatever its case.
    scen = open(os.path.join(root, "data", "scenarios", "ladder", "138_one_ship.toml")).read()
    named = [l.split('"')[1] for l in scen.splitlines() if l.startswith('name = "')]
    oob = os.path.join(root, "data", "oob")
    record = " ".join(open(os.path.join(d, f), errors="replace").read().lower() for d, _, fs in os.walk(oob) for f in fs if f.endswith((".csv", ".toml")))
    check(named[1:] == ["Saltmere", "Thornwick", "Thornwick garrison", "Saltmere garrison", "Merrowdale"] and named[0].startswith("Placeholder scenario 138")
          and "\nplaceholder = true\n" in scen and not any(w in record for w in ("saltmere", "thornwick", "merrowdale")),
          "L1a: rung 1's bases, garrisons and ship carry invented names that are in no file of data/oob, and the scenario is still marked a placeholder")
    # L3a. The islands of the ladder's chart, for the eye only: `table/chart/placeholder_ladder_coast.json` has a note that begins
    # "PLACEHOLDER" and six rings, each closed, and every point of every ring lies within 0.333 degrees (the hex's inner radius,
    # 20 nm at 60 nm to the degree) of the centre of one of the map's four coast hexes, (0,0), (5,0), (0,14) and (3,3), as
    # serve.py places a hand-written map's hexes: so no island reaches into a hex of open sea. Each of the four has a ring about it.
    # The page defines `openOnMission` once and calls it once, after the chart is laid and before the camera is first placed.
    coast = json.load(open(os.path.join(HERE, "chart", "placeholder_ladder_coast.json")))
    centres = [(40 * (q + r / 2) / 60, -34.641016 * r / 60) for q, r in ((0, 0), (5, 0), (0, 14), (3, 3))]
    near = lambda x, y: [n for n, (cx, cy) in enumerate(centres) if (x - cx) ** 2 + (y - cy) ** 2 <= 0.333 ** 2]
    homes = [{tuple(near(ring[n], ring[n + 1])) for n in range(0, len(ring), 2)} for ring in coast["rings"]]
    check(coast["note"].startswith("PLACEHOLDER") and len(coast["rings"]) == 6 and all(len(r) % 2 == 0 and r[:2] == r[-2:] for r in coast["rings"])
          and all(len(h) == 1 and len(next(iter(h))) == 1 for h in homes) and {next(iter(h))[0] for h in homes} == {0, 1, 2, 3},
          "L3a: the ladder's chart has six invented islands, marked a placeholder, each inside the hex of one of the four places, and each place has one")
    page = page_text()
    check(page.count("function openOnMission()") == 1 and page.count("openOnMission()") == 2 and "layChart(); cur.zoom = 0; openOnMission(); placeCamera();" in page,
          "L3a: the page opens a game with a mission looking at the mission's places: openOnMission is defined once and called once, as the chart is first laid")
    text = page_text()
    said = run_in_node(text[text.index("  var SIDES = ['allied', 'japanese'], ENGINE_IS = {"):text.index("  function copyRow(")].replace("var SIDES = ['allied', 'japanese'], ENGINE_IS", "var ENGINE_IS")
                       + "\nfunction main(x) { return { keys: Object.keys(ENGINE_IS), absent: ENGINE_IS.absent('Japanese'), none: ENGINE_IS.none('Japanese'), staff: ENGINE_IS.staff('Allied'), script: ENGINE_IS.script('Allied') }; }", [])
    check(said["keys"] == ["staff", "script", "none", "absent"] and said["absent"] == "There is no enemy in this game: the Japanese side has nothing."
          and said["none"] == "The Japanese side is the engine's, and the scenario gives it no orders: its units do only what they do by themselves."
          and said["staff"] == "The Allied side is the engine's: its staff carries out the orders the scenario gives that side, day by day."
          and said["script"] == "The Allied side is the engine's: its forces follow the orders the scenario gives them, as written.",
          "L4: ENGINE_IS has `absent`, \"There is no enemy in this game: the Japanese side has nothing.\", and keeps staff, script and none as they were")
    said = run_in_node("const config = { start: '' }; const MONTHS = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'];\n" + cut_function(text, "  function dateOf(")
                       + "\nfunction main(x) { return x.map(n => dateOf(n)); }", [0, 1, 13])
    check(said == ["", "", ""], "L5: with no start date, dateOf gives the empty string for days 0, 1 and 13")
    check("(dateOf(x.day - 1) || 'Day ' + x.day) + ': '" in text and "(dateOf(f.available_from - 1) || 'Day ' + f.available_from) + ': '" in text
          and "dateOf(f.available_from - 1) ? dateOf(f.available_from - 1) + ' (day ' + f.available_from + ')' : 'day ' + f.available_from" in text,
          "L5: the three places that had no fallback for a date have one in words: \"Not before\" on a force's card and the two lines of what comes within the week")

    print("-- the game begun, and the switch for leave to launch", flush=True)
    listed = get(bridge.table + "/scenarios")["scenarios"]
    check(listed[0]["id"] == RUNG_ONE and listed[0]["pairings"] == [{"allied": "person", "japanese": "engine", "engine": "absent"}] and "mission" not in listed[0] and "file" not in listed[0],
          "L6: the screen's list has the rung first with one pairing, and names no file and no mission")
    check(begin(bridge, RUNG_ONE, "person", "engine") == {"ok": True}, "L6: rung 1 begins")
    config = get(bridge.table + "/config")
    check(config["seat"] == "allied" and config["start"] == "" and config["islands"] == [] and len(config["directives"]) == 1 and config["mission"] == RUNG_ONE_MISSION,
          "L6: /config has the seat, an empty start, no islands, the one directive and the mission")
    person = Person(bridge.table)
    bases = person.call("list_bases")["ok"]["bases"]
    names = run_in_node(text[text.index("  function cleanName"):text.index("  function nameText")] + "\nfunction main(x) { return x.map(cleanName); }",
                        [next(b["base"]["name"] for b in bases if (b["place"]["q"], b["place"]["r"]) == (pl["q"], pl["r"])) for pl in RUNG_ONE_MISSION["places"]])
    check(len(bases) == 2 and names == [pl["name"] for pl in RUNG_ONE_MISSION["places"]],
          f"L6: list_bases has two bases, and the page's name for each place of the mission is the mission's ({names})")
    check("trial" not in get(bridge.table + "/tools") and person.call("get_briefing", {"text": False})["ok"]["heading"]["last_day"] == 14,
          "L7: the seat's tools do not include trial, and the briefing's last day is 14")
    lines = text[text.index("var given = !!s.leaves.launch"):]
    lines = lines[:lines.index("line.appendChild(l);")]
    check("'Plans launch: ' + (given ? 'when ready' : 'on my word')" in lines and "given ? 'ON MY WORD' : 'WHEN READY'" in lines and "sw.disabled = !canSign()" in lines
          and "act('set_leave', { leave: 'launch', given: !given }" in lines and "function canSign() { return !WATCH && !M.over && !playing; }" in text,
          "L9: YOUR ORDERS has \"Plans launch: \" and a button WHEN READY that sends set_leave for launch, disabled only where canSign() is false (a watched game, a game that is over, time running)")
    state = person.call("command_state")["ok"]["leaves"]
    check(state["launch"] is False and state["prepare"] is True, "L9: before any day is fought leave to prepare is given and leave to launch is withheld")
    queued = person.call("set_leave", {"leave": "launch", "given": True})["ok"]
    check(queued["status"] == "queued" and person.call("command_state")["ok"]["leaves"]["launch"] is True,
          "L9: set_leave for launch is queued on the first evening, and command_state then gives leave to launch")
    check(post(bridge.table + "/new") == {"ok": True}, "the game is put away")
    check(begin(bridge, "eastern-solomons", "person", "engine") == {"ok": True} and "mission" not in get(bridge.table + "/config"),
          "L8: a game of another scenario begun after it has no mission in its /config")
    check(post(bridge.table + "/new") == {"ok": True}, "the game is put away")


def the_supply_orders_two_numbers(bridge):
    """The floor and the interval on the order paper, for the end "keep it supplied".

    In the page's text:
    O1. The paper has a row with the id `o-supply` holding two inputs of type number, `o-floor` (min 1, max 99, no value: stage C) and
        `o-interval` (min 1, max 99, no value), and the words "Never below", "days of supply", "Each run brings", "days more" and "left
        to the staff: 15 days". The page does not hold "Keep it supplied, 30 days"; the end reads "Keep it supplied".
    O2. The row is shown where the end chosen is `keep_supplied` and hidden for every other, by the same path that shows `o-patrol`
        for a patrol; a change of either input asks the reading again, as a change of `o-dist` does.

    The page's own functions, cut from its text and run in node, with a stand-in for the two inputs:
    O3. Nothing touched (empty, empty): what the paper adds to the order is no key `floor_days` and no key `interval_days` (stage C), so
        the arguments are exactly {command "set_intent", intent_kind "keep_supplied", base n}; with (2, empty) they add `floor_days` 2 only.
    O4. (2, 5) gives `floor_days` 2 and `interval_days` 5. An empty floor, or one that is no number, gives none (stage C); 0 gives 1; 150 gives 99.
        An interval of 0 gives 1 and of 150 gives 99; an empty one gives no key. For an end of any other kind neither key is added.
    O5. What a place's card says of an order in force: {kind keep_supplied, floor_days 2, interval_days 5} gives "Kept supplied, 2
        days, each run 5 days more"; {floor_days 30} with no interval gives "Kept supplied, 30 days", as before.

    Through the bridge, in a game of rung 1:
    O6. A preview of `rung_one_order(2, 5)` is valid and not refused, its `command` has `floor_days` 2 and `interval_days` 5, and its
        `shown_limits` has one entry. A preview of the same order with no `interval_days` is valid and its `command` has no interval.
        Nothing is signed, and the game is put away."""
    import re
    print("-- the supply order's two numbers", flush=True)
    text = page_text()
    floor_tag = re.search(r'<input type="number" id="o-floor"[^>]*>', text).group(0)
    interval_tag = re.search(r'<input type="number" id="o-interval"[^>]*>', text).group(0)
    row = text[text.index('<div id="o-supply"'):text.index('<div id="p-face"')]
    check('min="1"' in floor_tag and 'max="99"' in floor_tag and "value=" not in floor_tag and 'min="1"' in interval_tag and 'max="99"' in interval_tag and "value=" not in interval_tag
          and all(w in row for w in ("Never below", "days of supply", "Each run brings", "days more")) and "left to the staff: 15 days" in text
          and "Keep it supplied, 30 days" not in text and "['Keep it supplied', { intent_kind: 'keep_supplied'" in text,
          "O1: the paper has the row o-supply with o-floor (1 to 99, empty) and o-interval (1 to 99, empty), their words and \"left to the staff: 15 days\"; the end reads \"Keep it supplied\"")
    check("$('o-supply').hidden = !on" in text and "function supplyChosen()" in text and "e[1].intent_kind === 'keep_supplied'" in text
          and "showPatrol(); showSupply(); drawMarks(); endChanged();" in text and "e.target.id === 'o-floor' || e.target.id === 'o-interval'" in text and "{ showSupply(); askPreview(); }" in text
          and "$('o-floor').value = ''; $('o-interval').value = '';" in text,
          "O2: the row is shown where the end chosen is keep_supplied and hidden for every other, by the path that shows o-patrol; a change of either input asks the reading again")
    code = ("".join(cut_function(text, h) + "\n" for h in ("  function supplyFloor(", "  function supplyInterval(", "  function addSupplyNumbers(", "  function commas(n)", "  function dayCount(", "  function suppliedWords("))
            + "function main(list) { return list.map(function (x) { made['o-floor'] = { value: x.floor }; made['o-interval'] = { value: x.interval };"
              " return { args: addSupplyNumbers(Object.assign({ command: 'set_intent' }, x.end)), card: x.card ? suppliedWords(x.card) : null }; }); }")
    keep = {"intent_kind": "keep_supplied", "base": 2}
    out = run_in_node(code, [
        {"floor": "", "interval": "", "end": keep}, {"floor": "2", "interval": "5", "end": keep}, {"floor": "2", "interval": "", "end": keep},
        {"floor": "abc", "interval": "abc", "end": keep}, {"floor": "0", "interval": "0", "end": keep}, {"floor": "150", "interval": "150", "end": keep},
        {"floor": "2", "interval": "5", "end": {"intent_kind": "hold", "base": 2}},
        {"floor": "30", "interval": "", "end": keep, "card": {"kind": "keep_supplied", "floor_days": 2, "interval_days": 5}},
        {"floor": "30", "interval": "", "end": keep, "card": {"kind": "keep_supplied", "floor_days": 30}}])
    args = [o["args"] for o in out]
    check(args[0] == {"command": "set_intent", "intent_kind": "keep_supplied", "base": 2} and args[2] == {"command": "set_intent", "intent_kind": "keep_supplied", "base": 2, "floor_days": 2},
          "O3: nothing touched (empty, empty) adds neither floor_days nor interval_days; a floor of 2 alone adds floor_days 2")
    check(args[1]["floor_days"] == 2 and args[1]["interval_days"] == 5 and args[2]["floor_days"] == 2 and "interval_days" not in args[2] and "floor_days" not in args[3] and "interval_days" not in args[3]
          and args[4]["floor_days"] == 1 and args[4]["interval_days"] == 1 and args[5]["floor_days"] == 99 and args[5]["interval_days"] == 99
          and args[6] == {"command": "set_intent", "intent_kind": "hold", "base": 2},
          "O4: (2, 5) gives 2 and 5; empty or no number gives no floor and no interval; 0 gives 1; 150 gives 99; an end of another kind gets neither key")
    check(out[7]["card"] == "Kept supplied, 2 days, each run 5 days more" and out[8]["card"] == "Kept supplied, 30 days",
          "O5: a place's card says \"Kept supplied, 2 days, each run 5 days more\", and with no interval \"Kept supplied, 30 days\"")
    check(begin(bridge, RUNG_ONE, "person", "engine") == {"ok": True}, "begun: rung 1")
    person = Person(bridge.table)
    both = person.call("preview", rung_one_order(2, 5))["ok"]
    check(both["valid"] is True and both["command"]["floor_days"] == 2 and both["command"]["interval_days"] == 5 and len(both["shown_limits"]) == 1,
          "O6: a preview of the supply order at 2 and 5 is valid, carries both numbers and shows one limit")
    bare = rung_one_order(2, None)
    del bare["interval_days"]
    only = person.call("preview", bare)["ok"]
    check(only["valid"] is True and only["command"]["floor_days"] == 2 and "interval_days" not in only["command"],
          "O6: the same with no interval is valid and its command has no interval")
    check(person.call("queued")["ok"]["entries"] == [] and post(bridge.table + "/new") == {"ok": True}, "nothing was signed, and the game is put away")


def the_verdict_in_words():
    """The verdict's words: the page's own `missionLines(mission, days)`, cut from its text with `commas` and run in node. It draws
    nothing and asks nothing. `days` is a list, day 1 first, each the list of that day's events as the tool `events` gives them, or
    null for a day that was not answered. The events below are made up in the tool's shape: {"day", "event_kind": "men_fed", "pulse":
    "night", "text"}, the text being the engine's, "Allied men ashore at (5,0): 0 of 1000 fed from base:2, 1000 unfed". `fed(q, r)` is
    such an event with every one of 1,000 men fed, `unfed(q, r, n)` one with n of 1,000 unfed. The mission is RUNG_ONE_MISSION.

    W1. Fourteen days, each with fed(0,0) and fed(5,0): RUNG_ONE_MET.
    W2. The same with unfed(5,0,1000) on day 14: ["Mission not met.", "1,000 men at Thornwick went unfed on the night of day 14."].
    W3. The same as W1 with unfed(0,0,1000) on days 13 and 14: ["Mission not met.", "1,000 men at Saltmere went unfed on the nights of
        days 13 and 14."].
    W4. unfed(5,0,1000) on days 7, 8, 9, 12, 13 and 14: the second line is "1,000 men at Thornwick went unfed on the nights of days 7, 8,
        9, 12, 13 and 14."
    W5. Both places, and two counts: unfed(5,0,400) on day 12, unfed(5,0,1000) on days 13 and 14, unfed(0,0,1) on day 14 gives, in
        this order: "Mission not met.", "1 man at Saltmere went unfed on the night of day 14.", "400 men at Thornwick went unfed on the
        night of day 12.", "1,000 men at Thornwick went unfed on the nights of days 13 and 14." (the measure's order of places, then each
        count in the order of its first night).
    W6. What does not count: an event of another kind whose text says "1000 unfed"; a `men_fed` at a hex the mission does not name
        ((3,3), 600 unfed); a `men_fed` of a named hex whose pulse is not "night". Each added to W1's days leaves RUNG_ONE_MET. The
        form with no base, "Allied men ashore at (5,0): no base of the side, none of 1000 fed, 1000 unfed", on day 6 counts: "1,000 men
        at Thornwick went unfed on the night of day 6." Two events of (5,0) on one night, 300 and 200 unfed, are said as 500 men.
    W7. Not judged, and never "met": day 9 null gives ["The mission could not be judged.", "Day 9 could not be read."]; thirteen days
        given where the mission's last day is 14 gives "Day 14 could not be read."; a `men_fed` of day 9 whose text is "Allied men
        ashore somewhere" gives ["The mission could not be judged.", "A report of the men fed on day 9 could not be read."]. A night
        unfed on an earlier day does not turn either into "Mission not met.": what could not be read whole is not judged.
    W8. A mission of one place, (5,0) "Thornwick", all fed: the second line ends "at Thornwick."; of three places named A, B and C: "at A,
        B and C."

    In the page's text:
    W9. `missionLines(` is called in one place, inside `readEnd`, and only where `config.mission` is set; what it is given is read
        through `dayEvents` for the days 1 to the mission's `last_day` and through no other call of the seat. The paper holds "MISSION
        MET", "MISSION NOT MET" and "Reading the nights.", and still holds "This game set no objectives, so the umpire gives no result."
        for a game with no mission."""
    import re
    print("-- the verdict's words", flush=True)
    text = page_text()

    def event(day, q, r, unfed):
        base = "base:1" if (q, r) == (0, 0) else "base:2"
        return {"day": day, "event_kind": "men_fed", "pulse": "night",
                "text": f"Allied men ashore at ({q},{r}): {1000 - unfed} of 1000 fed from {base}, {unfed} unfed"}

    def fourteen(unfed=(), extra=(), places=((0, 0), (5, 0)), length=14, null=(), replaced=()):
        """The days: each with every place fed, an unfed (day, q, r, n) put in the place of the fed event of its place, `extra` events
        added to their day, `replaced` events (day, q, r, event) put in place of a place's, a day in `null` not answered."""
        bad = {(d, q, r): n for d, q, r, n in unfed}
        swap = {(d, q, r): e for d, q, r, e in replaced}
        days = []
        for d in range(1, length + 1):
            if d in null:
                days.append(None)
                continue
            events = []
            for q, r in places:
                events.append(swap[(d, q, r)] if (d, q, r) in swap else event(d, q, r, bad.get((d, q, r), 0)))
            events += [e for day, e in extra if day == d]
            days.append(events)
        return days

    base_t = {"q": 5, "r": 0, "name": "Thornwick"}
    cases = []
    def case(days, mission=RUNG_ONE_MISSION):
        cases.append({"mission": mission, "days": days})
    case(fourteen())                                                                    # W1
    case(fourteen(unfed=[(14, 5, 0, 1000)]))                                            # W2
    case(fourteen(unfed=[(13, 0, 0, 1000), (14, 0, 0, 1000)]))                          # W3
    case(fourteen(unfed=[(d, 5, 0, 1000) for d in (7, 8, 9, 12, 13, 14)]))              # W4
    case(fourteen(unfed=[(12, 5, 0, 400), (13, 5, 0, 1000), (14, 5, 0, 1000), (14, 0, 0, 1)]))   # W5
    other = {"day": 4, "event_kind": "cargo_unloaded", "pulse": "night", "text": "1000 unfed"}
    case(fourteen(extra=[(4, other)]))                                                  # W6 other kind
    case(fourteen(extra=[(5, event(5, 3, 3, 600))]))                                    # W6 a hex the mission does not name
    late = dict(event(6, 5, 0, 1000), pulse="morning")
    case(fourteen(extra=[(6, late)]))                                                   # W6 not the night pulse
    nobase = {"day": 6, "event_kind": "men_fed", "pulse": "night", "text": "Allied men ashore at (5,0): no base of the side, none of 1000 fed, 1000 unfed"}
    case(fourteen(replaced=[(6, 5, 0, nobase)]))                                        # W6 no base
    case(fourteen(replaced=[(9, 5, 0, event(9, 5, 0, 300))], extra=[(9, event(9, 5, 0, 200))]))   # W6 two events of one night
    earlier = [(3, 5, 0, 1000)]
    case(fourteen(null=[9], unfed=earlier))                                             # W7 a day not answered
    case(fourteen(length=13, unfed=earlier))                                            # W7 thirteen days
    somewhere = {"day": 9, "event_kind": "men_fed", "pulse": "night", "text": "Allied men ashore somewhere"}
    case(fourteen(unfed=earlier, extra=[(9, somewhere)]))                               # W7 a report that does not fit
    case(fourteen(places=((5, 0),)), {"measure": "every_night_fed", "last_day": 14, "places": [base_t]})                                       # W8 one place
    three = {"measure": "every_night_fed", "last_day": 14, "places": [{"q": 0, "r": 0, "name": "A"}, {"q": 5, "r": 0, "name": "B"}, {"q": 3, "r": 3, "name": "C"}]}
    case(fourteen(places=((0, 0), (5, 0), (3, 3))), three)                              # W8 three places
    code = text[text.index("  function missionLines("):text.index("  var endSeq = 0;")] + cut_function(text, "  function commas(n)") + "\nfunction main(list) { return list.map(x => missionLines(x.mission, x.days)); }"
    got = run_in_node(code, cases)
    check(got[0] == RUNG_ONE_MET, "W1: fourteen days, each with both places fed: " + " ".join(got[0]))
    check(got[1] == ["Mission not met.", "1,000 men at Thornwick went unfed on the night of day 14."], "W2: " + " ".join(got[1]))
    check(got[2] == ["Mission not met.", "1,000 men at Saltmere went unfed on the nights of days 13 and 14."], "W3: " + " ".join(got[2]))
    check(got[3][1] == "1,000 men at Thornwick went unfed on the nights of days 7, 8, 9, 12, 13 and 14.", "W4: " + got[3][1])
    check(got[4] == ["Mission not met.", "1 man at Saltmere went unfed on the night of day 14.", "400 men at Thornwick went unfed on the night of day 12.",
                     "1,000 men at Thornwick went unfed on the nights of days 13 and 14."], "W5: both places and two counts, in the measure's order")
    check(got[5] == RUNG_ONE_MET and got[6] == RUNG_ONE_MET and got[7] == RUNG_ONE_MET, "W6: an event of another kind, a hex the mission does not name and a pulse that is not the night do not count")
    check(got[8] == ["Mission not met.", "1,000 men at Thornwick went unfed on the night of day 6."], "W6: the form with no base counts: " + got[8][1])
    check(got[9] == ["Mission not met.", "500 men at Thornwick went unfed on the night of day 9."], "W6: two events of one hex in one night are added: " + got[9][1])
    check(got[10] == ["The mission could not be judged.", "Day 9 could not be read."] and got[11] == ["The mission could not be judged.", "Day 14 could not be read."]
          and got[12] == ["The mission could not be judged.", "A report of the men fed on day 9 could not be read."],
          "W7: a day not answered, thirteen days of fourteen and a report that does not fit are not judged, and a night unfed before them does not make it \"not met\"")
    check(got[13] == ["Mission met.", "Every man was fed every night to the end of day 14, at Thornwick."] and got[14] == ["Mission met.", "Every man was fed every night to the end of day 14, at A, B and C."],
          "W8: the places are joined as English joins a list: \"at Thornwick.\" and \"at A, B and C.\"")
    end = cut_function(text, "  function readEnd(")
    check(end.rstrip().endswith("}") and "api('get_briefing'" in end, "W9: readEnd is cut whole")
    mission_branch = end[:end.index("    var show = function () {")]
    check(text.count("missionLines(") == 2 and end.count("missionLines(") == 1 and mission_branch.count("missionLines(") == 1 and mission_branch.split("\n", 1)[1].lstrip().startswith("if (config.mission) {"),
          "W9: missionLines( is defined once and called once, in readEnd, only where config.mission is set")
    check(mission_branch.count("dayEvents(") == 1 and "for (d = 1; d <= mission.last_day; d++) asks.push(dayEvents(d)" in mission_branch and "M.result" not in mission_branch
          and mission_branch.count("api(") == 1 and "mission.measure === 'held_and_fed' ? api('list_bases')" in mission_branch,
          "W9: what it is given is read through dayEvents for the days 1 to the last day, and for the measure held_and_fed through one call of the seat's list_bases and no other (for every_night_fed, through no other call)")
    check("'MISSION MET'" in end and "'MISSION NOT MET'" in end and "'Reading the nights.'" in end and "This game set no objectives, so the umpire gives no result." in end[end.index("    var show = function () {"):],
          "W9: the paper holds MISSION MET, MISSION NOT MET and Reading the nights., and still says there is no result for a game with no mission")


def rung_one_played_three_ways(bridge):
    """Rung 1 played through the bridge to its end three times, and the verdict of each: the page's own `missionLines` in node on what
    the seat's `events` answered. Each game is cases A, B and C of the hand calculation in `tests/scenario_138_one_ship.rs` (its
    statements 3, 5 and 6), which gives both leaves on day 1; leave to prepare is given when a game on the table begins, and leave to launch is given here as
    the player gives it: before day 1 is fought (the designer's answer of Nov 27, 2026).

    Each game: begun from the list (rung 1, a person Allied against the engine); a preview of `rung_one_order(floor, interval)`,
    approved; `set_leave` {leave "launch", given true}; then `run` {days 14} again and again until an answer says the game is over
    (a stop is answered by `run` again, and nothing else is ordered); then `events` {day d} for d from 1 to 14, in order.

    V1. A floor of 2 days and an interval of 5: the lines are RUNG_ONE_MET.
    V2. 2 and 6: ["Mission not met.", "1,000 men at Saltmere went unfed on the nights of days 13 and 14."].
    V3. 2 and 4: ["Mission not met.", "1,000 men at Thornwick went unfed on the night of day 14."].
    V4. In each game: the last `run` answers `game_over` true and `result` null; every one of the fourteen `events` answers has `begun`
        true; the check's own reading of those answers (an event of kind `men_fed` whose text does not end ", 0 unfed", by day and hex)
        agrees with the lines; and the lines are the same when the fourteen answers are asked a second time, after the end. In V1 the
        first stop is the staff's "cannot meet" of day 13 (the fuel), which shows the mission is not touched by it.
    Each game is put away after it."""
    import re
    print("-- rung 1 played to its end three ways", flush=True)
    text = page_text()
    code = text[text.index("  function missionLines("):text.index("  var endSeq = 0;")] + cut_function(text, "  function commas(n)") + "\nfunction main(list) { return list.map(x => missionLines(x.mission, x.days)); }"
    games = [("V1", 2, 5, RUNG_ONE_MET, {}),
             ("V2", 2, 6, ["Mission not met.", "1,000 men at Saltmere went unfed on the nights of days 13 and 14."], {(0, 0): [13, 14]}),
             ("V3", 2, 4, ["Mission not met.", "1,000 men at Thornwick went unfed on the night of day 14."], {(5, 0): [14]})]
    for name, floor, interval, expected, unfed in games:
        check(begin(bridge, RUNG_ONE, "person", "engine") == {"ok": True}, f"{name}: rung 1 begins")
        person = Person(bridge.table)
        shown = person.call("preview", rung_one_order(floor, interval))["ok"]
        check(shown["valid"] is True and person.call("approve", {"preview": shown["preview"]})["ok"]["status"] == "queued", f"{name}: the order at {floor} and {interval} is previewed and approved")
        check(person.call("set_leave", {"leave": "launch", "given": True})["ok"]["status"] == "queued", f"{name}: leave to launch is given before day 1 is fought")
        runs = []
        while not runs or not runs[-1].get("game_over"):
            check(len(runs) < 8, f"{name}: the game ends in a few runs")
            runs.append(person.call("run", {"days": 14})["ok"])

        def asked():
            return [person.call("events", {"day": d})["ok"] for d in range(1, 15)]
        answers = asked()
        lines = run_in_node(code, [{"mission": RUNG_ONE_MISSION, "days": [a["events"] for a in answers]}])[0]
        check(lines == expected, f"{name}: the verdict is " + " ".join(lines))
        check(runs[-1]["game_over"] is True and runs[-1]["result"] is None and all(a["begun"] is True for a in answers) and len(answers) == 14,
              f"{name}: the last run answers game_over with no result, and every one of the fourteen days is answered as begun")
        reading = {}
        for a in answers:
            for e in a["events"]:
                if e["event_kind"] == "men_fed" and not e["text"].endswith(", 0 unfed"):
                    q, r = map(int, re.search(r"\((-?\d+),(-?\d+)\)", e["text"]).groups())
                    reading.setdefault((q, r), []).append(a["day"])
        check(reading == unfed and (lines[0] == "Mission met.") == (not reading), f"{name}: the check's own reading of the events agrees with the lines ({reading or 'every night fed'})")
        again = run_in_node(code, [{"mission": RUNG_ONE_MISSION, "days": [a["events"] for a in asked()]}])[0]
        check(again == lines, f"{name}: asked a second time, after the end, the lines are the same")
        if name == "V1":
            check(runs[0]["day"] == 13 and any(f.get("standing") == "cannot_meet" for f in runs[0]["fired"]),
                  "V1: the first stop is the staff's \"cannot meet\" of day 13 (the fuel), and the mission is not touched by it")
        check(post(bridge.table + "/new") == {"ok": True}, f"{name}: the game is put away")


# ---- Rung 3 on the table (decision 0237). The statements are the architect's, written before the code with
# docs/decisions/as-built/0237-the-first-three-rungs.md, "What rung 3 on the table needs beyond rung 1's (class 2)", which has the
# entry, the two directives and the verdict's words in full. None of the five is called from main() until it is built. An expected
# value below that the build cannot meet goes back to the architect: it is not changed to pass.

RUNG_THREE = "ladder-3-men-then-food"
RUNG_THREE_MISSION = {"measure": "held_and_fed", "last_day": 21,
                      "places": [{"q": 3, "r": 3, "name": "Emberholt"}],
                      "held": {"base": 2, "name": "Emberholt", "by_day": 14},
                      "look": [{"q": 0, "r": 0}, {"q": 3, "r": 3}]}
RUNG_THREE_MISSION_WORDS = ("Seize Emberholt, reported empty, by the end of day 14, and hold it with its men fed: it is to be ours by then, and no man "
                            "ashore there is to go a night unfed, to the end of day 21. Men land with three nights of rations.")
RUNG_THREE_RUN_WORDS = ("The orders you give this evening are for the day now beginning. A run ordered now is loaded during that day, sails at the "
                        "start of the next and lands in its morning, when that night's meal is already eaten: a day begins in the evening, with the "
                        "night's meal. Count the rations, and do not leave it late.")
RUNG_THREE_MET = ["Mission met.", "Emberholt was taken on day 12 and held to the end of day 21.", "No man ashore there went a night unfed."]


def rung_three_take(risk):
    """The order to capture Emberholt as the paper sends it: base 2 (E), with task force 1, land unit 1 and base 1 (S) as its forces,
    and its risk where that is not balanced. The engine reads the base as its hex, (3,3): the commands are the hand calculation's."""
    limits = [{"limit": "forces", "task_forces": [1], "ships": [], "land_units": [1], "source": 1}]
    if risk != "balanced":
        limits.append({"limit": "risk", "risk": risk})
    return {"command": "set_intent", "intent_kind": "take_place", "base": 2, "limits": limits}


def rung_three_supply():
    """The supply order as the paper sends it once Emberholt is the seat's: base 2 at a floor of 2 days and an interval of 5, with
    ship 4 (Merrowdale) and base 1 (S) as its forces."""
    return {"command": "set_intent", "intent_kind": "keep_supplied", "base": 2, "floor_days": 2, "interval_days": 5,
            "limits": [{"limit": "forces", "ships": [4], "task_forces": [], "source": 1}]}


def rung_three_on_the_list(bridge):
    """Rung 3 on the list, its two directives, where the game opens, and the game begun.

    In the files:
    K1. The third entry of `table/scenarios.json` has the id "ladder-3-men-then-food", the name "Rung 3: Men, then food", `dates` "An
        invented sea", `days` 21, `placeholder` true, the map "data/map/placeholder_ladder.toml", no key `start`, `islands` empty, three
        `lines` of which the last begins "A fictional scenario", `sides` with the key `allied` alone, whose words are "Seize Emberholt and
        keep its men fed.", `directives` with the key `allied` alone, "table/directives/ladder_3_allied.json", `mission` equal to
        RUNG_THREE_MISSION, and one pairing: {allied "person", japanese "engine", engine "absent", file
        "data/scenarios/ladder/140_men_then_food.toml"}. It has the twelve keys rung 1's entry has and no other. The whole entry is the
        one written in the as-built section.
    K2. The first entry is rung 1's and the fourth the Eastern Solomons'. Rung 1's `mission` is RUNG_ONE_MISSION, with no key `held` or
        `look`. Every entry but the first three has no `mission` or `placeholder`, no pairing with the engine absent, and a start (L2,
        restated for three rungs).
    K3. `table/directives/ladder_3_allied.json` has two directives. Number 1: `when` "start", from "Area Commander", to "Commander,
        Saltmere", subject "Emberholt", three parts headed "1. Situation", "2. Mission" and "3. Guidance"; its mission is one paragraph,
        RUNG_THREE_MISSION_WORDS, letter for letter; its guidance has five paragraphs, of which the third is "Then tell the staff that
        plans launch when ready, under YOUR ORDERS, and carry on: it sails nothing without that leave, neither the men nor the food.";
        the guidance names "Landing force", "Saltmere" and "risk", and names no day but "day 21" (it does not give the days away).
        Number 2: `when` {"base_is_yours": 2}, from and to as number 1, subject "Emberholt is ours", the same three headings; its
        guidance names "Merrowdale", "Saltmere" and "two numbers", has three paragraphs, and its second is RUNG_THREE_RUN_WORDS, letter
        for letter: the timing of a run said in the page's days, as the architect mended it on Nov 29, 2026 (as-built, "Rung 3's second
        directive, its timing in the page's days"). It names no day by its number, and neither directive holds the word "tomorrow".
        Both are the ones written in the as-built section, the second with that one paragraph as mended.
    K4. Decision 0241: scenario 140 names, in the order of its file, its bases "Saltmere" and "Emberholt", its task force "Landing
        force", its ships "Farrowby", "Gadwell", "Hestercombe" and "Merrowdale" and its land unit "Saltmere battalion"; it is marked
        `placeholder = true`; and none of the words Emberholt, Farrowby, Gadwell and Hestercombe is in any file of `data/oob`, whatever
        its case.

    In the page's text:
    K5. `openOnMission`, cut from the page and run in node with `placeOf` standing as {x: q, z: r} and `clampGoal` doing nothing: a
        mission with `places` [(3,3)] and `look` [(0,0), (3,3)] gives a goal of x 1.5, z 1.5 and zoom 0.3; RUNG_ONE_MISSION, which has
        no `look`, gives x 2.5, z 0 and zoom 0.3, as before. So rung 3 opens looking at Saltmere and Emberholt together, and rung 1 as it
        did.

    Through the bridge:
    K6. The screen's list has the rung third, with one pairing, and names no file and no `mission`. The game begins: `/config` has
        `seat` "allied", `start` the empty string, `islands` empty, the two directives and `mission` equal to RUNG_THREE_MISSION. The
        seat's `list_bases` has one base, base 1 at (0,0), and one enemy base, base 2 at (3,3); the page's `cleanName` (in node) of that
        enemy base's name is "Emberholt", which is the mission's `held.name` and the name of its one place; `held.base` is 2.
    K7. The seat's tools include neither `trial` nor `advance` (a day is fought whole). `get_briefing` gives `heading.last_day` 21.
        `command_state` gives `leaves.prepare` true and `leaves.launch` false before any day is fought.
    K8. A game of rung 1 begun after it has `mission` equal to RUNG_ONE_MISSION in its `/config`.
    Each game is put away after it."""

    import re
    print("-- rung 3 on the list", flush=True)
    root = os.path.dirname(HERE)
    entries = json.load(open(os.path.join(HERE, "scenarios.json")))["scenarios"]
    third = entries[2]
    check(third["id"] == RUNG_THREE and third["name"] == "Rung 3: Men, then food" and third["dates"] == "An invented sea" and third["days"] == 21 and third["placeholder"] is True
          and third["map"] == "data/map/placeholder_ladder.toml" and "start" not in third and third["islands"] == [],
          "K1: the third entry is rung 3, with its id, name, dates, days, placeholder and map, no start and no islands")
    check(len(third["lines"]) == 3 and third["lines"][2].startswith("A fictional scenario") and third["sides"] == {"allied": "Seize Emberholt and keep its men fed."}
          and third["directives"] == {"allied": "table/directives/ladder_3_allied.json"} and third["mission"] == RUNG_THREE_MISSION
          and third["pairings"] == [{"allied": "person", "japanese": "engine", "engine": "absent", "file": "data/scenarios/ladder/140_men_then_food.toml"}]
          and sorted(third) == sorted(entries[0]),
          "K1: three lines, the Allied side alone in `sides` and `directives`, the mission, the one pairing with no agent and the engine absent, and the twelve keys rung 1's entry has")
    check(entries[0]["id"] == RUNG_ONE and entries[0]["mission"] == RUNG_ONE_MISSION and "held" not in entries[0]["mission"] and "look" not in entries[0]["mission"]
          and entries[3]["id"] == "eastern-solomons"
          and all("mission" not in e and "placeholder" not in e and "start" in e and all(p.get("engine") != "absent" for p in e["pairings"]) for e in entries[3:]),
          "K2: the first entry is rung 1's with its mission as it was, the fourth the Eastern Solomons', and no entry after the first three has a mission, a placeholder or an absent engine")
    both = json.load(open(os.path.join(root, third["directives"]["allied"])))["directives"]
    one, two = both
    check(len(both) == 2 and one["number"] == 1 and one["when"] == "start" and one["from"] == "Area Commander" and one["to"] == "Commander, Saltmere" and one["subject"] == "Emberholt"
          and [x["heading"] for x in one["parts"]] == ["1. Situation", "2. Mission", "3. Guidance"],
          "K3: directive 1 is at the start, from the Area Commander to the Commander, Saltmere, in three parts")
    guidance = one["parts"][2]["text"]
    day_words = set(re.findall(r"\bday \d+\b", " ".join(guidance), re.I))
    check(one["parts"][1]["text"] == [RUNG_THREE_MISSION_WORDS] and len(guidance) == 5
          and guidance[2] == "Then tell the staff that plans launch when ready, under YOUR ORDERS, and carry on: it sails nothing without that leave, neither the men nor the food."
          and all(w in " ".join(guidance) for w in ("Landing force", "Saltmere", "risk")) and day_words == {"day 21"},
          "K3: the mission is one paragraph, the designer's words; the guidance has five paragraphs, the third as written, names the Landing force, Saltmere and the risk, and gives no day away but day 21")
    guidance2 = " ".join(two["parts"][2]["text"])
    check(two["number"] == 2 and two["when"] == {"base_is_yours": 2} and two["from"] == "Area Commander" and two["to"] == "Commander, Saltmere" and two["subject"] == "Emberholt is ours"
          and [x["heading"] for x in two["parts"]] == ["1. Situation", "2. Mission", "3. Guidance"] and all(w in guidance2 for w in ("Merrowdale", "Saltmere", "two numbers")),
          "K3: directive 2 is received when base 2 is the seat's, with the same three headings, and its guidance names Merrowdale, Saltmere and the two numbers")
    both_words = " ".join(" ".join(x["text"]) for dd in both for x in dd["parts"])
    check(len(two["parts"][2]["text"]) == 3 and two["parts"][2]["text"][1] == RUNG_THREE_RUN_WORDS and not re.search(r"\bday \d+\b", guidance2, re.I)
          and "tomorrow" not in both_words.lower(),
          "K3: directive 2's guidance has three paragraphs, the second the timing of a run in the page's days, letter for letter; it names no day by its number, and neither directive says \"tomorrow\"")
    scen = open(os.path.join(root, "data", "scenarios", "ladder", "140_men_then_food.toml")).read()
    named = [l.split('"')[1] for l in scen.splitlines() if l.startswith('name = "')]
    oob = os.path.join(root, "data", "oob")
    record = " ".join(open(os.path.join(d, f), errors="replace").read().lower() for d, _, fs in os.walk(oob) for f in fs if f.endswith((".csv", ".toml")))
    check(named[1:] == ["Saltmere", "Emberholt", "Landing force", "Farrowby", "Gadwell", "Hestercombe", "Merrowdale", "Saltmere battalion"] and "\nplaceholder = true\n" in scen
          and not any(w in record for w in ("emberholt", "farrowby", "gadwell", "hestercombe")),
          "K4: scenario 140 names its bases, task force, ships and land unit as decision 0241 has them, is marked a placeholder, and its invented names are in no file of data/oob")
    text = page_text()
    code = cut_function(text, "  function openOnMission() {") + """
const config = { mission: null }, goal = { x: 0, z: 0, zoom: 0 }, cur = { x: 0, z: 0, zoom: 0 };
function placeOf(h) { return { x: h.q, z: h.r }; } function clampGoal() {}
function main(x) { return x.map(m => { config.mission = m; goal.x = goal.z = goal.zoom = 0; openOnMission(); return [goal.x, goal.z, goal.zoom]; }); }"""
    said = run_in_node(code, [RUNG_THREE_MISSION, RUNG_ONE_MISSION])
    check(said == [[1.5, 1.5, 0.3], [2.5, 0, 0.3]], f"K5: rung 3 opens looking at Saltmere and Emberholt together (x 1.5, z 1.5, zoom 0.3) and rung 1 as it did ({said})")
    listed = get(bridge.table + "/scenarios")["scenarios"]
    check(listed[2]["id"] == RUNG_THREE and listed[2]["pairings"] == [{"allied": "person", "japanese": "engine", "engine": "absent"}] and "mission" not in listed[2] and "file" not in listed[2],
          "K6: the screen's list has rung 3 third, with one pairing, and names no file and no mission")
    check(begin(bridge, RUNG_THREE, "person", "engine") == {"ok": True}, "K6: rung 3 begins")
    config = get(bridge.table + "/config")
    check(config["seat"] == "allied" and config["start"] == "" and config["islands"] == [] and len(config["directives"]) == 2 and config["mission"] == RUNG_THREE_MISSION,
          "K6: /config has the seat, an empty start, no islands, the two directives and the mission")
    person = Person(bridge.table)
    listing = person.call("list_bases")["ok"]
    enemy = listing["enemy_bases"]
    name = run_in_node(text[text.index("  function cleanName"):text.index("  function nameText")] + "\nfunction main(x) { return cleanName(x); }", enemy[0]["base"]["name"])
    check([b["base"]["handle"] for b in listing["bases"]] == ["base:1"] and (listing["bases"][0]["place"]["q"], listing["bases"][0]["place"]["r"]) == (0, 0)
          and [e["base"]["handle"] for e in enemy] == ["base:2"] and (enemy[0]["place"]["q"], enemy[0]["place"]["r"]) == (3, 3)
          and name == "Emberholt" == RUNG_THREE_MISSION["held"]["name"] == RUNG_THREE_MISSION["places"][0]["name"] and RUNG_THREE_MISSION["held"]["base"] == 2,
          f"K6: list_bases has base 1 at (0,0) and the enemy's base 2 at (3,3), which the page names {name}, the mission's name for its one place")
    tools = get(bridge.table + "/tools")
    state = person.call("command_state")["ok"]["leaves"]
    check("trial" not in tools and "advance" not in tools and person.call("get_briefing", {"text": False})["ok"]["heading"]["last_day"] == 21
          and state["prepare"] is True and state["launch"] is False,
          "K7: the seat has neither trial nor advance, the briefing's last day is 21, and leave to prepare is given and leave to launch withheld")
    check(post(bridge.table + "/new") == {"ok": True}, "the game is put away")
    check(begin(bridge, RUNG_ONE, "person", "engine") == {"ok": True} and get(bridge.table + "/config")["mission"] == RUNG_ONE_MISSION,
          "K8: a game of rung 1 begun after it has its own mission in /config")
    check(post(bridge.table + "/new") == {"ok": True}, "the game is put away")


def the_orders_of_rung_three(bridge):
    """What the page can give on rung 3, and the mend to SIGNED. Tried by the architect on the page on Nov 28, 2026, before this was
    written: every order below was given from the page but the hold of a place that is not yet the seat's, which the page does not offer
    (as-built, "What was tried on the page").

    In the page's text (none of this is changed by the build: it is what the rung rests on):
    P1. `ends` offers for an enemy base 'Capture ' + its name + ' only' with {intent_kind 'take_place', base n} and 'Neutralise ' + its
        name, and no hold and no supply; for a base of the seat's it offers 'Hold ' + its name, 'Keep it supplied' and 'Cover it from
        the air'. `LIMITS_OFFERED.take_place` holds ships, land_units, source and risk, and `LIMITS_OFFERED.hold` holds ships and
        source.

    The page's own limits model, cut from its text and run in node:
    P2. For the kind `take_place`, a draft whose ships are "only" task force 1, whose land units are "only" unit 1, whose source is
        base 1 and whose risk is press sends, by `sentLimits`, exactly the two limits of `rung_three_take("press")`, in that order; at a
        balanced risk it sends the forces limit alone. For the kind `hold`, a draft with ships "only" ship 4 and source base 1 sends
        {limit "forces", task_forces [], ships [4], source 1}.

    Through the bridge, in a game of rung 3 before any day is fought:
    P3. A preview of `rung_three_take("press")` is valid and not refused; its `command` has `intent_kind` "take_place", `hex` [3, 3]
        and `intent` 1 and no key `base`; its `shown_limits` has two entries. A preview of `rung_three_take("balanced")` is valid and
        its `shown_limits` has one.
    P4. A preview of `rung_three_supply()` is refused, with the reason "base:2 is not one of the side's bases" and `of_batch.position`
        1: the supply order cannot be given while the place is the enemy's (case D of the hand calculation), and P1 is why the page
        never asks.
    P5. Nothing is signed (`queued` has no entry), and the game is put away.

    The mend to SIGNED (found on rung 1 as `main` stands: a supply order signed from the page leaves SIGNED saying "NOT READ Could not
    read what is signed.", because `queued` gives a supply order's command with no `intent_kind`, the default, and `signedLine` reads the
    kind from that key alone):
    P6. The page's `signedLine`, with what it reads, cut from its text and run in node with the stand-ins of NODE_PRELUDE and
        `M.bases` holding base:2 named "Emberholt", on the entry {what "command", tool "set_intent", command {kind "set_intent", base 2,
        floor_days 2, interval_days 5, intent 3}, goes_with []}: it does not throw, and its text begins "Order: Keep Emberholt supplied".
        The same entry with `intent_kind` "hold" gives a text that begins "Order: Hold Emberholt", as before.
    P7. Through the bridge, in the game of Y1 on the evening after day 12 with `rung_three_supply()` approved: the first entry of
        `queued` has a `command` with `base` 2, `floor_days` 2 and `interval_days` 5 and no key `intent_kind` (the fact P6 rests on)."""

    import re
    print("-- the orders of rung 3", flush=True)
    text = page_text()
    ends = cut_function(text, "  function ends(target) {")
    enemy_line = [l for l in ends.split("\n") if "target.kind === 'enemy'" in l][0]
    own_line = [l for l in ends.split("\n") if "target.kind === 'own'" in l][0]
    check("'Capture ' + target.name + ' only', { intent_kind: 'take_place', base: n }" in enemy_line and "'Neutralise ' + target.name" in enemy_line
          and "hold" not in enemy_line.replace("holds", "") and "keep_supplied" not in enemy_line
          and all(w in own_line for w in ("'Hold ' + target.name", "'Keep it supplied'", "'Cover it from the air'")),
          "P1: an enemy base's card offers capture and neutralise, with no hold and no supply; the seat's own offers hold, keep it supplied and cover")
    offered = text[text.index("  var LIMITS_OFFERED"):text.index("  var TARGET_KINDS")]
    check("take_place: ['ships', 'air_groups', 'land_units', 'source', 'area', 'targets', 'landing', 'risk']" in offered and "hold: ['ships', 'air_groups', 'land_units', 'source', 'targets', 'risk']" in offered,
          "P1: LIMITS_OFFERED for the capture holds ships, land units, source and risk, and for the hold ships and source")
    model = text[text.index("  var LIMITS_OFFERED"):text.index("  // ---- end of the written plan model ----")]
    helpers = "".join(cut_function(text, f"  function {h}(") + "\n" for h in ("cleanName", "num", "hexDist", "nm", "unitNo", "nameText", "sentLimits"))
    code = helpers + model + """
var hexes = [], lim = null;
function main(x) {
  return x.map(function (d) { lim = newLim(); lim.ships = d.ships; lim.land_units = d.land_units; lim.source = d.source; lim.risk = d.risk; return sentLimits(d.kind).map(function (p) { return p.body; }); });
}"""
    drafts = [{"kind": "take_place", "ships": {"mode": "only", "task_forces": [1], "ships": []}, "land_units": {"mode": "only", "list": [1]}, "source": 1, "risk": "press"},
              {"kind": "take_place", "ships": {"mode": "only", "task_forces": [1], "ships": []}, "land_units": {"mode": "only", "list": [1]}, "source": 1, "risk": "balanced"},
              {"kind": "hold", "ships": {"mode": "only", "task_forces": [], "ships": [4]}, "land_units": {"mode": "staff", "list": []}, "source": 1, "risk": "balanced"}]
    sent = run_in_node(code, drafts)
    check(sent[0] == rung_three_take("press")["limits"] and sent[1] == rung_three_take("balanced")["limits"] and sent[2] == [{"limit": "forces", "task_forces": [], "ships": [4], "source": 1}],
          "P2: the paper's draft sends the two limits of the capture at press, the forces limit alone at balanced, and the hold's forces limit")
    check(begin(bridge, RUNG_THREE, "person", "engine") == {"ok": True}, "begun: rung 3")
    person = Person(bridge.table)
    press = person.call("preview", rung_three_take("press"))["ok"]
    balanced = person.call("preview", rung_three_take("balanced"))["ok"]
    check(press["valid"] is True and press.get("status") != "refused" and press["command"]["intent_kind"] == "take_place" and press["command"]["hex"] == [3, 3] and press["command"]["intent"] == 1
          and "base" not in press["command"] and len(press["shown_limits"]) == 2 and balanced["valid"] is True and len(balanced["shown_limits"]) == 1,
          "P3: a preview of the capture is valid, takes the base as its hex (3,3) and shows two limits at press and one at balanced")
    refused = person.call("preview", rung_three_supply())["ok"]
    check(refused["status"] == "refused" and refused["reason"] == "base:2 is not one of the side's bases" and refused["of_batch"]["position"] == 1,
          "P4: the supply order is refused while the place is the enemy's, as the first of its batch")
    check(person.call("queued")["ok"]["entries"] == [] and post(bridge.table + "/new") == {"ok": True}, "P5: nothing was signed, and the game is put away")
    code = "".join(cut_function(text, f"  function {h}(") + "\n" for h in ("cleanName", "num", "hexDist", "nm", "unitNo", "nameText", "sayIntent", "signedWith", "signedOwnLimits", "signedPlanWords", "signedLine")) + re.search(r"^  var WORD = \{.*?\};$", text, re.M).group(0) + "\n" + model + r"""
const config = { islands: [] }; let hexRaw = false;
function baseByNumber(n) { return M.bases.filter(b => num(b.base.handle) === n)[0] || null; }
function rich(tag, cls, w) { return el(tag, cls, w); } function placeLink() { return el('span', '', '?'); } function refTo() { return el('span', '', '?'); } function plainWords(t) { return t; }
function landingCap(h) { return 'Landing'; } function orderWordsOf() { return ''; } function orderFound() { return null; } function limitsLine() { return ''; } function limFromBodies() { return {}; }
function main(x) {
  M.bases = [{ base: { handle: 'base:2', name: 'Emberholt' } }]; M.names['base:2'] = 'Emberholt'; M.queue = { entries: [] }; M.state = { intents: [] };
  return x.map(function (kind) {
    const c = { kind: 'set_intent', base: 2, floor_days: 2, interval_days: 5, intent: 3 }; if (kind) c.intent_kind = kind;
    try { return signedLine({ what: 'command', tool: 'set_intent', command: c, goes_with: [] }).textContent; } catch (e) { return 'THREW ' + e.message; }
  });
}"""
    said = run_in_node(code, [None, "hold"])
    check(said[0].startswith("Order: Keep Emberholt supplied") and said[1].startswith("Order: Hold Emberholt"),
          f"P6: SIGNED reads a supply order with no intent_kind as \"Order: Keep Emberholt supplied\", and a hold as before ({said})")
    full = begin(bridge, RUNG_THREE, "person", "engine")
    person = Person(bridge.table)
    approved = person.call("preview", rung_three_take("press"))["ok"]
    person.call("approve", {"preview": approved["preview"]})
    person.call("set_leave", {"leave": "launch", "given": True})
    for _ in range(12):
        person.call("run", {"days": 1, "stop_on": []})
    supply = person.call("preview", rung_three_supply())["ok"]
    person.call("approve", {"preview": supply["preview"]})
    queued = person.call("queued")["ok"]["entries"]
    first = queued[0]["command"]
    check(full == {"ok": True} and first["base"] == 2 and first["floor_days"] == 2 and first["interval_days"] == 5 and "intent_kind" not in first,
          "P7: the signed supply order is queued with base 2, floor 2 and interval 5 and no intent_kind, which is what P6 rests on")
    check(post(bridge.table + "/new") == {"ok": True}, "the game is put away")


def a_directive_stops_the_clock(bridge):
    """The clock stops when a directive is received: how the player of rung 3 is told that the place is his (as-built, "How he is told
    the place is his"). Seen by the architect on the page on Nov 28, 2026: with the capture ordered at press and leave to launch given,
    Carry on runs from day 1 to the end of day 21 with no stop, and the verdict is six nights unfed.

    In the page's text:
    S1. The fold WHAT STOPS THE CLOCK holds a tick with the id `stop-directive` and the words "a directive from above", among the
        table's own. `TICK_DEFAULT` has `directive: true`; its other eleven keys and their values are as they were.
    S2. `directiveStop()` is asked wherever `eveningStop()` is asked (the pulse, day and watched loops), and the clock rests where it
        answers. It answers with the directive where one was received since the clock was last started and the tick is set, and with
        nothing where the tick is cleared. `startRun` forgets it.
    S3. WHY THE CLOCK STOPPED then holds a slip whose head is 'FROM ' + the directive's `from` in capitals and whose words are
        'Directive ' + its number + ': ' + its subject; it is kept and read again across a reload with the rest of WHY, as the stop for
        reinforcements and the stop for evening are. The directive still opens of itself, and is still a paper under Staff.
    S4. `directiveDue`, cut from the page and run in node with `M.bases` as given: for a directive whose `when` is {"base_is_yours":
        2}, false where the bases are [base:1] and true where they are [base:1, base:2, base:3]; for one whose `when` is "start", true
        for both.

    Through the bridge, in a game of rung 3 with `rung_three_take("press")` approved and leave to launch given before day 1:
    S5. `run` {days 1, stop_on []} twelve times: each answers `stopped` "days", `game_over` false and an empty `fired`. Nothing of the
        engine's stops the clock on this path, which is why the page must.
    S6. After the eleventh, `list_bases` has base 1 alone among the seat's bases and base 2 among the enemy's; `directiveDue` (in node,
        on that answer's bases) is false for directive 2 of rung 3's file. After the twelfth, the seat's bases are base 1, base 2
        ("Emberholt") and base 3, the last two at (3,3), there is no enemy base, and `directiveDue` is true for directive 2. The
        seat's `events` of day 12 hold one event of kind `base_changed_side`, whose text begins "base:2 at (3,3) changed from the
        Japanese side to the Allied side: ".
    S7. On that evening a preview of `rung_three_supply()` is valid: the order the directive tells him to give can be given at that
        stop. Nothing is signed, and the game is put away.

    In the files:
    S8. No directive file but rung 3's and the 39 days' Allied one has a directive whose `when` is not "start"; the 39 days' is
        {"base_is_yours": 1}, as it was. (The stop is the page's for every game: in the 39 days the clock now stops when Lunga is
        taken and directive 2 is received. `table/README.md` says so.)"""

    import re
    print("-- a directive stops the clock", flush=True)
    text = page_text()
    foot = text[text.index('id="sp-foot"'):text.index("</footer>", text.index('id="sp-foot"'))]
    tick_line = [l for l in text.split("\n") if l.strip().startswith("var TICK_DEFAULT")][0]
    ticks = dict(re.findall(r"(\w+): (true|false)", tick_line))
    check('id="stop-directive"' in foot and "a directive from above" in foot and ticks.pop("directive") == "true"
          and ticks == {"contact": "true", "attack": "true", "submarine": "true", "loss": "true", "strike": "false", "landing": "false", "arrive": "false", "evening": "false",
                        "follows_other_sort": "true", "contact_lost": "true", "force_not_found": "true"},
          "S1: the fold has the tick `stop-directive`, \"a directive from above\", set by default, and the other eleven ticks are as they were")
    go, watch = cut_function(text, "  function go(until) {"), cut_function(text, "  function watchGo(until) {")
    check(text.count("directiveStop()") == text.count("eveningStop()") and go.count("directiveStop()") == 2 and watch.count("directiveStop()") == 1
          and go.count("|| word || evening ||") == 2 and "|| word || evening) {" in watch and "stopDirective = word" in go and "stopDirective = word" in watch
          and "directivesNew = []" in cut_function(text, "  function startRun() {"),
          "S2: directiveStop() is asked wherever eveningStop() is asked (the pulse, day and watched loops), the clock rests where it answers, and startRun forgets it")
    code = cut_function(text, "  function directiveStop() {") + """
var ticks = {}, directivesNew = [];
function main(x) { return x.map(function (c) { ticks.directive = c.tick; directivesNew = c.got; var d = directiveStop(); return d ? d.number : null; }); }"""
    said = run_in_node(code, [{"tick": True, "got": [{"number": 2}]}, {"tick": False, "got": [{"number": 2}]}, {"tick": True, "got": []}])
    check(said == [2, None, None], f"S2: it answers with the directive received since the clock was started where the tick is set, and with nothing where it is cleared or none came ({said})")
    why = cut_function(text, "  function showWhy() {")
    check("slip('FROM ' + String(stopDirective.from).toUpperCase(), null, 'Directive ' + stopDirective.number + ': ' + stopDirective.subject, null, false, box)" in why
          and "directive: stopDirective ?" in cut_function(text, "  function keepWhy() {") and "stopDirective = k.directive || null" in cut_function(text, "  function recallWhy() {")
          and "setTimeout(function () { readDirective(fresh); }, 0)" in cut_function(text, "  function showDirectives() {"),
          "S3: WHY THE CLOCK STOPPED holds a slip FROM the directive's sender, \"Directive N: subject\", kept and read again across a reload; the directive still opens of itself")
    code = cut_function(text, "  function num(") + "\n" + cut_function(text, "  function directiveDue(d) {") + """
const location = { hash: '' };
function main(x) { return x.map(function (c) { M.bases = c.bases.map(n => ({ base: { handle: 'base:' + n } })); return directiveDue({ when: c.when }); }); }"""
    due = run_in_node(code, [{"when": {"base_is_yours": 2}, "bases": [1]}, {"when": {"base_is_yours": 2}, "bases": [1, 2, 3]}, {"when": "start", "bases": [1]}, {"when": "start", "bases": [1, 2, 3]}])
    check(due == [False, True, True, True], f"S4: directiveDue is false for base 2 among [1], true among [1, 2, 3], and true at the start for both ({due})")
    check(begin(bridge, RUNG_THREE, "person", "engine") == {"ok": True}, "begun: rung 3")
    person = Person(bridge.table)
    shown = person.call("preview", rung_three_take("press"))["ok"]
    person.call("approve", {"preview": shown["preview"]})
    person.call("set_leave", {"leave": "launch", "given": True})
    directive_two = json.load(open(os.path.join(os.path.dirname(HERE), "table", "directives", "ladder_3_allied.json")))["directives"][1]
    after = {}
    for day in range(1, 13):
        answer = person.call("run", {"days": 1, "stop_on": []})["ok"]
        check(answer["stopped"] == "days" and answer["game_over"] is False and answer["fired"] == [], f"S5: run of day {day} is stopped by the days alone, and nothing of the engine's fires")
        if day in (11, 12):
            listing = person.call("list_bases")["ok"]
            after[day] = (listing, run_in_node(code, [{"when": directive_two["when"], "bases": [int(b["base"]["handle"].split(":")[1]) for b in listing["bases"]]}])[0])
    one, two = after[11], after[12]
    check([b["base"]["handle"] for b in one[0]["bases"]] == ["base:1"] and [b["base"]["handle"] for b in one[0]["enemy_bases"]] == ["base:2"] and one[1] is False,
          "S6: after day 11 the seat has base 1 alone, base 2 is the enemy's, and directive 2 is not due")
    mine = two[0]["bases"]
    check([b["base"]["handle"] for b in mine] == ["base:1", "base:2", "base:3"] and mine[1]["base"]["name"] == "Emberholt" and [(b["place"]["q"], b["place"]["r"]) for b in mine[1:]] == [(3, 3), (3, 3)]
          and two[0]["enemy_bases"] == [] and two[1] is True,
          "S6: after day 12 the seat has base 1, base 2 (Emberholt) and base 3, the last two at (3,3), there is no enemy base, and directive 2 is due")
    changes = [e for e in person.call("events", {"day": 12})["ok"]["events"] if e["event_kind"] == "base_changed_side"]
    check(len(changes) == 1 and changes[0]["text"].startswith("base:2 at (3,3) changed from the Japanese side to the Allied side: "), "S6: the events of day 12 hold the one change of side, of base 2")
    supply = person.call("preview", rung_three_supply())["ok"]
    check(supply["valid"] is True and person.call("queued")["ok"]["entries"] == [] and post(bridge.table + "/new") == {"ok": True},
          "S7: on that evening the supply order can be given at the stop (its preview is valid); nothing is signed, and the game is put away")
    entries = json.load(open(os.path.join(HERE, "scenarios.json")))["scenarios"]
    whens = {}
    for entry in entries:
        for side, file in entry.get("directives", {}).items():
            for d in json.load(open(os.path.join(os.path.dirname(HERE), file)))["directives"]:
                if d["when"] != "start":
                    whens[(entry["id"], side, d["number"])] = d["when"]
    check(whens == {(RUNG_THREE, "allied", 2): {"base_is_yours": 2}, ("guadalcanal-39-days", "allied", 2): {"base_is_yours": 1}},
          f"S8: no directive file but rung 3's and the 39 days' Allied one has a directive whose `when` is not \"start\" ({whens})")


def the_verdict_of_a_place_held():
    """The verdict's words for the measure `held_and_fed`: the page's own `missionLines(mission, days, bases)`, cut from its text with
    `commas` and run in node. It draws nothing and asks nothing. `days` is as in `the_verdict_in_words`. `bases` is the list of the
    numbers of the seat's bases at the end, as `list_bases` gave them, or null where that was not answered. The mission is
    RUNG_THREE_MISSION. The events are made up in the tool's shape, the texts being the engine's:
    `fed(d, q, r, base)` is {"day": d, "event_kind": "men_fed", "pulse": "night", "text": "Allied men ashore at (q,r): 600 of 600 fed
    from base:N, 0 unfed"}; `unfed(d, n)` is the same at (3,3) from base:2 with n of 600 unfed; `taken(d)` is {"day": d, "event_kind":
    "base_changed_side", "pulse": null, "text": "base:2 at (3,3) changed from the Japanese side to the Allied side: 0 t of supply and 0
    t of fuel kept, 0 t and 0 t lost"}.

    `game_a` is case A as the seat is told it: fed(d, 0, 0, 1) on days 1 to 11; taken(12) on day 12 and no `men_fed`; fed(d, 3, 3, 3)
    on days 13 and 14 and fed(d, 3, 3, 2) on days 15 to 21; `bases` [1, 2, 3].

    X1. `game_a`: RUNG_THREE_MET.
    X2. `game_a` with unfed(16, 600) in place of day 16's event: ["Mission not met.", "600 men at Emberholt went unfed on the night of
        day 16."].
    X3. The same on each day from 16 to 21: the second line is "600 men at Emberholt went unfed on the nights of days 16, 17, 18, 19,
        20 and 21."
    X4. Case F: fed(d, 0, 0, 1) on each of the 21 days, no event at (3,3), `bases` [1]: ["Mission not met.", "Emberholt was not ours
        at the end of day 21."]. A game in which no man was ever ashore at the place is not held: never "met", never "not judged".
    X5. Case G: fed(d, 0, 0, 1) on days 1 to 17, taken(18), fed(d, 3, 3, 3) on days 19 to 21, `bases` [1, 2, 3]: ["Mission not met.",
        "Emberholt was taken on day 18, after the end of day 14."].
    X6. The day itself: `game_a` with the taking on day 14 and the place's nights from day 15 gives "Mission met." and "Emberholt was
        taken on day 14 and held to the end of day 21."; with the taking on day 15 and the nights from day 16, all fed, ["Mission not
        met.", "Emberholt was taken on day 15, after the end of day 14."].
    X7. Late and unfed, the place first and then the nights: the taking on day 15 and unfed(19, 200) gives ["Mission not met.",
        "Emberholt was taken on day 15, after the end of day 14.", "200 men at Emberholt went unfed on the night of day 19."].
    X8. The base that paid is not read: `game_a` with every night at (3,3) said "from base:3", or every one "from base:2", is
        RUNG_THREE_MET; unfed(16, 600) and the form with no base on day 17, "Allied men ashore at (3,3): no base of the side, none of
        600 fed, 600 unfed", are said together as "the nights of days 16 and 17". A `men_fed` at (0,0) with 600 unfed on day 5 does not
        count: the mission's one place is (3,3).
    X9. Taken, lost and taken again: `game_a` with, on day 15, a `base_changed_side` of base:2 "from the Allied side to the Japanese
        side" and, on day 17, taken(17), `bases` [1, 2, 3]: the day of taking is the last, "Emberholt was taken on day 17, after the end
        of day 14." The same with `bases` [1, 3]: "Emberholt was not ours at the end of day 21." A `base_changed_side` of another base
        ("base:7 at (9,9) changed from ...") on any day changes nothing of `game_a`.
    X10. Not judged, and never "met". `bases` null: ["The mission could not be judged.", "The list of our bases could not be read."].
        Day 9 null, with `bases` null too: "Day 9 could not be read." (the days are read first, in order). A `men_fed` that does not
        fit, as W7: "A report of the men fed on day 9 could not be read." A `base_changed_side` on day 12 whose text is "base:2
        changed": "A report of a base changing sides on day 12 could not be read." `bases` [1, 2, 3] and no `base_changed_side` of
        base:2 on any day: "The day Emberholt was taken could not be read." Each has "The mission could not be judged." as its first
        line.
    X11. Rung 1's measure is untouched: `missionLines(RUNG_ONE_MISSION, days)` and `missionLines(RUNG_ONE_MISSION, days, null)` give
        the lines of W1 and of W2 for their days; a `base_changed_side` whose text does not fit, added to W1's days, leaves
        RUNG_ONE_MET (the measure `every_night_fed` reads no such event and no list of bases).

    In the page's text:
    X12. `missionLines(` is still called in one place, inside `readEnd`. For a mission whose measure is `held_and_fed` what it is
        given is read through `dayEvents` for the days 1 to the mission's `last_day` and through one call of the seat's `list_bases`,
        made each time the paper is opened, and through no other call; for the measure `every_night_fed` no list is asked (W9,
        restated). A call of `list_bases` that fails gives `bases` null. HOW IT ENDED stamps "MISSION MET" and "MISSION NOT MET" as it
        does, with every other line under the stamp."""

    import re
    print("-- the verdict of a place held", flush=True)
    text = page_text()

    def fed(d, q, r, base):
        return {"day": d, "event_kind": "men_fed", "pulse": "night", "text": f"Allied men ashore at ({q},{r}): 600 of 600 fed from base:{base}, 0 unfed"}

    def unfed(d, n):
        return {"day": d, "event_kind": "men_fed", "pulse": "night", "text": f"Allied men ashore at (3,3): {600 - n} of 600 fed from base:2, {n} unfed"}

    def taken(d):
        return {"day": d, "event_kind": "base_changed_side", "pulse": None,
                "text": "base:2 at (3,3) changed from the Japanese side to the Allied side: 0 t of supply and 0 t of fuel kept, 0 t and 0 t lost"}

    def game(first, take, upto=21, last=None, base=None, replace=None, extra=None, null=()):
        """The days of a game: fed at (0,0) from day 1 to `first`'s days, the taking on day `take` and the place's nights after it."""
        days = []
        for d in range(1, upto + 1):
            if d in null:
                days.append(None)
                continue
            if take is None or d < take:
                events = [fed(d, 0, 0, 1)]
            elif d == take:
                events = [taken(d)]
            else:
                events = [fed(d, 3, 3, base or (3 if d < 15 else 2))]
            if replace and d in replace:
                events = replace[d]
            events = events + [e for day, e in (extra or []) if day == d]
            days.append(events)
        return days

    game_a = game(None, 12)
    cases = []

    def case(days, bases, mission=RUNG_THREE_MISSION):
        cases.append({"mission": mission, "days": days, "bases": bases})
    case(game_a, [1, 2, 3])                                                                              # 0 X1
    case(game(None, 12, replace={16: [unfed(16, 600)]}), [1, 2, 3])                                      # 1 X2
    case(game(None, 12, replace={d: [unfed(d, 600)] for d in range(16, 22)}), [1, 2, 3])                 # 2 X3
    case(game(None, None), [1])                                                                          # 3 X4
    case(game(None, 18, base=3), [1, 2, 3])                                                                      # 4 X5
    case(game(None, 14), [1, 2, 3])                                                                      # 5 X6 taken on 14
    case(game(None, 15), [1, 2, 3])                                                                      # 6 X6 taken on 15
    case(game(None, 15, replace={19: [unfed(19, 200)]}), [1, 2, 3])                                      # 7 X7
    case(game(None, 12, base=3), [1, 2, 3])                                                              # 8 X8 from base:3
    case(game(None, 12, base=2), [1, 2, 3])                                                              # 9 X8 from base:2
    nobase = {"day": 17, "event_kind": "men_fed", "pulse": "night", "text": "Allied men ashore at (3,3): no base of the side, none of 600 fed, 600 unfed"}
    case(game(None, 12, replace={16: [unfed(16, 600)], 17: [nobase]}), [1, 2, 3])                        # 10 X8 no base
    case(game(None, 12, extra=[(5, unfed(5, 600) | {"text": "Allied men ashore at (0,0): 0 of 600 fed from base:1, 600 unfed"})]), [1, 2, 3])   # 11 X8 elsewhere
    lost = {"day": 15, "event_kind": "base_changed_side", "pulse": None, "text": "base:2 at (3,3) changed from the Allied side to the Japanese side: 0 t of supply and 0 t of fuel kept, 0 t and 0 t lost"}
    case(game(None, 12, extra=[(15, lost), (17, taken(17))]), [1, 2, 3])                                 # 12 X9 taken again
    case(game(None, 12, extra=[(15, lost), (17, taken(17))]), [1, 3])                                    # 13 X9 not held
    other = {"day": 6, "event_kind": "base_changed_side", "pulse": None, "text": "base:7 at (9,9) changed from the Japanese side to the Allied side: 0 t of supply and 0 t of fuel kept, 0 t and 0 t lost"}
    case(game(None, 12, extra=[(6, other)]), [1, 2, 3])                                                  # 14 X9 another base
    case(game_a, None)                                                                                   # 15 X10 no list
    case(game(None, 12, null=(9,)), None)                                                                # 16 X10 day 9 null
    somewhere = {"day": 9, "event_kind": "men_fed", "pulse": "night", "text": "Allied men ashore somewhere"}
    case(game(None, 12, extra=[(9, somewhere)]), [1, 2, 3])                                              # 17 X10 men_fed does not fit
    short = {"day": 12, "event_kind": "base_changed_side", "pulse": None, "text": "base:2 changed"}
    case(game(None, 12, replace={12: [short]}), [1, 2, 3])                                               # 18 X10 change does not fit
    case(game(None, None, replace={d: [fed(d, 0, 0, 1)] for d in range(1, 22)}), [1, 2, 3])             # 19 X10 held and never taken
    code = text[text.index("  function missionLines("):text.index("  var endSeq = 0;")] + cut_function(text, "  function commas(n)") + "\nfunction main(list) { return list.map(x => missionLines(x.mission, x.days, x.bases)); }"
    got = run_in_node(code, cases)
    check(got[0] == RUNG_THREE_MET, "X1: case A is met: " + " ".join(got[0]))
    check(got[1] == ["Mission not met.", "600 men at Emberholt went unfed on the night of day 16."], "X2: " + " ".join(got[1]))
    check(got[2] == ["Mission not met.", "600 men at Emberholt went unfed on the nights of days 16, 17, 18, 19, 20 and 21."], "X3: " + " ".join(got[2]))
    check(got[3] == ["Mission not met.", "Emberholt was not ours at the end of day 21."], "X4: case F, no man ever ashore there, is not held: " + " ".join(got[3]))
    check(got[4] == ["Mission not met.", "Emberholt was taken on day 18, after the end of day 14."], "X5: case G: " + " ".join(got[4]))
    check(got[5] == ["Mission met.", "Emberholt was taken on day 14 and held to the end of day 21.", "No man ashore there went a night unfed."]
          and got[6] == ["Mission not met.", "Emberholt was taken on day 15, after the end of day 14."], "X6: taken on day 14 is in time and on day 15 is late")
    check(got[7] == ["Mission not met.", "Emberholt was taken on day 15, after the end of day 14.", "200 men at Emberholt went unfed on the night of day 19."], "X7: the place first, then the nights: " + " ".join(got[7]))
    check(got[8] == RUNG_THREE_MET and got[9] == RUNG_THREE_MET and got[10] == ["Mission not met.", "600 men at Emberholt went unfed on the nights of days 16 and 17."] and got[11] == RUNG_THREE_MET,
          "X8: the base that paid is not read, the form with no base counts, and a night unfed at another hex does not")
    check(got[12] == ["Mission not met.", "Emberholt was taken on day 17, after the end of day 14."] and got[13] == ["Mission not met.", "Emberholt was not ours at the end of day 21."] and got[14] == RUNG_THREE_MET,
          "X9: taken, lost and taken again is the last taking; not in the list is not held; another base changing sides changes nothing")
    check(got[15] == ["The mission could not be judged.", "The list of our bases could not be read."] and got[16] == ["The mission could not be judged.", "Day 9 could not be read."]
          and got[17] == ["The mission could not be judged.", "A report of the men fed on day 9 could not be read."]
          and got[18] == ["The mission could not be judged.", "A report of a base changing sides on day 12 could not be read."]
          and got[19] == ["The mission could not be judged.", "The day Emberholt was taken could not be read."],
          "X10: a list not answered, a day not answered, a report that does not fit and a day of taking not found are not judged, and never met")
    # X11: rung 1's measure is untouched, called with two arguments and with a null third.
    event = lambda d, q, r, n=0: {"day": d, "event_kind": "men_fed", "pulse": "night", "text": f"Allied men ashore at ({q},{r}): {1000 - n} of 1000 fed from base:1, {n} unfed"}
    fourteen = [[event(d, 0, 0), event(d, 5, 0)] for d in range(1, 15)]
    w2 = [[event(d, 0, 0), event(d, 5, 0, 1000 if d == 14 else 0)] for d in range(1, 15)]
    garbled = [[e for e in day] + ([{"day": 4, "event_kind": "base_changed_side", "pulse": None, "text": "base:2 changed"}] if d == 4 else []) for d, day in enumerate(fourteen, 1)]
    two_args = "\nfunction main(list) { return list.map(x => 'bases' in x ? missionLines(x.mission, x.days, x.bases) : missionLines(x.mission, x.days)); }"
    code = code[:code.index("\nfunction main(list)")] + two_args
    w2_lines = ["Mission not met.", "1,000 men at Thornwick went unfed on the night of day 14."]
    one = run_in_node(code, [{"mission": RUNG_ONE_MISSION, "days": fourteen}, {"mission": RUNG_ONE_MISSION, "days": fourteen, "bases": None},
                             {"mission": RUNG_ONE_MISSION, "days": w2}, {"mission": RUNG_ONE_MISSION, "days": w2, "bases": None},
                             {"mission": RUNG_ONE_MISSION, "days": fourteen, "bases": [1]}, {"mission": RUNG_ONE_MISSION, "days": garbled, "bases": None},
                             {"mission": RUNG_ONE_MISSION, "days": fourteen[:13] + [None], "bases": None}])
    check(one[0] == RUNG_ONE_MET and one[1] == RUNG_ONE_MET and one[2] == w2_lines and one[3] == w2_lines and one[4] == RUNG_ONE_MET and one[5] == RUNG_ONE_MET
          and one[6] == ["The mission could not be judged.", "Day 14 could not be read."],
          "X11: rung 1's measure, with two arguments and with a null third, gives W1's and W2's lines, and reads no list of bases and no change of side")
    end = cut_function(text, "  function readEnd(")
    branch = end[:end.index("    var show = function () {")]
    check(text.count("missionLines(") == 2 and end.count("missionLines(") == 1 and branch.count("dayEvents(") == 1 and branch.count("api(") == 1
          and "mission.measure === 'held_and_fed' ? api('list_bases').then(" in branch and ".catch(function () { return null; })" in branch.split("api('list_bases')")[1].split("Promise.resolve(null)")[0]
          and "'MISSION MET'" in end and "'MISSION NOT MET'" in end and "lines.slice(1)" in end,
          "X12: missionLines is called once, in readEnd, on the days read through dayEvents and, for held_and_fed alone, one list_bases that gives null where it fails; the stamps are as they were")


def rung_three_played_five_ways(bridge):
    """Rung 3 played through the bridge to its end five times, and the verdict of each: the page's own `missionLines` in node on what
    the seat's `events` and `list_bases` answered. The games are cases A, C, D without its refused order, F and G of the hand
    calculation in `tests/scenario_140_men_then_food.rs` (its statements 4, 6, 7, 9 and 10), which gives both leaves on day 1; leave to
    prepare is given when a game on the table begins, and leave to launch is given here before day 1 is fought, as the directive tells
    the player. Case E, a hold of the place given with the landing, is not played: the page does not offer a hold of a place that is not
    yet the seat's (as-built, "What was tried on the page").

    Each game: begun from the list (rung 3, a person Allied against the engine); the first evening's orders previewed and approved, and
    `set_leave` {leave "launch", given true}; `run` {days n} up to the evening named, again until that many days are resolved; that
    evening's order previewed and approved; then `run` {days 21} again and again until an answer says the game is over (a stop is
    answered by `run` again, and nothing else is ordered); then `events` {day d} for d from 1 to 21, in order, and `list_bases`.

    Y1. Case A. `rung_three_take("press")` before day 1; `rung_three_supply()` on the evening after day 12 (for day 13): the lines are
        RUNG_THREE_MET. At the end `list_bases` gives base 1 137 t of supply, base 2 9 t and base 3 3 t: the hand calculation's.
    Y2. Case C. The same with the supply order on the evening after day 14 (for day 15): ["Mission not met.", "600 men at Emberholt
        went unfed on the night of day 16."].
    Y3. Press and no supply order (case D without the order the game refuses): ["Mission not met.", "600 men at Emberholt went unfed
        on the nights of days 16, 17, 18, 19, 20 and 21."].
    Y4. Case F. `rung_three_take("balanced")` and nothing else: ["Mission not met.", "Emberholt was not ours at the end of day 21."].
        `list_bases` has base 1 alone among the seat's bases.
    Y5. Case G. `rung_three_take("balanced")` before day 1; on the evening after day 16 (for day 17) a preview of {command "set_limit",
        intent 1, limit "risk", risk "press"}, approved: ["Mission not met.", "Emberholt was taken on day 18, after the end of day
        14."]. No night is unfed in this game: it is the game the designer's answer of Nov 28, 2026 closes.
    Y6. In each game: the last `run` answers `game_over` true and `result` null; every one of the twenty-one `events` answers has
        `begun` true; the check's own reading of those answers (each `men_fed` whose text does not end ", 0 unfed", by day and hex; the
        day of the one `base_changed_side`, or none; whether `list_bases` has base 2 among the seat's) agrees with the lines; and the
        lines are the same when the answers are asked a second time, after the end. No `run` of any of the five answers a `fired` that
        is not empty: with leave to launch given nothing of the engine's stops the clock.
    Each game is put away after it."""
    import re
    print("-- rung 3 played to its end five ways", flush=True)
    text = page_text()
    code = text[text.index("  function missionLines("):text.index("  var endSeq = 0;")] + cut_function(text, "  function commas(n)") + "\nfunction main(list) { return list.map(x => missionLines(x.mission, x.days, x.bases)); }"
    risk_press = {"command": "set_limit", "intent": 1, "limit": "risk", "risk": "press"}
    games = [("Y1", rung_three_take("press"), 12, rung_three_supply(), RUNG_THREE_MET, {}, 12, True),
             ("Y2", rung_three_take("press"), 14, rung_three_supply(), ["Mission not met.", "600 men at Emberholt went unfed on the night of day 16."], {(3, 3): [16]}, 12, True),
             ("Y3", rung_three_take("press"), None, None, ["Mission not met.", "600 men at Emberholt went unfed on the nights of days 16, 17, 18, 19, 20 and 21."], {(3, 3): [16, 17, 18, 19, 20, 21]}, 12, True),
             ("Y4", rung_three_take("balanced"), None, None, ["Mission not met.", "Emberholt was not ours at the end of day 21."], {}, None, False),
             ("Y5", rung_three_take("balanced"), 16, risk_press, ["Mission not met.", "Emberholt was taken on day 18, after the end of day 14."], {}, 18, True)]
    for name, first, after, second, expected, unfed, taken_on, held in games:
        check(begin(bridge, RUNG_THREE, "person", "engine") == {"ok": True}, f"{name}: rung 3 begins")
        person = Person(bridge.table)
        shown = person.call("preview", first)["ok"]
        check(shown["valid"] is True and person.call("approve", {"preview": shown["preview"]})["ok"]["status"] == "queued", f"{name}: the first evening's order is previewed and approved")
        check(person.call("set_leave", {"leave": "launch", "given": True})["ok"]["status"] == "queued", f"{name}: leave to launch is given before day 1 is fought")
        runs = []
        if second is not None:
            resolved = 0
            while resolved < after:
                check(len(runs) < 30, f"{name}: the evening is reached")
                run = person.call("run", {"days": after - resolved})["ok"]
                runs.append(run)
                check(not run.get("game_over"), f"{name}: the game is not over before the evening of day {after}")
                resolved = run["days_resolved"]["last"]
            shown = person.call("preview", second)["ok"]
            check(shown["valid"] is True and person.call("approve", {"preview": shown["preview"]})["ok"]["status"] == "queued", f"{name}: the order of the evening after day {after} is previewed and approved")
        while not runs or not runs[-1].get("game_over"):
            check(len(runs) < 40, f"{name}: the game ends in a few runs")
            runs.append(person.call("run", {"days": 21})["ok"])

        def asked():
            return [person.call("events", {"day": d})["ok"] for d in range(1, 22)], person.call("list_bases")["ok"]
        answers, listing = asked()
        bases = [int(b["base"]["handle"].split(":")[1]) for b in listing["bases"]]
        lines = run_in_node(code, [{"mission": RUNG_THREE_MISSION, "days": [a["events"] for a in answers], "bases": bases}])[0]
        check(lines == expected, f"{name}: the verdict is " + " ".join(lines))
        reading, took = {}, []
        for a in answers:
            for e in a["events"]:
                if e["event_kind"] == "men_fed" and not e["text"].endswith(", 0 unfed"):
                    q, r = map(int, re.search(r"\((-?\d+),(-?\d+)\)", e["text"]).groups())
                    reading.setdefault((q, r), []).append(a["day"])
                if e["event_kind"] == "base_changed_side":
                    took.append(a["day"])
        check(runs[-1]["game_over"] is True and runs[-1]["result"] is None and all(a["begun"] is True for a in answers) and len(answers) == 21,
              f"{name}: the last run answers game_over with no result, and every one of the twenty-one days is answered as begun")
        check(reading == unfed and (took[-1] if took else None) == taken_on and (2 in bases) == held and (lines[0] == "Mission met.") == (not reading and held and taken_on is not None and taken_on <= 14),
              f"{name}: the check's own reading agrees with the lines (unfed {reading or 'none'}, taken on {took or 'no day'}, base 2 {'held' if 2 in bases else 'not held'})")
        check(all(not run["fired"] for run in runs), f"{name}: no run answers a stop of the engine's: with leave to launch given nothing of the engine's stops the clock")
        if name == "Y1":
            stock = {b["base"]["handle"]: b["supply_t"] for b in listing["bases"]}
            check(stock == {"base:1": "137", "base:2": "9", "base:3": "3"}, f"Y1: at the end the bases hold 137 t, 9 t and 3 t of supply, the hand calculation's ({stock})")
        if name == "Y4":
            check(bases == [1], "Y4: the seat's bases at the end are base 1 alone")
        again_answers, again_listing = asked()
        again = run_in_node(code, [{"mission": RUNG_THREE_MISSION, "days": [a["events"] for a in again_answers], "bases": [int(b["base"]["handle"].split(":")[1]) for b in again_listing["bases"]]}])[0]
        check(again == lines, f"{name}: asked a second time, after the end, the lines are the same")
        check(post(bridge.table + "/new") == {"ok": True}, f"{name}: the game is put away")


# ---- A directive that comes on a day, and a verdict on a directive in words (decision 0246, rules 26 and 28). The fixture is
# `table/fixtures/dated_directives.json`, a list of one scenario (a copy of rung 3's entry, with no mission) that is not the designer's list, and
# `dated_directives_allied.json`, its directives: 1 at the start; 2 on day 5; and two versions of 3, on day 13 with base 2 the seat's and with it
# not the seat's, both judged on base 2 at the end of day 14.
FIXTURES = os.path.join(HERE, "fixtures")


def dated_directives_in_words():
    """The page's own `directiveDue`, `receive`, `recall`, `keep` and `judgedHeld`, cut from its text and run in node.

    Z1. `when` {"day": 5} is due at day 5 and after and not before; {"day": 13, "base_is_yours": 2} only where both hold; {"day": 13,
        "base_is_not_yours": 2} only where the day has come and base 2 is not among the seat's bases; "start" and {"base_is_yours": 2}
        are as they were; an object with no condition, and a word that is not "start", are never due.
    Z2. What is received is remembered as the page keeps it (a fake `localStorage`), by the fixture's directives: a page opened at day 1
        receives 1; again at day 4, nothing; at day 5 it receives 2, dated day 5; reopened at day 5, nothing (not twice); opened with
        nothing remembered at day 8 (a browser that has not seen the game) it receives 1 and 2 once each and 2 is still dated day 5; at
        day 13 with base 2 it receives the version of 3 for a base that is the seat's, and where base 2 is not the seat's the other; a
        directive of one number is received once, in one version, and once received does not change to the other when base 2 changes
        hands; a game opened at an earlier day than the memory's forgets it (the memory is of another game) and receives again.
    Z3. `judgedHeld` for base 2 at the end of day 14, the seat Allied: with no change of side after it, the seat's list of bases
        decides (true where base 2 is in it, false where not); a change of base 2 on a later day from the Allied side says true, from the
        Japanese side false, whatever the list says now; a change of base 3 is not read; the first change of base 2 is the one read; a day
        not answered (null) before any change, or a report that does not fit, gives null."""
    print("-- a directive that comes on a day, and the verdict on one", flush=True)
    text = page_text()
    code = "\n".join(cut_function(text, h) for h in ("  function num(", "  function directiveDue(d) {", "  function receivedOn(d) {", "  function receive(list) {", "  function directiveGot(list, d) {",
                                                    "  function gotOf(list) {", "  function recall() {", "  function keep() {", "  function judgedHeld(j, seat, days, heldNow) {")) + r"""
const location = { hash: '' };
var received = {}, chose = {}, readOnes = {}, KEPT = 'k', recalled = false;
const store = {}; const localStorage = { getItem: k => (k in store ? store[k] : null), setItem: (k, v) => { store[k] = v; } };
function bases(list) { return list.map(n => ({ base: { handle: 'base:' + n } })); }
function load(list, day, mine, forget) {
  if (forget) delete store[KEPT];
  received = {}; chose = {}; readOnes = {}; recalled = false; M.day = day; M.bases = bases(mine);
  recall(); const fresh = receive(list).map(d => d.number + '@' + received[d.number] + ':' + d.subject); keep();
  return { fresh, got: gotOf(list).map(d => d.number + ':' + d.subject) };
}
function main(x) {
  const due = x.due.map(c => { M.day = c.day; M.bases = bases(c.bases); return directiveDue({ when: c.when }); });
  const list = x.list, seq = [];
  seq.push(load(list, 1, [1], true)); seq.push(load(list, 4, [1])); seq.push(load(list, 5, [1])); seq.push(load(list, 5, [1]));
  seq.push(load(list, 8, [1], true)); seq.push(load(list, 13, [1, 2, 3], true)); seq.push(load(list, 20, [1]));
  seq.push(load(list, 13, [1], true)); seq.push(load(list, 6, [1]));
  const held = x.held.map(c => judgedHeld(c.j, 'allied', c.days, c.now));
  return { due, seq, held };
}"""
    j = {"base": 2, "end_of_day": 14}
    change = lambda base, frm, to: [{"event_kind": "base_changed_side", "pulse": "night", "text": f"base:{base} at (3,3) changed from the {frm} side to the {to} side: 0 t of supply and 0 t of fuel kept, 0 t and 0 t lost"}]
    mess = [{"event_kind": "base_changed_side", "pulse": "night", "text": "a base changed"}]
    cases = [({"day": 5}, 4, [1]), ({"day": 5}, 5, [1]), ({"day": 5}, 9, [1]),
             ({"day": 13, "base_is_yours": 2}, 12, [1, 2]), ({"day": 13, "base_is_yours": 2}, 13, [1]), ({"day": 13, "base_is_yours": 2}, 13, [1, 2]),
             ({"day": 13, "base_is_not_yours": 2}, 12, [1]), ({"day": 13, "base_is_not_yours": 2}, 13, [1]), ({"day": 13, "base_is_not_yours": 2}, 13, [1, 2]),
             ("start", 1, [1]), ({"base_is_yours": 2}, 1, [1]), ({"base_is_yours": 2}, 1, [1, 2]), ({}, 20, [1, 2]), ("later", 20, [1, 2])]
    held = [{"j": j, "days": [[], []], "now": True}, {"j": j, "days": [[], []], "now": False}, {"j": j, "days": [], "now": True},
            {"j": j, "days": [[], change(2, "Allied", "Japanese")], "now": False}, {"j": j, "days": [change(2, "Japanese", "Allied")], "now": True},
            {"j": j, "days": [change(3, "Allied", "Japanese"), []], "now": True}, {"j": j, "days": [change(2, "Japanese", "Allied"), change(2, "Allied", "Japanese")], "now": False},
            {"j": j, "days": [None, change(2, "Allied", "Japanese")], "now": True}, {"j": j, "days": [mess], "now": True}, {"j": j, "days": [change(2, "Japanese", "Allied"), None], "now": True}]
    fixture = json.load(open(os.path.join(FIXTURES, "dated_directives_allied.json"), encoding="utf-8"))["directives"]
    got = run_in_node(code, {"due": [{"when": w, "day": d, "bases": b} for w, d, b in cases], "list": fixture, "held": held})
    check(got["due"] == [False, True, True, False, False, True, False, True, False, True, False, True, False, False], f"Z1: the day, the day with a base that is the seat's and with one that is not, and the old forms ({got['due']})")
    seq = got["seq"]
    check(seq[0]["fresh"] == ["1@1:Emberholt"] and seq[1]["fresh"] == [] and seq[2]["fresh"] == ["2@5:The fifth day"] and seq[3]["fresh"] == [] and seq[3]["got"] == ["1:Emberholt", "2:The fifth day"],
          f"Z2: the start directive at day 1, none at day 4, the one for day 5 dated day 5 when day 5 comes, and none again when the page is opened again ({seq[:4]})")
    check(seq[4]["fresh"] == ["1@8:Emberholt", "2@5:The fifth day"], f"Z2: with nothing remembered, at day 8, each is received once and the dated one keeps its day ({seq[4]['fresh']})")
    check(seq[5]["fresh"] == ["1@13:Emberholt", "2@5:The fifth day", "3@13:Hold Emberholt"] and seq[5]["got"] == ["1:Emberholt", "2:The fifth day", "3:Hold Emberholt"]
          and seq[6]["fresh"] == [] and seq[6]["got"] == ["1:Emberholt", "2:The fifth day", "3:Hold Emberholt"],
          f"Z2: at day 13 with base 2 the seat's the one version of 3 is received, and it stays that version when the base is lost ({seq[5]['got']}, {seq[6]['got']})")
    check(seq[7]["fresh"][2:] == ["3@13:Take Emberholt"] and seq[7]["got"][2:] == ["3:Take Emberholt"], f"Z2: at day 13 without base 2 the other version of 3 is received alone ({seq[7]['got']})")
    check(seq[8]["fresh"] == ["1@6:Emberholt", "2@5:The fifth day"], f"Z2: a game opened at an earlier day than the memory's forgets it and receives again ({seq[8]['fresh']})")
    check(got["held"] == [True, False, True, True, False, True, False, None, None, False], f"Z3: the verdict is read from the first change of base 2 after the day, else from the list of bases ({got['held']})")
    end = cut_function(text, "  function readEnd(")
    card = cut_function(text, "  function readDirective(d) {")
    check(end.count("judges.map(judgedOf)") == 1 and card.count("judgedOf(") == 1 and "if (lead) doc.appendChild(lead);" in end and end.index("recall(); var judges") > end.index("var show = function () {")
          and "if (!judges.length) { finish(); return; }" in end and "d.judged.met : d.judged.not_met" in card and "M.day > d.judged.end_of_day" in card,
          "Z4: the card reads the verdict once its day is fought; the end reads each received directive's verdict, draws them above the result, and for a game with none goes straight to the result as before")


def dated_directives_through_a_bridge(sim_cli, port, hold):
    """The fixture played through a bridge that offers it (`--scenarios table/fixtures/dated_directives.json`), rung 3's file with the
    Allied seat a person's: the page's own `directiveDue` and `judgedHeld`, in node, on what the seat's `get_briefing`, `list_bases` and
    `events` answered.

    Z5. The fixture's list names no mission, and its directives file is read as it is (four directives, two numbered 3, the 3s judged).
    Z6. Played a day at a time with the capture ordered at press: after four days (day 5) directive 2 is due and was not after three; after
        twelve (day 13) base 2 is the seat's, the version of 3 for a seat that holds it is due and the other is not; at the end the verdict
        of 3 is true, though the supply order was never given.
    Z7. With the capture at balanced risk and nothing else: at day 13 the other version is due; at the end the verdict is false.
    Z8. Balanced, and press from the evening after day 16: base 2 is taken on day 18, so at the end it is the seat's by `list_bases`, and
        the verdict is false: it was not the seat's at the end of day 14."""
    import re
    print("-- the fixture of dated directives, played through a bridge", flush=True)
    text = page_text()
    code = "\n".join(cut_function(text, h) for h in ("  function num(", "  function directiveDue(d) {", "  function judgedHeld(j, seat, days, heldNow) {")) + r"""
const location = { hash: '' };
function main(x) {
  return x.map(c => { M.day = c.day; M.bases = c.bases.map(n => ({ base: { handle: 'base:' + n } })); return { due: c.whens.map(w => directiveDue({ when: w })), held: c.days ? judgedHeld(c.j, 'allied', c.days, c.bases.indexOf(c.j.base) >= 0) : null }; });
}"""
    listing = json.load(open(os.path.join(FIXTURES, "dated_directives.json"), encoding="utf-8"))["scenarios"]
    directives = json.load(open(os.path.join(FIXTURES, "dated_directives_allied.json"), encoding="utf-8"))["directives"]
    check(len(listing) == 1 and "mission" not in listing[0] and [d["number"] for d in directives] == [1, 2, 3, 3] and [bool(d.get("judged")) for d in directives] == [False, False, True, True],
          "Z5: the fixture is one scenario with no mission, and four directives, the two numbered 3 judged")
    whens = [d["when"] for d in directives]
    scenario = listing[0]["id"]
    risk_press = {"command": "set_limit", "intent": 1, "limit": "risk", "risk": "press"}
    games = [("Z6", rung_three_take("press"), None, True), ("Z7", rung_three_take("balanced"), None, False), ("Z8", rung_three_take("balanced"), 16, False)]
    with tempfile.TemporaryDirectory() as keep:
        bridge = Bridge(port, sim_cli, hold, keep, scenarios=os.path.join(FIXTURES, "dated_directives.json"))
        try:
            for name, first, after, expected in games:
                check(begin(bridge, scenario, "person", "engine") == {"ok": True}, f"{name}: the fixture begins")
                person = Person(bridge.table)
                shown = person.call("preview", first)["ok"]
                check(shown["valid"] is True and person.call("approve", {"preview": shown["preview"]})["ok"]["status"] == "queued", f"{name}: the first evening's order is previewed and approved")
                check(person.call("set_leave", {"leave": "launch", "given": True})["ok"]["status"] == "queued", f"{name}: leave to launch is given")
                config = get(bridge.table + "/config")
                check(len(config["directives"]) == 4 and config["directives"][2]["judged"]["end_of_day"] == 14 and "mission" not in config, f"{name}: /config gives the four directives, the judged one with its day, and no mission")
                seen = {}
                for n in range(1, 22):
                    if name == "Z8" and n == after + 1:
                        shown = person.call("preview", risk_press)["ok"]
                        check(person.call("approve", {"preview": shown["preview"]})["ok"]["status"] == "queued", f"{name}: press is given on the evening after day {after}")
                    answer = person.call("run", {"days": 1, "stop_on": []})["ok"]
                    check(answer["game_over"] is (n == 21), f"{name}: day {n} is fought, and the game is over only after day 21")
                    if n in (3, 4, 12, 17, 18):
                        day = person.call("get_briefing", {"text": False})["ok"]["heading"]["day"]
                        mine = [int(b["base"]["handle"].split(":")[1]) for b in person.call("list_bases")["ok"]["bases"]]
                        seen[n] = {"day": day, "bases": mine, "whens": whens}
                order = sorted(seen)
                got = run_in_node(code, [seen[n] | {"days": None, "j": None} for n in order])
                due = dict(zip(order, [g["due"] for g in got]))
                check(seen[3]["day"] == 4 and seen[4]["day"] == 5 and due[3][1] is False and due[4][1] is True, f"{name}: directive 2 is due on day 5 and not on day 4 ({due[3]}, {due[4]})")
                check(seen[12]["day"] == 13, f"{name}: after twelve days it is day 13")
                if name == "Z6":
                    check(seen[12]["bases"] == [1, 2, 3] and due[12][2:] == [True, False], f"{name}: at day 13 the seat holds base 2, and the version of 3 for a held base is due and the other is not ({due[12]})")
                else:
                    check(seen[12]["bases"] == [1] and due[12][2:] == [False, True], f"{name}: at day 13 base 2 is not the seat's, and the other version of 3 is due and the first is not ({due[12]})")
                events = [person.call("events", {"day": d})["ok"]["events"] for d in range(15, 22)]
                final = [int(b["base"]["handle"].split(":")[1]) for b in person.call("list_bases")["ok"]["bases"]]
                verdict = run_in_node(code, [{"day": 22, "bases": final, "whens": [], "days": events, "j": {"base": 2, "end_of_day": 14}}])[0]["held"]
                check(verdict is expected, f"{name}: the verdict on base 2 at the end of day 14 is {expected} ({verdict}; the seat's bases at the end are {final})")
                if name == "Z8":
                    took = [d for d, ev in zip(range(15, 22), events) if any(e["event_kind"] == "base_changed_side" for e in ev)]
                    check(took == [18] and final == [1, 2, 3], f"{name}: base 2 is taken on day 18 and is the seat's at the end ({took}, {final}): the verdict is the day's, not the end's")
                check(post(bridge.table + "/new") == {"ok": True}, f"{name}: the game is put away")
        finally:
            bridge.stop()


# ---- Decision 0243, rule 6: the dry run's sheet reads the estimate's lines by their openings. The statements are the architect's,
# written on Nov 28, 2026, before the code, on main at 32a316b3 and agent interface 58 (the build raises it to 60), and restated that
# day on the designer's answers: the sheet has three headings in place of its one, each over its own line, and the estimate's third
# line is left out where it is empty. The function is empty and fails "not built"; it is not called from main() until it is built, and then after
# `the_dry_run_shows_two_plans(bridge)`. A developer fills its body to the statements in its doc comment and changes no word of them or
# of the fixtures here: a statement that cannot be filled as written comes back to the architect.
#
# What the seat's `trial` answers from interface 60 on, in place of its one line "What it needs and has ...: ...": a line that opens
# "When it could go: ", then one that opens "What it needs and lacks: ", then, unless it would be empty, one that opens "What it needs
# and has, as your staff worked it in world ". The fixtures below are answers' `text`, each cut to the lines that matter here.

_WHEN_READY = "When it could go: tried from the morning of day 1; it waits for nothing; the day expected ashore is day 4."
_LACKS_COUNT = "What it needs and lacks: a count of the enemy at (4,0) is asked for, and the one held is 200 men, told on day 0, which does not meet it."
_HAS_MEN = "What it needs and has, as your staff worked it in world 1 at the end of day 1: men wanted 400, to hand 600. Its tasks: ready a landing at (4,0) by task_force:1 \"Placeholder transport force 1\"."
_WHEN_NO_DAY = "When it could go: tried from the morning of day 1; it waits for nothing; no day ashore can yet be given."
_LACKS_NOTHING = "What it needs and lacks: nothing the plan order asks for."
_HAS_TASKS = "What it needs and has, as your staff worked it in world 1 at the end of day 1, its tasks: hold base:1 \"Lunga\"."
_WHEN_WAITS = "When it could go: tried from the morning of day 1; it waits for day 4, which you set it not to go before, your intent 2; no day ashore can yet be given."
_WHEN_WAITS_CUT = "When it could go: tried from the morning of day 1; it waits for day 4, which you set it not to go before, your intent 2."
_LACKS_WAITS = "What it needs and lacks: day 4, which you set it not to go before; your intent 2."
_WHEN_NO_DAY_CUT = "When it could go: tried from the morning of day 1; it waits for nothing."


def _lines_answer(*lines):
    return {"kind": "trial", "estimate": 1, "first_day": 1, "text": [
        "Tried: intent 1, take the place at (4,0), as it would go from the morning of day 1, with what you have handed in for that morning, in 4 worlds of 8 days each (the size small).",
        "How it went, over 4 worlds played: met and kept in 2 of 4 worlds (worlds 1 and 3), the earliest day 4, the middle day 4 and the latest day 4; met and lost again in none of the 4 worlds; not met by day 8 in 2 of 4 worlds (worlds 2 and 4).",
        *lines,
        "Your side has no other plan to weigh."]}


# A landing ready to go that lacks a count; an order that lacks nothing and waits for nothing; a landing that waits and has nothing,
# so that its third line is left out; an order that lacks a count, waits for nothing and has no day ashore to give; an answer that
# waits and whose line of what is lacking says nothing is (no trial is known to answer so: rule 2 names each thing waited for among
# what is lacking); and an answer in the old words.
LINES_LACKS_A_COUNT = _lines_answer(_WHEN_READY, _LACKS_COUNT, _HAS_MEN)
LINES_LACKS_NOTHING = _lines_answer(_WHEN_NO_DAY, _LACKS_NOTHING, _HAS_TASKS)
LINES_WAITS = _lines_answer(_WHEN_WAITS, _LACKS_WAITS)
LINES_NO_DAY_LACKS_A_COUNT = _lines_answer(_WHEN_NO_DAY, _LACKS_COUNT, _HAS_TASKS)
LINES_WAITS_LACKS_NOTHING = _lines_answer(_WHEN_WAITS, _LACKS_NOTHING, _HAS_TASKS)
LINES_OLD_WORDS = _lines_answer("What it needs and has, as your staff worked it in world 1 at the end of day 1: it waits for nothing; no day ashore can yet be given. Its tasks: hold base:1 \"Lunga\".")
TRIED_A_TAKE = "intent 1, take the place at (4,0)"
TRIED_A_HOLD = "intent 1, hold base:1 \"Lunga\""


def textOf_python(lines, start):
    """The page's `textOf` in Python: the lines that open with `start`."""
    return [t for t in lines if t.startswith(start)]


def the_dry_run_says_what_is_lacking(bridge):
    """Decision 0243, rule 6: what stands under which heading of the dry run's sheet, now that the estimate gives when it could go,
    what it lacks and what it has on lines of their own. The designer's answers of Nov 28, 2026: the sheet's one heading, WHAT IT
    WAITS FOR, becomes three, each over its own line, in this order: WHEN IT COULD GO, WHAT IT LACKS, WHAT IT HAS (they overturned
    the architect's ruling that kept the one, and then his placing of what is had under WHAT IT LACKS). WHAT IT HAS shows only
    where the answer has a line of what is had, and only while the section shows. The rest is the architect's, settled on them:

    - **The section** is the three headings together. It shows where the order lacks something or waits for something: where the
      line of what is lacking is not exactly "What it needs and lacks: nothing the plan order asks for.", or the line of when does
      not hold "it waits for nothing". Otherwise no heading shows, whatever the order has. An answer with no line of when shows
      none.
    - **WHEN IT COULD GO** shows wherever the section shows, and holds the line of when, alone. It shows though the order waits
      for nothing: "it waits for nothing" then stands under it, beside a thing lacking under the next heading.
    - **WHAT IT LACKS** shows where the section shows and the line of what is lacking is there and is not exactly the line that
      says nothing is. It holds that line, alone. Where its line says nothing is lacking it does not show, though WHAT IT HAS
      shows after it: a heading shows only where its line has something to give.
    - **WHAT IT HAS** shows where the section shows and the answer has a line of what is had. It holds that line, alone. What is
      had so never makes the section show: for an order that lacks nothing and waits for nothing it is not shown, as before.
    - The three stand in that order where WHAT IT WAITS FOR stood: before WHAT WE TOOK THE ENEMY TO HAVE.
    Before this the sheet showed its one line only where the order waited for something, so an order that lacked a count and
    waited for nothing showed nothing of it. That stays mended whatever else changes: a count asked and not met is always shown,
    under WHAT IT LACKS (L1, L5).

    The page's new pure function `needsLines(j, tried)`, cut from its text and run in node. `j` is an answer of `trial` (not a
    window's); `tried` is what the sheet already takes for the thing tried (the words of the line "Tried: ..." after its opening).
    It gives an object of exactly three keys, `when`, `lacks` and `has`, each the list of the lines of `j.text` that stand under that
    heading, as they are in the answer, before `dryWords`; a heading whose list is empty is not shown:
    L1. `needsLines(LINES_LACKS_A_COUNT, TRIED_A_TAKE)` is exactly {"when": [_WHEN_READY], "lacks": [_LACKS_COUNT], "has":
        [_HAS_MEN]}: something is lacking, so the three headings show though the order waits for nothing.
    L2. `needsLines(LINES_LACKS_NOTHING, TRIED_A_HOLD)` and `needsLines(LINES_LACKS_NOTHING, TRIED_A_TAKE)` are both exactly
        {"when": [], "lacks": [], "has": []}: the line of what is lacking is exactly "What it needs and lacks: nothing the plan
        order asks for." and the line of when holds "it waits for nothing", so no heading is shown, though the answer has a line
        of what is had.
    L3. `needsLines(LINES_WAITS, TRIED_A_TAKE)` is exactly {"when": [_WHEN_WAITS], "lacks": [_LACKS_WAITS], "has": []}: the
        answer has no line of what is had, so WHAT IT HAS is not shown and nothing is put in its place.
    L4. `needsLines(LINES_WAITS, TRIED_A_HOLD)` is exactly {"when": [_WHEN_WAITS_CUT], "lacks": [_LACKS_WAITS], "has": []}: where
        `tried` does not match the page's test of today, /take|land/i, the words "; no day ashore can yet be given" are taken out of the
        line of when, as they were taken out of the one line, and nothing else of any line is changed. (That test is the page's
        as it stands and is not this change's to mend: it takes "control island" for a landing.)
    L5. `needsLines(LINES_NO_DAY_LACKS_A_COUNT, TRIED_A_HOLD)` is exactly {"when": [_WHEN_NO_DAY_CUT], "lacks": [_LACKS_COUNT],
        "has": [_HAS_TASKS]}, and with TRIED_A_TAKE exactly {"when": [_WHEN_NO_DAY], "lacks": [_LACKS_COUNT], "has":
        [_HAS_TASKS]}. This is the fault the record mends: the order waits for nothing, and the count not met is shown.
    L6. `needsLines` of an answer with no line of when is exactly {"when": [], "lacks": [], "has": []}: of LINES_OLD_WORDS (an answer in the
        words of interface 58, which no seat of this build is given), of {"text": []} and of {}.
    L6a. `needsLines(LINES_WAITS_LACKS_NOTHING, TRIED_A_TAKE)` is exactly {"when": [_WHEN_WAITS], "lacks": [], "has":
        [_HAS_TASKS]}: the section shows, for the order waits; WHAT IT LACKS does not, for its line says nothing is lacking; and
        WHAT IT HAS shows after WHEN IT COULD GO.
    L7. With a line added to LINES_WAITS's `text`, after its line of what is lacking, that begins "What it needs to know", what
        `needsLines` gives is as L3: a line is taken by one of the three openings above, whole, and by nothing shorter.

    In the page's text:
    L8. The body of `readEstimate` calls `needsLines(j, tried)` once and writes the three headings from what it gives, by
        `underneath(doc, 'WHEN IT COULD GO', `, then `underneath(doc, 'WHAT IT LACKS', `, then
        `underneath(doc, 'WHAT IT HAS', `, in that order and all before
        `underneath(doc, 'WHAT WE TOOK THE ENEMY TO HAVE', `; it holds the words "What it needs" nowhere. The page holds "WHAT IT
        WAITS FOR" nowhere, and of its code each of 'WHEN IT COULD GO', 'WHAT IT LACKS' and 'WHAT IT HAS' once (a comment may say them). The page
        holds "it waits for nothing" in the body of `needsLines` and, of its code, nowhere else (a comment may say it).
    L9. In `staffBrief` every line `needsLines` could give is marked as used whether or not a heading shows it, so that none of
        the three is ever a numbered paragraph of THE STAFF'S REPORT or a line of STAFF NOTES: its body holds no "line('What it
        needs')", and does name each of "When it could go" and "What it needs" in a call that marks every line of that opening
        (`textOf(j, ...).forEach(function (t) { used[t] = true; })`, as it marks 'Asked at' today).
    L10. The sheet of a window is not changed: 'DAY N IN FULL' and THE STAFF'S OWN WORDS give the lines of `text` as they are,
        the new ones among them, and `needsLines` is not called for a window.

    Through the bridge, on the 39 days, the person Allied against the engine:
    L11. `trial` of the preview of {"command": "set_intent", "intent_kind": "control_island", "island": 3} at the size small is
        answered with `version` 60. Its `text` holds exactly one line that opens "When it could go: ", straight after it exactly
        one that opens "What it needs and lacks: ", and at most one that opens "What it needs and has, as your staff worked it in
        world ", which where it is there comes straight after that. They come after the line that begins "What the trial's enemy
        lost" and before any line that begins "Beside it", "Your" or "What was assumed". No line of it holds "nothing the plan
        order gives". `needsLines` of that answer, run in node, is either {"when": [], "lacks": [], "has": []}, or its `when`
        is the line of when alone (whole, or cut as L4 says where the thing tried does not match the page's test), its `lacks` is
        [] or the line of what is lacking alone, and its `has` is the line of what is had alone where the answer has one and []
        where it has none. The game is put away.
    No word of a real trial's lines is an expected value here: the developer reports them, as the page shows them under WHEN IT
    COULD GO, WHAT IT LACKS and WHAT IT HAS, to the architect."""
    import copy
    import re
    print("-- the dry run says what is lacking: needsLines in node on the architect's answers, and on a real trial", flush=True)
    text = page_text()
    code = cut_function(text, "  function textOf(j, start)") + "\n" + cut_function(text, "  function needsLines(j, tried) {") + """
function main(x) { return x.map(function (c) { return needsLines(c.j, c.tried); }); }
"""
    def shown(*cases):
        return run_in_node(code, [{"j": j, "tried": t} for j, t in cases])
    def three(when, lacks, has):
        return {"when": when, "lacks": lacks, "has": has}
    nothing_shown = three([], [], [])
    with_a_line = copy.deepcopy(LINES_WAITS)
    with_a_line["text"].insert(with_a_line["text"].index(_LACKS_WAITS) + 1, "What it needs to know: the enemy's men at (4,0).")
    got = shown((LINES_LACKS_A_COUNT, TRIED_A_TAKE), (LINES_LACKS_NOTHING, TRIED_A_HOLD), (LINES_LACKS_NOTHING, TRIED_A_TAKE),
                (LINES_WAITS, TRIED_A_TAKE), (LINES_WAITS, TRIED_A_HOLD), (LINES_NO_DAY_LACKS_A_COUNT, TRIED_A_HOLD), (LINES_NO_DAY_LACKS_A_COUNT, TRIED_A_TAKE),
                (LINES_OLD_WORDS, TRIED_A_TAKE), ({"text": []}, TRIED_A_TAKE), ({}, TRIED_A_TAKE), (LINES_WAITS_LACKS_NOTHING, TRIED_A_TAKE), (with_a_line, TRIED_A_TAKE))
    check(got[0] == three([_WHEN_READY], [_LACKS_COUNT], [_HAS_MEN]),
          f"L1: a landing that lacks a count and waits for nothing shows the three headings, each over its own line ({got[0]})")
    check(got[1] == nothing_shown and got[2] == nothing_shown,
          f"L2: an order that lacks nothing and waits for nothing shows no heading, though the answer has a line of what is had ({got[1]}, {got[2]})")
    check(got[3] == three([_WHEN_WAITS], [_LACKS_WAITS], []),
          f"L3: an order that waits and has nothing shows WHEN IT COULD GO and WHAT IT LACKS and no WHAT IT HAS ({got[3]})")
    check(got[4] == three([_WHEN_WAITS_CUT], [_LACKS_WAITS], []),
          f"L4: where the thing tried is not a take or a landing the words about the day ashore are taken out of the line of when ({got[4]})")
    check(got[5] == three([_WHEN_NO_DAY_CUT], [_LACKS_COUNT], [_HAS_TASKS]) and got[6] == three([_WHEN_NO_DAY], [_LACKS_COUNT], [_HAS_TASKS]),
          f"L5: a count asked and not met is shown though the order waits for nothing ({got[5]}, {got[6]})")
    check(got[7] == nothing_shown and got[8] == nothing_shown and got[9] == nothing_shown,
          f"L6: an answer with no line of when shows no heading: the old words, an empty text and an empty answer ({got[7]}, {got[8]}, {got[9]})")
    check(got[10] == three([_WHEN_WAITS], [], [_HAS_TASKS]),
          f"L6a: an order that waits and lacks nothing shows WHEN IT COULD GO and WHAT IT HAS, and not WHAT IT LACKS ({got[10]})")
    check(got[11] == got[3], f"L7: a line that begins What it needs to know is taken by none of the three openings ({got[11]})")

    # L8 to L10, in the page's text. A comment may say the words; the code may not say them twice.
    code_only = "\n".join(line for line in text.split("\n") if not line.strip().startswith("//"))
    read = cut_function(text, "  function readEstimate(")
    needs_body = cut_function(text, "  function needsLines(j, tried) {")
    at = [read.find(f"underneath(doc, '{h}', ") for h in ("WHEN IT COULD GO", "WHAT IT LACKS", "WHAT IT HAS", "WHAT WE TOOK THE ENEMY TO HAVE")]
    check(read.count("needsLines(j, tried)") == 1 and all(i >= 0 for i in at) and at == sorted(at) and "What it needs" not in read and "WHAT IT WAITS FOR" not in text
          and all(code_only.count(f"'{h}'") == 1 for h in ("WHEN IT COULD GO", "WHAT IT LACKS", "WHAT IT HAS")),
          "L8: readEstimate calls needsLines once and writes WHEN IT COULD GO, WHAT IT LACKS and WHAT IT HAS in that order before WHAT WE TOOK THE ENEMY TO HAVE; WHAT IT WAITS FOR is gone and each new heading is in the code once")
    check("it waits for nothing" in needs_body and code_only.count("it waits for nothing") == needs_body.count("it waits for nothing"),
          "L8: the page holds it waits for nothing in the body of needsLines and, of its code, nowhere else")
    brief = cut_function(text, "  function staffBrief(doc, j, a, tried) {")
    marks = lambda start: re.search(r"textOf\(j, '" + re.escape(start) + r"'\)\.forEach\(function \(t\) \{ used\[t\] = true; \}\)", brief) is not None
    check("line('What it needs')" not in brief and marks("When it could go") and marks("What it needs"),
          "L9: staffBrief marks every line that opens When it could go and every one that opens What it needs as used, and does not read one as line('What it needs')")
    window_branch = read[read.index("} else {\n      var t = el('table')"):]
    check(code_only.count("needsLines(") == 2 and "needsLines(" not in window_branch,
          "L10: needsLines is defined once and called once, for a trial's sheet and not for a window's")

    # L11, through the bridge, on the 39 days.
    check(begin(bridge, "guadalcanal-39-days", "person", "engine") == {"ok": True}, "begun: the person Allied against the engine")
    person = Person(bridge.table)
    drafted = person.call("preview", {"command": "set_intent", "intent_kind": "control_island", "island": 3})["ok"]
    real = person.call("trial", {"preview": drafted["preview"], "size": "small"})["ok"]
    lines = real["text"]
    opens = lambda start: [i for i, t in enumerate(lines) if t.startswith(start)]
    when_at, lacks_at, has_at = opens("When it could go: "), opens("What it needs and lacks: "), opens("What it needs and has, as your staff worked it in world ")
    enemy_at = opens("What the trial's enemy lost")
    later = [i for i, t in enumerate(lines) if t.startswith(("Beside it", "Your", "What was assumed"))]
    in_place = (len(when_at) == 1 and len(lacks_at) == 1 and len(has_at) <= 1 and lacks_at[0] == when_at[0] + 1 and (not has_at or has_at[0] == lacks_at[0] + 1)
                and len(enemy_at) == 1 and enemy_at[0] < when_at[0] and all(i > (has_at or lacks_at)[0] for i in later))
    check(real.get("version") == 60 and in_place and not any("nothing the plan order gives" in t for t in lines),
          f"L11: the real trial is answered with version 60 and its lines stand in their place: one of when, straight after it one of what is lacking, at most one of what is had ({real.get('version')}, {when_at}, {lacks_at}, {has_at})")
    tried_words = (textOf_python(lines, "Tried")[0] if textOf_python(lines, "Tried") else "")
    tried_words = re.sub(r"^Tried[^:]*: ", "", tried_words).split(", as it would go")[0].split(", the whole order")[0]
    seen = shown((real, tried_words))[0]
    when_line, lacks_line = lines[when_at[0]], lines[lacks_at[0]]
    has_line = lines[has_at[0]] if has_at else None
    nothing = "What it needs and lacks: nothing the plan order asks for."
    when_ok = seen["when"] in ([when_line], [when_line.replace("; no day ashore can yet be given", "")])
    check(seen == nothing_shown or (when_ok and seen["lacks"] in ([], [lacks_line]) and seen["has"] == ([has_line] if has_line else [])
                                    and (seen["lacks"] == [lacks_line]) == (lacks_line != nothing)),
          f"L11: needsLines of the real answer gives the line of when alone, the line of what is lacking alone where something is, and the line of what is had alone where there is one ({seen})")
    print("   the real trial's lines, as the answer gives them:", flush=True)
    for line in (when_line, lacks_line, has_line):
        print("     " + str(line), flush=True)
    print(f"   under the headings (tried: {tried_words!r}): WHEN IT COULD GO {seen['when']}; WHAT IT LACKS {seen['lacks']}; WHAT IT HAS {seen['has']}", flush=True)
    check(post(bridge.table + "/new") == {"ok": True}, "the game is put away")


# ---- A ship in port named where an order names her (a mend to SIGNED and THE ORDERS; class 2). The statements are the architect's,
# written on Nov 28, 2026, before the code, with docs/decisions/as-built/0237-the-first-three-rungs.md, "SIGNED and THE ORDERS name
# a ship in port (Nov 28, 2026)", which has the cause, the plan and the brief. The function is empty and fails "not built"; it is not
# called from main() until it is built, and then after `rung_three_played_five_ways`. An expected value below that the build cannot
# meet goes back to the architect: it is not changed to pass.


def a_ship_in_port_is_named(bridge):
    """A ship an order's limits name is said by her name under SIGNED and in THE ORDERS, wherever she lies. Found by the architect on
    pull request 790: a supply order signed from the page read "Ships and forces: ship", because a ship lying in port in no force is
    in no answer of `list_forces`, the name the order paper learned for her is dropped when `refresh` builds `M.names` again, and `nm`
    then has only the kind of her handle to say. `queued` and `command_state` give a ship by her number alone.

    The mend reads the seat's own tools and nothing else: `get_entity` of the ship, which the seat may ask of any ship of its own.

    Which ships the page must be able to name, by a new pure function of the page, cut from its text and run in node:
    N1. `shipsNamed(state, queue)`, where `state` is the answer of `command_state` and `queue` what the page keeps of `queued` (an
        object with `entries`), gives the handles "ship:N" of every ship a limit names: in `state.intents`, each intent's
        `limits.forces.ships`, its `limits.protected` and its `limits_read_up.forces.ships`; in `queue.entries`, the `ships` of each
        command of the kind `set_limit` whose `limit` is "forces" or "protected". Each handle once, in the order of the numbers. With
          state = {intents: [{number: 1, limits: {forces: {ships: [4, 2], task_forces: [3], source: {handle: 'base:1', name:
                   'Saltmere'}}, protected: [7]}, limits_read_up: {forces: {ships: [4, 2]}}},
                   {number: 2, limits: {forces: null, protected: []}, limits_read_up: {forces: {ships: [11]}}}, {number: 3}]}
          queue = {entries: [{what: 'command', command: {kind: 'set_intent', base: 2, intent: 5}},
                   {what: 'command', command: {kind: 'set_limit', intent: 5, limit: 'forces', ships: [1, 4], task_forces: [6], source: 1}},
                   {what: 'command', command: {kind: 'set_limit', intent: 5, limit: 'protected', ships: [9]}},
                   {what: 'command', command: {kind: 'set_limit', intent: 5, limit: 'risk', risk: 'press'}},
                   {what: 'order', order: {kind: 'form_task_force', ships: [20]}}]}
        shipsNamed(state, queue) is ['ship:1', 'ship:2', 'ship:4', 'ship:7', 'ship:9', 'ship:11']; shipsNamed(state, null) is
        ['ship:2', 'ship:4', 'ship:7', 'ship:11']; shipsNamed(null, queue) is ['ship:1', 'ship:4', 'ship:9']; shipsNamed(null, null)
        and shipsNamed({intents: []}, {entries: []}) are []. The ships of an order to form a force are not among them (ship:20): that
        line says a count and no name. A task force, a base, an air group, a land unit and a boat are not asked for: every list the
        page already reads names them.

    How the page learns them, by a new function of the page, cut from its text and run in node with `api` and `SHIP_NAMES` stood in:
    N2. `learnNamed(state, queue)` gives a promise that is always kept, never broken. It asks `get_entity` with {handle: h}, once,
        for each handle of `shipsNamed(state, queue)` that `SHIP_NAMES` does not hold, and for no other; where the answer has
        `entity.ship.name` it keeps `cleanName` of it in `SHIP_NAMES` under the handle; a call that is refused, an answer with no
        `entity` and an entity with no name keep nothing. With the state and the queue of N1, `SHIP_NAMES` starting as {'ship:2':
        'Kestrel'}, and an `api` that answers ship:1 with {entity: {ship: {handle: 'ship:1', name: 'Merrowdale'}}}, ship:4 with
        {entity: {ship: {handle: 'ship:4', name: 'Placeholder tender'}}}, ship:7 by a promise broken, ship:9 with {kind: 'not_known'}
        and ship:11 with {entity: {ship: {handle: 'ship:11'}}}: the calls made, sorted by the ship's number, are `get_entity` of
        ship:1, ship:4, ship:7, ship:9 and ship:11, five and no more, each with exactly {handle: h}; and `SHIP_NAMES` is then exactly
        {'ship:1': 'Merrowdale', 'ship:2': 'Kestrel', 'ship:4': 'Tender'}. Called a second time with the same, it asks for ship:7,
        ship:9 and ship:11 alone, and `SHIP_NAMES` is as it was.
    N3. `nm` is not changed: with `M.names` holding no name for her, nm('ship:9') is "ship", as before. A name that could not be read
        is said as it was; the mend is that it can be read.

    In the page's text:
    N4. `refresh` calls `learnNamed` with the command state and the queue it has just read (the answers it keeps as `M.state` and
        `M.queue`) and waits for its promise before it builds `M.names` again; `M.names` is built from `SHIP_NAMES` there as it is
        today. No other caller is needed: SIGNED, THE ORDERS and a plan's paper are all drawn after `refresh`.
        `PAGE_LOAD_CALLS` is unchanged: a page with no ship named in a limit asks nothing more than it did.

    Through the bridge, in a game of rung 1 (`RUNG_ONE`, a person Allied against the engine) before any day is fought:
    N5. The facts the mend rests on. `list_forces` has no task force. `get_entity` of "ship:1" gives an entity whose `ship` is
        {handle "ship:1", name "Merrowdale"} and whose `task_force` is null. With `rung_one_order(2, 5)` previewed and approved,
        `queued` has two entries, and the command of the second is exactly {intent 1, kind "set_limit", limit "forces", ships [1],
        source 1, task_forces []}: the ship is given by her number and nothing in the answer holds her name.
    N6. SIGNED. The page's `signedLine`, `shipsNamed`, `learnNamed` and its limits model, cut from its text and run in node, with
        `M.bases` holding base:1 "Saltmere" and base:2 "Thornwick", `M.queue` holding the entries of N5's `queued` as the bridge gave
        them, `SHIP_NAMES` empty, and an `api` that answers `get_entity` of "ship:1" with what the bridge answered in N5 and breaks
        its promise for anything else. Before `learnNamed`, with `M.names` as {'base:1': 'Saltmere', 'base:2': 'Thornwick'}, the
        text of `signedLine` of the first entry is "Order: Keep Thornwick supplied · Ships and forces: ship · Supplied from:
        Saltmere" (the defect, as `main` has it). After `learnNamed(null, M.queue)` is kept, with every entry of `SHIP_NAMES` put
        into `M.names` as `refresh` does, it is exactly
            "Order: Keep Thornwick supplied · Ships and forces: Merrowdale · Supplied from: Saltmere"
        and `api` was called once, with `get_entity` and {handle: 'ship:1'}.
    N7. THE ORDERS, the order in force. Leave to launch given (`set_leave` with {leave "launch", given true}) and one day run
        (`run` with {days 1, stop_on []}): `queued` has no entry, `list_forces` still has no task force, and `command_state` has one
        intent, number 1, of the kind "keep_supplied", whose `limits.forces.ships` is [1] and whose `limits.protected` is []. In
        node as in N6, `SHIP_NAMES` empty again, with that `command_state` as the state and a queue of no entries: after
        `learnNamed` is kept and `M.names` is built as in N6, `limitsLine('keep_supplied', limFromState(intent.limits))`, which is
        what THE ORDERS says under the order, is exactly
            "Ships and forces: Merrowdale · Supplied from: Saltmere"
        and `api` was called once, with `get_entity` and {handle: 'ship:1'}.
    N8. The game is put away.

    Rung 3's supply order (ship 4 from Saltmere's port, twelve days in) rests on the same two functions and is not played here.

    `run_in_node` prints what `main` gives; for N2, N6 and N7 `main` gives a promise. The one line `run_in_node` writes after the code
    may be changed to wait for what `main` gives before it prints, so long as every check that stands gives what it gave."""
    import re
    print("-- a ship in port named", flush=True)
    text = page_text()
    # N4, in the page's text
    refresh = cut_function(text, "  function refresh() {")
    check("learnNamed(a[3], a[5])" in refresh and refresh.index("learnNamed(") < refresh.index("M.names = {}")
          and refresh.index("Object.keys(SHIP_NAMES).forEach(function (h) { M.names[h] = SHIP_NAMES[h]; });") > refresh.index("M.names = {}")
          and "learnNamed(" in refresh.split("M.forces = a[0]")[0],
          "N4: refresh asks learnNamed of the command state and the queue it has read, and waits for it before it builds M.names from SHIP_NAMES")
    # N1
    helpers = "".join(cut_function(text, f"  function {h}(") + "\n" for h in ("cleanName", "num", "shipsNamed", "learnNamed"))
    state = {"intents": [{"number": 1, "limits": {"forces": {"ships": [4, 2], "task_forces": [3], "source": {"handle": "base:1", "name": "Saltmere"}}, "protected": [7]}, "limits_read_up": {"forces": {"ships": [4, 2]}}},
                         {"number": 2, "limits": {"forces": None, "protected": []}, "limits_read_up": {"forces": {"ships": [11]}}}, {"number": 3}]}
    queue = {"entries": [{"what": "command", "command": {"kind": "set_intent", "base": 2, "intent": 5}},
                         {"what": "command", "command": {"kind": "set_limit", "intent": 5, "limit": "forces", "ships": [1, 4], "task_forces": [6], "source": 1}},
                         {"what": "command", "command": {"kind": "set_limit", "intent": 5, "limit": "protected", "ships": [9]}},
                         {"what": "command", "command": {"kind": "set_limit", "intent": 5, "limit": "risk", "risk": "press"}},
                         {"what": "order", "order": {"kind": "form_task_force", "ships": [20]}}]}
    code = helpers + r"""
var SHIP_NAMES = {}; var calls = [], answers = {};
function api(tool, args) { calls.push([tool, args]); var a = answers[args.handle]; if (a === 'broken') return Promise.reject(new Error('refused')); return Promise.resolve(a); }
function main(x) {
  var named = [shipsNamed(x.state, x.queue), shipsNamed(x.state, null), shipsNamed(null, x.queue), shipsNamed(null, null), shipsNamed({ intents: [] }, { entries: [] })];
  SHIP_NAMES = { 'ship:2': 'Kestrel' };
  answers = { 'ship:1': { entity: { ship: { handle: 'ship:1', name: 'Merrowdale' } } }, 'ship:4': { entity: { ship: { handle: 'ship:4', name: 'Placeholder tender' } } }, 'ship:7': 'broken', 'ship:9': { kind: 'not_known' }, 'ship:11': { entity: { ship: { handle: 'ship:11' } } } };
  var first = learnNamed(x.state, x.queue);
  var kept = first && typeof first.then === 'function';
  return first.then(function () {
    var one = calls.slice(), names = JSON.parse(JSON.stringify(SHIP_NAMES)); calls = [];
    return learnNamed(x.state, x.queue).then(function () { return { named: named, kept: kept, one: one, names: names, two: calls, again: SHIP_NAMES }; });
  });
}"""
    got = run_in_node(code, [{"state": state, "queue": queue}][0])
    sort_calls = lambda c: sorted(c, key=lambda k: int(k[1]["handle"].split(":")[1]))
    check(got["named"] == [["ship:1", "ship:2", "ship:4", "ship:7", "ship:9", "ship:11"], ["ship:2", "ship:4", "ship:7", "ship:11"], ["ship:1", "ship:4", "ship:9"], [], []],
          f"N1: shipsNamed gives each ship a limit names once, in the order of the numbers, and not a ship of an order to form a force ({got['named']})")
    check(got["kept"] is True and sort_calls(got["one"]) == [["get_entity", {"handle": h}] for h in ("ship:1", "ship:4", "ship:7", "ship:9", "ship:11")]
          and got["names"] == {"ship:1": "Merrowdale", "ship:2": "Kestrel", "ship:4": "Tender"},
          f"N2: learnNamed gives a promise kept, asks get_entity once for each ship not held (five) and keeps the names it can read ({got['one']}, {got['names']})")
    check(sort_calls(got["two"]) == [["get_entity", {"handle": h}] for h in ("ship:7", "ship:9", "ship:11")] and got["again"] == got["names"],
          f"N2: called a second time it asks for ship:7, ship:9 and ship:11 alone, and SHIP_NAMES is as it was ({got['two']})")
    nm_text = cut_function(text, "  function nm(h) {")
    check(nm_text == "  function nm(h) { var n = M.names[h]; return n ? cleanName(n) : String(h).split(':')[0].replace(/_/g, ' '); }" and "learnNamed" not in nm_text,
          "N3: nm is as it was; with no name in M.names nm('ship:9') is \"ship\"")
    said = run_in_node("".join(cut_function(text, "  function " + h + "(") + "\n" for h in ("cleanName", "num", "nm")) + "function main() { return nm('ship:9'); }", None)
    check(said == "ship", f"N3: a name that could not be read is said as it was ({said})")
    # N5
    check(begin(bridge, RUNG_ONE, "person", "engine") == {"ok": True}, "begun: rung 1")
    person = Person(bridge.table)
    forces = person.call("list_forces")["ok"]
    entity = person.call("get_entity", {"handle": "ship:1"})["ok"]["entity"]
    check(forces["task_forces"] == [] and entity["ship"]["handle"] == "ship:1" and entity["ship"]["name"] == "Merrowdale" and entity["task_force"] is None,
          f"N5: before any day list_forces has no task force, and ship:1 is Merrowdale with no task force ({forces['task_forces']}, {entity['ship']}, {entity['task_force']})")
    shown = person.call("preview", rung_one_order(2, 5))["ok"]
    approved = person.call("approve", {"preview": shown["preview"]})["ok"]
    entries = person.call("queued")["ok"]["entries"]
    check(shown["valid"] is True and approved["status"] == "queued" and len(entries) == 2
          and entries[1]["command"] == {"intent": 1, "kind": "set_limit", "limit": "forces", "ships": [1], "source": 1, "task_forces": []},
          f"N5: the supply order is queued as two entries, the second giving the ship by her number alone ({entries[1]['command'] if len(entries) > 1 else entries})")
    # N6 and N7, in node
    code = "".join(cut_function(text, f"  function {h}(") + "\n" for h in ("cleanName", "num", "hexDist", "nm", "unitNo", "nameText", "sayIntent", "signedWith", "signedOwnLimits", "signedPlanWords", "signedLine", "shipsNamed", "learnNamed")) \
        + re.search(r"^  var WORD = \{.*?\};$", text, re.M).group(0) + "\n" + text[text.index("  var LIMITS_OFFERED"):text.index("  // ---- end of the written plan model ----")] + r"""
const config = { islands: [] }; let hexRaw = false;
function baseByNumber(n) { return M.bases.filter(b => num(b.base.handle) === n)[0] || null; }
function rich(tag, cls, w) { return el(tag, cls, w); } function placeLink() { return el('span', '', '?'); } function refTo() { return el('span', '', '?'); } function plainWords(t) { return t; }
function landingCap(h) { return 'Landing'; } function orderWordsOf() { return ''; } function orderFound() { return null; }
var SHIP_NAMES = {}, calls = [], hexes = [];
function api(tool, args) { calls.push([tool, args]); if (tool === 'get_entity' && args.handle === 'ship:1') return Promise.resolve(X.entity); return Promise.reject(new Error('no')); }
function build() { M.names = { 'base:1': 'Saltmere', 'base:2': 'Thornwick' }; Object.keys(SHIP_NAMES).forEach(function (h) { M.names[h] = SHIP_NAMES[h]; }); }
var X = null;
function main(x) {
  X = x; M.bases = [{ base: { handle: 'base:1', name: 'Saltmere' } }, { base: { handle: 'base:2', name: 'Thornwick' } }];
  M.queue = { entries: x.entries }; M.state = { intents: [] }; SHIP_NAMES = {}; build();
  var before = signedLine(x.entries[0]).textContent;
  return learnNamed(null, M.queue).then(function () {
    build(); var after = signedLine(x.entries[0]).textContent, used = calls.slice(); calls = []; SHIP_NAMES = {}; build();
    return learnNamed(x.state, { entries: [] }).then(function () {
      build(); var intent = x.state.intents[0];
      return { before: before, after: after, used: used, orders: limitsLine('keep_supplied', limFromState(intent.limits)), used2: calls };
    });
  });
}"""
    one = run_in_node(code, {"entries": entries, "entity": {"entity": entity}, "state": {"intents": [{"number": 1, "kind": "keep_supplied", "limits": {"forces": {"ships": [1], "task_forces": [], "source": {"handle": "base:1", "name": "Saltmere"}}, "protected": []}}]}})
    check(one["before"] == "Order: Keep Thornwick supplied \u00b7 Ships and forces: ship \u00b7 Supplied from: Saltmere", f"N6: before learnNamed SIGNED says the defect as main has it ({one['before']})")
    check(one["after"] == "Order: Keep Thornwick supplied \u00b7 Ships and forces: Merrowdale \u00b7 Supplied from: Saltmere" and one["used"] == [["get_entity", {"handle": "ship:1"}]],
          f"N6: after learnNamed SIGNED says \"Ships and forces: Merrowdale\", with one get_entity of ship:1 ({one['after']}, {one['used']})")
    # N7
    check(person.call("set_leave", {"leave": "launch", "given": True})["ok"]["status"] == "queued", "N7: leave to launch is given")
    person.call("run", {"days": 1, "stop_on": []})
    queued = person.call("queued")["ok"]["entries"]
    forces = person.call("list_forces")["ok"]["task_forces"]
    state_now = person.call("command_state")["ok"]
    intents = state_now["intents"]
    check(queued == [] and forces == [] and len(intents) == 1 and intents[0]["number"] == 1 and intents[0]["kind"] == "keep_supplied"
          and intents[0]["limits"]["forces"]["ships"] == [1] and intents[0]["limits"]["protected"] == [],
          f"N7: after one day the queue is empty, there is still no task force, and the order in force names ship 1 ({queued}, {forces}, {[i['limits'] for i in intents]})")
    two = run_in_node(code, {"entries": entries, "entity": {"entity": entity}, "state": state_now})
    check(two["orders"] == "Ships and forces: Merrowdale \u00b7 Supplied from: Saltmere" and two["used2"] == [["get_entity", {"handle": "ship:1"}]],
          f"N7: THE ORDERS says \"Ships and forces: Merrowdale \u00b7 Supplied from: Saltmere\", with one get_entity of ship:1 ({two['orders']}, {two['used2']})")
    check(post(bridge.table + "/new") == {"ok": True}, "N8: the game is put away")


# ---- Rung 2 on the table (decision 0237). The statements are the architect's, written before the code with
# docs/decisions/as-built/0237-the-first-three-rungs.md, "Rung 2 on the table, as planned", which has the entry and the directive in
# full. Neither of the two is called from main() until it is built. An expected value below that the build cannot meet goes back to
# the architect: it is not changed to pass. The page needs no change for this rung: if a statement seems to ask for one, stop and ask.

RUNG_TWO = "ladder-2-two-mouths"
RUNG_TWO_MISSION = {"measure": "every_night_fed", "last_day": 8,
                    "places": [{"q": 5, "r": 0, "name": "Thornwick"}, {"q": 0, "r": 14, "name": "Dunmarrow"}],
                    "look": [{"q": 0, "r": 0}, {"q": 5, "r": 0}, {"q": 0, "r": 17}]}
RUNG_TWO_MISSION_WORDS = ("Keep both garrisons fed. Every man at Thornwick and at Dunmarrow is to be fed every night to the end of day 8. Thornwick holds "
                          "five days of food and Dunmarrow three. The freighter Halberry carries all that either place can need and is slow; the fast "
                          "transport Merrowdale is quick and small, and carries fifteen days of Dunmarrow's food or six of Thornwick's. Saltmere has "
                          "stock to spare and both ships have the fuel they need.")
RUNG_TWO_LEAVE_WORDS = ("Give both orders this evening, before the clock runs: Dunmarrow has no day to spare, and the right ship ordered a day late is "
                        "too late. Your staff has my leave to launch its plans as soon as they are ready, so sign the two orders and carry on.")
RUNG_TWO_COUNT_WORDS = ("Count before you choose. The orders you give this evening are for day 1: a run ordered now is loaded during day 1 and sails "
                        "at the start of day 2. A day begins in the evening, and its first act is the night's meal, which is eaten before anything is "
                        "landed that day.")
RUNG_TWO_MET = ["Mission met.", "Every man was fed every night to the end of day 8, at Thornwick and at Dunmarrow."]
RUNG_TWO_FAR_UNFED = ["Mission not met.", "400 men at Dunmarrow went unfed on the night of day 4."]


def rung_two_order(base, ships, floor=2, interval=5):
    """A supply order of rung 2 as the paper sends it for a reading: base 2 (Thornwick) or base 3 (Dunmarrow), at a floor and an
    interval, with the ships named and base 1 (Saltmere) as its forces. Ship 1 is Halberry, the freighter; ship 2 is Merrowdale."""
    return {"command": "set_intent", "intent_kind": "keep_supplied", "base": base, "floor_days": floor, "interval_days": interval,
            "limits": [{"limit": "forces", "ships": list(ships), "task_forces": [], "source": 1}]}


def rung_two_on_the_list(bridge):
    """Rung 2 on the list, its directive, where the game opens, and the game begun with leave to launch given by its file.

    In the files:
    T1. The second entry of `table/scenarios.json` has the id "ladder-2-two-mouths", the name "Rung 2: Two mouths, two ships", `dates`
        "An invented sea", `days` 8, `placeholder` true, the map "data/map/placeholder_ladder.toml", no key `start`, `islands` empty,
        three `lines` of which the last is rung 1's last, letter for letter (it begins "A fictional scenario"), `sides` with the key
        `allied` alone, whose words are "Keep both garrisons fed.", `directives` with the key `allied` alone,
        "table/directives/ladder_2_allied.json", `mission` equal to RUNG_TWO_MISSION, and one pairing: {allied "person", japanese
        "engine", engine "absent", file "data/scenarios/ladder/139_two_mouths.toml"}. It has the twelve keys rung 1's entry has and no
        other. The whole entry is the one written in the as-built section.
    T2. The first entry is rung 1's, the third rung 3's and the fourth the Eastern Solomons'. Rung 1's `mission` is RUNG_ONE_MISSION and
        rung 3's RUNG_THREE_MISSION, each as it was. Every entry but the first three has no `mission` or `placeholder`, no pairing with
        the engine absent, and a start (L2 and K2, restated for three rungs).
    T3. `table/directives/ladder_2_allied.json` has one directive, number 1, `when` "start", from "Area Commander", to "Commander,
        Saltmere", subject "Two garrisons, two ships", with three parts headed "1. Situation", "2. Mission" and "3. Guidance". Its
        mission is one paragraph, RUNG_TWO_MISSION_WORDS, letter for letter, and begins with the entry's `sides.allied` and a space.
        Its situation is one paragraph, begins "Welcome, Commander." and names "200 miles", "560 miles", "10 knots" and "16"; it
        does not hold "Welcome back" or "first command" (the directive does not assume that rung 1 was played). Its guidance has six
        paragraphs, of which the third is RUNG_TWO_COUNT_WORDS and the fourth RUNG_TWO_LEAVE_WORDS, each letter for letter; the
        guidance names "Thornwick", "Dunmarrow", "Saltmere" and "two numbers", holds "the two together should come to six days or
        more", "not the same ship to both" and "does not by itself mean the mission is lost", and names no day but "day 1", "day 2"
        and "day 8" (it does not give the landing days away: no "day 3" and no "day 4" anywhere in the directive). Nowhere does the
        directive hold "tomorrow", "morning", "WHEN READY", "YOUR ORDERS" or "the mission is safe": it speaks in the page's days, and
        it does not send him to the switch. The whole file is the
        one written in the as-built section.
    T4. Decision 0241, and the mend of Nov 28, 2026: scenario 139 names, in the order of its file, its bases "Saltmere", "Thornwick" and
        "Dunmarrow", its land units "Thornwick garrison" and "Dunmarrow garrison" and its ships "Halberry" and "Merrowdale"; it is
        marked `placeholder = true`; neither of the words Dunmarrow and Halberry is in any `.csv` or `.toml` file of `data/oob`, whatever its case (as K4 reads that
        folder: no check reads a Markdown file); and
        the file holds `[[command]]` once, followed by day 1, side "allied", kind "set_leave", leave "launch", given true.

    In the page's text, and the bridge's and the browser's door's:
    T5. `openOnMission`, cut from the page and run in node as K5 runs it (`placeOf` standing as {x: q, z: r}, `clampGoal` doing
        nothing): RUNG_TWO_MISSION gives a goal of x 2.5, z 8.5 and zoom 0.3, the middle of its `look` and not of its `places`;
        RUNG_THREE_MISSION gives x 1.5, z 1.5 and RUNG_ONE_MISSION x 2.5, z 0, as before. This holds the arithmetic and not the view, as
        K5 does: the view is shown to the architect as a picture.
    T6. Nothing gives or withholds a leave when a game begins. `table/serve.py`, `web/door.js` and `web/worker.js` do not hold the
        word "set_leave". `table/index.html` holds "act('set_leave'" once, in the click of the switch of L9, and "api('set_leave'"
        nowhere.

    Through the bridge:
    T7. The screen's list has the rung second, with one pairing, and names no file and no `mission`. The game begins: `/config` has
        `seat` "allied", `start` the empty string, `islands` empty, the one directive and `mission` equal to RUNG_TWO_MISSION. The
        seat's `list_bases` has three bases, base 1 at (0,0), base 2 at (5,0) and base 3 at (0,14), and no enemy base; for each place
        of the mission, the page's `cleanName` (in node) of the name of the base in that hex is the place's `name`. The chart the
        bridge gives for the game holds the hex (0,17), the third hex of `look`.
    T8. The seat's tools include neither `trial` nor `advance`. `get_briefing` gives `heading.last_day` 8. Before any day is fought and
        with nothing asked of the seat but reads: `command_state` gives `leaves.prepare` true and `leaves.launch` true, and `queued`
        has no entry (the leave is the file's own command, and nothing of it is the seat's to take back). `list_forces` has no task
        force.
    T9. The two rungs beside it keep their switch: a game of rung 1 begun after it has `mission` equal to RUNG_ONE_MISSION and
        `leaves.launch` false before any day is fought, and a game of rung 3 has RUNG_THREE_MISSION and `leaves.launch` false.
    Each game is put away after it."""
    import re
    print("-- rung 2 on the list", flush=True)
    root = os.path.dirname(HERE)
    entries = json.load(open(os.path.join(HERE, "scenarios.json")))["scenarios"]
    second = entries[1]
    check(second["id"] == RUNG_TWO and second["name"] == "Rung 2: Two mouths, two ships" and second["dates"] == "An invented sea" and second["days"] == 8 and second["placeholder"] is True
          and second["map"] == "data/map/placeholder_ladder.toml" and "start" not in second and second["islands"] == [],
          "T1: the second entry is rung 2, with its id, name, dates, days, placeholder and map, no start and no islands")
    check(len(second["lines"]) == 3 and second["lines"][2] == entries[0]["lines"][2] and second["lines"][2].startswith("A fictional scenario")
          and second["sides"] == {"allied": "Keep both garrisons fed."} and second["directives"] == {"allied": "table/directives/ladder_2_allied.json"}
          and second["mission"] == RUNG_TWO_MISSION
          and second["pairings"] == [{"allied": "person", "japanese": "engine", "engine": "absent", "file": "data/scenarios/ladder/139_two_mouths.toml"}]
          and sorted(second) == sorted(entries[0]) and len(second) == 12,
          "T1: three lines, the last rung 1's, the Allied side alone in `sides` and `directives`, the mission, the one pairing with the engine absent, and the twelve keys rung 1's entry has")
    check(entries[0]["id"] == RUNG_ONE and entries[0]["mission"] == RUNG_ONE_MISSION and entries[2]["id"] == RUNG_THREE and entries[2]["mission"] == RUNG_THREE_MISSION
          and entries[3]["id"] == "eastern-solomons"
          and all("mission" not in e and "placeholder" not in e and "start" in e and all(p.get("engine") != "absent" for p in e["pairings"]) for e in entries[3:]),
          "T2: the first entry is rung 1's and the third rung 3's with their missions as they were, the fourth the Eastern Solomons', and no entry after has a mission, a placeholder or an absent engine")
    directive = json.load(open(os.path.join(root, second["directives"]["allied"])))["directives"]
    d = directive[0]
    check(len(directive) == 1 and d["number"] == 1 and d["when"] == "start" and d["from"] == "Area Commander" and d["to"] == "Commander, Saltmere" and d["subject"] == "Two garrisons, two ships"
          and [x["heading"] for x in d["parts"]] == ["1. Situation", "2. Mission", "3. Guidance"],
          "T3: the directive is number 1, at the start, from the Area Commander to the Commander, Saltmere, in three parts")
    check(d["parts"][1]["text"] == [RUNG_TWO_MISSION_WORDS] and d["parts"][1]["text"][0].startswith(second["sides"]["allied"] + " "),
          "T3: the mission is one paragraph, the designer's words, and begins with the entry's words for the side and a space")
    situation = d["parts"][0]["text"]
    check(len(situation) == 1 and situation[0].startswith("Welcome, Commander.") and all(w in situation[0] for w in ("200 miles", "560 miles", "10 knots", "16"))
          and "Welcome back" not in situation[0] and "first command" not in situation[0],
          "T3: the situation is one paragraph that begins \"Welcome, Commander.\", names 200 miles, 560 miles, 10 knots and 16, and does not assume rung 1 was played")
    guidance = d["parts"][2]["text"]
    whole = " ".join(" ".join(x["text"]) for x in d["parts"]) + " " + d["subject"]
    days = set(re.findall(r"\bday \d+\b", " ".join(guidance), re.I))
    check(len(guidance) == 6 and guidance[2] == RUNG_TWO_COUNT_WORDS and guidance[3] == RUNG_TWO_LEAVE_WORDS
          and all(w in " ".join(guidance) for w in ("Thornwick", "Dunmarrow", "Saltmere", "two numbers", "the two together should come to six days or more",
                                                      "not the same ship to both", "does not by itself mean the mission is lost"))
          and days <= {"day 1", "day 2", "day 8"} and not re.search(r"\bday (3|4)\b", whole, re.I)
          and not any(w in whole.lower() for w in ("tomorrow", "morning", "when ready", "your orders", "the mission is safe")),
          f"T3: the guidance has six paragraphs, the third and fourth as written, names the places and the two numbers, holds its three phrases, names no day but 1, 2 and 8 ({sorted(days)}), gives no landing day away, and holds none of the words it must not")
    scen = open(os.path.join(root, "data", "scenarios", "ladder", "139_two_mouths.toml")).read()
    named = [l.split('"')[1] for l in scen.splitlines() if l.startswith('name = "')]
    oob = os.path.join(root, "data", "oob")
    record = " ".join(open(os.path.join(dr, f), errors="replace").read().lower() for dr, _, fs in os.walk(oob) for f in fs if f.endswith((".csv", ".toml")))
    after = scen[scen.index("[[command]]\n"):].splitlines()[:6] if scen.count("[[command]]\n") == 1 else []
    check(named[1:] == ["Saltmere", "Thornwick", "Dunmarrow", "Thornwick garrison", "Dunmarrow garrison", "Halberry", "Merrowdale"] and "\nplaceholder = true\n" in scen
          and not any(w in record for w in ("dunmarrow", "halberry"))
          and after == ["[[command]]", "day = 1", 'side = "allied"', 'kind = "set_leave"', 'leave = "launch"', "given = true"],
          "T4: scenario 139 names its bases, garrisons and ships as decision 0241 has them, is marked a placeholder, its names Dunmarrow and Halberry are in no file of data/oob, and its one command gives leave to launch on day 1")
    text = page_text()
    code = cut_function(text, "  function openOnMission() {") + """
const config = { mission: null }, goal = { x: 0, z: 0, zoom: 0 }, cur = { x: 0, z: 0, zoom: 0 };
function placeOf(h) { return { x: h.q, z: h.r }; } function clampGoal() {}
function main(x) { return x.map(m => { config.mission = m; goal.x = goal.z = goal.zoom = 0; openOnMission(); return [goal.x, goal.z, goal.zoom]; }); }"""
    said = run_in_node(code, [RUNG_TWO_MISSION, RUNG_THREE_MISSION, RUNG_ONE_MISSION])
    check(said == [[2.5, 8.5, 0.3], [1.5, 1.5, 0.3], [2.5, 0, 0.3]],
          f"T5: rung 2 opens at the middle of its `look` (x 2.5, z 8.5, zoom 0.3), and rungs 3 and 1 as they did ({said})")
    serve = open(os.path.join(HERE, "serve.py"), encoding="utf-8").read()
    door = open(os.path.join(os.path.dirname(HERE), "web", "door.js"), encoding="utf-8").read()
    worker = open(os.path.join(os.path.dirname(HERE), "web", "worker.js"), encoding="utf-8").read()
    check("set_leave" not in serve and "set_leave" not in door and "set_leave" not in worker and text.count("act('set_leave'") == 1 and "api('set_leave'" not in text,
          "T6: nothing gives or withholds a leave when a game begins: serve.py, door.js and worker.js do not hold set_leave, and the page sends it in the click of the switch alone")
    listed = get(bridge.table + "/scenarios")["scenarios"]
    check(listed[1]["id"] == RUNG_TWO and listed[1]["pairings"] == [{"allied": "person", "japanese": "engine", "engine": "absent"}] and "mission" not in listed[1] and "file" not in listed[1],
          "T7: the screen's list has rung 2 second, with one pairing, and names no file and no mission")
    check(begin(bridge, RUNG_TWO, "person", "engine") == {"ok": True}, "T7: rung 2 begins")
    config = get(bridge.table + "/config")
    check(config["seat"] == "allied" and config["start"] == "" and config["islands"] == [] and len(config["directives"]) == 1 and config["mission"] == RUNG_TWO_MISSION,
          "T7: /config has the seat, an empty start, no islands, the one directive and the mission")
    person = Person(bridge.table)
    listing = person.call("list_bases")["ok"]
    bases = listing["bases"]
    names = run_in_node(text[text.index("  function cleanName"):text.index("  function nameText")] + "\nfunction main(x) { return x.map(cleanName); }",
                        [next(b["base"]["name"] for b in bases if (b["place"]["q"], b["place"]["r"]) == (pl["q"], pl["r"])) for pl in RUNG_TWO_MISSION["places"]])
    check([(b["base"]["handle"], b["place"]["q"], b["place"]["r"]) for b in bases] == [("base:1", 0, 0), ("base:2", 5, 0), ("base:3", 0, 14)] and listing["enemy_bases"] == []
          and names == [pl["name"] for pl in RUNG_TWO_MISSION["places"]],
          f"T7: list_bases has base 1 at (0,0), base 2 at (5,0) and base 3 at (0,14) and no enemy base, and the page's name for each place of the mission is the mission's ({names})")
    hexes = get(bridge.table + "/map")
    check(any(h[0] == 0 and h[1] == 17 for h in hexes), "T7: the chart the bridge gives holds the hex (0,17), the third hex of `look`")
    tools = get(bridge.table + "/tools")
    state = person.call("command_state")["ok"]
    check("trial" not in tools and "advance" not in tools and person.call("get_briefing", {"text": False})["ok"]["heading"]["last_day"] == 8
          and state["leaves"]["prepare"] is True and state["leaves"]["launch"] is True and person.call("queued")["ok"]["entries"] == []
          and person.call("list_forces")["ok"]["task_forces"] == [],
          "T8: the seat has neither trial nor advance, the briefing's last day is 8, before any day leave to prepare and leave to launch are both given with nothing queued, and there is no task force")
    check(post(bridge.table + "/new") == {"ok": True}, "the game is put away")
    check(begin(bridge, RUNG_ONE, "person", "engine") == {"ok": True} and get(bridge.table + "/config")["mission"] == RUNG_ONE_MISSION
          and Person(bridge.table).call("command_state")["ok"]["leaves"]["launch"] is False,
          "T9: a game of rung 1 begun after it has its own mission and leave to launch withheld before any day is fought")
    check(post(bridge.table + "/new") == {"ok": True}, "the game is put away")
    check(begin(bridge, RUNG_THREE, "person", "engine") == {"ok": True} and get(bridge.table + "/config")["mission"] == RUNG_THREE_MISSION
          and Person(bridge.table).call("command_state")["ok"]["leaves"]["launch"] is False,
          "T9: a game of rung 3 has its own mission and leave to launch withheld before any day is fought")
    check(post(bridge.table + "/new") == {"ok": True}, "the game is put away")


def rung_two_played_six_ways(bridge):
    """Rung 2 played through the bridge to its end six times, and the verdict of each: the page's own `missionLines` in node, as
    `rung_one_played_three_ways` cuts it, on what the seat's `events` answered, with RUNG_TWO_MISSION. `missionLines` is not changed
    for this rung: the measure is rung 1's, `every_night_fed`, read at two other places. The games are cases A, D, C, E1, G and I of
    the hand calculation in `tests/scenario_139_two_mouths.rs` (its statements 2 to 4, 7, 6, 8, 11 and 13). In the test each case
    gives leave to prepare and the file gives leave to launch; on the table leave to prepare is given when a game begins and the file
    gives leave to launch, so here NO `set_leave` IS SENT in any game: that is the point of the mend of Nov 28, 2026.

    Each game: begun from the list (rung 2, a person Allied against the engine); its orders, each previewed and the preview approved,
    in the order given; then `run` {days 1} again and again until an answer says the game is over, as the page's Carry on asks it (a
    stop is answered by `run` again, and nothing else is ordered); then `events` {day d} for d from 1 to 8, in order.

    Z1. Case A, the right ships: `rung_two_order(2, [1])` then `rung_two_order(3, [2])`. The lines are RUNG_TWO_MET. Of the eight
        runs one alone has anything in `fired`: the one that resolves day 6, with one entry, `standing` "cannot_meet", `plan` 2.
    Z2. Case D, the ships exchanged: `rung_two_order(2, [2])` then `rung_two_order(3, [1])`. The lines are RUNG_TWO_FAR_UNFED. One run
        alone has anything in `fired`: the one that resolves day 7, "cannot_meet", plan 2. So the notice comes in a lost game too,
        three days after the night that lost it, and the directive does not call the mission safe on it (T3).
    Z3. Case C, the right ships at 8 and 2: `rung_two_order(2, [1], 8, 2)` then `rung_two_order(3, [2], 8, 2)`. The lines are
        RUNG_TWO_MET, and at least one run has a "cannot_meet" in `fired`.
    Z4. Case E1, both ships named to both orders: `rung_two_order(2, [1, 2])` then `rung_two_order(3, [1, 2])`. The lines are
        ["Mission not met.", "1,000 men at Thornwick went unfed on the nights of days 6, 7 and 8.", "400 men at Dunmarrow went unfed
        on the night of day 4."]: the measure's order of places, Thornwick first.
    Z5. Case G, no order: nothing is previewed. The lines are ["Mission not met.", "1,000 men at Thornwick went unfed on the nights of
        days 6, 7 and 8.", "400 men at Dunmarrow went unfed on the nights of days 4, 5, 6, 7 and 8."], and no run has anything in
        `fired`.
    Z6. Case I, the right ships a day late: one `run` {days 1} first, which resolves day 1 with nothing in `fired`; then case A's two
        orders, each approval answered `status` "queued" and `for_day` 2; then the runs to the end. The lines are RUNG_TWO_FAR_UNFED.
    Z7. In every game: no entry of any `fired` has the `standing` "waits_for_leave"; the last `run` answers `game_over` true and
        `result` null; every one of the eight `events` answers has `begun` true; `command_state` after the end gives `leaves.launch`
        true; the check's own reading of the eight answers (an event of kind `men_fed` whose text does not end ", 0 unfed", by day and
        hex) agrees with the lines; and the lines are the same when the eight answers are asked a second time, after the end.
    Z8. In the game of Z1, after the two approvals and before any run: `queued` has four entries, a `set_intent` and a `set_limit` for
        each order, and the page's `signedLine`, run in node as N6 of `a_ship_in_port_is_named` runs it (the ships' names learned
        through `learnNamed` from the seat's `get_entity`), reads of the first order "Order: Keep Thornwick supplied · Ships and
        forces: Halberry · Supplied from: Saltmere" and of the second "Order: Keep Dunmarrow supplied · Ships and forces: Merrowdale
        · Supplied from: Saltmere".
    Each game is put away after it."""
    import re
    print("-- rung 2 played to its end six ways", flush=True)
    text = page_text()
    code = text[text.index("  function missionLines("):text.index("  var endSeq = 0;")] + cut_function(text, "  function commas(n)") + "\nfunction main(list) { return list.map(x => missionLines(x.mission, x.days)); }"
    thornwick, dunmarrow = (5, 0), (0, 14)
    both_unfed = ["Mission not met.", "1,000 men at Thornwick went unfed on the nights of days 6, 7 and 8.", "400 men at Dunmarrow went unfed on the night of day 4."]
    games = [("Z1", [rung_two_order(2, [1]), rung_two_order(3, [2])], False, RUNG_TWO_MET, {}),
             ("Z2", [rung_two_order(2, [2]), rung_two_order(3, [1])], False, RUNG_TWO_FAR_UNFED, {dunmarrow: [4]}),
             ("Z3", [rung_two_order(2, [1], 8, 2), rung_two_order(3, [2], 8, 2)], False, RUNG_TWO_MET, {}),
             ("Z4", [rung_two_order(2, [1, 2]), rung_two_order(3, [1, 2])], False, both_unfed, {thornwick: [6, 7, 8], dunmarrow: [4]}),
             ("Z5", [], False, ["Mission not met.", "1,000 men at Thornwick went unfed on the nights of days 6, 7 and 8.",
                                "400 men at Dunmarrow went unfed on the nights of days 4, 5, 6, 7 and 8."], {thornwick: [6, 7, 8], dunmarrow: [4, 5, 6, 7, 8]}),
             ("Z6", [rung_two_order(2, [1]), rung_two_order(3, [2])], True, RUNG_TWO_FAR_UNFED, {dunmarrow: [4]})]
    for name, orders, late, expected, unfed in games:
        check(begin(bridge, RUNG_TWO, "person", "engine") == {"ok": True}, f"{name}: rung 2 begins")
        person = Person(bridge.table)
        runs = []
        if late:
            first = person.call("run", {"days": 1})["ok"]
            runs.append(first)
            check(first["days_resolved"]["last"] == 1 and not first["fired"] and not first["game_over"], f"{name}: one day is fought first, and nothing stops the clock")
        for order in orders:
            shown = person.call("preview", order)["ok"]
            approved = person.call("approve", {"preview": shown["preview"]})["ok"]
            check(shown["valid"] is True and approved["status"] == "queued" and (approved["for_day"] == 2 if late else True),
                  f"{name}: the order for base {order['base']} is previewed and approved" + (f", for day {approved['for_day']}" if late else ""))
        if name == "Z1":
            entries = person.call("queued")["ok"]["entries"]
            kinds = [e["command"]["kind"] for e in entries]
            per = {n: sorted(e["command"]["kind"] for e in entries if e["command"].get("intent") == n) for n in (1, 2)}
            check(len(entries) == 4 and sorted(kinds) == ["set_intent", "set_intent", "set_limit", "set_limit"] and per == {1: ["set_intent", "set_limit"], 2: ["set_intent", "set_limit"]},
                  f"Z8: after the two approvals and before any run `queued` has four entries, a set_intent and a set_limit for each order ({kinds})")
            ships = {h: person.call("get_entity", {"handle": h})["ok"] for h in ("ship:1", "ship:2")}
            helper_names = ("cleanName", "num", "hexDist", "nm", "unitNo", "nameText", "sayIntent", "signedWith", "signedOwnLimits", "signedPlanWords", "signedLine", "shipsNamed", "learnNamed")
            signed_code = "".join(cut_function(text, f"  function {h}(") + "\n" for h in helper_names) \
                + re.search(r"^  var WORD = \{.*?\};$", text, re.M).group(0) + "\n" + text[text.index("  var LIMITS_OFFERED"):text.index("  // ---- end of the written plan model ----")] + r"""
const config = { islands: [] }; let hexRaw = false;
function baseByNumber(n) { return M.bases.filter(b => num(b.base.handle) === n)[0] || null; }
function rich(tag, cls, w) { return el(tag, cls, w); } function placeLink() { return el('span', '', '?'); } function refTo() { return el('span', '', '?'); } function plainWords(t) { return t; }
function landingCap(h) { return 'Landing'; } function orderWordsOf() { return ''; } function orderFound() { return null; }
var SHIP_NAMES = {}, X = null;
function api(tool, args) { return tool === 'get_entity' && X.ships[args.handle] ? Promise.resolve(X.ships[args.handle]) : Promise.reject(new Error('no')); }
function build() { M.names = { 'base:1': 'Saltmere', 'base:2': 'Thornwick', 'base:3': 'Dunmarrow' }; Object.keys(SHIP_NAMES).forEach(function (h) { M.names[h] = SHIP_NAMES[h]; }); }
function main(x) {
  X = x; M.bases = [{ base: { handle: 'base:1', name: 'Saltmere' } }, { base: { handle: 'base:2', name: 'Thornwick' } }, { base: { handle: 'base:3', name: 'Dunmarrow' } }];
  M.queue = { entries: x.entries }; M.state = { intents: [] }; SHIP_NAMES = {}; build();
  return learnNamed(null, M.queue).then(function () {
    build(); return x.entries.filter(function (e) { return e.command.kind === 'set_intent'; }).map(function (e) { return signedLine(e).textContent; });
  });
}"""
            signed = run_in_node(signed_code, {"entries": entries, "ships": ships})
            check(signed == ["Order: Keep Thornwick supplied · Ships and forces: Halberry · Supplied from: Saltmere",
                             "Order: Keep Dunmarrow supplied · Ships and forces: Merrowdale · Supplied from: Saltmere"],
                  f"Z8: SIGNED reads the two orders with the ships' names ({signed})")
        while not runs or not runs[-1].get("game_over"):
            check(len(runs) < 20, f"{name}: the game ends in a few runs")
            runs.append(person.call("run", {"days": 1})["ok"])

        def asked():
            return [person.call("events", {"day": d})["ok"] for d in range(1, 9)]
        answers = asked()
        lines = run_in_node(code, [{"mission": RUNG_TWO_MISSION, "days": [a["events"] for a in answers]}])[0]
        check(lines == expected, f"{name}: the verdict is " + " ".join(lines))
        stops = {r["days_resolved"]["last"]: r["fired"] for r in runs if r["fired"]}
        if name == "Z1":
            check(len(runs) == 8 and list(stops) == [6] and [(f["standing"], f["plan"]) for f in stops[6]] == [("cannot_meet", 2)],
                  f"Z1: of the eight runs one alone has a stop: the run that resolves day 6, one entry, \"cannot_meet\", plan 2 ({stops})")
        if name == "Z2":
            check(len(runs) == 8 and list(stops) == [7] and [(f["standing"], f["plan"]) for f in stops[7]] == [("cannot_meet", 2)],
                  f"Z2: one run alone has a stop: the run that resolves day 7, \"cannot_meet\", plan 2, three days after the night that lost it ({stops})")
        if name == "Z3":
            check(any(f.get("standing") == "cannot_meet" for fired in stops.values() for f in fired), "Z3: at least one run has a \"cannot_meet\" in `fired`")
        if name == "Z5":
            check(not stops, f"Z5: no run has anything in `fired` ({stops})")
        check(all(f.get("standing") != "waits_for_leave" for fired in stops.values() for f in fired), f"{name}: no stop is for leave: the file gave it and none was sent")
        check(runs[-1]["game_over"] is True and runs[-1]["result"] is None and all(a["begun"] is True for a in answers) and len(answers) == 8
              and person.call("command_state")["ok"]["leaves"]["launch"] is True,
              f"{name}: the last run answers game_over with no result, every one of the eight days is answered as begun, and leave to launch is given at the end")
        reading = {}
        for a in answers:
            for e in a["events"]:
                if e["event_kind"] == "men_fed" and not e["text"].endswith(", 0 unfed"):
                    q, r = map(int, re.search(r"\((-?\d+),(-?\d+)\)", e["text"]).groups())
                    reading.setdefault((q, r), []).append(a["day"])
        check(reading == unfed and (lines[0] == "Mission met.") == (not reading), f"{name}: the check's own reading of the events agrees with the lines ({reading or 'every night fed'})")
        again = run_in_node(code, [{"mission": RUNG_TWO_MISSION, "days": [a["events"] for a in asked()]}])[0]
        check(again == lines, f"{name}: asked a second time, after the end, the lines are the same")
        check(post(bridge.table + "/new") == {"ok": True}, f"{name}: the game is put away")


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--sim-cli", default="target/release/sim-cli")
    parser.add_argument("--port", type=int, default=8780, help="the first of six ports used")
    parser.add_argument("--hold", type=float, default=3, help="the doors' wait, shortened for the check")
    args = parser.parse_args()
    page_scripts_parse()
    outcomes_said_one_way()
    the_bridge_reads_both_kinds_of_frame()
    the_plane_agrees_with_the_shared_file()
    the_stop_paper()
    orders_and_signed()
    one_order_paper()
    the_paper_reads_as_the_order()
    the_face_and_the_fold()
    every_limit_is_the_commanders()
    limits_stand_open()
    one_paper_for_every_order()
    the_paper_at_three_sizes()
    choosing_from_a_list()
    every_line_that_names_a_unit()
    a_read_that_fails()
    choosing_on_the_chart()
    one_way_to_pick()
    every_order_has_a_paper()
    the_readings_mends()
    the_empty_floor()
    stops_speak_as_the_staff()
    cards_show_no_handle()
    the_trail_holds_no_duplicate()
    the_plan_paper_has_no_rule_caption()
    the_fold_and_the_keys()
    the_words_and_what_the_papers_say()
    the_submarines()
    the_intelligence_paper()
    a_force_ordered()
    the_verdict_in_words()
    the_verdict_of_a_place_held()
    dated_directives_in_words()
    if not os.path.exists(args.sim_cli):
        sys.exit(f"{args.sim_cli} is not built: cargo build --release -p sim-cli")
    with tempfile.TemporaryDirectory() as keep:
        bridge = Bridge(args.port, args.sim_cli, args.hold, keep)
        try:
            listed = the_screen(bridge)
            every_game(bridge, listed)
            orders_on_the_card(bridge)
            a_refusal_through_the_page(bridge)
            no_points_in_play(bridge)
            queue_through_the_bridge(bridge)
            the_paper_in_words(bridge)
            the_staffs_reading(bridge)
            the_limits_on_the_paper(bridge)
            limits_in_force(bridge)
            the_orders_paper(bridge)
            reason_limits_as_links(bridge)
            the_intelligence_of_the_long_game(bridge)
            midway_on_its_chart(bridge)
            person_against_agent(bridge, args.hold)
            seat_mcp(bridge)
            the_island_of_two_places(bridge)
            your_plan_on_the_order_paper(bridge)
            the_draft_is_read_and_signed_as_one(bridge)
            the_dry_run_shows_two_plans(bridge)
            the_dry_run_says_what_is_lacking(bridge)
            the_plan_paper_marks_whose_line(bridge)
            a_reason_leads_to_his_line(bridge)
            a_landing_written_under_an_order_in_force(bridge)
            rung_one_on_the_list(bridge)
            the_supply_orders_two_numbers(bridge)
            rung_one_played_three_ways(bridge)
            rung_two_on_the_list(bridge)
            rung_two_played_six_ways(bridge)
            rung_three_on_the_list(bridge)
            the_orders_of_rung_three(bridge)
            a_directive_stops_the_clock(bridge)
            rung_three_played_five_ways(bridge)
            a_ship_in_port_is_named(bridge)
        finally:
            bridge.stop()
        check(bridge.process.returncode is not None, "the bridge has left")
        games = sorted(os.listdir(keep))
        check(len(games) >= 12, f"each game is kept under its own number ({len(games)} folders)")
        versus = [g for g in games if os.path.exists(os.path.join(keep, g, "transcript_japanese.jsonl"))
                  and os.path.exists(os.path.join(keep, g, "transcript_allied.jsonl"))]
        check(versus, f"a game of a person against an agent keeps each seat's transcript ({versus[0] if versus else ''})")
    the_submarines_through_the_page(args.sim_cli, args.port, args.hold)
    the_patrol_through_the_page(args.sim_cli, args.port)
    the_intelligence_through_a_bridge(args.sim_cli, args.port)
    a_force_followed_through_a_bridge(args.sim_cli, args.port)
    a_force_is_based_and_sent_to_the_yard_through_a_bridge(args.sim_cli, args.port)
    a_force_is_based_at_a_base_of_port_size_nought(args.sim_cli, args.port)
    a_refusal_at_dusk_through_a_bridge(args.sim_cli, args.port)
    dated_directives_through_a_bridge(args.sim_cli, args.port, args.hold)
    print("-- the bridge started with a scenario: table/check_watch.py", flush=True)
    done = subprocess.run([sys.executable, os.path.join(HERE, "check_watch.py"), "--sim-cli", args.sim_cli,
                           "--port", str(args.port + 3), "--hold", str(args.hold)])
    check(done.returncode == 0, "check_watch.py holds: with --watch and without, the bridge does as before")
    print(f"all held ({COUNT['held']} checks)", flush=True)


if __name__ == "__main__":
    try:
        main()
    except AssertionError as error:
        print("FAILED  " + str(error), flush=True)
        sys.exit(1)
