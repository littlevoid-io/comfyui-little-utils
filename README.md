# comfyui-little-utils

Small utility nodes for ComfyUI.

## Install

Clone this repo into `ComfyUI/custom_nodes/` and restart ComfyUI.

## Nodes

### String Cache (Freeze)

Freezes a string, or a list of strings. Found under `utils/cache`.

- **`frozen` off:** the input passes through and is copied into the `cached` box.
- **`frozen` on:** the input is ignored and the `cached` text is returned. Nodes feeding the input do not run, and changing them does not re-run anything downstream.

The cache is stored in the node's `cached` widget, so it is saved with the workflow.

Notes:

- `cached` holds a JSON list of strings. While frozen you can edit it by hand; plain text that is not a JSON list is treated as one string.
- Edits to `cached` while not frozen are overwritten on the next run.
- Switching `frozen` on re-runs downstream nodes once, even though the text is the same.
- The cache is only captured while the workflow's tab is open and active in the browser.
- If `frozen` is on and `cached` is empty, the input runs once to fill it.
