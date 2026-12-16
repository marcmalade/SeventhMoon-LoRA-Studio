"""Sauvegardes de catalogue indépendantes des fichiers de poids."""

import hashlib
import json
import uuid
from zipfile import ZIP_STORED, BadZipFile, ZipFile

from .catalog import (
    FIELDS,
    ID,
    card_categories,
    dump,
    file_name,
    now,
    parse_stack,
    read_category_names,
    require_category_name,
    save_category_names,
    valid_fields,
)
from .civitai import API_HOSTS, allowed, image_key, number
from .media import IMAGE_CONTENT_TYPES, MAX_IMAGE, VIDEO_CONTENT_TYPES, generation_data

MANIFEST_LIMIT = 32 * 1024 * 1024
PACK_LIMIT = 32 * 1024 * 1024 * 1024


def snapshot(catalog):
    catalog.scan()
    with catalog.connection() as conn:
        models = [catalog.card(row) for row in conn.execute("SELECT * FROM loras ORDER BY path")]
        galleries = {model["id"]: [] for model in models}
        for row in conn.execute("SELECT * FROM media ORDER BY lora_id,position,id"):
            entry = dict(row)
            entry["generation"] = json.loads(entry["generation"])
            entry["remote_generation"] = json.loads(entry["remote_generation"])
            galleries[entry["lora_id"]].append(entry)
        for model in models:
            model.pop("data")
            model.pop("present")
            model["media"] = galleries[model["id"]]
        presets = [{"name": row["name"], "stack": json.loads(row["stack"])}
                   for row in conn.execute("SELECT * FROM presets ORDER BY name")]
        categories = read_category_names(conn)
    return {"format": "seventh-moon-lora-studio", "version": 1, "loras": models, "presets": presets, "categories": categories}


def serialize(catalog, media, target=None):
    data = snapshot(catalog)
    manifest = dump(data).encode("utf-8")
    if len(manifest) > MANIFEST_LIMIT:
        raise ValueError("The catalog exceeds the manifest size limit.")
    if target is None:
        return manifest
    entries = [entry for model in data["loras"] for entry in model["media"]]
    required = {entry["original"] for entry in entries if entry["source"] == "local" and not entry["hidden"]}
    blobs = {entry[field] for entry in entries for field in ("original", "thumbnail") if entry[field]}
    paths = {blob: media.path(blob) for blob in sorted(blobs)}
    if any(not blob or not paths[blob].is_file() for blob in required):
        raise ValueError("ZIP export stopped: at least one original from the local gallery is missing. "
                         "Recover or replace it first, or export JSON for catalog metadata only.")
    if sum(path.stat().st_size for path in paths.values() if path.is_file()) + len(manifest) > PACK_LIMIT:
        raise ValueError("The backup exceeds 32 GiB.")
    with ZipFile(target, "w", compression=ZIP_STORED) as archive:
        archive.writestr("catalog.json", manifest)
        for blob, path in paths.items():
            if blob in required or path.is_file():
                try:
                    archive.write(path, "media/" + path.name)
                except FileNotFoundError as error:
                    if blob in required:
                        raise ValueError("ZIP export stopped: a local gallery original disappeared during export.") from error


def identifier(value):
    if not isinstance(value, str) or not ID.fullmatch(value):
        raise ValueError("Invalid backup identifier.")
    return value


def same_media(entry, item, source, normalized):
    if entry["source"] != source:
        return False
    if source == "local":
        return entry["original"] == item["original"]
    return ((item["remote_id"] and item["remote_id"] == entry["remote_id"]) or
            (normalized and entry["url"] and normalized == image_key(entry["url"])))


