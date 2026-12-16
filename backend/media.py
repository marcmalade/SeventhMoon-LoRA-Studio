"""Validated gallery files, ordering, and cover selection."""

import hashlib
import io
import json
import os
import re
import tempfile
import uuid
import warnings
from pathlib import Path

from packaging.version import Version
from PIL import Image, ImageOps, UnidentifiedImageError
from PIL import __version__ as pillow_version

from .catalog import GALLERY_LIMIT, GALLERY_ORDER, dump, now
from .image_headers import identify

MAX_IMAGE = 48 * 1024 * 1024
MAX_PIXELS = 64_000_000
FORMATS = {"JPEG": "jpg", "PNG": "png", "WEBP": "webp"}
IMAGE_CONTENT_TYPES = {".jpg": "image/jpeg", ".png": "image/png", ".webp": "image/webp"}
VIDEO_CONTENT_TYPES = {".mp4": "video/mp4", ".webm": "video/webm"}
MEDIA_CONTENT_TYPES = IMAGE_CONTENT_TYPES | VIDEO_CONTENT_TYPES
CAN_RENDER_THUMBNAILS = Version(pillow_version) >= Version("13.0.0")
BLOB = re.compile(r"[a-f0-9]{64}\.(jpg|png|webp|mp4|webm)\Z")
GENERATION_FIELDS = ("prompt", "negative_prompt", "settings")


def generation_data(value, *, keep_empty=False):
    if not isinstance(value, dict) or value.keys() - set(GENERATION_FIELDS) or any(
        not isinstance(content, str) or len(content) > 262144 for content in value.values()
    ):
        raise ValueError("Each generation field must be text of at most 262,144 characters.")
    return {key: value[key] for key in GENERATION_FIELDS if key in value and (keep_empty or value[key])}


