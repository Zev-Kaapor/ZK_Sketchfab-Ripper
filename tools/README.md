# Tools

Helpers for working on the userscript. None of them is needed to use it.

| Tool | What it does |
| :--- | :--- |
| `probe-*.js` | Read-only console probes. Paste one in the console of the viewer frame (the frame with `/embed` in its URL) after the model has loaded. Each file says in its first line what it looks for. |
| `i18n/check_strings.py` | Strict check of the panel translations. Exits with 1 on a missing key, different placeholders, a missing plural form, an unknown key used in code or a text written directly in code. Warns about unused keys, texts equal to English and buttons much longer than in English. Needs Node.js. `--table <lang>` prints a review table. |
| `i18n/compare.py` | Compares our translations with other translators. `--export > en.txt` writes the English text as a numbered list, `--compare <lang> <files>` compares the answers, first file counts most. |
| `i18n/import_numbered.py` | Puts a numbered translation into the `STRINGS` table, `--dry` only prints the block. Run `check_strings.py` after it. |
| `fbx/` | Converts a GLB to FBX and compares the result in Blender, see `fbx/README.md`. |
| `blender_compare.py` | Compares the Blender glTF import with exact glTF skinning from `gltf_skin_reference.py`. Needs `pip install bpy`. |
| `release/add-update-urls.sh` | Writes a copy of the userscript with `@updateURL` and `@downloadURL` that point to the newest release. |
