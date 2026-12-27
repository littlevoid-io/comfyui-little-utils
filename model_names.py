"""Model name selectors: pick a model file with the native dropdown and get its
name back as strings, plus a combo output to drive a loader's own dropdown."""

import os

import folder_paths
from comfy_api.latest import io


class _ComboType(str):
    """"COMBO" for the frontend, and never unequal to another type.

    Loaders written in the old style declare their dropdown as a list of
    options, and ComfyUI rejects a plain "COMBO" output linked to one of those.
    """

    def __ne__(self, other):
        return False


ComboOut = io.Custom(_ComboType("COMBO"))


def describe(folder: str, filename: str) -> tuple[str, str, str]:
    """(name, filename, path) for an entry of a model dropdown.

    `path` is empty for entries that are not a single file on disk.
    """
    name = os.path.splitext(os.path.basename(filename.replace("\\", "/")))[0]
    path = folder_paths.get_full_path(folder, filename) or ""
    return name, filename, path


def _vae_options() -> list[str]:
    # The native VAE loader adds entries that are not files in models/vae.
    try:
        import nodes

        return nodes.VAELoader.vae_list(nodes.VAELoader)
    except Exception:
        return folder_paths.get_filename_list("vae")


def _selector(node_id: str, label: str, folder: str, widget: str, aliases: list[str], options=None):
    get_options = options or (lambda: folder_paths.get_filename_list(folder))

    class ModelName(io.ComfyNode):
        @classmethod
        def define_schema(cls):
            return io.Schema(
                node_id=node_id,
                display_name=f"{label} Name",
                category="utilities/little-utils",
                search_aliases=aliases,
                description=f"Selects a {label} file without loading it. Outputs its name as strings, "
                "and as a combo to connect to a loader's dropdown.",
                inputs=[io.Combo.Input(widget, options=get_options(), tooltip=f"The {label} file.")],
                outputs=[
                    ComboOut.Output(display_name=widget, tooltip="Connect to the dropdown of a loader node."),
                    io.String.Output(display_name="name", tooltip="File name without folder or extension."),
                    io.String.Output(display_name="filename", tooltip="File name as shown in the dropdown."),
                    io.String.Output(display_name="path", tooltip="Full path of the file on disk."),
                ],
            )

        @classmethod
        def execute(cls, **kwargs) -> io.NodeOutput:
            filename = kwargs[widget]
            return io.NodeOutput(filename, *describe(folder, filename))

    ModelName.__name__ = ModelName.__qualname__ = node_id
    return ModelName


DiffusionModelName = _selector(
    "DiffusionModelName", "Diffusion Model", "diffusion_models", "unet_name", ["unet name", "model name", "model label"]
)
CheckpointName = _selector(
    "CheckpointName", "Checkpoint", "checkpoints", "ckpt_name", ["checkpoint name", "model name", "model label"]
)
CLIPName = _selector(
    "CLIPName", "CLIP", "text_encoders", "clip_name", ["clip name", "text encoder name", "clip label"]
)
VAEName = _selector("VAEName", "VAE", "vae", "vae_name", ["vae name", "vae label"], options=_vae_options)
LoraName = _selector("LoraName", "LoRA", "loras", "lora_name", ["lora name", "lora label"])

NODES = [DiffusionModelName, CheckpointName, CLIPName, VAEName, LoraName]
