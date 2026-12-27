"""XY Plot Lists: every combination of a set of X and Y values, as two lists."""

from comfy_api.latest import io

# Highest cols/rows count. Every field up to this is declared here; the web
# extension (web/xy_plot.js) hides the ones above the current count.
MAX_AXIS = 16

LIMIT = 1e12


def make_grid(xs: list[float], ys: list[float]) -> tuple[list[float], list[float]]:
    """Pairs every X with every Y, row by row: all X values for the first Y, then the next Y."""
    return [x for _ in ys for x in xs], [y for y in ys for _ in xs]


def to_string(value: float) -> str:
    """Always two decimals, so labels line up: 2 -> "2.00", 0.125 -> "0.13"."""
    text = f"{value:.2f}"
    # Tiny negatives would round to "-0.00".
    return "0.00" if text == "-0.00" else text


def axis_inputs(axis: str, label: str) -> list[io.Float.Input]:
    return [
        io.Float.Input(
            f"{axis}_{i}",
            default=0.0,
            min=-LIMIT,
            max=LIMIT,
            step=0.01,
            optional=True,
            tooltip=f"{axis.upper()} value of {label} {i}.",
        )
        for i in range(1, MAX_AXIS + 1)
    ]


def list_outputs(type_, kind: str) -> list:
    return [
        type_.Output(
            display_name=f"{axis}_{kind}",
            is_output_list=True,
            tooltip=f"The {axis.upper()} value of each combination, as {kind}.",
        )
        for axis in ("x", "y")
    ]


class XYPlotLists(io.ComfyNode):
    @classmethod
    def define_schema(cls):
        return io.Schema(
            node_id="XYPlotLists",
            display_name="XY Plot Lists",
            category="utilities/little-utils",
            search_aliases=["xy plot", "xy grid", "grid values", "combinations", "cartesian product"],
            description=(
                "Takes one value per column (X) and per row (Y) and outputs every combination "
                "as two lists of the same length, ordered row by row."
            ),
            inputs=[
                io.Int.Input("cols", default=2, min=1, max=MAX_AXIS, tooltip="Number of X values (columns)."),
                io.Int.Input("rows", default=2, min=1, max=MAX_AXIS, tooltip="Number of Y values (rows)."),
                *axis_inputs("x", "column"),
                *axis_inputs("y", "row"),
            ],
            outputs=[
                *list_outputs(io.Float, "float"),
                *list_outputs(io.Int, "int"),
                *list_outputs(io.String, "string"),
                *list_outputs(io.Boolean, "bool"),
            ],
        )

    @classmethod
    def execute(cls, cols, rows, **kwargs) -> io.NodeOutput:
        def axis(name: str, count: int) -> list[float]:
            return [float(kwargs.get(f"{name}_{i}") or 0.0) for i in range(1, count + 1)]

        xs, ys = make_grid(axis("x", cols), axis("y", rows))
        outputs = []
        for cast in (float, int, to_string, bool):
            outputs += [[cast(v) for v in xs], [cast(v) for v in ys]]
        return io.NodeOutput(*outputs)
