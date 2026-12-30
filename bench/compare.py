"""Times the apps beside each other on the same made-up notes.

    compare.py launch|rest WORK NOTES RUNS X Y APP...

launch  from a click to a window that has stopped changing, with the last note reopened
rest    memory and processor use of each app and all its helper processes, 12 s after launch

The apps take turns, and each round starts with another one, so a busy moment slows them all. Run setup.py
first. X Y places the windows, in points from the main screen's top left, on a screen that is not the
built-in one. A run is repeated when another window covered the app.
"""
import ctypes
import json
import pathlib
import statistics
import sys
import time

from apps import family, name_of, start, stop

lib = ctypes.CDLL("/usr/lib/libproc.dylib")
TICK = 125 / 3 / 1e9  # seconds in one unit of the kernel's processor time on Apple silicon


def usage(pid):
    """Memory in bytes, as Activity Monitor counts it, and processor seconds."""
    raw = (ctypes.c_uint64 * 64)()
    if lib.proc_pid_rusage(pid, 2, ctypes.byref(raw)) != 0:
        return 0, 0.0
    return raw[9], (raw[2] + raw[3]) * TICK


def measure(what, work, app, notes, x, y):
    seconds = 12 if what == "rest" else 3.2 if int(notes) <= 1000 else 7
    run = start(work, app, notes, x, y, seconds, work / f"{name_of(app)}-{notes}.png")
    if what == "rest":
        pids = family(run["pid"])
        before = [usage(p) for p in pids]
        time.sleep(6)
        after = [usage(p) for p in pids]
        run |= {"processes": len(pids), "memory": sum(m for m, _ in after) / 1e6,
                "processor": 100 * (sum(c for _, c in after) - sum(c for _, c in before)) / 6}
    stop(run["pid"])
    time.sleep(0.4)
    return run


def show(name, unit, values):
    print(f"  {name:<26} median {statistics.median(values):8.2f} {unit:<3} range {min(values):.2f} to {max(values):.2f}, {len(values)} runs")


def main():
    what, work, notes, runs, x, y, *apps = sys.argv[1:]
    work = pathlib.Path(work).resolve()
    results = {name_of(app): [] for app in apps}
    again = 0
    for turn in range(int(runs)):
        for app in apps[turn % len(apps):] + apps[:turn % len(apps)]:
            while True:
                run = measure(what, work, app, notes, int(x), int(y))
                if not (run["covered"] or run["stole_focus"] or run["window_ms"] is None):
                    break
                again += 1
                if again > 10:
                    sys.exit("too many runs were covered by another window")
            results[name_of(app)].append(run)
    (work / f"{what}-{notes}.json").write_text(json.dumps(results, indent=1))
    for name, found in results.items():
        print(f"{name}, {notes} notes")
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
