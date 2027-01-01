"""Make a Pages artifact without exposing tests, tools, backups or git internals."""
from pathlib import Path
import os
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

from sunum_price_cover import prepare_price_covers
prepare_price_covers(site)

# Download and compress the 080d MP4 before adding it to Pages.
import subprocess
import urllib.request
from urllib.parse import urlencode
from PIL import Image as PILImage

def run_ffmpeg(arguments):
    executable = shutil.which("ffmpeg")
    if not executable:
        import imageio_ffmpeg
        executable = imageio_ffmpeg.get_ffmpeg_exe()
    subprocess.run([executable, *arguments], check=True)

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
        run_ffmpeg([
            "-y", "-i", str(video_source),
            "-map", "0:v:0", "-map", "0:a?",
            "-vf", "scale=w='min(1280,iw)':h='min(1280,ih)':force_original_aspect_ratio=decrease:force_divisible_by=2",
            "-c:v", "libx264", "-preset", "medium", "-crf", "27",
            "-maxrate", "1800k", "-bufsize", "3600k",
            "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "96k",
            "-movflags", "+faststart", str(video_tmp),
        ])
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
photo_cache = root / ".media-cache" / "080d"
photo_cache.mkdir(parents=True, exist_ok=True)
photo_bytes_before = sum(path.stat().st_size for path in photo_paths)
restored_photos = 0
processed_photos = 0
for photo_path in photo_paths:
    cached_photo = photo_cache / photo_path.name
    if cached_photo.is_file():
        shutil.copy2(cached_photo, photo_path)
        restored_photos += 1
        continue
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
    shutil.copy2(photo_path, cached_photo)
    processed_photos += 1
photo_bytes_after = sum(path.stat().st_size for path in photo_paths)
print(
    f"080d photos ({len(photo_paths)}): "
    f"{photo_bytes_before} -> {photo_bytes_after} bytes "
    f"({restored_photos} önbellekten, {processed_photos} yeni işlendi)"
)

# Keep the user-prepared 16:9 WhatsApp cover; do not rebuild it from the old round crop.
cover_output = site / "program" / "covers" / "080d-cover.jpg"
if not cover_output.is_file():
    raise RuntimeError("080d WhatsApp kapağı bulunamadı.")
print(f"080d WhatsApp kapağı korundu: {cover_output.stat().st_size} bytes")

# Download and optimize the 070v intro video for the public portfolio page.
video_output = site / "program" / "media" / "070v.mp4"
if not video_output.is_file():
    video_source = root / ".070v-source-download.mp4"
    video_tmp = video_output.with_name("070v-optimized.mp4")
    drive_api_key = os.environ.get("GOOGLE_DRIVE_API_KEY", "")
    if not drive_api_key:
        raise RuntimeError("070v videosu indirilemedi; Drive API anahtarı eksik.")
    video_url = "https://www.googleapis.com/drive/v3/files/1tbflz4kV9wD_y-g1PjXsIXSfwoTXXu_Z?" + urlencode({
        "alt": "media", "key": drive_api_key,
    })
    request = urllib.request.Request(video_url, headers={"User-Agent": "Mozilla/5.0"})
    try:
        with urllib.request.urlopen(request, timeout=240) as response:
            header = response.read(16)
            if len(header) < 12 or header[4:8] != b"ftyp":
                raise RuntimeError("070v Drive videosu geçerli MP4 olarak alınamadı.")
            with video_source.open("wb") as output_file:
                output_file.write(header)
                shutil.copyfileobj(response, output_file)
        source_size = video_source.stat().st_size
        if source_size < 1024 * 1024:
            raise RuntimeError("070v videosu eksik indirildi; yayın durduruldu.")
        run_ffmpeg([
            "-y", "-i", str(video_source),
            "-map", "0:v:0", "-map", "0:a?",
            "-vf", "scale=w='min(1280,iw)':h='min(1280,ih)':force_original_aspect_ratio=decrease:force_divisible_by=2",
            "-c:v", "libx264", "-preset", "medium", "-crf", "27",
            "-maxrate", "1800k", "-bufsize", "3600k", "-pix_fmt", "yuv420p",
            "-c:a", "aac", "-b:a", "96k", "-movflags", "+faststart", str(video_tmp),
        ])
        if not video_tmp.is_file() or video_tmp.stat().st_size >= source_size:
            raise RuntimeError("070v videosu küçültülemedi; yayın durduruldu.")
        with video_tmp.open("rb") as optimized:
            header = optimized.read(16)
        if len(header) < 12 or header[4:8] != b"ftyp":
            raise RuntimeError("070v sıkıştırılmış videosu geçerli MP4 değil.")
        video_tmp.replace(video_output)
        print(f"070v video: {source_size} -> {video_output.stat().st_size} bytes")
    except Exception:
        video_source.unlink(missing_ok=True)
        video_tmp.unlink(missing_ok=True)
        raise
    finally:
        video_source.unlink(missing_ok=True)

poster = video_output.with_name("070v-poster.jpg")
if not poster.is_file():
    run_ffmpeg([
        "-hide_banner", "-loglevel", "error", "-ss", "0.1", "-i", str(video_output),
        "-frames:v", "1", "-vf", "scale=360:-2", "-q:v", "4", "-y", str(poster),
    ])
if not poster.is_file() or poster.stat().st_size == 0:
    raise RuntimeError("070v video ilk kare görseli oluşturulamadı.")
print(f"070v video ilk kare görseli hazır: {poster.stat().st_size} bytes")

(site / ".nojekyll").touch()
