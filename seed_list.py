"""Seeds List: builds a list of seeds from one starting seed."""

import random

from comfy_api.latest import io

# 2**53 - 1: the largest int that survives the widget's JSON/Number round-trip
# exactly. 2**64 - 1 rounds to 18446744073709552000 in JS and then fails widget
# validation against itself.
MAX_SEED = 9007199254740991

SEQUENCES = ["fixed", "random", "increment", "decrement"]


def make_seeds(seed: int, count: int, sequence: str, step: int = 1, max_seed: int = MAX_SEED) -> list[int]:
    """Every seed is in 0..max_seed. The same arguments always give the same list."""
    span = max_seed + 1
    seed %= span
    if sequence == "fixed":
        return [seed] * count
    if sequence == "increment":
        return [(seed + i * step) % span for i in range(count)]
    if sequence == "decrement":
        return [(seed - i * step) % span for i in range(count)]
    if sequence == "random":
        rng = random.Random(seed)
        if count <= span:
            # No repeats, which matters when `max` is small.
            return rng.sample(range(span), count)
        return [rng.randrange(span) for _ in range(count)]
    raise ValueError(f"Unknown sequence: {sequence!r}")


class SeedList(io.ComfyNode):
    @classmethod
    def define_schema(cls):
        return io.Schema(
            node_id="SeedList",
            display_name="Seeds List",
            category="utilities/little-utils",
            search_aliases=["seed list", "seeds", "generate seeds", "batch seeds"],
            description="Generates a list of seeds from a starting seed using a fixed, random, increment, or decrement sequence.",
            inputs=[
                io.Int.Input(
                    "seed",
                    default=0,
                    min=0,
                    max=MAX_SEED,
                    control_after_generate=True,
                    tooltip="Starting seed. Used directly for fixed, increment, and decrement; used to seed the RNG for random.",
                ),
                io.Int.Input("count", default=8, min=1, max=4096, tooltip="Number of seeds to generate."),
                io.Combo.Input(
                    "sequence",
                    options=SEQUENCES,
                    default="increment",
                    tooltip="fixed: the same seed repeated. random: different seeds derived from the starting seed.",
                ),
                io.Int.Input(
                    "step",
                    default=1,
                    min=1,
                    max=MAX_SEED,
                    advanced=True,
                    tooltip="Amount added (increment) or subtracted (decrement) per seed.",
                ),
                io.Int.Input(
                    "max",
                    default=MAX_SEED,
                    min=0,
                    max=MAX_SEED,
                    advanced=True,
                    tooltip="Largest seed allowed. Seeds wrap around past it. Lower it for nodes that only accept 32-bit seeds.",
                ),
            ],
            outputs=[
                io.Int.Output(display_name="seed", tooltip="The first seed in the list."),
                io.Int.Output(display_name="seeds", is_output_list=True, tooltip="The generated seeds, one per item."),
                io.Int.Output(display_name="count", tooltip="Number of seeds generated."),
            ],
        )

    @classmethod
    def execute(cls, seed, count, sequence, step=1, **kwargs) -> io.NodeOutput:
        # The input is called "max", which would shadow the builtin as a parameter name.
        seeds = make_seeds(seed, count, sequence, step, kwargs.get("max", MAX_SEED))
        return io.NodeOutput(seeds[0], seeds, count)
