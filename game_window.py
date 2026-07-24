from PyQt5.QtWidgets import (
    QApplication, QGraphicsScene, QGraphicsView, QGraphicsRectItem, QGraphicsPixmapItem,
    QHBoxLayout, QPushButton, QWidget, QVBoxLayout, QGraphicsEllipseItem, QGraphicsTextItem, QDialog, QLabel, QTextEdit, QMessageBox
)
from PyQt5.QtCore import Qt, QPointF, QDateTime, pyqtSlot
from PyQt5.QtGui import QBrush, QColor, QPen
from game_scene import GameScene
from tower_selection_panel import TowerSelectionPanel
from tower import BasicTower, FastTower, HeavyTower
from enemy import BasicEnemy, TankEnemy, FastEnemy
from config_dialog import ConfigDialog  # Dodaj ten import
import os
import json
import logging
import traceback
from logging.handlers import RotatingFileHandler
from save_selection_dialog import SaveSelectionDialog
from datetime import datetime


class GameLogger:
    def __init__(self, log_textedit: QTextEdit = None, max_logs=5):
        self.log_textedit = log_textedit
        self.max_logs = max_logs
        self.setup_file_logging()

    def setup_file_logging(self):
        if not os.path.exists('logs'):
            os.makedirs('logs')

        # Konfiguracja rotujących plików logów
        handler = RotatingFileHandler(
            'logs/game.log',
            maxBytes=1024 * 1024,  # 1MB
            backupCount=self.max_logs,
            encoding='utf-8'
        )

        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(levelname)s - %(message)s',
            handlers=[handler]
        )

    def log(self, message, level='info'):
        """Główna metoda logująca"""
        timestamp = QDateTime.currentDateTime().toString("hh:mm:ss")
        log_entry = f"[{timestamp}] {message}"

        if level.lower() == 'error':
            logging.error(message)
        else:
            logging.info(message)

        if self.log_textedit:
            self.log_textedit.append(log_entry)
            self.log_textedit.ensureCursorVisible()

        if self.log_textedit and self.log_textedit.document().lineCount() > 100:
            cursor = self.log_textedit.textCursor()
            cursor.movePosition(cursor.Start)
            cursor.select(cursor.LineUnderCursor)
            cursor.removeSelectedText()
            cursor.deleteChar()


