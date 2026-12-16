import asyncio
import hashlib
import io
import json
import os
import sqlite3
import tempfile
import threading
import unittest
from contextlib import closing, contextmanager
from pathlib import Path
from unittest.mock import MagicMock, patch
from zipfile import ZipFile

from aiohttp import web
from aiohttp.test_utils import TestClient, TestServer
from PIL import Image

from backend import backup
from backend.api import Job, register
from backend.catalog import SCHEMA, Catalog, parse_stack, resolve
from backend.civitai import Civitai, RemoteError, association
from backend.loaders import create_nodes
from backend.media import Media


class Folders:
    def __init__(self, root):
        self.root = root
        self.folder_names_and_paths = {"loras": ([str(root)], {".safetensors", ".pt", ".sft"})}

    def get_filename_list(self, kind):
        assert kind == "loras"
        return [str(path.relative_to(self.root)).replace("/", "\\")
                for path in self.root.rglob("*") if path.is_file()]

    def get_full_path(self, kind, name):
        assert kind == "loras"
        path = self.root / name
        return str(path) if path.is_file() else None


def image(index, fmt="PNG"):
    stream = io.BytesIO()
    Image.new("RGB", (960, 480), (index, 40, 80)).save(stream, fmt)
    return stream.getvalue()


class Storage:
    def setup_storage(self):
        work = tempfile.TemporaryDirectory()
        self.addCleanup(work.cleanup)
        self.root = Path(work.name)
        self.folders = Folders(self.root / "loras")
        self.weight = self.folders.root / "sous-dossier" / "style-test🌙.safetensors"
        self.weight.parent.mkdir(parents=True)
        self.weight.write_bytes(b"test-local")
        self.catalog = Catalog(self.root / "data", self.folders)
        self.media = Media(self.catalog)
        self.key = self.catalog.cards()[0]["id"]


