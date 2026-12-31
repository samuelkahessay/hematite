# The command line

`hematite ~/Notes` opens a vault, and `hematite` alone reopens the last one. To use the command, link the program inside the app to a folder on your `PATH`:

```sh
ln -s ~/Applications/Hematite.app/Contents/MacOS/hematite /usr/local/bin/hematite
```

## For agents and scripts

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
- After a move, a plain name shared by several notes can find a different one of them, as [How links work](links.md) says.
- Put `--` before a path that starts with a dash. Write a folder named like a command as `./search`.

| Exit code | Meaning |
|:--|:--|
| 0 | It worked. |
| 1 | It failed, and standard error says why. Standard output is empty, unless a `move` could not update some notes. Then the report is still there. |
| 2 | Wrong usage. |

Files that Hematite could not read are named on standard error. They do not change the exit code.
