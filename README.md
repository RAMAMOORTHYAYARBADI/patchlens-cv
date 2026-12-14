<<<<<<< HEAD
# PatchLens

**PatchLens** is a lightweight, typed Python library for extracting, inspecting, and reconstructing image patches used in computer-vision workflows, including Vision Transformer (ViT) preprocessing experiments.

- Deterministic row-major patch ordering.
- Square or rectangular patch dimensions.
- Non-overlapping and overlapping extraction.
- Optional right/bottom edge padding.
- Patch metadata with grid coordinates and source-space bounding boxes.
- Exact reconstruction for non-overlapping grids.
- Pillow-based core; no PyTorch, TensorFlow, or model download required.

> PatchLens handles image geometry and patch extraction. It does not generate model embeddings, run a vision encoder, or implement a Vision Transformer.

## Install

```bash
python -m pip install patchlens-cv
```

Requires Python 3.9+ and Pillow 9.0+.

## Quick start

```python
from PIL import Image
from patchlens import extract_patches, get_patch_grid

image = Image.open("sample.jpg").convert("RGB")
grid = get_patch_grid(image.size, patch_size=16)
patches = extract_patches(image, patch_size=16)

print(f"Grid: {grid.columns} x {grid.rows}")
print(f"Patches: {len(patches)}")
for index, patch in enumerate(patches):
    patch.save(f"patch_{index:04d}.png")
```

## API

### 1. Calculate the grid

```python
from patchlens import calculate_patch_grid, get_patch_grid

columns, rows = calculate_patch_grid((224, 224), 16)
# (14, 14)

layout = get_patch_grid((640, 480), patch_size=(32, 24), stride=(16, 12))
print(layout.count, layout.padded_size)
```

Image dimensions use Pillow's `(width, height)` convention. The compact `calculate_patch_grid` API enforces exact divisibility for non-overlapping patches.

### 2. Extract patches with metadata

```python
from PIL import Image
from patchlens import extract_patch_records

image = Image.open("sample.jpg").convert("RGB")
records = extract_patch_records(image, patch_size=16)

for patch in records:
    print(patch.index, patch.row, patch.column, patch.box)
    patch.image.save(f"patch_{patch.index:04d}.png")
```

Each `Patch` contains its PIL image, row-major index, row, column, and `(left, top, right, bottom)` box in the padded source coordinate space.

### 3. Overlapping patches

```python
patches = extract_patches(image, patch_size=32, stride=16)
```

Stride may be smaller than patch size (overlap) or larger (gaps). `padding="none"` extracts only complete patches and may leave an uncovered edge region for strided layouts.

### 4. Include the right and bottom edges

```python
patches = extract_patches(
    image,
    patch_size=32,
    stride=24,
    padding="pad",
    fill=(0, 0, 0),
)
```

Padding extends the right and bottom edges to the minimum canvas needed to cover the source image. The original image is not modified.

### 5. Reconstruct a non-overlapping image

```python
from patchlens import extract_patches, reconstruct_image

patches = extract_patches(image, patch_size=16)
restored = reconstruct_image(patches, image.size, patch_size=16)
restored.save("reconstructed.png")
```

Reconstruction currently supports strict, non-overlapping row-major grids. Overlapping patches require a blending policy and are therefore rejected by this API.

## API reference

| Function / type | Purpose |
|---|---|
| `calculate_patch_grid(image_size, patch_size)` | Return `(columns, rows)` for a strict grid |
| `get_patch_grid(...)` | Return detailed immutable grid geometry |
| `extract_patches(...)` | Return a list of PIL patch images |
| `extract_patch_records(...)` | Return patches with coordinates and indices |
| `reconstruct_image(...)` | Rebuild a strict non-overlapping grid |
| `Patch` | Patch image and coordinate metadata |
| `PatchGrid` | Grid dimensions, stride, and padded size |

## Error handling

Invalid types, non-positive dimensions, patch sizes larger than the source image without padding, incompatible patch counts, patch-size mismatches, and image-mode mismatches raise `TypeError` or `ValueError` with actionable messages.

## Development

```bash
python -m venv .venv
# Windows PowerShell: .venv\\Scripts\\Activate.ps1
# macOS/Linux: source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -e ".[dev]"
pytest
coverage run -m pytest
coverage report
ruff check .
mypy
python -m build
python -m twine check dist/*
```

## Compatibility and support

- Python: 3.9–3.13
- Core image backend: Pillow
- Type annotations: included (`py.typed`)
- Platform: OS independent

## Publishing

See [PUBLISHING.md](PUBLISHING.md) for the TestPyPI-first release procedure and the optional GitHub Actions Trusted Publishing setup.

## License

MIT. See [LICENSE](LICENSE).
=======
# patchlens-cv
A lightweight Python computer vision library for image patch extraction, overlapping patches, edge padding, patch metadata, and image reconstruction. Designed for machine learning, deep learning, and Vision Transformer preprocessing workflows.
>>>>>>> 145d6c89f5efbe5f7a6467612065e230376a29a8
