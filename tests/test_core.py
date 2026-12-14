from PIL import Image
import pytest

from patchlens import (
    Patch,
    calculate_patch_grid,
    extract_patch_records,
    extract_patches,
    get_patch_grid,
    reconstruct_image,
)


def test_calculate_patch_grid_224():
    assert calculate_patch_grid((224, 224), 16) == (14, 14)


def test_extract_patches_count_size_and_row_major_order():
    image = Image.new("RGB", (32, 16))
    image.putpixel((0, 0), (255, 0, 0))
    image.putpixel((16, 0), (0, 255, 0))
    patches = extract_patches(image, 16)
    assert len(patches) == 2
    assert all(patch.size == (16, 16) for patch in patches)
    assert patches[0].getpixel((0, 0)) == (255, 0, 0)
    assert patches[1].getpixel((0, 0)) == (0, 255, 0)


def test_rectangular_patch_and_stride():
    grid = get_patch_grid((64, 48), (32, 24), stride=(16, 12))
    assert (grid.columns, grid.rows, grid.count) == (3, 3, 9)
    patches = extract_patches(Image.new("RGB", (64, 48)), (32, 24), stride=(16, 12))
    assert len(patches) == 9
    assert all(p.size == (32, 24) for p in patches)


def test_padding_covers_right_and_bottom_edges():
    image = Image.new("RGB", (30, 25), color=(10, 20, 30))
    records = extract_patch_records(image, 16, padding="pad", fill=(0, 0, 0))
    assert len(records) == 4
    assert records[-1].box == (16, 16, 32, 32)
    assert records[-1].image.getpixel((15, 15)) == (0, 0, 0)
    assert records[-1].image.getpixel((0, 0)) == (10, 20, 30)


def test_patch_records_have_stable_row_major_metadata():
    records = extract_patch_records(Image.new("L", (32, 32)), 16)
    assert [r.index for r in records] == [0, 1, 2, 3]
    assert [(r.row, r.column) for r in records] == [(0, 0), (0, 1), (1, 0), (1, 1)]
    assert records[2].box == (0, 16, 16, 32)
    assert isinstance(records[0], Patch)


def test_reconstruct_round_trip():
    image = Image.new("RGB", (32, 32))
    for x in range(32):
        for y in range(32):
            image.putpixel((x, y), (x, y, (x + y) % 256))
    restored = reconstruct_image(extract_patches(image, 16), image.size, 16)
    assert restored.tobytes() == image.tobytes()


def test_reconstruct_rejects_wrong_count():
    with pytest.raises(ValueError, match="expected 4 patches"):
        reconstruct_image([Image.new("RGB", (16, 16))], (32, 32), 16)


def test_reconstruct_rejects_wrong_patch_size():
    patches = [Image.new("RGB", (8, 8)) for _ in range(4)]
    with pytest.raises(ValueError, match=r"expected \(16, 16\)"):
        reconstruct_image(patches, (32, 32), 16)


@pytest.mark.parametrize("size", [0, -1, True, 1.5])
def test_invalid_patch_size(size):
    with pytest.raises((TypeError, ValueError)):
        calculate_patch_grid((32, 32), size)


def test_non_divisible_dimensions_rejected_for_strict_grid():
    with pytest.raises(ValueError, match="divisible"):
        calculate_patch_grid((30, 32), 16)


def test_patch_larger_than_image_requires_padding():
    with pytest.raises(ValueError, match="cannot exceed"):
        extract_patches(Image.new("RGB", (8, 8)), 16)
    assert len(extract_patches(Image.new("RGB", (8, 8)), 16, padding="pad")) == 1


def test_input_image_is_not_modified():
    image = Image.new("RGB", (17, 17), (1, 2, 3))
    before = image.copy()
    extract_patches(image, 16, padding="pad")
    assert image.tobytes() == before.tobytes()


def test_invalid_image_type():
    with pytest.raises(TypeError, match="PIL.Image.Image"):
        extract_patches("not an image", 16)  # type: ignore[arg-type]


def test_padding_rejects_stride_gaps():
    with pytest.raises(ValueError, match="uncovered gaps"):
        get_patch_grid((64, 64), 16, stride=32, padding="pad")


def test_grid_rejects_invalid_image_size_shape_and_values():
    with pytest.raises(TypeError, match="tuple"):
        get_patch_grid([32, 32], 16)  # type: ignore[arg-type]
    with pytest.raises(TypeError, match="integers"):
        get_patch_grid((32, 32.5), 16)  # type: ignore[arg-type]
    with pytest.raises(ValueError, match="greater than zero"):
        get_patch_grid((0, 32), 16)


def test_grid_rejects_invalid_patch_and_stride_values():
    with pytest.raises(TypeError, match="pair of integers"):
        get_patch_grid((32, 32), [16, 16])  # type: ignore[arg-type]
    with pytest.raises(TypeError, match="values must be integers"):
        get_patch_grid((32, 32), (16, 16.5))  # type: ignore[arg-type]
    with pytest.raises(ValueError, match="greater than zero"):
        get_patch_grid((32, 32), 16, stride=0)
    with pytest.raises(ValueError, match="padding must"):
        get_patch_grid((32, 32), 16, padding="reflect")  # type: ignore[arg-type]


def test_reconstruct_rejects_mismatched_image_modes():
    patches = [Image.new("RGB", (16, 16)), Image.new("L", (16, 16))]
    patches.extend([Image.new("RGB", (16, 16)), Image.new("RGB", (16, 16))])
    with pytest.raises(ValueError, match="expected RGB"):
        reconstruct_image(patches, (32, 32), 16)
