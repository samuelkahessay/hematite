# How links work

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
