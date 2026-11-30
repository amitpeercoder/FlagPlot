#!/bin/sh
# Puts a built site on the server, each engine in its folder (decision 0229,
# stage 7, rulings 34, 43 and 49):
#
#     sh scripts/web/publish.sh SITE DEST LIST
#
# SITE   the built site, `target/web/site/` (with its `build.json`);
# DEST   where the site's folder is, as rsync names it: `user@host:./` (the
#        server's rrsync roots every path at the site's folder), or a folder
#        on this machine, which is how the layout is tried (see
#        `scripts/web/test_layout.py`); the shell to reach it is RSYNC_RSH;
# LIST   where the list on the site is read: an https address (read as anyone
#        may, past every cache) or a file on this machine. A list that is not
#        there is `404` or, for a file, no file.
#
# In order, and each step stops the script if it fails or is refused:
#   1. read the list. If it cannot be read, for any reason but that the host
#      says there is none, stop. If the host says there is none, the server
#      is looked at: a server that holds `e/` or a list it will not give is
#      not a server with nothing on it, and the script stops.
#   2. work the new layout out (`layout.py`): stops if the commit is not later
#      than the newest folder's page (exit 3, taken as "nothing to do").
#   3. try every copy with `--dry-run` first, so that a leave that is refused
#      is met before anything is changed.
#   4. make `e/` if it is not there; copy the build into `e/<engine>/` with
#      `--delete` inside that folder alone; look, with `--dry-run`, at what the
#      copy of the top is to delete, and stop if it names a folder the list
#      keeps; copy the top (the page, `builds.json`, a stub for each folder
#      that has gone) with `--delete` and a filter that spares the folders kept.
#      What goes is everything under `e/` that the new list does not hold.
#      The folder is copied before the list, so the list never names a folder
#      that is not there.
#   5. say, in the job's summary, how many folders are kept and their size,
#      and warn above 2 GB. Nothing is removed for the size.
#
# The leave it relies on (rsync as the restricted user: read, write and delete
# inside the site's folder, `--dry-run`, `--list-only`, filter rules) is the one
# ruling 43 says is to be confirmed on the server; see the pull request.

set -eu
cd "$(dirname "$0")/../.."

if [ "$#" -ne 3 ]; then
    echo "usage: publish.sh SITE DEST LIST" >&2
    exit 2
fi
site=${1%/}
dest=${2%/}
list_src=$3
warn_bytes=2147483648
summary=${GITHUB_STEP_SUMMARY:-/dev/stdout}
chmods="--chmod=D755,F644"

[ -f "$site/build.json" ] || { echo "publish: $site has no build.json" >&2; exit 2; }
work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT

say() { printf '%s\n' "$*" >> "$summary"; }
stop() { echo "publish: $*; nothing more is changed" >&2; say "Deploy stopped: $*. Nothing more was changed."; exit 1; }
# A trailing slash on the destination is the folder itself.
to() { printf '%s/%s' "$dest" "$1"; }

# --- 1. the list -----------------------------------------------------------
case "$list_src" in
    http://* | https://*)
        code=$(curl -sS --max-time 60 -H 'Cache-Control: no-store' -o "$work/list.json" -w '%{http_code}' "$list_src") \
            || stop "the list could not be read from $list_src"
        ;;
    *)
        if [ -f "$list_src" ]; then cp "$list_src" "$work/list.json"; code=200; else code=404; fi
        ;;
esac
case "$code" in
    200) have_list=yes ;;
    404)
        have_list=no
        # The host says there is no list. A server that already holds engines is not a
        # server with none: the answer is not to be trusted to remove them.
        rsync --list-only "$dest/" > "$work/top.txt" || stop "the server's top could not be listed"
        if awk '{print $NF}' "$work/top.txt" | grep -qx -e e -e builds.json; then
            stop "the host says there is no list, and the server holds e/ or builds.json; if a run failed before it wrote the list, remove e/ on the server by hand (/srv/flagplot/site/e) and run again"
        fi
        ;;
    *) stop "the list answered $code" ;;
