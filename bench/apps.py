"""The apps that can be compared, and how each is made to open Hub.md at the same place.

WORK/NOTES/APP/notes is the app's own copy of the made-up notes, and WORK/NOTES/APP/home the folder it
keeps its settings in, so what you use yourself is never touched.
"""
import ctypes
import json
import pathlib
import subprocess
import sys
import time

SIZE = (1200, 780)
OBSIDIAN_VAULT = "aaaaaaaaaaaaaaaa"


def main_height():
    """The main screen's height. Settings that count upwards start from its lower edge."""
    cg = ctypes.CDLL("/System/Library/Frameworks/CoreGraphics.framework/CoreGraphics")
    return cg.CGDisplayPixelsHigh(cg.CGMainDisplayID())


def bottom(y):
    return main_height() - y - SIZE[1]


def hematite(place, x, y):
    memory = place / "home" / "Library" / "Application Support" / "Hematite"
    memory.mkdir(parents=True, exist_ok=True)
    frame = {"x": x, "y": bottom(y), "w": SIZE[0], "h": SIZE[1]}
    (memory / "session.json").write_text(json.dumps({"vault": str(place / "notes"), "note": "Hub.md", "frame": frame}))
    return [f"HOME={place / 'home'}"], []


def obsidian(place, x, y):
    home, settings = place / "home", place / "notes" / ".obsidian"
    home.mkdir(exist_ok=True)
    settings.mkdir(exist_ok=True)
    (home / "obsidian.json").write_text(json.dumps({
        "vaults": {OBSIDIAN_VAULT: {"path": str(place / "notes"), "ts": 0, "open": True}}, "updateDisabled": True}))
    (home / f"{OBSIDIAN_VAULT}.json").write_text(json.dumps({"x": x, "y": y, "width": SIZE[0], "height": SIZE[1]}))
    leaf = {"id": "note", "type": "leaf", "state": {"type": "markdown", "state": {"file": "Hub.md", "mode": "source", "source": False}}}
    (settings / "workspace.json").write_text(json.dumps({
        "main": {"id": "main", "type": "split", "direction": "vertical", "children": [{"id": "tabs", "type": "tabs", "children": [leaf]}]},
        "active": "note"}))
    return [], [f"--user-data-dir={home}", "--use-mock-keychain"]


def placed(place, x, y):
    """For an app that always opens on the main screen: place.m moves its window before it is shown."""
    (place / "home").mkdir(exist_ok=True)
    return [f"HOME={place / 'home'}", f"DYLD_INSERT_LIBRARIES={place.parent.parent / 'place.dylib'}",
            f"PLACE={x} {bottom(y)} {SIZE[0]} {SIZE[1]}", f"PLACE_LOG={place / 'place.log'}"]


def scoria(place, x, y):
    return placed(place, x, y), [str(place / "notes"), "--note", "Hub.md", "--size", f"{SIZE[0]}x{SIZE[1]}"]


def bloodstone(place, x, y):
    return placed(place, x, y), [str(place / "notes"), "--edit", "--note", "Hub.md", "--size", f"{SIZE[0]}x{SIZE[1]}"]


KNOWN = {"Hematite": hematite, "Obsidian": obsidian, "Scoria": scoria, "Bloodstone": bloodstone}


def name_of(app):
    name = pathlib.Path(app).stem
    if name not in KNOWN:
        sys.exit(f"{app}: expected one of {', '.join(KNOWN)}")
    return name


def start(work, app, notes, x, y, seconds, png, more=()):
    """Opens `app` with Hub.md, as it was after setup.py, and says when things appeared."""
    place = work / str(notes) / name_of(app)
    if not (place / "notes" / "Hub.md").exists():
        # Without this note an app would open an empty window, and look better than it is.
        sys.exit(f"{place / 'notes'} has lost Hub.md, the note every app opens. Run setup.py again.")
    env, args = KNOWN[name_of(app)](place, x, y)
    command = [str(work / "launch"), str(app), str(seconds), str(x), str(y), *map(str, SIZE), str(png)]
    for item in env:
        command += ["--env", item]
    out = subprocess.run(command + ["--", *args, *more], capture_output=True, text=True)
    if out.returncode:
        sys.exit(f"{app}: {out.stderr.strip()}")
    return json.loads(out.stdout)


def family(pid):
    """A process and all that it started."""
    pairs = [tuple(map(int, l.split())) for l in subprocess.check_output(["ps", "-axo", "pid=,ppid="], text=True).splitlines()]
    found = [pid]
    for parent in found:
        found += [child for child, above in pairs if above == parent]
    return found


def stop(pid):
    everyone = family(pid)
    subprocess.run(["kill", "-TERM", str(pid)])
    for _ in range(300):
        if not any(subprocess.run(["kill", "-0", str(p)], capture_output=True).returncode == 0 for p in everyone):
            return
        time.sleep(0.1)
    sys.exit(f"process {pid} did not end")
