from __future__ import annotations

import sys
from pathlib import Path

from PySide6.QtWidgets import QApplication

from core.app_registry import AppRegistry
from core.config import ConfigManager
from core.launcher import Launcher
from gui.main_window import MainWindow


def build_application() -> QApplication:
    app = QApplication(sys.argv)
    app.setApplicationName("PortableHub")
    app.setOrganizationName("PortableHub")
    app.setStyle("Fusion")
    return app


def project_root() -> Path:
    if getattr(sys, "frozen", False):
        return Path(sys.executable).resolve().parent
    return Path(__file__).resolve().parent


def main() -> int:
    config_manager = ConfigManager(project_root())
    app_registry = AppRegistry(config_manager)
    launcher = Launcher()

    app = build_application()
    window = MainWindow(
        config_manager=config_manager,
        app_registry=app_registry,
        launcher=launcher,
    )
    window.show()
    return app.exec()


if __name__ == "__main__":
    raise SystemExit(main())