class GameWindow(QGraphicsView):
    def __init__(self, grid_size, game_type, game_mode, network_settings=None, parent=None):
        super().__init__(parent)
        self.grid_size = grid_size
        self.game_type = game_type  # "standard" lub "endless"
        self.game_mode = game_mode
        self.network_settings = network_settings
        self.cell_size = 40
        width = self.grid_size * self.cell_size
        height = self.grid_size * self.cell_size

        self.log_widget = QTextEdit()
        self.log_widget.setReadOnly(True)
        self.log_widget.setMaximumHeight(100)
        self.logger = GameLogger(self.log_widget)
        self.logger.log("Inicjalizacja GameWindow", "info")

        self.tower_selection_panel = TowerSelectionPanel()
        self.game_scene = GameScene(
            self.tower_selection_panel,
            width,
            height,
            self.cell_size,
            self.game_type,  # "standard" lub "endless"
            self.game_mode,  # tryb gry
            self.logger
        )
        self.setScene(self.game_scene)

        self.drag_highlight = QGraphicsRectItem(0, 0, self.cell_size, self.cell_size)
        self.drag_highlight.setBrush(QBrush(QColor(0, 255, 0, 100)))
        self.drag_highlight.setZValue(100)
        self.drag_highlight.hide()
        self.game_scene.addItem(self.drag_highlight)

        self.drag_range_indicator = QGraphicsEllipseItem()
        self.drag_range_indicator.setPen(QPen(Qt.NoPen))
        self.drag_range_indicator.setBrush(QBrush(QColor(255, 255, 255, 50)))
        self.drag_range_indicator.setZValue(99)
        self.drag_range_indicator.hide()
        self.game_scene.addItem(self.drag_range_indicator)

        self.setFocusPolicy(Qt.StrongFocus)
        self.setFocus()

        self.setWindowTitle("Tower Defence")
        self.setFixedSize(width, height)
        self.setAcceptDrops(True)

        self.buttons_layout = QHBoxLayout()

        self.config_button = QPushButton("Konfiguracja")
        self.save_button = QPushButton("Zapisz grę")
        self.quick_save_button = QPushButton("Szybki zapis")
        self.load_button = QPushButton("Wczytaj grę")

        self.config_button.clicked.connect(self.show_config_dialog)
        self.save_button.clicked.connect(self.save_game)
        self.quick_save_button.clicked.connect(lambda: self.save_game("quicksave.json"))
        self.load_button.clicked.connect(self.load_game)

        self.buttons_layout.addWidget(self.config_button)
        self.buttons_layout.addWidget(self.save_button)
        self.buttons_layout.addWidget(self.load_button)


        self.config_dialog = ConfigDialog(self)
        if network_settings:
            self.config_dialog.config.update({
                "game_mode": "network",
                "network_ip": network_settings["ip"],
                "network_port": network_settings["port"]
            })
            self.config_dialog.update_ui_from_config()

        # Dodaj etykietę poziomu dla trybu endless
        if game_mode == "endless":
            self.wave_label = QLabel("Fala: 1")
            self.wave_label.setStyleSheet("font-size: 16px; font-weight: bold; color: white;")
            self.wave_label.setAlignment(Qt.AlignCenter)

            main_layout = QVBoxLayout()
            main_layout.addWidget(self)
            main_layout.addWidget(self.tower_selection_panel)
            main_layout.addWidget(self.wave_label)
            main_layout.addLayout(self.buttons_layout)  # Dodaj przycisk konfiguracji
            main_layout.addWidget(self.log_widget)
            main_layout.setContentsMargins(0, 0, 0, 0)
            main_layout.setSpacing(0)
        else:
            main_layout = QVBoxLayout()
            main_layout.addWidget(self)
            main_layout.addWidget(self.tower_selection_panel)
            main_layout.addLayout(self.buttons_layout)  # Dodaj przycisk konfiguracji
            main_layout.addWidget(self.log_widget)
            main_layout.setContentsMargins(0, 0, 0, 0)
            main_layout.setSpacing(0)

        self.main_widget = QWidget()
        self.main_widget.setLayout(main_layout)
        self.game_scene.game_over_signal.connect(self.handle_game_over)  # Połączenie sygnału ze slotem

    def show_config_dialog(self):
        """Wyświetla dialog konfiguracyjny"""
        dialog = ConfigDialog(self)
        if dialog.exec_() == QDialog.Accepted:
            # Możesz tutaj zaktualizować ustawienia gry
            self.logger.log("Zaktualizowano konfigurację gry")
            # Przeładuj historię gier jeśli potrzebne
            self.game_history = dialog.load_game_history()

    def dragEnterEvent(self, event):
        if event.mimeData().hasText() and event.mimeData().text() in ["BasicTower", "FastTower", "HeavyTower"]:
            event.acceptProposedAction()
            self.drag_highlight.show()
            self.drag_range_indicator.show()

    def dragMoveEvent(self, event):
        if event.mimeData().hasText():
            pos = self.mapToScene(event.pos())
            x = int(pos.x() // self.cell_size) * self.cell_size
            y = int(pos.y() // self.cell_size) * self.cell_size

            # Aktualizuj pozycję wskaźnika
            self.drag_highlight.setPos(x, y)

            # Aktualizuj wskaźnik zasięgu
            tower_type = event.mimeData().text()
            range_radius = {
                "BasicTower": 150,
                "FastTower": 100,
                "HeavyTower": 200
            }.get(tower_type, 150)

            self.drag_range_indicator.setRect(
                x + self.cell_size / 2 - range_radius,
                y + self.cell_size / 2 - range_radius,
                2 * range_radius,
                2 * range_radius
            )

            if self.game_scene.is_position_valid(QPointF(x, y)):
                self.drag_highlight.setBrush(QBrush(QColor(0, 255, 0, 100)))
            else:
                self.drag_highlight.setBrush(QBrush(QColor(255, 0, 0, 100)))

    def dragLeaveEvent(self, event):
        self.drag_highlight.hide()
        self.drag_range_indicator.hide()

    def dropEvent(self, event):
        self.drag_highlight.hide()
        self.drag_range_indicator.hide()

        if event.mimeData().hasText():
            tower_type = event.mimeData().text()
            pos = self.mapToScene(event.pos())
            x = int(pos.x() // self.cell_size) * self.cell_size
            y = int(pos.y() // self.cell_size) * self.cell_size

            if self.game_scene.is_position_valid(QPointF(x, y)):
                tower = None
                if tower_type == "BasicTower":
                    tower = BasicTower(x, y, self.logger)  # Przekaż logger
                elif tower_type == "FastTower":
                    tower = FastTower(x, y, self.logger)  # Przekaż logger
                elif tower_type == "HeavyTower":
                    tower = HeavyTower(x, y, self.logger)  # Przekaż logger

                if tower and hasattr(self.game_scene, 'coins') and self.game_scene.coins >= tower.cost:
                    self.game_scene.coins -= tower.cost
                    self.game_scene.addItem(tower)
                    self.game_scene.towers.append(tower)
                    self.game_scene.update_coins_display()

    def save_game(self):
        """Bezpieczna metoda zapisu gry z obsługą błędów"""
        try:
            # Utwórz folder saves jeśli nie istnieje
            saves_dir = "saves"
            if not os.path.exists(saves_dir):
                os.makedirs(saves_dir)

            # Generuj unikalną nazwę pliku
            timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
            save_path = os.path.join(saves_dir, f"save_{timestamp}.json")

            # Pobierz stan gry
            game_state = self.game_scene.get_game_state()

            # Zapisz do pliku
            with open(save_path, 'w', encoding='utf-8') as f:
                json.dump(game_state, f, indent=4, ensure_ascii=False)

            # Potwierdzenie
            QMessageBox.information(self, "Sukces", f"Gra zapisana w:\n{save_path}")
            self.logger.log(f"Zapisano grę: {save_path}")

        except Exception as e:
            error_msg = f"Błąd zapisu gry: {str(e)}"
            QMessageBox.critical(self, "Błąd", error_msg)
            self.logger.log(error_msg, "error")
            print(f"Traceback:\n{traceback.format_exc()}")  # Pełny ślad stosu

    def load_game(self):
        """Wyświetla dialog wyboru zapisu"""
        dialog = SaveSelectionDialog()
        if dialog.exec_() == QDialog.Accepted:
            save_path = dialog.get_selected_save()
            if save_path:
                try:
                    with open(save_path, 'r') as f:
                        game_state = json.load(f)
                    self._restore_game_state(game_state)
                    QMessageBox.information(self, "Sukces", "Gra wczytana pomyślnie")
                except Exception as e:
                    QMessageBox.critical(self, "Błąd", f"Błąd wczytywania: {str(e)}")

    def _restore_game_state(self, game_state):
        try:
            # Zatrzymaj wszystkie timery obecnej sceny
            if hasattr(self, 'game_scene'):
                self.game_scene.move_timer.stop()
                self.game_scene.enemy_spawn_timer.stop()
                if hasattr(self.game_scene, 'wave_timer'):
                    self.game_scene.wave_timer.stop()

            # Przygotuj ścieżkę i przeszkody z zapisu
            path = [QPointF(x, y) for x, y in game_state.get("path", [])]
            obstacles = game_state.get("obstacles", [])

            # Utwórz nową scenę z zapisanymi parametrami
            width = self.grid_size * self.cell_size
            height = self.grid_size * self.cell_size

            self.game_scene = GameScene(
                tower_selection_panel=self.tower_selection_panel,
                width=width,
                height=height,
                cell_size=self.cell_size,
                game_type=game_state.get("game_type", "standard"),
                game_mode=game_state.get("game_mode", "single_player"),
                logger=self.logger,
                path=path,
                obstacles=obstacles
            )

            # Połączenie sygnału game over z nową sceną
            self.game_scene.game_over_signal.connect(self.handle_game_over)

            # Przywróć podstawowe wartości
            self.game_scene.coins = game_state.get("coins", 100)
            self.game_scene.game_active = True  # Upewnij się, że gra jest aktywna

            # Przywróć falę dla trybu endless
            if self.game_scene.game_type == "endless":
                self.game_scene.wave = game_state.get("wave", 1)
                if hasattr(self.game_scene, 'wave_label'):
                    self.game_scene.wave_label.setPlainText(f"Fala: {self.game_scene.wave}")

            # Przywróć wieże
            for tower_data in game_state.get("towers", []):
                try:
                    tower_class = globals()[tower_data["type"]]
                    tower = tower_class(tower_data["x"], tower_data["y"], self.logger)

                    # Przywróć poziom ulepszenia
                    if tower_data.get("level", 1) > 1:
                        tower.level = tower_data["level"]
                        tower.range += 50 * (tower_data["level"] - 1)
                        tower.damage += 10 * (tower_data["level"] - 1)
                        tower.load_upgraded_appearance()  # Załaduj wygląd ulepszonej wieży

                    self.game_scene.addItem(tower)
                    self.game_scene.towers.append(tower)
                except Exception as e:
                    print(f"Error loading tower: {e}")

            # Przywróć przeciwników
            for enemy_data in game_state.get("enemies", []):
                try:
                    # Znajdź właściwą klasę przeciwnika
                    enemy_class = {
                        "BasicEnemy": BasicEnemy,
                        "FastEnemy": FastEnemy,
                        "TankEnemy": TankEnemy
                    }.get(enemy_data["type"])

                    if enemy_class is None:
                        continue

                    # Utwórz przeciwnika z dokładnymi parametrami
                    enemy = enemy_class(
                        path=self.game_scene.path,
                        x=enemy_data["x"],
                        y=enemy_data["y"],
                        current_point=enemy_data.get("current_point")
                    )

                    # Przywróć dokładny stan
                    enemy.hp = enemy_data["hp"]
                    enemy.current_point = enemy_data.get("current_point", 0)

                    # Dodaj do sceny
                    self.game_scene.addItem(enemy)
                    self.game_scene.enemies.append(enemy)

                except Exception as e:
                    print(f"Błąd ładowania przeciwnika {enemy_data.get('type')}: {e}")
                    self.logger.log(f"Błąd ładowania przeciwnika: {str(e)}", "error")

            # Ustaw scenę w widoku
            self.setScene(self.game_scene)

            # Uruchom timery tylko jeśli gra jest aktywna
            if self.game_scene.game_active:
                self.game_scene.move_timer.start(30)
                self.game_scene.enemy_spawn_timer.start(5000)
                if self.game_scene.game_type == "endless":
                    if hasattr(self.game_scene, 'wave_timer'):
                        self.game_scene.wave_timer.start(30000)

            # Aktualizuj UI
            self.game_scene.update_coins_display()

        except Exception as e:
            print(f"Error loading game: {e}")
            QMessageBox.critical(self, "Błąd", f"Nie udało się wczytać gry: {str(e)}")

    def quick_load(self):
        """Wczytuje szybki zapis"""
        if os.path.exists("saves/quicksave.json"):
            self.load_game("saves/quicksave.json")
        else:
            QMessageBox.warning(self, "Błąd", "Brak szybkiego zapisu")


    @pyqtSlot()
    def handle_game_over(self):
        """Slot obsługujący sygnał game over"""
        self.logger.log("Game over - zatrzymanie gry")
        # Możemy tu dodać dodatkowe akcje, np. wyświetlenie przycisku restartu