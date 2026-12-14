"""Image patch extraction and reconstruction primitives."""

from __future__ import annotations

from dataclasses import dataclass
from math import ceil
from typing import Iterable, Literal, Union

from PIL import Image

Size = Union[int, tuple[int, int]]
PaddingMode = Literal["none", "pad"]


def _pair(value: Size, name: str) -> tuple[int, int]:
    if isinstance(value, bool):
        raise TypeError(f"{name} must be an integer or a pair of integers")
    if isinstance(value, int):
        pair = (value, value)
    elif isinstance(value, tuple) and len(value) == 2:
        pair = value
    else:
        raise TypeError(f"{name} must be an integer or a pair of integers")
    if any(isinstance(item, bool) or not isinstance(item, int) for item in pair):
        raise TypeError(f"{name} values must be integers")
    if any(item <= 0 for item in pair):
        raise ValueError(f"{name} values must be greater than zero")
    return pair


def _validate_image(image: Image.Image) -> None:
    if not isinstance(image, Image.Image):
        raise TypeError("image must be a PIL.Image.Image instance")
    if image.width <= 0 or image.height <= 0:
        raise ValueError("image dimensions must be greater than zero")


@dataclass(frozen=True)
class PatchGrid:
    """Geometry of a patch grid. Coordinates and sizes use Pillow's W x H order."""

    image_size: tuple[int, int]
    patch_size: tuple[int, int]
    stride: tuple[int, int]
    columns: int
    rows: int
    padded_size: tuple[int, int]

    @property
    def count(self) -> int:
        """Total number of patches in row-major order."""
        return self.columns * self.rows


@dataclass(frozen=True)
class Patch:
    """One image patch and its location in the source image coordinate space."""

    image: Image.Image
    index: int
    row: int
    column: int
    box: tuple[int, int, int, int]


def get_patch_grid(
    image_size: tuple[int, int],
    patch_size: Size,
    *,
    stride: Size | None = None,
    padding: PaddingMode = "none",
) -> PatchGrid:
    """Calculate patch-grid geometry without creating image crops.

    Args:
        image_size: Source image dimensions as ``(width, height)``.
        patch_size: Square size or ``(width, height)`` patch dimensions.
        stride: Distance between patch origins. Defaults to ``patch_size``.
        padding: ``"none"`` drops incomplete edge regions and requires at least one
            complete patch. ``"pad"`` extends the right/bottom edges conceptually so
            every source pixel is covered by at least one patch.

    Returns:
        A :class:`PatchGrid` describing patch count and padded canvas size.
    """
    if not isinstance(image_size, tuple) or len(image_size) != 2:
        raise TypeError("image_size must be a (width, height) tuple")
    width, height = image_size
    if any(isinstance(v, bool) or not isinstance(v, int) for v in image_size):
        raise TypeError("image_size values must be integers")
    if width <= 0 or height <= 0:
        raise ValueError("image dimensions must be greater than zero")
    patch_width, patch_height = _pair(patch_size, "patch_size")
    stride_width, stride_height = _pair(stride if stride is not None else (patch_width, patch_height), "stride")
    if padding not in ("none", "pad"):
        raise ValueError("padding must be either 'none' or 'pad'")
    if padding == "pad" and (stride_width > patch_width or stride_height > patch_height):
        raise ValueError("stride cannot exceed patch_size when padding='pad' because that would leave uncovered gaps")

    if padding == "pad":
        columns = max(1, ceil(max(0, width - patch_width) / stride_width) + 1)
        rows = max(1, ceil(max(0, height - patch_height) / stride_height) + 1)
    else:
        if width < patch_width or height < patch_height:
            raise ValueError("patch_size cannot exceed image dimensions when padding='none'")
        columns = (width - patch_width) // stride_width + 1
        rows = (height - patch_height) // stride_height + 1
        # Preserve the original API's strict non-overlapping grid behavior.
        if stride_width == patch_width and stride_height == patch_height:
            if width % patch_width or height % patch_height:
                raise ValueError("image dimensions must be divisible by patch_size; use padding='pad' to include edges")

    padded_width = (columns - 1) * stride_width + patch_width
    padded_height = (rows - 1) * stride_height + patch_height
    return PatchGrid(
        image_size=(width, height),
        patch_size=(patch_width, patch_height),
        stride=(stride_width, stride_height),
        columns=columns,
        rows=rows,
        padded_size=(padded_width, padded_height),
    )


