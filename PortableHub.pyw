"""PortableHub 启动器 — 双击此文件即可运行（无控制台窗口）"""
import sys
from pathlib import Path

# 确保项目根目录在 sys.path 中
sys.path.insert(0, str(Path(__file__).resolve().parent))

from main import main

raise SystemExit(main())
