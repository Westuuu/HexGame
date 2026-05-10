import sys

from PyQt6.QtWidgets import QApplication

from ui.HexMainWindow import HexMainWindow


def run():
    app = QApplication(sys.argv)
    window = HexMainWindow()
    window.show()
    sys.exit(app.exec())


if __name__ == '__main__':
    run()
