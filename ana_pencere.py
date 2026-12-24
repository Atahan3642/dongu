from PyQt6.QtWidgets import (QHBoxLayout, QLabel, QListWidget,
                             QMainWindow, QStackedWidget, QWidget)


class AnaPencere(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Döngü")
        self.resize(1000, 650)

        menu = QListWidget()
        menu.setFixedWidth(180)
        sayfalar = QStackedWidget()

        for ad in ["Ana Panel", "Atık Kayıtları", "Kayıt Formu", "Raporlar ve Hedef"]:
            menu.addItem(ad)
            sayfalar.addWidget(QLabel(ad + " ekranı"))

        menu.currentRowChanged.connect(sayfalar.setCurrentIndex)
        menu.setCurrentRow(0)

        yerlesim = QHBoxLayout()
        yerlesim.addWidget(menu)
        yerlesim.addWidget(sayfalar)

        merkez = QWidget()
        merkez.setLayout(yerlesim)
        self.setCentralWidget(merkez)