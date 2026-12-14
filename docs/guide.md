# Seventh Moon LoRA Studio user guide

A local LoRA library and stack loaders for ComfyUI. Organize adapters for any base model, build stacks with per-LoRA strengths, and keep prompts, settings, and example images on each card.

[Project overview](../README.md) · [Comfy Registry](https://registry.comfy.org/publishers/seventh-moon-labs/nodes/seventh-moon-lora-studio) · **[Download the latest ZIP](https://github.com/marcmalade/SeventhMoon-LoRA-Studio/releases/latest/download/SeventhMoon-LoRA-Studio.zip)** · [Documentation française](../README.fr.md)

## Installation

**ComfyUI Manager.** Search for **Seventh Moon LoRA Studio** or `seventh-moon-lora-studio`. If you want a specific release, select it in Manager when available or use its ZIP from [GitHub Releases](https://github.com/marcmalade/SeventhMoon-LoRA-Studio/releases).

**ZIP installation.** Download the latest ZIP above and extract it into `ComfyUI/custom_nodes/`. The result should be `ComfyUI/custom_nodes/SeventhMoon-LoRA-Studio/__init__.py`. Install the dependencies using ComfyUI's Python 3.11 or newer.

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
3. Use the row’s **…** menu to set a workflow category, choose **Move up** or **Move down**, or remove that LoRA. Moving a row changes the application order and keeps its strengths, enabled state, category, and selected triggers. Open **Stack options** and choose **Group by category** for collapsible groups.
4. Open **Stack options → Presets → Save current stack** to create a named preset. Select its name from another node on this ComfyUI instance to load it into that node. The workflow also saves its own LoRA paths, enabled states, strengths, order, selected triggers, and grouping. Click outside a menu to close it.

Both variants use ComfyUI's native LoRA loading and match weights against the connected model or text encoder. Use a compatible LoRA for your checkpoint. If a format or adapter requires a dedicated loader, keep that loader in the workflow. SML reports the file name if the selected LoRA applies no native patches. [Native LoRA loaders](https://docs.comfy.org/built-in-nodes/LoraLoader)

Open workflows saved with older model-specific nodes in ComfyUI and save them again. Their graph nodes migrate to **SML Power LoRA (Model Only)** with the same connections and stack settings. For older API payloads sent directly to ComfyUI, regenerate the payload from the updated workflow or set the old node's `class_type` to `SMLPowerLoRA`.

## Library, prompts, and galleries

Open **SML LoRA Library** in the sidebar. The library and picker show LoRAs from ComfyUI's configured `loras` paths, including subdirectories. Use **+** or click a row in the sidebar to add its LoRA to the selected stack. **Expand** and the node picker offer **List** and portrait **Tiles** that show the whole preview at its original proportions. Click a result to add it, or click its title or **See** to view and edit its full card. Click outside a dialog or on its **×** to close it.

Use **Add to category** on a full card, or open **Edit** to select a suggested category or type a new one. **Use base model category** fills the category from the card’s current base model. Suggestions include Wan, SD 1.5, SDXL, Illustrious, Pony, FLUX, Qwen, and Kroma. They include the public models from the [Civitai base model selector](https://github.com/civitai/civitai/blob/91d6a437682b51b15668290458bbefa168f1c4ac/packages/civitai-shared/src/basemodel.constants.ts).

**Group by category** displays category headings. Open a heading’s **Add LoRAs** to search and select a batch. To categorize several unassigned cards, open **Unassigned → Assign LoRAs**, select cards, and choose an existing category or type a new one. For example, check **Starts with**, enter `kr2-`, and use **Select visible** to assign those files to **Krea 2**. The old **Krea 2 Turbo** category is included in **Krea 2**.

Open **Filters → Hidden categories**, check the categories to hide, and select **Save visibility**. The browser remembers which categories to omit from the library and picker, including when you search, group results, or choose LoRAs for a batch. Turn on **Show hidden categories** in **Filters** to reveal them in the current view.

Under **Filters → Base models**, check as many families as you want. Results include any selected family and still respect the other filters. **Clear** shows all base models again. The browser remembers the family selection for the library and picker.

**Filters → Categories** accepts multiple categories. Check **Unassigned** to show cards with no category. When it is the only selected category, the **Assign LoRAs** button also appears in the results without turning on grouping.

Use the sort menu next to the result count to sort by display name, file size or file modification date in either direction. Choose **File date · newest first** to see recently modified files at the top. The browser remembers your choice for the library and picker. Use **Tools → Rescan files** to refresh the local file metadata immediately.

- **LoRA cards**. **Edit** opens common fields, with secondary fields under **More fields**. Changes autosave. **Save now** is available for an immediate save or retry.
- **LoRA prompts**. Open **Prompts** to type or paste a default prompt and negative prompt. Both fields support multiline text and autosave.
- **Example gallery**. Add or drag in PNG, JPEG and WebP images, or browse videos imported from Civitai. The gallery shows up to 15 examples, prioritizing the cover, personal examples and edited captions or settings. Older examples remain in backups. Use `←` and `→` to browse, `+` and `−` to zoom images, and `0` to fit.
- **Prompts per image**. Open **Prompt & settings** to view or edit generation metadata. Copy a prompt or use it as the LoRA default. Changes autosave.
- **Renamed files**. The library preserves a card when it can identify a file after a rename. To restore the link manually, open a missing card and use **Relink missing file**.

## Automatic Civitai lookup

Opening the library, picker or a card starts a background lookup of eligible unlinked files. The extension sends the SHA-256 hash to Civitai. Cards you explicitly mark **Private** are skipped, and an unchanged file with no match is retried after seven days. Turn off **Auto Civitai lookup** under **Tools** to keep library browsing offline. You can still link a model by URL or version ID from a card's **Civitai** menu.

Synchronization preserves local edits and uses up to 15 gallery slots per LoRA. Civitai controls which examples and generation metadata its API exposes. On a previously linked card, choose **Civitai → Refresh** to fetch videos. Video thumbnails show the available Civitai poster and a play icon. Choose **Play video** to load an MP4 or WebM clip into the built-in player. **Download examples for offline use** saves the visible remote examples to the local cache.

If you need authenticated Civitai requests, set your own `SML_CIVITAI_API_TOKEN` in the environment that launches ComfyUI. The token is sent only to `https://civitai.com/api/v1/`. Local cards remain available when Civitai is offline. [Civitai API reference](https://github.com/civitai/civitai-developer-docs/blob/main/site/reference/index.md)

## Back up or move a library

The SQLite catalog and cached media live in `seventh-moon-lora-studio/` under the ComfyUI user directory. **Export ZIP** includes cards, presets, cached media, their order and covers. **Export JSON** carries the catalog, presets, and media references. **Import backup** merges by card ID or relative file path and preserves existing local edits. When preset names overlap, it keeps the destination preset.

Anyone with access to the ComfyUI instance can access this shared catalog. For access over a network, put ComfyUI behind an authenticated gateway or use a private network.

To reuse a preset on another ComfyUI instance, install the extension and place the LoRA files in the same relative locations within its configured `loras` directories. Import the library ZIP or JSON there, then choose the preset from **Stack options → Presets** on the destination node. Use the ZIP to transfer cached images and videos with the catalog. A saved workflow can also carry its stack to the destination directly.

## Development and license

See [TESTS.md](../TESTS.md) for the compatibility checks and how to run them. The [French documentation](../README.fr.md#api-locale) includes the local API route table.

The code and documentation use the [MIT license](../LICENSE). The Seventh Moon Labs logo is a brand asset owned by Seventh Moon Labs.
