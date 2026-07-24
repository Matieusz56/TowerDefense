from PyQt5.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QGroupBox, QRadioButton,
    QLineEdit, QLabel, QPushButton, QButtonGroup, QMessageBox
)
from PyQt5.QtCore import Qt, QRegularExpression
from PyQt5.QtGui import QRegularExpressionValidator
import json
import xml.etree.ElementTree as ET
from datetime import datetime
import os
from pymongo import MongoClient

try:
    import firebase_admin
    from firebase_admin import credentials, firestore
    FIREBASE_AVAILABLE = True
except ImportError:
    FIREBASE_AVAILABLE = False


class ConfigDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Konfiguracja gry")
        self.setFixedSize(400, 400)
        self.config_file = "../../../OneDrive/Pulpit/Tower_defense/game_config.json"
        self.history_file = "../../../OneDrive/Pulpit/Tower_defense/game_history.json"
        self.config = self.load_default_config()
        self.init_ui()
        self.load_config()

    def load_default_config(self):
        return {
            "game_mode": "single_player",
            "network_ip": "127.0.0.1",
            "network_port": "8080",
            "history_format": "json",
            "log_level": "INFO",
            "log_format": "JSON"
        }

    def init_ui(self):
        layout = QVBoxLayout()

        # Sekcja trybu gry
        game_mode_group = QGroupBox("Tryb gry")
        game_mode_layout = QVBoxLayout()

        self.mode_group = QButtonGroup()
        self.single_player_radio = QRadioButton("1 gracz")
        self.two_players_radio = QRadioButton("2 graczy lokalnie")
        self.network_radio = QRadioButton("Gra sieciowa")

        self.mode_group.addButton(self.single_player_radio, 1)
        self.mode_group.addButton(self.two_players_radio, 2)
        self.mode_group.addButton(self.network_radio, 3)

        game_mode_layout.addWidget(self.single_player_radio)
        game_mode_layout.addWidget(self.two_players_radio)
        game_mode_layout.addWidget(self.network_radio)
        game_mode_group.setLayout(game_mode_layout)

        # Sekcja sieci
        self.network_group = QGroupBox("Ustawienia sieciowe")
        network_layout = QVBoxLayout()

        self.ip_label = QLabel("Adres IP:")
        self.ip_input = QLineEdit()
        ip_regex = QRegularExpression(
            r"^((25[0-5]|2[0-4][0-9]|[01]?[0-9][0-9]?)\.){3}(25[0-5]|2[0-4][0-9]|[01]?[0-9][0-9]?)$")
        self.ip_input.setValidator(QRegularExpressionValidator(ip_regex))
        self.ip_input.setPlaceholderText("np. 192.168.1.1")

        self.port_label = QLabel("Port:")
        self.port_input = QLineEdit()
        port_regex = QRegularExpression(r"^[0-9]{1,5}$")
        self.port_input.setValidator(QRegularExpressionValidator(port_regex))
        self.port_input.setPlaceholderText("np. 8080")

        network_layout.addWidget(self.ip_label)
        network_layout.addWidget(self.ip_input)
        network_layout.addWidget(self.port_label)
        network_layout.addWidget(self.port_input)
        self.network_group.setLayout(network_layout)

        # Sekcja historii gry
        history_group = QGroupBox("Zapis historii gry")
        history_layout = QVBoxLayout()

        self.history_group = QButtonGroup()
        self.json_radio = QRadioButton("JSON")
        self.xml_radio = QRadioButton("XML")
        self.mongo_radio = QRadioButton("MongoDB")
        self.firebase_radio = QRadioButton("Firebase")

        self.history_group.addButton(self.json_radio, 1)
        self.history_group.addButton(self.xml_radio, 2)
        self.history_group.addButton(self.mongo_radio, 3)
        self.history_group.addButton(self.firebase_radio, 4)

        history_layout.addWidget(self.json_radio)
        history_layout.addWidget(self.xml_radio)
        history_layout.addWidget(self.mongo_radio)

        if FIREBASE_AVAILABLE:
            history_layout.addWidget(self.firebase_radio)
        else:
            self.firebase_radio.setEnabled(False)
            self.firebase_radio.setToolTip("Firebase nie jest dostępne - brak zainstalowanych zależności")

        history_group.setLayout(history_layout)

        # Przyciski
        button_layout = QHBoxLayout()
        self.save_button = QPushButton("Zapisz")
        self.save_button.clicked.connect(self.save_config)
        self.cancel_button = QPushButton("Anuluj")
        self.cancel_button.clicked.connect(self.reject)

        button_layout.addWidget(self.save_button)
        button_layout.addWidget(self.cancel_button)

        # Dodanie wszystkich sekcji do głównego layoutu
        layout.addWidget(game_mode_group)
        layout.addWidget(self.network_group)
        layout.addWidget(history_group)
        layout.addLayout(button_layout)

        self.setLayout(layout)
        self.update_ui_from_config()

    def update_ui_from_config(self):
        # Tryb gry
        if self.config["game_mode"] == "single_player":
            self.single_player_radio.setChecked(True)
        elif self.config["game_mode"] == "two_players":
            self.two_players_radio.setChecked(True)
        else:
            self.network_radio.setChecked(True)

        # Sieć
        self.ip_input.setText(self.config["network_ip"])
        self.port_input.setText(self.config["network_port"])

        # Format historii
        if self.config["history_format"] == "json":
            self.json_radio.setChecked(True)
        elif self.config["history_format"] == "xml":
            self.xml_radio.setChecked(True)
        elif self.config["history_format"] == "mongodb":
            self.mongo_radio.setChecked(True)
        else:
            self.firebase_radio.setChecked(True)

        # Aktualizacja widoczności sekcji sieciowej
        self.network_group.setVisible(self.config["game_mode"] == "network")

    def update_config_from_ui(self):
        # Tryb gry
        if self.single_player_radio.isChecked():
            self.config["game_mode"] = "single_player"
        elif self.two_players_radio.isChecked():
            self.config["game_mode"] = "two_players"
        else:
            self.config["game_mode"] = "network"

        # Sieć
        self.config["network_ip"] = self.ip_input.text()
        self.config["network_port"] = self.port_input.text()

        # Format historii
        if self.json_radio.isChecked():
            self.config["history_format"] = "json"
        elif self.xml_radio.isChecked():
            self.config["history_format"] = "xml"
        elif self.mongo_radio.isChecked():
            self.config["history_format"] = "mongodb"
        else:
            self.config["history_format"] = "firebase"

    def load_config(self):
        try:
            if os.path.exists(self.config_file):
                with open(self.config_file, "r") as f:
                    loaded_config = json.load(f)
                    self.config.update(loaded_config)
                    self.update_ui_from_config()
        except Exception as e:
            print(f"Błąd podczas wczytywania konfiguracji: {e}")

    def save_config(self):
        self.update_config_from_ui()

        # Walidacja
        if self.config["game_mode"] == "network" and (not self.config["network_ip"] or not self.config["network_port"]):
            QMessageBox.warning(self, "Błąd", "W trybie sieciowym należy podać adres IP i port")
            return

        try:
            with open(self.config_file, "w") as f:
                json.dump(self.config, f, indent=4)

            QMessageBox.information(self, "Sukces", "Konfiguracja została zapisana")
            self.accept()
        except Exception as e:
            QMessageBox.critical(self, "Błąd", f"Nie udało się zapisać konfiguracji: {e}")

    def save_game_history(self, game_data):
        """Zapisuje historię gry w wybranym formacie"""
        try:
            if self.config["history_format"] == "json":
                self._save_to_json(game_data)
            elif self.config["history_format"] == "xml":
                self._save_to_xml(game_data)
            elif self.config["history_format"] == "mongodb":
                self._save_to_mongodb(game_data)
            elif self.config["history_format"] == "firebase" and FIREBASE_AVAILABLE:
                self._save_to_firebase(game_data)
        except Exception as e:
            print(f"Błąd podczas zapisywania historii gry: {e}")

    def _save_to_json(self, game_data):
        history = []
        if os.path.exists(self.history_file):
            with open(self.history_file, "r") as f:
                for line in f:
                    if line.strip():
                        history.append(json.loads(line))

        game_data["timestamp"] = datetime.now().isoformat()
        history.append(game_data)

        with open(self.history_file, "w") as f:
            for entry in history:
                json.dump(entry, f)
                f.write("\n")

    def _save_to_xml(self, game_data):
        xml_file = "../../../OneDrive/Pulpit/Tower_defense/game_history.xml"
        if not os.path.exists(xml_file):
            root = ET.Element("game_history")
            tree = ET.ElementTree(root)
        else:
            tree = ET.parse(xml_file)
            root = tree.getroot()

        game_element = ET.SubElement(root, "game")
        game_element.set("timestamp", datetime.now().isoformat())

        for key, value in game_data.items():
            child = ET.SubElement(game_element, key)
            child.text = str(value)

        tree.write(xml_file, encoding="utf-8", xml_declaration=True)

    def _save_to_mongodb(self, game_data):
        try:
            client = MongoClient("mongodb://localhost:27017/")
            db = client["tower_defense"]
            collection = db["game_history"]

            game_data["timestamp"] = datetime.now()
            collection.insert_one(game_data)
        except Exception as e:
            print(f"Błąd połączenia z MongoDB: {e}")

    def _save_to_firebase(self, game_data):
        try:
            if not firebase_admin._apps:
                cred = credentials.Certificate("serviceAccountKey.json")
                firebase_admin.initialize_app(cred)

            db = firestore.client()
            game_data["timestamp"] = datetime.now()
            db.collection("game_history").add(game_data)
        except Exception as e:
            print(f"Błąd połączenia z Firebase: {e}")

    def load_game_history(self):
        """Wczytuje historię gry z wybranego formatu"""
        try:
            if self.config["history_format"] == "json":
                return self._load_from_json()
            elif self.config["history_format"] == "xml":
                return self._load_from_xml()
            elif self.config["history_format"] == "mongodb":
                return self._load_from_mongodb()
            elif self.config["history_format"] == "firebase" and FIREBASE_AVAILABLE:
                return self._load_from_firebase()
            return []
        except Exception as e:
            print(f"Błąd podczas wczytywania historii gry: {e}")
            return []

    def _load_from_json(self):
        history = []
        if os.path.exists(self.history_file):
            with open(self.history_file, "r") as f:
                for line in f:
                    if line.strip():
                        history.append(json.loads(line))
        return history

    def _load_from_xml(self):
        history = []
        xml_file = "../../../OneDrive/Pulpit/Tower_defense/game_history.xml"
        if os.path.exists(xml_file):
            tree = ET.parse(xml_file)
            root = tree.getroot()
            for game_element in root.findall("game"):
                game_data = {
                    "timestamp": game_element.get("timestamp"),
                    "mode": game_element.find("mode").text,
                    "wave": game_element.find("wave").text,
                    "coins": game_element.find("coins").text,
                    "result": game_element.find("result").text
                }
                history.append(game_data)
        return history

    def _load_from_mongodb(self):
        try:
            client = MongoClient("mongodb://localhost:27017/")
            db = client["tower_defense"]
            collection = db["game_history"]
            return list(collection.find().sort("timestamp", -1))
        except Exception as e:
            print(f"Błąd połączenia z MongoDB: {e}")
            return []

    def _load_from_firebase(self):
        try:
            if not firebase_admin._apps:
                cred = credentials.Certificate("serviceAccountKey.json")
                firebase_admin.initialize_app(cred)

            db = firestore.client()
            docs = db.collection("game_history").order_by("timestamp", direction=firestore.Query.DESCENDING).get()
            return [doc.to_dict() for doc in docs]
        except Exception as e:
            print(f"Błąd połączenia z Firebase: {e}")
            return []

    def save_game_state(self, game_state):
        """Zapisuje stan gry w wybranym formacie"""
        try:
            if self.config["history_format"] == "json":
                self._save_state_to_json(game_state)
            elif self.config["history_format"] == "xml":
                self._save_state_to_xml(game_state)
            elif self.config["history_format"] == "mongodb":
                self._save_state_to_mongodb(game_state)
            elif self.config["history_format"] == "firebase" and FIREBASE_AVAILABLE:
                self._save_state_to_firebase(game_state)
        except Exception as e:
            print(f"Błąd podczas zapisywania stanu gry: {e}")

    def _save_state_to_json(self, game_state):
        state_file = "game_state.json"
        game_state["timestamp"] = datetime.now().isoformat()
        with open(state_file, "w") as f:
            json.dump(game_state, f, indent=4)

    def _save_state_to_xml(self, game_state):
        state_file = "../../../OneDrive/Pulpit/Tower_defense/game_state.xml"
        root = ET.Element("game_state")
        root.set("timestamp", datetime.now().isoformat())

        for key, value in game_state.items():
            child = ET.SubElement(root, key)
            child.text = str(value)

        tree = ET.ElementTree(root)
        tree.write(state_file, encoding="utf-8", xml_declaration=True)

    def load_game_state(self):
        """Wczytuje stan gry z wybranego formatu"""
        try:
            if self.config["history_format"] == "json":
                return self._load_state_from_json()
            elif self.config["history_format"] == "xml":
                return self._load_state_from_xml()
            elif self.config["history_format"] == "mongodb":
                return self._load_state_from_mongodb()
            elif self.config["history_format"] == "firebase" and FIREBASE_AVAILABLE:
                return self._load_state_from_firebase()
            return None
        except Exception as e:
            print(f"Błąd podczas wczytywania stanu gry: {e}")
            return None

    def _load_state_from_json(self):
        state_file = "game_state.json"
        if os.path.exists(state_file):
            with open(state_file, "r") as f:
                return json.load(f)
        return None

    def _load_state_from_xml(self):
        state_file = "../../../OneDrive/Pulpit/Tower_defense/game_state.xml"
        if os.path.exists(state_file):
            tree = ET.parse(state_file)
            root = tree.getroot()

            state = {
                "timestamp": root.get("timestamp"),
                "game_mode": root.find("game_mode").text,
                "coins": int(root.find("coins").text),
                "towers": [],
                "enemies": []
            }

            if root.find("wave") is not None:
                state["wave"] = int(root.find("wave").text)

            for tower in root.findall("towers/tower"):
                state["towers"].append({
                    "type": tower.find("type").text,
                    "x": float(tower.find("x").text),
                    "y": float(tower.find("y").text),
                    "level": int(tower.find("level").text)
                })

            for enemy in root.findall("enemies/enemy"):
                state["enemies"].append({
                    "type": enemy.find("type").text,
                    "x": float(enemy.find("x").text),
                    "y": float(enemy.find("y").text),
                    "hp": float(enemy.find("hp").text)
                })

            path = []
            for point in root.findall("path/point"):
                path.append((float(point.find("x").text), float(point.find("y").text)))
            state["path"] = path

            return state
        return None

    def _load_state_from_mongodb(self):
        try:
            client = MongoClient("mongodb://localhost:27017/")
            db = client["tower_defense"]
            collection = db["game_states"]
            latest_state = collection.find_one(sort=[("timestamp", -1)])
            if latest_state:
                latest_state["_id"] = str(latest_state["_id"])  # Konwersja ObjectId
                return latest_state
            return None
        except Exception as e:
            print(f"Błąd połączenia z MongoDB: {e}")
            return None

    def _load_state_from_firebase(self):
        try:
            if not firebase_admin._apps:
                cred = credentials.Certificate("serviceAccountKey.json")
                firebase_admin.initialize_app(cred)

            db = firestore.client()
            docs = db.collection("game_states").order_by("timestamp", direction=firestore.Query.DESCENDING).limit(
                1).get()
            if docs:
                return docs[0].to_dict()
            return None
        except Exception as e:
            print(f"Błąd połączenia z Firebase: {e}")
            return None
