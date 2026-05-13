from PySide6.QtWidgets import QWidget, QLabel, QLineEdit, QPushButton, QGridLayout, QVBoxLayout, QMessageBox
from ui.simulator_window import SimulatorWindow

class ParameterWindow(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Fast Food Simulator - Input Parameters")
        self.fields = {}
        defaults = {
            "cashier_min": "1", "cashier_max": "3",
            "kiosk_min": "1", "kiosk_max": "2",
            "drive_thru_min": "2", "drive_thru_max": "4",
            "food_prep_min": "3", "food_prep_max": "6",
            "drive_prep_min": "2", "drive_prep_max": "5",
            "eat_in_min": "10", "eat_in_max": "20",
        }
        labels = [
            ("Cashier", "cashier_min", "cashier_max"),
            ("Kiosk", "kiosk_min", "kiosk_max"),
            ("Drive Thru", "drive_thru_min", "drive_thru_max"),
            ("Food Prep", "food_prep_min", "food_prep_max"),
            ("Drive Prep", "drive_prep_min", "drive_prep_max"),
            ("Eat In", "eat_in_min", "eat_in_max"),
        ]
        grid = QGridLayout()
        grid.addWidget(QLabel("Service Point"), 0, 0)
        grid.addWidget(QLabel("Min"), 0, 1)
        grid.addWidget(QLabel("Max"), 0, 2)
        for row, (label, min_key, max_key) in enumerate(labels, 1):
            grid.addWidget(QLabel(label), row, 0)
            self.fields[min_key] = QLineEdit(defaults[min_key])
            self.fields[max_key] = QLineEdit(defaults[max_key])
            grid.addWidget(self.fields[min_key], row, 1)
            grid.addWidget(self.fields[max_key], row, 2)
        button = QPushButton("Set Parameters")
        button.clicked.connect(self.open_simulator)
        layout = QVBoxLayout(self)
        title = QLabel("Fast Food Simulation Parameters")
        title.setStyleSheet("font-size: 18px; font-weight: bold;")
        layout.addWidget(title)
        layout.addLayout(grid)
        layout.addWidget(button)
        self.resize(520, 320)

    def open_simulator(self):
        params = {}
        try:
            for key, field in self.fields.items():
                params[key] = float(field.text())
            for base in ["cashier", "kiosk", "drive_thru", "food_prep", "drive_prep", "eat_in"]:
                if params[f"{base}_max"] < params[f"{base}_min"]:
                    raise ValueError(f"{base} max must be greater than or equal to min")
        except Exception as exc:
            QMessageBox.warning(self, "Invalid input", f"Please enter valid numbers.\n\n{exc}")
            return
        self.simulator = SimulatorWindow(params)
        self.simulator.show()
        self.close()
