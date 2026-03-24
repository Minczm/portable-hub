from __future__ import annotations

import json
from copy import deepcopy
from pathlib import Path
from typing import Any


class ConfigManager:
    def __init__(self, project_root: Path) -> None:
        self.project_root = project_root
        self.data_dir = self.project_root / "data"
        self.config_path = self.data_dir / "config.json"
        self.apps_db_path = self.data_dir / "apps.json"
        self.icons_dir = self.data_dir / "icons"
        self._config = self._load_or_create()
        self.ensure_runtime_dirs()
        self._ensure_apps_database()

    def default_config(self) -> dict[str, Any]:
        return {
            "theme": "system",
            "library_dirs": [],
            "show_only_existing": True,
        }

    def ensure_runtime_dirs(self) -> None:
        self.data_dir.mkdir(parents=True, exist_ok=True)
        self.icons_dir.mkdir(parents=True, exist_ok=True)

    def _load_or_create(self) -> dict[str, Any]:
        self.data_dir.mkdir(parents=True, exist_ok=True)
        if not self.config_path.exists():
            config = self.default_config()
            self._write_json(self.config_path, config)
            return config

        with self.config_path.open("r", encoding="utf-8") as handle:
            config = json.load(handle)

        merged = self.default_config()
        merged.update(config)
        self._write_json(self.config_path, merged)
        return merged

    def _ensure_apps_database(self) -> None:
        if not self.apps_db_path.exists():
            self._write_json(self.apps_db_path, {"apps": []})

    def _write_json(self, path: Path, payload: dict[str, Any]) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("w", encoding="utf-8") as handle:
            json.dump(payload, handle, ensure_ascii=False, indent=2)

    def save(self) -> None:
        self._write_json(self.config_path, self._config)

    def as_dict(self) -> dict[str, Any]:
        return deepcopy(self._config)

    @property
    def theme(self) -> str:
        return str(self._config.get("theme", "system"))

    @property
    def library_dirs(self) -> list[str]:
        return list(self._config.get("library_dirs", []))

    @property
    def show_only_existing(self) -> bool:
        return bool(self._config.get("show_only_existing", True))

    def update_settings(self, *, library_dirs: list[str], theme: str, show_only_existing: bool) -> None:
        self._config["library_dirs"] = library_dirs
        self._config["theme"] = theme
        self._config["show_only_existing"] = show_only_existing
        self.save()
