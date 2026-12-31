<img src="docs/icon.png" width="64" height="64" alt="">

# Hematite

<picture>
  <source media="(prefers-reduced-motion: reduce)" srcset=".github/readme/hematite-still.png">
  <img src=".github/readme/hematite.svg" width="100%" alt="A tangle of 105 notes opens into a graph. The pointer drags one note, its links turn red and its neighbours follow. Another note opens, a link to Compost is typed into it, and Compost joins the small graph beside it. Then the window tries on five themes.">
</picture>

**[Build it](#build-it)** · [How fast it is](#speed) · [Command line](docs/command-line.md) · [Themes](docs/themes.md) · [How links work](docs/links.md)

Open a folder of Markdown files, link them with `[[double brackets]]`, and see the links as a graph. Drag a note and its neighbours follow. Rename one and the links to it are rewritten.

Your notes stay plain `.md` files in your own folder. The only thing Hematite adds there is `.trash/`, where deleted items go. It is a Mac app written in [Blood](https://blood-lang.org), named after the smooth dark stone that leaves a red streak when you write with it.

*The demo replays a recording of the app, with every dot and word where the app drew it. The notes are made up. The icons, pointer and key labels were drawn for the demo.*

## Build it

There is no download yet. You need a Mac with Apple silicon, Xcode, and Blood 0.0.27.

```sh
git clone https://github.com/samuelkahessay/hematite.git
cd hematite
mac/build.sh ~/Applications
open ~/Applications/Hematite.app
```

<p align="center">
  <img src=".github/readme/renamed.png" width="31%" alt="A note with a table and a code block. A message at the bottom says: Updated links in 3 notes.">
  <img src=".github/readme/graph.png" width="31%" alt="A graph of eleven notes in the light theme, with three open circles for notes that don't exist yet.">
  <img src=".github/readme/conflict.png" width="31%" alt="A note open for editing, under a bar that says it changed on disk and offers Keep mine and Use disk.">
</p>

*Left, three notes just had their links updated after a rename. In the middle, open circles are notes you have linked to but not written. Right, another program changed a note while it was being edited.*

## What you can do

- **See who links here.** Beside each note are the notes that link to it, the lines that do, and a small graph of its neighbours.
- **Move things freely.** Rename or move a note or a folder, and the links that led there are [rewritten in their own style](docs/links.md).
- **Keep your colours.** Choose from 13 built-in themes, or let Hematite take the colours of the [Obsidian theme](docs/themes.md) your vault already uses.
- **Work beside other programs.** Changes on disk show up in the window. If they clash with your own, Hematite [asks which to keep](docs/files.md).
- **Give an agent the same vault.** `hematite links`, `search`, `move --dry-run` and [five more commands](docs/command-line.md) print JSON and open no window.

| Key | What it does |
|:--|:--|
| ⌘N | New note, beside the open one |
| ⌘E | Switch between reading and editing |
| ⌘G | Show or leave the graph |
| ⌘S | Save now. Hematite also saves by itself |
| ⇧⌘O | Open a folder |
| ⇧⌘T | Choose a theme |

To rename, move or delete, right-click an item in the sidebar, or use the "…" button above a note. In the graph, scroll to zoom, hold Shift and scroll to pan sideways, and drag to move a note or the whole picture.

## Speed

[Obsidian](https://obsidian.md) and two young native apps opened the same notes on the same Mac. [Scoria](https://github.com/RAGTUX-COM/Scoria) is written in Rust, and [Bloodstone](https://github.com/TPAteeq/bloodstone) in Blood.

| | Hematite | Obsidian | Scoria | Bloodstone |
|:--|--:|--:|--:|--:|
| Launch with 1,000 notes | 0.64 s | 1.14 s | 0.83 s | 0.59 s |
| Launch with 10,000 notes | 0.61 s | 1.41 s | 1.34 s | 0.59 s |
| Memory with 10,000 notes | 94 MB | 595 MB | 423 MB | **60 MB** |
| Rename a note that 2,759 others link to | **1.35 s** | 4.90 s | not timed | not timed |
| Size of the app | **5.7 MB** | 528 MB | 77 MB | 17.5 MB |

These are medians on an M4 Pro, and bold marks a clear lead. Launch is the time until the note is on screen. Hematite's rename was timed from the command line. The other three do more, which explains part of the difference. Hematite has no plugins, tabs, sync or canvas, and searches only from the command line. The [full results](bench/README.md#results) have the ranges, the other measurements and the scripts to repeat them.

## How it works

One [scanner](src/notes/links.blood) decides what is a link, so the page, the graph and a rename agree. An [index](src/notes/index.blood) knows where each link leads. It is kept between launches, so only changed notes are read again. [Every read and write](src/notes/vault.blood) of a note goes through one file, and a save replaces the note in one step.

Read [how your files are handled](docs/files.md) and the [known limits](docs/files.md#known-limits) before you point it at notes you care about.

[Work on it](docs/CONTRIBUTING.md) · [MIT](LICENSE) · [Theme sources and licences](THIRD-PARTY-THEMES.md)

*Hematite is an independent project. It is not affiliated with or endorsed by Obsidian, and contains none of its code or artwork.*