class CatalogTest(Storage, unittest.TestCase):
    def setUp(self):
        self.setup_storage()

    def test_stack_uses_one_snapshot_for_renames_duplicates_and_fallback_paths(self):
        self.weight.rename(self.folders.root / "renamed.pt")
        self.catalog.scan(force=True)
        row = {"id": self.key, "file": "before.pt"}
        fallback = {"id": "0" * 32, "file": "portable.pt"}
        stack = {"rows": [row, fallback, row, dict(row, strength=0), dict(row, enabled=False)]}
        loader, _ = create_nodes(self.catalog)
        with patch.object(self.catalog, "connection", wraps=self.catalog.connection) as connections:
            files = json.loads(loader.IS_CHANGED(stack))
        self.assertEqual(connections.call_count, 1)
        self.assertEqual([name for name, _ in files], ["renamed.pt", "portable.pt", "renamed.pt"])
        self.assertIsNone(files[1][1])

    def test_same_upload_repairs_missing_original_without_losing_metadata(self):
        content = image(27)
        mid = self.media.add(self.key, content)
        self.media.change(self.key, mid, action="caption", value="Keep me")
        self.media.change(self.key, mid, action="cover")
        self.media.file(mid, "original").unlink()
        self.assertEqual(self.media.add(self.key, content), mid)
        self.assertEqual(self.media.file(mid, "original").read_bytes(), content)
        self.assertEqual(self.catalog.get(self.key)["cover"], mid)
        self.assertEqual(self.media.read(self.key, mid)["caption"], "Keep me")
        self.assertEqual(self.media.page(self.key, 0, 15)["total"], 1)
        backup.serialize(self.catalog, self.media, self.root / "repaired.zip")

    def test_incomplete_zip_with_original_still_shows_preview(self):
        mid = self.media.add(self.key, image(33))
        data = backup.snapshot(self.catalog)
        entry = data["loras"][0]["media"][0]
        entry["thumbnail"] = "0" * 64 + ".webp"
        path = self.root / "legacy.zip"
        with ZipFile(path, "w") as archive:
            archive.writestr("catalog.json", json.dumps(data))
            archive.write(self.media.file(mid, "original"), "media/" + entry["original"])
        target = Catalog(self.root / "target", self.folders)
        backup.restore(target, Media(target), path, True)
        self.assertEqual(target.cards()[0]["tile"], mid)
        self.assertEqual(Media(target).file(mid, "thumbnail").read_bytes(), image(33))

    def test_rescan_only_writes_changed_catalog_rows(self):
        for index in range(31):
            (self.folders.root / f"model-{index}.safetensors").write_bytes(b"synthetic")
        self.catalog.scan(force=True)
        changes = []
        open_connection = self.catalog.connection

        @contextmanager
        def count_changes(*args, **kwargs):
            with open_connection(*args, **kwargs) as conn:
                before = conn.total_changes
                yield conn
                changes.append(conn.total_changes - before)

        with patch.object(self.catalog, "connection", count_changes):
            self.catalog.scan(force=True)
            self.weight.write_bytes(b"changed")
            self.catalog.scan(force=True)
            self.weight.unlink()
            self.catalog.scan(force=True)
            self.catalog.scan(force=True)

        self.assertEqual(changes, [0, 1, 1, 0])


    def test_file_metadata_tracks_disk_changes_independently_of_card_edits(self):
        modified = 1_600_000_000
        os.utime(self.weight, (modified, modified))
        self.catalog.scan(force=True)
        self.catalog.edit(self.key, {"display_name": "New card title"})
        reopened = Catalog(self.catalog.directory, self.folders)
        card = reopened.cards()[0]
        self.assertEqual(card["file_size_bytes"], len(b"test-local"))
        self.assertEqual(card["file_modified_ms"], modified * 1000)
        self.assertEqual(card["data"]["display_name"], "New card title")

        self.weight.write_bytes(b"")
        os.utime(self.weight, (modified + 10, modified + 10))
        reopened.scan(force=True)
        card = reopened.get(self.key)
        self.assertEqual(card["file_size_bytes"], 0)
        self.assertEqual(card["file_modified_ms"], (modified + 10) * 1000)

        self.weight.unlink()
        reopened.scan(force=True)
        card = reopened.cards()[0]
        self.assertIsNone(card["file_size_bytes"])
        self.assertIsNone(card["file_modified_ms"])

    def test_rename_then_missing_relink_preserves_local_data_and_hash(self):
        self.catalog.edit(self.key, {"notes": "été\nPrivé", "triggers": ["a\nb"]})
        digest = self.catalog.hash(self.key, lambda: None)
        renamed = self.weight.rename(self.weight.with_name("nouveau.safetensors"))
        self.catalog.scan(force=True)
        self.assertEqual(self.catalog.hash(self.key, lambda: None), digest)
        self.assertEqual(self.catalog.get(self.key)["file"], "sous-dossier/nouveau.safetensors")
        renamed.unlink()
        replacement = self.weight.with_name("remplacement.safetensors")
        replacement.write_bytes(b"new-local")
        card = self.catalog.relink(self.key, "sous-dossier\\remplacement.safetensors")
        self.assertEqual(card["data"]["notes"], "été\nPrivé")
        self.assertEqual(card["data"]["triggers"], ["a\nb"])
        self.assertEqual(replacement.read_bytes(), b"new-local")

    def test_import_ten_images_reorder_cover_replace_and_restart(self):
        ids = [self.media.add(self.key, image(index)) for index in range(10)]
        self.assertEqual(self.media.add(self.key, image(5)), ids[5])
        self.media.change(self.key, ids[3], action="move", value=-1)
        self.media.change(self.key, ids[3], action="cover")
        self.media.change(self.key, ids[3], action="caption", value="Légende 🌙")
        self.media.add(self.key, image(42, "WEBP"), replace=ids[3])
        restarted = Catalog(self.catalog.directory, self.folders)
        media = Media(restarted)
        page = media.page(self.key, 2, 3)
        self.assertEqual(page["total"], 10)
        self.assertEqual(page["cover_index"], 2)
        self.assertEqual([item["id"] for item in page["items"]], [ids[3], ids[2], ids[4]])
        self.assertEqual(restarted.cards()[0]["tile"], ids[3])
        with Image.open(media.file(ids[3], "original")) as original:
            self.assertEqual(original.size, (960, 480))
        media.change(self.key, ids[3], action="remove")
        self.assertIsNone(restarted.get(self.key)["cover"])
        self.assertTrue(self.weight.is_file())
        with self.assertRaises(ValueError):
            media.add(self.key, b"<svg onload='x' />")

    def test_older_pillow_keeps_previews_without_using_the_image_decoder(self):
        samples = [(image(22, fmt), extension) for fmt, extension in (
            ("PNG", "png"), ("JPEG", "jpg"), ("WEBP", "webp"),
        )]
        alpha = io.BytesIO()
        Image.new("RGBA", (8, 8), (16, 32, 64, 128)).save(alpha, "WEBP")
        samples.append((alpha.getvalue(), "webp"))
        lossless = io.BytesIO()
        Image.new("RGB", (8, 8), (16, 32, 64)).save(lossless, "WEBP", lossless=True)
        samples.append((lossless.getvalue(), "webp"))

        oversized = bytearray(samples[0][0])
        oversized[16:20] = (200_000).to_bytes(4, "big")
        with (patch("backend.media.CAN_RENDER_THUMBNAILS", False),
              patch("backend.media.Image.open", side_effect=AssertionError("Decoded on the server"))):
            for content, extension in samples:
                with self.subTest(extension=extension, prefix=content[:16]):
                    mid = self.media.add(self.key, content)
                    original = self.media.file(mid, "original")
                    self.assertEqual(original, self.media.file(mid, "thumbnail"))
                    self.assertEqual(original.suffix, "." + extension)
                    self.assertEqual(original.read_bytes(), content)
                    self.assertEqual(self.media.decode(content, preview_only=True), (None, original.name))
            for invalid in (b"<svg/>", samples[0][0][:-12], samples[1][0][:-2], samples[2][0][:-2], bytes(oversized)):
                with self.assertRaises(ValueError):
                    self.media.add(self.key, invalid)

    def test_zip_roundtrip_and_json_override_precedence(self):
        self.catalog.edit(self.key, {"name": "Nom importé", "favorite": True})
        first = self.media.add(self.key, image(2))
        second = self.media.add(self.key, image(3))
        self.media.change(self.key, first, action="move", value=1)
        self.media.change(self.key, first, action="cover")
        generation = {"prompt": "après minuit 🌙\nforêt", "negative_prompt": "bruit", "settings": '{"seed": 35}'}
        self.media.change(self.key, first, action="generation", value=generation)
        file = "sous-dossier/style-test🌙.safetensors"
        self.catalog.save_preset("Deux LoRA", {"enabled": False, "rows": [
            {"file": file, "id": self.key, "enabled": True, "strength": .7, "triggers": ["été"]},
            {"file": file, "enabled": False, "strength": -1},
        ]})
        archive = self.root / "pack.zip"
        backup.serialize(self.catalog, self.media, archive)
        imported = Catalog(self.root / "target", self.folders)
        imported_id = imported.cards()[0]["id"]
        imported.edit(imported_id, {"name": "Nom prioritaire"})
        media = Media(imported)
        self.assertEqual(backup.restore(imported, media, archive, True), {"loras": 1, "media": 2})
        self.assertEqual(imported.get(imported_id)["data"]["name"], "Nom prioritaire")
        self.assertEqual(imported.get(imported_id)["cover"], first)
        self.assertEqual(media.generation(imported_id, first), generation)
        self.assertEqual(media.generation(imported_id, second), {})
        self.assertEqual([row["id"] for row in media.page(imported_id, 0, 40)["items"]], [second, first])
        self.assertEqual(imported.presets()[0]["stack"]["rows"][0]["id"], imported_id)
        self.assertEqual(backup.restore(imported, media, archive, True)["media"], 0)
        target = Catalog(self.root / "json-data", self.folders)
        result = backup.restore_data(target, Media(target), backup.serialize(self.catalog, self.media))
        self.assertEqual(result, {"loras": 1, "media": 0})

    def test_media_generation_migrates_an_existing_catalog(self):
        legacy = Catalog(self.root / "legacy", self.folders)
        legacy.directory.mkdir()
        with closing(sqlite3.connect(legacy.db)) as conn, conn:
            conn.executescript(SCHEMA)
            conn.execute("INSERT INTO loras(id,path,updated) VALUES ('fiche','a.safetensors','date')")
            conn.execute("INSERT INTO media(id,lora_id,position,source) VALUES ('image','fiche',0,'local')")
        media = Media(legacy)
        self.assertEqual(media.generation("fiche", "image"), {})
        data = {"prompt": "un paysage\nsoirée", "settings": "seed: 100\nsampler: euler"}
        media.change("fiche", "image", action="generation", value=data)
        self.assertTrue(media.page("fiche", 0, 40)["items"][0]["has_generation"])
        self.assertEqual(Media(Catalog(legacy.directory, self.folders)).generation("fiche", "image"), data)

    def test_workflow_stack_full_path_and_validation(self):
        data = {"enabled": False, "rows": [{"file": "sous-dossier\\a.safetensors", "enabled": False,
                                             "strength": -0.75, "triggers": ["🌙\nété"]}]}
        stack = parse_stack(json.dumps(data))
        self.assertEqual(stack["rows"][0]["file"], "sous-dossier/a.safetensors")
        self.assertEqual(stack["rows"][0]["strength"], -0.75)
        self.assertFalse(stack["enabled"] or stack["rows"][0]["enabled"])
        self.assertEqual(stack["rows"][0]["triggers"], ["🌙\nété"])
        for value in ("../a.safetensors", "C:\\a.safetensors", "\\\\share\\a.safetensors", "a:stream.pt"):
            with self.assertRaises(ValueError):
                parse_stack({"rows": [{"file": value}]})

    def test_catalog_indexes_registered_formats_and_accepts_any_base_model(self):
        folder = self.weight.parent
        (folder / "unseen.pt").write_bytes(b"weights fixture")
        (folder / "another.sft").write_bytes(b"weights fixture")
        (folder / "notes.txt").write_text("not a weight file")
        self.catalog.scan(force=True)
        cards = {card["file"]: card for card in self.catalog.cards()}
        for name in ("unseen.pt", "another.sft"):
            self.assertIn(f"sous-dossier/{name}", cards)
        self.assertIsNone(resolve(self.folders, "sous-dossier/notes.txt"))
        self.assertNotIn("sous-dossier/notes.txt", cards)
        new_card = cards["sous-dossier/unseen.pt"]
        self.assertIsNone(new_card["data"]["type"])
        custom_type = "Studio diffusion / v3"
        updated = self.catalog.edit(new_card["id"], {"type": custom_type})
        self.assertEqual(updated["data"]["type"], custom_type)

    def test_independent_text_encoder_strength_round_trips_in_preset(self):
        self.catalog.save_preset("Encoder only", {"rows": [{"file": "text.pt", "strength": 0, "strength_clip": -0.5}]})
        row = self.catalog.presets()[0]["stack"]["rows"][0]
        self.assertEqual((row["strength"], row["strength_clip"]), (0, -0.5))
        for value in (101, "0.5", float("nan"), True):
            with self.assertRaisesRegex(ValueError, "text encoder"):
                parse_stack({"rows": [{"file": "text.pt", "strength_clip": value}]})

    def test_private_prompt_and_strength_are_catalog_data(self):
        prompt = "forêt au crépuscule 🌙\nplan large"
        self.catalog.edit(self.key, {"default_prompt": prompt, "default_negative_prompt": "grain\nflou",
                                     "strength": 0, "category": "Style graphique"})
        card = self.catalog.get(self.key)
        self.assertEqual(card["data"]["default_prompt"], prompt)
        self.assertEqual(card["data"]["strength"], 0)
        index = self.catalog.cards()[0]
        self.assertTrue(index["has_prompt"])
        self.assertNotIn("default_prompt", index["data"])
        target = Catalog(self.root / "target", self.folders)
        backup.restore_data(target, Media(target), backup.serialize(self.catalog, self.media))
        restored = target.get(target.cards()[0]["id"])["data"]
        self.assertEqual(restored["default_prompt"], prompt)
        self.assertEqual(restored["default_negative_prompt"], "grain\nflou")

    def test_presets_keep_categories_and_execution_order(self):
        files = ["a.safetensors", "b.safetensors", "c.safetensors"]
        data = {"layout": {"grouped": True, "collapsed": ["Personnages"]},
                "rows": [{"file": name, "category": group, "strength": strength} for name, group, strength in zip(
                    files, ["Personnages", "Actions", "Personnages"], [0.3, 1.4, -0.25])]}
        self.catalog.save_preset("Catégories", data)
        stack = self.catalog.presets()[0]["stack"]
        self.assertEqual([row["file"] for row in stack["rows"]], files)
        self.assertEqual([row["strength"] for row in stack["rows"]], [0.3, 1.4, -0.25])
        self.assertEqual(stack["rows"][1]["category"], "Actions")
        self.assertEqual(stack["layout"], data["layout"])

    def test_legacy_krea_categories_merge_without_changing_model_metadata(self):
        legacy = {"category": " Krea2 Turbo ", "type": "Krea 2 Turbo", "notes": "User notes"}
        with self.catalog.connection(write=True) as conn:
            conn.execute("UPDATE loras SET user_overrides=? WHERE id=?", (json.dumps(legacy), self.key))
        card = self.catalog.get(self.key)
        canonical = legacy | {"category": "Krea 2"}
        self.assertEqual(card["user_overrides"], canonical)

        old_backup = backup.snapshot(self.catalog)
        old_backup["loras"][0]["user_overrides"] = legacy
        target = Catalog(self.root / "legacy-import", self.folders)
        backup.restore_data(target, Media(target), json.dumps(old_backup).encode())
        imported_id = target.cards()[0]["id"]
        self.assertEqual(target.get(imported_id)["user_overrides"], canonical)
        self.assertEqual(target.edit(imported_id, {"category": "Macro Studio"})["data"]["category"], "Macro Studio")

        stack = parse_stack({"rows": [{"file": "test.pt", "category": "Krea2 Turbo", "strength": 0.6}],
                             "layout": {"grouped": True, "collapsed": ["Krea2 Turbo", "Krea 2", "Macro Studio"]}})
        self.assertEqual(stack["rows"][0]["category"], "Krea 2")
        self.assertEqual(stack["rows"][0]["strength"], 0.6)
        self.assertEqual(stack["layout"]["collapsed"], ["Krea 2", "Macro Studio"])

    def test_multiple_categories_survive_deletion_reopen_and_backup(self):
        self.assertEqual(self.catalog.categories(), ["Artistic", "Characters", "NSFW", "Styles"])
        second_file = self.folders.root / "other.safetensors"
        second_file.write_bytes(b"synthetic second file")
        self.catalog.scan(force=True)
        other = self.catalog.get_by_path(second_file.name)["id"]
        self.catalog.create_category("Empty collection")
        self.catalog.edit(self.key, {"category": "Character", "notes": "Personal note"})
        self.catalog.assign_category([self.key, other], "Styles")
        self.assertEqual(self.catalog.get(self.key)["data"]["categories"], ["Characters", "Styles"])
        self.assertEqual(self.catalog.delete_category("Styles"), {"updated": 1})
        self.assertEqual(self.catalog.get(self.key)["data"]["categories"], ["Characters"])
        self.assertEqual(self.catalog.get(self.key)["data"]["notes"], "Personal note")
        self.assertEqual(self.catalog.get(other)["data"]["categories"], [])
        self.assertNotIn("Styles", Catalog(self.root / "data", self.folders).categories())

        target = Catalog(self.root / "category-import", self.folders)
        archive = self.root / "categories.zip"
        backup.serialize(self.catalog, self.media, archive)
        backup.restore(target, Media(target), archive, True)
        self.assertIn("Empty collection", target.categories())
        self.assertEqual(target.get_by_path("other.safetensors")["data"]["categories"], [])
        self.assertEqual(target.get_by_path(self.catalog.get(self.key)["file"])["data"]["categories"], ["Characters"])

    def test_civitai_association_checks_hosts(self):
        self.assertEqual(association("https://civitai.com/models/71/name?modelVersionId=42"), "model-versions/42")
        self.assertEqual(association("42"), "model-versions/42")
        with self.assertRaises(RemoteError):
            association("https://civitai.com.example.org/models/42")

    def test_legacy_gallery_stays_in_backups_and_prioritizes_cover_and_local_images(self):
        ids = [f"{index:032x}" for index in range(22)]
        with self.catalog.connection(write=True) as conn:
            for media_id in ids:
                self.media.insert(conn, self.key, media_id, "civitai")
        local = self.media.add(self.key, image(17))
        self.media.change(self.key, ids[-1], action="cover")
        visible = self.media.page(self.key, 0, 40)
        self.assertEqual((visible["total"], visible["archived"]), (15, 8))
        self.assertIn(local, [item["id"] for item in visible["items"]])
        self.assertEqual(visible["items"][visible["cover_index"]]["id"], ids[-1])
        self.assertEqual(len(backup.snapshot(self.catalog)["loras"][0]["media"]), 23)


