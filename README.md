# vein

vein is a notes app for macOS. It opens a folder of Markdown files, lets you read, write and link them, and draws the links as a graph. It is written in [Blood](https://blood-lang.org).

Your notes stay plain `.md` files in your own folder. The only thing vein adds is `.trash/`, where deleted items go.

## Build and run

You need macOS and Blood 0.0.27.

```sh
blood build vein.main -o ./vein --release
./vein                  # reopen the last vault, or pick a folder
./vein ~/Notes          # open a vault
./vein graph ~/Notes    # print the link graph as JSON, without a window
```

To check a change, run `blood check`, `blood lint` and `blood test`.

Two small programs help with development:

```sh
blood build vein.shots.main -o /tmp/vein-shots && /tmp/vein-shots /tmp/shots    # the interface as PNG files, drawn off screen
blood build vein.bench.main -o /tmp/vein-bench --release && /tmp/vein-bench     # time the graph
```

## Keys

| Key | What it does |
|:--|:--|
| ⌘N | New note, beside the open one |
| ⌘E | Switch between reading and editing |
| ⌘G | Show or leave the graph |
| ⌘S | Save now |
| ⇧⌘O | Open a folder |

To rename, move or delete, right-click an item in the sidebar, or use the "…" button above a note. In the graph, scroll to zoom, hold Shift and scroll to pan sideways, and drag to move a note or the whole picture.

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
- A link with no match is drawn in ochre. Click it to create the note. A plain name is created at the top of the vault.
- A Markdown link never searches by name. It leads to its path or nowhere.

When you rename or move a note or a folder, vein rewrites the links that led there and keeps their text, heading and style. A plain name stays plain if it still finds the note, and becomes a path if it does not. Markdown links inside a moved note are adjusted to its new place. All other links are left as they are, so a plain name can find a different note after a move. If a file can't be updated, vein names it.

## How files are handled

- vein saves 0.8 seconds after you stop typing, when you leave a note, and when you quit. It writes only when the text changed.
- A save replaces the file in one step, so a crash leaves either the old text or the new.
- Line endings and everything you did not edit stay as they were, and so do the file's Finder tags, permissions and creation date.
- If a note changes on disk and you have no unsaved edits, vein loads the new text. If you have, it asks which version to keep. If you leave without choosing, your version goes into "Name (my copy).md" beside the note.
- Creating, renaming and moving never replace an existing file.
- A file that is not valid UTF-8 is never shown or written.
- Files and folders whose names start with a dot are skipped. So are symlinked folders. A symlinked note can be read but is never written.

## Known limits

- You can't select text in the reading view.
- Links open with the pointer or a screen reader. There is no key for them in the editor.
- The input method's candidate window does not follow the caret. Composed text itself appears in place.
- In right-to-left and joined scripts, the caret can be a little off.
- Renaming a note rewrites every note that links to it before the window responds again. With 600 linking notes that took 0.4 seconds.
- Finder tags and creation dates survive a save on APFS, the usual Mac disk format. Other formats may lose them.
- Past about 2,000 notes the graph settles visibly slower. A layout step took 0.2 ms for 600 notes and 15 ms for 5,000 on the Mac it was built on.

## Where things are

| File | What it holds |
|:--|:--|
| `path.blood` | Paths that can only name places inside the vault |
| `links.blood` | The one scanner that decides what is a link |
| `index.blood` | Where links lead, backlinks, and the edits a move needs |
| `graph.blood` | Nodes, layout, camera and pointer |
| `vault.blood` | All access to note files |
| `app.blood` | What the window shows, and how each message changes it |
| `page.blood`, `flow.blood`, `editor.blood`, `tree.blood` | The reading page, line breaking, text editing, and the sidebar's rows |
| `view*.blood`, `look.blood` | Drawing, colours and sizes |
| `window.blood`, `main.blood` | The window, the watcher and the command line |
