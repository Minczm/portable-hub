from __future__ import annotations

from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import QFrame, QHBoxLayout, QLabel, QPushButton, QTextBrowser, QVBoxLayout, QWidget

from models.app_entry import AppEntry


class DetailPanel(QFrame):
    launch_requested = Signal(str)
    edit_requested = Signal(str)
    delete_requested = Signal(str)
    open_folder_requested = Signal(str)
    favorite_toggled = Signal(str, bool)

    def __init__(self, parent=None) -> None:
        super().__init__(parent)
        self._app: AppEntry | None = None
        self.setObjectName("DetailPanel")
        self._build_ui()
        self.set_app(None)

    def _build_ui(self) -> None:
        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 24, 24, 24)
        layout.setSpacing(16)

        title_row = QHBoxLayout()
        self.title_label = QLabel("未选择应用")
        self.title_label.setObjectName("PanelTitle")
        title_row.addWidget(self.title_label)
        title_row.addStretch(1)
        self.favorite_button = QPushButton("收藏")
        self.favorite_button.setObjectName("FavoriteAction")
        self.favorite_button.clicked.connect(self._toggle_favorite)
        title_row.addWidget(self.favorite_button)
        layout.addLayout(title_row)

        self.category_label = QLabel("")
        self.category_label.setObjectName("PanelCategory")
        layout.addWidget(self.category_label)

        self.summary_label = QLabel("")
        self.summary_label.setWordWrap(True)
        self.summary_label.setObjectName("PanelSummary")
        layout.addWidget(self.summary_label)

        # 元数据展示区域
        self.meta_container = QFrame()
        self.meta_container.setObjectName("MetaContainer")
        meta_layout = QVBoxLayout(self.meta_container)
        meta_layout.setContentsMargins(12, 12, 12, 12)
        meta_layout.setSpacing(10)
        
        self.exe_path_label = QLabel("")
        self.exe_path_label.setWordWrap(True)
        self.working_dir_label = QLabel("")
        self.working_dir_label.setWordWrap(True)
        self.args_label = QLabel("")
        self.args_label.setWordWrap(True)
        self.tags_label = QLabel("")
        self.tags_label.setWordWrap(True)
        
        for label in [self.exe_path_label, self.working_dir_label, self.args_label, self.tags_label]:
            label.setObjectName("PanelMeta")
            label.setTextInteractionFlags(Qt.TextSelectableByMouse)
            meta_layout.addWidget(label)
        layout.addWidget(self.meta_container)

        description_title = QLabel("详细介绍")
        description_title.setObjectName("PanelSectionTitle")
        layout.addWidget(description_title)

        self.description_view = QTextBrowser()
        self.description_view.setOpenExternalLinks(True)
        self.description_view.setObjectName("DescriptionBrowser")
        layout.addWidget(self.description_view, stretch=1)

        actions = QHBoxLayout()
        actions.setSpacing(10)
        self.launch_button = QPushButton("启动应用")
        self.launch_button.setProperty("variant", "primary")
        self.launch_button.setFixedHeight(42)
        self.launch_button.clicked.connect(self._launch)
        actions.addWidget(self.launch_button, stretch=2)

        self.edit_button = QPushButton("编辑")
        self.edit_button.setFixedHeight(42)
        self.edit_button.clicked.connect(self._edit)
        actions.addWidget(self.edit_button, stretch=1)

        self.folder_button = QPushButton("浏览目录")
        self.folder_button.setFixedHeight(42)
        self.folder_button.clicked.connect(self._open_folder)
        actions.addWidget(self.folder_button, stretch=1)

        self.delete_button = QPushButton("删除")
        self.delete_button.setProperty("variant", "danger")
        self.delete_button.setFixedHeight(42)
        self.delete_button.clicked.connect(self._delete)
        actions.addWidget(self.delete_button, stretch=1)
        layout.addLayout(actions)

        self.setStyleSheet(
            """
            #DetailPanel {
                background: #fbf6ec;
                border-left: 1px solid #dbc8a7;
            }
            #PanelTitle {
                font-size: 24px;
                font-weight: 800;
                color: #1a2a2d;
            }
            #PanelCategory {
                color: #8a6f3a;
                font-weight: 700;
                font-size: 13px;
                text-transform: uppercase;
                letter-spacing: 1px;
            }
            #PanelSummary {
                color: #444;
                font-size: 15px;
                line-height: 1.4;
                border-left: 3px solid #d3a042;
                padding-left: 12px;
                margin: 4px 0;
            }
            #MetaContainer {
                background: rgba(255, 255, 255, 0.4);
                border: 1px solid #e3d1b8;
                border-radius: 12px;
            }
            #PanelMeta {
                color: #5d5345;
                font-size: 13px;
                font-family: 'Segoe UI', system-ui;
            }
            #PanelSectionTitle {
                font-size: 15px;
                font-weight: 700;
                color: #2a3133;
                margin-top: 8px;
            }
            #DescriptionBrowser {
                background: white;
                border: 1px solid #ddcfb7;
                border-radius: 16px;
                padding: 12px;
                color: #333;
                font-size: 14px;
                line-height: 1.6;
            }
            QPushButton[variant="primary"] {
                background: #1f5b68;
                color: white;
                font-weight: bold;
            }
            QPushButton[variant="danger"] {
                background: #fdf2f1;
                color: #b33939;
                border: 1px solid #f5c6cb;
            }
            QPushButton[variant="danger"]:hover {
                background: #b33939;
                color: white;
            }
            QPushButton {
                background: #ead8bd;
                color: #2b2b2b;
                border: none;
                border-radius: 10px;
                padding: 6px 12px;
                font-size: 13px;
            }
            #FavoriteAction {
                background: #f2e3c9;
                color: #8a6f3a;
                border: 1px solid #d3a042;
            }
            """
        )


    def set_app(self, app: AppEntry | None) -> None:
        self._app = app
        has_app = app is not None
        for button in [
            self.favorite_button,
            self.launch_button,
            self.edit_button,
            self.folder_button,
            self.delete_button,
        ]:
            button.setEnabled(has_app)

        if app is None:
            self.title_label.setText("未选择应用")
            self.category_label.setText("从左侧卡片中选择一个应用查看详情")
            self.summary_label.setText("这里会显示应用的简介、路径、参数和详细介绍。")
            self.exe_path_label.clear()
            self.working_dir_label.clear()
            self.args_label.clear()
            self.tags_label.clear()
            self.description_view.setPlainText("当前没有选中的应用。")
            self.favorite_button.setText("收藏")
            return

        self.title_label.setText(app.name)
        self.category_label.setText(f"分类：{app.category}    状态：{'已收藏' if app.favorite else '普通'}")
        self.summary_label.setText(app.summary or "暂无简介")
        self.exe_path_label.setText(f"<b>EXE 路径：</b>{app.exe_path}")
        self.working_dir_label.setText(f"<b>工作目录：</b>{app.working_dir or '跟随 EXE 所在目录'}")
        self.args_label.setText(f"<b>启动参数：</b>{app.args or '无'}")
        self.tags_label.setText(f"<b>标签：</b>{', '.join(app.tags) if app.tags else '无'}")
        
        # 使用 PySide6 原生的 Markdown 支持
        self.description_view.setMarkdown(app.description or "*暂无详细介绍。*")
        self.favorite_button.setText("取消收藏" if app.favorite else "收藏")

    def _launch(self) -> None:
        if self._app is not None:
            self.launch_requested.emit(self._app.id)

    def _edit(self) -> None:
        if self._app is not None:
            self.edit_requested.emit(self._app.id)

    def _delete(self) -> None:
        if self._app is not None:
            self.delete_requested.emit(self._app.id)

    def _open_folder(self) -> None:
        if self._app is not None:
            self.open_folder_requested.emit(self._app.id)

    def _toggle_favorite(self) -> None:
        if self._app is not None:
            self.favorite_toggled.emit(self._app.id, not self._app.favorite)
