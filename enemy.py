from math import hypot
from PyQt5.QtWidgets import (
    QGraphicsRectItem, QGraphicsPixmapItem
)
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QBrush, QPixmap
import resources_rc

class Enemy(QGraphicsPixmapItem):
    def __init__(self, path, hp, speed, enemy_image, reward, x=None, y=None, current_point=None):
        enemy_pixmap = QPixmap(enemy_image).scaled(30, 30, Qt.KeepAspectRatio, Qt.SmoothTransformation)
        super().__init__(enemy_pixmap)
        self.path = path
        self.current_point = current_point if current_point is not None else 0

        if x is not None and y is not None:
            self.setPos(x, y)
        else:
            self.setPos(self.path[self.current_point])

        self.base_hp = hp
        self.hp = hp
        self.max_hp = hp
        self.base_speed = speed
        self.speed = speed
        self.base_reward = reward
        self.reward = reward

        self.health_bar = QGraphicsRectItem(0, -10, 30, 5, self)
        self.health_bar.setBrush(QBrush(Qt.red))
        self.update_health_bar()

    def update_health_bar(self):
        health_percentage = self.hp / self.max_hp
        self.health_bar.setRect(0, -10, 30 * health_percentage, 5)

    def move(self):
        print(f"Enemy at {self.pos()}, point {self.current_point}")  # Debug
        if self.current_point < len(self.path) - 1:
            print(f"Moving to {self.path[self.current_point + 1]}")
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
            self.scene().game_over()

    def take_damage(self, damage):
        print(f"Przeciwnik otrzymał obrażenia: {damage}")
        self.hp -= damage
        self.update_health_bar()
        if self.hp <= 0:
            print("Przeciwnik zniszczony.")
            self.scene().add_coins(self.reward)
            self.scene().removeItem(self)

    def is_dead(self):
        return self.hp <= 0


class BasicEnemy(Enemy):
    def __init__(self, path, x=None, y=None, current_point=None):
        super().__init__(path, hp=50, speed=1, enemy_image=":/images/enemy.png", reward=20, x=x, y=y, current_point=current_point)
        self.is_initialized = True

class FastEnemy(Enemy):
    def __init__(self, path, x=None, y=None, current_point=None):
        super().__init__(path, hp=30, speed=2, enemy_image=":/images/fast_enemy.png", reward=10, x=x, y=y, current_point=current_point)
        self.is_initialized = True

class TankEnemy(Enemy):
    def __init__(self, path, x=None, y=None, current_point=None):
        super().__init__(path, hp=100, speed=0.5, enemy_image=":/images/tank_enemy.png", reward=30,  x=x, y=y,current_point=current_point)
        self.is_initialized = True