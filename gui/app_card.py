from __future__ import annotations

from pathlib import Path

from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QMouseEvent, QPixmap
from PySide6.QtWidgets import QFrame, QHBoxLayout, QLabel, QPushButton, QVBoxLayout

from models.app_entry import AppEntry


class AppCard(QFrame):
    clicked = Signal(str)
    launch_requested = Signal(str)

    def __init__(self, app: AppEntry, parent=None) -> None:
        super().__init__(parent)
        self.app = app
        self.setObjectName("AppCard")
        self.setCursor(Qt.PointingHandCursor)
        self._selected = False
        self._build_ui()

    def _build_ui(self) -> None:
        self.setMaximumWidth(400)  # 限制最大宽度
        self.setFixedHeight(100)   # 限制固定高度
        
        root = QHBoxLayout(self)
        root.setContentsMargins(12, 12, 12, 12)
        root.setSpacing(12)

        # 图标展示
        self.icon_label = QLabel()
        self.icon_label.setFixedSize(42, 42)
        self.icon_label.setAlignment(Qt.AlignCenter)
        self.icon_label.setObjectName("IconLabel")
        
        has_icon = False
        if self.app.icon and Path(self.app.icon).exists():
            pixmap = QPixmap(self.app.icon)
            if not pixmap.isNull():
                self.icon_label.setPixmap(pixmap.scaled(42, 42, Qt.KeepAspectRatio, Qt.SmoothTransformation))
                has_icon = True
        
        if not has_icon:
            self.icon_label.setText(self.app.name[:1].upper() or "?")
            self.icon_label.setObjectName("InitialBadge")
            
        root.addWidget(self.icon_label, 0, Qt.AlignTop)

        content = QVBoxLayout()
        content.setSpacing(2)

        title_row = QHBoxLayout()
        title_row.setSpacing(6)
        title = QLabel(self.app.name)
        title.setObjectName("CardTitle")
        title_row.addWidget(title)

        if self.app.favorite:
            favorite = QLabel("★")
            favorite.setObjectName("FavoriteStar")
            title_row.addWidget(favorite)
        
        title_row.addStretch(1)

        category = QLabel(self.app.category)
        category.setObjectName("CategoryBadge")
        title_row.addWidget(category)
        content.addLayout(title_row)

        summary = QLabel(self.app.summary or "暂无简介")
        summary.setWordWrap(True)
        summary.setObjectName("SummaryLabel")
        summary.setMaximumHeight(34)
        content.addWidget(summary)
        
        root.addLayout(content, stretch=1)

        self._apply_style()

    def set_selected(self, selected: bool) -> None:
        self._selected = selected
        self.setProperty("selected", selected)
        self.style().unpolish(self)
        self.style().polish(self)
        self.update()

    def mousePressEvent(self, event: QMouseEvent) -> None:  # noqa: N802
        if event.button() == Qt.LeftButton:
            self.clicked.emit(self.app.id)
        super().mousePressEvent(event)

    def mouseDoubleClickEvent(self, event: QMouseEvent) -> None:  # noqa: N802
        if event.button() == Qt.LeftButton:
            self.launch_requested.emit(self.app.id)
        super().mouseDoubleClickEvent(event)

    def _apply_style(self) -> None:
        self.setStyleSheet(
            """
            #AppCard {
                background: #fffaf2;
                border: 1px solid #ddcfb7;
                border-radius: 10px;
            }
            #AppCard:hover {
                border: 1px solid #c89b44;
                background: #fffcf8;
            }
            #AppCard[selected="true"] {
                border: 2px solid #1d5b67;
                background: #f7efe0;
            }
            #InitialBadge {
                background: #24474d;
                color: #fff6eb;
                border-radius: 8px;
                font-size: 18px;
                font-weight: 700;
            }
            #IconLabel {
                border-radius: 6px;
            }
            #CardTitle {
                font-size: 15px;
                font-weight: 700;
                color: #1f2b2e;
            }
            #FavoriteStar {
                color: #d3a042;
                font-size: 14px;
            }
            #CategoryBadge {
                background: #e8d8b5;
                color: #5d4b2f;
                font-size: 10px;
                border-radius: 4px;
                padding: 1px 5px;
                font-weight: 600;
            }
            #SummaryLabel {
                color: #665c52;
                font-size: 12px;
                line-height: 1.2;
            }
            """
        )
