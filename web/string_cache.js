import { app } from "../../scripts/app.js";
import { api } from "../../scripts/api.js";

// Mirrors the text a String Cache node just passed through into its `cached`
// widget, so the cache is saved with the workflow.

const NODE_TYPE = "StringCache";

function store(node, output) {
  // Only sent for pass-through runs; frozen runs send nothing.
  const payload = output?.string_cache?.[0];
  if (typeof payload !== "string") return;

  const widget = (name) => node.widgets?.find((w) => w.name === name);
  let changed = false;
  const set = (name, value) => {
    const w = widget(name);
    if (!w || w.value === value) return;
    w.value = value;
    changed = true;
  };

  set("cached", payload);
  // The run was armed with "update on next run": disarm and freeze.
  if (output.string_cache_freeze?.[0] === true && widget("update_once")?.value === true) {
    set("update_once", false);
    set("frozen", true);
  }
  if (!changed) return;

  node.setDirtyCanvas?.(true, true);
  // Mark the workflow as modified so the new cache gets saved.
  app.extensionManager?.workflow?.activeWorkflow?.changeTracker?.captureCanvasState?.();
}

// Execution ids look like "12" or, inside subgraphs, "7:12".
function findNode(executionId) {
  let graph = app.rootGraph ?? app.graph;
  let node = null;
  for (const part of String(executionId).split(":")) {
    node = graph?.getNodeById?.(part) ?? graph?.getNodeById?.(Number(part));
    if (!node) return null;
    graph = node.subgraph;
  }
  return node;
}

app.registerExtension({
  name: "StringCache.Persist",

  async beforeRegisterNodeDef(nodeType, nodeData) {
    if (nodeData.name !== NODE_TYPE) return;
    const onExecuted = nodeType.prototype.onExecuted;
    nodeType.prototype.onExecuted = function (output) {
      onExecuted?.apply(this, arguments);
      store(this, output);
    };
  },

  // The frontend can skip onExecuted when a run finishes before it has
  // registered the job (sub-second runs). Listening to the raw event covers
  // that. The workflow id check keeps results out of other open workflows.
  setup() {
    api.addEventListener("executed", ({ detail }) => {
      const graphId = (app.rootGraph ?? app.graph)?.id;
      if (!detail?.workflow_id || detail.workflow_id !== graphId) return;
      const node = findNode(detail.display_node || detail.node);
      if (node?.type === NODE_TYPE) store(node, detail.output);
    });
  },
});
