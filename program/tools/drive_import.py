"""Impo

(()=>{{const info=document.getElementById('infoDialog'),viewer=document.getElementById('contentDialog'),frame=document.getElementById('contentFrame'),title=document.getElementById('contentTitle'),external=document.getElementById('contentExternal');
const embed=(raw,kind)=>{{let u;try{{u=new URL(raw,location.href)}}catch{{return raw}}
if(kind==='video'&&u.hostname==='drive.google.com'){{const id=u.pathname.match(/\/file\/d\/([^/]+)/)?.[1]||u.searchParams.get('id');if(id)return 'https://drive.google.com/file/d/'+id+'/preview'}}
if(kind==='detail'&&u.hostname==='docs.google.com'){{const id=u.pathname.match(/\/document\/d\/([^/]+)/)?.[1];if(id)return 'https://docs.google.com/document/d/'+id+'/edit?embedded=true'}}
if(kind==='detail'&&u.hostname==='drive.google.com'){{const id=u.pathname.match(/\/file\/d\/([^/]+)/)?.[1]||u.searchParams.get('id');if(id)return 'https://drive.google.com/file/d/'+id+'/preview'}}
return u.href}};
const openContent=button=>{{const raw=button.dataset.source||'',kind=button.dataset.contentKind||'detail';title.textContent=kind==='video'?'Tanıtım Videosu':'Detaylı Bilgiler';external.href=raw;frame.title=title.textContent;frame.src=embed(raw,kind);info.close();viewer.showModal()}};
const returnToInfo=()=>{{if(viewer.open)viewer.close();frame.src='about:blank';if(!info.open)info.showModal()}};
document.getElementById('infoOpen').addEventListener('click',()=>info.showModal());document.getElementById('infoClose').addEventListener('click',()=>info.close());document.querySelectorAll('[data-content-kind]').forEach(button=>button.addEventListener('click',()=>openContent(button)));document.getElementById('contentClose').addEventListener('click',returnToInfo);viewer.addEventListener('cancel',event=>{{event.preventDefault();returnToInfo()}});viewer.addEventListener('click',event=>{{if(event.target===viewer)returnToInfo()}});info.addEventListener('click',event=>{{if(event.target===info)info.close()}})}})();

</script></body></html>
'''

def prepare(drive, folder, config, ref="", location="", details="", base_url="", font_path="", prices=None, catalog_links=None):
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
    cover_item = None if modern else choose(children, lambda f: normalize(Path(f["name"]).stem) in ("kapak", "cover") and Path(f["name"]).suffix.lower() in IMAGE_EXT, "kapak fotoğrafı")
    if not cover_item and not modern:
        cover_item = choose(children, lambda f: Path(f["name"]).suffix.lower() in IMAGE_EXT, "kapak fotoğrafı")
    if cover_item:
        cover_data, dimensions = cover(image_bytes(drive.download(cover_item, 30 * 1024 * 1024)), ref, display, font_path)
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
            image.save(out, "JPEG", quality=88, optimize=True)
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
    summary = {"ref": ref, "models": len(models), "photos360": imported_photos, "unplaced": unplaced, "warnings": warnings,
               "viewer": base_url + "/program/?villa=" + folder_name,
               "share": base_url + "/program/" + record.get("sharePath", "./").removeprefix("./"),
               "editor": base_url + "/program/arrow-editor.html?villa=" + folder_name}
    if sum(map(len, pending.values())) > 400 * 1024 * 1024:
        raise ImportError_("Tek aktarım için 400 MB sınırı aşıldı.")
    return pending, summary


def refresh_other_covers(drive, root, pending, catalog, imported_ref, base_url, font_path):
    """Refresh changed prices on existing Drive-backed portfolios without reimporting models."""
    from video_links import typed_ref, format_price
    root = Path(root)
    config = json.loads(pending["program/config/portfolios.json"])
    previous_path = root / "program/config/video-links.json"
    previous = json.loads(previous_path.read_text(encoding="utf-8")).get("prices", {}) if previous_path.exists() else {}
    prices = catalog.get("prices", {})
    for record in config.get("villas", {}).values():
        ref = str(record.get("ref", ""))
        if ref == imported_ref or not re.fullmatch(r"\d+[vd]", ref) or not record.get("driveFolderId"):
            continue
        key = typed_ref(ref, ref[-1])
        price = format_price(prices.get(key, ""))
        if price == format_price(previous.get(key, "")):
            continue
        children = drive.children(record["driveFolderId"])
        item = choose(children, lambda f: normalize(Path(f["name"]).stem) in ("kapak", "cover") and Path(f["name"]).suffix.lower() in IMAGE_EXT, "kapak fotoğrafı")
        if not item:
            item = choose(children, lambda f: Path(f["name"]).suffix.lower() in IMAGE_EXT, "kapak fotoğrafı")
        if not item:
            if record.get("coverImage"):
                raise ImportError_("Fiyatı değişen portföyün kaynak kapağı bulunamadı: " + ref)
            continue
        title = record.get("location", "") + (" · " + record["details"] if record.get("details") else "")
        data, dimensions = cover(image_bytes(drive.download(item, 30 * 1024 * 1024)), ref, title, font_path, price)
        digest = hashlib.sha256(data).hexdigest()[:12]
        path = f"covers/{ref}-{digest}.jpg"
        pending["program/" + path] = data
        record["coverImage"] = "./" + path
        record["sharePath"] = f"./share/ref-{ref}-{digest}.html"
        from video_links import typed_ref
        catalog_key = typed_ref(ref, ref[-1])
        video_url = catalog.get("videos", {}).get(catalog_key, "") if catalog_key else ""
        detail_url = catalog.get("details", {}).get(catalog_key, "") if catalog_key else ""
        page = share_page(base_url, ref, title, base_url + "/program/" + path, dimensions, digest, video_url, detail_url).encode()
        pending[f"program/share/ref-{ref}.html"] = page
        pending[f"program/share/ref-{ref}-{digest}.html"] = page
        for alias in record.get("legacyFolders", []):
            if re.fullmatch(r"ref-\d{1,10}[vd]?", alias):
                pending[f"program/share/{alias}.html"] = page
    pending["program/config/portfolios.json"] = (json.dumps(config, ensure_ascii=False, indent=2) + "\n").encode()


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
            from video_links import prepare_web_videos
            prepare_web_videos(drive, args.root, pending)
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


