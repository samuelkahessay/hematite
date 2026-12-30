<img src="docs/icon.png" width="96" alt="">

# Hematite

Hematite is a notes app for macOS. It opens a folder of Markdown files, lets you read, write and link them, and draws the links as a graph. It is written in [Blood](https://blood-lang.org).

Your notes stay plain `.md` files in your own folder. The only thing Hematite adds there is `.trash/`, where deleted items go.

![A note in Hematite, with the folder tree on the left and the graph of nearby notes on the right](docs/note.png)

It is named after the mineral: a smooth dark stone that leaves a red streak when you write with it.

## Speed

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
- The notes are made up. [bench/](bench/README.md) has the scripts and the method, so you can try it on your Mac.

## Install

There is no download yet. To build the app you need a Mac with Apple silicon, Xcode, and Blood 0.0.27.

```sh
mac/build.sh ~/Applications
open ~/Applications/Hematite.app
```

For the command line, link the program inside the app to a folder on your `PATH`:

```sh
ln -s ~/Applications/Hematite.app/Contents/MacOS/hematite /usr/local/bin/hematite
```

`hematite ~/Notes` opens a vault, and `hematite` alone reopens the last one. The other commands are [for agents](#for-agents) and open no window.

## Develop

`blood build hematite.main -o ./hematite --release` builds only the program.

To check a change, run `blood check`, `blood lint` and `blood test`.

Two small programs help with development:

```sh
blood build hematite.shots.main -o /tmp/hematite-shots && /tmp/hematite-shots /tmp/shots    # the interface as PNG files, drawn off screen
blood build hematite.bench.main -o /tmp/hematite-bench --release && /tmp/hematite-bench     # time the graph
```

## Keys

| Key | What it does |
|:--|:--|
| ⌘N | New note, beside the open one |
| ⌘E | Switch between reading and editing |
| ⌘G | Show or leave the graph |
| ⌘S | Save now |
| ⇧⌘O | Open a folder |
| ⇧⌘T | Choose a theme |

To rename, move or delete, right-click an item in the sidebar, or use the "…" button above a note. In the graph, scroll to zoom, hold Shift and scroll to pan sideways, and drag to move a note or the whole picture.

## Themes

Click the palette button in the top right or press `⇧⌘T` to open the theme chooser. Use the arrow keys to preview themes, press Enter or click to pick one, and press Escape or Cancel to keep the theme you had.

Hematite ships with Hematite Dark (the default) and Hematite Light, plus presets based on Catppuccin, Nord, Gruvbox, Dracula, Solarized, Rosé Pine and Tokyo Night. Their sources and licences are in [THIRD-PARTY-THEMES.md](THIRD-PARTY-THEMES.md).

Hematite can also use Obsidian community themes already installed in your vault under `.obsidian/themes/`:

- **Match Obsidian** reads `.obsidian/appearance.json` for the vault's theme name, light or dark mode, and accent colour. When the mode is `system`, it uses the one macOS had when you chose the theme or opened Hematite.
- Installed vault themes also appear in the chooser under **From this vault**, with light and dark variants where the stylesheet defines them.
- Only colours are taken, from Obsidian's documented CSS variables (`:root`, `body`, `.theme-dark` and `.theme-light`). Fonts, layout, spacing, plugins, CSS snippets and anything the stylesheet links to are ignored.
- Any colour Hematite can't work out falls back to Hematite Dark or Hematite Light.
- Hematite never writes inside `.obsidian`.
- Your choice is remembered across launches. If a remembered vault theme is gone, Hematite switches back to Hematite Dark and tells you in a notice.

## Links

| You write | It leads to |
|:--|:--|
| `[[Note]]` | The note with that name |
| `[[folder/Note]]` | The note at exactly that path in the vault |
| `[[Note\|shown text]]`, `[[Note#Heading]]` | The same, with other text, or scrolled to a heading |
| `![[Note]]` | The same. It is drawn as a link, not as the note's content |
| `[text](../folder/Note.md)` | The file at that path, counted from the note's own folder |

- Names match without regard to case, and `é` matches however it is composed.
- A name without a slash finds a note at the top of the vault first. If there is none, it finds a note with that name in any folder. When several share the name, the one in the same folder wins, then the one with the shortest path in characters, then the first in the alphabet.
- Links in code are ignored. Links in frontmatter count.
- A link with no match is drawn in ochre (or the active theme's missing-link colour). Click it to create the note. A plain name is created at the top of the vault.
- A Markdown link never searches by name. It leads to its path or nowhere.

When you rename or move a note or a folder, Hematite rewrites the links that led there and keeps their text, heading and style. A plain name stays plain if it still finds the note, and becomes a path if it does not. Markdown links inside a moved note are adjusted to its new place. All other links are left as they are, so a plain name can find a different note after a move. If a file can't be updated, Hematite names it.

## For agents

An agent can read and edit the files itself. These commands do what needs the whole vault. They open no window, and each prints one JSON value.

| Command | What it prints |
|:--|:--|
| `hematite notes FOLDER` | Every note, with its title and the number of links `out` and `in` |
| `hematite links FOLDER NOTE` | The links in a note, and the links in other notes that lead to it |
| `hematite search FOLDER TEXT` | The `notes` with the text in their title, and the `lines` that hold it |
| `hematite broken FOLDER` | The links that lead nowhere |
| `hematite new FOLDER PATH` | The path of the note it created from standard input |
| `hematite move FOLDER FROM TO [--dry-run]` | Where a note or folder went, the notes whose links it `changed`, and those where it `failed` |
| `hematite trash FOLDER PATH` | Where in `.trash/` a note or folder went |
| `hematite graph FOLDER` | The number of notes, and each link as a pair of paths. `?` marks a missing note |

This shows what a rename would do, and writes nothing:

```console
$ hematite move ~/Notes Soil "garden/Clay soil" --dry-run
{"from":"garden/Soil.md","to":"garden/Clay soil.md","changed":["Home.md","garden/Beds.md"],"failed":[]}
```

- NOTE and FROM are a path in the vault, with or without `.md`, or a name as in `[[name]]`. A name that fits several notes is refused, and the message lists them. `Soil.md` means the note at the top of the vault if there is one.
- PATH and TO are always paths. A path that leaves the vault or names a hidden file is refused.
- A slash at the end means a folder. With `archive/` as TO, the item keeps its name and goes into that folder. With `/`, it goes to the top of the vault.
- TEXT is plain text on one line. Case does not matter, and `é` matches however it is composed.
- `target` is what a link says. `path` is the file it leads to, or `null` if the vault has no such file. Lines count from 1. Links from a note to itself are left out.
- `broken` leaves out Markdown links to folders, to hidden files and to places outside the vault.
- `move` does not write over a note that another program changed after Hematite read it. That note is in `failed`, and its links still have the old name. A dry run can't foresee this.
- After a move, a plain name shared by several notes can find a different one of them, as [Links](#links) says.
- Put `--` before a path that starts with a dash. Write a folder named like a command as `./search`.

| Exit code | Meaning |
|:--|:--|
| 0 | It worked. |
| 1 | It failed, and standard error says why. Standard output is empty, unless a `move` could not update some notes. Then the report is still there. |
| 2 | Wrong usage. |

Files that Hematite could not read are named on standard error. They do not change the exit code.

## How files are handled

- Hematite saves 0.8 seconds after you stop typing, when you leave a note, and when you quit. It writes only when the text changed.
- A save replaces the file in one step, so a crash leaves either the old text or the new. If another program wrote to the file since Hematite read it, the save puts that version back. This needs a disk that can swap two files, as APFS can.
- Line endings and everything you did not edit stay as they were, and so do the file's Finder tags, permissions and creation date.
- If a note changes on disk and you have no unsaved edits, Hematite loads the new text. If you have, it asks which version to keep. If you leave without choosing, your version goes into "Name (my copy).md" beside the note.
- Creating, renaming and moving never replace an existing file.
- A file that is not valid UTF-8 is never shown or written.
- To open a vault faster, Hematite remembers each note's links in `~/Library/Caches/Hematite`. That file holds paths and link targets, not the text of your notes. A note is read again when its size, dates or place on the disk have changed. You can delete the folder at any time.
- Files and folders whose names start with a dot are skipped. So are symlinked folders. A symlinked note can be read but is never written.

## Known limits

- You can't select text in the reading view.
- Links open with the pointer or a screen reader. There is no key for them in the editor.
- The input method's candidate window does not follow the caret. Composed text itself appears in place.
- In right-to-left and joined scripts, the caret can be a little off.
- Renaming a note rewrites every note that links to it before the window responds again. From the command line, that took 1.35 seconds for 2,759 linking notes.
- A Markdown link to a folder is not rewritten when the folder or the note moves.
- Finder tags and creation dates survive a save on APFS, the usual Mac disk format. Other formats may lose them.
- The graph beside a note shows its 300 best-linked neighbours, and says how many there are.
- No vault with more than 10,000 notes has been tried.
- The graph of a large vault takes longer to come to rest. A layout step took 0.05 ms for 600 notes and 1.1 ms for 5,000.

## Where things are

| In `src/notes/` | What it holds |
|:--|:--|
| `path.blood` | Paths that can only name places inside the vault |
| `links.blood` | The one scanner that decides what is a link |
| `index.blood` | Where links lead, backlinks, and the edits a move needs |
| `search.blood` | Finding text in titles and lines |
| `vault.blood` | All access to note files |
| `cache.blood` | What Hematite remembers of a vault between launches |

| In `src/app/` | What it holds |
|:--|:--|
| `app.blood` | What the window shows, and how each message changes it |
| `session.blood` | What the app reopens with |
| `page.blood`, `flow.blood`, `editor.blood`, `tree.blood` | The reading page, line breaking, text editing, and the sidebar's rows |
| `graph.blood` | Nodes, layout, camera and pointer |
| `theme.blood`, `obsidian.blood` | Themes, built-in presets, and reading Obsidian theme colours |

| Elsewhere | What it holds |
|:--|:--|
| `src/view/` | The window and its watcher, drawing, sizes and fonts |
| `src/cli/` | The command line, what its words mean, and the JSON it prints |
| `tests/` | The tests, one file for each source file they cover |
| `bench/` | The comparison with Obsidian, Scoria and Bloodstone, and the graph's timing |
| `docs/` | The pictures, and `shots.blood`, which draws the interface to PNG files |
| `mac/` | The Mac app: its icon, its settings and the script that builds it |

## Licence

MIT, see [LICENSE](LICENSE). The built app also carries the notices of Blood, which it contains parts of, and [THIRD-PARTY-THEMES.md](THIRD-PARTY-THEMES.md) for the built-in colour palettes.

Hematite is an independent project. It is not affiliated with or endorsed by Obsidian, and contains none of its code or artwork.
