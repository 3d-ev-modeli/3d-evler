"""Make a Pages artifact without exposing tests, tools, backups or git internals."""
from pathlib import Path
import shutil

root = Path.cwd()

# Never package a portfolio with a missing or truncated configured model.
import json
import struct

config_path = root / "program" / "config" / "portfolios.json"
portfolio_config = json.loads(config_path.read_text(encoding="utf-8"))
for ref, portfolio in portfolio_config.get("villas", {}).items():
    floors = portfolio.get("floors", {})
    if not isinstance(floors, dict):
        raise RuntimeError(f"{ref}: kat modeli ayarı okunamadı.")
    configured_floors = portfolio.get("activeFloors") or list(floors)
    for filename in configured_floors:
        if filename not in floors:
            raise RuntimeError(f"{ref}: etkin kat yapılandırmada bulunamadı: {filename}")
        model_path = root / "program" / ref / filename
        if not model_path.is_file():
            raise RuntimeError(f"{ref}: yayın durduruldu; model dosyası eksik: {model_path}")
        with model_path.open("rb") as model_file:
            header = model_file.read(20)
            if len(header) < 20:
                raise RuntimeError(f"{ref}: GLB dosyası eksik veya bozuk: {filename}")
            magic, version, declared_size = struct.unpack_from("<4sII", header)
            json_size, json_type = struct.unpack_from("<II", header, 12)
            if (
                magic != b"glTF"
                or version != 2
                or declared_size != model_path.stat().st_size
                or json_type != 0x4E4F534A
                or json_size < 2
                or 20 + json_size > declared_size
            ):
                raise RuntimeError(f"{ref}: GLB doğrulaması başarısız; yayın durduruldu: {filename}")
            json_chunk = model_file.read(json_size)
            try:
                json.loads(json_chunk)
            except (UnicodeDecodeError, json.JSONDecodeError) as error:
                raise RuntimeError(f"{ref}: GLB model bilgisi bozuk; yayın durduruldu: {filename}") from error
    print(f"{ref}: {len(configured_floors)} kat modeli yayından önce doğrulandı.")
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
