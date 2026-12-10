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

# Download and compress the 080d MP4 before adding it to Pages.
import subprocess
import urllib.request
from PIL import Image as PILImage

video_output = site / "program" / "media" / "080d.mp4"
if not video_output.is_file():
    video_source = root / ".080d-source-download.mp4"
    video_tmp = video_output.with_name("080d-optimized.mp4")
    video_url = "https://drive.google.com/uc?export=download&id=14hf6E1zHoy7jFbSYh0YoaB97uQhfySQo"
    request = urllib.request.Request(
        video_url, headers={"User-Agent": "Mozilla/5.0"}
    )
    try:
        with urllib.request.urlopen(request, timeout=180) as response:
            header = response.read(16)
            if len(header) < 12 or header[4:8] != b"ftyp":
                raise RuntimeError("080d Drive videosu geçerli MP4 olarak alınamadı.")
            with video_source.open("wb") as output_file:
                output_file.write(header)
                shutil.copyfileobj(response, output_file)
        source_size = video_source.stat().st_size
        if source_size < 1024 * 1024:
            raise RuntimeError("080d videosu eksik indirildi; yayın durduruldu.")
        subprocess.run([
            "ffmpeg", "-y", "-i", str(video_source),
            "-map", "0:v:0", "-map", "0:a?",
            "-vf", "scale=w='min(1280,iw)':h='min(1280,ih)':force_original_aspect_ratio=decrease:force_divisible_by=2",
            "-c:v", "libx264", "-preset", "medium", "-crf", "27",
            "-maxrate", "1800k", "-bufsize", "3600k",
            "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "96k",
            "-movflags", "+faststart", str(video_tmp),
        ], check=True)
        if not video_tmp.is_file() or video_tmp.stat().st_size >= source_size:
            raise RuntimeError("080d videosu küçültülemedi; yayın durduruldu.")
        with video_tmp.open("rb") as optimized:
            header = optimized.read(16)
        if len(header) < 12 or header[4:8] != b"ftyp":
            raise RuntimeError("080d sıkıştırılmış videosu geçerli MP4 değil.")
        video_tmp.replace(video_output)
        print(
            f"080d video: {source_size} -> {video_output.stat().st_size} bytes"
        )
    except Exception:
        video_source.unlink(missing_ok=True)
        video_tmp.unlink(missing_ok=True)
        raise
    finally:
        video_source.unlink(missing_ok=True)

# Compress only 080d photos in the publication copy; source files remain intact.
photo_paths = sorted((site / "program" / "ref-080d").glob("360-fotograf-*.jpg"))
cover_source = site / "program" / "covers" / "080d-round.jpg"
if not cover_source.is_file():
    raise RuntimeError("080d WhatsApp kapağı için kaynak fotoğraf bulunamadı.")
photo_paths.append(cover_source)
photo_bytes_before = sum(path.stat().st_size for path in photo_paths)
for photo_path in photo_paths:
    is_panorama = photo_path.name.startswith("360-fotograf-")
    with PILImage.open(photo_path) as photo:
        photo = photo.convert("RGB")
        photo.thumbnail(
            (4096, 2048) if is_panorama else (1800, 1800),
            PILImage.Resampling.LANCZOS,
        )
        photo.save(
            photo_path, format="JPEG", quality=84,
            optimize=True, progressive=True, subsampling=1,
        )
photo_bytes_after = sum(path.stat().st_size for path in photo_paths)
print(
    f"080d photos ({len(photo_paths)}): "
    f"{photo_bytes_before} -> {photo_bytes_after} bytes"
)

# Build the 080d WhatsApp cover from its existing photo. Keep the source photo
# untouched; match the badge positions, shapes and colors of the 068v cover.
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
    target_width = round(height * 1200 / 1004)
    if width > target_width:
        left = (width - target_width) // 2
        image = image.crop((left, 0, left + target_width, height))
    else:
        target_height = round(width * 1004 / 1200)
        top = max(0, (height - target_height) // 2)
        image = image.crop((0, top, width, top + target_height))
    image = image.resize((1200, 1004), Image.Resampling.LANCZOS)

draw = ImageDraw.Draw(image)
ref_box = (28, 28, 255, 108)
draw.rounded_rectangle(ref_box, radius=14, fill=(194, 22, 38))
draw.text(
    ((ref_box[0] + ref_box[2]) // 2, (ref_box[1] + ref_box[3]) // 2),
    "Ref: 080d", font=badge_font(38), fill=(255, 255, 255), anchor="mm",
)

# 068v reference: orange 3D badge at the upper-right and teal 360° pill below.
badge_x1, badge_x2 = 1070, 1170
three_d_box = (badge_x1, 28, badge_x2, 108)
panorama_box = (badge_x1, 118, badge_x2, 174)
draw.rounded_rectangle(three_d_box, radius=14, fill=(255, 77, 32))
draw.rounded_rectangle(panorama_box, radius=28, fill=(7, 151, 157))
draw.text(
    ((three_d_box[0] + three_d_box[2]) // 2, (three_d_box[1] + three_d_box[3]) // 2),
    "3D", font=badge_font(40), fill=(255, 255, 255), anchor="mm",
)
draw.text(
    ((panorama_box[0] + panorama_box[2]) // 2, (panorama_box[1] + panorama_box[3]) // 2),
    "360°", font=badge_font(27), fill=(255, 255, 255), anchor="mm",
)
image.save(cover_output, format="JPEG", quality=84, optimize=True, progressive=True)
print(f"080d WhatsApp kapağı üretildi: {cover_output.stat().st_size} bytes")

(site / ".nojekyll").touch()
