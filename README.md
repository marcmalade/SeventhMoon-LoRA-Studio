# Seventh Moon LoRA Studio

**Just downloaded a LoRA?** Choose **File date · newest first** in ComfyUI and try it straight from the sidebar. Add a second style, swap their order without retyping the strengths, then save the pair for your next workflow.

<p align="center">
  <img src="docs/media/v058-node.png" width="439" alt="SML Power LoRA with DC Sci-Fi Grunge at 0.8 and DC Weirdcore at 1.0, each with independent MODEL and CLIP controls.">
</p>

<p align="center">
  <strong><a href="https://github.com/marcmalade/SeventhMoon-LoRA-Studio/releases/download/v0.5.8/SeventhMoon-LoRA-Studio.zip">Download v0.5.8</a></strong> ·
  <a href="https://registry.comfy.org/publishers/seventh-moon-labs/nodes/seventh-moon-lora-studio">Comfy Registry</a> ·
  <a href="https://github.com/marcmalade/SeventhMoon-LoRA-Studio/releases/tag/v0.5.8">What’s new</a> ·
  <a href="#see-it-in-action">Watch the demo</a>
</p>

Seventh Moon LoRA Studio pairs a visual library with two **SML Power LoRA** loaders. Keep the example that caught your eye, its prompt and your own notes together on one card.

