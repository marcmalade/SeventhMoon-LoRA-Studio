# Seventh Moon LoRA Studio test report

Verified with ComfyUI 0.44.0 (`2c75dc1b3`), frontend 1.57.6, Python 3.13, and PyTorch 2.15. Browser tests used an isolated ComfyUI instance and fixtures kept outside the package.

## Passed

The 0.5.8 release checks cover 38 Python tests and a CPU run of the native loader with synthetic weights. Browser checks used separate ComfyUI profiles with automatic Civitai lookup disabled. They covered ZIP export and restore, prefixed downloads, the narrow sidebar, stack controls, and recovery from an unreadable stack. Live service checks below refer to earlier runs.

| Check | Result |
| --- | --- |
| Node registration | The model-only and model-and-CLIP nodes expose the corresponding model sockets and an optional `STRING` output for selected triggers. Saved workflows retain the original model-only socket order. |
| Browser UI | Both stack variants render on the canvas. The picker combines multiple base model selections with search. Clicking outside a stack or filter menu closes it. |
| Gallery | Up to 15 visible examples, with image zoom, thumbnail navigation, cover selection, and on-demand playback of Civitai video. |
| Workflow | The loader connects to both model and text-encoder branches. Serialization preserves paths and independent strengths in the workflow and execution payload. Earlier checks also covered application order and collapsed groups. |
| Strengths | The node applies the card's recommendation when added or requested. It preserves manual edits and accepts a recommendation of zero. |
| Prompts | Multiline text, Unicode, autosave, manual save, clipboard copy, and copying an example prompt to the LoRA default. Local edits take precedence over Civitai metadata. |
| Catalog and backups | File renaming, image replacement, SQLite migration, and JSON and ZIP restore. Tests also cover refused ZIP exports with missing originals and warnings on older incomplete ZIPs. A browser round-trip restored a synthetic image byte for byte and recreated its saved preset in a separate profile. |
| Preset overwrite | In an isolated browser test, cancelling the confirmation preserved the saved preset and the current node settings. |
| Civitai | Live public requests returned paginated images, thumbnails, full-resolution images, and prompts. Simulated responses also covered deduplication and preservation of local edits. |
| Privacy | Local operations use the on-disk catalog. The API rejects cross-origin mutations. Civitai requests validate each redirect against the relevant HTTPS allowlist, and the optional token is sent only to the canonical API. |
| Native LoRA loading | The installed ComfyUI loader applied real weight patches from synthetic `.safetensors` and `.pt` files on both `MODEL` and `CLIP`. The checks covered independent strengths, zero-strength bypass, and a mismatch on the model-only branch. |
| Catalog formats and model labels | The catalog indexes extensions registered for `loras`. The card editor accepts free-form base models, and Civitai metadata can supply any base model name. |

These are loading and patch-level tests. Individual LoRA files and specialized loaders still need verification in the workflows that use them.

## Run the tests

Run the unit tests from the extension directory after installing its requirements.

```sh
python -m unittest discover -s tests -v
```

Run the optional weight-patch check with ComfyUI's Python environment. The script creates its own fixtures and uses the native loader from the supplied ComfyUI checkout.

```sh
python tests/check_native.py --comfy-root /path/to/ComfyUI
```
