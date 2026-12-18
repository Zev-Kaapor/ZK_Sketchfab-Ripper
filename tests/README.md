# Tests

Export tests without Sketchfab. Each test loads the userscript on the harness page (`harness/`), feeds mock viewer objects to the script's hooks, clicks GLB or FBX, and checks the saved zip. The tests also check every GLB with the Khronos glTF validator.

## Run locally

From the repo root:

```
npm install --prefix tests
pip install -r tests/requirements.txt
python -m playwright install chromium
python -m pytest tests
```

- `CHROME_PATH=/usr/bin/google-chrome` uses an installed Chrome instead of Playwright's Chromium.
- `RIPPER_SCRIPT=path/to/other.user.js` tests another copy of the script, for example an older version.

## What the tests check

| Test | Checks |
|---|---|
| `test_strip_mesh_and_hotspot` | The script converts a triangle strip to a triangle list. It does not export the hotspot marker quad. |
| `test_fbx_builds` | FBX export writes a `.fbx` without errors. |
| `test_matcap_colour` | A matcap-only material gets the matcap colour as base colour. |
| `test_plain_texture_downloaded` | The script downloads a texture without a protection key, original file first. It does not download a keyed texture. |
| `test_additive_opacity` | Additive opacity: alpha from the colour brightness, `BLEND`. |
| `test_split_loose_parts` | On: pieces joined over the cut and split into parts. Off: unchanged. |
| `test_centre_at_origin` | Bounds centred at X = Z = 0, lowest point at Y = 0, after the export scale. scene_root stays at 0. With and without split. |
| `test_static_scene_is_flat` | A static model has every node straight in the scene and no parent nodes, so Blender draws no parent lines. |
| `test_equal_blocks_are_kept` | Equal blocks at different places all stay, and the same block drawn twice in one place becomes one mesh. |
| `test_annotations` | On: one empty node with title, text and camera. Off: no request, no nodes. |
| `test_matcap_and_atlas_do_not_wait` | The export does not wait for matcap or colour-atlas textures. |
| `test_hidden_skins` | Skinned meshes the viewer shows 1000 times smaller are dropped with their skeleton and skin. A small part at the normal scale stays, and so does everything when all are hidden. Runs the skin passes with Node on a small GLB built in the test. |
| `test_panel_fits_small_window` | On a short window the panel stays inside it and the settings scroll. |
| `test_sandbox_leaves_viewer_alone` | In a sandboxed userscript manager the script does not patch the viewer, and the panel shows the sandbox message. |

To add a test: build the mock objects in a scene function (see the existing ones), export, and assert on `res['gltf']`.
