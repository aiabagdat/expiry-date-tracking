"""Record a short fake camera video: first an empty shelf, then a yoghurt barcode."""
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent / "poc" / "barcode"))
from generate_frames import frame, label  # noqa: E402

FOLDER = Path(__file__).parent / "tmp"
FOLDER.mkdir(exist_ok=True)
for number in range(30):
    if number < 10:
        image = label("2000000000015").point(lambda _: 150)
    else:
        image = label("2000000000015")
    frame(image, rotation=5, shift=(number % 5, 0)).save(FOLDER / f"{number:02d}.png")
subprocess.run(
    ["ffmpeg", "-loglevel", "error", "-y", "-framerate", "10", "-i", FOLDER / "%02d.png",
     "-pix_fmt", "yuvj420p", "-q:v", "3", FOLDER / "camera.mjpeg"],
    check=True,
)
