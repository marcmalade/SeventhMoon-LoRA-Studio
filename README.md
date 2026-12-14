# Seventh Moon LoRA Studio

**Just installed a LoRA? Put it at the top and try it right away.** Choose **File date · newest first** in the sidebar or the **Add LoRA** picker to bring newly downloaded or updated LoRA files into view. Add one to your stack without searching by filename or scrolling through your library.

<p align="center">
  <img src="docs/media/node-cutout.webp" width="556" alt="The SML Power LoRA node in ComfyUI with Model, CLIP, and Selected triggers outputs.">
</p>

Seventh Moon LoRA Studio gives ComfyUI a visual library, editable LoRA cards and galleries, and two loaders for building and testing your own stacks.

<p align="center">
  <strong><a href="https://github.com/marcmalade/SeventhMoon-LoRA-Studio/releases/latest/download/SeventhMoon-LoRA-Studio.zip">↓ Download ZIP</a></strong> ·
  <a href="https://registry.comfy.org/publishers/seventh-moon-labs/nodes/seventh-moon-lora-studio">Comfy Registry</a> ·
  <a href="https://github.com/marcmalade/SeventhMoon-LoRA-Studio/releases/tag/v0.4.3">v0.4.3 release notes</a>
</p>
<p align="center">
  <a href="#test-your-newest-downloads">Newest downloads</a> ·
  <a href="#see-it-in-action">Watch the demo</a> ·
  <a href="#all-studio-options">All options</a> ·
  <a href="#installation">Install</a> ·
  <a href="README.fr.md">Français</a>
</p>

## Test your newest downloads

1. Put the LoRA in one of ComfyUI’s configured `loras` folders.
2. Open **SML LoRA Library** or **+ Add LoRA**. Choose **File date · newest first**. If the file is missing from the list, use **Tools → Rescan files**.
3. Use **+** next to a result to send it to the selected node, or **Add** in the picker. Try it on its own or blend it into your stack.

The list jumps to the top when you change the sort and shows each file’s modification date in date mode. The browser remembers your choice for the sidebar and picker. If a copy preserves an older timestamp, the library sorts it by that timestamp.

<p align="center">
  <img src="docs/media/picker-sort.webp" width="560" alt="The Add LoRA sort menu with File date · newest first selected above the LoRA results, each showing its modification date.">
</p>

<details>
<summary>All seven sort options</summary>

| Sort | What moves to the top |
| --- | --- |
| **Name · A–Z** | Display names from A to Z. |
| **Name · Z–A** | Display names from Z to A. |
| **File size · largest first** | The largest LoRA files on disk. |
| **File size · smallest first** | The smallest LoRA files on disk. |
| **File date · newest first** | Files with the most recent modification dates. |
| **File date · oldest first** | Files with the oldest modification dates. |
| **Card updates · newest first** | The most recently updated library cards. Use it to find a card you just edited or synced. |

</details>

## See it in action

Select an **SML Power LoRA** node, then use **+** in the sidebar to send a LoRA straight into its stack. Here, organic sci-fi and dark fantasy land in the same node, each with its own **MODEL** and **CLIP** strengths.

[![Screen recording showing DC Organic Mechanical and DC Dark Fantasy Style 11 being added from the sidebar to the selected LoRA stack.](docs/media/library-to-stack.webp)](docs/media/library-to-stack.mp4)

