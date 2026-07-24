import sys
import random
from math import hypot
from PyQt5.QtWidgets import (
    QApplication, QGraphicsScene, QGraphicsView, QGraphicsRectItem, QGraphicsPixmapItem,
    QHBoxLayout, QPushButton, QWidget, QVBoxLayout, QGraphicsEllipseItem, QGraphicsTextItem, QDialog, QLabel
)
from PyQt5.QtCore import Qt, QTimer, QPointF, QRectF
from PyQt5.QtGui import QBrush, QColor, QKeyEvent, QPixmap, QPen, QFont

# Zaimportuj zasoby
import resources  # Wygenerowany plik resources.py


class TowerSelectionPanel(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.selected_tower = "BasicTower"  # Domyślnie wybrana wieża

        # Przyciski do wyboru wież
        self.basic_tower_button = QPushButton("Basic Tower (cost: 50 money)")
        self.fast_tower_button = QPushButton("Fast Tower (cost: 75 money)")
        self.heavy_tower_button = QPushButton("Heavy Tower (cost: 100 money)")

        # Układ poziomy dla przycisków
        layout = QHBoxLayout()
        layout.addWidget(self.basic_tower_button)
        layout.addWidget(self.fast_tower_button)
        layout.addWidget(self.heavy_tower_button)
        self.setLayout(layout)

        # Połączenie przycisków z metodami wyboru wieży
        self.basic_tower_button.clicked.connect(self.select_basic_tower)
        self.fast_tower_button.clicked.connect(self.select_fast_tower)
        self.heavy_tower_button.clicked.connect(self.select_heavy_tower)

    def select_basic_tower(self):
        self.selected_tower = "BasicTower"

    def select_fast_tower(self):
        self.selected_tower = "FastTower"

    def select_heavy_tower(self):
        self.selected_tower = "HeavyTower"

class UpgradeDialog(QDialog):
    def __init__(self, tower, parent=None):
        super().__init__(parent)
        self.tower = tower
        self.setWindowTitle("Ulepsz wieżę")
        self.setModal(True)

        layout = QVBoxLayout()
        self.setLayout(layout)

        self.cost_label = QLabel(f"Koszt ulepszenia: {self.get_upgrade_cost()} monet")
        layout.addWidget(self.cost_label)

        self.upgrade_button = QPushButton("Ulepsz")
        self.upgrade_button.clicked.connect(self.upgrade_tower)
        layout.addWidget(self.upgrade_button)

    def get_upgrade_cost(self):
        return self.tower.level * 50  # Przykładowy koszt ulepszenia

    def upgrade_tower(self):
        cost = self.get_upgrade_cost()
        if self.tower.scene().coins >= cost:
            self.tower.scene().coins -= cost
            self.tower.scene().update_coins_display()
            self.tower.upgrade()
            self.close()
        else:
            self.cost_label.setText("Nie masz wystarczająco monet!")


class Tower(QGraphicsPixmapItem):
    def __init__(self, x, y, tower_image):
        # Sprawdź, czy grafika została poprawnie załadowana
        if not QPixmap(tower_image).isNull():
            tower_pixmap = QPixmap(tower_image).scaled(40, 40, Qt.KeepAspectRatio, Qt.SmoothTransformation)
            super().__init__(tower_pixmap)
        else:
            print(f"Błąd: Nie można załadować grafiki wieży: {tower_image}")
            super().__init__(QPixmap(40, 40))  # Domyślna pusta grafika

        self.setPos(x, y)
        self.level = 1
        self.range = 150
        self.damage = 10
        self.attack_speed = 1000
        self.target = None

        self.attack_timer = QTimer()
        self.attack_timer.timeout.connect(self.attack)
        self.attack_timer.start(self.attack_speed)

    def mousePressEvent(self, event):
        if event.button() == Qt.LeftButton:
            print("Kliknięto na wieżę")
            dialog = UpgradeDialog(self)
            dialog.exec_()

    def upgrade(self):
        self.level += 1
        self.range += 50
        self.damage += 10
        if self.level == 2:
            upgraded_pixmap = QPixmap(":/images/tower_upgraded.png").scaled(40, 40, Qt.KeepAspectRatio, Qt.SmoothTransformation)
            if not upgraded_pixmap.isNull():
                self.setPixmap(upgraded_pixmap)
            else:
                print("Błąd: Nie można załadować grafiki ulepszonej wieży")

    def attack(self):
        if not self.scene():
            print("Błąd: Wieża nie jest przypisana do sceny")
            return

        if self.target and self.target in self.scene().items():
            distance = hypot(self.x() - self.target.x(), self.y() - self.target.y())
            if distance <= self.range:
                self.target.take_damage(self.damage)
                if self.target.is_dead():
                    self.target = None
            else:
                self.target = None
        else:
            self.find_target()

    def find_target(self):
        if not self.scene():
            print("Błąd: Wieża nie jest przypisana do sceny")
            return

        closest_enemy = None
        closest_distance = self.range

        for enemy in self.scene().enemies:
            distance = hypot(self.x() - enemy.x(), self.y() - enemy.y())
            if distance <= closest_distance:
                closest_enemy = enemy
                closest_distance = distance

        if closest_enemy:
            self.target = closest_enemy


class BasicTower(Tower):
    def __init__(self, x, y):
        super().__init__(x, y, ":/images/tower.png")
        self.cost = 50  # Koszt wieży
        self.range = 150
        self.damage = 10
        self.attack_speed = 1000


class FastTower(Tower):
    def __init__(self, x, y):
        super().__init__(x, y, ":/images/fast_tower.png")
        self.cost = 75  # Koszt wieży
        self.range = 100
        self.damage = 5
        self.attack_speed = 500


class HeavyTower(Tower):
    def __init__(self, x, y):
        super().__init__(x, y, ":/images/heavy_tower.png")
        self.cost = 100  # Koszt wieży
        self.range = 200
        self.damage = 20
        self.attack_speed = 1500


class Enemy(QGraphicsPixmapItem):
    def __init__(self, path, hp, speed, enemy_image, reward):
        # Załaduj grafikę wroga i przeskaluj do 30x30 pikseli
        enemy_pixmap = QPixmap(enemy_image).scaled(30, 30, Qt.KeepAspectRatio, Qt.SmoothTransformation)
        super().__init__(enemy_pixmap)
        self.path = path
        self.current_point = 0
        self.setPos(self.path[self.current_point])
        self.hp = hp
        self.max_hp = hp
        self.speed = speed
        self.reward = reward

        # Pasek zdrowia
        self.health_bar = QGraphicsRectItem(0, -10, 30, 5, self)
        self.health_bar.setBrush(QBrush(Qt.red))
        self.update_health_bar()

    def update_health_bar(self):
        health_percentage = self.hp / self.max_hp
        self.health_bar.setRect(0, -10, 30 * health_percentage, 5)

    def move(self):
        if self.current_point < len(self.path) - 1:
            target_point = self.path[self.current_point + 1]
            direction = target_point - self.pos()
            distance = hypot(direction.x(), direction.y())

            if distance > self.speed:
                step = direction / distance * self.speed
                self.setPos(self.pos() + step)
            else:
                self.setPos(target_point)
                self.current_point += 1
        else:
            # Przeciwnik dotarł do końca ścieżki
            self.scene().game_over()

    def take_damage(self, damage):
        self.hp -= damage
        self.update_health_bar()
        if self.hp <= 0:
            self.scene().add_coins(self.reward)  # Przyznaj nagrodę za pokonanie przeciwnika
            self.scene().removeItem(self)

    def is_dead(self):
        return self.hp <= 0

class FastEnemy(Enemy):
    def __init__(self, path):
        super().__init__(path, hp=30, speed=2, enemy_image=":/images/fast_enemy.png", reward=10)      # Mniej zdrowia, ale szybszy


class TankEnemy(Enemy):
    def __init__(self, path):
        super().__init__(path, hp=100, speed=0.5, enemy_image=":/images/tank_enemy.png", reward=30)    # Dużo zdrowia, ale wolniejszy

class GameScene(QGraphicsScene):
    def __init__(self, tower_selection_panel):
        super().__init__()
        self.tower_selection_panel = tower_selection_panel
        self.coins = 100

        self.coins_label = QGraphicsTextItem()
        self.coins_label.setPlainText(f"Monety: {self.coins}")
        self.coins_label.setScale(2)
        self.coins_label.setDefaultTextColor(Qt.white)
        self.coins_label.setPos(10, 10)
        self.addItem(self.coins_label)

        self.setSceneRect(0, 0, 800, 600)
        self.setBackgroundBrush(QBrush(QPixmap(":/images/background.png")))

        self.cell_size = 40
        self.grid_width = int(self.sceneRect().width() / self.cell_size)
        self.grid_height = int(self.sceneRect().height() / self.cell_size)

        self.path = self.generate_random_path()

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
        self.spawn_enemies()

        self.timer = QTimer()
        self.timer.timeout.connect(self.move_enemies)
        self.timer.start(30)

    def generate_random_path(self):
        path = []
        start_x = 0
        start_y = random.randint(0, self.grid_height - 1) * self.cell_size
        path.append(QPointF(start_x, start_y))

        while start_x < self.sceneRect().width():
            start_x += self.cell_size
            start_y += random.choice([-self.cell_size, 0, self.cell_size])
            start_y = max(0, min(start_y, self.sceneRect().height() - self.cell_size))
            path.append(QPointF(start_x, start_y))

        return path

    def draw_path(self):
        path_brush = QBrush(QColor(139, 69, 19))
        for i in range(len(self.path) - 1):
            start = self.path[i]
            end = self.path[i + 1]

            if start.x() == end.x():
                rect_x = start.x() - self.cell_size / 2
                rect_y = min(start.y(), end.y())
                rect_width = self.cell_size
                rect_height = abs(end.y() - start.y())
            else:
                rect_x = min(start.x(), end.x())
                rect_y = start.y() - self.cell_size / 2
                rect_width = abs(end.x() - start.x())
                rect_height = self.cell_size

            path_item = QGraphicsRectItem(rect_x, rect_y, rect_width, rect_height)
            path_item.setBrush(path_brush)
            self.addItem(path_item)

    def move_enemies(self):
        for enemy in self.enemies[:]:
            enemy.move()
            if enemy.is_dead():
                self.enemies.remove(enemy)
                self.removeItem(enemy)

                for tower in self.towers:
                    if tower.target == enemy:
                        tower.target = None

    def spawn_enemies(self):
        enemy_types = [FastEnemy, TankEnemy]
        for _ in range(5):
            enemy_class = random.choice(enemy_types)
            enemy = enemy_class(self.path)
            self.addItem(enemy)
            self.enemies.append(enemy)

    def update_highlight(self):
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
        x = self.player_grid_x * self.cell_size
        y = self.player_grid_y * self.cell_size

        if self.is_position_valid(QPointF(x, y)):
            selected_tower = self.tower_selection_panel.selected_tower
            if selected_tower == "BasicTower":
                tower = BasicTower(x, y)
            elif selected_tower == "FastTower":
                tower = FastTower(x, y)
            elif selected_tower == "HeavyTower":
                tower = HeavyTower(x, y)
            else:
                tower = BasicTower(x, y)

            if self.coins >= tower.cost:
                self.coins -= tower.cost
                self.update_coins_display()
                self.addItem(tower)
                self.towers.append(tower)
                print(f"Postawiono wieżę na pozycji ({x}, {y})")
            else:
                print("Nie masz wystarczająco monet!")
        else:
            print("Nieprawidłowa pozycja na postawienie wieży")

    def is_position_valid(self, position):
        if not self.sceneRect().contains(position):
            return False

        for i in range(len(self.path) - 1):
            start = self.path[i]
            end = self.path[i + 1]

            if start.x() == end.x():
                rect_x = start.x() - self.cell_size / 2
                rect_y = min(start.y(), end.y())
                rect_width = self.cell_size
                rect_height = abs(end.y() - start.y())
            else:
                rect_x = min(start.x(), end.x())
                rect_y = start.y() - self.cell_size / 2
                rect_width = abs(end.x() - start.x())
                rect_height = self.cell_size

            path_rect = QRectF(rect_x, rect_y, rect_width, rect_height)
            tower_rect = QRectF(position.x(), position.y(), self.cell_size, self.cell_size)
            if path_rect.intersects(tower_rect):
                return False

        return True

    def add_coins(self, amount):
        self.coins += amount
        self.update_coins_display()

    def update_coins_display(self):
        self.coins_label.setPlainText(f"Monety: {self.coins}")

    def game_over(self):
        self.timer.stop()
        game_over_text = QGraphicsTextItem("Game over!")
        game_over_text.setDefaultTextColor(Qt.red)
        game_over_text.setFont(QFont("Arial", 40))
        game_over_text.setPos(250, 250)
        self.addItem(game_over_text)


class GameWindow(QGraphicsView):
    def __init__(self):
        super().__init__()
        self.tower_selection_panel = TowerSelectionPanel()
        self.scene = GameScene(self.tower_selection_panel)
        self.setScene(self.scene)
        self.setWindowTitle("Tower Defence")
        self.setFixedSize(800, 600)

        main_layout = QVBoxLayout()
        main_layout.addWidget(self)
        main_layout.addWidget(self.tower_selection_panel)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        self.main_widget = QWidget()
        self.main_widget.setLayout(main_layout)

if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = GameWindow()
    window.main_widget.show()
    sys.exit(app.exec_())