esac

# --- 2. the layout ---------------------------------------------------------
stage="$work/stage"
rc=0
if [ "$have_list" = yes ]; then
    python3 -I scripts/web/layout.py plan "$site" "$stage" --list "$work/list.json" --plan "$work/plan.json" || rc=$?
else
    python3 -I scripts/web/layout.py plan "$site" "$stage" --no-list --plan "$work/plan.json" || rc=$?
fi
if [ "$rc" -eq 3 ]; then
    say "Nothing deployed: this commit is not later than the page already in the newest folder, and an older build is never put over a newer one."
    echo "publish: an older build is not put over a newer one; nothing is changed"
    exit 0
elif [ "$rc" -ne 0 ]; then
    stop "the layout could not be worked out (exit $rc)"
fi
engine=$(python3 -I -c 'import json,sys; print(json.load(open(sys.argv[1]))["folder"])' "$work/plan.json")
kept=$(python3 -I -c 'import json,sys; print("\n".join(json.load(open(sys.argv[1]))["kept"]))' "$work/plan.json")
removed=$(python3 -I -c 'import json,sys; print("\n".join(json.load(open(sys.argv[1]))["removed"]))' "$work/plan.json")
happened=$(python3 -I -c 'import json,sys; print(json.load(open(sys.argv[1]))["happened"])' "$work/plan.json")

# The rules that spare what is kept from the copy of the top's --delete.
: > "$work/spare.rules"
for name in $kept; do
    printf 'P /e/%s/***\n' "$name" >> "$work/spare.rules"
done
# The top the stage holds is the page, the list and the stubs of folders gone; `e/` itself is made first.
make_e() { rsync -d "$@" -f '+ /e/' -f '- /*' "$stage/" "$dest/"; }
copy_build() { rsync -rlzc --delete "$chmods" "$@" "$site/" "$(to "e/$engine/")"; }
copy_top() { rsync -rlzc --delete-after "$chmods" "$@" --filter=". $work/spare.rules" "$stage/" "$dest/"; }

# --- 3. try every copy without changing anything -----------------------------
mkdir -p "$stage/e"
make_e -n >/dev/null || stop "the copy that makes e/ was refused"
copy_build -n >/dev/null || stop "the copy of the build into e/$engine/ was refused"
copy_top -n -i >/dev/null || stop "the copy of the top was refused"

# --- 4. the copies, in order ---------------------------------------------------
make_e
copy_build
# What the copy of the top would delete: never a folder the list keeps.
copy_top -n -i > "$work/deleting.txt"
for name in $kept; do
    if grep -E "^\*deleting +e/$name(/|\$)" "$work/deleting.txt" >/dev/null; then
        stop "the copy of the top would delete the kept folder e/$name"
    fi
done
copy_top

# --- 5. the summary ----------------------------------------------------------
count=$(printf '%s\n' "$kept" | grep -c . || true)
gone=$(printf '%s' "$removed" | grep -c . || true)
say "Deployed engine \`$engine\` ($happened): $count folder(s) kept, $gone removed."
if rsync -r --list-only "$(to "e/")" > "$work/sizes.txt" 2>/dev/null; then
    bytes=$(awk '$1 ~ /^-/ { gsub(",", "", $2); sum += $2 } END { printf "%d", sum }' "$work/sizes.txt")
    say "The folders kept hold $((bytes / 1048576)) MB."
    if [ "$bytes" -gt "$warn_bytes" ]; then
        say "WARNING: the folders kept hold more than 2 GB. Nothing is removed for it; the days can be set again (decision 0229, question 8)."
        echo "::warning::the engine folders on the server hold more than 2 GB"
    fi
else
    say "The size of the folders kept could not be read."
fi
echo "published engine $engine ($happened); $count kept, $gone removed"
