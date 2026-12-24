from PyQt6.QtWidgets import (QHBoxLayout, QLabel, QListWidget,
                             QMainWindow, QStackedWidget, QWidget)

from kayit_formu import KayitFormu


class AnaPencere(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Döngü")
        self.resize(1000, 650)

        menu = QListWidget()
        menu.setFixedWidth(180)
        menu.addItems(["Ana Panel", "Atık Kayıtları",
                       "Kayıt Formu", "Raporlar ve Hedef"])

        sayfalar = QStackedWidget()
        sayfalar.addWidget(QLabel("Ana Panel ekranı"))
        sayfalar.addWidget(QLabel("Atık Kayıtları ekranı"))
        sayfalar.addWidget(KayitFormu())
        sayfalar.addWidget(QLabel("Raporlar ve Hedef ekranı"))

        menu.currentRowChanged.connect(sayfalar.setCurrentIndex)
        menu.setCurrentRow(0)

        yerlesim = QHBoxLayout()
        yerlesim.addWidget(menu)
        yerlesim.addWidget(sayfalar)

        merkez = QWidget()
        merkez.setLayout(yerlesim)
        self.setCentralWidget(merkez)