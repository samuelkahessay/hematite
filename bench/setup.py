"""Prepares the comparison: setup.py WORK NOTES X Y APP...

Writes the same made-up notes for each app under WORK/NOTES/APP, and opens each app once, since some keep
what they learned for later launches. See apps.py for the apps and their settings.
"""
import pathlib
import subprocess
import sys

from apps import name_of, start, stop

HERE = pathlib.Path(__file__).parent


def main():
    work, notes, x, y, *apps = sys.argv[1:]
    work = pathlib.Path(work).resolve()
    work.mkdir(parents=True, exist_ok=True)
    subprocess.run(["swiftc", "-O", HERE / "launch.swift", "-o", work / "launch"], check=True)
    subprocess.run(["clang", "-dynamiclib", "-fobjc-arc", "-framework", "AppKit", HERE / "place.m", "-o", work / "place.dylib"], check=True)
    for app in apps:
        place = work / notes / name_of(app)
        if place.exists():
            sys.exit(f"{place} is already there")
        subprocess.run([sys.executable, HERE / "vault.py", place / "notes", notes], check=True)
        first = start(work, app, notes, int(x), int(y), 10 + int(notes) / 500, work / f"first-{name_of(app)}.png")
        stop(first["pid"])
        print(f"ready: {place}")


if __name__ == "__main__":
    main()
