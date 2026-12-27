"""Draw synthetic camera frames with EAN-13 barcodes. Same seed, same frames.

Round 1 used one frame per code. Round 2 uses three frames that differ by a small
movement of the hand and, in the dark conditions, by the sensor noise.
"""
import argparse
import json
import random
from pathlib import Path

import numpy as np
from barcode.ean import EAN13
from PIL import Image, ImageDraw, ImageFilter

SIZE = (1280, 720)
OUT = Path(__file__).parent / "frames"


def label(code, module=4, height=200):
    """A white package label with the barcode on it."""
    bars = EAN13(code).build()[0].replace("G", "1")
    quiet = 11 * module
    image = Image.new("L", (len(bars) * module + 2 * quiet, height + 40), 255)
    draw = ImageDraw.Draw(image)
    for i, bar in enumerate(bars):
        if bar == "1":
            x = quiet + i * module
            draw.rectangle([x, 20, x + module - 1, height + 20], fill=0)
    return image


def frame(image, rotation=0, shift=(0, 0)):
    """Place the label on a grey background."""
    background = Image.new("L", SIZE, 150)
    mask = Image.new("L", image.size, 255)
    if rotation:
        image = image.rotate(rotation, expand=True, resample=Image.BICUBIC, fillcolor=255)
        mask = mask.rotate(rotation, expand=True)
    position = (
        (SIZE[0] - image.width) // 2 + shift[0],
        (SIZE[1] - image.height) // 2 + shift[1],
    )
    background.paste(image, position, mask)
    return background


def darken(image, rng, level=0.3, noise=8):
    pixels = np.asarray(image, dtype=float) * level
    pixels += rng.normal(0, noise, pixels.shape)
    return Image.fromarray(pixels.clip(0, 255).astype("uint8"))


def perspective(image):
    """Shrink the right side as if the package was seen from the left."""
    w, h = image.size
    source = np.array([(0, 0), (w, 0), (w, h), (0, h)], float)
    target = np.array([(0, 0), (w * 0.7, h * 0.15), (w * 0.7, h * 0.85), (0, h)], float)
    rows, values = [], []
    for (x, y), (u, v) in zip(target, source):
        rows += [[x, y, 1, 0, 0, 0, -u * x, -u * y], [0, 0, 0, x, y, 1, -v * x, -v * y]]
        values += [u, v]
    coefficients = np.linalg.solve(np.array(rows), np.array(values))
    return image.transform((w, h), Image.PERSPECTIVE, coefficients, Image.BICUBIC, fillcolor=150)


def glare(image):
    """A bright spot over the upper half of the bars."""
    spot = Image.new("L", image.size, 0)
    w, h = image.size
    ImageDraw.Draw(spot).ellipse([w * 0.4, h * 0.25, w * 0.65, h * 0.5], fill=255)
    spot = spot.filter(ImageFilter.GaussianBlur(20))
    return Image.composite(Image.new("L", image.size, 255), image, spot)


def covered(code, shift):
    """Hide a vertical part of the code with a sticker, so it must not be read."""
    image = label(code)
    w, h = image.size
    ImageDraw.Draw(image).rectangle([w * 0.35, 0, w * 0.6, h], fill=200)
    return frame(image, shift=shift)


def make_code(random_numbers):
    digits = str(random_numbers.randint(20, 29)) + "".join(
        str(random_numbers.randint(0, 9)) for _ in range(10)
    )
    return EAN13(digits).get_fullcode()


def conditions(code, shift, rng):
    normal = frame(label(code), shift=shift)
    tilted = frame(label(code), rotation=15, shift=shift)
    return {
        "normal": normal,
        "small": frame(label(code, module=2, height=90), shift=shift),
        "blur": normal.filter(ImageFilter.GaussianBlur(2.5)),
        "dark": darken(normal, rng),
        "rotated": frame(label(code), rotation=20, shift=shift),
        "perspective": perspective(normal),
        "glare": glare(normal),
        "combined": darken(tilted.filter(ImageFilter.GaussianBlur(2)), rng),
        "covered": covered(code, shift),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seed", type=int, default=2027)
    parser.add_argument("--frames", type=int, default=3, help="frames per code and condition")
    options = parser.parse_args()

    OUT.mkdir(exist_ok=True)
    for old in OUT.glob("*.png"):
        old.unlink()
    random_numbers = random.Random(options.seed)
    rng = np.random.default_rng(options.seed)
    codes = [make_code(random_numbers) for _ in range(20)]
    index = []
    for number, code in enumerate(codes):
        for shot in range(options.frames):
            shift = (0, 0) if shot == 0 else tuple(rng.integers(-6, 7, 2).tolist())
            for condition, image in conditions(code, shift, rng).items():
                name = f"{number:02d}_{condition}_{shot}.png"
                image.save(OUT / name)
                index.append({"file": name, "condition": condition, "code": code, "shot": shot})
    (OUT / "index.json").write_text(json.dumps(index, indent=1))
    print(f"{len(index)} frames written to {OUT}")


if __name__ == "__main__":
    main()
