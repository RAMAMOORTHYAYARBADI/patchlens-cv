"""PatchLens: practical image patch utilities for computer-vision workflows."""

from .core import (
    Patch,
    PatchGrid,
    calculate_patch_grid,
    extract_patch_records,
    extract_patches,
    get_patch_grid,
    reconstruct_image,
)

__version__ = "1.0.0"

__all__ = [
    "Patch",
    "PatchGrid",
    "__version__",
    "calculate_patch_grid",
    "extract_patch_records",
    "extract_patches",
    "get_patch_grid",
    "reconstruct_image",
]
