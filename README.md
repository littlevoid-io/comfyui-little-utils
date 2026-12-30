# comfyui-little-utils

Small utility nodes for ComfyUI.

## Install

Clone this repo into `ComfyUI/custom_nodes/` and restart ComfyUI.

## Nodes

### String Cache (Freeze)

Freezes a string, or a list of strings. Found under `Little Utils`.

- **`frozen` off:** the input passes through and is copied into the `cached` box.
- **`frozen` on:** the input is ignored and the `cached` text is returned. Nodes feeding the input do not run, and changing them does not re-run anything downstream.

- **`update on next run` armed:** the next run passes the input through and stores it, then the node switches `frozen` on and disarms itself. Use it to refresh a frozen cache once.

The cache is stored in the node's `cached` widget, so it is saved with the workflow.

Notes:

- `cached` holds a JSON list of strings. While frozen you can edit it by hand; plain text that is not a JSON list is treated as one string.
- Edits to `cached` while not frozen are overwritten on the next run.
- Switching `frozen` on re-runs downstream nodes once, even though the text is the same.
- The cache is only captured while the workflow's tab is open and active in the browser.
- If `frozen` is on and `cached` is empty, the input runs once to fill it.
- With no input (unconnected, or the node feeding it is bypassed or muted) the stored text is returned in every mode. An armed node stays armed until the input is back.

### Seeds List

Builds a list of seeds from one starting seed. Found under `Little Utils`.

- **`fixed`:** the same seed repeated.
- **`increment` / `decrement`:** the starting seed, then `step` more or less each time.
- **`random`:** different seeds derived from the starting seed. The same starting seed always gives the same list.

Outputs the first seed on its own, the whole list, and the count.

Notes:

- `step` and `max` are advanced inputs. Seeds stay between 0 and `max` and wrap around past it.
- Lower `max` to 4294967295 for nodes that only accept 32-bit seeds.
- `random` gives no repeats unless `count` is larger than the number of seeds available.

### Random Select

Picks random items from a list of strings or from a block of text. Found under `Little Utils`.

- **`text`:** type the items in, one per line. Or connect a string, or a list of strings.
- **`delimiter`:** what separates the items in the text. Defaults to `\n` (a line break).
- **`seed`:** the same seed always gives the same pick. Set it to randomize for a new pick each run, or connect a seed.
- **`count`:** how many items to pick. Defaults to 1.

Outputs the picked items as a list.

Notes:

- A connected list with more than one string is used as is, one item per string. A single string is split on the delimiter.
- In `delimiter`, write `\n` for a line break and `\t` for a tab. Leave it empty to not split.
- Items are trimmed and blank ones are dropped.
- No item is picked twice unless `count` is larger than the number of items.

### XY Plot Lists

Turns a set of X and Y values into two lists you can feed into an XY plot. Found under `Little Utils`.

- **`cols` / `rows`:** how many X and Y values you want. The node shows one `x_N` field per column and one `y_N` field per row, each starting at 0.0.
- **Outputs:** every combination of X and Y, as an X list and a Y list of the same length (`cols` × `rows`).

Each pair of lists comes as float, int, string, and bool.

Notes:

- Combinations go row by row: all X values for `y_1`, then all X values for `y_2`, and so on.
- Int drops the decimals (1.9 becomes 1). Bool is false for 0 and true for anything else.
- String always has two decimals (`2.00`, `0.25`).
- Up to 16 columns and 16 rows. Lowering a count hides the extra fields but keeps their values.

### Model Name selectors

Pick a model file with the native dropdown and get its name as text, for example to draw as a label on an image. Found under `Little Utils`.

There is one node per model type: **Diffusion Model Name**, **Checkpoint Name**, **CLIP Name**, **VAE Name** and **LoRA Name**. They do not load anything.

Outputs:

- **combo** (named after the loader's dropdown, e.g. `unet_name`): connect it to the dropdown of a loader node, so the loader and the label always use the same file.
- **`name`:** the file name without folder or extension, e.g. `flux1-dev`.
- **`filename`:** the file name as shown in the dropdown, e.g. `flux/flux1-dev.safetensors`.
- **`path`:** the full path of the file on disk.

**LoRA Name** also has a `strength` and can be chained, to get one label for several LoRAs:

- **`strength`** (input and output): the strength shown in the label. Connect the output to the loader's strength so both stay the same.
- **`labels`** (input and output): connect the `labels` output of one LoRA Name node to the `labels` input of the next. The last node outputs all of them, e.g. `detail_v2 (0.8), film_grain (0.5)`.

Notes:

- The combo output connects to any dropdown, also on loaders from other node packs. The loader reports an error if the file is not in its own list.
- `path` is empty for VAE entries that are not a single file, such as `pixel_space` or `taesd`.
