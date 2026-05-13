import csv
import random
import threading
import time
from PySide6.QtCore import QObject, Signal

from framework.clock import Clock
from framework.event_list import EventList
from framework.distributions import Uniform, Negexp
from framework.arrival_process import ArrivalProcess
from model.customer import Customer, reset_customer_ids
from model.service_point import ServicePoint
from model.types import EventType, ServiceType


class EngineSignals(QObject):
    customer_arrived = Signal(object, int, int, int)
    queues_changed = Signal(int, int, int)
    finished = Signal(dict)
    time_changed = Signal(float)


class MyEngine(threading.Thread):
    def __init__(self, params: dict):
        super().__init__(daemon=True)
        self.params = params
        self.signals = EngineSignals()
        self.event_list = EventList()
        self.delay_ms = 50
        self.simulation_time = 100.0
        self.paused = False
        self.stopped = False
        self.pause_cond = threading.Condition()
        self.finished_customers = []
        self.rng = random.Random()
        self._build_model()

    def _value(self, name, default):
        try:
            value = float(self.params.get(name, default))
            return value if value >= 0 else default
        except Exception:
            return default

    def _uniform(self, min_name, max_name, dmin, dmax):
        minimum = self._value(min_name, dmin)
        maximum = self._value(max_name, dmax)
        if maximum < minimum:
            minimum, maximum = maximum, minimum
        return Uniform(minimum, maximum)

    def _build_model(self):
        self.service_points = {
            EventType.CASHIER: ServicePoint(self._uniform("cashier_min", "cashier_max", 2, 3), self.event_list, EventType.CASHIER),
            EventType.KIOSK: ServicePoint(self._uniform("kiosk_min", "kiosk_max", 1, 2), self.event_list, EventType.KIOSK),
            EventType.DRIVE_THRU: ServicePoint(self._uniform("drive_thru_min", "drive_thru_max", 2, 3), self.event_list, EventType.DRIVE_THRU),
            EventType.FOOD_PREP: ServicePoint(self._uniform("food_prep_min", "food_prep_max", 3, 5), self.event_list, EventType.FOOD_PREP),
            EventType.DRIVE_THRU_PREP: ServicePoint(self._uniform("drive_prep_min", "drive_prep_max", 3, 5), self.event_list, EventType.DRIVE_THRU_PREP),
            EventType.PICK_UP: ServicePoint(Uniform(0.5, 1), self.event_list, EventType.PICK_UP),
            EventType.DRIVE_THRU_PICK_UP: ServicePoint(Uniform(0.5, 1), self.event_list, EventType.DRIVE_THRU_PICK_UP),
            EventType.DEP: ServicePoint(Uniform(0, 0.0001), self.event_list, EventType.DEP),
        }
        self.arrival_reg = ArrivalProcess(Negexp(4), self.event_list, EventType.REG_CUSTOMER)
        self.arrival_drive = ArrivalProcess(Negexp(5), self.event_list, EventType.DRIVE_THRU_CUSTOMER)

    def set_simulation_time(self, value: float):
        self.simulation_time = max(0.0, float(value))

    def set_delay(self, value: int):
        self.delay_ms = max(1, int(value))

    def increase_speed(self):
        self.delay_ms = max(1, int(self.delay_ms * 0.9))

    def decrease_speed(self):
        self.delay_ms = max(1, int(self.delay_ms * 1.1) + 1)

    def pause_or_resume(self):
        with self.pause_cond:
            self.paused = not self.paused
            if not self.paused:
                self.pause_cond.notify_all()
        return self.paused

    def stop_simulation(self):
        self.stopped = True
        with self.pause_cond:
            self.paused = False
            self.pause_cond.notify_all()

    def _initialize(self):
        Clock.reset()
        reset_customer_ids()
        self.arrival_reg.generate_next_event()
        self.arrival_drive.generate_next_event()

    def _queue_sizes(self):
        return (
            self.service_points[EventType.CASHIER].size(),
            self.service_points[EventType.KIOSK].size(),
            self.service_points[EventType.DRIVE_THRU].size(),
        )

    def run(self):
        self._initialize()
        while not self.stopped and Clock.get() < self.simulation_time and self.event_list.has_events():
            with self.pause_cond:
                while self.paused:
                    self.pause_cond.wait()
            time.sleep(self.delay_ms / 1000.0)
            Clock.set(self.event_list.next_time())
            self.signals.time_changed.emit(Clock.get())
            while self.event_list.has_events() and self.event_list.next_time() == Clock.get():
                self._run_event(self.event_list.remove())
            self._try_c_events()
            self.signals.queues_changed.emit(*self._queue_sizes())
        self._write_results_and_finish()

    def _run_event(self, event):
        t = event.type
        if t == EventType.REG_CUSTOMER:
            kiosk_probability = 35.0 / 75.0
            eat_in = self.rng.random() < 0.40
            if self.rng.random() <= kiosk_probability:
                customer = Customer(eat_in, ServiceType.KIOSK)
                self.service_points[EventType.KIOSK].add_queue(customer)
            else:
                customer = Customer(eat_in, ServiceType.CASHIER)
                self.service_points[EventType.CASHIER].add_queue(customer)
            self.arrival_reg.generate_next_event()
            self.signals.customer_arrived.emit(customer, *self._queue_sizes())

        elif t == EventType.DRIVE_THRU_CUSTOMER:
            customer = Customer(False, ServiceType.DRIVE_THRU)
            self.service_points[EventType.DRIVE_THRU].add_queue(customer)
            self.arrival_drive.generate_next_event()
            self.signals.customer_arrived.emit(customer, *self._queue_sizes())

        elif t == EventType.CASHIER:
            customer = self.service_points[EventType.CASHIER].remove_queue()
            self.service_points[EventType.FOOD_PREP].add_queue(customer)

        elif t == EventType.KIOSK:
            customer = self.service_points[EventType.KIOSK].remove_queue()
            self.service_points[EventType.FOOD_PREP].add_queue(customer)

        elif t == EventType.DRIVE_THRU:
            customer = self.service_points[EventType.DRIVE_THRU].remove_queue()
            self.service_points[EventType.DRIVE_THRU_PREP].add_queue(customer)

        elif t == EventType.FOOD_PREP:
            customer = self.service_points[EventType.FOOD_PREP].remove_queue()
            self.service_points[EventType.PICK_UP].add_queue(customer)

        elif t == EventType.DRIVE_THRU_PREP:
            customer = self.service_points[EventType.DRIVE_THRU_PREP].remove_queue()
            self.service_points[EventType.DRIVE_THRU_PICK_UP].add_queue(customer)

        elif t == EventType.PICK_UP:
            customer = self.service_points[EventType.PICK_UP].remove_queue()
            if customer and customer.is_eat_in:
                eat_time = self._uniform("eat_in_min", "eat_in_max", 10, 20).sample()
                customer.removal_time = Clock.get() + eat_time
                self.finished_customers.append(customer)
            elif customer:
                self.service_points[EventType.DEP].add_queue(customer)

        elif t == EventType.DRIVE_THRU_PICK_UP:
            customer = self.service_points[EventType.DRIVE_THRU_PICK_UP].remove_queue()
            if customer:
                self.service_points[EventType.DEP].add_queue(customer)

        elif t == EventType.DEP:
            customer = self.service_points[EventType.DEP].remove_queue()
            if customer:
                customer.removal_time = Clock.get()
                self.finished_customers.append(customer)

    def _try_c_events(self):
        for service_point in self.service_points.values():
            if not service_point.reserved and service_point.is_on_queue():
                service_point.begin_service()

    def _write_results_and_finish(self):
        count = len(self.finished_customers)
        stays = [c.stay_time for c in self.finished_customers]
        min_stay = min(stays) if stays else 0
        max_stay = max(stays) if stays else 0
        avg_stay = sum(stays) / count if count else 0

        counts = {ServiceType.CASHIER: 0, ServiceType.KIOSK: 0, ServiceType.DRIVE_THRU: 0}
        sums = {ServiceType.CASHIER: 0.0, ServiceType.KIOSK: 0.0, ServiceType.DRIVE_THRU: 0.0}
        for c in self.finished_customers:
            counts[c.service_type] += 1
            sums[c.service_type] += c.stay_time

        avg_cashier = sums[ServiceType.CASHIER] / counts[ServiceType.CASHIER] if counts[ServiceType.CASHIER] else 0
        avg_kiosk = sums[ServiceType.KIOSK] / counts[ServiceType.KIOSK] if counts[ServiceType.KIOSK] else 0
        avg_drive = sums[ServiceType.DRIVE_THRU] / counts[ServiceType.DRIVE_THRU] if counts[ServiceType.DRIVE_THRU] else 0

        with open("simulation_results.csv", "w", newline="") as f:
            writer = csv.writer(f)
            writer.writerow(["CustomerID", "ArrivalTime", "RemovalTime", "StayTime", "ServiceType", "EatIn"])
            for c in self.finished_customers:
                writer.writerow([c.id, c.arrival_time, c.removal_time, c.stay_time, c.service_type.value, "Yes" if c.is_eat_in else "No"])
            writer.writerow([])
            writer.writerow(["NumCustomers", count])
            writer.writerow(["MinStayTime", min_stay])
            writer.writerow(["MaxStayTime", max_stay])
            writer.writerow(["AverageStayTime", avg_stay])
            writer.writerow(["CashierCustomers", counts[ServiceType.CASHIER]])
            writer.writerow(["KioskCustomers", counts[ServiceType.KIOSK]])
            writer.writerow(["DriveThruCustomers", counts[ServiceType.DRIVE_THRU]])
            writer.writerow(["AverageCashierStayTime", avg_cashier])
            writer.writerow(["AverageKioskStayTime", avg_kiosk])
            writer.writerow(["AverageDriveThruStayTime", avg_drive])

        self.signals.finished.emit({
            "end_time": Clock.get(),
            "total_customers": count,
            "min_stay": min_stay,
            "max_stay": max_stay,
            "avg_stay": avg_stay,
            "cashier_count": counts[ServiceType.CASHIER],
            "kiosk_count": counts[ServiceType.KIOSK],
            "drive_count": counts[ServiceType.DRIVE_THRU],
            "avg_cashier": avg_cashier,
            "avg_kiosk": avg_kiosk,
            "avg_drive": avg_drive,
        })
