import sys

from PyQt6.QtWidgets import QApplication

from ana_pencere import AnaPencere

uygulama = QApplication(sys.argv)
pencere = AnaPencere()
pencere.show()
sys.exit(uygulama.exec())