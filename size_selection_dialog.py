from PyQt5.QtWidgets import (QDialog, QVBoxLayout, QPushButton, QLabel,
                             QSpinBox, QComboBox, QGroupBox, QLineEdit,
                             QHBoxLayout, QButtonGroup, QRadioButton, QMessageBox)
from PyQt5.QtCore import Qt, QRegularExpression
from PyQt5.QtGui import QRegularExpressionValidator, QIntValidator


class SizeSelectionDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Wybierz ustawienia gry")
        self.setModal(True)
        self.setFixedSize(400, 550)

        layout = QVBoxLayout()

        # Sekcja rozmiaru planszy
        size_group = QGroupBox("Rozmiar planszy")
        size_layout = QVBoxLayout()

        self.size_input = QSpinBox()
        self.size_input.setRange(10, 50)
        self.size_input.setValue(20)
        size_layout.addWidget(QLabel("Liczba kwadratów na planszy:"))
        size_layout.addWidget(self.size_input)
        size_group.setLayout(size_layout)
        layout.addWidget(size_group)

        # Sekcja typu gry (standard/endless)
        self.game_type_group = QGroupBox("Typ gry")
        game_type_layout = QVBoxLayout()

        self.type_button_group = QButtonGroup()
        self.standard_radio = QRadioButton("Standardowy")
        self.endless_radio = QRadioButton("Endless Conquest")

        self.type_button_group.addButton(self.standard_radio, 1)
        self.type_button_group.addButton(self.endless_radio, 2)
        self.standard_radio.setChecked(True)

        game_type_layout.addWidget(self.standard_radio)
        game_type_layout.addWidget(self.endless_radio)
        self.game_type_group.setLayout(game_type_layout)
        layout.addWidget(self.game_type_group)

        # Sekcja trybu gry (1 gracz/2 graczy/sieciowy)
        mode_group = QGroupBox("Tryb gry")
        mode_layout = QVBoxLayout()

        self.mode_group = QButtonGroup()
        self.single_player_radio = QRadioButton("1 gracz")
        self.two_players_radio = QRadioButton("2 graczy lokalnie")
        self.network_radio = QRadioButton("Gra sieciowa")

        self.mode_group.addButton(self.single_player_radio, 1)
        self.mode_group.addButton(self.two_players_radio, 2)
        self.mode_group.addButton(self.network_radio, 3)
        self.single_player_radio.setChecked(True)

        mode_layout.addWidget(self.single_player_radio)
        mode_layout.addWidget(self.two_players_radio)
        mode_layout.addWidget(self.network_radio)
        mode_group.setLayout(mode_layout)
        layout.addWidget(mode_group)

        # Sekcja ustawień sieciowych
        self.network_group = QGroupBox("Ustawienia sieciowe")
        network_layout = QVBoxLayout()

        self.ip_label = QLabel("Adres IP:")
        self.ip_input = QLineEdit()
        ip_regex = QRegularExpression(
            r"^((25[0-5]|2[0-4][0-9]|[01]?[0-9][0-9]?)\.){3}(25[0-5]|2[0-4][0-9]|[01]?[0-9][0-9]?)$")
        self.ip_input.setValidator(QRegularExpressionValidator(ip_regex, self))
        self.ip_input.setInputMask("000.000.000.000;_")
        self.ip_input.setPlaceholderText("np. 192.168.1.1")
        self.ip_input.setText("127.0.0.1")

        self.port_label = QLabel("Port:")
        self.port_input = QLineEdit()
        self.port_input.setValidator(QIntValidator(1, 65535, self))
        self.port_input.setInputMask("00000")
        self.port_input.setPlaceholderText("np. 8080")
        self.port_input.setText("8080")

        network_layout.addWidget(self.ip_label)
        network_layout.addWidget(self.ip_input)
        network_layout.addWidget(self.port_label)
        network_layout.addWidget(self.port_input)
        self.network_group.setLayout(network_layout)
        self.network_group.setVisible(False)
        layout.addWidget(self.network_group)

        # Przycisk startu
        start_button = QPushButton("Start")
        start_button.clicked.connect(self.start_game)
        layout.addWidget(start_button)

        # Połączenie sygnałów
        self.mode_group.buttonClicked.connect(self.update_network_visibility)

        self.setLayout(layout)

    def update_network_visibility(self):
        """Pokazuje/ukrywa sekcję sieciową w zależności od trybu"""
        is_network = self.mode_group.checkedId() == 3
        self.network_group.setVisible(is_network)
        self.adjustSize()

    def start_game(self):
        """Waliduje dane przed akceptacją"""
        if self.mode_group.checkedId() == 3:  # Tryb sieciowy
            if not self.ip_input.hasAcceptableInput():
                QMessageBox.warning(self, "Błąd", "Podaj poprawny adres IP")
                return
            if not self.port_input.hasAcceptableInput():
                QMessageBox.warning(self, "Błąd", "Podaj poprawny port (1-65535)")
                return
        self.accept()

    def get_selected_size(self):
        return self.size_input.value()

    def get_selected_mode(self):
        # Typ gry (standard/endless)
        game_type = "standard" if self.type_button_group.checkedId() == 1 else "endless"

        # Tryb gry (1 gracz/2 graczy/sieciowy)
        play_mode = {
            1: "single_player",
            2: "two_players",
            3: "network"
        }.get(self.mode_group.checkedId(), "single_player")

        return {
            "game_type": game_type,
            "play_mode": play_mode
        }

    def get_network_settings(self):
        return {
            "ip": self.ip_input.text(),
            "port": self.port_input.text()
        }