import sys
from pathlib import Path
from PyQt6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QPushButton, QLabel, QProgressBar, QTextEdit, QFileDialog,
    QSpinBox, QCheckBox, QGroupBox, QMessageBox, QFrame, QSizePolicy
)
from PyQt6.QtCore import Qt, QThread, pyqtSignal, QMimeData
from PyQt6.QtGui import QDragEnterEvent, QDropEvent, QFont, QColor, QPalette
from converter import ImageConverter, ConversionOptions


class ConversionWorker(QThread):
    progress_updated = pyqtSignal(int, int, str)
    log_message = pyqtSignal(str)
    conversion_finished = pyqtSignal(dict)
    
    def __init__(self, converter: ImageConverter, input_path: Path, options: ConversionOptions):
        super().__init__()
        self.converter = converter
        self.input_path = input_path
        self.options = options
    
    def run(self):
        def progress_callback(current, total, filename):
            self.progress_updated.emit(current, total, filename)
        
        def log_callback(message):
            self.log_message.emit(message)
        
        def finished_callback(result):
            self.conversion_finished.emit(result)
        
        self.converter.start_conversion(
            self.input_path,
            self.options,
            progress_callback,
            log_callback,
            finished_callback
        )
        
        while self.converter.is_converting():
            self.msleep(100)


