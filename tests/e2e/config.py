"""Centralized configuration and injectable Google Drive backend for E2E tests."""

from __future__ import annotations

import json
import os
import subprocess
from dataclasses import dataclass
from pathlib import Path
from typing import Optional


DEFAULT_ROOT = Path("/home/antigravity/f1-channel-factory")
DEFAULT_GDRIVE_BIN = "/opt/antigravity/bin/gdrive"
DEFAULT_DRIVE_FOLDER = "YouTube_F1_Factory"
FOLDER_MIME = "application/vnd.google-apps.folder"


@dataclass(frozen=True)
class DriveItem:
    """Normalized representation of a Google Drive file or folder."""

    id: str
    name: str
    mime_type: str
    size_bytes: int
    modified_time: str = ""

    @property
    def is_folder(self) -> bool:
        return self.mime_type == FOLDER_MIME


class DriveBackend:
    """Abstract interface for querying mirrored Drive artifacts."""

    def find_folder(self, name: str) -> Optional[DriveItem]:
        raise NotImplementedError

    def list_recursive(self, folder_id: str) -> dict[str, DriveItem]:
        raise NotImplementedError


class LiveGDriveBackend(DriveBackend):
    """Queries live Google Drive via /opt/antigravity/bin/gdrive."""

    def __init__(self, gdrive_bin: str = DEFAULT_GDRIVE_BIN, timeout_sec: int = 60) -> None:
        self.gdrive_bin = gdrive_bin
        self.timeout_sec = timeout_sec

    def _run_json(self, args: list[str]) -> list[dict]:
        cmd = [self.gdrive_bin, *args]
        proc = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            timeout=self.timeout_sec,
            check=False,
        )
        if proc.returncode != 0:
            raise RuntimeError(
                f"gdrive CLI failed (rc={proc.returncode}): {' '.join(cmd)}\n"
                f"stdout={proc.stdout.strip()}\nstderr={proc.stderr.strip()}"
            )
        raw = proc.stdout.strip()
        if not raw:
            return []
        data = json.loads(raw)
        if not isinstance(data, list):
            raise RuntimeError(f"Unexpected gdrive JSON output (expected list): {type(data)}")
        return data

    def find_folder(self, name: str) -> Optional[DriveItem]:
        items = self._run_json(
            ["readonly", "search", "--name-exact", name, "--type", "folder", "--json"]
        )
        for item in items:
            if item.get("name") == name and item.get("mimeType") == FOLDER_MIME:
                return DriveItem(
                    id=str(item.get("id", "")),
                    name=str(item.get("name", "")),
                    mime_type=str(item.get("mimeType", "")),
                    size_bytes=int(item.get("size", 0) or 0),
                    modified_time=str(item.get("modifiedTime", "")),
                )
        return None

    def list_recursive(self, folder_id: str) -> dict[str, DriveItem]:
        result: dict[str, DriveItem] = {}

        def _walk(fid: str, prefix: str) -> None:
            entries = self._run_json(["readonly", "ls", fid, "--max", "0", "--json"])
            for entry in entries:
                name = str(entry.get("name", ""))
                mime = str(entry.get("mimeType", ""))
                rel = f"{prefix}/{name}" if prefix else name
                item = DriveItem(
                    id=str(entry.get("id", "")),
                    name=name,
                    mime_type=mime,
                    size_bytes=int(entry.get("size", 0) or 0),
                    modified_time=str(entry.get("modifiedTime", "")),
                )
                result[rel] = item
                if item.is_folder and item.id:
                    _walk(item.id, rel)

        _walk(folder_id, "")
        return result


class MockDriveBackend(DriveBackend):
    """In-memory / JSON-file Drive backend used for --self-test and offline fixtures."""

    def __init__(self, manifest_path: Path) -> None:
        self.manifest_path = Path(manifest_path)
        if not self.manifest_path.is_file():
            raise FileNotFoundError(f"Mock Drive manifest not found: {self.manifest_path}")
        self._data = json.loads(self.manifest_path.read_text(encoding="utf-8"))

    def find_folder(self, name: str) -> Optional[DriveItem]:
        root = self._data.get("root")
        if not isinstance(root, dict):
            return None
        if root.get("name") != name:
            return None
        return DriveItem(
            id=str(root.get("id", "")),
            name=str(root.get("name", "")),
            mime_type=str(root.get("mimeType", FOLDER_MIME)),
            size_bytes=int(root.get("size", 0) or 0),
            modified_time=str(root.get("modifiedTime", "")),
        )

    def list_recursive(self, folder_id: str) -> dict[str, DriveItem]:
        root = self._data.get("root", {})
        if str(root.get("id", "")) != folder_id:
            return {}
        files = self._data.get("files", {})
        result: dict[str, DriveItem] = {}
        for rel_path, meta in files.items():
            if not isinstance(meta, dict):
                continue
            result[str(rel_path)] = DriveItem(
                id=str(meta.get("id", "")),
                name=str(meta.get("name", Path(rel_path).name)),
                mime_type=str(meta.get("mimeType", "application/octet-stream")),
                size_bytes=int(meta.get("size", 0) or 0),
                modified_time=str(meta.get("modifiedTime", "")),
            )
        return result


@dataclass
class E2EConfig:
    """Runtime configuration shared across all Tier 1–4 unittest modules."""

    root: Path = DEFAULT_ROOT
    skip_drive: bool = False
    mock_drive_json: Optional[Path] = None
    drive_folder_name: str = DEFAULT_DRIVE_FOLDER
    gdrive_bin: str = DEFAULT_GDRIVE_BIN

    @classmethod
    def from_env(cls) -> "E2EConfig":
        root_env = os.environ.get("E2E_ROOT")
        skip_env = os.environ.get("E2E_SKIP_DRIVE", "").strip().lower()
        mock_env = os.environ.get("E2E_MOCK_DRIVE_JSON", "").strip()
        folder_env = os.environ.get("E2E_DRIVE_FOLDER", DEFAULT_DRIVE_FOLDER).strip()
        gdrive_env = os.environ.get("E2E_GDRIVE_BIN", DEFAULT_GDRIVE_BIN).strip()
        return cls(
            root=Path(root_env) if root_env else DEFAULT_ROOT,
            skip_drive=skip_env in {"1", "true", "yes"},
            mock_drive_json=Path(mock_env) if mock_env else None,
            drive_folder_name=folder_env or DEFAULT_DRIVE_FOLDER,
            gdrive_bin=gdrive_env or DEFAULT_GDRIVE_BIN,
        )

    def get_drive_backend(self) -> DriveBackend:
        if self.mock_drive_json is not None:
            return MockDriveBackend(self.mock_drive_json)
        return LiveGDriveBackend(gdrive_bin=self.gdrive_bin)


_ACTIVE_CONFIG: Optional[E2EConfig] = None


def get_config() -> E2EConfig:
    """Return active E2EConfig, initializing from environment if unset."""
    global _ACTIVE_CONFIG
    if _ACTIVE_CONFIG is None:
        _ACTIVE_CONFIG = E2EConfig.from_env()
    return _ACTIVE_CONFIG


def set_config(cfg: E2EConfig) -> None:
    """Override active E2EConfig (used by run_e2e.py and self_test.py)."""
    global _ACTIVE_CONFIG
    _ACTIVE_CONFIG = cfg


def reset_config() -> None:
    """Reset active E2EConfig so next get_config() reads env vars."""
    global _ACTIVE_CONFIG
    _ACTIVE_CONFIG = None
