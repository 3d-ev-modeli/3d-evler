"""Make a Pages artifact without exposing tests, tools, backups or git internals."""
from pathlib import Path
import shutil

root = Path.cwd()
site = root / "_site"
if site.exists() and any(site.iterdir()):
    raise RuntimeError("Yayin klasoru bos olmali.")
site.mkdir(exist_ok=True)
shutil.copy2(root / "index.html", site / "index.html")
import json
import re

links = json.loads(
    (root / "program/config/video-links.json").read_text(encoding="utf-8")
)

def canonical(ref):
    m = re.fullmatch(r"0*(\d+)([vd])", str(ref).lower())
    return str(int(m[1])) + m[2] if m else ""

inactive = {
    canonical(ref)
    for ref, status in links.get("statuses", {}).items()
    if str(status or "").strip() and canonical(ref)
}

active_videos = set()
inactive_videos = set()

for ref, value in links.get("webVideos", {}).items():
    if not isinstance(value, str):
        continue

    m = re.fullmatch(r"(?:\./)?media/([^/]+)", value)
    if not m:
        continue

    if canonical(ref) in inactive:
        inactive_videos.add(m[1])
    else:
        active_videos.add(m[1])

excluded_videos = inactive_videos - active_videos

def ignore_files(directory, names):
    ignored = set(shutil.ignore_patterns(
        "tools", "tests", "__pycache__",
        "index-orijinal-yedek-referans.html", "*.pyc"
    )(directory, names))

    relative = Path(directory).relative_to(root / "program")

    for name in names:
        ref = ""

        if relative == Path("."):
            if name.startswith("ref-"):
                ref = canonical(name[4:])

        elif relative == Path("360"):
            ref = canonical(name)

        elif relative == Path("audio"):
            ref = canonical(name.split("-")[0])

        if relative == Path("media"):
            if name in excluded_videos:
                ignored.add(name)
                print("PASIF VIDEO - YAYIN DISI:", name)

        if ref and ref in inactive:
            ignored.add(name)
            print("PASIF - YAYIN DISI:", name)

    return ignored

shutil.copytree(root / "program", site / "program", dirs_exist_ok=True,
                ignore=ignore_files)
(site / ".nojekyll").touch()

# Generate a fresh isolated share URL with its own cover image.
share = site / "program" / "share"
template = share / "test-064v-tl.html"
cover = share / "test-064v-3kat.jpg"
if template.is_file() and cover.is_file():
    name = "test-064v-kapak-4"
    shutil.copy2(cover, share / (name + ".jpg"))
    html = template.read_text(encoding="utf-8")
    html = html.replace("test-064v-tl.html", name + ".html")
    html = html.replace("test-064v-3kat.jpg", name + ".jpg")
    html = html.replace("player=3", "player=4")
    (share / (name + ".html")).write_text(html, encoding="utf-8")
