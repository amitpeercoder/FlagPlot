#!/usr/bin/env python3
"""The test of the site's layout (decision 0229, stage 7, statements 20 to 23).

    python3 -I scripts/web/test_layout.py

Two parts. The first runs `layout.lay_out` on the cases of statement 21, a pure
function of the list, the build, its time and the days. The second runs the
deploy's own script, `scripts/web/publish.sh`, against a fake server that is a
folder in a scratch place, with a fake site for each commit, and looks at the
folders that result: the whole of ruling 43's copy, in its order, with
`rsync --delete` and its filter. It needs GNU rsync 3 (the runners have it); on
a machine whose rsync is another, that part is skipped and says so. It reads no
network, no clock and no file of the repository but the scripts it runs.
"""

import importlib.util
import json
import os
import subprocess
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
spec = importlib.util.spec_from_file_location("layout", os.path.join(HERE, "layout.py"))
layout = importlib.util.module_from_spec(spec)
spec.loader.exec_module(layout)

DAYS = 7


def build(engine, date, commit=None):
    return {"engine": engine, "engine_sha256": engine * 4, "commit": commit or "c" + date, "date": date}


def names(listed):
    return [b["engine"] for b in listed["builds"]]


class Cases(unittest.TestCase):
    """Statement 21, on the list alone."""

    def first(self):
        listed, happened, removed = layout.lay_out(None, build("a" * 16, "2026-11-10T09:00:00Z"), DAYS)
        self.assertEqual((happened, removed), ("first", []))
        return listed

    def test_site_with_no_list_is_laid_out_from_nothing(self):
        listed = self.first()
        self.assertEqual(names(listed), ["a" * 16])
        self.assertEqual(listed["newest"], "a" * 16)
        self.assertNotIn("replaced", listed["builds"][0])

    def test_same_engine_changes_only_the_page_date_and_commit(self):
        old = self.first()
        new, happened, removed = layout.lay_out(old, build("a" * 16, "2026-11-11T09:00:00Z", "later"), DAYS)
        self.assertEqual(happened, "same")
        self.assertEqual(names(new), ["a" * 16])
        before, after = old["builds"][0], new["builds"][0]
        self.assertEqual({k: v for k, v in after.items() if k not in ("page_date", "page_commit")},
                         {k: v for k, v in before.items() if k not in ("page_date", "page_commit")})
        self.assertEqual((after["page_date"], after["page_commit"]), ("2026-11-11T09:00:00Z", "later"))
        self.assertEqual(removed, [])

    def test_new_engine_is_added_newest_and_the_one_before_is_replaced(self):
        old = self.first()
        new, happened, _ = layout.lay_out(old, build("b" * 16, "2026-11-12T10:30:00Z"), DAYS)
        self.assertEqual(happened, "new")
        self.assertEqual(sorted(names(new)), ["a" * 16, "b" * 16])
        self.assertEqual(new["newest"], "b" * 16)
        by = {b["engine"]: b for b in new["builds"]}
        self.assertEqual(by["a" * 16]["replaced"], "2026-11-12T10:30:00Z")
        self.assertNotIn("replaced", by["b" * 16])

    def test_returning_engine_is_newest_again_with_no_replaced_date(self):
        one, _, _ = layout.lay_out(self.first(), build("b" * 16, "2026-11-12T10:30:00Z"), DAYS)
        back, happened, removed = layout.lay_out(one, build("a" * 16, "2026-11-13T08:00:00Z", "again"), DAYS)
        self.assertEqual((happened, removed), ("returning", []))
        by = {b["engine"]: b for b in back["builds"]}
        self.assertEqual(back["newest"], "a" * 16)
        self.assertNotIn("replaced", by["a" * 16])
        self.assertEqual(by["a" * 16]["page_commit"], "again")
        self.assertEqual(by["a" * 16]["first_commit"], "c2026-11-10T09:00:00Z")
        self.assertEqual(by["b" * 16]["replaced"], "2026-11-13T08:00:00Z")

    def test_seven_days(self):
        # a is replaced on 10 November (at any hour); b is newest.
        base, _, _ = layout.lay_out(self.first(), build("b" * 16, "2026-11-10T23:59:59Z"), DAYS)
        kept, _, removed = layout.lay_out(base, build("b" * 16, "2026-11-17T00:00:00Z"), DAYS)
        self.assertEqual((removed, sorted(names(kept))), ([], ["a" * 16, "b" * 16]))
        gone, _, removed = layout.lay_out(base, build("b" * 16, "2026-11-18T00:00:01Z"), DAYS)
        self.assertEqual((removed, names(gone), gone["gone"]), (["a" * 16], ["b" * 16], ["a" * 16]))

    def test_newest_is_never_removed(self):
        old = self.first()
        new, _, removed = layout.lay_out(old, build("a" * 16, "2030-01-01T00:00:00Z"), DAYS)
        self.assertEqual((removed, names(new)), ([], ["a" * 16]))

    def test_an_engine_that_comes_back_is_no_longer_gone(self):
        base, _, _ = layout.lay_out(self.first(), build("b" * 16, "2026-11-11T09:00:00Z"), DAYS)
        gone, _, _ = layout.lay_out(base, build("b" * 16, "2026-11-20T00:00:00Z"), DAYS)
        self.assertEqual(gone["gone"], ["a" * 16])
        back, happened, _ = layout.lay_out(gone, build("a" * 16, "2026-11-21T00:00:00Z"), DAYS)
        self.assertEqual((happened, back["gone"], back["newest"]), ("new", [], "a" * 16))

    def test_a_list_that_is_not_one_stops(self):
        for text in ["", "not json", "[]", "{}", '{"builds": [], "newest": "x"}']:
            with self.assertRaises(layout.Stop) as stop:
                layout.read_list(text)
            self.assertEqual(stop.exception.code, 2)

    def test_an_engine_name_not_16_lowercase_hex_stops(self):
        def text(name, gone=()):
            return json.dumps({"version": 1, "days": 7, "newest": name, "gone": list(gone),
                               "builds": [{"engine": name, "engine_sha256": "x", "first_date": "d",
                                           "first_commit": "c", "page_date": "d", "page_commit": "c"}]})
        layout.read_list(text("a" * 16))
        for bad in ["A" * 16, "a" * 15, "a" * 17, "g" * 16, "../" + "a" * 13, "a" * 15 + "\n", "a.*" + "a" * 13]:
            with self.assertRaises(layout.Stop) as stop:
                layout.read_list(text(bad))
            self.assertEqual(stop.exception.code, 2)
        with self.assertRaises(layout.Stop):
            layout.read_list(text("a" * 16, gone=["../x"]))

    def test_a_commit_not_after_the_newest_page_stops(self):
        old = self.first()
        for date in ["2026-11-10T09:00:00Z", "2026-11-10T08:59:59Z", "2026-10-10T09:00:00Z"]:
            with self.assertRaises(layout.Stop) as stop:
                layout.lay_out(old, build("b" * 16, date), DAYS)
            self.assertEqual(stop.exception.code, 3)
        layout.lay_out(old, build("b" * 16, "2026-11-10T09:00:01Z"), DAYS)  # a second later is later


