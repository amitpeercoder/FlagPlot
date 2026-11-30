#!/usr/bin/env python3
"""Makes the site's NOTICE (decision 0229, ruling 41): every third-party thing
the browser's site ships, its version, its copyright and its licence text.
Called by `scripts/web/build.sh` with the folder of the site:

    python3 -I scripts/web/notice.py target/web/site

The licence texts are read from the files `table/vendor/vendor.toml` names (the
check holds those to their SHA-256), so the notice cannot drift from them; the
Rust crates' texts are read from `web/notice-crates.txt`. It stops if the
licence files `vendor.toml` names are not the ones listed here, if the crates
in `web/notice-crates.txt` are not the ones cargo compiles into the module, or
if the toolchain of `rust-toolchain.toml` is not named there, so a new thing
cannot ship without its notice. It needs `cargo` on the path.
"""

import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
VENDOR = os.path.join(ROOT, "table", "vendor")
RULE = "=" * 72

# (name, the files it is shipped as, its licence file under table/vendor/)
FONTS = [
    ("Barlow Condensed", "vendor/fonts/barlow-condensed-*.woff2", "licences/Barlow-Condensed-OFL.txt"),
    ("Courier Prime", "vendor/fonts/courier-prime-*.woff2", "licences/Courier-Prime-OFL.txt"),
    ("Libre Caslon Text", "vendor/fonts/libre-caslon-text-*.woff2", "licences/Libre-Caslon-Text-OFL.txt"),
]


def read(path):
    with open(path, encoding="utf-8") as handle:
        return handle.read().rstrip()


def compiled_crates():
    """The crates cargo compiles into the module: sim-web's normal dependencies for the
    browser's target, not going under a proc-macro, the workspace's own left out."""
    tree = subprocess.run(
        ["cargo", "tree", "--locked", "-p", "sim-web", "--target", "wasm32-unknown-unknown",
         "-e", "normal", "--prefix", "depth", "--format", "{p}"],
        cwd=ROOT, check=True, capture_output=True, text=True).stdout
    found, cut = set(), None
    for line in tree.splitlines():
        m = re.match(r"(\d+)(\S+) v(\S+)(.*)", line)
        depth = int(m.group(1))
        if cut is not None and depth > cut:
            continue
        cut = None
        if "(proc-macro)" in m.group(4):
            cut = depth
        elif "(/" not in m.group(4):
            found.add(f"{m.group(2)} {m.group(3)}")
    return found


def main(out):
    toml = read(os.path.join(VENDOR, "vendor.toml"))
    named = set(re.findall(r'^licence_file = "([^"]+)"', toml, re.M))
    ours = {"licences/three.js-LICENSE.txt"} | {f[2] for f in FONTS}
    if named != ours:
        sys.exit(f"vendor.toml and notice.py disagree on licence files: {sorted(named ^ ours)}; add them to NOTICE")
    three = re.search(r'^\[three\]\nname = "([^"]+)"\nversion = "([^"]+)"', toml, re.M)

    crates = read(os.path.join(ROOT, "web", "notice-crates.txt"))
    listed = set(re.findall(r"^={72}\n(\S+ \S+)\n", crates, re.M))
    built = compiled_crates()
    if listed != built:
        sys.exit(f"web/notice-crates.txt and cargo disagree on the crates in the module: {sorted(listed ^ built)}")
    channel = re.search(r'^channel = "([^"]+)"', read(os.path.join(ROOT, "rust-toolchain.toml")), re.M).group(1)
    if f"toolchain {channel}" not in crates:
        sys.exit(f"web/notice-crates.txt does not name the toolchain {channel} of rust-toolchain.toml")

    parts = [
        "NOTICE\n\nFlag Plot's browser build ships the files below. The first section names the\n"
        "project's own; every section after it is a third-party thing, with its version,\n"
        "where it was taken from and its licence, and the licence text follows.\n",
        f"{RULE}\nThe project's own files\n"
        "index.html, door.js, worker.js, build.json, scenarios.json, directives/*.json and pack.json\n"
        "(the page, its scripts, the list of games, the directives and the data of the\n"
        "games), chart/*.json (the charts, see Data below), module/sim_web.js and\n"
        "module/sim_web_bg.wasm (the project's code, with the Rust crates listed below),\n"
        "vendor/vendor.toml, vendor/fonts.css (written for this folder from Google Fonts'\n"
        "stylesheet), vendor/licences/ and this file, NOTICE.\n"
        "All rights reserved in the project's own work; what is another's is named below.\n",
        f"{RULE}\n{three.group(1)} {three.group(2)}  (vendor/three.min.js)\nLicence: MIT\n"
        "Source: https://cdnjs.cloudflare.com/ajax/libs/three.js/r128/three.min.js\n"
        "Licence text from: https://github.com/mrdoob/three.js/blob/r128/LICENSE\n"
        f"{'-' * 72}\n" + read(os.path.join(VENDOR, "licences", "three.js-LICENSE.txt")) + "\n",
        f"{RULE}\nFonts (vendor/fonts/, vendor/fonts.css)\nThe font files are the woff2 files that Google Fonts served for these families\n"
        "(addresses and SHA-256 in vendor/vendor.toml). Each family is licensed under\n"
        "the SIL Open Font License, Version 1.1, whose text is in each family's file\n"
        "below. The fonts are shipped unmodified, with their licence text; they are\n"
        "not sold on their own.\n",
    ]
    for name, files, lic in FONTS:
        parts.append(f"{RULE}\n{name}  ({files})\nLicence: SIL Open Font License 1.1\n{'-' * 72}\n" + read(os.path.join(VENDOR, lic)) + "\n")
    parts.append(
        f"{RULE}\nData\n"
        "The coasts of the charts of real seas (chart/south_pacific.json, chart/midway.json)\n"
        "are cut from Natural Earth's 1:10m land and minor islands, version 5.1.1\n"
        "(https://www.naturalearthdata.com), which is in the public domain, and the hex\n"
        "maps of those seas in pack.json are generated from the same. The ladder's map and\n"
        "its chart are invented and are the project's own.\n"
    )
    parts.append(crates + "\n")
    with open(os.path.join(out, "NOTICE"), "w", encoding="utf-8") as handle:
        handle.write("\n".join(parts))


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit("usage: notice.py SITE_FOLDER")
    main(sys.argv[1])
