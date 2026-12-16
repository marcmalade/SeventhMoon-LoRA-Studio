# Seventh Moon LoRA Studio user guide

A local LoRA library and stack loaders for ComfyUI. Organize adapters for any base model, build stacks with per-LoRA strengths, and keep prompts, settings, and example images on each card.

[Project overview](../README.md) · [Comfy Registry](https://registry.comfy.org/publishers/seventh-moon-labs/nodes/seventh-moon-lora-studio) · **[Download the 0.5.8 ZIP](https://github.com/marcmalade/SeventhMoon-LoRA-Studio/releases/download/v0.5.8/SeventhMoon-LoRA-Studio.zip)** · [0.5.8 release notes](https://github.com/marcmalade/SeventhMoon-LoRA-Studio/releases/tag/v0.5.8) · [Documentation française](../README.fr.md)

## Installation

**ComfyUI Manager.** Search for **Seventh Moon LoRA Studio** or `seventh-moon-lora-studio`. If you want a specific release, select it in Manager when available or use its ZIP from [GitHub Releases](https://github.com/marcmalade/SeventhMoon-LoRA-Studio/releases/latest).

**ZIP installation.** Download the release ZIP above and extract it into `ComfyUI/custom_nodes/`. The result should be `ComfyUI/custom_nodes/SeventhMoon-LoRA-Studio/__init__.py`. Install the dependencies using ComfyUI's Python 3.11 or newer.

**Git installation.** Clone the repository from the ComfyUI directory.

```sh
git clone https://github.com/marcmalade/SeventhMoon-LoRA-Studio.git custom_nodes/SeventhMoon-LoRA-Studio
```

**Dependencies for Git or ZIP installation.** From the same directory, use ComfyUI’s Python environment.

```sh
python -m pip install -r custom_nodes/SeventhMoon-LoRA-Studio/requirements.txt
```

**Windows Portable.** After cloning or extracting into `ComfyUI/custom_nodes/`, run this command from the portable installation directory.

```cmd
python_embeded\python.exe -m pip install -r ComfyUI\custom_nodes\SeventhMoon-LoRA-Studio\requirements.txt
```

Restart ComfyUI. The extension works with Pillow and aiohttp versions used by ComfyUI, including installations that share Pillow 12 with other extensions. On Pillow versions before 13, the browser displays the image previews from the stored files. With Pillow 13 or newer, LoRA Studio can generate smaller preview files on the server. The nodes and local library work without an account or API token. [ComfyUI installation guide](https://docs.comfy.org/installation/install_custom_node)

To update a Git installation, run `git pull --ff-only` inside the existing node folder. For a ZIP installation, replace the existing node folder with the one from the latest ZIP. Rerun the dependency command and restart ComfyUI. The library is stored in the ComfyUI user directory.

## Add LoRAs to a workflow

| Node | Connections |
| --- | --- |
| **SML Power LoRA (Model Only)** | Connect `MODEL` between your model loader and sampler or guider. |
| **SML Power LoRA (Model and CLIP)** | Connect both `MODEL` and `CLIP`. Send the `CLIP` output to the workflow's text encoder node. |

Find both nodes under **Seventh Moon Labs**. A prompt is optional for the loader. The optional `STRING` output contains only trigger words you explicitly select.

1. Click **Add LoRA**. The row starts with the card's recommended strength when available, or `1` otherwise.
2. Use the arrows in each strength field to adjust it in steps of `0.05`, or type an exact value. The Model and CLIP variant gives you independent `MODEL` and `CLIP` values. Set either value to `0` to skip that branch. To reapply the recommended model strength, open `ⓘ` and click **Apply to stack**.
3. Use the row’s trash button to remove its LoRA from the stack. The **…** menu can move the row or set its workflow category. Clear the category field to leave the row uncategorized, or choose **Use library category** to inherit from the card. Open **Stack options → Group by category** for collapsible groups.
4. Open **Stack options → Presets → Save current stack** to create a named preset. Studio asks for confirmation before replacing a same-name preset. Select its name from another node on this ComfyUI instance to load it. The workflow also saves LoRA paths, strengths, enabled states, order, selected triggers, and grouping.

Both variants use ComfyUI's native LoRA loading and match weights against the connected model or text encoder. Use a compatible LoRA for your checkpoint. If a format or adapter requires a dedicated loader, keep that loader in the workflow. SML reports the file name if the selected LoRA applies no native patches. [Native LoRA loaders](https://docs.comfy.org/built-in-nodes/LoraLoader)

Open workflows saved with older model-specific nodes in ComfyUI and save them again. Their graph nodes migrate to **SML Power LoRA (Model Only)** with the same connections and stack settings. For older API payloads sent directly to ComfyUI, regenerate the payload from the updated workflow or set the old node's `class_type` to `SMLPowerLoRA`.

## Library, prompts, and galleries

Open **SML LoRA Library** in the sidebar. The library and picker show LoRAs from ComfyUI's configured `loras` paths, including subdirectories. Use **+** or click a sidebar row to add its LoRA to the only SML Power LoRA loader in the current graph, even if it is deselected. With several loaders, Studio uses the selected loader or last one used, and asks you to choose when needed. **Expand** and the node picker offer **List** and portrait **Tiles** that show the whole preview at its original proportions. Click a result to add it, or click its title or **See** to view and edit its full card. Click outside a dialog or on its **×** to close it.

Use **Category** on a library result or **Categories** on a full card or in **Edit**. Search and check one or more categories, then click **Apply**. **Artistic**, **Characters**, **NSFW**, and **Styles** are available by default. **+ New Category** at the bottom of the menu creates a category.

**Group by…** offers base model and category headings in either order. A LoRA appears in each of its category groups. Open a category heading’s **Add LoRAs** to assign a batch to that group. In **Unassigned → Assign LoRAs**, select cards and choose one or more destinations.

Open **Filters → Hidden categories**, check the categories to hide, and select **Save visibility**. The browser remembers which categories to omit from the library and picker, including when you search, group results, or choose LoRAs for a batch. Turn on **Show hidden categories** in **Filters** to reveal them in the current view.

Under **Filters → Base models**, type a prefix to narrow the checkbox list. For example, `kr` finds Krea, Krea 2, Krea 2 Turbo, and Kroma. The suggestions include the public Civitai model list, even for models absent from the library, plus model names on local cards. The browser remembers checked models. **Clear** resets the selection. [Civitai base model selector](https://github.com/civitai/civitai/blob/87b6097459a437a668c67b7e562477fcf4c0b8c3/packages/civitai-shared/src/basemodel.constants.ts)

Open **Categories** in the toolbar to search and check the categories to display. When the base model filter is also active, a card must match a selected model and a selected category. Check **Unassigned** to show cards with no categories. Use the **×** next to a category and confirm to delete it. Cards with other categories remain in those groups. Cards with none move to **Unassigned**.

Use the sort menu next to the result count to sort by display name, base model, category, file size or file modification date in either direction. **Card updates · newest first** puts recently edited or synced cards first. Choose **File date · newest first** to see recently modified files at the top. The browser remembers your choice for the library and picker. Use **Tools → Rescan files** to refresh the local file metadata immediately.

- **LoRA cards**. **Edit** opens common fields, with secondary fields under **More fields**. Changes autosave. If a save fails, retry with **Save now** or choose **Discard unsaved changes** and confirm. Earlier saved edits are preserved.
- **LoRA prompts**. Open **Prompts** to type or paste a default prompt and negative prompt. Both fields support multiline text and autosave.
- **Example gallery**. Add or drag in PNG, JPEG and WebP images, or browse videos imported from Civitai. The gallery shows up to 15 examples, prioritizing the cover, personal examples and edited captions or settings. Older examples remain in backups. Use `←` and `→` to browse, `+` and `−` to zoom images, and `0` to fit.
- **Prompts per image**. Open **Prompt & settings** to view or edit generation metadata. Copy a prompt or use it as the LoRA default. Changes autosave.
- **Renamed files**. The library preserves a card when it can identify a file after a rename. To restore the link manually, open a missing card and use **Relink missing file**.

## Automatic Civitai lookup

Opening the library, picker or a card starts a background lookup of eligible unlinked files. The extension sends the SHA-256 hash to Civitai. Cards you explicitly mark **Private** are skipped, and an unchanged file with no match is retried after seven days. Turn off **Auto Civitai lookup** under **Tools** to keep library browsing offline. You can still link a model by URL or version ID from a card's **Civitai** menu.

Synchronization preserves local edits and uses up to 15 gallery slots per LoRA. Civitai controls which examples and generation metadata its API exposes. On a previously linked card, choose **Civitai → Refresh** to fetch videos. Video thumbnails show the available Civitai poster and a play icon. Choose **Play video** to load an MP4 or WebM clip into the built-in player. **Download examples for offline use** saves the visible remote examples to the local cache.

If you need authenticated Civitai requests, set your own `SML_CIVITAI_API_TOKEN` in the environment that launches ComfyUI. The token is sent only to `https://civitai.com/api/v1/`. Local cards remain available when Civitai is offline. [Civitai API reference](https://github.com/civitai/civitai-developer-docs/blob/main/site/reference/index.md)

## Back up or move a library

Open **SML LoRA Library → Backups → Export ZIP**. You can also export from **+ Add LoRA → Backups**. On a remote ComfyUI server, the archive downloads to the device running your browser. It does not contain model weight files.

The SQLite catalog and cached media live in `seventh-moon-lora-studio/` under the ComfyUI user directory. **Export ZIP** includes cards, presets, cached media, their order, and covers. Studio stops the export if a visible personal example is missing its original. Add the exact original image again to restore the missing example and keep its caption and cover selection, or use **Export JSON** to save the catalog, presets, and media references.

**Backups → Import backup** in the full library merges by card ID or relative file path and preserves existing local edits and same-name presets. If an older ZIP is missing an original, Studio reports the skipped local example and imports the available content.

If a personal image is missing from disk, use **Add images** on its card and select the exact original file again. Studio repairs the existing gallery entry and keeps its caption and cover selection. For a different file, use **Example actions → Replace**.

Anyone with access to the ComfyUI instance can access this shared catalog. For access over a network, put ComfyUI behind an authenticated gateway or use a private network.

To reuse a preset on another ComfyUI instance, install the extension and place the LoRA files in the same relative locations within its configured `loras` directories. Import the library ZIP or JSON there, then choose the preset from **Stack options → Presets** on the destination node. Use the ZIP to transfer cached images and videos with the catalog. A saved workflow can also carry its stack to the destination directly.

## Development and license

See [TESTS.md](../TESTS.md) for the compatibility checks and how to run them. The [French documentation](../README.fr.md#api-locale) includes the local API route table.

The code and documentation use the [MIT license](../LICENSE). The Seventh Moon Labs logo is a brand asset owned by Seventh Moon Labs.
