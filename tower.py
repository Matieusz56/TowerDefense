from PyQt5.QtWidgets import (QGraphicsPixmapItem, QDialog,
                             QGraphicsSceneMouseEvent, QMessageBox)
from PyQt5.QtCore import (Qt, QTimer, QPointF, QRectF, pyqtSignal)
from PyQt5.QtGui import QPixmap, QColor
from upgrade_dialog import UpgradeDialog
from math import hypot
import sys

import resources


class Bullet(QGraphicsPixmapItem):
    def __init__(self, start_pos, end_pos, damage, parent=None):
        super().__init__(parent)
        self.setPixmap(QPixmap(":/images/bullet.png").scaled(10, 10))
        self.setPos(start_pos)
        self.end_pos = end_pos
        self.damage = damage
        self.target = None
        self._is_active = True
        self._move_timer = QTimer()
        self._move_timer.timeout.connect(self._move_step)
        self._step_size = 10
        self._current_pos = start_pos

    def start(self, target):
        if not self._is_active:
            return

        self.target = target
        direction = self.end_pos - self._current_pos
        distance = hypot(direction.x(), direction.y())
        steps = max(1, int(distance / self._step_size))
        self._step = direction / steps
        self._move_timer.start(20)

    def _move_step(self):
        if not self._is_active:
            return

        self._current_pos += self._step
        self.setPos(self._current_pos)

        if (self._current_pos - self.end_pos).manhattanLength() < self._step_size:
            self._hit_target()

    def _hit_target(self):
        self._move_timer.stop()
        try:
            if self.scene() and self.target and self.target in self.scene().items():
                self.target.take_damage(self.damage)
            if self.scene():
                self.scene().removeItem(self)
        except Exception as e:
            print(f"Error during bullet hit: {e}", file=sys.stderr)


class Tower(QGraphicsPixmapItem):
    def __init__(self, x, y, logger):
        super().__init__()
        self.setPos(x, y)
        self.level = 1
        self.target = None
        self.attack_timer = QTimer()
        self.attack_timer.timeout.connect(self.attack)
        self.attack_timer.start(self.attack_speed)
        self.active_bullets = set()
        self.logger = logger
        self.logger.log(f"Creating tower at ({x}, {y})")
        self.game_active = True  # Flaga aktywności gry

        # Inicjalizacja podstawowego wyglądu
        self.setPixmap(QPixmap(self.base_image).scaled(40, 40))

        # Flaga bezpieczeństwa
        self.is_initialized = True

    def attack(self):
        if not self.game_active or not hasattr(self, 'is_initialized') or not self.is_initialized:
            return

        try:
            if self.target and self.target in self.scene().items():
                distance = self.calculate_distance(self.target)
                if distance <= self.range:
                    self._fire_bullet()
                else:
                    self.target = None
            else:
                self.find_target()
        except Exception as e:
            print(f"Attack error: {e}", file=sys.stderr)
            self.logger.log(f"Attack error: {str(e)}", "error")

    def find_target(self):
        """Znajdź najbliższego przeciwnika w zasięgu"""
        if not hasattr(self.scene(), 'enemies'):
            return

        closest_enemy = None
        closest_distance = float('inf')

        for enemy in self.scene().enemies:
            try:
                distance = self.calculate_distance(enemy)
                if distance <= self.range and distance < closest_distance:
                    if not self.is_target_blocked(enemy):
                        closest_enemy = enemy
                        closest_distance = distance
            except Exception as e:
                print(f"Error checking enemy: {e}", file=sys.stderr)
                continue

        self.target = closest_enemy

    def _fire_bullet(self):
        bullet_start = QPointF(self.x() +5, self.y()+2)
        bullet_end = QPointF(self.target.x() + 15, self.target.y() + 15)

        bullet = Bullet(bullet_start, bullet_end, self.damage)
        self.scene().addItem(bullet)
        self.active_bullets.add(bullet)
        bullet.start(self.target)

        QTimer.singleShot(300, lambda: self._cleanup_bullet(bullet))

    def _cleanup_bullet(self, bullet):
        if bullet in self.active_bullets:
            self.active_bullets.remove(bullet)

    def calculate_distance(self, target):
        return hypot(self.x() - target.x(), self.y() - target.y())

    def is_target_blocked(self, enemy):
        tower_pos = QPointF(self.x(), self.y())
        enemy_pos = QPointF(enemy.x(), enemy.y())

        for item in self.scene().items():
            if isinstance(item, (Castle, Forest, Mountain)):
                obstacle_pos = QPointF(item.x(), item.y())
                if self.is_point_on_line(tower_pos, enemy_pos, obstacle_pos):
                    return True
        return False

    def mousePressEvent(self, event):
        if event.button() == Qt.LeftButton:
            self.show_upgrade_dialog()
            event.accept()
        else:
            super().mousePressEvent(event)

    def show_upgrade_dialog(self):
        view = self.scene().views()[0] if self.scene() and self.scene().views() else None
        cost = self.level * 50

        if self.scene().coins < cost:
            QMessageBox.information(view, "Błąd", "Nie masz wystarczająco monet!")
            return

        reply = QMessageBox.question(
            view, "Ulepszenie",
            f"Ulepszyć wieżę za {cost} monet?\n"
            f"Nowy poziom: {self.level + 1}\n"
            f"Zasięg: +50\nObrażenia: +10",
            QMessageBox.Yes | QMessageBox.No
        )

        if reply == QMessageBox.Yes:
            self.scene().coins -= cost
            self.upgrade()
            self.scene().update_coins_display()

    def upgrade(self):
        self.level += 1
        self.range += 50
        self.damage += 10

        # Usuwamy ogólną logikę ulepszania i przenosimy ją do konkretnych klas wież
        if self.level == 2:
            self.load_upgraded_appearance()

    def load_upgraded_appearance(self):
        """Ładuje wygląd odpowiedni do poziomu ulepszenia"""
        if self.level >= 2:
            self.setPixmap(QPixmap(self.upgraded_image).scaled(40, 40))

    def is_point_on_line(self, start, end, point):
        cross_product = (point.y() - start.y()) * (end.x() - start.x()) - \
                        (point.x() - start.x()) * (end.y() - start.y())
        if abs(cross_product) > 1e-12:
            return False

        dot_product = (point.x() - start.x()) * (end.x() - start.x()) + \
                      (point.y() - start.y()) * (end.y() - start.y())
        if dot_product < 0:
            return False

        squared_length = (end.x() - start.x()) ** 2 + (end.y() - start.y()) ** 2
        return dot_product <= squared_length


