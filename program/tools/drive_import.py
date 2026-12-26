"""Import one public Drive portfolio. Only explicit supported assets are written."""
from __future__ import annotations

import argparse
import copy
import hashlib
import html
import io
import json
import math
import os
from pathlib import Path
import re
import struct
import sys
import unicodedata
import urllib.error
import urllib.parse
import urllib.request

from PIL import Image, ImageDraw, ImageFont, ImageOps

FOLDER = "application/vnd.google-apps.folder"
IMAGE_EXT = {".jpg", ".jpeg", ".png", ".webp"}
BASE = "https://www.googleapis.com/drive/v3/files"


class ImportError_(ValueError):
    pass


def normalize(value):
    value = value.translate(str.maketrans("ıİşŞğĞüÜöÖçÇ", "iIsSgGuUoOcC"))
    return re.sub(r"[^a-z0-9]+", "-", unicodedata.normalize("NFKD", value).encode("ascii", "ignore").decode().lower()).strip("-")


def floor_key(name):
    value = normalize(Path(name).stem)
    if "bodrum" in value or "basement" in value:
        return "bodrum"
    if "zemin" in value or "ground" in value:
        return "zemin"
    match = re.search(r"(?:^|-)([1-9][0-9]*)(?:-kat|$)", value)
    return match.group(1) if match else value


def folder_id(value):
    if re.fullmatch(r"[A-Za-z0-9_-]{10,200}", value):
        return value, ""
    url = urllib.parse.urlparse(value)
    match = re.fullmatch(r"/drive/(?:u/\d+/)?folders/([A-Za-z0-9_-]{10,200})/?", url.path)
    if url.scheme != "https" or url.hostname != "drive.google.com" or not match:
        raise ImportError_("Drive klasör bağlantısı geçersiz. drive.google.com/drive/folders/... kullanın.")
    return match.group(1), urllib.parse.parse_qs(url.query).get("resourcekey", [""])[0]


class Drive:
    def __init__(self, api_key):
        if not api_key:
            raise ImportError_("Bir defalık kurulum eksik: GitHub Secrets içine GOOGLE_DRIVE_API_KEY ekleyin.")
        self.key = api_key
        self.resource_keys = {}

    def request(self, path="", params=None, limit=1024 * 1024, resource_id=None):
        url = BASE + path + "?" + urllib.parse.urlencode(params or {})
        headers = {"X-Goog-Api-Key": self.key}
        keys = [f"{fid}/{key}" for fid, key in self.resource_keys.items() if key]
        if keys:
            headers["X-Goog-Drive-Resource-Keys"] = ",".join(keys)
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=headers), timeout=90) as response:
                data = response.read(limit + 1)
        except urllib.error.HTTPError as error:
            raise ImportError_(f"Drive okunamadı (HTTP {error.code}). Drive API anahtarını ve klasörün bağlantıya açık paylaşımını kontrol edin.") from None
        except (urllib.error.URLError, TimeoutError):
            raise ImportError_("Drive bağlantısı kurulamadı. Daha sonra yeniden çalıştırın.") from None
        if len(data) > limit:
            raise ImportError_("Dosya izin verilen boyutu aşıyor.")
        return data

    def metadata(self, fid):
        data = json.loads(self.request("/" + fid, {"fields": "id,name,mimeType,resourceKey"}))
        self.resource_keys[fid] = data.get("resourceKey", "")
        return data

    def children(self, fid):
        result, token = [], None
        while True:
            params = {"q": f"'{fid}' in parents and trashed = false", "pageSize": 1000,
                      "fields": "nextPageToken,files(id,name,mimeType,size,md5Checksum,resourceKey)"}
            if token:
                params["pageToken"] = token
            data = json.loads(self.request(params=params, limit=4 * 1024 * 1024))
            for item in data.get("files", []):
                self.resource_keys[item["id"]] = item.get("resourceKey", "")
                result.append(item)
            if len(result) > 2000:
                raise ImportError_("Klasör çok büyük; tek portföy klasörü seçin.")
            token = data.get("nextPageToken")
            if not token:
                return result

    def download(self, item, limit):
        if int(item.get("size", 0)) > limit:
            raise ImportError_(f"Dosya çok büyük: {item['name']}")
        data = self.request("/" + item["id"], {"alt": "media"}, limit=limit)
        if item.get("size") and len(data) != int(item["size"]):
            raise ImportError_(f"Eksik indirme: {item['name']}")
        if item.get("md5Checksum") and hashlib.md5(data).hexdigest() != item["md5Checksum"]:
            raise ImportError_(f"Dosya doğrulanamadı: {item['name']}")
        return data


def choose(items, predicate, label):
    found = [item for item in items if predicate(item)]
    if len(found) > 1:
        raise ImportError_(f"Birden fazla {label} var. Dosyaları tekilleştirin.")
    return found[0] if found else None


def image_bytes(data):
    try:
        image = Image.open(io.BytesIO(data))
        image.load()
        return ImageOps.exif_transpose(image).convert("RGB")
    except (OSError, ValueError, Image.DecompressionBombError):
        raise ImportError_("Fotoğraf açılamadı veya bozuk.") from None


def validate_glb(data):
    if len(data) < 20 or data[:4] != b"glTF":
        raise ImportError_("GLB dosyasının başlığı geçersiz.")
    _, version, length = struct.unpack_from("<4sII", data)
    if version != 2 or length != len(data):
        raise ImportError_("GLB sürümü veya dosya boyutu geçersiz.")
    chunk_length, chunk_type = struct.unpack_from("<II", data, 12)
    if chunk_type != 0x4E4F534A or 20 + chunk_length > len(data):
        raise ImportError_("GLB model bilgisi okunamadı.")
    try:
        model = json.loads(data[20:20 + chunk_length])
    except (ValueError, UnicodeError):
        raise ImportError_("GLB model bilgisi bozuk.") from None
    for record in model.get("buffers", []) + model.get("images", []):
        if "uri" in record and not record["uri"].startswith("data:"):
            raise ImportError_("GLB tüm dokuları içinde barındırmalı; dış dosya bağlantısı var.")


