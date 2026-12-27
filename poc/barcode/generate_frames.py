"""Draw synthetic camera frames with EAN-13 barcodes. Same seed, same frames."""
import json
import random
from pathlib import Path

import numpy as np
from barcode.ean import EAN13
from PIL import Image, ImageDraw, ImageFilter

SEED = 2026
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


def frame(image, rotation=0):
    """Place the label on a grey background."""
    background = Image.new("L", SIZE, 150)
    mask = Image.new("L", image.size, 255)
    if rotation:
        image = image.rotate(rotation, expand=True, resample=Image.BICUBIC, fillcolor=255)
        mask = mask.rotate(rotation, expand=True)
    position = ((SIZE[0] - image.width) // 2, (SIZE[1] - image.height) // 2)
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


def covered(code):
    """Hide a vertical part of the code with a sticker, so it must not be read."""
    image = label(code)
    w, h = image.size
    ImageDraw.Draw(image).rectangle([w * 0.35, 0, w * 0.6, h], fill=200)
    return frame(image)


def make_code(random_numbers):
    digits = str(random_numbers.randint(20, 29)) + "".join(
        str(random_numbers.randint(0, 9)) for _ in range(10)
    )
    return EAN13(digits).get_fullcode()


def main():
    OUT.mkdir(exist_ok=True)
    random_numbers = random.Random(SEED)
    rng = np.random.default_rng(SEED)
    codes = [make_code(random_numbers) for _ in range(20)]
    index = []
    for number, code in enumerate(codes):
        frames = {
            "normal": frame(label(code)),
            "small": frame(label(code, module=2, height=90)),
            "blur": frame(label(code)).filter(ImageFilter.GaussianBlur(2.5)),
            "dark": darken(frame(label(code)), rng),
            "rotated": frame(label(code), rotation=20),
            "perspective": perspective(frame(label(code))),
            "glare": glare(frame(label(code))),
            "combined": darken(
                frame(label(code), rotation=15).filter(ImageFilter.GaussianBlur(2)), rng
            ),
            "covered": covered(code),
        }
        for condition, image in frames.items():
            name = f"{number:02d}_{condition}.png"
            image.save(OUT / name)
            index.append({"file": name, "condition": condition, "code": code})
    (OUT / "index.json").write_text(json.dumps(index, indent=1))
    print(f"{len(index)} frames written to {OUT}")


if __name__ == "__main__":
    main()