def gnu_rsync():
    try:
        out = subprocess.run(["rsync", "--version"], capture_output=True, text=True).stdout
    except OSError:
        return False
    return out.startswith("rsync  version 3") or out.startswith("rsync version 3")


@unittest.skipUnless(gnu_rsync(), "needs GNU rsync 3 (this machine's rsync is another; CI's is GNU)")
class Publish(unittest.TestCase):
    """Statements 21 to 23, on a fake server and a fake site for each commit."""

    def setUp(self):
        self.scratch = tempfile.TemporaryDirectory()
        self.root = self.scratch.name
        self.server = os.path.join(self.root, "server")
        os.makedirs(self.server)
        self.n = 0

    def tearDown(self):
        self.scratch.cleanup()

    def put(self, path, text):
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w") as handle:
            handle.write(text)

    def site(self, engine_seed, date, page="page"):
        """A built site: three engine files made of `engine_seed`, a page, and its build.json."""
        self.n += 1
        folder = os.path.join(self.root, f"site{self.n}")
        self.put(os.path.join(folder, "module/sim_web_bg.wasm"), "wasm " + engine_seed)
        self.put(os.path.join(folder, "module/sim_web.js"), "glue " + engine_seed)
        self.put(os.path.join(folder, "pack.json"), "pack " + engine_seed)
        self.put(os.path.join(folder, "index.html"), f"{page} {date}")
        self.put(os.path.join(folder, "scenarios.json"), "{}")
        subprocess.run([sys.executable, "-I", os.path.join(HERE, "layout.py"), "info", folder,
                        "--commit", f"commit{self.n}", "--date", date], check=True, capture_output=True)
        return folder

    def publish(self, folder, expect=0):
        listing = os.path.join(self.server, "builds.json")
        run = subprocess.run(["sh", os.path.join(HERE, "publish.sh"), folder, self.server + "/", listing],
                             capture_output=True, text=True, env=dict(os.environ, GITHUB_STEP_SUMMARY=os.path.join(self.root, "summary")))
        self.assertEqual(run.returncode, expect, run.stdout + run.stderr)
        return run

    def tree(self):
        out = {}
        for here, _, files in os.walk(self.server):
            for name in files:
                path = os.path.join(here, name)
                with open(path) as handle:
                    out[os.path.relpath(path, self.server)] = handle.read()
        return out

    def listed(self):
        with open(os.path.join(self.server, "builds.json")) as handle:
            return json.load(handle)

    def engine_of(self, folder):
        with open(os.path.join(folder, "build.json")) as handle:
            return json.load(handle)["engine"]

    def test_first_layout_removes_todays_flat_files(self):
        for flat in ["index.html", "door.js", "module/sim_web.js", "pack.json", "vendor/three.min.js"]:
            self.put(os.path.join(self.server, flat), "old")
        a = self.site("a", "2026-11-10T09:00:00Z")
        self.publish(a)
        tree = self.tree()
        name = self.engine_of(a)
        self.assertEqual(sorted(k for k in tree if not k.startswith("e/")), ["builds.json", "index.html"])
        self.assertIn(f"e/{name}/module/sim_web.js", tree)
        self.assertIn(f"e/{name}/build.json", tree)
        self.assertNotIn("old", tree.values())
        self.assertEqual(self.listed()["newest"], name)

    def test_two_merges_that_differ_in_nothing_the_engine_is_built_from_give_one_name(self):
        a1 = self.site("a", "2026-11-10T09:00:00Z", page="one")
        a2 = self.site("a", "2026-11-11T09:00:00Z", page="two")
        self.assertEqual(self.engine_of(a1), self.engine_of(a2))
        self.assertNotEqual(self.engine_of(a1), self.engine_of(self.site("b", "2026-11-12T09:00:00Z")))
        self.publish(a1)
        self.publish(a2)
        name = self.engine_of(a1)
        tree = self.tree()
        self.assertEqual([k for k in tree if k.startswith("e/") and k.endswith("/index.html")], [f"e/{name}/index.html"])
        self.assertEqual(tree[f"e/{name}/index.html"], "two 2026-11-11T09:00:00Z")
        self.assertEqual(self.listed()["builds"][0]["page_commit"], "commit2")

    def test_a_new_engine_makes_a_folder_and_the_old_one_still_answers(self):
        a, b = self.site("a", "2026-11-10T09:00:00Z"), self.site("b", "2026-11-11T09:00:00Z")
        self.publish(a)
        self.publish(b)
        tree = self.tree()
        for site in (a, b):
            name = self.engine_of(site)
            with open(os.path.join(site, "build.json")) as handle:
                self.assertEqual(tree[f"e/{name}/build.json"], handle.read())
        self.assertEqual(self.listed()["newest"], self.engine_of(b))
        # the top page holds no folder's name
        self.assertNotIn(self.engine_of(a), tree["index.html"])
        self.assertNotIn(self.engine_of(b), tree["index.html"])

    def test_a_returning_engine_becomes_newest(self):
        a, b, a2 = self.site("a", "2026-11-10T09:00:00Z"), self.site("b", "2026-11-11T09:00:00Z"), self.site("a", "2026-11-12T09:00:00Z", page="back")
        for s in (a, b, a2):
            self.publish(s)
        listed = self.listed()
        self.assertEqual(listed["newest"], self.engine_of(a))
        by = {x["engine"]: x for x in listed["builds"]}
        self.assertNotIn("replaced", by[self.engine_of(a)])
        self.assertIn("replaced", by[self.engine_of(b)])
        self.assertEqual(self.tree()[f"e/{self.engine_of(a)}/index.html"], "back 2026-11-12T09:00:00Z")

    def test_removal_is_everything_under_e_that_the_list_does_not_hold(self):
        a, b = self.site("a", "2026-11-10T09:00:00Z"), self.site("b", "2026-11-10T20:00:00Z")
        self.publish(a)
        self.publish(b)  # a is replaced on 10 November
        self.put(os.path.join(self.server, "e", "straycafe00000000", "module", "x.wasm"), "left by a failed deploy")
        self.publish(self.site("b", "2026-11-17T23:00:00Z"))  # seven days later: kept, and the stray goes
        tree = self.tree()
        name_a = self.engine_of(a)
        self.assertIn(f"e/{name_a}/module/sim_web.js", tree)
        self.assertFalse([k for k in tree if "straycafe" in k])
        self.publish(self.site("b", "2026-11-18T00:00:00Z"))  # eight days: a goes
        tree = self.tree()
        self.assertEqual([k for k in tree if f"e/{name_a}/" in k], [f"e/{name_a}/index.html"])
        self.assertIn("../../", tree[f"e/{name_a}/index.html"])
        self.assertLess(len(tree[f"e/{name_a}/index.html"]), 600)
        self.assertEqual(names(self.listed()), [self.engine_of(b)])
        self.assertIn(f"e/{self.engine_of(b)}/module/sim_web_bg.wasm", tree)
        # the stub stays at the next merge
        self.publish(self.site("b", "2026-11-19T00:00:00Z"))
        self.assertIn(f"e/{name_a}/index.html", self.tree())

    def test_a_list_that_cannot_be_read_changes_nothing(self):
        a = self.site("a", "2026-11-10T09:00:00Z")
        self.publish(a)
        self.put(os.path.join(self.server, "builds.json"), "{ not a list")
        before = self.tree()
        self.publish(self.site("b", "2026-11-11T09:00:00Z"), expect=1)
        self.assertEqual(self.tree(), before)

    def test_a_host_that_says_there_is_no_list_over_a_server_that_holds_engines_changes_nothing(self):
        self.publish(self.site("a", "2026-11-10T09:00:00Z"))
        os.remove(os.path.join(self.server, "builds.json"))
        before = self.tree()
        self.publish(self.site("b", "2026-11-11T09:00:00Z"), expect=1)
        self.assertEqual(self.tree(), before)

    def test_an_older_build_is_never_put_over_a_newer_one(self):
        self.publish(self.site("a", "2026-11-10T09:00:00Z"))
        before = self.tree()
        self.publish(self.site("b", "2026-11-10T09:00:00Z"))  # not after: by no second
        self.publish(self.site("b", "2026-10-01T09:00:00Z"))  # a month before
        self.assertEqual(self.tree(), before)


if __name__ == "__main__":
    unittest.main(verbosity=2)
