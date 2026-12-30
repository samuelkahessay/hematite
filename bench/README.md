# Comparing with other apps

These scripts produced the numbers in the main README. They need a Mac with a second screen, Xcode's command line tools, Python 3, Node 22 or later, and permission for your terminal to record the screen. Nothing is shown on the built-in screen.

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
