from __future__ import annotations

import json
import re
from pathlib import Path

from core.config import ConfigManager
from models.app_entry import AppEntry


class AppRegistry:
    DEFAULT_CATEGORY = "未分类"

    def __init__(self, config_manager: ConfigManager) -> None:
        self.config_manager = config_manager

    def list_apps(self) -> list[AppEntry]:
        apps = self.list_all()
        if self.config_manager.show_only_existing:
            apps = [app for app in apps if Path(app.exe_path).exists()]
        return sorted(apps, key=lambda app: (not app.favorite, app.name.lower()))

    def list_all(self) -> list[AppEntry]:
        payload = self._load()
        return [AppEntry.from_dict(item) for item in payload.get("apps", [])]

    def categories(self) -> list[str]:
        categories = sorted({app.category for app in self.list_apps() if app.category})
        return ["全部", "收藏", *categories]

    def save_app(self, app: AppEntry) -> AppEntry:
        normalized = app.with_defaults()
        self._validate(normalized)

        payload = self._load()
        apps = [AppEntry.from_dict(item) for item in payload.get("apps", [])]
        existing_ids = {item.id for item in apps if item.id != normalized.id}
        if not normalized.id:
            normalized = normalized.copy_with(id=self._unique_id(normalized.name, existing_ids))

        replaced = False
        updated_apps: list[AppEntry] = []
        for item in apps:
            if item.id == normalized.id:
                updated_apps.append(normalized)
                replaced = True
            else:
                updated_apps.append(item)
        if not replaced:
            updated_apps.append(normalized)

        self._save(updated_apps)
        return normalized

    def delete_app(self, app_id: str) -> None:
        apps = [app for app in self.list_all() if app.id != app_id]
        self._save(apps)

    def get_app(self, app_id: str) -> AppEntry | None:
        for app in self.list_all():
            if app.id == app_id:
                return app
        return None

    def toggle_favorite(self, app_id: str, favorite: bool) -> None:
        app = self.get_app(app_id)
        if app is None:
            raise KeyError(f"App '{app_id}' not found.")
        self.save_app(app.copy_with(favorite=favorite))

    def filter_apps(self, *, query: str = "", category: str = "全部") -> list[AppEntry]:
        normalized_query = query.strip().lower()
        apps = self.list_apps()
        if category == "收藏":
            apps = [app for app in apps if app.favorite]
        elif category != "全部":
            apps = [app for app in apps if app.category == category]

        if normalized_query:
            apps = [app for app in apps if app.matches(normalized_query)]
        return apps

    def _validate(self, app: AppEntry) -> None:
        if not app.name:
            raise ValueError("名称不能为空。")
        if not app.exe_path:
            raise ValueError("EXE 路径不能为空。")

        path = Path(app.exe_path)
        if path.suffix.lower() != ".exe":
            raise ValueError("仅支持 .exe 文件。")
        if not path.exists():
            raise FileNotFoundError("EXE 文件不存在。")

    def _load(self) -> dict:
        with self.config_manager.apps_db_path.open("r", encoding="utf-8") as handle:
            return json.load(handle)

    def _save(self, apps: list[AppEntry]) -> None:
        payload = {"apps": [app.to_dict() for app in sorted(apps, key=lambda item: item.name.lower())]}
        with self.config_manager.apps_db_path.open("w", encoding="utf-8") as handle:
            json.dump(payload, handle, ensure_ascii=False, indent=2)

    def _unique_id(self, name: str, existing_ids: set[str]) -> str:
        base = re.sub(r"[^a-zA-Z0-9]+", "-", name).strip("-").lower() or "app"
        if base not in existing_ids:
            return base
        index = 2
        while f"{base}-{index}" in existing_ids:
            index += 1
        return f"{base}-{index}"
