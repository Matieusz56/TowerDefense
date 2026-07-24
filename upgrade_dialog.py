from PyQt5.QtWidgets import QDialog, QVBoxLayout, QPushButton, QLabel


class UpgradeDialog(QDialog):
    def __init__(self, tower, parent=None):
        super().__init__(parent)
        self.tower = tower
        self.setWindowTitle("Ulepsz wieżę")
        self.setFixedSize(300, 150)

        layout = QVBoxLayout()

        self.cost_label = QLabel(f"Koszt ulepszenia: {self.get_upgrade_cost()} monet")
        layout.addWidget(self.cost_label)

        self.upgrade_button = QPushButton("Ulepsz")
        self.upgrade_button.clicked.connect(self.upgrade_tower)
        layout.addWidget(self.upgrade_button)

        self.setLayout(layout)

    def get_upgrade_cost(self):
        return self.tower.level * 50

    def upgrade_tower(self):
        cost = self.get_upgrade_cost()
        if self.tower.scene().coins >= cost:
            self.tower.scene().coins -= cost
            self.tower.upgrade()
            self.close()