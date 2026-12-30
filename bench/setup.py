"""Prepares the comparison: setup.py OBSIDIAN WORK NOTES X Y

Writes the same made-up notes for each app under WORK/NOTES, sets both apps to reopen "Hub.md" in a
window at X Y, and lets Obsidian read the notes once, since it keeps what it learned for later
launches. Obsidian gets a settings folder of its own, so the one you use is never touched.

    notes, profile    Obsidian's copy of the notes, and its settings
    ours, home        this app's copy of the notes, and its settings
"""
import json
import pathlib
import subprocess
import sys

from compare import start, stop

HERE = pathlib.Path(__file__).parent
VAULT = "aaaaaaaaaaaaaaaa"


def main():
    obsidian, work, notes, x, y = sys.argv[1:]
    here = pathlib.Path(work).resolve()
    place = here / notes
    if place.exists():
        sys.exit(f"{place} is already there")
    place.mkdir(parents=True)
    subprocess.run(["swiftc", "-O", HERE / "launch.swift", "-o", here / "launch"], check=True)
    for side in ("notes", "ours"):
        subprocess.run([sys.executable, HERE / "vault.py", place / side, notes], check=True)

    size = {"width": 1200, "height": 780}
    (place / "profile").mkdir()
    (place / "profile" / "obsidian.json").write_text(json.dumps({
        "vaults": {VAULT: {"path": str(place / "notes"), "ts": 0, "open": True}}, "updateDisabled": True}))
    (place / "profile" / f"{VAULT}.json").write_text(json.dumps({"x": int(x), "y": int(y), **size}))
    (place / "notes" / ".obsidian").mkdir()
    leaf = {"id": "note", "type": "leaf", "state": {"type": "markdown", "state": {"file": "Hub.md", "mode": "source", "source": False}}}
    (place / "notes" / ".obsidian" / "workspace.json").write_text(json.dumps({
        "main": {"id": "main", "type": "split", "direction": "vertical", "children": [{"id": "tabs", "type": "tabs", "children": [leaf]}]},
        "active": "note"}))

    # The app counts up from the main screen's bottom left.
    top = int(subprocess.check_output(["swift", "-e", "import CoreGraphics; print(Int(CGDisplayBounds(CGMainDisplayID()).height))"], text=True))
    memory = place / "home" / "Library" / "Application Support" / "Hematite"
    memory.mkdir(parents=True)
    frame = {"x": int(x), "y": top - int(y) - size["height"], "w": size["width"], "h": size["height"]}
    (memory / "session.json").write_text(json.dumps({"vault": str(place / "ours"), "note": "Hub.md", "frame": frame}))

    first = start(here, obsidian, 10 + int(notes) / 500, x, y, here / "first.png", [], [f"--user-data-dir={place / 'profile'}", "--use-mock-keychain"])
    stop(first["pid"])
    print(f"ready: {place}")


if __name__ == "__main__":
    main()