def vector(value, label):
    if not isinstance(value, list) or len(value) != 3 or not all(type(v) in (int, float) and math.isfinite(v) for v in value):
        raise ImportError_(f"Geçersiz {label}; üç sayısal koordinat gerekli.")
    return value


def read_portfolio_price(ref):
    """Read the current listing price from the user's sole Excel source without editing it."""
    from openpyxl import load_workbook
    source = Path.home() / "Desktop" / "portfoy katalog" / "portfoyler.xlsx"
    lock = source.with_name("~$" + source.name)
    if not source.is_file():
        raise ImportError_(f"Fiyat kaynağı bulunamadı: {source}")
    if lock.exists():
        raise ImportError_("Excel hâlâ açık; kaydedip kapatın ve yeniden deneyin.")
    before = source.stat()
    kind = ref[-1:].lower()
    sheet_name = "Villalar" if kind == "v" else "Daireler" if kind == "d" else None
    if not sheet_name:
        raise ImportError_("Fiyat için portföy türü doğrulanamadı.")
    workbook = load_workbook(source, read_only=True, data_only=True)
    try:
        if sheet_name not in workbook.sheetnames:
            raise ImportError_(f"{sheet_name} sekmesi bulunamadı.")
        ws = workbook[sheet_name]
        rows = ws.iter_rows(values_only=True)
        header = next(rows, None)
        labels = [str(value).strip() if value is not None else "" for value in (header or ())]
        if "No" not in labels or "Fiyat" not in labels:
            raise ImportError_(f"{sheet_name} sekmesinde No/Fiyat sütunları bulunamadı.")
        no_i, price_i = labels.index("No"), labels.index("Fiyat")
        found = []
        for row_number, row in enumerate(rows, start=2):
            raw_no = row[no_i] if len(row) > no_i else None
            try:
                matches = int(raw_no) == int(re.match(r"^(\d+)", ref).group(1))
            except (TypeError, ValueError, AttributeError):
                matches = False
            if matches:
                found.append((row_number, row))
        if len(found) != 1:
            raise ImportError_(f"{sheet_name} içinde {ref.upper()} için tekil No/Fiyat kaydı doğrulanamadı.")
        row_number, row = found[0]
        amount = row[price_i] if len(row) > price_i else None
        if isinstance(amount, bool) or not isinstance(amount, (int, float)) or int(amount) != amount or amount <= 0:
            raise ImportError_(f"{sheet_name}!Fiyat hücresi geçerli değil; kapak üretilmedi.")
        amount = int(amount)
    finally:
        workbook.close()
    after = source.stat()
    if lock.exists() or (before.st_size, before.st_mtime_ns) != (after.st_size, after.st_mtime_ns):
        raise ImportError_("Excel okuma sırasında değişti veya yeniden açıldı; kapak üretilmedi.")
    return amount


