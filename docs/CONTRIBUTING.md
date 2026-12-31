# Work on Hematite

`blood build hematite.main -o ./hematite --release` builds only the program.

To check a change, run `blood check`, `blood lint` and `blood test`.

To time the graph:

```sh
blood build hematite.bench.main -o /tmp/hematite-bench --release && /tmp/hematite-bench
```

## The pictures

These programs run the real interface and open no window. `shots.blood` draws it to PNG files, and the three small pictures in the README are cut from those.

```sh
blood build hematite.shots.main -o /tmp/hematite-shots && /tmp/hematite-shots /tmp/shots
```

`demo.blood` plays the scene at the top of the README on made-up notes, and writes down every shape and word the app draws. `demo.py` turns that into a moving SVG. It needs [uv](https://docs.astral.sh/uv/).

```sh
blood build hematite.demo.main -o /tmp/hematite-demo
/tmp/hematite-demo | uv run docs/demo.py > .github/readme/hematite.svg
```

The app's icons are Apple's, so the SVG has simple ones drawn for it instead. It also adds the window buttons, the pointer and the key names. Text uses the reader's own system font. Readers who have turned motion off see `hematite-still.png`, which is the scene at 4.1 seconds.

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
| `docs/` | These pages, and the programs that draw the README's pictures |
| `mac/` | The Mac app: its icon, its settings and the script that builds it |

## Licence

Hematite is under the [MIT licence](../LICENSE). The built app also carries the notices of Blood, which it contains parts of, and [THIRD-PARTY-THEMES.md](../THIRD-PARTY-THEMES.md) for the built-in colour palettes.