**In 0.5.8** · Faster search in large libraries, lighter stack loading and a dedicated **[Backups](#back-up-your-library)** menu. Export your collection even while picking a LoRA.

<p align="center">
  <strong><a href="#installation">Installation</a></strong> ·
  <a href="#test-your-newest-downloads">Newest downloads</a> ·
  <a href="#build-and-reorder-a-stack">Build a stack</a> ·
  <a href="#keep-the-prompt-with-the-picture">Cards</a> ·
  <a href="#save-and-reuse-a-stack">Presets</a> ·
  <a href="#back-up-your-library">Backups</a> ·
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

1. Search for **Seventh Moon LoRA Studio** in **ComfyUI Manager** and install the pack. For a manual install, extract the [v0.5.8 ZIP](https://github.com/marcmalade/SeventhMoon-LoRA-Studio/releases/download/v0.5.8/SeventhMoon-LoRA-Studio.zip) into `ComfyUI/custom_nodes/` and [install the dependencies](docs/guide.md#installation) with ComfyUI’s Python. Keep one copy of the extension.
2. Restart ComfyUI. Add **Seventh Moon Labs → SML Power LoRA** to your graph and open **SML LoRA Library** in the sidebar.

---

## Test your newest downloads

1. Drop a compatible LoRA into a configured `loras` folder. If it hasn’t appeared yet, choose **Tools → Rescan files**.
2. Pick **File date · newest first** in the sidebar or **+ Add LoRA**. Studio remembers the sort in this browser. Clear the grouping for one list across all base models.
3. Click **+** or the row to add it. Click the **title** or **See** to inspect the card first.

<p align="center">
  <img src="docs/media/v058-library.png" width="782" alt="The sidebar sorted by file date, the two-LoRA stack and its two menus. Row options include Move up and Move down. Stack options include Presets.">
</p>

**Two menus, two jobs.** The **…** on a row moves that LoRA. The **…** beside **+ Add LoRA** groups the stack or opens its presets.

File date uses the last modification time on disk. A copy that retains an older timestamp sorts by that date. To revisit a card you just edited, choose **Card updates · newest first**.

<details>
<summary><strong>All 11 sort options</strong></summary>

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

**Try the pair in the screenshot.** Set *DC Sci-Fi Grunge* to `0.8` and *DC Weirdcore Arthouse Folklore Fantasy* to `1.0`. Open **… → Move up** on Weirdcore. It moves to the top at `1.0`, and Grunge stays at `0.8` in the second row. **Move down** reverses the swap. Each row keeps its MODEL and CLIP strengths, checkbox, category and selected triggers.

**Try it with the same seed and prompt.** Uncheck one row to see what the other contributes. Switch **Enabled** off to compare the entire stack with the base model.

**Group by category** folds long stacks into sections. Choose **Show application order** to see the sequence the loader actually uses. [Workflow wiring and model compatibility](docs/guide.md#add-loras-to-a-workflow)

### See it in action

Follow one stack from the sidebar to a saved preset. The recording shows an earlier layout of the same controls.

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
| **Row … → Move up / Move down** | Change the application order. **Remove from stack** removes only this row. |
| **ⓘ → Apply to stack** | Reapply the card’s recommended model strength. Set a strength to zero to skip that branch. |
| **Row … → Set category** | Set a workflow category, clear the field for an uncategorized row, or choose **Use library category** to inherit from the card. |
| **Stack options → Group by category / Show application order** | Switch between collapsible categories and the flat application order. Use **Expand all groups** or **Collapse all groups** when multiple groups are available. |

</div>

</details>

---

## Keep the prompt with the picture

Open **See** on a LoRA. The Weirdcore card below gives you the trigger `DCWRDFNTSY` and a gallery of examples. Find a look you like, open **Prompt & settings**, then **Copy prompt** for one test or **Use as default** to keep it on the card.

<p align="center">
  <img src="docs/media/v058-card.png" width="860" alt="DC Weirdcore Arthouse Folklore Fantasy by dkpc69. Its card shows the trigger DCWRDFNTSY, tags, file details, an example and Prompt &amp; settings.">
</p>

**Make it yours.** Drag in a result you made and choose **Example actions → Set as cover**. Add a note about the strength that worked, or star the card and find it later under **Filters → Favorites**.

---

## Save and reuse a stack

Open **…** beside **+ Add LoRA**, choose **Presets → Save current stack** and name it *Grunge + Weirdcore*. The preset keeps row order, strengths, toggles, selected triggers and grouping. Studio asks before overwriting a preset with the same name.

<p align="center">
  <img src="docs/media/v058-presets.png" width="450" alt="Stack presets with Save current stack and a saved Grunge + Weirdcore combination.">
</p>

In a different workflow on the same ComfyUI instance, open **Presets** on another SML Power LoRA node and click the name. **Loading replaces the current stack on that node.** Use **×** to delete a preset. Saving a workflow also saves its own stack.

---

## Back up your library

Open **Backups** in the sidebar, the expanded library or **+ Add LoRA**. The file downloads to your browser, even when ComfyUI runs on a different machine.

<p align="center">
  <img src="docs/media/v058-backups.png" width="450" alt="LoRA Library Backups in the sidebar with Export ZIP, Export JSON and Import backup.">
</p>

| Choose | What travels with you |
| --- | --- |
| **Export JSON** | Cards, presets and references to examples. |
| **Export ZIP** | The catalog and presets plus cached gallery media, covers and gallery order. |

**Moving to another install?** Copy the LoRA weights separately, keeping their relative paths under `loras`. Open **SML LoRA Library → Backups → Import backup** on the destination. Existing local edits and same-name presets take priority. [Transfer guide](docs/guide.md#back-up-or-move-a-library)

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

Press **Esc** to close an open menu. Click outside a Studio dialog or use its **×** to close it.

<p align="center">
  <img src="docs/media/v050-library-tiles.webp" width="760" alt="The same LoRA shown in two category groups in the expanded library.">
</p>
<p align="center">
  <img src="docs/media/v050-category-batch.webp" width="600" alt="Two uncategorized LoRAs selected for batch assignment to Characters and Styles.">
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
| **↺ / Save now** | Restore an overridden field to its imported or default value. Edits autosave, and **Save now** saves immediately or retries a failed save. **Discard unsaved changes** keeps your last saved edits. |
| **☆ / ★** | Add or remove a favorite. Turn on **Filters → Favorites** to see your shortlist. |
| **Prompts** | Save multiline default positive and negative prompts. Copy either one from the card to try it in your workflow. |
| **Relink missing file** | Choose a replacement local file for a card whose file went missing. Studio also preserves cards for renamed files it can identify. |

---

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
| **Tools → Auto Civitai lookup** | On by default. Opening the library, picker, or a card checks eligible unlinked LoRAs by SHA-256 in the background. Switch it off to stop automatic lookups, including a file hash in progress. |
| **Civitai → Look up by SHA-256** | Run a one-off lookup for the file on this card, even with automatic lookup disabled. |
| **Civitai → Link manually** | Link a model by URL, or enter a version URL or ID to pick the exact version. |
| **Civitai → Refresh** | Update available metadata and examples for an already linked version. |
| **Civitai → Download examples for offline use** | Cache the visible remote examples locally for later browsing. |
| **Open on Civitai / Cancel sync** | Visit the linked model page, or cancel a sync while it’s running. |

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
| **Backups → Export ZIP** | Save cards, presets, covers, gallery ordering, and cached examples together. If a missing original blocks export, add the exact same image again to recover the existing example, caption and cover selection. LoRA weights stay in your model folders. |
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

- [DC Weirdcore Arthouse Folklore Fantasy](https://civitai.com/models/3039756) and [DC Sci-Fi Grunge](https://civitai.com/models/3053219), featured in the stack and card walkthrough.
- [DC Organic Mechanical](https://civitai.com/models/3077304?modelVersionId=3507407), featured in the video gallery. The imported gallery clip is by [yajukun](https://civitai.com/user/yajukun).
- [DC 1980's Sword and Sorcery Movie](https://civitai.com/models/2395594?modelVersionId=3452387), featured in the image gallery and prompt editor.

## Project links

[User guide](docs/guide.md) · [Guide technique en français](README.fr.md) · [v0.5.8 release notes](https://github.com/marcmalade/SeventhMoon-LoRA-Studio/releases/tag/v0.5.8) · [Report an issue](https://github.com/marcmalade/SeventhMoon-LoRA-Studio/issues) · [Developer checks](TESTS.md) · [MIT license](LICENSE)

Made by **Seventh Moon Labs**.
