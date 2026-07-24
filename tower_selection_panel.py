from PyQt5.QtWidgets import QWidget, QHBoxLayout, QPushButton, QLabel, QVBoxLayout
from PyQt5.QtGui import QPixmap, QDrag
from PyQt5.QtCore import Qt, QMimeData


class TowerSelectionPanel(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.selected_tower = "BasicTower"

        # Układ pionowy dla każdej wieży
        layout = QHBoxLayout()

        # Basic Tower
        self.basic_tower_button = QPushButton("Basic Tower (cost: 50 money)")
        self.basic_tower_preview = QLabel()
        self.basic_tower_preview.setPixmap(QPixmap(":/images/tower.png").scaled(40, 40))
        self.basic_tower_preview.setAlignment(Qt.AlignCenter)
        self.basic_tower_preview.setFixedSize(50, 50)
        self.basic_tower_preview.mousePressEvent = lambda event: self.start_drag(event, "BasicTower")

        basic_tower_layout = QVBoxLayout()
        basic_tower_layout.addWidget(self.basic_tower_preview)
        basic_tower_layout.addWidget(self.basic_tower_button)
        layout.addLayout(basic_tower_layout)

        # Fast Tower
        self.fast_tower_button = QPushButton("Fast Tower (cost: 75 money)")
        self.fast_tower_preview = QLabel()
        self.fast_tower_preview.setPixmap(QPixmap(":/images/fast_tower.png").scaled(40, 40))
        self.fast_tower_preview.setAlignment(Qt.AlignCenter)
        self.fast_tower_preview.setFixedSize(50, 50)
        self.fast_tower_preview.mousePressEvent = lambda event: self.start_drag(event, "FastTower")

        fast_tower_layout = QVBoxLayout()
        fast_tower_layout.addWidget(self.fast_tower_preview)
        fast_tower_layout.addWidget(self.fast_tower_button)
        layout.addLayout(fast_tower_layout)

        # Heavy Tower
        self.heavy_tower_button = QPushButton("Heavy Tower (cost: 100 money)")
        self.heavy_tower_preview = QLabel()
        self.heavy_tower_preview.setPixmap(QPixmap(":/images/heavy_tower.png").scaled(40, 40))
        self.heavy_tower_preview.setAlignment(Qt.AlignCenter)
        self.heavy_tower_preview.setFixedSize(50, 50)
        self.heavy_tower_preview.mousePressEvent = lambda event: self.start_drag(event, "HeavyTower")

        heavy_tower_layout = QVBoxLayout()
        heavy_tower_layout.addWidget(self.heavy_tower_preview)
        heavy_tower_layout.addWidget(self.heavy_tower_button)
        layout.addLayout(heavy_tower_layout)

        self.setLayout(layout)

        self.basic_tower_button.clicked.connect(self.select_basic_tower)
        self.fast_tower_button.clicked.connect(self.select_fast_tower)
        self.heavy_tower_button.clicked.connect(self.select_heavy_tower)

    def select_basic_tower(self):
        self.selected_tower = "BasicTower"

    def select_fast_tower(self):
        self.selected_tower = "FastTower"

    def select_heavy_tower(self):
        self.selected_tower = "HeavyTower"

    def start_drag(self, event, tower_type):
        drag = QDrag(self)
        mime_data = QMimeData()
        mime_data.setText(tower_type)
        drag.setMimeData(mime_data)

        pixmap = QPixmap(f":/images/{tower_type.lower()}.png").scaled(40, 40)
        drag.setPixmap(pixmap)
        drag.setHotSpot(event.pos())

        drag.exec_(Qt.MoveAction)