import os
import random
from PySide6.QtCore import QTimer, QPointF
from PySide6.QtGui import QPixmap, QBrush, QPen, QColor
from PySide6.QtWidgets import QGraphicsScene, QGraphicsView, QGraphicsTextItem, QGraphicsPixmapItem, QGraphicsRectItem
from model.types import ServiceType

ROOT = os.path.dirname(os.path.dirname(__file__))
RES = os.path.join(ROOT, "resources")

class Visualization(QGraphicsView):
    def __init__(self):
        super().__init__()
        self.scene = QGraphicsScene(0, 0, 620, 460, self)
        self.setScene(self.scene)
        self.setMinimumSize(640, 480)
        self.customers = []
        self.queue_texts = {}
        self._draw_static_scene()

    def _pixmap(self, name, width=42, height=42):
        path = os.path.join(RES, name)
        pix = QPixmap(path)
        if pix.isNull():
            return None
        return pix.scaled(width, height)

    def _add_label(self, text, x, y):
        item = self.scene.addText(text)
        item.setPos(x, y)
        return item

    def _station(self, name, x, y, color):
        rect = self.scene.addRect(x, y, 115, 48, QPen(QColor("black")), QBrush(QColor(color)))
        label = self.scene.addText(name)
        label.setPos(x + 8, y + 12)
        return rect

    def _draw_static_scene(self):
        self.scene.clear()
        self.scene.setBackgroundBrush(QBrush(QColor("#f4f4f4")))
        self._station("Cashier", 40, 70, "#d7e9ff")
        self._station("Kiosk", 40, 165, "#e6dcff")
        self._station("Drive Thru", 40, 300, "#ffe0c2")
        self._station("Food Prep", 245, 110, "#dcffd9")
        self._station("Drive Prep", 245, 300, "#dcffd9")
        self._station("Pick Up", 455, 110, "#fff4ba")
        self._station("Drive Pick Up", 455, 300, "#fff4ba")
        self._add_label("Restaurant Simulation", 225, 20)
        self.queue_texts["cashier"] = self._add_label("Cashier Queue: 0", 40, 125)
        self.queue_texts["kiosk"] = self._add_label("Kiosk Queue: 0", 40, 220)
        self.queue_texts["drive"] = self._add_label("Drive Queue: 0", 40, 355)
        cashier = self._pixmap("cashier.png") or self._pixmap("driveThruCashier.png")
        chef = self._pixmap("chef.png")
        car = self._pixmap("Car.png", 55, 35)
        for pix, x, y in [(cashier, 165, 72), (cashier, 165, 302), (chef, 370, 112), (chef, 370, 302), (car, 15, 360)]:
            if pix:
                item = QGraphicsPixmapItem(pix)
                item.setPos(x, y)
                self.scene.addItem(item)

    def clear_display(self):
        self.customers.clear()
        self._draw_static_scene()

    def update_queues(self, cashier, kiosk, drive):
        self.queue_texts["cashier"].setPlainText(f"Cashier Queue: {cashier}")
        self.queue_texts["kiosk"].setPlainText(f"Kiosk Queue: {kiosk}")
        self.queue_texts["drive"].setPlainText(f"Drive Queue: {drive}")

    def new_customer(self, customer, cashier_q, kiosk_q, drive_q):
        self.update_queues(cashier_q, kiosk_q, drive_q)
        if customer.service_type == ServiceType.DRIVE_THRU:
            start = QPointF(0, 325 + random.randint(-10, 10))
            mid = QPointF(245, 325 + random.randint(-8, 8))
            end = QPointF(520, 325 + random.randint(-10, 10))
            color = "#f59e0b"
        elif customer.service_type == ServiceType.KIOSK:
            start = QPointF(0, 190 + random.randint(-10, 10))
            mid = QPointF(245, 135 + random.randint(-8, 8))
            end = QPointF(520, 135 + random.randint(-10, 10))
            color = "#7c3aed"
        else:
            start = QPointF(0, 95 + random.randint(-10, 10))
            mid = QPointF(245, 135 + random.randint(-8, 8))
            end = QPointF(520, 135 + random.randint(-10, 10))
            color = "#2563eb"
        ellipse = self.scene.addEllipse(0, 0, 18, 18, QPen(QColor("black")), QBrush(QColor(color)))
        ellipse.setPos(start)
        label = self.scene.addText(str(customer.id))
        label.setScale(0.7)
        label.setPos(start.x() + 2, start.y() - 2)
        self._animate_pair(ellipse, label, [start, mid, end])

    def _animate_pair(self, ellipse, label, points):
        state = {"step": 0, "t": 0.0}
        timer = QTimer(self)
        def tick():
            step = state["step"]
            if step >= len(points) - 1:
                timer.stop()
                self.scene.removeItem(ellipse)
                self.scene.removeItem(label)
                return
            a, b = points[step], points[step + 1]
            state["t"] += 0.04
            t = min(state["t"], 1.0)
            x = a.x() + (b.x() - a.x()) * t
            y = a.y() + (b.y() - a.y()) * t
            ellipse.setPos(x, y)
            label.setPos(x + 2, y - 2)
            if t >= 1.0:
                state["step"] += 1
                state["t"] = 0.0
        timer.timeout.connect(tick)
        timer.start(25)
        self.customers.append(timer)
