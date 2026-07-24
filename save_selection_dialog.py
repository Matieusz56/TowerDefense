from PyQt5.QtWidgets import (QDialog, QVBoxLayout, QListWidget,
                             QPushButton, QHBoxLayout, QLabel)
from PyQt5.QtCore import Qt
import os
import json


class SaveSelectionDialog(QDialog):
    def __init__(self, saves_dir="saves", parent=None):
        super().__init__(parent)
        self.setWindowTitle("Wybierz zapis gry")
        self.setFixedSize(400, 300)

        self.saves_dir = saves_dir
        self.selected_save = None

        layout = QVBoxLayout()

        self.label = QLabel("Dostępne zapisy:")
        layout.addWidget(self.label)

        self.saves_list = QListWidget()
        self.load_saves()
        layout.addWidget(self.saves_list)

        button_layout = QHBoxLayout()
        self.load_button = QPushButton("Wczytaj")
        self.load_button.clicked.connect(self.accept)
        self.delete_button = QPushButton("Usuń")
        self.delete_button.clicked.connect(self.delete_save)
        button_layout.addWidget(self.delete_button)
        button_layout.addWidget(self.load_button)

        layout.addLayout(button_layout)
        self.setLayout(layout)

    def load_saves(self):
        if not os.path.exists(self.saves_dir):
            os.makedirs(self.saves_dir)

        self.saves_list.clear()
        for file in os.listdir(self.saves_dir):
            if file.endswith(".json"):
                try:
                    with open(os.path.join(self.saves_dir, file), 'r') as f:
                        data = json.load(f)
                        timestamp = data.get("timestamp", "brak daty")
                        self.saves_list.addItem(f"{file} ({timestamp})")
                except:
                    self.saves_list.addItem(f"{file} (uszkodzony)")

    def delete_save(self):
        current_item = self.saves_list.currentItem()
        if current_item:
            file_name = current_item.text().split(" ")[0]
            os.remove(os.path.join(self.saves_dir, file_name))
            self.load_saves()

    def get_selected_save(self):
        current_item = self.saves_list.currentItem()
        if current_item:
            file_name = current_item.text().split(" ")[0]
            return os.path.join(self.saves_dir, file_name)
        return None