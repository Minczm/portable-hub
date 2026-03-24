from __future__ import annotations

from pathlib import Path

from PySide6.QtCore import Qt
from PySide6.QtGui import QIcon, QPixmap
from PySide6.QtWidgets import (
    QCheckBox,
    QComboBox,
    QDialog,
    QFileDialog,
    QFormLayout,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QMessageBox,
    QPushButton,
    QTextEdit,
    QVBoxLayout,
    QWidget,
)

from models.app_entry import AppEntry


class EditDialog(QDialog):
    def __init__(
        self,
        app: AppEntry | None = None,
        categories: list[str] | None = None,
        parent=None,
    ) -> None:
        super().__init__(parent)
        self.app = app
        self.categories = categories or ["未分类"]
        self.icon_path = app.icon if app else ""
        self.setWindowTitle("编辑 EXE 应用" if app else "添加 EXE 应用")
        self.setMinimumWidth(680)
        self._build_ui()
        if app is not None:
            self._load_app(app)

    def _build_ui(self) -> None:
        layout = QVBoxLayout(self)
        layout.setSpacing(18)
        layout.setContentsMargins(24, 24, 24, 24)

        # 顶部：图标预览与基本信息
        header = QHBoxLayout()
        header.setSpacing(20)

        self.icon_preview = QLabel()
        self.icon_preview.setFixedSize(80, 80)
        self.icon_preview.setAlignment(Qt.AlignCenter)
        self.icon_preview.setObjectName("IconPreview")
        self.icon_preview.setCursor(Qt.PointingHandCursor)
        self.icon_preview.mousePressEvent = lambda _: self._browse_icon()
        self._update_icon_preview()
        header.addWidget(self.icon_preview)

        header_info = QVBoxLayout()
        self.name_input = QLineEdit()
        self.name_input.setPlaceholderText("应用名称")
        self.name_input.setStyleSheet("font-size: 18px; font-weight: bold; padding: 8px;")
        header_info.addWidget(self.name_input)

        self.summary_input = QLineEdit()
        self.summary_input.setPlaceholderText("一句话简介（显示在卡片上）")
        header_info.addWidget(self.summary_input)
        header.addLayout(header_info, stretch=1)
        layout.addLayout(header)

        # 中部：详细表单
        form = QFormLayout()
        form.setSpacing(14)
        form.setLabelAlignment(Qt.AlignRight)

        # EXE 路径行
        self.exe_path_input = QLineEdit()
        self.exe_path_input.setPlaceholderText("选择一个 .exe 文件")
        browse_exe_btn = QPushButton("选择 EXE")
        browse_exe_btn.clicked.connect(self._browse_exe)
        exe_row = QHBoxLayout()
        exe_row.addWidget(self.exe_path_input, stretch=1)
        exe_row.addWidget(browse_exe_btn)
        exe_container = QWidget()
        exe_container.setLayout(exe_row)
        form.addRow("EXE 文件路径", exe_container)

        self.args_input = QLineEdit()
        self.args_input.setPlaceholderText("可选，例如 --profile default")
        form.addRow("启动参数", self.args_input)

        self.working_dir_input = QLineEdit()
        form.addRow("工作目录", self.working_dir_input)

        # 分类下拉框
        self.category_input = QComboBox()
        self.category_input.setEditable(True)
        self.category_input.addItems(self.categories)
        if "未分类" not in self.categories:
            self.category_input.addItem("未分类")
        form.addRow("分类", self.category_input)

        self.tags_input = QLineEdit()
        self.tags_input.setPlaceholderText("多个标签用逗号分隔")
        form.addRow("标签", self.tags_input)

        self.description_input = QTextEdit()
        self.description_input.setPlaceholderText("详细介绍（支持富文本/后续将支持 Markdown）")
        self.description_input.setMinimumHeight(120)
        form.addRow("详细介绍", self.description_input)

        self.favorite_input = QCheckBox("加入收藏")
        form.addRow("", self.favorite_input)

        layout.addLayout(form)

        # 底部按钮
        actions = QHBoxLayout()
        actions.addStretch(1)
        cancel_button = QPushButton("取消")
        cancel_button.setMinimumWidth(100)
        cancel_button.clicked.connect(self.reject)
        save_button = QPushButton("保存应用")
        save_button.setMinimumWidth(120)
        save_button.setObjectName("SaveButton")
        save_button.clicked.connect(self._submit)
        actions.addWidget(cancel_button)
        actions.addWidget(save_button)
        layout.addLayout(actions)

        self.setStyleSheet(
            """
            #IconPreview {
                background: #f0f0f0;
                border: 2px dashed #ccc;
                border-radius: 12px;
            }
            #IconPreview:hover {
                border-color: #1f5b68;
                background: #e8f0f2;
            }
            #SaveButton {
                background: #1f5b68;
                color: white;
                font-weight: bold;
                padding: 10px;
                border-radius: 8px;
            }
            QLineEdit, QComboBox, QTextEdit {
                padding: 6px;
                border: 1px solid #d7c9b0;
                border-radius: 6px;
            }
            """
        )

    def _update_icon_preview(self) -> None:
        if self.icon_path and Path(self.icon_path).exists():
            pixmap = QPixmap(self.icon_path)
            if not pixmap.isNull():
                self.icon_preview.setPixmap(pixmap.scaled(64, 64, Qt.KeepAspectRatio, Qt.SmoothTransformation))
                return
        
        self.icon_preview.setText("点击设置\n图标")
        self.icon_preview.setStyleSheet("color: #888; font-size: 11px; text-align: center;")

    def _browse_icon(self) -> None:
        path, _ = QFileDialog.getOpenFileName(
            self, "选择图标文件", "", "Images (*.png *.jpg *.ico *.svg)"
        )
        if path:
            self.icon_path = path
            self._update_icon_preview()

    def _load_app(self, app: AppEntry) -> None:
        self.name_input.setText(app.name)
        self.exe_path_input.setText(app.exe_path)
        self.args_input.setText(app.args)
        self.working_dir_input.setText(app.working_dir)
        self.category_input.setCurrentText(app.category)
        self.tags_input.setText(", ".join(app.tags))
        self.summary_input.setText(app.summary)
        self.description_input.setPlainText(app.description)
        self.favorite_input.setChecked(app.favorite)
        self.icon_path = app.icon
        self._update_icon_preview()

    def _browse_exe(self) -> None:
        path, _ = QFileDialog.getOpenFileName(
            self,
            "选择 EXE 文件",
            self.exe_path_input.text() or "",
            "Executable (*.exe)",
        )
        if not path:
            return

        selected = Path(path)
        self.exe_path_input.setText(str(selected))
        if not self.name_input.text().strip():
            self.name_input.setText(selected.stem)
        if not self.working_dir_input.text().strip():
            self.working_dir_input.setText(str(selected.parent))

    def _submit(self) -> None:
        if not self.name_input.text().strip():
            QMessageBox.warning(self, "保存失败", "名称不能为空。")
            return
        if not self.exe_path_input.text().strip():
            QMessageBox.warning(self, "保存失败", "EXE 路径不能为空。")
            return

        target = Path(self.exe_path_input.text().strip())
        if not target.exists():
            QMessageBox.warning(self, "保存失败", "EXE 文件不存在。")
            return
        self.accept()

    def get_app(self) -> AppEntry:
        tags = [item.strip() for item in self.tags_input.text().split(",") if item.strip()]
        return AppEntry(
            id=self.app.id if self.app else "",
            name=self.name_input.text().strip(),
            exe_path=self.exe_path_input.text().strip(),
            working_dir=self.working_dir_input.text().strip(),
            args=self.args_input.text().strip(),
            category=self.category_input.currentText().strip() or "未分类",
            tags=tags,
            favorite=self.favorite_input.isChecked(),
            summary=self.summary_input.text().strip(),
            description=self.description_input.toPlainText().strip(),
            icon=self.icon_path,
        )