def calculate_patch_grid(
    image_size: tuple[int, int],
    patch_size: Size,
) -> tuple[int, int]:
    """Return ``(columns, rows)`` for a strict non-overlapping patch grid.

    This function is retained as a compact convenience API. Image dimensions must
    be divisible by the patch dimensions.
    """
    grid = get_patch_grid(image_size, patch_size, padding="none")
    return grid.columns, grid.rows


def extract_patch_records(
    image: Image.Image,
    patch_size: Size,
    *,
    stride: Size | None = None,
    padding: PaddingMode = "none",
    fill: int | tuple[int, ...] = 0,
) -> list[Patch]:
    """Extract image patches with row/column indices and source-coordinate boxes.

    Patches are emitted in row-major order (left-to-right, top-to-bottom). When
    ``padding='pad'``, only the right and bottom edges are padded. The input image
    is never modified.
    """
    _validate_image(image)
    grid = get_patch_grid(image.size, patch_size, stride=stride, padding=padding)
    patch_width, patch_height = grid.patch_size
    stride_width, stride_height = grid.stride
    working = image
    if grid.padded_size != image.size:
        canvas = Image.new(image.mode, grid.padded_size, color=fill)
        canvas.paste(image, (0, 0))
        working = canvas

    records: list[Patch] = []
    for row in range(grid.rows):
        for column in range(grid.columns):
            left = column * stride_width
            top = row * stride_height
            box = (left, top, left + patch_width, top + patch_height)
            records.append(
                Patch(
                    image=working.crop(box),
                    index=row * grid.columns + column,
                    row=row,
                    column=column,
                    box=box,
                )
            )
    return records


def extract_patches(
    image: Image.Image,
    patch_size: Size,
    *,
    stride: Size | None = None,
    padding: PaddingMode = "none",
    fill: int | tuple[int, ...] = 0,
) -> list[Image.Image]:
    """Split an image into patches and return only the cropped PIL images.

    Use :func:`extract_patch_records` when you also need patch coordinates.
    """
    return [
        record.image
        for record in extract_patch_records(
            image, patch_size, stride=stride, padding=padding, fill=fill
        )
    ]


def reconstruct_image(
    patches: Iterable[Image.Image | Patch],
    image_size: tuple[int, int],
    patch_size: Size,
) -> Image.Image:
    """Reconstruct a non-overlapping image from row-major patches.

    ``patches`` must contain exactly the number of patches in the strict grid,
    each with the requested dimensions and the same image mode. Overlapping patch
    layouts are intentionally not accepted because they require a blending policy.
    """
    grid = get_patch_grid(image_size, patch_size, padding="none")
    patch_width, patch_height = grid.patch_size
    items = list(patches)
    if len(items) != grid.count:
        raise ValueError(f"expected {grid.count} patches, received {len(items)}")

    first = items[0].image if isinstance(items[0], Patch) else items[0]
    _validate_image(first)
    mode = first.mode
    output = Image.new(mode, image_size)
    for index, item in enumerate(items):
        patch = item.image if isinstance(item, Patch) else item
        _validate_image(patch)
        if patch.size != (patch_width, patch_height):
            raise ValueError(
                f"patch {index} has size {patch.size}; expected {(patch_width, patch_height)}"
            )
        if patch.mode != mode:
            raise ValueError(f"patch {index} has mode {patch.mode}; expected {mode}")
        row, column = divmod(index, grid.columns)
        output.paste(patch, (column * patch_width, row * patch_height))
    return output
