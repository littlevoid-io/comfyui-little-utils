"""String Cache: a frozen buffer for a string or a list of strings.

Toggle off: the input is passed through and mirrored into the `cached` widget
(by web/string_cache.js), so the cache is saved with the workflow.
Toggle on:  the input is ignored and the `cached` widget content is returned.
            Upstream nodes are not executed.
`update_once`: the next run passes through and stores, then the node freezes
            itself and the switch turns off.

How upstream is skipped
-----------------------
1. `text` is a lazy input, so ComfyUI only runs upstream if check_lazy_status()
   asks for it.
2. ComfyUI's cache key for a node covers every ancestor's widgets, even through
   a lazy link. So an upstream change (a random seed, say) would still re-run
   this node and everything after it. To prevent that, the on_prompt handler
   below removes the `text` link from the submitted prompt while frozen. The
   wire stays in the UI.
3. While not frozen, the handler blanks `cached` in the submitted prompt, so
   the widget being refreshed after each run does not itself change the cache
   key and trigger a needless re-run.
"""

import json
import logging

from comfy_api.latest import io
from server import PromptServer

NODE_ID = "StringCache"
UI_KEY = "string_cache"
FREEZE_KEY = "string_cache_freeze"

# Sentinel: `text` is absent from kwargs when unconnected or stripped,
# and None when connected but not yet evaluated.
MISSING = object()


def encode_cache(items: list[str]) -> str:
    return json.dumps(items, ensure_ascii=False, indent=1)


def decode_cache(raw) -> list[str]:
    """A JSON array of strings, or (for hand-typed content) one plain string."""
    if not isinstance(raw, str) or raw.strip() == "":
        return []
    try:
        data = json.loads(raw)
    except ValueError:
        return [raw]
    if isinstance(data, list) and data and all(isinstance(x, str) for x in data):
        return data
    return [raw]


def _first(value, default=None):
    """Inputs arrive as lists because the node takes list input."""
    if isinstance(value, (list, tuple)):
        return value[0] if value else default
    return value


def rewrite_prompt(json_data):
    """Runs on every queued prompt, before validation and cache-key computation."""
    prompt = json_data.get("prompt") if isinstance(json_data, dict) else None
    if not isinstance(prompt, dict):
        return json_data
    for node in prompt.values():
        if not isinstance(node, dict) or node.get("class_type") != NODE_ID:
            continue
        inputs = node.get("inputs")
        if not isinstance(inputs, dict):
            continue
        # API clients written before this input existed do not send it.
        armed = inputs.setdefault("update_once", False)
        frozen = inputs.get("frozen")
        if armed is True:
            # An armed run is a pass-through run, whatever `frozen` says.
            frozen = False
        elif armed is not False:
            continue  # driven by a link, see below
        if frozen is True:
            # Only cut the link if there is something to return. With an empty
            # cache the link stays, so the node can fill itself once.
            if decode_cache(inputs.get("cached")):
                inputs.pop("text", None)
        elif frozen is False:
            # With no input (unconnected, or the node feeding it is bypassed or
            # muted) the stored text is what the node returns, so keep it.
            if "text" in inputs and isinstance(inputs.get("cached"), str):
                inputs["cached"] = ""
        # Anything else means `frozen` is driven by a link: leave the prompt
        # alone. Upstream is still skipped at run time via check_lazy_status.
    return json_data


def flatten(value) -> list[str]:
    """Strings from one input item. An upstream node with an untyped output can
    hand over a whole Python list as a single item, so nested lists are unpacked."""
    if value is None:
        return []
    if isinstance(value, (list, tuple)):
        return [s for v in value for s in flatten(v)]
    return [value if isinstance(value, str) else str(value)]


# When this node's result comes from ComfyUI's own cache, the node does not run,
# so nothing would refresh the widget. This flag makes ComfyUI re-send the stored
# UI payload in that case. Older ComfyUI versions do not have it.
_REPLAY_CACHED_UI = (
    {"has_intermediate_output": True}
    if "has_intermediate_output" in getattr(io.Schema, "__dataclass_fields__", {})
    else {}
)


class StringCache(io.ComfyNode):
    @classmethod
    def define_schema(cls):
        return io.Schema(
            **_REPLAY_CACHED_UI,
            node_id=NODE_ID,
            display_name="String Cache (Freeze)",
            category="utilities/little-utils",
            description=(
                "Off: passes the input through and stores it. "
                "On: ignores the input and returns the stored text without running upstream nodes."
            ),
            inputs=[
                io.String.Input("text", force_input=True, lazy=True, optional=True),
                io.Boolean.Input("frozen", default=False, label_on="frozen", label_off="pass-through"),
                io.Boolean.Input(
                    "update_once",
                    display_name="update on next run",
                    default=False,
                    label_on="armed",
                    label_off="off",
                    tooltip="Arm to refresh the cache on the next run. Afterwards this switches itself off and 'frozen' on.",
                ),
                io.String.Input(
                    "cached",
                    multiline=True,
                    default="",
                    tooltip="Stored text as a JSON list of strings. Edit it while frozen.",
                ),
            ],
            outputs=[io.String.Output(display_name="text", is_output_list=True)],
            is_input_list=True,
            # Adds the node id to the cache key, so two cache nodes never share a result.
            not_idempotent=True,
        )

    @classmethod
    def check_lazy_status(cls, frozen, update_once, cached, text=MISSING):
        if text is MISSING:
            return []
        if not _first(update_once) and _first(frozen) and decode_cache(_first(cached)):
            return []
        return ["text"]

    @classmethod
    def execute(cls, frozen, update_once, cached, text=MISSING) -> io.NodeOutput:
        armed = bool(_first(update_once))
        is_frozen = bool(_first(frozen)) and not armed
        # No input (unconnected, or the node feeding it is bypassed or muted):
        # fall back to the stored text in every mode. An armed node stays armed,
        # because no UI payload is sent, and updates once the input is back.
        if is_frozen or text is MISSING:
            items = decode_cache(_first(cached))
            if items:
                return io.NodeOutput(items)

        fresh = [] if text is MISSING else flatten(text)
        if not fresh:
            if text is MISSING:
                raise ValueError("String Cache has no input and nothing stored. Connect 'text' and run once to fill it.")
            raise ValueError("String Cache received no text from its input.")

        # The UI payload is picked up by web/string_cache.js and written to the widget.
        # After an armed run the script also switches `update_once` off and `frozen` on.
        return io.NodeOutput(fresh, ui={UI_KEY: [encode_cache(fresh)], FREEZE_KEY: [armed]})


def register_prompt_handler():
    if PromptServer.instance is not None:
        PromptServer.instance.add_on_prompt_handler(rewrite_prompt)
    else:
        logging.warning("[StringCache] No server instance; prompt rewriting is disabled.")
