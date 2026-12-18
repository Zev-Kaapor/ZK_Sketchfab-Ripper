# Technical notes: Sketchfab viewer internals

Read the summary first. The sections after it record what was found about the viewer and why the exporter works the way it does.

## Summary

### How the script works
1. `onbeforescriptexecute` (interceptor at the end of the file) patches the viewer bundle once per bundle URL. The patches add three hooks: `drawhookcanvas` and `drawhookimg` capture textures when the viewer uploads and draws them, and `attachbody` collects every drawn geometry into `window.allmodel`.
2. `attachbody` merges a geometry only when it is the same object drawn again (name, vertex count and a sampled vertex fingerprint all match).
3. Recording (`recordClipRealtime`, manual RECORD) stores a `snapshotFrame()` per kept frame: world matrix, skinning palette and morph weights of every mesh. `RECORD_FPS` thins the frames.
4. Export (`downloadGLB`): download textures that have no protection key, wait for the rest, merge metallic-roughness and opacity images, then `_downloadGLBSync` builds the glTF:
   - geometry: all triangle primitives merged into one triangle list, strips and fans converted, bridging slivers dropped,
   - materials: textures by channel, flat values from the material model for channels without a real image (colour atlas counts as no image), opacity merged into base colour alpha,
   - skins: the real bone hierarchy when the rig can be read, otherwise one flat joint per palette entry under `<mesh> skeleton` (identity inverse bind matrices). Flat joints with shear get a helper parent (SVD: helper = T*U*S, joint = V^T),
   - animation: per clip, per joint T/R/S channels (helper and joint for sheared joints), hold keys for show/hide-by-scale switches,
   - optional passes on the finished glTF: drop hidden skinned parts, split into loose parts, then centre at origin,
   - unused textures pruned, file names made ASCII-safe, GLB (or FBX) plus textures zipped.

### Rules that came out of testing
- Real-time recording is the only reliable path, seeking while paused updates palettes too sparsely.
- Keyed textures exist only after the viewer draws them, unkeyed ones are downloaded directly. Wait for the model before exporting.
- `_channelMapping >= 0` does not mean a real texture: texture-less materials point at a generated colour atlas.
- `cullFace` 1029 (GL_BACK) = Single Sided ON, 0 = OFF. Sketchfab's default is OFF.
- Vertex colour bytes are sRGB, glTF COLOR_0 is linear.
- Big models come in unnamed chunks of up to 65532 vertices, never dedupe by name and vertex count alone.
- Skinning palettes can contain shear, TRS alone cannot store it.
- Expression rigs hide parts by scaling bones to 0, keep zero scale and keep the switch instant.

### Testing
- Acceptance: the glTF validator has no errors, and the glTF viewer (three.js) looks like Sketchfab. Blender approximates sheared bones, so small face artifacts there are expected.
- Probes in `tools/` are read-only console scripts for the viewer frame.

## What was reverse-engineered

### 1. The viewer is OSG.JS
Sketchfab's web viewer is built on osgjs. Source:
https://github.com/cedricpinson/osgjs

### 2. The bundle roulette
Sketchfab serves different viewer builds to different sessions.
Some have our injection anchors (2b5a23...), some don't (da8ed87c...).
Reload until `[Ripper] patched ...` appears in the console.
This could depend if were only watching for `<head>` in the site or both `<head>` and `<body>`.

### 3. The matrix palette
`mesh._rigTransformImplementation._skinningAttribute._matrixPalette`
is the GPU skinning palette. 12 floats per bone, laid out as
3 rows of vec4 (row-major, translation in column 3).

Formula per bone (from RigTransformHardware.js):
palette[i] = invT_S→G · boneWorld · invBind · T_S→G

So the palette already IS the complete skinning matrix.
IBMs must be identity in the export.

### 4. Reading scene-graph transforms
MatrixTransform stores its transform in `.matrix` (public field,
also exposed via `getMatrix()`). Not `._matrix` — that's null on
most nodes. This was the bug that cost us the most time.

### 5. YUP correction
Sketchfab's world is Z-up. glTF is Y-up.
Apply Rx(-90) ONCE on a scene_root node above everything.
Applying per-joint breaks relative transforms.

### 6. Quaternion hemisphere
Adjacent frames can produce q and -q for the same rotation.
LINEAR interpolation then takes the long way around → joints fly
apart. Fix: flip sign when dot(prevQ, currentQ) < 0.

### 7. Animation data
Sketchfab's glTF-loading worker decodes .binz source files. The
format is proprietary — reverse-engineering it is possible but
much harder than the palette path we used.

