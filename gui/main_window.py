from __future__ import annotations

from PySide6.QtCore import QEvent, QTimer, Qt
from PySide6.QtGui import QResizeEvent, QShowEvent
from PySide6.QtWidgets import (
    QGridLayout,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QListWidget,
    QListWidgetItem,
    QMainWindow,
    QMessageBox,
    QScrollArea,
    QSplitter,
    QStatusBar,
    QVBoxLayout,
    QWidget,
    QPushButton,
)

from core.app_registry import AppRegistry
from core.config import ConfigManager
from core.launcher import Launcher
from gui.app_card import AppCard
from gui.detail_panel import DetailPanel
from gui.edit_dialog import EditDialog


_MIN_CARD_WIDTH = 320


class MainWindow(QMainWindow):
    def __init__(
        self,
        *,
        config_manager: ConfigManager,
        app_registry: AppRegistry,
        launcher: Launcher,
    ) -> None:
        super().__init__()
        self.config_manager = config_manager
        self.app_registry = app_registry
        self.launcher = launcher
        self.current_category = "全部"
        self.selected_app_id: str | None = None
        self._current_cols = 2
        self._layout_sync_pending = False
        self._card_widgets: dict[str, AppCard] = {}
        self._visible_apps = []
        self.setWindowTitle("PortableHub")
        self.resize(1360, 860)
        self._build_ui()
        self._apply_style()
        self.refresh()
        self._schedule_layout_sync()

    def _build_ui(self) -> None:
        central = QWidget(self)
        root = QHBoxLayout(central)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)
        self.setCentralWidget(central)

        splitter = QSplitter(Qt.Horizontal)
        root.addWidget(splitter)

        left_panel = QWidget()
        left_layout = QVBoxLayout(left_panel)
        left_layout.setContentsMargins(18, 18, 18, 18)
        left_layout.setSpacing(12)
        category_title = QLabel("分类")
        category_title.setObjectName("SidebarTitle")
        left_layout.addWidget(category_title)

        self.category_list = QListWidget()
        self.category_list.setObjectName("CategoryList")
        self.category_list.currentTextChanged.connect(self._on_category_changed)
        left_layout.addWidget(self.category_list, stretch=1)
        splitter.addWidget(left_panel)

        center_panel = QWidget()
        center_layout = QVBoxLayout(center_panel)
        center_layout.setContentsMargins(22, 18, 22, 18)
        center_layout.setSpacing(14)

        hero = QVBoxLayout()
        hero_title = QLabel("你的 EXE 启动器")
        hero_title.setObjectName("HeroTitle")
        hero_subtitle = QLabel("快速收集常用便携软件，点击卡片查看详细介绍，双击立即启动。")
        hero_subtitle.setObjectName("HeroSubtitle")
        hero.addWidget(hero_title)
        hero.addWidget(hero_subtitle)
        center_layout.addLayout(hero)

        top_bar = QHBoxLayout()
        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("搜索名称、分类、标签、简介或详细介绍")
        self.search_input.textChanged.connect(self.refresh_cards)
        top_bar.addWidget(self.search_input, stretch=1)

        self.add_button = QPushButton("添加 EXE")
        self.add_button.setObjectName("PrimaryAction")
        self.add_button.clicked.connect(self._add_app)
        top_bar.addWidget(self.add_button)
        center_layout.addLayout(top_bar)

        self.summary_label = QLabel()
        self.summary_label.setObjectName("SummaryLabel")
        center_layout.addWidget(self.summary_label)

        self.scroll_area = QScrollArea()
        self.scroll_area.setWidgetResizable(True)
        self.scroll_area.setFrameShape(QScrollArea.NoFrame)
        self.scroll_area.viewport().installEventFilter(self)

        self.cards_host = QWidget()
        self.cards_layout = QGridLayout(self.cards_host)
        self.cards_layout.setContentsMargins(0, 0, 0, 0)
        self.cards_layout.setHorizontalSpacing(14)
        self.cards_layout.setVerticalSpacing(14)
        self.scroll_area.setWidget(self.cards_host)
        center_layout.addWidget(self.scroll_area, stretch=1)
        splitter.addWidget(center_panel)

        self.detail_panel = DetailPanel()
        self.detail_panel.launch_requested.connect(self._launch_app)
        self.detail_panel.edit_requested.connect(self._edit_app)
        self.detail_panel.delete_requested.connect(self._delete_app)
        self.detail_panel.open_folder_requested.connect(self._open_folder)
        self.detail_panel.favorite_toggled.connect(self._toggle_favorite)
        splitter.addWidget(self.detail_panel)

        splitter.setStretchFactor(0, 0)
        splitter.setStretchFactor(1, 1)
        splitter.setStretchFactor(2, 0)
        splitter.setSizes([220, 760, 380])

        status_bar = QStatusBar()
        status_bar.addPermanentWidget(QLabel("PortableHub"), 0)
        self.setStatusBar(status_bar)

    def _apply_style(self) -> None:
        self.setStyleSheet(
            """
            QMainWindow {
                background: #f4efe5;
            }
            #CategoryList {
                background: #1d3940;
                color: #f9f2e3;
                border: none;
                border-radius: 20px;
                padding: 10px;
                font-size: 14px;
            }
            #CategoryList::item {
                border-radius: 12px;
                padding: 12px 14px;
                margin: 4px 0;
            }
            #CategoryList::item:selected {
                background: #d3a042;
                color: #241f18;
                font-weight: 700;
            }
            #SidebarTitle {
                font-size: 18px;
                font-weight: 700;
                color: #273234;
            }
            #HeroTitle {
                font-size: 28px;
                font-weight: 800;
                color: #1d2a2d;
            }
            #HeroSubtitle {
                color: #695f54;
                font-size: 14px;
            }
            #SummaryLabel {
                color: #695f54;
                font-size: 13px;
            }
            QLineEdit {
                background: #fffaf1;
                border: 1px solid #d7c9b0;
                border-radius: 14px;
                padding: 12px 14px;
                font-size: 14px;
            }
            QPushButton {
                background: #ead8bd;
                color: #2d2a26;
                border: none;
                border-radius: 12px;
                padding: 10px 16px;
            }
            #PrimaryAction {
                background: #1f5b68;
                color: #fff7ec;
                font-weight: 700;
                padding: 12px 18px;
            }
            QStatusBar {
                background: #ebdcc6;
                color: #3a342c;
            }
            """
        )

    def refresh(self) -> None:
        self._refresh_categories()
        self.refresh_cards()
        self.statusBar().showMessage("已刷新", 2000)

    def refresh_cards(self) -> None:
        self._clear_cards()
        apps = self.app_registry.filter_apps(
            query=self.search_input.text(),
            category=self.current_category,
        )
        self._visible_apps = apps

        if apps and self.selected_app_id not in {app.id for app in apps}:
            self.selected_app_id = apps[0].id
        if not apps:
            self.selected_app_id = None

        self.summary_label.setText(f"{self.current_category} · 共 {len(apps)} 个应用")

        cols = self._column_count()
        self._current_cols = cols

        if not apps:
            empty = QLabel("当前没有应用。点击「添加 EXE」创建第一个条目。")
            empty.setAlignment(Qt.AlignCenter)
            empty.setStyleSheet(
                "background: #fffaf2; border: 1px dashed #d6c4a5; border-radius: 18px; color: #6b6257; padding: 48px;"
            )
            self.cards_layout.addWidget(empty, 0, 0, 1, cols)
            self._card_widgets = {}
            self.detail_panel.set_app(None)
            return

        self._card_widgets = {}
        for index, app in enumerate(apps):
            row = index // cols
            col = index % cols
            card = AppCard(app)
            card.clicked.connect(self._select_app)
            card.launch_requested.connect(self._launch_app)
            card.set_selected(app.id == self.selected_app_id)
            self._card_widgets[app.id] = card
            self.cards_layout.addWidget(card, row, col)

        # 核心优化：不再对所有列使用 setColumnStretch(c, 1)
        # 而是添加一个弹性列在最后，将前面的卡片“顶”到左侧
        self.cards_layout.setColumnStretch(cols, 1)
        # 同时为每一行添加一个弹性行在最后，将卡片“顶”到上方
        self.cards_layout.setRowStretch(self.cards_layout.rowCount(), 1)

        self._update_selected_app_view()

    def _clear_cards(self) -> None:
        self._card_widgets = {}
        while self.cards_layout.count():
            item = self.cards_layout.takeAt(0)
            widget = item.widget()
            if widget is not None:
                widget.deleteLater()

    def _update_selected_app_view(self) -> None:
        selected_app = None
        if self.selected_app_id:
            for app in self._visible_apps:
                if app.id == self.selected_app_id:
                    selected_app = app
                    break
        for app_id, card in self._card_widgets.items():
            card.set_selected(app_id == self.selected_app_id)
        self.detail_panel.set_app(selected_app)

    def _column_count(self) -> int:
        vw = self.scroll_area.viewport().width()
        spacing = self.cards_layout.horizontalSpacing()
        cols = max(1, (vw + spacing) // (_MIN_CARD_WIDTH + spacing))
        return min(cols, 4)

    def _schedule_layout_sync(self) -> None:
        if self._layout_sync_pending:
            return
        self._layout_sync_pending = True
        QTimer.singleShot(0, self._sync_card_columns)

    def _sync_card_columns(self) -> None:
        self._layout_sync_pending = False
        new_cols = self._column_count()
        if new_cols != self._current_cols:
            self._current_cols = new_cols
            self.refresh_cards()

    def eventFilter(self, watched, event) -> bool:  # noqa: N802
        if watched is self.scroll_area.viewport() and event.type() == QEvent.Resize:
            self._schedule_layout_sync()
        return super().eventFilter(watched, event)

    def showEvent(self, event: QShowEvent) -> None:  # noqa: N802
        super().showEvent(event)
        self._schedule_layout_sync()

    def resizeEvent(self, event: QResizeEvent) -> None:  # noqa: N802
        super().resizeEvent(event)
        self._schedule_layout_sync()

    def _refresh_categories(self) -> None:
        categories = self.app_registry.categories()
        current = self.current_category if self.current_category in categories else "全部"
        self.category_list.blockSignals(True)
        self.category_list.clear()
        for category in categories:
            self.category_list.addItem(QListWidgetItem(category))
        self.category_list.blockSignals(False)
        matches = self.category_list.findItems(current, Qt.MatchExactly)
        if matches:
            self.category_list.setCurrentItem(matches[0])
        else:
            self.category_list.setCurrentRow(0)
        current_item = self.category_list.currentItem()
        self.current_category = current_item.text() if current_item else "全部"

    def _on_category_changed(self, category: str) -> None:
        self.current_category = category or "全部"
        self.refresh_cards()

    def _select_app(self, app_id: str) -> None:
        if app_id == self.selected_app_id:
            return
        self.selected_app_id = app_id
        self._update_selected_app_view()

    def _add_app(self) -> None:
        categories = self.app_registry.categories()
        dialog = EditDialog(categories=categories, parent=self)
        if not dialog.exec():
            return

        try:
            app = self.app_registry.save_app(dialog.get_app())
        except Exception as exc:  # noqa: BLE001
            QMessageBox.critical(self, "添加失败", str(exc))
            return

        self.selected_app_id = app.id
        self.refresh()
        self.statusBar().showMessage("已添加 EXE 应用", 3000)

    def _edit_app(self, app_id: str) -> None:
        app = self.app_registry.get_app(app_id)
        if app is None:
            QMessageBox.warning(self, "编辑失败", "未找到该应用。")
            return

        categories = self.app_registry.categories()
        dialog = EditDialog(app, categories=categories, parent=self)
        if not dialog.exec():
            return

        try:
            updated = self.app_registry.save_app(dialog.get_app())
        except Exception as exc:  # noqa: BLE001
            QMessageBox.critical(self, "保存失败", str(exc))
            return

        self.selected_app_id = updated.id
        self.refresh()
        self.statusBar().showMessage("已更新应用信息", 3000)

    def _delete_app(self, app_id: str) -> None:
        app = self.app_registry.get_app(app_id)
        if app is None:
            return

        answer = QMessageBox.question(self, "删除应用", f"确定要删除「{app.name}」这个条目吗？")
        if answer != QMessageBox.Yes:
            return

        self.app_registry.delete_app(app_id)
        if self.selected_app_id == app_id:
            self.selected_app_id = None
        self.refresh()
        self.statusBar().showMessage("已删除应用条目", 3000)

    def _toggle_favorite(self, app_id: str, favorite: bool) -> None:
        try:
            self.app_registry.toggle_favorite(app_id, favorite)
        except Exception as exc:  # noqa: BLE001
            QMessageBox.critical(self, "操作失败", str(exc))
            return
        self.selected_app_id = app_id
        self.refresh()

    def _launch_app(self, app_id: str) -> None:
        app = self.app_registry.get_app(app_id)
        if app is None:
            QMessageBox.warning(self, "启动失败", "未找到该应用。")
            return
        try:
            self.launcher.launch(app)
        except Exception as exc:  # noqa: BLE001
            QMessageBox.critical(self, "启动失败", str(exc))
            return
        self.statusBar().showMessage(f"已启动 {app.name}", 3000)

    def _open_folder(self, app_id: str) -> None:
        app = self.app_registry.get_app(app_id)
        if app is None:
            return
        try:
            self.launcher.open_containing_folder(app)
        except Exception as exc:  # noqa: BLE001
            QMessageBox.critical(self, "打开目录失败", str(exc))
