<div align="center">

<img src="docs/icon64.png" alt="ZK Sketchfab Ripper icon" width="120" />

# ZK Sketchfab Ripper

### Userscript that exports the model shown by the Sketchfab viewer as GLB or FBX

<br/>

[![Release](https://img.shields.io/github/v/release/Zev-Kaapor/ZK_Sketchfab-Ripper?include_prereleases&style=flat-square&color=1CAAD9&logo=github&logoColor=white)](https://github.com/Zev-Kaapor/ZK_Sketchfab-Ripper/releases)
[![License](https://img.shields.io/github/license/Zev-Kaapor/ZK_Sketchfab-Ripper?style=flat-square&color=1CAAD9&logo=opensourceinitiative&logoColor=white)](https://github.com/Zev-Kaapor/ZK_Sketchfab-Ripper/blob/main/LICENSE)
[![Stars](https://img.shields.io/github/stars/Zev-Kaapor/ZK_Sketchfab-Ripper?style=flat-square&color=1CAAD9&logo=github&logoColor=white)](https://github.com/Zev-Kaapor/ZK_Sketchfab-Ripper)
[![Downloads](https://img.shields.io/github/downloads/Zev-Kaapor/ZK_Sketchfab-Ripper/total?style=flat-square&color=1CAAD9&logo=files&logoColor=white)](https://github.com/Zev-Kaapor/ZK_Sketchfab-Ripper/releases)

<br/>

[![Format](https://img.shields.io/badge/Export-GLB_%26_FBX-1CAAD9?style=flat-square)](#features)
[![Install](https://img.shields.io/badge/Install-Userscript-1CAAD9?style=flat-square)](#install)
[![Languages](https://img.shields.io/badge/Panel-10_languages-1CAAD9?style=flat-square)](#translations)
[![FAQ](https://img.shields.io/badge/FAQ-Available-1CAAD9?style=flat-square)](#faq)
[![Support](https://img.shields.io/badge/Support-Star_it-1CAAD9?style=flat-square)](#support-the-project)

</div>

<details><summary><b>📋 Table of Contents</b></summary>

- [🧭 Overview](#overview)
- [⚙️ Features](#features)
- [📥 Install](#install)
- [🎯 Export a Model](#export-a-model)
- [🛠️ Settings](#settings)
- [📂 Open the Export](#open-the-export)
- [🚧 Known Limitations](#known-limitations)
- [🧪 Development](#development)
- [❓ FAQ](#faq)
- [🌍 Translations](#translations)
- [💖 Support the Project](#support-the-project)
- [✨ Special Thanks](#special-thanks)
- [📜 License](#license)
- [⚖️ Disclaimer](#disclaimer)

</details>

> [!WARNING]
> **For personal archival and educational use** - respect the copyright of the model creators and the Sketchfab terms of service. Do not use this tool to share models that you do not have the rights to.

---

<!-- OVERVIEW - Project overview -->
<div align="center">

<h1><a id="overview"></a>Overview</h1>
<em>ZK Sketchfab Ripper exports what the Sketchfab viewer shows, with its skeleton, animation and textures.</em>

<br>

<p align="center">A userscript for Tampermonkey and Violentmonkey. It adds a panel next to the viewer and saves the model as a GLB or FBX file inside a zip, ready for Blender, Blockbench or any glTF viewer.</p>

</div>

---

<!-- FEATURES - What the project does -->
<div align="center">

<h1><a id="features"></a>Features</h1>

</div>

| Feature | Description |
| :--- | :--- |
| **GLB and FBX** | Binary glTF 2.0 and binary FBX 7.4, both in a zip with a `textures` folder. |
| **Skeleton and skinning** | Real bone hierarchy, names, parents and bind pose when the rig can be read, with bones that have non-uniform scale or shear. |
| **Animation** | Record one clip or all clips, animation of unskinned parts and of morph target weights. |
| **Materials** | PBR textures, merged metallic-roughness and opacity maps, flat values for models without textures, single and double sided materials. |
| **Geometry** | Vertex colors, several primitives in one mesh, triangle strips and fans, morph targets and shape keys. |
| **Loose parts** | Joins the pieces the viewer cuts at 65,535 vertices and writes one object per connected part, so a model made of many blocks keeps every block. |
| **Annotations and placement** | Annotations as empty nodes, centering at the origin and an export scale. |
| **Panel** | A panel with progress bars and a settings list, in 10 languages. |

---

<!-- INSTALL - Installation -->
<div align="center">

<h1><a id="install"></a>Install</h1>

[![Install the userscript](https://img.shields.io/badge/Install-Userscript-1CAAD9?style=for-the-badge&logo=tampermonkey&logoColor=white&labelColor=555)](https://raw.githubusercontent.com/Zev-Kaapor/ZK_Sketchfab-Ripper/main/src/Sketchfab-ripper.user.js)

</div>

1. Install [Tampermonkey](https://www.tampermonkey.net/) or [Violentmonkey](https://violentmonkey.github.io/) in Chrome, Brave, Edge or Firefox.
2. Open the install button above and click **Install** on the page that opens.
3. In Chrome and other Chromium browsers, turn on **Allow User Scripts** for Tampermonkey (Extensions → Tampermonkey → Details). The panel does not show without it.

The script must run in the page itself, not in an isolated sandbox. Greasemonkey 4 runs scripts only in a sandbox, so it does not work with it.

If the install page does not open, open [`src/Sketchfab-ripper.user.js`](src/Sketchfab-ripper.user.js), copy all the text, choose **Create a new script** in your manager, paste it and save.

---

<!-- EXPORT - How to export -->
<div align="center">

<h1><a id="export-a-model"></a>Export a Model</h1>

</div>

1. Open a model page on Sketchfab and wait until the model is fully visible and the **MODEL RIPPER** panel shows on the right of the viewer.
2. If the model has animation, click **RECORD SINGLE CLIP** to record the selected clip, or **RECORD ALL CLIPS** to record every clip. Wait until the progress bars finish.
3. Under **Download**, click **GLB** or **FBX**.

The download is a zip with the file and a `textures` folder. If you do not record, the export has the model in its current pose.

> [!NOTE]
> Keep the Sketchfab tab visible while you record. The browser pauses a hidden or minimized tab, and the recording then loses frames.

---

<!-- SETTINGS - Settings list -->
<div align="center">

<h1><a id="settings"></a>Settings</h1>

</div>

Click the gear icon in the panel. The settings are saved between visits, and hovering a name shows what it does.

| Setting | Default | What it does |
| :--- | :---: | :--- |
| Language | Auto | Language of the panel. Auto uses the language of your browser. |
| Max seconds | 12 | Stops a manual recording after this time. |
| Record FPS | Max | Frames per second of the recording. Lower values make smaller files. |
| Auto-reload | On | Reloads the page once if the script cannot connect to the viewer. |
| Double sided | On | Marks materials as double sided, as in the viewer. |
| Auto single sided | On | Keeps a material single sided when the viewer shows it single sided. |
| Drop strip slivers | Off | Removes long thin triangles that connect separate parts, a fallback for a model that still shows stripes. |
| Reduce keyframes | On | Leaves out keys that interpolation already reproduces, files get about half as large. |
| Keep still clips | Off | A clip in which no joint moves becomes a pose of the skeleton with two equal keys. Off leaves such clips out. |
| Export annotations | Off | Each annotation becomes an empty object named after its title, with its text and camera view in the node extras. |
| Split into loose parts | Off | Joins the pieces the viewer cut and writes one object per connected part, named `mesh_0_part_01`, `mesh_0_part_02` and so on. |
| Centre at origin | Off | Moves the model so the centre of its bounding box is at X = Z = 0 and its lowest point at Y = 0. |
| Drop hidden parts | On | Leaves out skinned meshes the viewer keeps shrunk to a speck, such as the spare outfits and hairs of a character, together with their skeletons. Turn it off to export every skinned mesh. |
| Vertex color sRGB>linear | On | Converts vertex colors to the color space that glTF uses. |
| Flat metal/rough from viewer | On | Uses the metalness and roughness of the viewer for materials without textures. |
| Export scale | 1 | Multiplies the size of the model, use 0.01 for a model in centimeters. |
| MR format | JPEG | File format of the merged metallic-roughness textures, JPEG (small) or PNG (lossless). |
| Rest pose | Clip 1st frame | Rest pose of the skeleton, the first recorded frame or the Static Pose of the viewer. |

---

<!-- OPEN - Open the export -->
<div align="center">

<h1><a id="open-the-export"></a>Open the Export</h1>

</div>

- **Blender**: File → Import → glTF 2.0 with the default options. For FBX use File → Import → FBX, every clip becomes an action and the `textures` folder must stay next to the file.
- **glTF viewer**: drop the GLB on [gltf-viewer.donmccurdy.com](https://gltf-viewer.donmccurdy.com/).
- **Validator**: drop the GLB on the [Khronos glTF validator](https://github.khronos.org/glTF-Validator/).

FBX uses Y up and meters, like the GLB. It has no packed metal/roughness texture, so the zip has a separate roughness map and a metallic map, and the roughness map sits in the Shininess Exponent slot, which Blender reads as roughness. Other apps can read that slot as glossiness, so invert the map if a material is too shiny.

---

<!-- LIMITATIONS - Known limits -->
<div align="center">

<h1><a id="known-limitations"></a>Known Limitations</h1>

</div>

- Most textures are downloaded directly. Protected textures are captured only when the viewer draws them, and the export waits up to 12 seconds for textures still loading, so wait until the model is fully visible before exporting.
- The export has no tangents. Viewers calculate them from the normal map.
- If the panel does not show, reload the page.

Lines such as `TypeError: Failed to fetch` or `ERR_BLOCKED_BY_CLIENT` in the console come from requests that an ad blocker stopped. They are harmless, and the script does not cause them. The `[Ripper]` lines are the ones that help in a bug report. Technical notes about the viewer are in [`docs/NOTES.md`](docs/NOTES.md).

---

<!-- DEVELOPMENT - Tests and tools -->
<div align="center">

<h1><a id="development"></a>Development</h1>

</div>

The export tests run on mock viewer data, without Sketchfab, see [`tests/README.md`](tests/README.md). The helpers in [`tools/`](tools/README.md) are console probes, the translation checker and the FBX tools.

---

<!-- FAQ - Frequently asked questions -->
<div align="center">

<h1><a id="faq"></a>FAQ</h1>

</div>

<details>
  <summary><b>Is it free?</b></summary>
  <br/>
  Yes, it is free and open source.
  <br/><br/>
</details>

<details>
  <summary><b>Why does the panel not show?</b></summary>
  <br/>
  In Chromium browsers turn on <b>Allow User Scripts</b> for Tampermonkey, then reload the page. Greasemonkey 4 is not supported.
  <br/><br/>
</details>

<details>
  <summary><b>Why is the export missing textures?</b></summary>
  <br/>
  Protected textures only exist after the viewer draws them. Wait until the model is fully visible, then export again.
  <br/><br/>
</details>

<details>
  <summary><b>The model is too small or too large in Blender.</b></summary>
  <br/>
  Many models use centimeters. Set <b>Export scale</b> to 0.01.
  <br/><br/>
</details>

<details>
  <summary><b>Blender shows big spheres on a rigged model.</b></summary>
  <br/>
  The glTF importer of Blender draws a sphere on every bone, and adds sphere objects to a hidden collection called glTF_not_exported. Turn on <b>Disable Bone Shape</b> in the import options. The skeleton and the animations stay the same.
  <br/><br/>
</details>

<br/>

<div align="center">

<h3>More questions? <a href="https://github.com/Zev-Kaapor/ZK_Sketchfab-Ripper/issues">Open an issue on GitHub!</a></h3>

</div>

---

<!-- TRANSLATIONS - Translations -->
<div align="center">

<h1><a id="translations"></a>Translations</h1>

</div>

The panel is in **English**, **Polish**, **Russian**, **Japanese**, **Korean**, **Spanish**, **Brazilian Portuguese**, **German**, **French** and **Simplified Chinese**, and it follows the language of your browser unless you pick another one in the settings. The texts are in the `STRINGS` table of the script, and `tools/i18n/check_strings.py` checks them. Found a text that is not right? [Open an issue](https://github.com/Zev-Kaapor/ZK_Sketchfab-Ripper/issues/new).

---

<!-- SUPPORT - Support the project -->
<div align="center">

<h1><a id="support-the-project"></a>Support the Project, Visitor! 👋</h1>

<h3>ZK Sketchfab Ripper is free and open-source. If you liked it, a star on this repository is the best way to say thanks! ⭐</h3>

<h5>A star, a share with a friend or a <a href="https://github.com/Zev-Kaapor/ZK_Sketchfab-Ripper/issues/new">suggestion</a> already means a lot. Thank you! 💙</h5>

</div>

---

<!-- ACKNOWLEDGMENTS - Special thanks -->
<div align="center">

<h1><a id="special-thanks"></a>Special Thanks</h1>

<h3>ZK Sketchfab Ripper stands on the shoulders of incredible open-source work!</h3>

| Project | Author | What it brought |
| :--- | :--- | :--- |
| **[Sketchfab Ripper](https://github.com/anotherRandomPersonlol/Sketchfab-Ripper)** | anotherRandomPersonlol | The base of this project: the exporter, the skeleton, skinning and animation, the FBX writer, the panel, the translations and the tests |
| **Sketchfab Model Ripper** | Risk | The original script injection that the base was built on |
| **[osgjs](https://github.com/cedricpinson/osgjs)** | Cedric Pinson | The engine of the Sketchfab viewer, studied to read its scene graph |
| **[JSZip](https://stuk.github.io/jszip/) and [FileSaver.js](https://github.com/eligrey/FileSaver.js)** | Stuart Knightley and Eli Grey | The zip file and the download |
| **[Khronos glTF Validator](https://github.com/KhronosGroup/glTF-Validator)** | Khronos Group | The check of every exported GLB |

<br/>

<em>A huge thank you to <b>anotherRandomPersonlol</b> for the work this project grew from. 💙</em>

</div>

---

<!-- LICENSE - License -->
<div align="center">

<h1><a id="license"></a>License</h1>

</div>

ZK Sketchfab Ripper is licensed under the **GNU General Public License v3.0**, see the [LICENSE](LICENSE) file. The parts that come from Sketchfab Ripper keep their original MIT license, see [NOTICE](NOTICE).

---

<!-- DISCLAIMER - Legal notice -->
<div align="center">

<h1><a id="disclaimer"></a>Disclaimer</h1>

ZK Sketchfab Ripper is an open-source, non-commercial project for personal archival and educational use. This project is **not affiliated with, funded, authorized, endorsed by, or associated** with Sketchfab or its owners. For official downloads, use the Download button on [sketchfab.com](https://sketchfab.com).

<br/>

You are responsible for obeying the copyright of the model creators, the [Sketchfab Terms of Service](https://sketchfab.com/terms) and the laws of your country about digital content. Sketchfab and its logo belong to their owners, the icon of the script is the Sketchfab logo used as described on the [Sketchfab press page](https://sketchfab.com/press).

</div>

---

<div align="center">

<br/>

**Made with 💙 by [Zev Kaapor](https://github.com/Zev-Kaapor)**

</div>
