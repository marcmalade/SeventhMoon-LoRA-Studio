# Seventh Moon LoRA Studio

Seventh Moon LoRA Studio brings a visual LoRA library, editable cards, and two stack loaders into ComfyUI. Import Civitai previews, add your own images, and organize your collection with searchable categories. **File date · newest first** brings recent downloads to the top.

**New in [0.5.8](https://github.com/marcmalade/SeventhMoon-LoRA-Studio/releases/tag/v0.5.8)** · Faster search in large libraries, lighter stack loading and a dedicated **Backups** menu. Export a ZIP from the sidebar, **Expand** or **+ Add LoRA**. Restore it from the library.

<p align="center">
  <img src="docs/media/node-cutout-v051.png" width="489" alt="The SML Power LoRA node with two LoRAs and separate MODEL and CLIP strength controls for each.">
</p>

<p align="center">
  <strong><a href="#installation">Installation</a></strong> ·
  <a href="#test-your-newest-downloads">Newest downloads</a> ·
  <a href="#build-and-reorder-a-stack">Build a stack</a> ·
  <a href="#save-and-reuse-a-stack">Save and reuse</a> ·
  <a href="#all-studio-options">All options</a> ·
  <a href="#inspiration">Inspiration</a>
</p>
<p align="center">
  <a href="docs/languages/fr.md">Français</a> ·
  <a href="docs/languages/de.md">Deutsch</a> ·
  <a href="docs/languages/zh-CN.md">简体中文</a> ·
  <a href="docs/languages/ja.md">日本語</a> ·
  <a href="docs/languages/ru.md">Русский</a> ·
  <a href="docs/languages/es.md">Español</a>
</p>

---

## Installation

1. In **ComfyUI Manager**, search for **Seventh Moon LoRA Studio** or `seventh-moon-lora-studio` and install the pack if available. You can also use the release ZIP below.
2. Restart ComfyUI. Open **SML LoRA Library** in the sidebar or find **SML Power LoRA** under **Seventh Moon Labs** in the node menu.

To install **v0.5.8** directly, extract the release ZIP into `ComfyUI/custom_nodes`. The user guide covers ZIP, Git, and Windows Portable setup. [v0.5.8 ZIP](https://github.com/marcmalade/SeventhMoon-LoRA-Studio/releases/download/v0.5.8/SeventhMoon-LoRA-Studio.zip) · [Comfy Registry](https://registry.comfy.org/publishers/seventh-moon-labs/nodes/seventh-moon-lora-studio) · [Installation guide](docs/guide.md#installation)

---

## Test your newest downloads

1. Put the LoRA in one of ComfyUI’s configured `loras` folders.
2. Open **SML LoRA Library** or **+ Add LoRA** and choose **File date · newest first**. Reach the latest files without searching by filename or scrolling through the collection. Run **Tools → Rescan files** if a new file hasn’t appeared yet.
3. Click the row or tile to add the LoRA. In the sidebar, you can also use its **+** button. Click the title or **See** to view and edit the full card.

The list jumps to the top when you change the sort and shows each file’s modification date in date mode. The browser remembers your choice for the sidebar and picker. If a copy preserves an older timestamp, the library sorts it by that timestamp.

<p align="center">
  <img src="docs/media/picker-sort.webp" width="600" alt="The LoRA Library sort menu with File date · newest first selected above results that show each file’s modification date.">
</p>
<p align="center">
  <img src="docs/media/picker-tiles.webp" width="600" alt="The Add LoRA picker in Tiles view, sorted by newest file date.">
</p>

<details>
<summary><strong>All sort options</strong></summary>

<div align="justify">

<p align="justify">Use file dates for recent downloads, card dates for recent edits, or file sizes to see which adapters take up the most space.</p>

| Sort | What moves to the top |
| --- | --- |
| **Name · A–Z** | Display names from A to Z. |
| **Name · Z–A** | Display names from Z to A. |
| **File size · largest first** | The largest LoRA files on disk. |
| **File size · smallest first** | The smallest LoRA files on disk. |
| **File date · newest first** | Files with the most recent modification dates. |
| **File date · oldest first** | Files with the oldest modification dates. |
| **Card updates · newest first** | The most recently updated library cards. Use it to find a card you just edited or synced. |
| **Base model · A–Z / Z–A** | Sort by each card’s base model. |
| **Category · A–Z / Z–A** | Sort by the category assigned to each card. |


</div>

</details>

---

## Build and reorder a stack

| Node | How to connect it |
| --- | --- |
| **SML Power LoRA (Model Only)** | Wire `MODEL` between your model loader and sampler or guider. Each LoRA has one strength. |
| **SML Power LoRA (Model and CLIP)** | Wire `MODEL` and `CLIP` from your loader, then send the `CLIP` output to your text encoder. Each LoRA has independent model and CLIP strengths. |

**Move a LoRA with its settings intact.** Open the row’s **…** menu and choose **Move up** or **Move down**. This changes its place in the application order and carries its **MODEL** and **CLIP** strengths, on/off state, category, and selected triggers with it. For example, try an art style at `0.8` with a detailer at `0.35`, then swap their positions without typing either value again.

Group rows into collapsible categories when the stack gets busy. Use **Stack options → Show application order** to return to the flat order. Grouping changes how the rows are displayed. [Workflow wiring and model compatibility](docs/guide.md#add-loras-to-a-workflow)

### See it in action

Click **+** or the row in the sidebar library to send a LoRA to an **SML Power LoRA** node. Click its title or **See** to open the full card. The demo shows the sidebar addition, then zooms in to adjust strengths, reorder two LoRAs, and save and reload a preset.

<p align="center">
  <a href="docs/media/library-to-stack.mp4"><img src="docs/media/library-to-stack-preview.gif" width="600" alt="DC Sci-Fi Grunge is added with the sidebar plus button, followed by a close-up of the stack controls."></a>
</p>

[Watch the full MP4](docs/media/library-to-stack.mp4) · [Demo credits](#demo-credits)

<details>
<summary><strong>Stack controls and trigger words</strong></summary>

<div align="justify">

<p align="justify">Compare an entire stack or a single row, and choose exactly which trigger words are sent downstream.</p>

| Option | What it does |
| --- | --- |
| **Enabled / row checkbox** | Toggle the entire stack or an individual LoRA while keeping its settings. |
| **+ Add LoRA / row name** | Add another adapter or click the row’s name to swap it. The replacement starts with its own defaults and keeps the row’s on/off state. |
| **Strength** | New rows use the card’s recommended strength or start at `1`. Use the arrows to adjust MODEL and CLIP separately in steps of `0.05`. You can still type a precise value, including negative values and zero. |
| **ⓘ / Selected triggers** | Inspect the LoRA and tick the words you want downstream. The optional string output combines the selected words from enabled rows. Click a trigger or use **Copy selected**. |
| **Row … → Move up / Move down** | Change the application order. |
| **Row trash button** | Remove the LoRA from this stack. |
| **Row … → Set category** | Set a workflow category, clear the field for an uncategorized row, or choose **Use library category** to inherit from the card. |
| **Stack options → Group by category / Show application order** | Switch between collapsible categories and the flat application order. Use **Expand all groups** or **Collapse all groups** when multiple groups are available. |

<p align="center">
  <img src="docs/media/v050-strength-controls.webp" width="490" alt="The LoRA stack with separate arrow controls for MODEL and CLIP strengths.">
</p>

</div>

</details>

---

## Save and reuse a stack

1. **Save a favorite combination.** Open **Stack options → Presets → Save current stack** and give it a name. The preset keeps the LoRAs, row order, strengths, toggles, selected triggers, and grouping. Studio asks for confirmation before replacing an existing preset with that name.
2. **Load it in another workflow.** On the same ComfyUI instance, open **Presets** on another SML Power LoRA node and click the saved name. Loading a preset replaces that node’s current stack. Use **×** beside a preset to delete it.
3. **Take it to another ComfyUI install.** Choose **SML LoRA Library → Backups → Export ZIP**, then **Import backup** in the destination library. **Export JSON** also carries presets when you only need the catalog and references. Install the same LoRA weight files under the same relative `loras` paths on the destination. Backups keep an existing preset when the imported preset has the same name.

For a single workflow, saving the workflow also saves its stack. Use the Model and CLIP node when you want to apply both branches. [Backup contents and transfer steps](docs/guide.md#back-up-or-move-a-library)

---

## All Studio options

<details>
<summary><strong>Library, search, and filters</strong></summary>

<div align="justify">

<p align="justify">Browse ComfyUI’s LoRA folders and subfolders from the sidebar or node picker. Combine search and filters to narrow a large library to the styles, characters, or model families you want to test.</p>

The sidebar **+** and result rows can send LoRAs to the only loader in the current graph without selecting it. With several loaders, Studio uses the selected loader or the last one used. If a target is still ambiguous, Studio asks you to choose.

| Option | What it does |
| --- | --- |
| **Search LoRAs** | Match words in the display name, original name, filename, base model, author, category, or tags. |
| **Clear search and filters** | When a search returns no results, clear the search and active filters in one click. Hidden categories stay hidden. |
| **Filters → Base models** | Search the public Civitai model list and local model names by prefix. Type `kr` for Krea and Kroma options. Check multiple models to include matches for any of them. |
| **Categories** | Search and check one or more categories in the toolbar menu. The default categories are **Artistic**, **Characters**, **NSFW**, and **Styles**. Use **Unassigned** to find LoRAs with no categories. |
| **Filters → Any source** | Show Local, Private, Civitai, or Mixed cards. |
| **Filters → Hidden categories** | Hide selected categories by default in the library and the node picker, including from search. The choice is saved in this browser. Use **Show hidden categories** to reveal them in the current view. |
| **Filters → Favorites / Has a prompt** | See your starred shortlist or cards with a saved positive or negative default prompt. |
| **Expand** | Open the library in a larger window and switch between **List** and portrait **Tiles**. The node picker offers the same layouts. Tiles show the entire preview at its original proportions. |
| **Group by…** | Group by base model, category, or both in either order. Use **Add LoRAs** beside a category to assign a batch, or **Assign LoRAs** in **Unassigned**. |
| **+ New Category / ×** | Create a category from the last row of the menu. Use the **×** next to a category and confirm to remove it from the library. LoRAs keep any other categories. |
| **Open a card / Copy filename** | Click a result name to inspect its card. Use the sidebar’s copy icon to copy the relative filename. |
| **Tools → Rescan files** | Refresh the catalog after adding, moving, replacing, or removing files. |

Open **Category** on a row or **Categories** on a full card, check the categories you want, and click **Apply**. The same LoRA can appear in several category groups. To categorize several uncategorized files together, open **Unassigned → Assign LoRAs**, choose one or more categories, and select the files.

Click outside a Studio dialog or use its **×** to close it.

<p align="center">
  <img src="docs/media/v050-library-tiles.webp" width="760" alt="The same LoRA shown in two category groups in the expanded library.">
</p>
<p align="center">
  <img src="docs/media/v050-category-batch.webp" width="600" alt="Two uncategorized LoRAs selected for batch assignment to Characters and Styles.">
</p>

---

<p align="center">
  <img src="docs/media/picker-filters.webp" width="600" alt="Search and check category filters in the library menu, with New Category in the last row.">
</p>
<p align="center">
  <img src="docs/media/picker-search.webp" width="600" alt="Search results in the Add LoRA picker with a thumbnail and source beside each match.">
</p>
<p align="center">
  <img src="docs/media/library-sidebar.webp" width="600" alt="The SML LoRA Library sidebar next to an empty Power LoRA node in ComfyUI.">
</p>


</div>

</details>

---

<details>
<summary><strong>Card editing, favorites, and prompts</strong></summary>

<div align="justify">

<p align="justify">Give each LoRA a card you’ll recognize later. Keep your recommended strength, tags, trigger words, and default prompts beside its examples.</p>

| Option | What it does |
| --- | --- |
| **Details** | Check the file path, file size, modification date, original name, version, tags, description, and notes when available. |
| **Edit** | Set the base model and the LoRA’s categories independently. The category menu lets you check existing categories or create a new one. |
| **Edit → More fields** | Edit the original name, version, author, description, tags, and trigger words. Enter tags on separate lines, then add or remove trigger entries as needed. |
| **Source** | **Automatic** uses the card’s detected source. You can also set **Private**, **Civitai**, or **Mixed** yourself. Explicitly marking a card **Private** skips background Civitai lookup for that file. |
| **↺ / Save now** | Restore an overridden field to its imported or default value. Edits autosave, and **Save now** saves immediately or retries a failed save. |
| **☆ / ★** | Add or remove a favorite. Turn on **Filters → Favorites** to see your shortlist. |
| **Prompts** | Save multiline default positive and negative prompts. Copy either one from the card to try it in your workflow. |
| **Relink missing file** | Choose a replacement local file for a card whose file went missing. Studio also preserves cards for renamed files it can identify. |

---

<p align="center">
  <img src="docs/media/lora-card.webp" width="600" alt="DC Dark Fantasy Style 11 with its creator, file details, tags, and examples.">
</p>
<p align="center">
  <img src="docs/media/edit-card.webp" width="600" alt="Edit LoRA form with display name, base model, recommended strength, notes, tags, and triggers.">
</p>
<p align="center">
  <img src="docs/media/default-prompts.webp" width="600" alt="LoRA prompts dialog with separate fields for the default prompt and negative prompt.">
</p>

</div>

</details>

---

<details>
<summary><strong>Gallery and example settings</strong></summary>

<div align="justify">

<p align="justify">Keep the image or video that sold you on a LoRA, then save the prompt and generation settings you used to reproduce it.</p>

| Option | What it does |
| --- | --- |
| **Add images / drag and drop** | Add PNG, JPEG, or WebP examples from your machine. The gallery shows up to 15 examples and prioritizes your cover, personal examples, and edited examples. Archived examples remain available in library exports. |
| **Thumbnails / arrows / Fit / Expand image** | Browse examples, zoom and pan images, or open a larger view. Use `←` and `→` to browse, `+` and `−` or Ctrl/Cmd + scroll to zoom, `0` to fit, and double-click to expand an image. |
| **Load full size / Play video / Expand video** | Load the original Civitai image or play an imported MP4 or WebM in the card. You can expand the video player. |
| **Prompt & settings** | View or edit an example’s positive prompt, negative prompt, and settings such as seed, sampler, steps, CFG, or strength. Settings accept text or JSON. Copy either prompt or choose **Use as default** to save it to the card. |
| **Example actions** | Set the cover, move an example left or right, add or edit a caption, replace a local example, or remove an example from the gallery. The cover appears in the library and picker. |

---

<p align="center">
  <img src="docs/media/gallery-actions.webp" width="600" alt="Example gallery with controls for setting a cover, reordering, captioning, and removing examples.">
</p>
<p align="center">
  <img src="docs/media/example-settings.webp" width="600" alt="Prompt and settings for an example, with generation metadata and a button to use the prompt as the LoRA default.">
</p>
<p align="center">
  <img src="docs/media/gallery-video.webp" width="600" alt="An imported Civitai video playing in the DC Organic Mechanical example gallery.">
</p>

</div>

</details>

---

<details>
<summary><strong>Automatic and manual Civitai tools</strong></summary>

<div align="justify">

<p align="justify">Your library and stacks work without an account. Choose when to look up metadata and examples, and keep your local edits when a card syncs.</p>

| Option | What it does |
| --- | --- |
| **Tools → Auto Civitai lookup** | On by default. Opening the library, picker, or a card checks eligible unlinked LoRAs by SHA-256 in the background. Turn it off to browse without automatic Civitai requests. |
| **Civitai → Look up by SHA-256** | Run a one-off lookup for the file on this card, even with automatic lookup disabled. |
| **Civitai → Link manually** | Link a model by URL, or enter a version URL or ID to pick the exact version. |
| **Civitai → Refresh** | Update available metadata and examples for an already linked version. |
| **Civitai → Download examples for offline use** | Cache the visible remote examples locally for later browsing. |
| **Open on Civitai / Cancel sync** | Visit the linked model page, or cancel a sync while it’s running. |

---

<p align="center">
  <img src="docs/media/picker-tools.webp" width="600" alt="Tools menu showing the automatic Civitai lookup toggle and the rescan action.">
</p>

[Civitai lookup, retry behavior, and optional authentication](docs/guide.md#automatic-civitai-lookup)


</div>

</details>

---

<details>
<summary><strong>Backups and library tools</strong></summary>

<div align="justify">

<p align="justify">Use a ZIP to pack your working library with its cached media, or use JSON to carry the catalog and presets in a smaller file.</p>

| Option | What it does |
| --- | --- |
| **Backups → Export ZIP** | Save cards, presets, covers, gallery ordering, and cached examples together. Studio stops the export if a visible personal example is missing its original. LoRA weights stay in your model folders. |
| **Backups → Export JSON** | Export the catalog, presets, and example references for a smaller backup. |
| **Backups → Import backup** | Import a Studio ZIP or JSON. Cards merge by ID or relative path and keep existing local edits and same-name presets. Studio reports any local examples skipped because an older ZIP lacks their originals. |
| **Tools → About** | Show the Seventh Moon Labs logo and a short description of the Studio inside ComfyUI. |

[Move a library or workflow to another ComfyUI installation](docs/guide.md#back-up-or-move-a-library)


</div>

</details>

---

## Inspiration

rgthree’s **Power Lora Loader** was my go-to. Its compact stack, row controls, and separate model and CLIP strengths shaped the way I work. I built Studio to make the rest of that experiment easier to pick up again, from finding yesterday’s downloads to keeping the prompts, covers, and examples behind a favorite combination.

Studio grew into a visual library and a pair of dedicated loaders for that workflow. You can group a stack, choose which triggers go downstream, and take a named preset and its reference library to another ComfyUI install. [rgthree’s Power Lora Loader](https://github.com/rgthree/rgthree-comfy#power-lora-loader)

---

## Demo credits

The featured LoRAs are free downloads by **[dkpc69](https://civitai.com/user/dkpc69)** on Civitai.

- [DC Weirdcore Arthouse Folklore Fantasy](https://civitai.com/models/3039756) and [DC Sci-Fi Grunge](https://civitai.com/models/3053219), featured in the stack demo.
- [DC Organic Mechanical](https://civitai.com/models/3077304?modelVersionId=3507407), featured in the video gallery. The imported gallery clip is by [yajukun](https://civitai.com/user/yajukun).
- [DC Dark Fantasy Style 11](https://civitai.com/models/3071600?modelVersionId=3498918), featured in the LoRA card.
- [DC 1980's Sword and Sorcery Movie](https://civitai.com/models/2395594?modelVersionId=3452387), featured in the image gallery and prompt editor.

## Project links

[User guide](docs/guide.md) · [Guide technique en français](README.fr.md) · [v0.5.8 release notes](https://github.com/marcmalade/SeventhMoon-LoRA-Studio/releases/tag/v0.5.8) · [Report an issue](https://github.com/marcmalade/SeventhMoon-LoRA-Studio/issues) · [Developer checks](TESTS.md) · [MIT license](LICENSE)

Made by **Seventh Moon Labs**.
