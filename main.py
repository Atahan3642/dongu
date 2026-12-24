import sys

from PyQt6.QtWidgets import QApplication, QMainWindow

uygulama = QApplication(sys.argv)

pencere = QMainWindow()
pencere.setWindowTitle("Döngü")
pencere.resize(1000, 650)
pencere.show()

sys.exit(uygulama.exec())