class Media:
    def __init__(self, catalog):
        self.catalog = catalog
        self.directory = catalog.directory / "media"

    def path(self, key):
        if not isinstance(key, str) or not BLOB.fullmatch(key):
            raise ValueError("Invalid media reference.")
        return self.directory / key

    def store(self, content, extension):
        key = f"{hashlib.sha256(content).hexdigest()}.{extension}"
        path = self.path(key)
        if path.is_file():
            return key
        self.directory.mkdir(parents=True, exist_ok=True)
        with tempfile.NamedTemporaryFile(dir=self.directory, delete=False) as stream:
            staging = Path(stream.name)
            try:
                stream.write(content)
                stream.close()
                os.replace(staging, path)
            finally:
                staging.unlink(missing_ok=True)
        return key

    def decode(self, content, preview_only=False):
        if not 0 < len(content) <= MAX_IMAGE:
            raise ValueError("Images must be 48 MiB or smaller.")
        if not CAN_RENDER_THUMBNAILS:
            # Older Pillow versions have known decoder bugs for untrusted images.
            # Serve the original or Civitai's preview for the browser to render.
            extension, dimensions = identify(content)
            if dimensions is None or min(dimensions) < 1:
                raise ValueError("A valid PNG, JPEG, or WebP image is required.")
            if dimensions[0] * dimensions[1] > MAX_PIXELS:
                raise ValueError("Images must be 64 megapixels or smaller.")
            blob = self.store(content, extension)
            return None if preview_only else blob, blob
        try:
            with warnings.catch_warnings():
                warnings.simplefilter("error", Image.DecompressionBombWarning)
                with Image.open(io.BytesIO(content), formats=list(FORMATS)) as image:
                    if image.width * image.height > MAX_PIXELS:
                        raise ValueError("Images must be 64 megapixels or smaller.")
                    extension = FORMATS[image.format]
                    image.verify()
                with Image.open(io.BytesIO(content), formats=list(FORMATS)) as image:
                    thumb = ImageOps.exif_transpose(image)
                    thumb.thumbnail((360, 240))
                    thumb = thumb.convert("RGBA" if "A" in thumb.getbands() or "transparency" in thumb.info else "RGB")
                    buffer = io.BytesIO()
                    thumb.save(buffer, "WEBP", quality=80)
        except (UnidentifiedImageError, OSError, SyntaxError, Image.DecompressionBombError,
                Image.DecompressionBombWarning) as error:
            raise ValueError("A valid PNG, JPEG, or WebP image is required.") from error
        thumbnail = self.store(buffer.getvalue(), "webp")
        return None if preview_only else self.store(content, extension), thumbnail

    def store_video(self, content):
        if not 0 < len(content) <= MAX_IMAGE:
            raise ValueError("Videos must be 48 MiB or smaller.")
        if (len(content) >= 16 and content[4:8] == b"ftyp"
                and 16 <= int.from_bytes(content[:4], "big") <= len(content)
                and content[8:12] != b"qt  "):
            return self.store(content, "mp4")
        if content.startswith(b"\x1a\x45\xdf\xa3") and b"\x42\x82\x84webm" in content[:4096]:
            return self.store(content, "webm")
        raise ValueError("A valid MP4 or WebM video is required.")

    @staticmethod
    def row(conn, lora_id, media_id):
        row = conn.execute("SELECT * FROM media WHERE lora_id=? AND id=? AND hidden=0",
                           (lora_id, media_id)).fetchone()
        if row is None:
            raise KeyError("Image not found.")
        return row

    def payload(self, row):
        original, thumbnail = row["original"], row["thumbnail"]
        cached = bool(original and self.path(original).is_file())
        preview = cached if thumbnail == original else bool(thumbnail and self.path(thumbnail).is_file())
        return {field: row[field] for field in (
            "id", "source", "kind", "caption", "position", "url", "attribution", "scope",
        )} | {"cached": cached, "preview": preview, "has_generation": bool(row["has_generation"])}

    def add(self, key, content, replace=None):
        if replace is None:
            with self.catalog.connection() as conn:
                self.catalog.row(conn, key)
                duplicate = self.local_slot(conn, key, hashlib.sha256(content).hexdigest())
                if duplicate and self.path(duplicate["original"]).is_file() and (
                    duplicate["thumbnail"] and self.path(duplicate["thumbnail"]).is_file()
                ):
                    return duplicate["id"]
        original, thumbnail = self.decode(content)
        with self.catalog.connection(write=True) as conn:
            self.catalog.row(conn, key)
            if replace:
                row = self.row(conn, key, replace)
                if row["source"] != "local":
                    raise ValueError("Only a local image can be replaced.")
                conn.execute("UPDATE media SET original=?,thumbnail=? WHERE id=?", (original, thumbnail, replace))
                media_id = replace
            else:
                duplicate = self.local_slot(conn, key, original.split(".")[0])
                if duplicate:
                    media_id = duplicate["id"]
                    conn.execute("UPDATE media SET thumbnail=? WHERE id=?", (thumbnail, media_id))
                else:
                    media_id = uuid.uuid4().hex
                    self.insert(conn, key, media_id, "local", original=original, thumbnail=thumbnail)
            conn.execute("UPDATE loras SET updated=? WHERE id=?", (now(), key))
        return media_id

    @staticmethod
    def local_slot(conn, key, digest):
        # A cached remote example is not a personal upload. Its bytes can be shared,
        # but removing or refreshing the remote example must not remove a local slot.
        duplicate = conn.execute("SELECT id,original,thumbnail FROM media WHERE lora_id=? AND source='local' "
                                 "AND substr(original,1,64)=? AND hidden=0",
                                 (key, digest)).fetchone()
        if duplicate:
            return duplicate
        if conn.execute("SELECT COUNT(*) FROM media WHERE lora_id=? AND source='local' AND hidden=0",
                        (key,)).fetchone()[0] >= GALLERY_LIMIT:
            raise ValueError(f"This LoRA already has {GALLERY_LIMIT} personal images. Remove or replace one first.")
        return None

    @staticmethod
    def insert(conn, key, media_id, source, *, caption="", original=None, thumbnail=None,
               url=None, remote_id=None, attribution=None, scope=None, hidden=0, generation=None,
               remote_generation=None, kind="image"):
        position = conn.execute("SELECT COALESCE(MAX(position), -1)+1 FROM media WHERE lora_id=?", (key,)).fetchone()[0]
        conn.execute("""INSERT INTO media (id,lora_id,position,source,caption,original,
            thumbnail,url,remote_id,attribution,scope,hidden,generation,remote_generation,kind)
            VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
                     (media_id, key, position, source, caption, original, thumbnail, url, remote_id,
                      attribution, scope, hidden, dump(generation or {}), dump(remote_generation or {}), kind))

    def page(self, key, offset, limit):
        with self.catalog.connection() as conn:
            card = self.catalog.row(conn, key)
            visible = self.visible(conn, key, card["cover"])
            total = conn.execute("SELECT COUNT(*) FROM media WHERE lora_id=? AND hidden=0", (key,)).fetchone()[0]
        cover = next((index for index, row in enumerate(visible) if row["id"] == card["cover"]), 0)
        return {"total": len(visible), "archived": max(0, total - len(visible)), "cover_index": cover,
                "items": [self.payload(row) for row in visible[offset:offset + limit]]}

    @staticmethod
    def visible(conn, key, cover):
        return conn.execute(f"""SELECT *, (generation<>'{{}}' OR remote_generation<>'{{}}') AS has_generation
            FROM (SELECT * FROM media WHERE lora_id=? AND hidden=0 ORDER BY {GALLERY_ORDER} LIMIT ?)
            ORDER BY position,id""", (key, cover, GALLERY_LIMIT)).fetchall()

    @staticmethod
    def slots(conn, key, cover):
        # A full gallery can make room for a few clips by showing fewer untouched remote images.
        count, videos, protected_images = conn.execute("""SELECT COUNT(*),COUNT(CASE WHEN kind='video' THEN 1 END),
            COUNT(CASE WHEN kind='image' AND (id=? OR source='local' OR generation<>'{}' OR caption<>'') THEN 1 END)
            FROM media WHERE lora_id=? AND hidden=0""", (cover, key)).fetchone()
        return max(0, GALLERY_LIMIT - count), max(0, min(3, GALLERY_LIMIT - protected_images) - videos)

    def room(self, key):
        with self.catalog.connection() as conn:
            return self.slots(conn, key, self.catalog.row(conn, key)["cover"])

    def read(self, key, media_id):
        with self.catalog.connection() as conn:
            return dict(self.row(conn, key, media_id))

    def generation(self, key, media_id):
        with self.catalog.connection() as conn:
            row = self.row(conn, key, media_id)
            return json.loads(row["remote_generation"]) | json.loads(row["generation"])

    def file(self, media_id, variant):
        with self.catalog.connection() as conn:
            row = conn.execute("SELECT original,thumbnail FROM media WHERE id=? AND hidden=0", (media_id,)).fetchone()
        if not row or not row[variant]:
            raise KeyError("This media is not available offline.")
        path = self.path(row[variant])
        if not path.is_file():
            raise KeyError("The local media copy is missing.")
        return path

    def change(self, key, media_id, *, action, value=None):
        with self.catalog.connection(write=True) as conn:
            row = self.row(conn, key, media_id)
            if action == "cover":
                conn.execute("UPDATE loras SET cover=? WHERE id=?", (media_id, key))
            elif action == "remove":
                if row["source"] == "civitai":
                    conn.execute("UPDATE media SET hidden=1,original=NULL,thumbnail=NULL WHERE id=?", (media_id,))
                else:
                    conn.execute("DELETE FROM media WHERE id=?", (media_id,))
                conn.execute("UPDATE loras SET cover=NULL WHERE id=? AND cover=?", (key, media_id))
            elif action == "caption" and isinstance(value, str) and len(value) <= 16384:
                conn.execute("UPDATE media SET caption=? WHERE id=?", (value, media_id))
            elif action == "generation":
                updated = json.loads(row["generation"]) | generation_data(value, keep_empty=True)
                conn.execute("UPDATE media SET generation=? WHERE id=?", (dump(updated), media_id))
            elif action == "move" and type(value) is int and value in (-1, 1):
                gallery = self.visible(conn, key, self.catalog.row(conn, key)["cover"])
                index = next((i for i, entry in enumerate(gallery) if entry["id"] == media_id), None)
                if index is not None and 0 <= index + value < len(gallery):
                    other = gallery[index + value]
                    conn.executemany("UPDATE media SET position=? WHERE id=?",
                                     [(row["position"], other["id"]), (other["position"], media_id)])
            else:
                raise ValueError("Invalid gallery action.")
            conn.execute("UPDATE loras SET updated=? WHERE id=?", (now(), key))

    def cache_remote(self, key, media_id, url, content, thumbnail_only, kind):
        if kind == "video" and not thumbnail_only:
            original, thumbnail = self.store_video(content), None
        else:
            original, thumbnail = self.decode(content, preview_only=thumbnail_only)
        with self.catalog.connection(write=True) as conn:
            conn.execute("""UPDATE media SET original=COALESCE(?,original),thumbnail=COALESCE(?,thumbnail)
                WHERE lora_id=? AND id=? AND url=? AND kind=? AND hidden=0""",
                         (original, thumbnail, key, media_id, url, kind))