[Open the six-second MP4](docs/media/library-to-stack.mp4) · [Meet the demo LoRA and example creators](#demo-credits)

## All Studio options

### Library and filters

The sidebar and node picker browse your ComfyUI LoRA folders, including subfolders. The library gives you thumbnails, a result count, and these controls.

| Option | What it does |
| --- | --- |
| **Search LoRAs** | Match words in the display name, original name, filename, base model, author, category, or tags. |
| **Filters → Base models** | Check several families to see matches for any selected family. Choose **Unassigned** for cards without a base model, or **Clear** to reset the family selection. Your browser remembers the choices. |
| **Filters → Any category** | Narrow the list to a category you’ve assigned, such as Characters, Art styles, or Sliders. |
| **Filters → Any source** | Show Local, Private, Civitai, or Mixed cards. |
| **Filters → Favorites** | Use the star on each card to build a shortlist for later. |
| **Filters → Has a prompt** | Find cards with a saved default positive or negative prompt. |
| **Expand** | Open the sidebar library in a larger window. |
| **Open a card / Copy filename** | Click a result name to inspect its card. Use the sidebar’s copy icon to copy the relative filename. |
| **Tools → Rescan files** | Refresh the catalog after adding, moving, replacing, or removing files. |

<p align="center">
  <img src="docs/media/picker-filters.webp" width="590" alt="The Add LoRA picker filters search results to Krea 2 and Krea 2 Turbo, with category, source, favorite, and prompt controls.">
</p>

<details>
<summary>See the library sidebar and search</summary>

![The SML LoRA Library sidebar next to an empty Power LoRA node in ComfyUI.](docs/media/library-sidebar.webp)

![Search results in the Add LoRA picker, with a thumbnail and source beside each match.](docs/media/picker-search.webp)

</details>

### Stack controls and presets

| Node | Use it for |
| --- | --- |
| **SML Power LoRA (Model Only)** | A stack on the `MODEL` branch with one strength per LoRA. |
| **SML Power LoRA (Model and CLIP)** | A stack with independent `MODEL` and `CLIP` strengths per LoRA. |

| Option | What it does |
| --- | --- |
| **Enabled / row checkbox** | Toggle the entire stack or one LoRA at a time to compare results while keeping your settings. |
| **+ Add LoRA / row name** | Add another adapter or click a row’s name to swap that adapter. The replacement starts with its own defaults and keeps the row’s on/off state. |
| **Strength** | New rows use the card’s recommended strength or start at `1`. Enter a precise value, including decimals or negative values, or set it to `0` to skip its branch. **ⓘ → Apply to stack** reapplies the card’s recommended model strength. |
| **ⓘ / Selected triggers** | Inspect the LoRA and tick the trigger words you want downstream. The optional string output combines the selected words from enabled rows. Click a trigger to copy it, or use **Copy selected**. |
| **Row … → Move up / Move down / Remove from stack** | Change the application order or take a row out of this stack. |
| **Row … → Set category** | Assign a category inside this workflow. The card keeps its own library category. |
| **Stack options → Group by category / Show application order** | Switch between collapsible categories and the flat application order. Use **Expand all groups** or **Collapse all groups** when multiple groups are available. |
| **Stack options → Presets** | Save the current stack under a name, load a saved combination, or delete a preset. Saved workflows also keep their own stack settings. |

### Card editing, favorites, and prompts

| Option | What it does |
| --- | --- |
| **Details** | Check the file path, file size, modification date, original name, version, tags, description, and notes when available. |
| **Edit** | Change the display name, base model, source, recommended strength, category, or private notes. You can type your own model family or category. |
| **Edit → More fields** | Edit the original name, version, author, description, tags, and trigger words. Enter tags on separate lines, then add or remove trigger entries as needed. |
| **Source** | **Automatic** uses the card’s detected source. You can also set **Private**, **Civitai**, or **Mixed** yourself. Explicitly marking a card **Private** skips background Civitai lookup for that file. |
| **↺ / Save now** | Restore an overridden field to its imported or default value. Edits autosave, and **Save now** saves immediately or retries a failed save. |
| **☆ / ★** | Add or remove a favorite. Turn on **Filters → Favorites** to see your shortlist. |
| **Prompts** | Save multiline default positive and negative prompts. Copy either one from the card to try it in your workflow. |
| **Relink missing file** | Choose a replacement local file for a card whose file went missing. Studio also preserves cards for renamed files it can identify. |

![DC Dark Fantasy Style 11 with its creator, file details, tags, a fantasy castle image, and a thumbnail gallery.](docs/media/lora-card.webp)

<details>
<summary>See the card and default prompt editors</summary>

![Edit LoRA form with display name, base model, recommended strength, notes, tags, and triggers.](docs/media/edit-card.webp)

![LoRA prompts dialog with separate fields for the default prompt and negative prompt.](docs/media/default-prompts.webp)

</details>

### Gallery and example settings

| Option | What it does |
| --- | --- |
| **Add images / drag and drop** | Add PNG, JPEG, or WebP examples from your machine. The gallery shows up to 15 examples and prioritizes your cover, personal examples, and edited examples. Archived examples remain available in library exports. |
| **Thumbnails / arrows / Fit / Expand image** | Browse examples, zoom and pan images, or open a larger view. Use `←` and `→` to browse, `+` and `−` or Ctrl/Cmd + scroll to zoom, `0` to fit, and double-click to expand an image. |
| **Load full size / Play video / Expand video** | Load the original Civitai image or play an imported MP4 or WebM in the card. You can expand the video player. |
| **Prompt & settings** | View or edit an example’s positive prompt, negative prompt, and settings such as seed, sampler, steps, CFG, or strength. Settings accept text or JSON. Copy either prompt or choose **Use as default** to save it to the card. |
| **Example actions** | Set the cover, move an example left or right, add or edit a caption, replace a local example, or remove an example from the gallery. The cover appears in the library and picker. |

<details>
<summary>See the gallery actions, example settings, and video player</summary>

![Example gallery with controls for setting a cover, reordering, captioning, and removing examples.](docs/media/gallery-actions.webp)

![The Prompt and settings dialog for an example, showing generation metadata and a button to use the prompt as the LoRA default.](docs/media/example-settings.webp)

![An imported Civitai video playing in the DC Organic Mechanical example gallery.](docs/media/gallery-video.webp)

</details>

### Automatic and manual Civitai tools

Your library and stacks work without an account. Choose when to look up metadata and examples, and keep your local edits when a card syncs.

| Option | What it does |
| --- | --- |
| **Tools → Auto Civitai lookup** | On by default. Opening the library, picker, or a card checks eligible unlinked LoRAs by SHA-256 in the background. Turn it off to browse without automatic Civitai requests. |
| **Civitai → Look up by SHA-256** | Run a one-off lookup for the file on this card, even with automatic lookup disabled. |
| **Civitai → Link manually** | Link a model by URL, or enter a version URL or ID to pick the exact version. |
| **Civitai → Refresh** | Update available metadata and examples for an already linked version. |
| **Civitai → Download examples for offline use** | Cache the visible remote examples locally for later browsing. |
| **Open on Civitai / Cancel sync** | Visit the linked model page, or cancel a sync while it’s running. |

<details>
<summary>See the automatic lookup control</summary>

![Tools menu showing the automatic Civitai lookup toggle and the rescan action.](docs/media/picker-tools.webp)

</details>

[Civitai lookup, retry behavior, and optional authentication](docs/guide.md#automatic-civitai-lookup)

### Backups and library tools

| Option | What it does |
| --- | --- |
| **Tools → Export ZIP** | Save cards, presets, covers, gallery ordering, and cached examples together. LoRA weights stay in your model folders. |
| **Tools → Export JSON** | Export the catalog, presets, and example references for a smaller backup. |
| **Tools → Import backup** | Import a Studio ZIP or JSON into the library. Matching cards merge by ID or relative path and keep existing local edits. |
| **Tools → About** | Show the Seventh Moon Labs logo and a short description of the Studio inside ComfyUI. |

[Move a library or workflow to another ComfyUI installation](docs/guide.md#back-up-or-move-a-library)

## Installation

**In ComfyUI Manager**, search for **Seventh Moon LoRA Studio** or `seventh-moon-lora-studio` and install the listed pack. To install **v0.4.3** directly, use the [release ZIP](https://github.com/marcmalade/SeventhMoon-LoRA-Studio/releases/download/v0.4.3/SeventhMoon-LoRA-Studio.zip). The [user guide](docs/guide.md#installation) covers ZIP, Git, and Windows Portable setup.

After restarting ComfyUI, open **SML LoRA Library** in the sidebar or add a loader from the **Seventh Moon Labs** node category. Connect the loader after your model loader, click **Add LoRA**, and pick a LoRA compatible with your checkpoint. With the Model and CLIP variant, wire the **CLIP** output to your text encoder.

Both variants use ComfyUI’s native LoRA loading. [Workflow wiring, compatibility, and migration](docs/guide.md#add-loras-to-a-workflow)

## Demo credits

The featured LoRAs are free downloads by **[dkpc69](https://civitai.com/user/dkpc69)** on Civitai.

- [DC Organic Mechanical](https://civitai.com/models/3077304?modelVersionId=3507407), featured in the stack demo and the video gallery. The imported gallery clip is by [yajukun](https://civitai.com/user/yajukun).
- [DC Dark Fantasy Style 11](https://civitai.com/models/3071600?modelVersionId=3498918), featured in the stack demo and LoRA card.
- [DC 1980's Sword and Sorcery Movie](https://civitai.com/models/2395594?modelVersionId=3452387), featured in the image gallery and prompt editor.

## Project links

[User guide](docs/guide.md) · [Documentation française](README.fr.md) · [Report an issue](https://github.com/marcmalade/SeventhMoon-LoRA-Studio/issues) · [Developer checks](TESTS.md) · [MIT license](LICENSE)

Made by **Seventh Moon Labs**.
