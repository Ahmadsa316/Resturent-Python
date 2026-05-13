import sys
from PySide6.QtWidgets import QApplication
from ui.parameter_window import ParameterWindow


def main():
    app = QApplication(sys.argv)
    window = ParameterWindow()
    window.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
