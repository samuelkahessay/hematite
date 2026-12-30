"""Times this app beside Obsidian on the same made-up notes.

    compare.py launch|rest APP OBSIDIAN WORK NOTES RUNS X Y

launch  from a click to a window that has stopped changing, with the last note reopened
rest    memory and processor use of each app and all its helper processes, 12 s after launch

The two apps take turns, so a busy moment slows both. WORK/NOTES holds what each app starts from; see
README.md here. X Y places the windows, in points from the main screen's top left, on a screen that is
not the built-in one. A run is repeated when another window covered the app.
"""
import ctypes
import json
import pathlib
import statistics
import subprocess
import sys
import time

lib = ctypes.CDLL("/usr/lib/libproc.dylib")
TICK = 125 / 3 / 1e9  # seconds in one unit of the kernel's processor time on Apple silicon


def usage(pid):
    """Memory in bytes, as Activity Monitor counts it, and processor seconds."""
    raw = (ctypes.c_uint64 * 64)()
    if lib.proc_pid_rusage(pid, 2, ctypes.byref(raw)) != 0:
        return 0, 0.0
    return raw[9], (raw[2] + raw[3]) * TICK


def family(pid):
    pairs = [tuple(map(int, l.split())) for l in subprocess.check_output(["ps", "-axo", "pid=,ppid="], text=True).splitlines()]
    found = [pid]
    for parent in found:
        found += [child for child, above in pairs if above == parent]
    return found


def start(here, app, seconds, x, y, png, env, args):
    command = [str(here / "launch"), str(app), str(seconds), str(x), str(y), "1200", "780", str(png)]
    for item in env:
        command += ["--env", item]
    out = subprocess.run(command + ["--", *args], capture_output=True, text=True)
    if out.returncode:
        sys.exit(f"{app}: {out.stderr.strip()}")
    return json.loads(out.stdout)


def stop(pid):
    everyone = family(pid)
    subprocess.run(["kill", "-TERM", str(pid)])
    for _ in range(300):
        if not any(subprocess.run(["kill", "-0", str(p)], capture_output=True).returncode == 0 for p in everyone):
            return
        time.sleep(0.1)
    sys.exit(f"process {pid} did not end")


def show(name, unit, values):
    print(f"  {name:<26} median {statistics.median(values):8.2f} {unit:<3} range {min(values):.2f} to {max(values):.2f}, {len(values)} runs")


def main():
    what, ours, theirs, work, notes, runs, x, y = sys.argv[1:]
    here = pathlib.Path(work).resolve()
    place = here / notes
    sides = {
        "ours": (ours, [f"HOME={place / 'home'}"], []),
        "obsidian": (theirs, [], [f"--user-data-dir={place / 'profile'}", "--use-mock-keychain"]),
    }
    # Without this note an app would open an empty window, and look better than it is.
    for folder in ("ours", "notes"):
        if not (place / folder / "Hub.md").exists():
            sys.exit(f"{place / folder} has lost Hub.md, the note both apps open. Run setup.py again.")
    results = {side: [] for side in sides}
    again = 0
    while min(map(len, results.values())) < int(runs):
        for side, (app, env, args) in sides.items():
            if len(results[side]) == int(runs):
                continue
            run = start(here, app, 12 if what == "rest" else 3.2 if int(notes) <= 1000 else 7, x, y, here / f"{side}-{notes}.png", env, args)
            if what == "rest":
                pids = family(run["pid"])
                before = [usage(p) for p in pids]
                time.sleep(6)
                after = [usage(p) for p in pids]
                run |= {"processes": len(pids), "memory": sum(m for m, _ in after) / 1e6,
                        "processor": 100 * (sum(c for _, c in after) - sum(c for _, c in before)) / 6}
            stop(run["pid"])
            time.sleep(0.4)
            if run["covered"] or run["stole_focus"] or run["window_ms"] is None:
                again += 1
                if again > 10:
                    sys.exit("too many runs were covered by another window")
                continue
            results[side].append(run)
    (here / f"{what}-{notes}.json").write_text(json.dumps(results, indent=1))
    for side, found in results.items():
        print(f"{side}, {notes} notes")
        if what == "launch":
            show("window on screen", "s", [r["window_ms"] / 1000 for r in found])
            show("finished drawing", "s", [r["complete_ms"] / 1000 for r in found])
        else:
            show("memory", "MB", [r["memory"] for r in found])
            show("processor at rest", "%", [r["processor"] for r in found])
            print(f"  processes {sorted({r['processes'] for r in found})}")
    print(f"runs repeated: {again}")


if __name__ == "__main__":
    main()