def restore_data(catalog, media, raw, archive=None):
    if len(raw) > MANIFEST_LIMIT:
        raise ValueError("Backup manifest is too large.")
    data = json.loads(raw)
    if (not isinstance(data, dict) or data.get("format") != "seventh-moon-lora-studio" or
            data.get("version") != 1 or not isinstance(data.get("loras"), list) or
            not isinstance(data.get("presets"), list)):
        raise ValueError("Unsupported Seventh Moon backup format.")
    categories = data.get("categories", [])
    if not isinstance(categories, list):
        raise ValueError("Invalid categories in backup.")
    category_names = [require_category_name(name, maximum=65536) for name in categories]
    available = set(archive.namelist()) if archive else set()
    restored = set()

    def restore_blob(blob, video=False):
        if blob is None:
            return None
        path = media.path(blob)
        if path.suffix not in (VIDEO_CONTENT_TYPES if video else IMAGE_CONTENT_TYPES):
            raise ValueError("Media format does not match the backup manifest.")
        if blob in restored or path.is_file():
            return blob
        member = "media/" + blob
        if member not in available:
            return None
        info = archive.getinfo(member)
        if info.file_size > MAX_IMAGE:
            raise ValueError("Media file in backup exceeds the size limit.")
        with archive.open(info) as stream:
            content = stream.read(MAX_IMAGE + 1)
        if hashlib.sha256(content).hexdigest() != blob.split(".")[0]:
            raise ValueError("Media hash in backup does not match.")
        original = media.store_video(content) if video else media.decode(content)[0]
        if original != blob:
            raise ValueError("Media format does not match the backup manifest.")
        restored.add(blob)
        return blob

    models = []
    missing_local = 0
    for model in data["loras"]:
        old_id = identifier(model["id"])
        name = file_name(model["file"])
        overrides = valid_fields(model["user_overrides"])
        remote = model["remote_metadata"]
        if not isinstance(remote, dict):
            raise ValueError("Invalid Civitai metadata in backup.")
        safe_remote = valid_fields({k: v for k, v in remote.items() if k in FIELDS})
        if remote.get("extended") is True:
            safe_remote["extended"] = True
        for field in ("version_id", "model_id"):
            if number(remote.get(field)):
                safe_remote[field] = number(remote[field])
        for field in ("base_model", "synced_at"):
            if isinstance(remote.get(field), str):
                safe_remote[field] = remote[field][:500]
        if remote.get("url"):
            allowed(remote["url"], API_HOSTS)
            safe_remote["url"] = remote["url"]
        if not isinstance(model["media"], list):
            raise ValueError("Invalid gallery in backup.")
        entries = []
        for item in model["media"]:
            media_id = identifier(item["id"])
            source = item["source"]
            kind = item.get("kind", "image")
            if source not in ("local", "civitai") or not isinstance(item["caption"], str):
                raise ValueError("Invalid gallery entry in backup.")
            if kind not in ("image", "video") or (kind == "video" and source != "civitai"):
                raise ValueError("Invalid media type in backup.")
            original = restore_blob(item["original"], video=kind == "video")
            if source == "local" and not original:
                if archive is not None and item["hidden"] != 1:
                    missing_local += 1
                continue
            thumb = restore_blob(item["thumbnail"])
            if not thumb and kind == "image":
                thumb = original
            url = item["url"] if source == "civitai" else None
            normalized = image_key(url) if url else None
            entries.append({"id": media_id, "source": source, "kind": kind, "caption": item["caption"][:16384],
                            "original": original, "thumbnail": thumb, "url": url,
                            "remote_id": number(item["remote_id"]), "normalized": normalized,
                            "scope": item["scope"] if item["scope"] in ("version", "extended") else None,
                            "attribution": str(item["attribution"] or "")[:500], "hidden": int(item["hidden"] == 1),
                            "generation": generation_data(item.get("generation", {}), keep_empty=True),
                            "remote_generation": generation_data(item.get("remote_generation", {})) if source == "civitai" else {}})
        models.append((old_id, name, overrides, safe_remote, entries, model.get("cover")))

    catalog.scan()
    ids = {}
    file_count = 0
    with catalog.connection(write=True) as conn:
        save_category_names(conn, category_names)
        for old_id, name, overrides, remote, entries, cover in models:
            row = conn.execute("SELECT * FROM loras WHERE id=? OR path=? ORDER BY (id=?) DESC LIMIT 1",
                               (old_id, name, old_id)).fetchone()
            key = row["id"] if row else old_id
            ids[old_id] = key
            merged = overrides
            if row:
                local = json.loads(row["user_overrides"])
                if "category" in local or "categories" in local:
                    overrides = {field: value for field, value in overrides.items() if field not in {"category", "categories"}}
                merged = overrides | local
                remote = json.loads(row["remote_metadata"]) or remote
                conn.execute("UPDATE loras SET user_overrides=?,remote_metadata=?,updated=? WHERE id=?",
                             (dump(merged), dump(remote), now(), key))
            else:
                conn.execute("INSERT INTO loras(id,path,updated,user_overrides,remote_metadata) VALUES (?,?,?,?,?)",
                             (key, name, now(), dump(overrides), dump(remote)))
            save_category_names(conn, card_categories(merged, remote))
            existing = {entry["id"]: entry for entry in conn.execute(
                "SELECT * FROM media WHERE lora_id=? ORDER BY position,id", (key,))}
            # Match alternate identities only against unclaimed destination entries, not
            # against other rows in the same backup. Distinct slots may share the same pixels.
            reserved = {item["id"] for item in entries}
            for item in entries:
                media_id = item.pop("id")
                normalized = item.pop("normalized")
                source = item.pop("source")
                other = existing.get(media_id)
                if other is None:
                    other = next((entry for entry in existing.values()
                                  if entry["id"] not in reserved and same_media(entry, item, source, normalized)), None)
                actual = other["id"] if other else media_id
                if other:
                    reserved.add(actual)
                    if other["hidden"]:
                        continue
                    present = other["generation"]
                    local_generation = json.loads(present) if isinstance(present, str) else present
                    generation = item["generation"] | local_generation
                    previous_remote = other["remote_generation"]
                    remote_generation = item["remote_generation"] | (json.loads(previous_remote) if isinstance(previous_remote, str) else previous_remote)
                    kind = other["kind"]
                    original = other["original"]
                    if kind == item["kind"]:
                        original = original or item["original"]
                    elif other["source"] == source == "civitai" and item["kind"] == "video":
                        kind, original = "video", item["original"]
                    thumbnail = other["thumbnail"]
                    if not thumbnail or not media.path(thumbnail).is_file():
                        if kind == "image" and original and original != item["original"]:
                            thumbnail = original
                        else:
                            thumbnail = item["thumbnail"] or thumbnail
                    conn.execute("""UPDATE media SET original=?,thumbnail=?,
                        generation=?,remote_generation=?,kind=?,caption=COALESCE(NULLIF(caption,''),?) WHERE id=?""",
                                 (original, thumbnail, dump(generation), dump(remote_generation), kind,
                                  item["caption"], actual))
                else:
                    if conn.execute("SELECT 1 FROM media WHERE id=?", (actual,)).fetchone():
                        actual = uuid.uuid4().hex
                    media.insert(conn, key, actual, source, **item)
                    file_count += 1
                if media_id == cover and not item["hidden"]:
                    conn.execute("UPDATE loras SET cover=COALESCE(cover,?) WHERE id=?", (actual, key))
        for preset in data["presets"]:
            stack = parse_stack(preset["stack"])
            name = preset["name"]
            if not isinstance(name, str) or not name.strip() or len(name) > 120:
                raise ValueError("Invalid preset name in backup.")
            for row in stack["rows"]:
                row["id"] = ids.get(row["id"], row["id"])
            conn.execute("INSERT OR IGNORE INTO presets VALUES (?,?)", (name, dump(stack)))
    result = {"loras": len(models), "media": file_count}
    if missing_local:
        result["missing_local"] = missing_local
    return result


def restore(catalog, media, source, zipped):
    try:
        if not zipped:
            with open(source, "rb") as stream:
                return restore_data(catalog, media, stream.read(MANIFEST_LIMIT + 1))
        with ZipFile(source) as archive:
            if sum(member.file_size for member in archive.infolist()) > PACK_LIMIT:
                raise ValueError("Uncompressed backup exceeds 32 GiB.")
            with archive.open("catalog.json") as stream:
                raw = stream.read(MANIFEST_LIMIT + 1)
            return restore_data(catalog, media, raw, archive)
    except (BadZipFile, KeyError, TypeError, AttributeError, UnicodeError, RecursionError, RuntimeError) as error:
        raise ValueError("Invalid or damaged Seventh Moon backup.") from error
