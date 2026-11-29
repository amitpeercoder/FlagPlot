#!/usr/bin/env python3
"""Makes the site's NOTICE (decision 0229, ruling 41): every third-party thing
the browser's site ships, its version, its copyright and its licence text.
Called by `scripts/web/build.sh` with the folder of the site:

    python3 -I scripts/web/notice.py target/web/site

The licence texts are read from the files `table/vendor/vendor.toml` names (the
check holds those to their SHA-256), so the notice cannot drift from them; the
Rust crates' texts are read from `web/notice-crates.txt`. It stops if the
licence files `vendor.toml` names are not the ones listed here, so a new
vendored thing cannot ship without its notice.
"""

import os
import re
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
    with open(path) as handle:
        return handle.read().rstrip()


def main(out):
    toml = read(os.path.join(VENDOR, "vendor.toml"))
    named = set(re.findall(r'^licence_file = "([^"]+)"', toml, re.M))
    ours = {"licences/three.js-LICENSE.txt"} | {f[2] for f in FONTS}
    if named != ours:
        sys.exit(f"vendor.toml and notice.py disagree on licence files: {sorted(named ^ ours)}; add them to NOTICE")
    three = re.search(r'^\[three\]\nname = "([^"]+)"\nversion = "([^"]+)"', toml, re.M)
    parts = [
        "NOTICE\n\nFlag Plot's browser build ships the third-party things below. Each is\n"
        "listed with its version, where it was taken from and its licence, and the\n"
        "licence text follows. The project's own files (the game's code, its\n"
        "scenarios, reference figures and directives) are not listed.\n",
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
        "The coasts of the charts (chart/*.json) are cut from Natural Earth's 1:10m land\n"
        "and minor islands (https://www.naturalearthdata.com), which is in the public\n"
        "domain. The hex maps in pack.json are generated from the same. Place names on\n"
        "the charts are the project's own rows. The scenarios, reference figures and\n"
        "directives in the pack are the project's own.\n"
    )
    parts.append(read(os.path.join(ROOT, "web", "notice-crates.txt")) + "\n")
    with open(os.path.join(out, "NOTICE"), "w") as handle:
        handle.write("\n".join(parts))


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit("usage: notice.py SITE_FOLDER")
    main(sys.argv[1])
