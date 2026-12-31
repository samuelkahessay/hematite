# Themes

Click the palette button in the top right or press `⇧⌘T` to open the theme chooser. Use the arrow keys to preview themes, press Enter or click to pick one, and press Escape or Cancel to keep the theme you had.

Hematite ships with Hematite Dark (the default) and Hematite Light, plus presets based on Catppuccin, Nord, Gruvbox, Dracula, Solarized, Rosé Pine and Tokyo Night. Their sources and licences are in [THIRD-PARTY-THEMES.md](../THIRD-PARTY-THEMES.md).

Hematite can also use Obsidian community themes already installed in your vault under `.obsidian/themes/`:

- **Match Obsidian** reads `.obsidian/appearance.json` for the vault's theme name, light or dark mode, and accent colour. When the mode is `system`, it uses the one macOS had when you chose the theme or opened Hematite.
- Installed vault themes also appear in the chooser under **From this vault**, with light and dark variants where the stylesheet defines them.
- Only colours are taken, from Obsidian's documented CSS variables (`:root`, `body`, `.theme-dark` and `.theme-light`). Fonts, layout, spacing, plugins, CSS snippets and anything the stylesheet links to are ignored.
- Any colour Hematite can't work out falls back to Hematite Dark or Hematite Light.
- Hematite never writes inside `.obsidian`.
- Your choice is remembered across launches. If a remembered vault theme is gone, Hematite switches back to Hematite Dark and tells you in a notice.
