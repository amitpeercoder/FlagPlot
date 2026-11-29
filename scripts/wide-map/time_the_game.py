#!/usr/bin/env python3
"""Times what a game costs on a map, from outside (decision 0242, step 5,
rules 22 and 23). It changes no code and no file of the repository; it reads the
clock, which the simulation never does.

    cargo build --release -p sim-cli
    python3 scripts/wide-map/time_the_game.py SCENARIO.toml GROUP [--runs 5] [--sim-cli PATH]

GROUP is one of:
  run       `sim-cli run SCENARIO`: the whole game with both staffs at work
  replay    `sim-cli replay` of a game saved by `run --save`: the days resolved
            with what the staffs handed in, no staff asked (made once, in the
            scratch folder given by --scratch)
  open      `sim-cli mcp SCENARIO --seat allied`: from starting the program to
            the answer to `initialize`
  briefing  the same seat's first `get_briefing` call, on day 1
  trial-small, trial-standard, trial-full
            the seat's `preview` of one order on day 1 (the Allied commander's
            `set_intent` control_island of island 3), then the tool `trial`
            of that preview at the size named, as the table asks it; the time
            of the `trial` call alone is given
  written-small, written-standard, written-full
            the same, with the plan of scripts/time-table-dry-run.py written
            under the intent (Tulagi with its transports, Lunga after it and
            not before day 4)
Each run is a process of its own. It prints `uptime`'s load before the group,
then each run in seconds and the lowest, the middle and the highest.
Standard library only.
"""
import argparse
import json
import os
import subprocess
import sys
import threading
import time

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


class Seat:
    def __init__(self, cli, scenario):
        began = time.monotonic()
        self.process = subprocess.Popen([cli, "mcp", scenario, "--seat", "allied"], stdin=subprocess.PIPE,
                                        stdout=subprocess.PIPE, text=True, cwd=ROOT)
        self.number = 0
        self.over = False
        # A call that runs longer than 20 minutes is stopped and said to have.
        self.timer = threading.Timer(1200, self.stop)
        self.timer.daemon = True
        self.timer.start()
        self.request("initialize", {"protocolVersion": "2025-06-18", "capabilities": {},
                                    "clientInfo": {"name": "time-the-game", "version": "0"}})
        self.opened = time.monotonic() - began
        self.process.stdin.write(json.dumps({"jsonrpc": "2.0", "method": "notifications/initialized"}) + "\n")
        self.process.stdin.flush()

    def stop(self):
        self.over = True
        self.process.kill()

    def request(self, method, params):
        self.number += 1
        self.process.stdin.write(json.dumps({"jsonrpc": "2.0", "id": self.number, "method": method, "params": params}) + "\n")
        self.process.stdin.flush()
        line = self.process.stdout.readline()
        if self.over or not line:
            print("STOPPED: the call ran longer than 20 minutes (1200 s) and was stopped", flush=True)
            sys.exit(2)
        return json.loads(line)

    def call(self, tool, arguments, parse=True):
        reply = self.request("tools/call", {"name": tool, "arguments": arguments})
        result = reply.get("result", {})
        text = "".join(part.get("text", "") for part in result.get("content", []))
        if "error" in reply or result.get("isError"):
            sys.exit(f"{tool} was refused: {reply.get('error', {}).get('message') or text}")
        return json.loads(text) if parse else text

    def close(self):
        self.timer.cancel()
        self.process.stdin.close()
        self.process.wait(600)


def timed(function):
    began = time.monotonic()
    value = function()
    return time.monotonic() - began, value


def trial_of(cli, scenario, size, written):
    seat = Seat(cli, scenario)
    order = seat.call("preview", {"command": "set_intent", "intent_kind": "control_island", "island": 3})["intent"]
    if written:
        listed = seat.call("list_forces", {})
        force = [int(f["task_force"]["handle"].split(":")[1]) for f in listed["task_forces"]
                 if f["task_force"]["name"] == "Placeholder transports, Tulagi"][0]
        bases = {b["base"]["name"]: int(b["base"]["handle"].split(":")[1]) for b in seat.call("list_bases", {})["enemy_bases"]}
        shown = seat.call("preview", {"command": "set_intent", "intent": order, "intent_kind": "control_island", "island": 3, "under": [
            {"intent": order + 1, "intent_kind": "take_place", "base": bases["Tulagi"],
             "limits": [{"limit": "forces", "task_forces": [force], "ships": []}]},
            {"intent": order + 2, "intent_kind": "take_place", "base": bases["Lunga"],
             "limits": [{"limit": "not_before", "from_day": 4}, {"limit": "after", "other_intent": order + 1}]}]})
    else:
        shown = seat.call("preview", {"command": "set_intent", "intent": order, "intent_kind": "control_island", "island": 3})
    taken, answer = timed(lambda: seat.call("trial", {"preview": shown["preview"], "size": size}))
    seat.close()
    return taken, "%s worlds of %s days" % (answer["asked"]["worlds"], answer["asked"]["days"])


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("scenario")
    parser.add_argument("group")
    parser.add_argument("--runs", type=int, default=5)
    parser.add_argument("--sim-cli", default="target/release/sim-cli")
    parser.add_argument("--scratch", default="/private/tmp/claude-501/s5")
    args = parser.parse_args()
    cli = os.path.abspath(os.path.join(ROOT, args.sim_cli))
    print("load before the group:", subprocess.run(["uptime"], capture_output=True, text=True).stdout.strip(), flush=True)
    times, note = [], ""
    saved = os.path.join(args.scratch, os.path.basename(args.scenario) + ".save.json")
    if args.group == "replay" and not os.path.exists(saved):
        subprocess.run([cli, "run", args.scenario, "--save", saved], cwd=ROOT, check=True, stdout=subprocess.DEVNULL)
    for _ in range(args.runs):
        if args.group == "run":
            taken, _ = timed(lambda: subprocess.run([cli, "run", args.scenario], cwd=ROOT, check=True, stdout=subprocess.DEVNULL))
        elif args.group == "replay":
            taken, _ = timed(lambda: subprocess.run([cli, "replay", saved], cwd=ROOT, check=True, stdout=subprocess.DEVNULL))
        elif args.group == "open":
            seat = Seat(cli, args.scenario)
            taken = seat.opened
            seat.close()
        elif args.group == "briefing":
            seat = Seat(cli, args.scenario)
            taken, _ = timed(lambda: seat.call("get_briefing", {}, parse=False))
            seat.close()
        elif args.group.split("-")[0] in ("trial", "written"):
            kind, size = args.group.split("-")
            taken, note = trial_of(cli, args.scenario, size, kind == "written")
        else:
            sys.exit("no such group: " + args.group)
        times.append(taken)
        print(f"  {taken:.3f} s", flush=True)
    s = sorted(times)
    print(f"{args.group}: lowest {s[0]:.3f} s, middle {s[len(s) // 2]:.3f} s, highest {s[-1]:.3f} s  ({note})")


if __name__ == "__main__":
    main()
