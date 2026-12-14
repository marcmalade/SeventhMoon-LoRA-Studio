# Seventh Moon LoRA Studio

![A creative home for your LoRAs. Seventh Moon Labs wordmark and abstract orbital lines on a graphite background.](docs/media/studio-hero.webp)

**Find a look, layer it with another, and pick up the experiment tomorrow.** Seventh Moon LoRA Studio brings a visual **LoRA library**, editable **cards and galleries**, and two **stack loaders** right into ComfyUI.

<p align="center">
  <strong><a href="https://github.com/marcmalade/SeventhMoon-LoRA-Studio/releases/latest/download/SeventhMoon-LoRA-Studio.zip">↓ Download ZIP</a></strong> ·
  <a href="https://registry.comfy.org/publishers/seventh-moon-labs/nodes/seventh-moon-lora-studio">Comfy Registry</a> ·
  <a href="https://github.com/marcmalade/SeventhMoon-LoRA-Studio/releases/tag/v0.4.3">v0.4.3 release notes</a>
</p>
<p align="center">
  <a href="#see-it-in-action">Watch the demo</a> ·
  <a href="#installation">Install</a> ·
  <a href="docs/guide.md">User guide</a> ·
  <a href="README.fr.md">Français</a>
</p>

## See it in action

Select an **SML Power LoRA** node, then use **+** in the sidebar to send a LoRA straight into its stack. Here, organic sci-fi and dark fantasy land in the same node, each with its own **MODEL** and **CLIP** strengths.

[![Screen recording showing DC Organic Mechanical and DC Dark Fantasy Style 11 being added from the sidebar to the selected LoRA stack.](docs/media/library-to-stack.webp)](docs/media/library-to-stack.mp4)

[Open the six-second MP4](docs/media/library-to-stack.mp4) · [Meet the demo LoRA and example creators](#demo-credits)

## Explore the studio

### Find the right LoRA faster

Browse the LoRAs in your ComfyUI folders through **SML LoRA Library** or the node’s **Add LoRA** picker. Search by name and narrow the results by **multiple base models**, category, source, favorites, or cards with prompts. Sort by name, file size, file date, or recent card updates. Studio remembers your base-model selections and sort order.

<p align="center">
  <img src="docs/media/picker-filters.webp" width="590" alt="The Add LoRA picker filters search results to Krea 2 and Krea 2 Turbo, with category, source, favorite, and prompt controls.">
</p>

<details>
<summary>Explore the sidebar, search, sorting, and tools</summary>

![The SML LoRA Library sidebar next to an empty Power LoRA node in ComfyUI.](docs/media/library-sidebar.webp)

![Search results in the Add LoRA picker, with a thumbnail and source beside each match.](docs/media/picker-search.webp)

![Sort menu showing name, size, file date, and card update options.](docs/media/picker-sort.webp)

![Tools menu showing the automatic Civitai lookup toggle and the rescan action.](docs/media/picker-tools.webp)

</details>

### Build a stack you can remix

| Node | Use it for |
| --- | --- |
| **SML Power LoRA (Model Only)** | A stack on the `MODEL` branch with one strength per LoRA. |
| **SML Power LoRA (Model and CLIP)** | A stack with independent `MODEL` and `CLIP` strengths per LoRA. Set a strength to `0` to skip that branch. |

- **Tune and compare.** Start from the card’s recommended strength when available. Edit values in place, toggle individual rows, and change their application order.
- **Keep the graph tidy.** Organize rows into collapsible categories and save favorite combinations as presets. ComfyUI workflows also save the stack settings.
- **Choose which triggers travel downstream.** The optional **Selected triggers** string output contains the words you select on the stack’s cards.

<details>
<summary>See the Model and CLIP node before adding a LoRA</summary>

![An empty SML Power LoRA node with model and CLIP inputs, both patched outputs, and a Selected triggers output.](docs/media/node.webp)

</details>

### Make every card yours

Give a LoRA a recognizable name and cover, mark it as a favorite, and make it easier to find with tags. Keep trigger words, private notes, and default positive and negative prompts on the card. Save generation settings with individual examples, add and caption your own images, and browse images and videos imported from Civitai.

![DC Dark Fantasy Style 11 with its creator, file details, tags, a fantasy castle image, and a thumbnail gallery.](docs/media/lora-card.webp)

<details>
<summary>Explore example actions, prompts, editing, and video playback</summary>

![Example gallery with controls for setting a cover, reordering, captioning, and removing examples.](docs/media/gallery-actions.webp)

![The Prompt and settings dialog for an example, showing generation metadata and a button to use the prompt as the LoRA default.](docs/media/example-settings.webp)

![Edit LoRA form with display name, base model, recommended strength, notes, tags, and triggers.](docs/media/edit-card.webp)

![LoRA prompts dialog with separate fields for the default prompt and negative prompt.](docs/media/default-prompts.webp)

![An imported Civitai video playing in the DC Organic Mechanical example gallery.](docs/media/gallery-video.webp)

</details>

### Keep your library local

The library and loaders work without an account. Optional **Civitai lookup** matches eligible files by SHA-256 hash and fills in available metadata and previews while preserving your local edits. Switch it off in **Tools** for offline browsing, or mark individual cards **Private** to skip automatic lookup for those files.

Use **Export ZIP** to take cards, presets, covers, and cached examples to another ComfyUI install. LoRA weights stay in your ComfyUI model folders. [Read about Civitai sync and backups](docs/guide.md#automatic-civitai-lookup)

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
