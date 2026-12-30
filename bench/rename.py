"""Times renaming one much-linked note in this app and in Obsidian, on the same made-up notes.

    rename.py WORK NOTES RUNS X Y HEMATITE_APP OBSIDIAN_APP

Each time runs from the request to the moment the last linking note was rewritten on disk. This app is
timed as a whole command, so its time includes starting up and reading every note. Obsidian is timed
already open, with its links loaded. After every rename the notes on disk are counted: none may still
link to the old name, and as many must link to the new one. Run setup.py first.
"""
import json
import os
import pathlib
import statistics
import subprocess
import sys
import time

from apps import start, stop

PORT = "9333"


def linking(folder, title):
    """The notes that link to a title, by their text. Case does not matter in a link."""
    mark = f"[[{title}]]".lower()
    return [p for p in folder.rglob("*.md") if mark in p.read_text().lower()]


def check(folder, old, new, count):
    left, moved = linking(folder, old), linking(folder, new)
    if left or len(moved) != count or not (folder / f"{new}.md").exists():
        sys.exit(f"{folder}: {len(left)} notes still link to {old}, {len(moved)} of {count} link to {new}")
    return max(p.stat().st_mtime for p in moved)


def ask(code):
    out = subprocess.run(["node", str(pathlib.Path(__file__).with_name("ask.mjs")), PORT, code], capture_output=True, text=True)
    if out.returncode:
        sys.exit(f"Obsidian: {out.stderr.strip()}")
    return json.loads(out.stdout)


def main():
    work, notes, runs, x, y, hematite, obsidian = sys.argv[1:]
    here = pathlib.Path(work).resolve()
    program = pathlib.Path(hematite) / "Contents" / "MacOS" / "hematite"
    ours, theirs = (here / notes / name / "notes" for name in ("Hematite", "Obsidian"))
    env = dict(os.environ, HOME=str(ours.parent / "home"))
    count = len(linking(ours, "Hub"))
    names = ["Hub"] + [f"Hub {i}" for i in range(1, int(runs))] + ["Hub"]
    settings = theirs / ".obsidian" / "app.json"
    before = settings.read_text() if settings.exists() else "{}"
    settings.write_text(json.dumps({"alwaysUpdateLinks": True}))
    app = start(here, obsidian, notes, int(x), int(y), 8, here / "rename.png", [f"--remote-debugging-port={PORT}"])
    times = {"ours": [], "obsidian": []}
    try:
        for old, new in zip(names, names[1:]):
            began = time.time()
            done = subprocess.run([program, "move", str(ours), f"{old}.md", f"{new}.md"], capture_output=True, text=True, env=env)
            ended = time.time()
            if done.returncode:
                sys.exit(f"ours: {done.stderr.strip()}")
            check(ours, old, new, count)
            times["ours"].append(ended - began)

            began = ask(f"""const from = Date.now();
                await app.fileManager.renameFile(app.vault.getAbstractFileByPath({json.dumps(old + ".md")}), {json.dumps(new + ".md")});
                return from;""") / 1000
            time.sleep(1)
            times["obsidian"].append(check(theirs, old, new, count) - began)
            time.sleep(1)
    finally:
        stop(app["pid"])
        settings.write_text(before)
    (here / f"rename-{notes}.json").write_text(json.dumps({"links": count, **times}, indent=1))
    print(f"renaming a note that {count} of {notes} notes link to")
    for side, found in times.items():
        print(f"  {side:<10} median {statistics.median(found):6.2f} s   range {min(found):.2f} to {max(found):.2f}, {len(found)} runs, every link checked")


if __name__ == "__main__":
    main()
