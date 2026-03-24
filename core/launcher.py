from __future__ import annotations

import os
import shlex
import subprocess
from pathlib import Path

from models.app_entry import AppEntry


class Launcher:
    def launch(self, app: AppEntry) -> None:
        path = Path(app.exe_path)
        if not path.exists():
            raise FileNotFoundError(f"EXE 文件不存在: {path}")
        if path.suffix.lower() != ".exe":
            raise ValueError("仅支持启动 .exe 文件。")

        working_dir = app.working_dir or str(path.parent)
        tokens = [str(path)]
        if app.args.strip():
            tokens.extend(shlex.split(app.args, posix=False))

        subprocess.Popen(tokens, cwd=working_dir, shell=False)

    def open_containing_folder(self, app: AppEntry) -> None:
        path = Path(app.exe_path)
        if not path.exists():
            raise FileNotFoundError(f"EXE 文件不存在: {path}")
        os.startfile(str(path.parent))
