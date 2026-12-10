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
        "tools", "tests", "__pycache__", "*.pyc"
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

# Build the 080d WhatsApp cover from its existing photo. Keep the source photo
# untouched; add only the same Ref, 360° and 3D badges used on prior cards.
from PIL import Image, ImageDraw, ImageFont

cover_source = site / "program" / "covers" / "080d-round.jpg"
cover_output = site / "program" / "covers" / "080d-cover.jpg"
if not cover_source.is_file():
    raise RuntimeError("080d WhatsApp kapağı için kaynak fotoğraf bulunamadı.")

font_candidates = [
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    "/usr/share/fonts/truetype/liberation2/LiberationSans-Bold.ttf",
    "DejaVuSans-Bold.ttf",
]
font_path = next((candidate for candidate in font_candidates if Path(candidate).is_file()), None)

def badge_font(size):
    if font_path:
        return ImageFont.truetype(font_path, size=size)
    return ImageFont.load_default(size=size)

with Image.open(cover_source) as source_image:
    image = source_image.convert("RGB")
    width, height = image.size
    target_height = round(width * 2 / 3)
    if height > target_height:
        top = (height - target_height) // 2
        image = image.crop((0, top, width, top + target_height))
    else:
        target_width = round(height * 3 / 2)
        left = max(0, (width - target_width) // 2)
        image = image.crop((left, 0, left + target_width, height))
    image = image.resize((1200, 800), Image.Resampling.LANCZOS)

draw = ImageDraw.Draw(image)
ref_box = (44, 32, 264, 102)
draw.rounded_rectangle(ref_box, radius=18, fill=(194, 22, 38))
draw.text(
    ((ref_box[0] + ref_box[2]) // 2, (ref_box[1] + ref_box[3]) // 2),
    "Ref: 080d", font=badge_font(34), fill=(255, 255, 255), anchor="mm",
)

badge_y = 700
badge_h = 62
blue_box = (914, badge_y, 1054, badge_y + badge_h)
yellow_box = (1068, badge_y, 1160, badge_y + badge_h)
draw.rounded_rectangle(blue_box, radius=25, fill=(0, 160, 229), outline=(13, 105, 170), width=4)
draw.rounded_rectangle(yellow_box, radius=18, fill=(255, 204, 0), outline=(228, 165, 0), width=2)
draw.text(
    ((blue_box[0] + blue_box[2]) // 2, (blue_box[1] + blue_box[3]) // 2),
    "360°", font=badge_font(31), fill=(255, 255, 255), anchor="mm",
)
draw.text(
    ((yellow_box[0] + yellow_box[2]) // 2, (yellow_box[1] + yellow_box[3]) // 2),
    "3D", font=badge_font(30), fill=(24, 24, 24), anchor="mm",
)
image.save(cover_output, format="JPEG", quality=84, optimize=True, progressive=True)
print(f"080d WhatsApp kapağı üretildi: {cover_output.stat().st_size} bytes")

(site / ".nojekyll").touch()
