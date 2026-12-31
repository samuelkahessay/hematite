# How your files are handled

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
