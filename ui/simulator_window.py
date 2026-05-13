from PySide6.QtWidgets import QWidget, QLabel, QLineEdit, QPushButton, QGridLayout, QHBoxLayout, QVBoxLayout, QMessageBox
from PySide6.QtCore import Qt
from model.engine import MyEngine
from ui.visualization import Visualization

class SimulatorWindow(QWidget):
    def __init__(self, params: dict):
        super().__init__()
        self.params = params
        self.engine = None
        self.setWindowTitle("Fast Food Simulator")
        self.visualization = Visualization()

        self.time_field = QLineEdit("100")
        self.delay_field = QLineEdit("50")
        self.current_time = QLabel("0.00")
        self.status = QLabel("Ready")

        self.start_button = QPushButton("Start")
        self.pause_button = QPushButton("Pause/Resume")
        self.speed_button = QPushButton("Speed up")
        self.slow_button = QPushButton("Slow down")
        self.stop_button = QPushButton("Stop")

        self.start_button.clicked.connect(self.start_simulation)
        self.pause_button.clicked.connect(self.pause_resume)
        self.speed_button.clicked.connect(self.speed_up)
        self.slow_button.clicked.connect(self.slow_down)
        self.stop_button.clicked.connect(self.stop_simulation)

        controls = QGridLayout()
        controls.addWidget(QLabel("Simulation Time:"), 0, 0)
        controls.addWidget(self.time_field, 1, 0)
        controls.addWidget(QLabel("Delay Time:"), 2, 0)
        controls.addWidget(self.delay_field, 3, 0)
        controls.addWidget(self.start_button, 4, 0)
        controls.addWidget(self.pause_button, 5, 0)
        controls.addWidget(self.speed_button, 6, 0)
        controls.addWidget(self.slow_button, 7, 0)
        controls.addWidget(self.stop_button, 8, 0)
        controls.addWidget(QLabel("Current Time:"), 9, 0)
        controls.addWidget(self.current_time, 10, 0)
        controls.addWidget(self.status, 11, 0)
        controls.setAlignment(Qt.AlignTop)

        left = QVBoxLayout()
        left.addLayout(controls)
        left.addStretch()
        root = QHBoxLayout(self)
        root.addLayout(left)
        root.addWidget(self.visualization)
        self.resize(850, 520)

    def start_simulation(self):
        try:
            simulation_time = float(self.time_field.text())
            delay = int(float(self.delay_field.text()))
        except Exception:
            QMessageBox.warning(self, "Invalid input", "Simulation time and delay must be numbers.")
            return
        self.visualization.clear_display()
        self.engine = MyEngine(self.params)
        self.engine.set_simulation_time(simulation_time)
        self.engine.set_delay(delay)
        self.engine.signals.customer_arrived.connect(self.visualization.new_customer)
        self.engine.signals.queues_changed.connect(self.visualization.update_queues)
        self.engine.signals.time_changed.connect(lambda t: self.current_time.setText(f"{t:.2f}"))
        self.engine.signals.finished.connect(self.show_results)
        self.status.setText("Running")
        self.start_button.setEnabled(False)
        self.engine.start()

    def pause_resume(self):
        if not self.engine:
            return
        paused = self.engine.pause_or_resume()
        self.status.setText("Paused" if paused else "Running")

    def speed_up(self):
        if self.engine:
            self.engine.increase_speed()
            self.delay_field.setText(str(self.engine.delay_ms))

    def slow_down(self):
        if self.engine:
            self.engine.decrease_speed()
            self.delay_field.setText(str(self.engine.delay_ms))

    def stop_simulation(self):
        if self.engine:
            self.engine.stop_simulation()
            self.status.setText("Stopping")

    def show_results(self, stats: dict):
        self.start_button.setEnabled(True)
        self.status.setText("Finished")
        text = (
            f"Simulation ended at time: {stats['end_time']:.2f}\n\n"
            f"Total Customers: {stats['total_customers']}\n\n"
            f"Stay Time Summary:\n"
            f"Minimum Stay Time: {stats['min_stay']:.2f}\n"
            f"Maximum Stay Time: {stats['max_stay']:.2f}\n"
            f"Average Stay Time: {stats['avg_stay']:.2f}\n\n"
            f"Service Point Stats:\n"
            f"Cashier Customers: {stats['cashier_count']}\n"
            f"Kiosk Customers: {stats['kiosk_count']}\n"
            f"Drive-Thru Customers: {stats['drive_count']}\n\n"
            f"Average Time at Each Point:\n"
            f"Cashier: {stats['avg_cashier']:.2f}\n"
            f"Kiosk: {stats['avg_kiosk']:.2f}\n"
            f"Drive-Thru: {stats['avg_drive']:.2f}\n\n"
            f"Saved to simulation_results.csv"
        )
        QMessageBox.information(self, "Simulation Results", text)