class DropArea(QFrame):
    files_dropped = pyqtSignal(list)
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setAcceptDrops(True)
        self.setFrameStyle(QFrame.Shape.StyledPanel | QFrame.Shadow.Sunken)
        self.setMinimumHeight(100)
        
        layout = QVBoxLayout(self)
        self.label = QLabel("拖放文件或文件夹到这里")
        self.label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        font = QFont()
        font.setPointSize(12)
        self.label.setFont(font)
        layout.addWidget(self.label)
        
        self.setStyleSheet("""
            DropArea {
                background-color: #f5f5f5;
                border: 2px dashed #aaa;
                border-radius: 10px;
            }
            DropArea:hover {
                background-color: #e8e8e8;
                border-color: #666;
            }
        """)
    
    def dragEnterEvent(self, event: QDragEnterEvent):
        if event.mimeData().hasUrls():
            event.acceptProposedAction()
            self.setStyleSheet("""
                DropArea {
                    background-color: #e3f2fd;
                    border: 2px dashed #2196f3;
                    border-radius: 10px;
                }
            """)
    
    def dragLeaveEvent(self, event):
        self.setStyleSheet("""
            DropArea {
                background-color: #f5f5f5;
                border: 2px dashed #aaa;
                border-radius: 10px;
            }
        """)
    
    def dropEvent(self, event: QDropEvent):
        self.setStyleSheet("""
            DropArea {
                background-color: #f5f5f5;
                border: 2px dashed #aaa;
                border-radius: 10px;
            }
        """)
        
        urls = event.mimeData().urls()
        paths = [Path(url.toLocalFile()) for url in urls]
        self.files_dropped.emit(paths)


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("图片转 WebP 转换器")
        self.setMinimumSize(700, 550)
        
        self.converter = ImageConverter()
        self.current_input_path: Path = None
        self.worker: ConversionWorker = None
        
        self._setup_ui()
        self._apply_styles()
    
    def _setup_ui(self):
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        main_layout = QVBoxLayout(central_widget)
        main_layout.setSpacing(12)
        main_layout.setContentsMargins(20, 15, 20, 15)
        
        # 标题
        title_label = QLabel("图片转 WebP 转换器")
        title_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        title_font = QFont()
        title_font.setPointSize(18)
        title_font.setBold(True)
        title_label.setFont(title_font)
        main_layout.addWidget(title_label)
        
        # 拖放区域
        self.drop_area = DropArea()
        self.drop_area.files_dropped.connect(self._handle_dropped_files)
        main_layout.addWidget(self.drop_area)
        
        # 选择按钮区域
        button_layout = QHBoxLayout()
        
        self.select_file_btn = QPushButton("选择文件")
        self.select_file_btn.setMinimumHeight(40)
        self.select_file_btn.clicked.connect(self._select_file)
        button_layout.addWidget(self.select_file_btn)
        
        self.select_folder_btn = QPushButton("选择文件夹")
        self.select_folder_btn.setMinimumHeight(40)
        self.select_folder_btn.clicked.connect(self._select_folder)
        button_layout.addWidget(self.select_folder_btn)
        
        main_layout.addLayout(button_layout)
        
        # 路径显示
        path_group = QGroupBox("已选择")
        path_layout = QVBoxLayout(path_group)
        path_layout.setSpacing(8)
        
        input_title = QLabel("输入路径:")
        input_title.setStyleSheet("font-weight: bold;")
        path_layout.addWidget(input_title)
        
        self.input_path_label = QLabel("未选择")
        self.input_path_label.setWordWrap(True)
        self.input_path_label.setMinimumHeight(20)
        path_layout.addWidget(self.input_path_label)
        
        output_title = QLabel("输出路径:")
        output_title.setStyleSheet("font-weight: bold;")
        path_layout.addWidget(output_title)
        
        self.output_path_label = QLabel("-")
        self.output_path_label.setWordWrap(True)
        self.output_path_label.setMinimumHeight(20)
        path_layout.addWidget(self.output_path_label)
        
        main_layout.addWidget(path_group)
        
        # 选项区域
        options_group = QGroupBox("转换选项")
        options_layout = QVBoxLayout(options_group)
        options_layout.setSpacing(10)
        
        # 质量设置
        quality_layout = QHBoxLayout()
        quality_label = QLabel("WebP 质量:")
        quality_label.setMinimumHeight(22)
        quality_layout.addWidget(quality_label)
        self.quality_spin = QSpinBox()
        self.quality_spin.setRange(1, 100)
        self.quality_spin.setValue(80)
        self.quality_spin.setSuffix("%")
        self.quality_spin.setFixedSize(70, 18)
        self.quality_spin.setStyleSheet("""
            QSpinBox {
                padding: 0px 2px;
                border: 1px solid #ddd;
                border-radius: 3px;
                min-height: 18px;
                max-height: 18px;
            }
            QSpinBox::up-button, QSpinBox::down-button {
                width: 16px;
                height: 8px;
            }
            QSpinBox::up-button {
                subcontrol-origin: border;
                subcontrol-position: top right;
            }
            QSpinBox::down-button {
                subcontrol-origin: border;
                subcontrol-position: bottom right;
            }
            QSpinBox::up-arrow, QSpinBox::down-arrow {
                width: 8px;
                height: 8px;
            }
        """)
        quality_layout.addWidget(self.quality_spin)
        quality_layout.addStretch()
        options_layout.addLayout(quality_layout)
        
        # 复选框
        self.recursive_check = QCheckBox("包含子文件夹")
        self.recursive_check.setChecked(True)
        self.recursive_check.setMinimumHeight(22)
        options_layout.addWidget(self.recursive_check)
        
        self.delete_original_check = QCheckBox("转换后删除原文件（谨慎使用）")
        self.delete_original_check.setChecked(False)
        self.delete_original_check.setMinimumHeight(22)
        options_layout.addWidget(self.delete_original_check)
        
        main_layout.addWidget(options_group)
        
        # 进度区域
        progress_group = QGroupBox("转换进度")
        progress_layout = QVBoxLayout(progress_group)
        
        self.progress_bar = QProgressBar()
        self.progress_bar.setTextVisible(True)
        self.progress_bar.setMinimumHeight(25)
        progress_layout.addWidget(self.progress_bar)
        
        self.current_file_label = QLabel("准备就绪")
        self.current_file_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        progress_layout.addWidget(self.current_file_label)
        
        main_layout.addWidget(progress_group)
        
        # 日志区域
        log_group = QGroupBox("转换日志")
        log_layout = QVBoxLayout(log_group)
        log_layout.setContentsMargins(10, 15, 10, 10)
        
        self.log_text = QTextEdit()
        self.log_text.setReadOnly(True)
        font = QFont()
        font.setPointSize(10)
        self.log_text.setFont(font)
        self.log_text.setStyleSheet("""
            QTextEdit {
                border: 1px solid #ddd;
                border-radius: 5px;
                background-color: #f5f5f5;
                padding: 8px;
                line-height: 1.6;
            }
        """)
        log_layout.addWidget(self.log_text, 1)
        
        main_layout.addWidget(log_group, 1)
        
        # 操作按钮
        action_layout = QHBoxLayout()
        
        self.convert_btn = QPushButton("开始转换")
        self.convert_btn.setMinimumHeight(45)
        self.convert_btn.setEnabled(False)
        self.convert_btn.clicked.connect(self._start_conversion)
        action_layout.addWidget(self.convert_btn)
        
        self.clear_log_btn = QPushButton("清空日志")
        self.clear_log_btn.setMinimumHeight(45)
        self.clear_log_btn.clicked.connect(self._clear_log)
        action_layout.addWidget(self.clear_log_btn)
        
        main_layout.addLayout(action_layout)
    
    def _apply_styles(self):
        self.setStyleSheet("""
            QMainWindow {
                background-color: #fafafa;
            }
            QGroupBox {
                font-weight: bold;
                border: 1px solid #ddd;
                border-radius: 5px;
                margin-top: 8px;
                padding-top: 12px;
                padding-bottom: 10px;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 10px;
                padding: 0 5px;
            }
            QLabel {
                min-height: 20px;
            }
            QPushButton {
                background-color: #2196f3;
                color: white;
                border: none;
                border-radius: 5px;
                padding: 8px 16px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #1976d2;
            }
            QPushButton:disabled {
                background-color: #bdbdbd;
            }
            QPushButton#clear_log_btn {
                background-color: #757575;
            }
            QPushButton#clear_log_btn:hover {
                background-color: #616161;
            }
            QProgressBar {
                border: 1px solid #ddd;
                border-radius: 5px;
                text-align: center;
                min-height: 25px;
            }
            QProgressBar::chunk {
                background-color: #4caf50;
                border-radius: 5px;
            }
            QTextEdit {
                border: 1px solid #ddd;
                border-radius: 5px;
                background-color: #f5f5f5;
                padding: 5px;
                line-height: 1.5;
            }
            QSpinBox {
                padding: 5px;
                border: 1px solid #ddd;
                border-radius: 3px;
                min-height: 25px;
            }
            QCheckBox {
                spacing: 8px;
                min-height: 22px;
            }
            QCheckBox::indicator {
                width: 18px;
                height: 18px;
            }
        """)
        
        self.clear_log_btn.setObjectName("clear_log_btn")
    
    def _handle_dropped_files(self, paths: list):
        if paths:
            self._set_input_path(paths[0])
    
    def _select_file(self):
        file_path, _ = QFileDialog.getOpenFileName(
            self,
            "选择图片文件",
            "",
            "图片文件 (*.png *.jpg *.jpeg *.bmp *.gif *.tiff *.tif *.webp);;所有文件 (*.*)"
        )
        if file_path:
            self._set_input_path(Path(file_path))
    
    def _select_folder(self):
        folder_path = QFileDialog.getExistingDirectory(
            self,
            "选择文件夹"
        )
        if folder_path:
            self._set_input_path(Path(folder_path))
    
    def _set_input_path(self, path: Path):
        self.current_input_path = path
        self.input_path_label.setText(str(path))
        
        if path.is_file():
            output_path = path.with_suffix('.webp')
            self.output_path_label.setText(str(output_path))
        else:
            output_path = path.parent / f"{path.name}-webp"
            self.output_path_label.setText(str(output_path))
        
        self.convert_btn.setEnabled(True)
        self.drop_area.label.setText(f"已选择: {path.name}")
    
    def _start_conversion(self):
        if not self.current_input_path or not self.current_input_path.exists():
            QMessageBox.warning(self, "错误", "请先选择有效的文件或文件夹")
            return
        
        options = ConversionOptions(
            quality=self.quality_spin.value(),
            recursive=self.recursive_check.isChecked(),
            delete_original=self.delete_original_check.isChecked()
        )
        
        self.convert_btn.setEnabled(False)
        self.select_file_btn.setEnabled(False)
        self.select_folder_btn.setEnabled(False)
        self.progress_bar.setValue(0)
        self.current_file_label.setText("正在准备...")
        
        self.worker = ConversionWorker(self.converter, self.current_input_path, options)
        self.worker.progress_updated.connect(self._update_progress)
        self.worker.log_message.connect(self._add_log)
        self.worker.conversion_finished.connect(self._conversion_finished)
        self.worker.start()
    
    def _update_progress(self, current: int, total: int, filename: str):
        if total > 0:
            percentage = int((current / total) * 100)
            self.progress_bar.setValue(percentage)
            self.current_file_label.setText(f"正在转换: {filename} ({current}/{total})")
    
    def _add_log(self, message: str):
        self.log_text.append(message)
    
    def _conversion_finished(self, result: dict):
        self.convert_btn.setEnabled(True)
        self.select_file_btn.setEnabled(True)
        self.select_folder_btn.setEnabled(True)
        
        success = result.get('success', 0)
        failed = result.get('failed', 0)
        total = result.get('total', 0)
        
        self.current_file_label.setText(f"转换完成: 成功 {success}, 失败 {failed}, 总计 {total}")
        
        msg_box = QMessageBox(self)
        msg_box.setWindowTitle("转换完成")
        
        if failed == 0:
            msg_box.setIcon(QMessageBox.Icon.Information)
            msg_box.setText("转换完成！")
        else:
            msg_box.setIcon(QMessageBox.Icon.Warning)
            msg_box.setText("转换完成，但有部分失败。")
        
        msg_box.setInformativeText(f"成功: {success} 个\n失败: {failed} 个\n总计: {total} 个")
        msg_box.setStandardButtons(QMessageBox.StandardButton.Ok)
        msg_box.exec()
    
    def _clear_log(self):
        self.log_text.clear()


def main():
    app = QApplication(sys.argv)
    
    # 设置应用程序样式
    app.setStyle('Fusion')
    
    window = MainWindow()
    window.show()
    
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
