"""Build the website's photo gallery from a folder of photos (`make gallery`).

Each photo becomes two WebP copies in frontend/images/gallery/: a thumbnail for the
grid and a larger copy for the full-screen view. cwebp leaves out all metadata, so no
camera details or GPS location reach the website. The grid in frontend/gallery.html is
rewritten to list the photos in filename order (photo-2 before photo-10), and the
first three fill the preview on the home page (frontend/index.html).

Run on a Mac: it uses macOS's sips to read image sizes and cwebp (brew install webp)
to convert. Only new or changed photos are converted again; copies of photos that are
no longer in the folder are deleted.

    python3 scripts/build_gallery.py "/path/to/Gallery"
"""

import html
import re
import shutil
import subprocess
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
OUTPUT = REPO / "frontend" / "images" / "gallery"
PAGE = REPO / "frontend" / "gallery.html"
HOME = REPO / "frontend" / "index.html"
TEASER = 3

PHOTO_TYPES = {".jpg", ".jpeg", ".png"}
THUMB_WIDTH = 900  # About two pixels per CSS pixel in the widest grid column.
FULL_LONG_EDGE = 2400
QUALITY = "80"


def natural_key(path):
    """Sort photo-2 before photo-10."""
    return [int(part) if part.isdigit() else part.lower() for part in re.split(r"(\d+)", path.name)]


def slug(path):
    return re.sub(r"[^a-z0-9]+", "-", path.stem.lower()).strip("-")


def size(path):
    """The image's (width, height) in pixels, from sips."""
    output = subprocess.run(
        ["sips", "-g", "pixelWidth", "-g", "pixelHeight", str(path)],
        capture_output=True, text=True, check=True,
    ).stdout
    width = int(re.search(r"pixelWidth: (\d+)", output).group(1))
    height = int(re.search(r"pixelHeight: (\d+)", output).group(1))
    return width, height


def convert(source, target, width, height):
    """Write source as a WebP no wider than width and no taller than height (0: any)."""
    subprocess.run(
        ["cwebp", "-quiet", "-q", QUALITY, "-resize", str(width), str(height), str(source), "-o", str(target)],
        check=True,
    )


def is_current(source, target):
    return target.exists() and target.stat().st_mtime >= source.stat().st_mtime


def replace_between(page, marker, content, indent):
    """Put content between <!-- marker:start --> and <!-- marker:end --> in the page."""
    start, end = f"<!-- {marker}:start -->", f"<!-- {marker}:end -->"
    text = page.read_text()
    before, rest = text.split(start, 1)
    _, after = rest.split(end, 1)
    page.write_text(f"{before}{start}\n{content}\n{indent}{end}{after}")


def build(folder):
    photos = sorted((p for p in folder.iterdir() if p.suffix.lower() in PHOTO_TYPES), key=natural_key)
    skipped = sorted(p.name for p in folder.iterdir() if p.is_file() and p.suffix.lower() not in PHOTO_TYPES and not p.name.startswith("."))
    OUTPUT.mkdir(parents=True, exist_ok=True)

    items, kept = [], set()
    for photo in photos:
        name = slug(photo)
        thumb, full = OUTPUT / f"{name}-thumb.webp", OUTPUT / f"{name}.webp"
        kept |= {thumb.name, full.name}
        width, height = size(photo)
        if not (is_current(photo, thumb) and is_current(photo, full)):
            print(f"  converting {photo.name}")
            convert(photo, thumb, min(width, THUMB_WIDTH), 0)
            if width >= height:
                convert(photo, full, min(width, FULL_LONG_EDGE), 0)
            else:
                convert(photo, full, 0, min(height, FULL_LONG_EDGE))
        thumb_height = round(height * min(width, THUMB_WIDTH) / width)
        items.append((name, min(width, THUMB_WIDTH), thumb_height))

    for old in OUTPUT.iterdir():
        if old.name not in kept:
            print(f"  removing {old.name}")
            old.unlink()

    grid = "\n".join(
        f'      <a href="images/gallery/{name}.webp"><img src="images/gallery/{name}-thumb.webp" '
        f'width="{width}" height="{height}" loading="lazy" alt="{html.escape(f"Tess and Colton, photo {n}")}"></a>'
        for n, (name, width, height) in enumerate(items, 1)
    )
    replace_between(PAGE, "gallery", grid or '      <p class="lead">Photos coming soon.</p>', "      ")
    teaser = "\n".join(
        f'        <img src="images/gallery/{name}-thumb.webp" width="{width}" height="{height}" loading="lazy" alt="">'
        for name, width, height in items[:TEASER]
    )
    replace_between(HOME, "teaser", teaser, "        ")

    print(f"{len(items)} photos in the gallery.")
    if skipped:
        print("Skipped (only .jpg, .jpeg and .png are used): " + ", ".join(skipped))


def main():
    if len(sys.argv) != 2 or not Path(sys.argv[1]).is_dir():
        sys.exit(__doc__)
    if not shutil.which("cwebp"):
        sys.exit("cwebp isn't installed: brew install webp")
    build(Path(sys.argv[1]))


if __name__ == "__main__":
    main()