def cover(image, ref, title, font_path, has_3d=True, has_360=True, price=None):
    if price is None:
        price = read_portfolio_price(ref)
    if isinstance(price, bool) or not isinstance(price, int) or price <= 0:
        raise ImportError_("Kapak için doğrulanmış Excel fiyatı gerekli.")
    image = ImageOps.fit(image.convert("RGB"), (1200, 675), method=Image.Resampling.LANCZOS, centering=(0.5, 0.5))
    draw = ImageDraw.Draw(image)
    windir = Path(os.environ.get("WINDIR", r"C:\Windows"))
    supplied_font_path = Path(font_path)
    badge_font_path = supplied_font_path if supplied_font_path.is_file() else windir / "Fonts" / "arialbd.ttf"
    narrow_font_path = windir / "Fonts" / "ARIALNB.TTF"
    if not narrow_font_path.is_file():
        narrow_font_path = supplied_font_path
    if not badge_font_path.is_file() or not narrow_font_path.is_file():
        raise ImportError_("Arial Bold ve Arial Narrow Bold fontları bulunamadı; kapak üretilmedi.")
    code = str(ref).upper()
    badge_font = ImageFont.truetype(str(badge_font_path), 39)
    bbox = draw.textbbox((0, 0), code, font=badge_font)
    badge_width, badge_height = bbox[2] - bbox[0] + 32, bbox[3] - bbox[1] + 22
    bx, by = 38, 34
    draw.rounded_rectangle((bx, by, bx + badge_width, by + badge_height), radius=9, fill="#C51B24")
    draw.text((bx + badge_width / 2, by + badge_height / 2 - 1), code, font=badge_font, fill="#FFFFFF", anchor="mm")

    band_y = 575
    draw.rectangle((0, band_y, 1200, 675), fill="#FEDA24")
    logo_path = Path(__file__).resolve().parents[1] / "media" / "panorama-o-transparent.png"
    if not logo_path.is_file():
        raise ImportError_("Onaylı Panorama O varlığı bulunamadı; kapak üretilmedi.")
    logo = Image.open(logo_path).convert("RGBA")
    bounds = logo.getchannel("A").getbbox()
    if bounds:
        logo = logo.crop(bounds)
    logo_h = 65
    logo_w = round(logo.width * logo_h / logo.height)
    logo = logo.resize((logo_w, logo_h), Image.Resampling.LANCZOS)
    canvas = image.convert("RGBA")
    canvas.alpha_composite(logo, (38, band_y + (100 - logo_h) // 2))
    draw = ImageDraw.Draw(canvas)

    price_text = f"{price:,}".replace(",", ".") + " TL"
    price_font = ImageFont.truetype(str(badge_font_path), 32)
    price_box = draw.textbbox((0, 0), price_text, font=price_font)
    price_width, price_height = price_box[2] - price_box[0] + 32, 60
    price_x, price_y = 1200 - 38 - price_width, band_y + 20
    draw.rounded_rectangle((price_x, price_y, price_x + price_width, price_y + price_height), radius=8, fill="#C51B24")
    draw.text((price_x + price_width / 2, price_y + price_height / 2 - 1), price_text, font=price_font, fill="#FFFFFF", anchor="mm")

    caption = re.sub(r"\s*[-–—|/]\s*", " · ", str(title)).strip()
    caption = re.sub(r"\s*·\s*", " · ", caption)
    text_x, text_right = 38 + logo_w + 19, price_x - 24
    text_max_width = text_right - text_x
    minimum_size, size = 20, 36
    while size >= minimum_size:
        caption_font = ImageFont.truetype(str(narrow_font_path), size)
        if draw.textlength(caption, font=caption_font) <= text_max_width:
            break
        size -= 1
    else:
        raise ImportError_("Kapak bilgi metni okunaklı minimum boyutta bile sığmıyor; kapak üretilmedi.")
    draw.text((text_x, band_y + 50), caption, font=caption_font, fill="#111111", anchor="lm")
    result = io.BytesIO()
    canvas.convert("RGB").save(result, "JPEG", quality=91, optimize=True, progressive=True)
    return result.getvalue(), (1200, 675)


def share_page(base_url, ref, title, image_url, dimensions, revision, video_url="", detail_url="", title_separator="|"):
    esc = lambda value: html.escape(str(value), quote=True)
    share_url = f"{base_url}/program/share/ref-{ref}-{revision}.html"
    description = "3D ve 360° interaktif gayrimenkul sunumu"
    actions = []
    if video_url:
        actions.append(f'<button class="infoAction videoAction" type="button" data-content-kind="video" data-source="{esc(video_url)}"><span aria-hidden="true">▶</span> Tanıtım Videosu</button>')
    if detail_url:
        actions.append(f'<button class="infoAction detailAction" type="button" data-content-kind="detail" data-source="{esc(detail_url)}"><span aria-hidden="true">▤</span> Detaylı Bilgiler</button>')
    actions_markup = "".join(actions)
    info_hidden = " hidden" if not actions else ""
    return f'''<!doctype html>
<html lang="tr"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{description}</title>
<link rel="canonical" href="{esc(share_url)}">
<meta name="twitter:title" content="{esc(description)}">
<meta property="og:type" content="website"><meta property="og:url" content="{esc(share_url)}">
<meta property="og:title" content="{esc(description)}">

<meta property="og:image" content="{esc(image_url)}"><meta property="og:image:secure_url" content="{esc(image_url)}">
<meta property="og:image:type" content="image/jpeg"><meta property="og:image:width" content="{dimensions[0]}"><meta property="og:image:height" content="{dimensions[1]}">
<meta property="og:image:alt" content="{esc(title)}">
<meta name="twitter:card" content="summary_large_image"><meta name="twitter:image" content="{esc(image_url)}">
<style>
*{{box-sizing:border-box}}
body{{margin:0;overflow:hidden;background:#fff;font-family:'Segoe UI',Arial,sans-serif}}
#main3d{{position:fixed;inset:0;width:100%;height:100%;border:0;background:#fff}}
#infoOpen{{position:fixed;z-index:4;top:clamp(138px,22vh,250px);right:clamp(16px,4vw,56px);min-height:48px;padding:10px 18px;border:1px solid rgba(49,66,81,.22);border-radius:999px;background:rgba(255,255,255,.97);color:#334454;font:600 15px/1 'Segoe UI',Arial,sans-serif;box-shadow:0 5px 18px rgba(39,31,22,.16);cursor:pointer;touch-action:manipulation}}
#infoDialog{{width:min(440px,calc(100vw - 28px));max-height:min(76dvh,600px);padding:0;border:0;border-radius:22px;color:#343434;background:#fff;box-shadow:0 22px 75px rgba(12,22,32,.32)}}
@media(max-width:520px){{#infoDialog{{align-self:end;margin:0 auto 12px;max-height:78dvh}}}}
#infoDialog::backdrop{{background:rgba(16,24,31,.46);backdrop-filter:blur(3px)}}
#infoHeader{{display:flex;align-items:center;justify-content:space-between;gap:14px;padding:19px 22px 16px;border-bottom:1px solid #edf0f2}}
#infoHeader h1{{margin:0;font:700 20px/1.2 'Segoe UI',Arial,sans-serif}}
#infoClose{{flex:0 0 auto;border:0;border-radius:999px;background:#f1f3f5;color:#344;padding:10px 14px;font:600 14px 'Segoe UI',Arial,sans-serif;cursor:pointer}}
#infoContent{{padding:19px 22px 10px}}
.infoAction{{display:flex;align-items:center;justify-content:center;gap:10px;width:100%;margin:0 0 14px;padding:15px 18px;min-height:56px;border:0;border-radius:14px;color:#fff;text-decoration:none;font:700 16px/1.2 'Segoe UI',Arial,sans-serif;box-shadow:0 4px 12px rgba(35,45,55,.18);touch-action:manipulation;cursor:pointer}}
.videoAction{{background:#b8202a}}.videoAction:hover{{background:#971923}}
.detailAction{{background:#147d95}}.detailAction:hover{{background:#106579}}
.infoAction:focus-visible,#infoOpen:focus-visible,#infoClose:focus-visible{{outline:3px solid #31a9c4;outline-offset:3px}}
#contentDialog{{position:relative;width:min(1100px,calc(100vw - 24px));height:min(88dvh,900px);max-width:calc(100vw - 24px);max-height:88dvh;padding:0;border:0;border-radius:18px;overflow:hidden;background:#0d1115;box-shadow:0 22px 75px rgba(12,22,32,.4)}}
#contentDialog::backdrop{{background:rgba(16,24,31,.62);backdrop-filter:blur(3px)}}
#contentHeader{{height:58px;display:flex;align-items:center;justify-content:space-between;gap:12px;padding:8px 12px 8px 18px;background:#fff;color:#343434}}
#contentTitle{{margin:0;min-width:0;overflow:hidden;text-overflow:ellipsis;white-space:nowrap;font:700 17px/1.2 'Segoe UI',Arial,sans-serif}}

#contentFrame{{display:block;width:100%;height:calc(100% - 58px);border:0;background:#0d1115}}
#contentClose{{position:absolute;z-index:8;top:66px;right:14px;min-height:38px;padding:8px 12px;border:0;border-radius:999px;background:rgba(255,255,255,.94);color:#145e6e;font:700 13px 'Segoe UI',Arial,sans-serif;cursor:pointer;box-shadow:0 3px 12px rgba(0,0,0,.24)}}
# 068v standard: show the hosted MP4 at full viewport size without native player controls.
# The close control returns from video/document preview to the two-choice info dialog.
#contentDialog{{position:fixed!important;inset:0!important;width:100vw!important;height:100vh!important;height:100dvh!important;max-width:100vw!important;max-height:100vh!important;max-height:100dvh!important;margin:0!important;padding:0!important;border:0!important;border-radius:0!important}}
#contentHeader{{position:absolute!important;z-index:9!important;inset:0 0 auto!important;height:0!important;padding:0!important;border:0!important;background:transparent!important;pointer-events:none!important}}
#contentTitle{{display:none!important}}
#contentFrame{{position:absolute!important;inset:0!important;width:100%!important;height:100vh!important;height:100dvh!important;border:0!important}}
#contentVideo{{position:absolute!important;inset:0!important;width:100%!important;height:100vh!important;height:100dvh!important;object-fit:contain;background:#0d1115}}
#contentVideo[hidden],#contentFrame[hidden],#contentMessage[hidden]{{display:none!important}}
#contentMessage{{position:absolute;z-index:12;inset:50% 20px auto;transform:translateY(-50%);text-align:center;color:#fff;font:600 17px/1.5 Arial,sans-serif;text-shadow:0 1px 8px #000}}
#contentClose{{pointer-events:auto!important;position:fixed!important;z-index:20!important;top:calc(env(safe-area-inset-top,0px) + 12px)!important;right:calc(env(safe-area-inset-right,0px) + 12px)!important;min-height:44px!important;padding:9px 16px!important;border-radius:999px!important;background:#fff!important;color:#145e6e!important;box-shadow:0 3px 12px rgba(0,0,0,.24)!important}}
</style></head><body>
<iframe id="main3d" title="{esc(title)} · 3D sunum" src="../?villa=ref-{esc(ref)}&amp;ui=c710b1b&amp;v={esc(revision)}" allow="autoplay; fullscreen" allowfullscreen></iframe>
<button id="infoOpen" type="button" aria-haspopup="dialog" aria-controls="infoDialog"{info_hidden}>Detaylı Bilgi</button>
<dialog id="infoDialog" aria-labelledby="infoTitle">
<header id="infoHeader"><h1 id="infoTitle">Portföy Bilgileri</h1><button id="infoClose" type="button">✕ Kapat</button></header>
<div id="infoContent">{actions_markup}</div>
</dialog>
<dialog id="contentDialog" aria-labelledby="contentTitle">
<header id="contentHeader"><h1 id="contentTitle">Tanıtım Videosu</h1><button id="contentClose" type="button">✕ Kapat</button></header>
<video id="contentVideo" playsinline webkit-playsinline preload="metadata" controlslist="nodownload noplaybackrate noremoteplayback" disablepictureinpicture hidden></video>
<div id="contentMessage" role="status" aria-live="polite" hidden></div>
<iframe id="contentFrame" title="Portföy içeriği" src="about:blank" sandbox="allow-scripts allow-same-origin allow-forms allow-presentation" allow="autoplay"></iframe>
</dialog>
<script>
(()=>{{
const info=document.getElementById('infoDialog'),viewer=document.getElementById('contentDialog'),frame=document.getElementById('contentFrame'),video=document.getElementById('contentVideo'),title=document.getElementById('contentTitle'),message=document.getElementById('contentMessage');
const embed=(raw,kind)=>{{let u;try{{u=new URL(raw,location.href)}}catch{{return raw}}
if(kind==='video'&&u.hostname==='drive.google.com'){{const id=u.pathname.match(/\/file\/d\/([^/]+)/)?.[1]||u.searchParams.get('id');if(id)return 'https://drive.google.com/file/d/'+id+'/preview'}}
if(kind==='detail'&&u.hostname==='docs.google.com'){{const id=u.pathname.match(/\/document\/d\/([^/]+)/)?.[1];if(id)return 'https://docs.google.com/document/d/'+id+'/edit?embedded=true'}}
if(kind==='detail'&&u.hostname==='drive.google.com'){{const id=u.pathname.match(/\/file\/d\/([^/]+)/)?.[1]||u.searchParams.get('id');if(id)return 'https://drive.google.com/file/d/'+id+'/preview'}}
return u.href}};
const clearVideo=()=>{{video.pause();video.removeAttribute('src');video.load();video.controls=false;video.removeAttribute('controls');video.hidden=true;video.onclick=null;message.hidden=true;message.textContent=''}};
video.addEventListener('error',()=>{{message.textContent='Video yüklenemedi. Kapatıp yeniden deneyin.';message.hidden=false}});
const openContent=button=>{{const raw=button.dataset.source||'',kind=button.dataset.contentKind||'detail';title.textContent=kind==='video'?'Tanıtım Videosu':'Detaylı Bilgiler';info.close();if(kind==='video'){{let source;try{{source=new URL(raw,location.href)}}catch{{source=null}}if(!source||source.origin!==location.origin||!/\.mp4$/i.test(source.pathname)){{clearVideo();frame.hidden=true;message.textContent='Bu portföyün web videosu hazır değil.';message.hidden=false;viewer.showModal();return}}frame.src='about:blank';frame.hidden=true;message.hidden=true;video.controls=false;video.removeAttribute('controls');video.src=source.href;video.hidden=false;video.onclick=()=>{{if(video.paused)video.play().catch(()=>{{message.textContent='Videoyu başlatmak için videoya dokunun.';message.hidden=false}});else video.pause()}};viewer.showModal();video.play().catch(()=>{{message.textContent='Videoyu başlatmak için videoya dokunun.';message.hidden=false}});return}}clearVideo();frame.hidden=false;frame.title=title.textContent;frame.src=embed(raw,kind);viewer.showModal()}};
const returnToInfo=()=>{{if(viewer.open)viewer.close();clearVideo();frame.src='about:blank';frame.hidden=false;if(!info.open)info.showModal()}};
document.getElementById('infoOpen').addEventListener('click',()=>info.showModal());
document.getElementById('infoClose').addEventListener('click',()=>info.close());
document.querySelectorAll('[data-content-kind]').forEach(button=>button.addEventListener('click',()=>openContent(button)));
document.getElementById('contentClose').addEventListener('click',returnToInfo);
viewer.addEventListener('close',clearVideo);
viewer.addEventListener('cancel',event=>{{event.preventDefault();returnToInfo()}});
viewer.addEventListener('click',event=>{{if(event.target===viewer)returnToInfo()}});
info.addEventListener('click',event=>{{if(event.target===info)info.close()}});
}})();
</script><script src="../tools/approved-share-ui.js" defer></script></body></html>
'''

def prepare(drive, folder, config, ref="", location="", details="", base_url="", font_path="", catalog_links=None):
    """Return an in-memory plan; callers write nothing until every file validates."""
    fid, key = folder_id(folder)
    if hasattr(drive, "resource_keys"):
        drive.resource_keys[fid] = key
    root = drive.metadata(fid)
    if root.get("mimeType") != FOLDER:
        raise ImportError_("Bağlantı bir Drive klasörüne ait olmalı.")
    match = re.match(r"^(\d{1,10}[vd]?)\s*[-_ ]+(.+)$", root["name"], re.I)
    ref = (ref.strip() or (match.group(1) if match else "")).lower()
    if not re.fullmatch(r"\d{1,10}[vd]?", ref):
        raise ImportError_("Ref 057v (villa) veya 057d (daire) biçiminde olmalı.")
    if ref[-1:].isdigit():
        words = normalize(root["name"] + " " + location + " " + details).split("-")
        kinds = set()
        if "villa" in words:
            kinds.add("v")
        if "daire" in words:
            kinds.add("d")
        if len(kinds) != 1:
            raise ImportError_("Tür belirlenemedi. Ref alanına villa için 057v, daire için 057d gibi açık bir değer yazın.")
        ref += kinds.pop()
    folder_name = f"ref-{ref}"
    config = copy.deepcopy(config)
    config.setdefault("models", {})
    villas = config.setdefault("villas", {})
    for name, spec in list(villas.items()) + list(config["models"].items()):
        if str(spec.get("ref", "")) == ref and name != folder_name:
            raise ImportError_("Bu Ref başka bir kayıt tarafından kullanılıyor.")
    is_new_portfolio = folder_name not in villas
    previous = villas.get(folder_name, {})
    if previous.get("driveFolderId") not in (None, fid):
        raise ImportError_("Bu Ref farklı bir Drive klasörüne bağlı; kaynak eşleşmesini kontrol edin.")
    title = location.strip() or previous.get("location") or (match.group(2) if match else root["name"])
    details = details.strip() or previous.get("details", "")
    display = title + (" · " + details if details else "")
    record = copy.deepcopy(previous)
    record.update(ref=ref, location=title, details=details, driveFolderId=fid)
    floors = record.setdefault("floors", {})
    pending, warnings = {}, []
    children = drive.children(fid)
    modern = next((f for f in children if f["mimeType"] == FOLDER and normalize(f["name"]) == "09-glb"), None)
    if modern and is_new_portfolio:
        # Give newly imported modern portfolios the user-approved 068v
        # sun/shadow, plaster, and 360-badge presentation preset.
        record["presentation"] = {"preset": "soft-sun-plaster-v1"}
    legacy_children = children
    if modern:
        nested = drive.children(modern["id"])
        processed = choose(nested, lambda f: f["mimeType"] == FOLDER and normalize(f["name"]) == "islenmis-glb", "işlenmiş GLB klasörü")
        if not processed:
            raise ImportError_("İşlenmiş GLB klasörü bulunamadı.")
        children = [processed]
    glb_folder = processed if modern else choose(children, lambda f: f["mimeType"] == FOLDER and normalize(f["name"]).split("-")[-1] == "glb", "GLB klasörü")
    models = [f for f in (drive.children(glb_folder["id"]) if glb_folder else children) if Path(f["name"]).suffix.lower() == ".glb"]
    if not models:
        raise ImportError_("GLB modeli bulunamadı. glb/ klasörüne kat modellerini ekleyin.")
    if modern:
        grouped = {}
        for item in models:
            key = floor_key(item["name"])
            grouped.setdefault(key, []).append(item)
        models = []
        for key, candidates in grouped.items():
            if len(candidates) == 1:
                models.append(candidates[0])
                continue
            improved = [f for f in candidates if "iyilestirilmis" in normalize(f["name"])]
            if len(improved) != 1:
                raise ImportError_("Aynı kat için birden fazla işlenmiş GLB: " + key)
            models.append(improved[0])
    if ref.endswith("v") and modern:
        villa_floors = [floor_key(item["name"]) for item in models]
        if len(villa_floors) < 2:
            raise ImportError_("Villa portföyü en az iki kat modeli içermeli.")
        if "zemin" not in villa_floors:
            raise ImportError_("Villa portföyünde bahçe düzenini içeren zemin.glb bulunmalı.")
    if len(models) > 50:
        raise ImportError_("Tek portföy için en fazla 50 model destekleniyor.")
    model_names, keys = {}, {}
    for item in models:
        name = normalize(Path(item["name"]).stem) + ".glb"
        if name in model_names.values() or floor_key(name) in keys:
            raise ImportError_("Aynı kata karşılık gelen birden fazla GLB var.")
        data = drive.download(item, 90 * 1024 * 1024)
        validate_glb(data)
        pending[f"program/{folder_name}/{name}"] = data
        model_names[item["id"]] = name
        keys[floor_key(name)] = name
        floors.setdefault(name, {})["driveModelId"] = item["id"]
    # The Drive folder is authoritative for active floors. Keep older GLB
    # files in Git for recovery, but do not expose them as selectable floors.
    record["activeFloors"] = list(model_names.values())
    # Preserve the previous floor metadata for marker recovery and legacy
    # exports; activeFloors, not the archived metadata, controls selection.
    price = read_portfolio_price(ref)
    cover_item = None
    cover_folder = choose(
        legacy_children,
        lambda f: f["mimeType"] == FOLDER and normalize(f["name"]) in (
            "whatsapp-kapak", "whatsapp-kapak-foto", "kapak-whatsapp",
            "whatsapp-cover", "cover-whatsapp"
        ),
        "WhatsApp kapak klasörü"
    )
    if cover_folder:
        cover_files = drive.children(cover_folder["id"])
        cover_item = choose(
            cover_files,
            lambda f: normalize(Path(f["name"]).stem) in ("kapak", "cover")
                and Path(f["name"]).suffix.lower() in IMAGE_EXT,
            "WhatsApp kapak fotoğrafı"
        )
        if not cover_item:
            cover_item = choose(
                cover_files,
                lambda f: Path(f["name"]).suffix.lower() in IMAGE_EXT,
                "WhatsApp kapak fotoğrafı"
            )
    if not cover_item and not modern:
        cover_item = choose(children, lambda f: normalize(Path(f["name"]).stem) in ("kapak", "cover") and Path(f["name"]).suffix.lower() in IMAGE_EXT, "kapak fotoğrafı")
        if not cover_item:
            cover_item = choose(children, lambda f: Path(f["name"]).suffix.lower() in IMAGE_EXT, "kapak fotoğrafı")
    if modern and not cover_item:
        raise ImportError_("WhatsApp kapağı için whatsapp kapak/ klasörüne bir fotoğraf koyun.")
    if cover_item:
        cover_data, dimensions = cover(image_bytes(drive.download(cover_item, 30 * 1024 * 1024)), ref, display, font_path, price=price)
        digest = hashlib.sha256(cover_data).hexdigest()[:12]
        image_path = f"covers/{ref}-{digest}.jpg"
        pending["program/" + image_path] = cover_data
        record["coverImage"] = "./" + image_path
        record["sharePath"] = f"./share/ref-{ref}-{digest}.html"
        from video_links import typed_ref
        catalog_key = typed_ref(ref, ref[-1])
        link_data = catalog_links or {}
        video_url = link_data.get("videos", {}).get(catalog_key, "") if catalog_key else ""
        detail_url = link_data.get("details", {}).get(catalog_key, "") if catalog_key else ""
        if modern and not video_url:
            raise ImportError_("Yeni portföy için Video bağlantısı eksik; paylaşım sayfası oluşturulmadı.")
        if modern and not detail_url:
            raise ImportError_("Yeni portföy için Detay belgesi bağlantısı eksik; paylaşım sayfası oluşturulmadı.")
        pending[f"program/share/ref-{ref}.html"] = share_page(base_url, ref, display, base_url + "/program/" + image_path, dimensions, digest, video_url, detail_url).encode()
        pending[f"program/share/ref-{ref}-{digest}.html"] = pending[f"program/share/ref-{ref}.html"]
        for alias in record.get("legacyFolders", []):
            if re.fullmatch(r"ref-\d{1,10}[vd]?", alias):
                pending[f"program/share/{alias}.html"] = pending[f"program/share/ref-{ref}.html"]
    elif not record.get("coverImage"):
        warnings.append("Kapak fotoğrafı yok; WhatsApp kapağı hazırlanmadı.")
    if modern:
        music_folder = choose(legacy_children, lambda f: f["mimeType"] == FOLDER and normalize(f["name"]) == "11-muzik", "müzik klasörü")
        children = drive.children(music_folder["id"]) if music_folder else []
    music = choose(children, lambda f: normalize(Path(f["name"]).stem) in ("muzik", "music") and Path(f["name"]).suffix.lower() == ".mp3", "müzik dosyası")
    if not music:
        music = choose(children, lambda f: Path(f["name"]).suffix.lower() == ".mp3", "müzik dosyası")
    if music:
        data = drive.download(music, 60 * 1024 * 1024)
        if not (data.startswith(b"ID3") or (len(data) > 1 and data[0] == 255 and data[1] & 224 == 224)):
            raise ImportError_("MP3 dosyası doğrulanamadı.")
        digest = hashlib.sha256(data).hexdigest()[:12]
        path = f"audio/{ref}-{digest}.mp3"
        pending["program/" + path] = data
        record["musicUrl"] = "./" + path
    photo_root = choose(legacy_children if modern else children, lambda f: f["mimeType"] == FOLDER and (normalize(f["name"]) == "04-360-fotograflar" if modern else normalize(f["name"]).split("-")[-1] in ("foto", "360", "fotograflar")), "fotoğraf klasörü")
    groups = []
    if photo_root:
        photos = drive.children(photo_root["id"])
        direct = [f for f in photos if Path(f["name"]).suffix.lower() in IMAGE_EXT]
        if direct:
            if len(models) != 1:
                raise ImportError_("Fotoğrafları foto/bodrum, foto/zemin, foto/1-kat gibi katlara ayırın.")
            groups.append((next(iter(model_names.values())), direct))
        seen_floors = set()
        for sub in photos:
            if sub["mimeType"] != FOLDER:
                continue
            name = keys.get(floor_key(sub["name"]))
            if not name:
                warnings.append(f"Kat modeliyle eşleşmeyen fotoğraf klasörü atlandı: {sub['name']}")
                continue
            if name in seen_floors:
                raise ImportError_("Aynı kat için birden fazla fotoğraf klasörü var.")
            seen_floors.add(name)
            groups.append((name, drive.children(sub["id"])))
    imported_photos = 0
    for name, items in groups:
        floor = floors[name]
        photos = copy.deepcopy(floor.get("panoramaPhotos", []))
        panos = copy.deepcopy(floor.get("panoramas", []))
        seen_names = set()
        for item in items:
            if Path(item["name"]).suffix.lower() not in IMAGE_EXT:
                continue
            source_name = item["name"].casefold()
            if source_name in seen_names:
                raise ImportError_("Aynı kat klasöründe aynı adlı fotoğraflar var.")
            seen_names.add(source_name)
            image = image_bytes(drive.download(item, 40 * 1024 * 1024))
            if abs(image.width / image.height - 2) > 0.04:
                warnings.append(f"360 oranında olmayan normal fotoğraf atlandı: {item['name']}")
                continue
            image.thumbnail((4096, 2048), Image.Resampling.LANCZOS)
            out = io.BytesIO()
            image.save(out, "JPEG", quality=84, optimize=True, progressive=True, subsampling=1)
            data = out.getvalue()
            digest = hashlib.sha256(data).hexdigest()[:12]
            path = f"360/{ref}/{normalize(Path(name).stem)}/{item['id']}-{digest}.jpg"
            pending["program/" + path] = data
            old = next((p for p in photos if p.get("id") == item["id"] or p.get("sourceName", "").casefold() == source_name), None)
            old_id = old.get("id") if old else item["id"]
            photo = {"id": item["id"], "sourceName": item["name"], "title": Path(item["name"]).stem, "url": "./" + path, "thumbnailUrl": "./" + path}
            photos = [p for p in photos if p is not old]
            photos.append(photo)
            for pano in panos:
                if pano.get("driveFileId") in (item["id"], old_id):
                    pano.update(driveFileId=item["id"], url=photo["url"], thumbnailUrl=photo["url"], title=photo["title"])
            imported_photos += 1
        floor["panoramaPhotos"], floor["panoramas"] = photos, panos
    mapping = None if modern else choose(children, lambda f: f["name"].lower() == "isaretler.json" or f["name"].lower().endswith("-ok-ve-360-konumlari.json"), "işaret konumu dosyası")
    if mapping:
        try:
            positions = json.loads(drive.download(mapping, 2 * 1024 * 1024))
        except (ValueError, UnicodeError):
            raise ImportError_("İşaret dosyası geçerli JSON değil.") from None
        if positions.get("villa") not in [folder_name, *record.get("legacyFolders", [])]:
            raise ImportError_(f"İşaret dosyası bu portföy için olmalı: {folder_name}")
        for floor_name, specs in positions.get("floors", {}).items():
            if floor_name not in floors:
                raise ImportError_(f"İşaret dosyasında bilinmeyen kat: {floor_name}")
            floor = floors[floor_name]
            available = {p["id"]: p for p in floor.get("panoramaPhotos", [])}
            markers = []
            for spec in specs.get("panoramas", []):
                photo = available.get(spec.get("driveFileId"))
                if not photo:
                    raise ImportError_("İşaretin bağlı olduğu 360 fotoğraf bulunamadı.")
                marker = {"driveFileId": photo["id"], "title": photo["title"], "url": photo["url"], "thumbnailUrl": photo["thumbnailUrl"], "position": vector(spec.get("position"), "360 konumu")}
                for field in ("initialYaw", "initialPitch"):
                    if field in spec:
                        if type(spec[field]) not in (int, float) or not math.isfinite(spec[field]):
                            raise ImportError_("360 bakış açısı geçersiz.")
                        marker[field] = spec[field]
                markers.append(marker)
            floor["panoramas"] = markers
            for field in ("entranceArrow", "stairArrows"):
                if field not in specs:
                    continue
                arrows = specs[field] if field == "stairArrows" else ([specs[field]] if specs[field] else [])
                clean = []
                for arrow in arrows:
                    result = {"position": vector(arrow.get("position"), "ok konumu"), "direction": vector(arrow.get("direction"), "ok yönü")}
                    for prop in ("length", "moveAmount"):
                        if prop in arrow:
                            value = arrow[prop]
                            if type(value) not in (int, float) or not math.isfinite(value) or value < 0:
                                raise ImportError_("Ok boyutu geçersiz.")
                            result[prop] = value
                    clean.append(result)
                floor[field] = clean if field == "stairArrows" else (clean[0] if clean else None)
    unplaced = sum(len({p["id"] for p in f.get("panoramaPhotos", [])} - {p.get("driveFileId") for p in f.get("panoramas", [])}) for f in floors.values())
    villas[folder_name] = record
    pending["program/config/portfolios.json"] = (json.dumps(config, ensure_ascii=False, indent=2) + "\n").encode()
    price_config_path = Path(__file__).resolve().parents[1] / "config" / "portfolio-prices.json"
    price_config = json.loads(price_config_path.read_text(encoding="utf-8")) if price_config_path.is_file() else {"schemaVersion": 1, "prices": {}}
    price_config.setdefault("prices", {})[ref.upper()] = price
    pending["program/config/portfolio-prices.json"] = (json.dumps(price_config, ensure_ascii=False, indent=2) + "\n").encode()
    active_path = Path(__file__).resolve().parents[1] / "config" / "active-portfolios.json"
    active_manifest = json.loads(active_path.read_text(encoding="utf-8")) if active_path.is_file() else {"schemaVersion": 1, "portfolios": []}
    active_items = active_manifest.setdefault("portfolios", [])
    active_entry = next((item for item in active_items if str(item.get("code", "")).upper() == ref.upper()), None)
    entry_data = {
        "code": ref.upper(),
        "sheet": "Villalar" if ref.lower().endswith("v") else "Daireler",
        "no": int(re.match(r"^(\d+)", ref).group(1)),
        "sharePath": "program/" + record.get("sharePath", "").removeprefix("./"),
        "caption": display,
        "coverSource": cover_item.get("name", "") if cover_item else "",
    }
    if active_entry is None:
        active_items.append(entry_data)
    else:
        # Keep the existing public path stable when re-importing a live listing.
        old_share_path = active_entry.get("sharePath")
        active_entry.update(entry_data)
        if old_share_path:
            active_entry["sharePath"] = old_share_path
    pending["program/config/active-portfolios.json"] = (json.dumps(active_manifest, ensure_ascii=False, indent=2) + "\n").encode()
    summary = {"ref": ref, "models": len(models), "photos360": imported_photos, "unplaced": unplaced, "warnings": warnings,
               "viewer": base_url + "/program/?villa=" + folder_name,
               "share": base_url + "/program/" + record.get("sharePath", "./").removeprefix("./"),
               "editor": base_url + "/program/arrow-editor.html?villa=" + folder_name}
    if sum(map(len, pending.values())) > 400 * 1024 * 1024:
        raise ImportError_("Tek aktarım için 400 MB sınırı aşıldı.")
    return pending, summary


def apply_plan(root, pending):
    root = Path(root).resolve()
    for relative in pending:
        target = (root / relative).resolve()
        if not target.is_relative_to(root / "program") or ".." in Path(relative).parts:
            raise ImportError_("Güvenli olmayan dosya yolu.")
    changed = []
    for relative, data in pending.items():
        target = root / relative
        if target.exists() and target.read_bytes() == data:
            continue
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(data)
        changed.append(relative)
    return changed


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--folder", required=True)
    parser.add_argument("--ref", default="")
    parser.add_argument("--location", default="")
    parser.add_argument("--details", default="")
    parser.add_argument("--root", default=".")
    parser.add_argument("--base-url", required=True)
    parser.add_argument("--font", default="/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf")
    args = parser.parse_args()
    try:
        config = json.loads((Path(args.root) / "program/config/portfolios.json").read_text(encoding="utf-8"))
        from video_links import sync_drive_catalog, read_drive_catalog
        drive = Drive(os.environ.get("GOOGLE_DRIVE_API_KEY", ""))
        catalog = read_drive_catalog(drive, args.root)
        pending, result = prepare(drive, args.folder, config,
                                  args.ref, args.location, args.details, args.base_url.rstrip("/"), args.font, catalog_links=catalog or {})

        result["catalogSynced"] = sync_drive_catalog(drive, args.root, pending, catalog=catalog)
        if result["catalogSynced"]:
            from video_links import prepare_web_videos, typed_ref
            prepare_web_videos(drive, args.root, pending)
            media_config = json.loads(pending["program/config/video-links.json"])
            media_key = typed_ref(result["ref"], result["ref"][-1])
            hosted_video = media_config.get("webVideos", {}).get(media_key or "", "")
            if not re.fullmatch(r"\./media/[\w-]+\.mp4", hosted_video):
                raise ImportError_("Web paylaşımı için yerel MP4 hazırlanamamış; Drive oynatıcılı sayfa yayınlanmadı.")
            share_video = "../" + hosted_video.removeprefix("./")
            replacement_count = 0
            video_source = re.compile(r'(<button class="infoAction videoAction" type="button" data-content-kind="video" data-source=")[^"]+(")')
            for path, data in list(pending.items()):
                if not (path.startswith("program/share/") and path.endswith(".html")):
                    continue
                page, count = video_source.subn(lambda match: match.group(1) + share_video + match.group(2), data.decode("utf-8"), count=1)
                if count:
                    pending[path] = page.encode("utf-8")
                    replacement_count += count
            if not replacement_count:
                raise ImportError_("Paylaşım sayfasının videosu yerel MP4'e bağlanamadı.")
        result["changed"] = len(apply_plan(args.root, pending))
        Path("import-result.json").write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
        print(f"Ref {result['ref']}: {result['models']} model, {result['photos360']} adet 360 fotoğraf; {result['unplaced']} fotoğraf konum bekliyor.")
        for warning in result["warnings"]:
            print("UYARI: " + warning)
    except (ImportError_, KeyError, TypeError, OSError, ValueError) as error:
        # Never echo a URL containing credentials or an authenticated provider response.
        print("AKTARIM DURDU: " + str(error), file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())


