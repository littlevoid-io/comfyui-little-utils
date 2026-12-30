from typing_extensions import override

from comfy_api.latest import ComfyExtension, io

from .model_names import NODES as MODEL_NAME_NODES
from .random_select import RandomSelect
from .seed_list import SeedList
from .string_cache import StringCache, register_prompt_handler
from .xy_plot import XYPlotLists

WEB_DIRECTORY = "./web"


class LittleUtilsExtension(ComfyExtension):
    @override
    async def get_node_list(self) -> list[type[io.ComfyNode]]:
        return [StringCache, SeedList, XYPlotLists, RandomSelect, *MODEL_NAME_NODES]


async def comfy_entrypoint() -> LittleUtilsExtension:
    register_prompt_handler()
    return LittleUtilsExtension()


__all__ = ["comfy_entrypoint", "WEB_DIRECTORY"]
