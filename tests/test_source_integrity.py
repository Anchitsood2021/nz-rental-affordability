"""Ensure a changed or unsafe source package cannot be accepted silently."""
import hashlib
import json
import zipfile

import pytest

from src import ingest


def prepare(tmp_path, monkeypatch, filename="sample.csv"):
    (tmp_path / "config").mkdir()
    (tmp_path / "data").mkdir()
    data = b"a,b\n1,2\n"
    (tmp_path / "config/sources.json").write_text(json.dumps([{"file": filename, "sha256": hashlib.sha256(data).hexdigest()}]))
    with zipfile.ZipFile(tmp_path / "data/source_snapshot.zip", "w") as archive:
        archive.writestr(filename, data)
    monkeypatch.setattr(ingest, "ROOT", tmp_path)


def test_restore_verifies_and_rejects_modified_payload(tmp_path, monkeypatch):
    prepare(tmp_path, monkeypatch)
    ingest.restore_sources()
    (tmp_path / "data/raw/sample.csv").write_text("changed")
    with pytest.raises(ValueError, match="hash mismatch"):
        ingest.restore_sources()


def test_unsafe_archive_name_is_rejected(tmp_path, monkeypatch):
    prepare(tmp_path, monkeypatch, "../escape.csv")
    with pytest.raises(ValueError, match="Unsafe manifest path"):
        ingest.restore_sources()
