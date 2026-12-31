# Comparing with other apps

These scripts produced the numbers below and in the main README. They need a Mac with a second screen, Xcode's command line tools, Python 3, Node 22 or later, and permission for your terminal to record the screen. Nothing is shown on the built-in screen.

They know Hematite, [Obsidian](https://obsidian.md), [Scoria](https://github.com/RAGTUX-COM/Scoria) and [Bloodstone](https://github.com/TPAteeq/bloodstone). Name the ones you want. Use separate copies of the apps, not the ones you work in. The scripts start and stop them by process, and give each a settings folder and notes of its own.

```sh
APPS="/tmp/apps/Hematite.app /tmp/apps/Obsidian.app /tmp/apps/Scoria.app /tmp/apps/Bloodstone.app"
WORK=/tmp/bench; NOTES=1000
X=-1900; Y=100      # where to put the windows, in points from the main screen's top left

mac/build.sh /tmp/apps
python3 bench/setup.py $WORK $NOTES $X $Y $APPS
python3 bench/compare.py launch $WORK $NOTES 7 $X $Y $APPS
python3 bench/compare.py rest $WORK $NOTES 3 $X $Y $APPS
python3 bench/rename.py $WORK $NOTES 5 $X $Y /tmp/apps/Hematite.app /tmp/apps/Obsidian.app
```

In zsh, write `${=APPS}` for `$APPS`. Wait a few minutes after `setup.py` before you time anything. Right after 20,000 new files were written, launches stalled for up to 5 seconds, so that set was thrown away and timed again.

## Results

Four apps were timed with the same notes and the same note open: Hematite, [Obsidian](https://obsidian.md) 1.16.2, and two young native apps that also open Obsidian vaults. [Scoria](https://github.com/RAGTUX-COM/Scoria) 0.9.0 is written in Rust, and [Bloodstone](https://github.com/TPAteeq/bloodstone) 0.3.1 in Blood.

- Hematite opens a vault in about half the time Obsidian takes. It needs about a fifth of the memory with 1,000 notes, and a sixth with 10,000.
- Bloodstone opens as fast as Hematite, or slightly faster, and needs the least memory.
- Scoria shows its window as early as those two. It shows the note later, more so in a large vault.

| | Hematite | Obsidian | Scoria | Bloodstone |
|:--|--:|--:|--:|--:|
| **1,000 notes** | | | | |
| Launch until the note is on screen | 0.64 s (0.57 to 0.83) | 1.14 s (1.09 to 1.67) | 0.83 s (0.81 to 1.05) | 0.59 s (0.56 to 0.62) |
| Launch until a window appears | 0.64 s (0.57 to 0.83) | 0.80 s (0.76 to 1.32) | 0.58 s (0.56 to 0.80) | 0.59 s (0.56 to 0.62) |
| Memory | 62 MB (62 to 62) | 286 MB (285 to 288) | 119 MB (118 to 119) | **54 MB** (54 to 54) |
| Rename a note that 330 others link to | 0.21 s (0.16 to 0.22) | 0.21 s (0.17 to 0.25) | not timed | not timed |
| **10,000 notes** | | | | |
| Launch until the note is on screen | 0.61 s (0.57 to 0.67) | 1.41 s (1.36 to 1.85) | 1.34 s (1.31 to 1.48) | 0.59 s (0.56 to 0.61) |
| Launch until a window appears | 0.61 s (0.57 to 0.67) | 0.80 s (0.75 to 1.12) | 0.59 s (0.57 to 0.79) | 0.59 s (0.56 to 0.61) |
| Memory | 94 MB (94 to 96) | 595 MB (586 to 597) | 423 MB (422 to 425) | **60 MB** (60 to 60) |
| Rename a note that 2,759 others link to | **1.35 s** (1.16 to 1.78) | 4.90 s (3.32 to 5.08) | not timed | not timed |
| **Size of the app** | **5.7 MB** | 528 MB | 77 MB | 17.5 MB |

Each number is a median, with the lowest and highest in brackets. Bold marks a clear lead. Launches were timed 7 times, renames 5 times and memory 3 times, and the apps took turns. The Mac was an M4 Pro with 24 GB running macOS 27.3. The Mac was also copying large files during the test, so expect shorter times on a quiet one.

- The other three do more. Obsidian has plugins, search and tabs in the window, embeds, canvas, sync and phone apps. Scoria has tabs, split panes, search, canvas and a PDF viewer, and also runs on Linux and Windows. Bloodstone has tabs, canvases, a calendar, and search that also reads pictures and PDFs. Part of the difference pays for that.
- Hematite and Scoria listed the linking notes beside the note. Obsidian and Bloodstone had no such panel open.
- Hematite was timed renaming from the command line, including starting up and reading the vault. Obsidian was already open.
- At rest, all four used about 0.2% of one processor core or less.

## What is measured

| Script | Measures | From | To |
|:--|:--|:--|:--|
| `compare.py launch` | Launch time | The request to open the app | The first frame that looks like the last one, seen by recording the window |
| `compare.py rest` | Memory and processor use | 12 seconds after launch | 6 seconds later, added up over the app and its helper processes |
| `rename.py` | A rename that updates links | The request | The last linking note written to disk |

## How it is kept fair

- Every app opens the same generated notes, in a window of the same size, with the same much-linked note open.
- Hematite shows the note for reading. The other three open it ready to edit. Obsidian starts without its side panels.
- The apps take turns, and each round starts with another one, so other work on the Mac slows them all.
- Every app has opened the notes once before anything is timed. Some keep an index between launches.
- A launch counts only if no other app's window covered the one being timed. The scripts say how many were repeated.
- `rename.py` counts the links on disk after each rename and stops if one is wrong. It covers Hematite and Obsidian only.
- Scoria and Bloodstone always open on the main screen. A small library, `place.m`, is loaded into them to put the window elsewhere before it is shown. The apps themselves are the released ones, unchanged.

The notes are made up by `vault.py`, and the same size always gives the same files. They favour a few much-linked notes, as real vaults do. Real notes will give other numbers.
