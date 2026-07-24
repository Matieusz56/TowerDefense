from PyQt5.QtCore import Qt, QTimer, QPointF, QRectF, pyqtSignal
from PyQt5.QtWidgets import QGraphicsScene, QGraphicsTextItem, QGraphicsRectItem, QGraphicsEllipseItem, QGraphicsPixmapItem
from PyQt5.QtGui import QBrush, QColor, QKeyEvent, QPixmap, QPen, QFont
import random
import json
from datetime import datetime
from tower import BasicTower, FastTower, HeavyTower
from enemy import BasicEnemy, FastEnemy, TankEnemy
from tower import Castle, Forest, Mountain


class GameScene(QGraphicsScene):
    game_over_signal = pyqtSignal()
    def __init__(self, tower_selection_panel, width, height, cell_size, game_type, game_mode, logger, path = None, obstacles = None):
        super().__init__()
        self.logger = logger
        self.logger.log("Scene initialized")
        self.tower_selection_panel = tower_selection_panel
        self.coins = 100
        self.cell_size = cell_size
        self.game_type = game_type
        self.game_mode = game_mode  # 'standard' lub 'endless'
        self.game_active = True  # Flaga aktywności gry

        self.setItemIndexMethod(QGraphicsScene.NoIndex)

        self.coins_label = QGraphicsTextItem()
        self.coins_label.setZValue(10)
        self.coins_label.setPlainText(f"Monety: {self.coins}")
        self.coins_label.setScale(2)
        self.coins_label.setDefaultTextColor(Qt.white)
        self.coins_label.setPos(10, 10)
        self.addItem(self.coins_label)

        if game_type == "endless":
            self.wave = 1
            self.wave_label = QGraphicsTextItem()
            self._init_wave_label(width)

            # Timer do generowania fal
            self.wave_timer = QTimer()
            self.wave_timer.timeout.connect(self.start_new_wave)
            self.wave_timer.start(30000)  # Nowa fala co 30 sekund

            # Timer do generowania przeciwników w fali
            self.enemy_wave_timer = QTimer()
            self.enemy_wave_timer.timeout.connect(self.spawn_enemy_in_wave)
        else:
            self.wave=0

        self.setSceneRect(0, 0, width, height)
        self.setBackgroundBrush(QBrush(QPixmap(":/images/background.png")))

        self.grid_width = int(self.sceneRect().width() / self.cell_size)
        self.grid_height = int(self.sceneRect().height() / self.cell_size)

        self.path = path if path else self.generate_random_path()
        self.draw_path()

        if obstacles:
            for obstacle in obstacles:
                obs_type = obstacle['type']
                x = obstacle['x']
                y = obstacle['y']
                if obs_type == 'Castle':
                    self.addItem(Castle(x, y))
                elif obs_type == 'Forest':
                    self.addItem(Forest(x, y))
                elif obs_type == 'Mountain':
                    self.addItem(Mountain(x, y))
        else:
            self.generate_obstacles(num_castles=random.randint(1,5), num_forests=random.randint(1,5), num_mountains=random.randint(1,5))  # Możesz dostosować liczbę zamków

        self.towers = []
        self.enemies = []
        self.min_distance_from_path = 50

        self.player_grid_x = 0
        self.player_grid_y = 0

        self.highlight_rect = QGraphicsRectItem(0, 0, self.cell_size, self.cell_size)
        self.highlight_rect.setBrush(QBrush(QColor(0, 255, 0, 100)))
        self.addItem(self.highlight_rect)

        self.range_indicator = QGraphicsEllipseItem()
        self.range_indicator.setPen(QPen(Qt.NoPen))
        self.range_indicator.setBrush(QBrush(QColor(255, 255, 255, 50)))
        self.addItem(self.range_indicator)

        self.update_highlight()
        self.draw_path()

        # Timer do generowania przeciwników
        self.enemy_spawn_timer = QTimer()
        self.enemy_spawn_timer.timeout.connect(self.spawn_enemy)
        self.enemy_spawn_timer.start(5000)
        if self.game_mode == "endless":
            self.enemy_spawn_timer.timeout.connect(self.spawn_endless_wave)
            self.enemy_spawn_timer.start(5000)  # Nowa fala co 5 sekund
        else:
            self.enemy_spawn_timer.timeout.connect(self.spawn_enemy)
            self.enemy_spawn_timer.start(5000)

        # Licznik przeciwników
        self.enemy_count = 0
        self.max_enemies = 10 if self.game_type == "standard" else 5 + (self.wave if hasattr(self, 'wave') else 1) * 2

        # Timer do poruszania wrogów
        self.move_timer = QTimer()  # Zmieniamy nazwę z 'timer' na 'move_timer' dla jasności
        self.move_timer.timeout.connect(self.move_enemies)
        self.move_timer.start(30)  # 30 ms dla płynnego ruchu

    def generate_random_path(self):
        path = []
        start_x = 0
        start_y = random.randint(0, self.grid_height - 1) * self.cell_size
        path.append(QPointF(start_x, start_y))

        direction = "right"

        while start_x < self.sceneRect().width() - self.cell_size:
            possible_directions = ["right"]
            if start_y > 0:
                possible_directions.append("up")
            if start_y < self.sceneRect().height() - self.cell_size:
                possible_directions.append("down")

            if direction == "up":
                possible_directions.remove("down")
            elif direction == "down":
                possible_directions.remove("up")

            direction = random.choice(possible_directions)

            if direction == "right":
                start_x += self.cell_size
            elif direction == "up":
                start_y -= self.cell_size
            elif direction == "down":
                start_y += self.cell_size

            path.append(QPointF(start_x, start_y))

        return path

    def draw_path(self):
        # Rysuj ścieżkę na scenie za pomocą odpowiednich grafik
        for item in self.items():
            if hasattr(item, 'path_segment'):
                self.removeItem(item)

        for i in range(len(self.path)):
            x = self.path[i].x()
            y = self.path[i].y()

            # Określ kierunek poprzedni i następny
            if i == 0:
                path_pixmap = QPixmap(":/images/path_straight_horizontal.png")
            elif i == len(self.path) - 1:
                path_pixmap = QPixmap(":/images/path_straight_horizontal.png")
            else:
                # Środkowe bloki: określ kierunek
                prev_point = self.path[i - 1]
                next_point = self.path[i + 1]

                if prev_point.x() < self.path[i].x():
                    prev_direction = "right"
                elif prev_point.x() > self.path[i].x():
                    prev_direction = "left"
                elif prev_point.y() < self.path[i].y():
                    prev_direction = "down"
                else:
                    prev_direction = "up"

                if next_point.x() > self.path[i].x():
                    next_direction = "right"
                elif next_point.x() < self.path[i].x():
                    next_direction = "left"
                elif next_point.y() > self.path[i].y():
                    next_direction = "down"
                else:
                    next_direction = "up"

                # Określ grafikę na podstawie kierunków
                if (prev_direction == "right" and next_direction == "down"):
                    path_pixmap = QPixmap(":/images/path_turn_left.png")
                elif (prev_direction == "up" and next_direction == "left"):
                    path_pixmap = QPixmap(":/images/path_down_left.png")
                elif (prev_direction == "down" and next_direction == "right") :
                    path_pixmap = QPixmap(":/images/path_down_right.png")
                elif(prev_direction == "left" and next_direction == "up"):
                    path_pixmap = QPixmap(":/images/path_down_left.png")
                elif (prev_direction == "right" and next_direction == "up"):
                    path_pixmap = QPixmap(":/images/path_down_left.png")
                elif(prev_direction == "down" and next_direction == "left"):
                    path_pixmap = QPixmap(":/images/path_turn_left.png")
                elif (prev_direction == "left" and next_direction == "down"):
                    path_pixmap = QPixmap(":/images/path_turn_left.png")
                elif (prev_direction == "up" and next_direction == "right"):
                    path_pixmap = QPixmap(":/images/path_turn_right.png")
                else:
                    if prev_direction and next_direction in ["left", "right"]:
                        path_pixmap = QPixmap(":/images/path_straight_horizontal.png")
                    else:
                        path_pixmap = QPixmap(":/images/path_straight_vertical.png")

            path_item = QGraphicsPixmapItem(path_pixmap.scaled(self.cell_size, self.cell_size))
            path_item.setPos(x, y)
            path_item.path_segment = True
            self.addItem(path_item)

    def spawn_enemy(self):
        if self.enemy_count < self.max_enemies:
            enemy_types = [BasicEnemy, FastEnemy, TankEnemy]
            enemy_class = random.choice(enemy_types)
            enemy = enemy_class(self.path)
            self.addItem(enemy)
            self.enemies.append(enemy)
            self.enemy_count += 1
        else:
            self.enemy_spawn_timer.stop()

    def move_enemies(self):
        if not self.game_active:
            return

        for enemy in self.enemies[:]:  # Używamy kopii listy
            try:
                enemy.move()
                if enemy.is_dead():
                    self.enemies.remove(enemy)
                    self.removeItem(enemy)
                    for tower in self.towers:
                        if tower.target == enemy:
                            tower.target = None
            except Exception as e:
                print(f"Error moving enemy: {e}")
                self.enemies.remove(enemy)
                self.removeItem(enemy)

    def check_path_collision(self, tower_rect):
        for path_item in self.items():
            if hasattr(path_item, 'path_segment'):
                if "turn" in path_item.pixmap().cacheKey().toString():
                    path_rect = QRectF(path_item.x(), path_item.y(),
                                       self.cell_size, self.cell_size)
                    if self.check_turn_collision(path_rect, tower_rect):
                        return True
                else:
                    if path_item.collidesWithItem(QGraphicsRectItem(tower_rect)):
                        return True
        return False

    def check_turn_collision(self, path_rect, tower_rect):
        margin = 3
        return path_rect.adjusted(margin, margin, -margin, -margin).intersects(tower_rect)

    def update_highlight(self):
        # Aktualizuj wskaźnik miejsca na wieżę
        x = self.player_grid_x * self.cell_size
        y = self.player_grid_y * self.cell_size

        self.highlight_rect.setPos(x, y)

        selected_tower = self.tower_selection_panel.selected_tower
        if selected_tower == "BasicTower":
            range_radius = 150
        elif selected_tower == "FastTower":
            range_radius = 100
        elif selected_tower == "HeavyTower":
            range_radius = 200
        else:
            range_radius = 150

        self.range_indicator.setRect(
            x + self.cell_size / 2 - range_radius,
            y + self.cell_size / 2 - range_radius,
            2 * range_radius,
            2 * range_radius
        )

        if self.is_position_valid(QPointF(x, y)):
            self.highlight_rect.setBrush(QBrush(QColor(0, 255, 0, 100)))
        else:
            self.highlight_rect.setBrush(QBrush(QColor(255, 0, 0, 100)))

    def keyPressEvent(self, event: QKeyEvent):
        if not self.hasFocus():
            self.setFocus()
        # Obsługa klawiszy
        if event.key() == Qt.Key_Left and self.player_grid_x > 0:
            self.player_grid_x -= 1
        elif event.key() == Qt.Key_Right and self.player_grid_x < self.grid_width - 1:
            self.player_grid_x += 1
        elif event.key() == Qt.Key_Up and self.player_grid_y > 0:
            self.player_grid_y -= 1
        elif event.key() == Qt.Key_Down and self.player_grid_y < self.grid_height - 1:
            self.player_grid_y += 1
        elif event.key() == Qt.Key_Return:
            self.place_tower()

        self.update_highlight()

    def place_tower(self):
        try:
            x = self.player_grid_x * self.cell_size
            y = self.player_grid_y * self.cell_size
            position = QPointF(x, y)

            if self.is_position_valid(position):
                selected_tower = self.tower_selection_panel.selected_tower
                tower = None

                if selected_tower == "BasicTower":
                    tower = BasicTower(x, y, self.logger)  # Dodaj logger
                elif selected_tower == "FastTower":
                    tower = FastTower(x, y, self.logger)  # Dodaj logger
                elif selected_tower == "HeavyTower":
                    tower = HeavyTower(x, y, self.logger)  # Dodaj logger

                if tower and self.coins >= tower.cost:
                    self.coins -= tower.cost
                    self.addItem(tower)
                    self.towers.append(tower)
                    self.update_coins_display()
                    self.logger.log(f"Postawiono wieżę {selected_tower} na ({x}, {y})")
                else:
                    self.logger.log("Niewystarczająca liczba monet", "warning")
        except Exception as e:
            self.logger.log(f"Błąd podczas stawiania wieży: {str(e)}", "error")

    def is_position_valid(self, position):
        # Sprawdź czy pozycja jest w granicach sceny
        if not self.sceneRect().contains(position):
            return False

        # Utwórz prostokąt reprezentujący wieżę
        tower_rect = QRectF(position.x(), position.y(), self.cell_size, self.cell_size)

        # Sprawdź kolizję ze wszystkimi elementami ścieżki
        for path_item in self.items():
            if hasattr(path_item, 'path_segment'):  # Oznacz segmenty ścieżki
                if path_item.collidesWithItem(QGraphicsRectItem(tower_rect)):
                    return False

        # Sprawdź kolizję z przeszkodami i wieżami
        for item in self.items(tower_rect.center()):
            if isinstance(item, (Castle, Forest, Mountain, BasicTower, FastTower, HeavyTower)):
                if QRectF(item.x(), item.y(), self.cell_size, self.cell_size).intersects(tower_rect):
                    return False

        return True

    def generate_obstacles(self, num_castles=3, num_forests=5, num_mountains=3):
        # Usuń istniejące przeszkody
        for item in self.items():
            if isinstance(item, (Castle, Forest, Mountain)):
                self.removeItem(item)

        # Generuj nowe przeszkody tylko jeśli nie ma zapisanych
        if not any(isinstance(item, (Castle, Forest, Mountain)) for item in self.items()):
            castle_positions = []
            forest_positions = []
            mountain_positions = []

            # Przejdź przez wszystkie kwadraty na mapie
            for x in range(self.grid_width):
                for y in range(self.grid_height):
                    pos = (x * self.cell_size, y * self.cell_size)
                    if not self.is_position_on_path(*pos):
                        castle_positions.append((x, y))
                        forest_positions.append((x, y))
                        mountain_positions.append((x, y))

        # Wymieszaj pozycje
            random.shuffle(castle_positions)
            random.shuffle(forest_positions)
            random.shuffle(mountain_positions)

            # Generuj zamki
            for i in range(min(num_castles, len(castle_positions))):
                x, y = castle_positions[i]
                castle = Castle(x * self.cell_size, y * self.cell_size)
                self.addItem(castle)

            # Generuj lasy (z osobnej listy pozycji)
            for i in range(min(num_forests, len(forest_positions))):
                x, y = forest_positions[i]
                if not any(isinstance(item, Castle) and item.x() == x * self.cell_size and item.y() == y * self.cell_size
                        for item in self.items()):
                    forest = Forest(x * self.cell_size, y * self.cell_size)
                    self.addItem(forest)

            # Generuj góry (z osobnej listy pozycji)
            for i in range(min(num_mountains, len(mountain_positions))):
                x, y = mountain_positions[i]
                if not any(isinstance(item, (Castle, Forest)) and item.x() == x * self.cell_size and item.y() == y * self.cell_size
                            for item in self.items()):
                    mountain = Mountain(x * self.cell_size, y * self.cell_size)
                    self.addItem(mountain)

    def is_position_on_path(self, x, y):
        # Sprawdź, czy pozycja (x, y) znajduje się na ścieżce
        for i in range(len(self.path) - 1):
            start = self.path[i]
            end = self.path[i + 1]

            if start.x() == end.x():  # Segment pionowy
                rect_x = start.x() - self.cell_size / 2
                rect_y = min(start.y(), end.y())
                rect_width = self.cell_size
                rect_height = abs(end.y() - start.y())
            else:  # Segment poziomy
                rect_x = min(start.x(), end.x())
                rect_y = start.y() - self.cell_size / 2
                rect_width = abs(end.x() - start.x())
                rect_height = self.cell_size

            # Utwórz prostokąt reprezentujący segment ścieżki
            path_rect = QRectF(rect_x, rect_y, rect_width, rect_height)

            # Utwórz prostokąt reprezentujący pozycję (x, y)
            position_rect = QRectF(x, y, self.cell_size, self.cell_size)

            # Sprawdź, czy pozycja nachodzi na ścieżkę
            if path_rect.intersects(position_rect):
                return True

        return False

    def add_coins(self, amount):
        # Dodaj monety
        self.coins += amount
        self.update_coins_display()

    def update_coins_display(self):
        print("Aktualizowanie wyświetlania monet...")
        if hasattr(self, 'coins_label'):
            self.coins_label.setPlainText(f"Monety: {self.coins}")
            print(f"Ustawiono tekst etykiety monet na: Monety: {self.coins}")
        else:
            print("Błąd: Etykieta monet nie istnieje.")

    def spawn_endless_wave(self):
        if not hasattr(self, 'wave'):
            return

        self.max_enemies = 5 + self.wave * 2
        self.enemies_spawned_in_wave = 0

        # Zwiększ falę i dodaj monety
        self.wave += 1
        self.add_coins(20 + self.wave * 5)

        # Aktualizuj etykietę fali
        if hasattr(self, 'wave_label'):
            self.wave_label.setPlainText(f"Fala: {self.wave}")
        else:
            self.wave_label = QGraphicsTextItem()
            self._init_wave_label(self.sceneRect().width())

    def spawn_enemy_in_wave(self):
        if not hasattr(self, 'enemies_spawned_in_wave'):
            self.enemies_spawned_in_wave = 0

        if self.enemies_spawned_in_wave < self.max_enemies:
            enemy_types = [BasicEnemy, FastEnemy, TankEnemy]
            weights = [
                max(1, 6 - self.wave // 3),
                min(5, 2 + self.wave // 2),
                min(4, self.wave // 4)
            ]

            enemy_class = random.choices(enemy_types, weights=weights, k=1)[0]
            enemy = enemy_class(self.path)

            # Zwiększ statystyki przeciwników wraz z falą
            if self.wave > 5:
                enemy.hp *= 1 + (self.wave - 5) * 0.2
                enemy.max_hp = enemy.hp
                if self.wave > 10:
                    enemy.speed *= 1 + (self.wave - 10) * 0.1

            self.addItem(enemy)
            self.enemies.append(enemy)
            self.enemies_spawned_in_wave += 1
        else:
            self.enemy_wave_timer.stop()

    def is_game_active(self):
        return not hasattr(self, 'game_over_text')

    def game_over(self):
        if not self.game_active:
            return

        self.game_active = False
        if self.game_mode == "endless":
            self.game_over_text = QGraphicsTextItem(f"Game over!\nDotrwałeś do fali: {self.wave}")
        else:
            self.game_over_text = QGraphicsTextItem("Game over!")

        self.game_over_text.setDefaultTextColor(Qt.red)
        self.game_over_text.setFont(QFont("Arial", 40))
        self.game_over_text.setPos(250, 250)
        self.addItem(self.game_over_text)

        # Zatrzymanie wszystkich timerów
        self.move_timer.stop()
        self.enemy_spawn_timer.stop()
        if hasattr(self, 'wave_timer'):
            self.wave_timer.stop()

        # Zatrzymanie ataków wież
        for tower in self.towers:
            tower.attack_timer.stop()

        # Emitowanie sygnału game over
        self.game_over_signal.emit()

        if hasattr(self, 'logger'):
            game_data = {
                "mode": self.game_mode,
                "wave": self.wave if self.game_mode == "endless" else "standard",
                "coins": self.coins,
                "result": "defeat"
            }

            try:
                # Pobierz dialog konfiguracyjny z głównego okna
                view = self.views()[0] if self.views() else None
                if view and hasattr(view, 'config_dialog'):
                    view.config_dialog.save_game_history(game_data)
                else:
                    # Jeśli nie ma dostępu do dialogu, zapisz domyślnie do JSON
                    with open("../../../OneDrive/Pulpit/Tower_defense/game_history.json", "a") as f:
                        json.dump(game_data, f)
                        f.write("\n")
            except Exception as e:
                print(f"Błąd podczas zapisywania historii gry: {e}")

    def get_game_state(self):
        return {
            "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "game_type": self.game_type,
            "game_mode": self.game_mode,
            "wave": self.wave if hasattr(self, 'wave') else 0,
            "coins": self.coins,
            "towers": [
                {
                    "type": type(tower).__name__,
                    "x": tower.x(),
                    "y": tower.y(),
                    "level": tower.level
                }
                for tower in self.towers
            ],
            "enemies": [
                {
                    "type": type(enemy).__name__,
                    "x": enemy.x(),
                    "y": enemy.y(),
                    "hp": enemy.hp,
                    "current_point": enemy.current_point
                }
                for enemy in self.enemies
            ],
            "path": [[p.x(), p.y()] for p in self.path],
            "obstacles": [
                {
                    "type": type(item).__name__,
                    "x": item.x(),
                    "y": item.y()
                }
                for item in self.items()
                if isinstance(item, (Castle, Forest, Mountain))
            ]
        }

    def _init_wave_label(self, width):
        self.wave_label.setZValue(10)
        self.wave_label.setPlainText(f"Fala: {self.wave}")
        self.wave_label.setScale(2)
        self.wave_label.setDefaultTextColor(Qt.white)
        self.wave_label.setPos(width - 150, 10)
        self.addItem(self.wave_label)

    def clear(self):
        """Bezpieczne czyszczenie sceny"""
        try:
            # Zatrzymaj wszystkie timery
            if hasattr(self, 'timer'):
                self.timer.stop()
            if hasattr(self, 'enemy_spawn_timer'):
                self.enemy_spawn_timer.stop()
            if hasattr(self, 'wave_timer'):
                self.wave_timer.stop()

            # Usuń wszystkie elementy
            for item in self.items():
                if isinstance(item, QGraphicsTextItem):
                    # Unikaj usuwania etykiet tekstowych, które mogą być ponownie używane
                    if not hasattr(self, 'wave_label') or item != self.wave_label:
                        self.removeItem(item)
                else:
                    self.removeItem(item)

            # Wyczyść listy
            self.towers.clear()
            self.enemies.clear()

        except Exception as e:
            print(f"Error clearing scene: {e}")

    def start_new_wave(self):
        if not hasattr(self, 'wave'):
            return

        self.wave += 1
        self.add_coins(20 + self.wave * 5)
        self.max_enemies = 5 + self.wave * 2
        self.enemies_spawned_in_wave = 0

        # Aktualizuj etykietę fali
        if hasattr(self, 'wave_label'):
            self.wave_label.setPlainText(f"Fala: {self.wave}")

        # Rozpocznij generowanie przeciwników w tej fali
        self.enemy_wave_timer.start(1000)  # Nowy przeciwnik co sekundę

    def clear_obstacles(self):
        """Usuwa wszystkie przeszkody ze sceny"""
        for item in self.items():
            if isinstance(item, (Castle, Forest, Mountain)):
                self.removeItem(item)

    def load_obstacles(self, obstacles):
        """Wczytuje przeszkody na scenę"""
        self.clear_obstacles()
        for obstacle in obstacles:
            try:
                obstacle_class = globals()[obstacle["type"]]
                obs = obstacle_class(obstacle["x"], obstacle["y"])
                self.addItem(obs)
            except Exception as e:
                print(f"Error loading obstacle: {e}")