class Castle(QGraphicsPixmapItem):
    def __init__(self, x, y):
        super().__init__()
        self.setPixmap(QPixmap(":/images/castle.png").scaled(40, 40))
        self.setPos(x, y)
        self.blocking = True


class Forest(QGraphicsPixmapItem):
    def __init__(self, x, y):
        super().__init__()
        self.setPixmap(QPixmap(":/images/forest.png").scaled(40, 40))
        self.setPos(x, y)
        self.blocking = True


class Mountain(QGraphicsPixmapItem):
    def __init__(self, x, y):
        super().__init__()
        self.setPixmap(QPixmap(":/images/mountain.png").scaled(40, 40))
        self.setPos(x, y)
        self.blocking = True


class BasicTower(Tower):
    base_image = ":/images/tower.png"
    upgraded_image = ":/images/tower_upgraded.png"

    def __init__(self, x, y, logger):  # Dodaj parametr logger
        self.cost = 50
        self.range = 150
        self.damage = 10
        self.attack_speed = 1000
        super().__init__(x, y, logger)  # Przekaż logger do klasy bazowej

    def upgrade(self):
        super().upgrade()
        if self.level == 2:
            self.setPixmap(QPixmap(self.upgraded_image).scaled(40, 40))


class FastTower(Tower):
    base_image = ":/images/fast_tower.png"
    upgraded_image = ":/images/fast_tower_upgraded.png"

    def __init__(self, x, y, logger):  # Dodaj parametr logger
        self.cost = 75
        self.range = 100
        self.damage = 5
        self.attack_speed = 500
        super().__init__(x, y, logger)  # Przekaż logger do klasy bazowej

    def upgrade(self):
        super().upgrade()
        if self.level == 2:
            self.setPixmap(QPixmap(self.upgraded_image).scaled(40, 40))


class HeavyTower(Tower):
    base_image = ":/images/heavy_tower.png"
    upgraded_image = ":/images/heavy_tower_upgraded.png"

    def __init__(self, x, y, logger):  # Dodaj parametr logger
        self.cost = 100
        self.range = 200
        self.damage = 20
        self.attack_speed = 1500
        super().__init__(x, y, logger)  # Przekaż logger do klasy bazowej

    def upgrade(self):
        super().upgrade()
        if self.level == 2:
            self.setPixmap(QPixmap(self.upgraded_image).scaled(40, 40))