"""Random Select: picks random items from a list of strings or from delimited text."""

import random

from comfy_api.latest import io

from .seed_list import MAX_SEED

# The delimiter widget is a single line, so line breaks and tabs are typed as escapes.
ESCAPES = {"\\n": "\n", "\\r": "\r", "\\t": "\t"}


def split_items(text, delimiter: str = "\\n") -> list[str]:
    """`text` is a list of strings. More than one is taken as the items themselves;
    a single one is split on `delimiter`. Blank items are dropped."""
    texts = [t if isinstance(t, str) else str(t) for t in text if t is not None]
    for escape, char in ESCAPES.items():
        delimiter = delimiter.replace(escape, char)
    if len(texts) == 1 and delimiter:
        texts = texts[0].split(delimiter)
    return [t.strip() for t in texts if t.strip()]


def pick(items: list[str], count: int = 1, seed: int | None = None) -> list[str]:
    """The same arguments always give the same picks. No seed means a fresh pick each call."""
    rng = random.Random(seed)
    if count <= len(items):
        return rng.sample(items, count)
    # More picks than items: repeats are unavoidable.
    return rng.choices(items, k=count)


def _first(value, default=None):
    """Inputs arrive as lists because the node takes list input."""
    if isinstance(value, (list, tuple)):
        return value[0] if value else default
    return value


class RandomSelect(io.ComfyNode):
    @classmethod
    def define_schema(cls):
        return io.Schema(
            node_id="RandomSelect",
            display_name="Random Select",
            category="Little Utils",
            search_aliases=["random choice", "random line", "pick random", "random item", "wildcard"],
            description="Picks random items from a list of strings, or from text split on a delimiter.",
            inputs=[
                io.String.Input(
                    "text",
                    multiline=True,
                    default="",
                    tooltip="Items to pick from, split on the delimiter. Or connect a list of strings: each one is an item.",
                ),
                io.String.Input(
                    "delimiter",
                    default="\\n",
                    tooltip="Splits the text into items. \\n is a line break, \\t a tab. Leave empty to not split.",
                ),
                io.Int.Input(
                    "seed",
                    default=0,
                    min=0,
                    max=MAX_SEED,
                    control_after_generate=True,
                    optional=True,
                    tooltip="The same seed always gives the same pick.",
                ),
                io.Int.Input("count", default=1, min=1, max=4096, tooltip="Number of items to pick."),
            ],
            outputs=[
                io.String.Output(display_name="selected", is_output_list=True, tooltip="The picked items, one per item."),
            ],
            is_input_list=True,
        )

    @classmethod
    def execute(cls, text, delimiter, count, seed=None) -> io.NodeOutput:
        items = split_items(text, _first(delimiter, ""))
        if not items:
            raise ValueError("Random Select has nothing to pick from.")
        return io.NodeOutput(pick(items, _first(count, 1), _first(seed)))
