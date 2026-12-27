import { app } from "../../scripts/app.js";

// XY Plot Lists declares every x_N / y_N field up front. This shows only the
// first `cols` X fields and the first `rows` Y fields. Fields are hidden, not
// removed, so saved workflows keep their values in the same order.

const NODE_TYPE = "XYPlotLists";
const AXES = { cols: "x", rows: "y" };

function sync(node) {
  const widgets = node.widgets ?? [];
  let changed = false;
  for (const [countName, axis] of Object.entries(AXES)) {
    const count = Number(widgets.find((w) => w.name === countName)?.value) || 1;
    for (const w of widgets) {
      const match = w.name?.match(/^([xy])_(\d+)$/);
      if (!match || match[1] !== axis) continue;
      const hidden = Number(match[2]) > count;
      if (Boolean(w.hidden) === hidden) continue;
      w.hidden = hidden;
      changed = true;
    }
  }
  if (!changed) return;
  // Fit the height to the visible fields, keeping the width.
  node.setSize([node.size[0], node.computeSize()[1]]);
  node.setDirtyCanvas?.(true, true);
}

app.registerExtension({
  name: "XYPlotLists.Fields",

  async beforeRegisterNodeDef(nodeType, nodeData) {
    if (nodeData.name !== NODE_TYPE) return;

    const onNodeCreated = nodeType.prototype.onNodeCreated;
    nodeType.prototype.onNodeCreated = function () {
      const result = onNodeCreated?.apply(this, arguments);
      for (const name of Object.keys(AXES)) {
        const widget = this.widgets?.find((w) => w.name === name);
        if (!widget) continue;
        const callback = widget.callback;
        widget.callback = (...args) => {
          const out = callback?.apply(widget, args);
          sync(this);
          return out;
        };
      }
      sync(this);
      return result;
    };

    // Loading a workflow (or undo) restores the counts without the callback.
    const onConfigure = nodeType.prototype.onConfigure;
    nodeType.prototype.onConfigure = function () {
      const result = onConfigure?.apply(this, arguments);
      sync(this);
      return result;
    };
  },
});
