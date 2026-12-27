# comfyui-little-utils

Small utility nodes for ComfyUI.

## Install

Clone this repo into `ComfyUI/custom_nodes/` and restart ComfyUI.

## Nodes

### String Cache (Freeze)

Freezes a string, or a list of strings. Found under `utilities/little-utils`.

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

Builds a list of seeds from one starting seed. Found under `utilities/little-utils`.

- **`fixed`:** the same seed repeated.
- **`increment` / `decrement`:** the starting seed, then `step` more or less each time.
- **`random`:** different seeds derived from the starting seed. The same starting seed always gives the same list.

Outputs the first seed on its own, the whole list, and the count.

Notes:

- `step` and `max` are advanced inputs. Seeds stay between 0 and `max` and wrap around past it.
- Lower `max` to 4294967295 for nodes that only accept 32-bit seeds.
- `random` gives no repeats unless `count` is larger than the number of seeds available.

### XY Plot Lists

Turns a set of X and Y values into two lists you can feed into an XY plot. Found under `utilities/little-utils`.

- **`cols` / `rows`:** how many X and Y values you want. The node shows one `x_N` field per column and one `y_N` field per row, each starting at 0.0.
- **Outputs:** every combination of X and Y, as an X list and a Y list of the same length (`cols` × `rows`).

Each pair of lists comes as float, int, string, and bool.

Notes:

- Combinations go row by row: all X values for `y_1`, then all X values for `y_2`, and so on.
- Int drops the decimals (1.9 becomes 1). Bool is false for 0 and true for anything else.
- String shows whole numbers without a decimal point (`2`, not `2.0`).
- Up to 16 columns and 16 rows. Lowering a count hides the extra fields but keeps their values.
