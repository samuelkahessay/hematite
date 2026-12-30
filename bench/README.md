# Comparing with Obsidian

These scripts produced the numbers in the main README. They need a Mac with a second screen, Xcode's command line tools, Python 3, Node 22 or later, and permission for your terminal to record the screen. Nothing is shown on the built-in screen.

Use a separate copy of Obsidian, not the one you work in. The scripts start and stop it by process, and give it a settings folder of its own.

```sh
APP=/tmp/build/Hematite.app; OBSIDIAN=/tmp/obsidian/Obsidian.app; WORK=/tmp/bench
X=-1900; Y=100      # where to put the windows, in points from the main screen's top left

mac/build.sh /tmp/build
python3 bench/setup.py $OBSIDIAN $WORK 1000 $X $Y
python3 bench/compare.py launch $APP $OBSIDIAN $WORK 1000 7 $X $Y
python3 bench/compare.py rest $APP $OBSIDIAN $WORK 1000 3 $X $Y
python3 bench/rename.py $APP/Contents/MacOS/hematite $OBSIDIAN $WORK 1000 5 $X $Y
```

Wait a few minutes after `setup.py` before you time anything. Right after 20,000 new files were written, launches of both apps stalled for up to 5 seconds, so that set was thrown away and timed again.

## What is measured

| Script | Measures | From | To |
|:--|:--|:--|:--|
| `compare.py launch` | Launch time | The request to open the app | The first frame that looks like the last one, seen by recording the window |
| `compare.py rest` | Memory and processor use | 12 seconds after launch | 6 seconds later, added up over the app and its helper processes |
| `rename.py` | A rename that updates links | The request | The last linking note written to disk |

## How it is kept fair

- Both apps open the same generated notes, in a window of the same size, with the same much-linked note open.
- The apps take turns, so other work on the Mac slows both.
- Obsidian has read the notes once before anything is timed. It keeps an index between launches. Hematite does not, and reads every note each time.
- A launch counts only if no other app's window covered the one being timed. The scripts say how many were repeated.
- `rename.py` counts the links on disk after each rename and stops if one is wrong.

The notes are made up by `vault.py`, and the same size always gives the same files. They favour a few much-linked notes, as real vaults do. Real notes will give other numbers.