### 8. Bundle anchors (as of Oct 2026)
- 2b5a2346934cf652f5aad6dca09f4f35-v2.js → patches 0,1,2,4
### 9. Gotchas learned the hard way
- MutationObserver scope matters. Watching `document.head` only
  catches chunks that go into head, many webpack chunks (including
  the ones with our anchors on some loads) go into body. Watching
  `document` catches both. Symptom of head-only: `patch_0/4` never
  fire even though the loader completes.
  Many webpack chunks go into body.
- readPixels per-frame freezes the viewer. Guard with
  `if (saveimagecache2[url].dataURL) return`.
- Sketchfab is an SPA. `window.allmodel` should be cleared when the model-name
  label changes, or duplicates accumulate. Not done yet: the code never clears it
  (open item #1, model-switch reset).

## Animation clips and rest pose

### 10. The animation manager
The viewer's animation manager is the entry in some ancestor node's
`_updateCallbacks` that owns `_instanceAnimations`. Walk
`allmodel[0]._parents[0]` upward (it sits on the "Scene - RootModel"
node). Useful members:
- `_instanceAnimations`: clips keyed by UID (`name`, `duration`,
  `start`, `channels`)
- `_activeAnimationList`: running instances (`.name` is the UID)
- `_startAnimations`: queued starts. `stopAllAnimation()` does NOT
  clear it. Drain it (`= {}`) before switching clips.
- `_pause`, `togglePause()`, `setSeekTime(t)`, `getSimulationTime()`

### 11. Switching and recording clips
- Switch clips by clicking `.animation-list .animation-item` (item 0
  is "Static Pose" and activates no clip). `playAnimation()` fails:
  the viewer's update gate returns early with no current clip.
- The DOM item to UID mapping differs from key order. Measure it at
  runtime by clicking each item and reading the active UID.
- Seeking while paused (`setSeekTime`) updates the palette only
  every 15-20 frames. Record in real time instead.
- Frame times come from `getSimulationTime()` (wall-clock fallback).
- `getSimulationTime()` runs at wall speed, the playback speed (x0.1 to x2) is `getTimeFactor()` / `_timeFactor`
  (probe 2026-10-20: ratio 1.0 at x0.5 with `_timeFactor` 0.5). A speed change rescales the clock so that
  `getSimulationTime() * getTimeFactor()` stays continuous (probe 2026-10-21, `tools/probe-speed-change.js`: x1 -> x2
  turns 15.65 into 7.85, x0.5 -> x0.1 turns 37.07 into 185.85). That product is the clip time, the recorder adds its
  increase per frame.
  The recorder stops as "clock stalled" only when that clip time does not move for 3 s of wall time.
  The viewer defaults to "Play all" and can switch clips at the end of
  one, so samples at or past `duration` are dropped. The loop is closed
  with a copy of frame 0 at `t = duration`.
- Only add a joint's channels to a clip where that joint moves.
  Channels on every joint broke Blender NLA compositing (174 channels
  per clip down to about 15-40).
- Every joint needs a rest-pose TRS as its node default, or animated
  joints collapse to the origin when no animation plays.
- Keep the tab visible while recording. rAF stops in background tabs.

### 12. Which pose is the rest pose?
Not derivable from the data. "Static Pose" (the viewer's no-animation
state) and the first frame of a clip can differ a lot. On a rigged model
parts can be raised in Static Pose and lowered in a clip. `CONFIG.REST_POSE_SOURCE` picks
`'clip0'` (default) or `'static'`. The export logs how many joints
differ between the two. The Static Pose snapshot is captured by RECORD
ALL CLIPS, so use that before downloading with `'static'`.

### 13. Duplicate meshes
The viewer re-instantiates meshes when WebGL contexts are recycled.
`attachbody` merges by display name + vertex count. A mismatch in world
position is logged. `CONFIG.DEDUPE_STRICT_WORLD` keeps both and is on by
default: a model made of equal blocks (a voxel character) has many meshes with the
same name, size and data at different places, and merging them lost whole blocks.
The cost is a duplicate when the viewer re-instantiates a mesh while an animation
moves its parent.

## Injection and export details

### 14. Injection patches
Five regex patches run on the viewer bundles (anchors in section 8):
- patch_0 `/A\.renderInto\(n,E,R/g` inserts `,i`
- patch_1 `/g\.renderInto=function\(e,i,r/g` inserts `,image_data`
- patch_2 `/t\.drawArrays\(t\.TRIANGLES,0,6\)/g` inserts `,window.drawhookimg(t,image_data)`
- patch_3 `/getResourceImage:function\(e,t\){/g` inserts `e = window.drawhookcanvas(e,this._imageModel),`
- patch_4 `/(this\._stateCache\.drawGeometry\(this\._graphicContext,t\))/g` inserts `,try{window.attachbody(t),}catch(_){}`

If the console shows `init` and `panel added` but no `patched` lines, the
wrong bundle was served. Reload (the panel hints after 8 s and reloads
once after 12 s). With zero meshes in the panel, patch_4 did not fire.

### 15. The original bundle still runs (tested 2026-10-20)
`dispatch` cancels a bundle with `textContent = ''` and `remove()`. Chromium test with a fake bundle:
- a `<script src>` in the HTML: only the patched copy runs.
- a `<script src>` added by code (how webpack loads chunks): the original ALSO runs, after the patched copy.
It works today, probably because webpack skips a chunk that is already installed. If a viewer update
breaks capture although every patch applied, check this first. The proper fix is to replace the script
at insertion time (hook `appendChild`/`insertBefore`) instead of removing it after insertion.

### 16. Fixed gotchas (do NOT regress)
- The MutationObserver must watch `document`, not `document.head`.
- Guard per-frame pixel reads: `if (saveimagecache2[url].dataURL) return,`
- The viewer runs in an iframe (URL contains `/embed`). Never add a
  top-frame-only guard.
- Vertex transform glTF evaluates: `worldVertex = YUP * W_mesh * palette[i] * restVertex`
  (the same as the OSG shader).

### 17. Texture pipeline
- Texture names come from `imagemodel.attributes.name` (sanitized,
  deduped with `_1`, `_2`), with the URL basename as a fallback.
- Textures are written to `textures/<name>.<ext>` in the ZIP and
  referenced by relative URI, not embedded.
- Per-mesh channels: `obj.stateset._textureAttributeArrayList[i][0]._object`
  has `_channels` and `_packedTextures`. AlbedoPBR maps to baseColor,
  NormalMap to normal, AOPBR to occlusion, EmissivePBR to emissive.
- UVs are `TexCoordN` with any N. The lowest non-empty one is used.
- The V flip happens once, when building the TEXCOORD_0 accessor.
  Never bake it into the parsed mesh.

### 18. Known limits
- Opacity: a separate Opacity image is merged into the base color alpha
  (`<mesh>_Alpha.png`, material `alphaMode: BLEND`), using the mask's
  luminance (black = see-through). Mask and color can share one metadata
  name, so they are matched by URL. Additive opacity without an image uses
  the brightest colour channel as alpha.
- Vertex colors: the Sketchfab `Color` attribute (Uint8 RGBA, sRGB) is written
  as `COLOR_0`, converted to linear by default (setting "Vertex color sRGB>linear").
- Morph targets (Vertex_k/Normal_k deltas), per-clip morph weights and node TRS
  animation for unskinned meshes are exported.
### 19. Debug recipes
- allmodel empty: wrong bundle, see 14. Check with
  `performance.getEntriesByType('resource').filter(e => e.name.includes('2b5a23')).length`.
- Joints fly apart: the quaternion hemisphere fix (section 6) is missing.
- Model on its side: YUP must be on scene_root only, once, and the skeleton root (`<mesh> skeleton`) must hold W_mesh.
- Joints at the origin: W_mesh was not read from the mesh node.
- Model too small or large in Blender: units are often cm, set Export scale (0.01).
- Only the first animation plays in Blender: look in the NLA editor for a
  track overriding the action. Check the GLB in a glTF viewer first.
- Big spheres on the bones in Blender: the importer draws a sphere shape on every bone
  and keeps the shapes in the `glTF_not_exported` collection. The official Sketchfab GLB does the same.
  Turn on "Disable Bone Shape" in the import options (tested with Blender 5.3.1).

### 20. Skinned models: bounds and hidden parts
- A skinned mesh is placed by its joints, not by its node, and the viewer moves its vertices per bone.
  The bounds of one joint are not the bounds of the mesh: a mesh can be big through one joint and a speck through the others.
  `skinnedBounds` applies the exact glTF skinning (sum of weight * joint world * inverse bind) at the rest pose.
  `centreScene` and `dropHiddenSkins` use it. Never measure a skinned mesh from its raw vertices or from one joint.
- Models with spare outfits and hairs keep every variant in the scene and hide the unused ones by shrinking them.
  A hidden variant is drawn about 100 times smaller than its original size, a visible one is not.
  `dropHiddenSkins` compares each mesh's skinned size with its raw size, and drops the ones under 1% of the biggest ratio
  (`HIDDEN_SKIN_RATIO`) with their skeleton, skin and clips. Size alone is not enough: eyes and earrings are small too.
  It never drops every mesh. Setting `DROP_HIDDEN_SKINS` turns it off.
- Each skinned mesh has its own skeleton root, named `<mesh> skeleton`, because the skeleton to world matrix differs per mesh.
  The skeletons are not merged: their scales differ (0.0079 and 0.79 in one model) and the official Sketchfab GLB also keeps them apart.
- Blender gives a skeleton with one bone a very long bone (1 to 10 units). It is only the bone display.
