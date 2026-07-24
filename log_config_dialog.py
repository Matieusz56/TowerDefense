# log_config_dialog.py
from PyQt5.QtWidgets import (QDialog, QVBoxLayout, QComboBox,
                             QPushButton, QLabel)


class LogConfigDialog(QDialog):
    def __init__(self, current_config, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Konfiguracja logowania")

        layout = QVBoxLayout()

        # Format logów
        layout.addWidget(QLabel("Format zapisu:"))
        self.format_combo = QComboBox()
        self.format_combo.addItems(["JSON", "XML", "TXT"])
        self.format_combo.setCurrentText(current_config.get('log_format', 'JSON'))
        layout.addWidget(self.format_combo)

        # Poziom logów
        layout.addWidget(QLabel("Poziom logowania:"))
        self.level_combo = QComboBox()
        self.level_combo.addItems(["DEBUG", "INFO", "WARNING", "ERROR"])
        self.level_combo.setCurrentText(current_config.get('log_level', 'INFO'))
        layout.addWidget(self.level_combo)

        # Przyciski
        btn_apply = QPushButton("Zastosuj")
        btn_apply.clicked.connect(self.accept)
        layout.addWidget(btn_apply)

        self.setLayout(layout)

    def get_config(self):
        return {
            'log_format': self.format_combo.currentText(),
            'log_level': self.level_combo.currentText()
        }