class ServiceTest(Storage, unittest.IsolatedAsyncioTestCase):
    async def asyncSetUp(self):
        self.setup_storage()

    def studio_app(self, catalog):
        routes = web.RouteTableDef()
        register(routes, catalog)
        app = web.Application()
        app.add_routes(routes)
        return app

    async def test_database_failure_returns_actionable_error_without_local_paths(self):
        with patch.object(self.catalog, "cards", side_effect=sqlite3.OperationalError("private/path")):
            async with TestClient(TestServer(self.studio_app(self.catalog))) as client:
                with self.assertLogs("backend.api", level="ERROR"):
                    response = await client.get("/sml-lora/catalog")
                self.assertEqual(response.status, 500)
                message = (await response.json())["error"]
                self.assertIn("catalog", message)
                self.assertNotIn("private/path", message)

    async def test_catalog_views_preserve_search_and_omit_private_details(self):
        self.catalog.edit(self.key, {"notes": "private text", "description": "verbose", "default_prompt": "prompt",
                                     "triggers": ["word"], "tags": ["searchable"], "category": "Artistic",
                                     "strength": 0, "display_name": "Custom"})
        async with TestClient(TestServer(self.studio_app(self.catalog))) as client:
            full = (await (await client.get("/sml-lora/catalog")).json())[0]
            compact = (await (await client.get("/sml-lora/catalog?view=library")).json())[0]
            labels = (await (await client.get("/sml-lora/catalog?view=stack")).json())[0]
            self.assertEqual(full["data"]["notes"], "private text")
            for key in ("notes", "description", "triggers", "default_prompt"):
                self.assertNotIn(key, compact["data"])
            self.assertTrue(compact["has_prompt"])
            self.assertEqual(compact["data"]["tags"], ["searchable"])
            self.assertEqual(compact["data"]["strength"], 0)
            self.assertEqual(labels["data"], {"category": "Artistic", "display_name": "Custom",
                                              "name": self.weight.stem})
            self.weight.unlink()
            response = await client.post("/sml-lora/scan?view=library", headers={"X-SML-Studio": "1"})
            self.assertEqual(await response.json(), [compact | {"present": False, "file_size_bytes": None,
                                                                "file_modified_ms": None}])

    async def test_stop_automatic_lookup_interrupts_worker(self):
        started = threading.Event()
        stopped = threading.Event()
        release = threading.Event()

        def fake_hash(key, check):
            started.set()
            try:
                while not release.wait(0.01):
                    check()
            except asyncio.CancelledError:
                stopped.set()
                raise

        headers = {"X-SML-Studio": "1"}
        with patch.object(self.catalog, "hash", fake_hash):
            async with TestClient(TestServer(self.studio_app(self.catalog))) as client:
                try:
                    await client.post("/sml-lora/civitai/auto", headers=headers, json={})
                    self.assertTrue(await asyncio.to_thread(started.wait, 3))
                    result = await client.delete("/sml-lora/civitai/auto", headers=headers)
                    self.assertFalse((await result.json())["running"])
                    self.assertTrue(await asyncio.to_thread(stopped.wait, 3))
                finally:
                    release.set()

    async def test_batch_category_assignment_preserves_card_edits_and_is_atomic(self):
        extra = self.folders.root / "kr2-other.safetensors"
        extra.write_bytes(b"synthetic-category")
        self.catalog.scan(force=True)
        other = self.catalog.get_by_path(extra.name)["id"]
        self.catalog.edit(self.key, {"notes": "Keep these notes", "category": "Original"})
        headers = {"X-SML-Studio": "1"}
        async with TestClient(TestServer(self.studio_app(self.catalog))) as client:
            route = "/sml-lora/categories/assign"
            failure = await client.post(route, headers=headers,
                                        json={"ids": [self.key, "0" * 32], "category": "Krea2 Turbo"})
            self.assertEqual(failure.status, 404)
            self.assertEqual(self.catalog.get(self.key)["data"]["category"], "Original")
            for expected in (2, 0):
                response = await client.post(route, headers=headers,
                                             json={"ids": [self.key, other, other], "category": " Krea2 Turbo "})
                self.assertEqual(response.status, 200)
                self.assertEqual(await response.json(), {"updated": expected})
            listing = await client.get("/sml-lora/catalog")
            memberships = {card["id"]: card["data"]["categories"] for card in await listing.json()}
            self.assertEqual(memberships, {self.key: ["Original", "Krea 2"], other: ["Krea 2"]})
            change = await client.patch(f"/sml-lora/cards/{self.key}/categories", headers=headers,
                                        json={"add": ["Characters"], "remove": ["Original"]})
            self.assertEqual((await change.json())["data"]["categories"], ["Krea 2", "Characters"])
            deleted = await client.delete("/sml-lora/categories", headers=headers, json={"category": "Krea 2"})
            self.assertEqual(await deleted.json(), {"updated": 1})
            self.assertEqual(self.catalog.get(self.key)["data"]["categories"], ["Characters"])
            self.assertEqual(self.catalog.get(other)["data"]["categories"], [])
            self.assertEqual(self.catalog.get(self.key)["data"]["notes"], "Keep these notes")

    async def test_local_upload_of_cached_civitai_image_has_its_own_slot(self):
        sample = {"id": 80, "url": "https://image.civitai.com/test/sample.png"}
        content = image(1)
        Civitai(self.catalog, self.media).record(self.key, None, [sample], "", "version")
        remote = self.media.page(self.key, 0, 15)["items"][0]
        self.media.cache_remote(self.key, remote["id"], remote["url"], content, False, "image")
        headers = {"X-SML-Studio": "1"}
        route = f"/sml-lora/cards/{self.key}/media"
        async with TestClient(TestServer(self.studio_app(self.catalog))) as client:
            response = await client.post(route, data=content, headers=headers)
            self.assertEqual(response.status, 200)
            local_id = (await response.json())["id"]
            self.assertNotEqual(local_id, remote["id"])
            second_upload = await client.post(route, data=content, headers=headers)
            self.assertEqual((await second_upload.json())["id"], local_id)

            response = await client.patch(f"{route}/{remote['id']}", headers=headers, json={"action": "remove"})
            self.assertEqual(response.status, 200)
            gallery = await (await client.get(route)).json()
            self.assertEqual([(row["id"], row["source"]) for row in gallery["items"]], [(local_id, "local")])
            self.assertEqual(self.media.file(local_id, "original").read_bytes(), content)


    async def test_zip_export_reports_missing_local_original_but_json_still_works(self):
        mid = self.media.add(self.key, image(12))
        original = self.media.file(mid, "original")
        content = original.read_bytes()
        original.unlink()
        async with TestClient(TestServer(self.studio_app(self.catalog))) as client:
            response = await client.get("/sml-lora/backup/zip")
            self.assertEqual(response.status, 400)
            self.assertIn("original from the local gallery is missing", (await response.json())["error"])
            response = await client.get("/sml-lora/backup/json")
            self.assertEqual(response.status, 200)
            self.assertEqual((await response.json())["loras"][0]["media"][0]["id"], mid)
            original.write_bytes(content)
            response = await client.get("/sml-lora/backup/zip")
            self.assertEqual(response.status, 200)
            self.assertGreater(len(await response.read()), len(content))

    async def test_legacy_partial_zip_import_reports_skipped_local_originals(self):
        mid = self.media.add(self.key, image(12))
        self.media.change(self.key, mid, action="caption", value="Legacy archive example")
        # A ZIP produced before the fix could carry the catalog but lack the original.
        payload = io.BytesIO()
        with ZipFile(payload, "w") as archive:
            archive.writestr("catalog.json", backup.serialize(self.catalog, self.media))
        target = Catalog(self.root / "restored-partial", self.folders)
        async with TestClient(TestServer(self.studio_app(target))) as client:
            response = await client.post("/sml-lora/backup/zip", data=payload.getvalue(),
                                         headers={"X-SML-Studio": "1"})
            self.assertEqual(response.status, 200)
            self.assertEqual(await response.json(), {"loras": 1, "media": 0, "missing_local": 1})

    async def test_zip_import_preserves_distinct_entries_sharing_pixels(self):
        headers = {"X-SML-Studio": "1"}
        route = f"/sml-lora/cards/{self.key}/media"
        async with TestClient(TestServer(self.studio_app(self.catalog))) as client:
            first = (await (await client.post(route, data=image(1), headers=headers)).json())["id"]
            second = (await (await client.post(route, data=image(2), headers=headers)).json())["id"]
            response = await client.post(f"{route}?replace={second}", data=image(1), headers=headers)
            self.assertEqual(response.status, 200)
            for mid, label in ((first, "Plan large"), (second, "Autre légende")):
                response = await client.patch(f"{route}/{mid}", headers=headers,
                                              json={"action": "caption", "value": label})
                self.assertEqual(response.status, 200)
            response = await client.patch(f"{route}/{second}", headers=headers, json={"action": "cover"})
            self.assertEqual(response.status, 200)
            response = await client.get("/sml-lora/backup/zip")
            self.assertEqual(response.status, 200)
            archive = await response.read()

        target = Catalog(self.root / "restored", self.folders)
        target_route = f"/sml-lora/cards/{target.cards()[0]['id']}/media"
        async with TestClient(TestServer(self.studio_app(target))) as client:
            for added in (2, 0):
                response = await client.post("/sml-lora/backup/zip", data=archive, headers=headers)
                self.assertEqual(response.status, 200)
                self.assertEqual((await response.json())["media"], added)
                response = await client.get(target_route)
                gallery = await response.json()
                self.assertEqual([(row["id"], row["caption"]) for row in gallery["items"]],
                                 [(first, "Plan large"), (second, "Autre légende")])
                self.assertEqual(gallery["items"][gallery["cover_index"]]["id"], second)

    async def test_zip_merge_gets_missing_caption_and_keeps_destination_edits(self):
        target = Catalog(self.root / "restored", self.folders)
        target_key = target.cards()[0]["id"]
        target_media = Media(target)
        source_id = self.media.add(self.key, image(1))
        self.media.change(self.key, source_id, action="caption", value="Légende sauvegardée")
        dest_id = target_media.add(target_key, image(1))
        other_source_id = self.media.add(self.key, image(2))
        self.media.change(self.key, other_source_id, action="caption", value="Ancienne légende")
        other_dest_id = target_media.add(target_key, image(2))
        target_media.change(target_key, other_dest_id, action="caption", value="Légende modifiée au départ")
        async with TestClient(TestServer(self.studio_app(self.catalog))) as client:
            archive = await (await client.get("/sml-lora/backup/zip")).read()
        async with TestClient(TestServer(self.studio_app(target))) as client:
            response = await client.post("/sml-lora/backup/zip", data=archive, headers={"X-SML-Studio": "1"})
            self.assertEqual(response.status, 200)
            self.assertEqual((await response.json())["media"], 0)
            response = await client.get(f"/sml-lora/cards/{target_key}/media")
            gallery = await response.json()
            self.assertEqual([(row["id"], row["caption"]) for row in gallery["items"]],
                             [(dest_id, "Légende sauvegardée"), (other_dest_id, "Légende modifiée au départ")])

    async def test_zip_merge_does_not_make_removed_remote_example_the_cover(self):
        sample = {"id": 80, "url": "https://image.civitai.com/test/sample.png"}
        Civitai(self.catalog, self.media).record(self.key, None, [sample], "", "version")
        source_id = self.media.page(self.key, 0, 15)["items"][0]["id"]
        self.media.change(self.key, source_id, action="cover")
        target = Catalog(self.root / "restored", self.folders)
        target_media = Media(target)
        target_key = target.cards()[0]["id"]
        Civitai(target, target_media).record(target_key, None, [sample], "", "version")
        dest_id = target_media.page(target_key, 0, 15)["items"][0]["id"]
        target_media.change(target_key, dest_id, action="remove")
        async with TestClient(TestServer(self.studio_app(self.catalog))) as client:
            archive = await (await client.get("/sml-lora/backup/zip")).read()
        async with TestClient(TestServer(self.studio_app(target))) as client:
            response = await client.post("/sml-lora/backup/zip", data=archive, headers={"X-SML-Studio": "1"})
            self.assertEqual(response.status, 200)
            response = await client.get(f"/sml-lora/cards/{target_key}")
            card = await response.json()
            self.assertEqual(card["image_count"], 0)
            self.assertIsNone(card["cover"])

    async def test_automatic_civitai_lookup_skips_private_files_and_caches_no_match(self):
        for name in ("private", "unmatched"):
            (self.folders.root / f"{name}.safetensors").write_bytes(name.encode())
        self.catalog.scan(force=True)
        private = self.catalog.get_by_path("private.safetensors")
        self.catalog.edit(private["id"], {"origin": "Privé"})
        self.catalog.edit(self.key, {"display_name": "My local title"})
        hash_urls = []

        async def fake_json(_service, _session, url):
            if "/by-hash/" in url:
                hash_urls.append(url)
                if url.endswith(hashlib.sha256(b"unmatched").hexdigest()):
                    raise RemoteError("Not found", 404)
                return {"id": 73, "model": {"name": "Remote title"}, "baseModel": "Test family"}
            return {"items": []}

        routes = web.RouteTableDef()
        register(routes, self.catalog)
        app = web.Application()
        app.add_routes(routes)
        headers = {"X-SML-Studio": "1"}
        with patch.object(Civitai, "json", fake_json):
            async with TestClient(TestServer(app)) as client:
                for _ in range(2):
                    await client.post("/sml-lora/civitai/auto", headers=headers, json={"first": self.key})
                    for _ in range(100):
                        response = await client.get("/sml-lora/civitai/auto")
                        if not (await response.json())["running"]:
                            break
                        await asyncio.sleep(0.025)
                    else:
                        self.fail("Automatic lookup did not finish")
        self.assertEqual(len(hash_urls), 2)
        self.assertEqual(hash_urls[0].rsplit("/", 1)[-1], hashlib.sha256(b"test-local").hexdigest())
        self.assertEqual(self.catalog.get(self.key)["data"]["display_name"], "My local title")
        self.assertEqual(self.catalog.get(self.key)["remote_metadata"]["version_id"], "73")
        self.assertEqual(self.catalog.get(private["id"])["remote_metadata"], {})

    async def test_civitai_import_and_preview_cache_stop_at_fifteen(self):
        service = Civitai(self.catalog, self.media)
        self.media.add(self.key, image(17))
        entries = [{"id": index, "url": f"https://image.civitai.com/test/image{index}/a.png"} for index in range(1, 25)]
        self.assertEqual(service.record(self.key, None, entries, "", "version"), 14)
        self.assertEqual(service.record(self.key, None, entries, "", "version"), 0)
        self.assertEqual(len(service.pending(self.key, "thumbnail")), 14)
        self.assertEqual(self.media.page(self.key, 0, 40)["total"], 15)

    async def test_gallery_reports_only_media_that_still_exists_on_disk(self):
        service = Civitai(self.catalog, self.media)
        service.record(self.key, None, [
            {"id": 80, "url": "https://image.civitai.com/test/sample.png"},
        ], "", "version")
        entry = self.media.page(self.key, 0, 15)["items"][0]
        self.media.cache_remote(self.key, entry["id"], entry["url"], image(8), False, "image")
        self.assertTrue(self.media.page(self.key, 0, 15)["items"][0]["cached"])
        row = self.media.read(self.key, entry["id"])
        self.media.path(row["original"]).unlink()
        async with TestClient(TestServer(self.studio_app(self.catalog))) as client:
            response = await client.get(f"/sml-lora/cards/{self.key}/media")
            entry = (await response.json())["items"][0]
            self.assertFalse(entry["cached"])
            self.assertEqual(entry["preview"], self.media.path(row["thumbnail"]).is_file())
            with patch.object(Civitai, "request", return_value=image(8)):
                response = await client.post(f"/sml-lora/cards/{self.key}/media/{entry['id']}/download",
                                             headers={"X-SML-Studio": "1"})
                self.assertEqual(response.status, 200)
            response = await client.get(f"/sml-lora/cards/{self.key}/media")
            self.assertTrue((await response.json())["items"][0]["cached"])

    async def test_video_budget_applies_even_when_the_gallery_is_empty(self):
        service = Civitai(self.catalog, self.media)
        videos = [{"id": i, "type": "video", "url": f"https://image.civitai.com/test/video-{i}.mp4"}
                  for i in range(1, 7)]
        photos = [{"id": i, "url": f"https://image.civitai.com/test/photo-{i}.png"}
                  for i in range(10, 22)]
        service.record(self.key, None, videos + photos, "", "version")
        page = self.media.page(self.key, 0, 15)
        self.assertEqual(page["total"], 15)
        self.assertEqual(sum(row["kind"] == "video" for row in page["items"]), 3)

    async def test_civitai_video_refresh_of_full_gallery_and_lazy_playback(self):
        service = Civitai(self.catalog, self.media)
        photos = [{"id": index, "url": f"https://image.civitai.com/test/photo{index}/a.png"}
                  for index in range(1, 16)]
        service.record(self.key, {"version_id": "42"}, photos, "", "version")
        cover = self.media.page(self.key, 0, 15)["items"][14]["id"]
        self.media.change(self.key, cover, action="cover")
        clip = {"id": 80, "type": "video", "url": "https://image.civitai.com/test/clip/original=true/sample.jpeg",
                "meta": {"prompt": "A video prompt", "seed": 80}}
        mp4 = b"\x00\x00\x00\x10ftypisom\x00\x00\x00\x00"
        fetched = []

        async def remote_json(_service, _session, url):
            if url.endswith("model-versions/42"):
                return {"id": 42}
            self.assertIn("type=video", url)
            return {"items": [clip]}

        async def remote_media(_service, _session, url, **kwargs):
            fetched.append(url)
            if url.endswith(".mp4"):
                self.assertIn("transcode=true", url)
                return mp4
            if "/clip/" in url:
                self.assertIn("anim=false,transcode=true", url)
            return image(24)

        routes = web.RouteTableDef()
        register(routes, self.catalog)
        app = web.Application()
        app.add_routes(routes)
        with patch.object(Civitai, "json", remote_json), patch.object(Civitai, "request", remote_media):
            await service.sync(Job(self.key), self.key, "refresh", None, False)
            page = self.media.page(self.key, 0, 15)
            self.assertEqual((page["total"], page["archived"]), (15, 1))
            self.assertEqual(page["items"][page["cover_index"]]["id"], cover)
            video, = [entry for entry in page["items"] if entry["kind"] == "video"]
            self.assertTrue(video["preview"])
            self.assertFalse(video["cached"])
            self.assertFalse(any(url.endswith(".mp4") for url in fetched))
            media_id = video["id"]
            async with TestClient(TestServer(app)) as client:
                response = await client.post(f"/sml-lora/cards/{self.key}/media/{media_id}/download",
                                             headers={"X-SML-Studio": "1"})
                self.assertEqual(response.status, 200)
                response = await client.get(f"/sml-lora/images/{media_id}/original", headers={"Range": "bytes=4-7"})
                self.assertEqual((response.status, response.content_type, await response.read()),
                                 (206, "video/mp4", b"ftyp"))
                response = await client.get(f"/sml-lora/images/{media_id}/thumbnail")
                self.assertEqual(response.status, 200)
                self.assertTrue(response.content_type.startswith("image/"))

        archive = self.root / "video.zip"
        backup.serialize(self.catalog, self.media, archive)
        restored = Catalog(self.root / "restored", self.folders)
        restored_media = Media(restored)
        backup.restore(restored, restored_media, archive, True)
        restored_key = restored.get_by_path(self.catalog.get(self.key)["file"])["id"]
        self.assertEqual(restored_media.generation(restored_key, media_id)["prompt"], "A video prompt")
        self.assertEqual(restored_media.file(media_id, "original").read_bytes(), mp4)
        self.assertTrue(self.media.store_video(b"\x1a\x45\xdf\xa3\x87\x42\x82\x84webm").endswith(".webm"))
        with self.assertRaisesRegex(ValueError, "valid MP4 or WebM"):
            self.media.store_video(b"<html>not a video</html>")

    async def test_paginated_civitai_dedup_local_precedence_and_lazy_hd(self):
        self.catalog.edit(self.key, {"triggers": ["déjà\nà moi"], "name": "Privé 🌙"})
        self.media.add(self.key, image(99))
        civitai = Civitai(self.catalog, self.media)
        calls = []

        def entry(index):
            return {"id": index, "url": f"https://image.civitai.com/account/asset{index}/original=true/a.png",
                    "meta": {"prompt": f"Un exemple {index}", "negativePrompt": "grain", "seed": index}}

        async def remote_json(session, url):
            calls.append(url)
            if url.endswith("model-versions/42"):
                return {"id": 42, "modelId": 3, "baseModel": "New Base Model", "trainedWords": ["remote"], "images": [entry(1)]}
            if url.endswith("models/3"):
                return {"name": "Model", "creator": {"username": "Auteur"}}
            if "modelId=3" in url:
                return {"items": [entry(5)]}
            if "cursor=next" in url:
                return {"items": [entry(3), entry(4)]}
            return {"items": [entry(1), entry(2)], "metadata": {"nextCursor": "next"}}

        async def remote_image(session, url, **kwargs):
            calls.append(url)
            return image(int(url.split("/asset")[1].split("/")[0]))

        with patch.object(civitai, "json", remote_json), patch.object(civitai, "request", remote_image):
            await civitai.sync(Job(self.key), self.key, "url", "42", True)
            self.assertEqual(self.catalog.get(self.key)["data"]["type"], "New Base Model")
            page = self.media.page(self.key, 0, 100)
            self.assertEqual(page["total"], 6)
            self.assertEqual([(r["cached"], r["preview"]) for r in page["items"][1:]], [(False, True)] * 5)
            self.assertTrue(any("cursor=next" in url for url in calls))
            self.assertTrue(any("withMeta=true" in url for url in calls))
            self.assertFalse(any("original=true" in url for url in calls))
            self.assertEqual(page["items"][-1]["scope"], "extended")
            example = page["items"][-1]["id"]
            original = self.media.generation(self.key, example)
            self.assertEqual(original["prompt"], "Un exemple 5")
            self.assertEqual(original["negative_prompt"], "grain")
            self.media.change(self.key, example, action="generation", value={"prompt": "Prompt modifié"})
            await civitai.offline(Job(self.key), self.key)
            self.assertTrue(all(row["cached"] for row in self.media.page(self.key, 0, 100)["items"]))
            removed = page["items"][1]["id"]
            self.media.change(self.key, removed, action="remove")
            await civitai.sync(Job(self.key), self.key, "refresh", None, True)
            self.assertEqual(self.media.page(self.key, 0, 100)["total"], 5)
            self.assertEqual(self.media.generation(self.key, example), original | {"prompt": "Prompt modifié"})
        card = self.catalog.get(self.key)
        self.assertEqual(card["data"]["triggers"], ["déjà\nà moi"])
        self.assertEqual(card["data"]["origin"], "Hybride")
        self.assertEqual(card["remote_metadata"]["triggers"], ["remote"])

    async def test_civitai_token_is_sent_only_to_the_canonical_api(self):
        civitai = Civitai(self.catalog, self.media)
        session = MagicMock()
        redirected = MagicMock(status=302, headers={"Location": "https://www.civitai.com/api/v1/images"})
        response = MagicMock(status=200)

        async def chunks(_size):
            yield b"{}"

        response.content.iter_chunked.side_effect = chunks
        session.get.return_value.__aenter__.side_effect = [redirected, response, response]
        with patch.dict("os.environ", {"SML_CIVITAI_API_TOKEN": "test-token"}):
            await civitai.request(session, "https://civitai.com/api/v1/images", api=True)
            await civitai.request(session, "https://image.civitai.com/test.png")

        self.assertEqual([call.kwargs["headers"] for call in session.get.call_args_list],
                         [{"Authorization": "Bearer test-token"}, {}, {}])
        self.assertTrue(all(call.kwargs["allow_redirects"] is False for call in session.get.call_args_list))

    async def test_civitai_rejects_invalid_api_redirects_before_contact(self):
        civitai = Civitai(self.catalog, self.media)
        for location in ("https://example.org/api/v1/images", "https://@civitai.com/api/v1/images",
                         "/api/v1/%2e%2e/account"):
            with self.subTest(location=location):
                session = MagicMock()
                session.get.return_value.__aenter__.return_value = MagicMock(
                    status=302, headers={"Location": location})
                with self.assertRaises(RemoteError):
                    await civitai.request(session, "https://civitai.com/api/v1/images", api=True)
                self.assertEqual(session.get.call_count, 1)

    async def test_private_reads_and_local_edits_make_no_external_requests(self):
        routes = web.RouteTableDef()
        register(routes, self.catalog)
        app = web.Application()
        app.add_routes(routes)
        with patch.object(Civitai, "session", side_effect=AssertionError("Unexpected network")) as session:
            async with TestClient(TestServer(app)) as client:
                route = f"/sml-lora/cards/{self.key}"
                headers = {"X-SML-Studio": "1"}
                response = await client.get(route)
                self.assertEqual((await response.json())["data"]["origin"], "Privé")
                response = await client.patch(route, json={"category": "Privé"})
                self.assertEqual(response.status, 403)
                response = await client.patch(route, json={"category": "Personnel"}, headers=headers)
                self.assertEqual(response.status, 200)
                response = await client.post(route + "/media", data=image(17), headers=headers)
                self.assertEqual(response.status, 200)
                mid = (await response.json())["id"]
                response = await client.get(f"/sml-lora/images/{mid}/original")
                self.assertEqual(response.headers["Content-Type"], "image/png")
                self.assertEqual(response.headers["X-Content-Type-Options"], "nosniff")
                self.assertEqual(await response.read(), image(17))
                response = await client.get(route + "/media")
                self.assertEqual((await response.json())["total"], 1)
                data = {"prompt": "portrait\nété", "settings": '{"seed": 123}'}
                response = await client.patch(route + f"/media/{mid}", json={"action": "generation", "value": data}, headers=headers)
                self.assertEqual(response.status, 200)
                response = await client.get(route + f"/media/{mid}/generation")
                self.assertEqual(await response.json(), data)
                response = await client.get(route, headers={"Origin": "https://example.com"})
                self.assertEqual(response.status, 403)
            session.assert_not_called()
