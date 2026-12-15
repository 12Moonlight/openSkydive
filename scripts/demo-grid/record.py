# /// script
# requires-python = ">=3.12"
# dependencies = ["playwright", "pydantic"]
# ///
"""Films each scene in scenes.html for one loop and writes the README GIFs to assets/demo/."""

import subprocess
import sys
import tempfile
import time
from pathlib import Path

from playwright.sync_api import Browser, sync_playwright
from pydantic import BaseModel

ROOT = Path(__file__).resolve().parents[2]
SCENES = Path(__file__).resolve().parent / "scenes.html"
OUT = ROOT / "assets" / "demo"
SCENE_SIZE = {"width": 1280, "height": 800}
GIF_WIDTH = 720
GIF_FPS = 10


class Tile(BaseModel):
    scene: str
    gif: str


TILES = (
    Tile(scene="t1", gif="expense-claim.gif"),
    Tile(scene="t2", gif="purchase-sheet.gif"),
    Tile(scene="t3", gif="cad-bracket.gif"),
    Tile(scene="t4", gif="ask-first.gif"),
)


class Take(BaseModel):
    video: Path
    start_s: float
    length_s: float


def film(browser: Browser, tile: Tile, work: Path) -> Take:
    context = browser.new_context(viewport=SCENE_SIZE, record_video_dir=str(work), record_video_size=SCENE_SIZE)
    page = context.new_page()
    opened = time.monotonic()
    page.goto(f"{SCENES.as_uri()}?solo={tile.scene}&record")
    page.wait_for_function("typeof window.startLoop === 'function'")
    loop_ms = int(page.evaluate("window.loopMs"))
    page.evaluate("window.startLoop()")
    started = time.monotonic()
    # The scene repeats every loop_ms, so one loop cut from the second run has no seam even if start_s is off a little.
    page.wait_for_timeout(2 * loop_ms + 1500)
    video = page.video
    if video is None:
        raise RuntimeError("Playwright did not record a video")
    context.close()
    return Take(video=Path(video.path()), start_s=started - opened + loop_ms / 1000, length_s=loop_ms / 1000)


def to_gif(take: Take, gif: Path) -> None:
    palette = (
        f"fps={GIF_FPS},scale={GIF_WIDTH}:-1:flags=lanczos,split[a][b];"
        "[a]palettegen=stats_mode=diff:max_colors=128[p];[b][p]paletteuse=dither=none:diff_mode=rectangle"
    )
    subprocess.run(
        ["ffmpeg", "-v", "error", "-y", "-ss", f"{take.start_s:.2f}", "-t", f"{take.length_s:.2f}",
         "-i", str(take.video), "-vf", palette, "-loop", "0", str(gif)],
        check=True,
    )


def main(only: set[str]) -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    unknown = only - {tile.scene for tile in TILES}
    if unknown:
        raise SystemExit(f"Unknown scene {sorted(unknown)}; choose from {[tile.scene for tile in TILES]}")
    tiles = [tile for tile in TILES if not only or tile.scene in only]
    with sync_playwright() as playwright, tempfile.TemporaryDirectory() as work:
        browser = playwright.chromium.launch(channel="chrome")
        for tile in tiles:
            gif = OUT / tile.gif
            to_gif(film(browser, tile, Path(work)), gif)
            print(f"{gif.relative_to(ROOT)}  {gif.stat().st_size / 1e6:.1f} MB")
        browser.close()


if __name__ == "__main__":
    main(set(sys.argv[1:]))
