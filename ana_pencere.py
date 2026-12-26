from PyQt6.QtWidgets import (QHBoxLayout, QLabel, QListWidget,
                             QMainWindow, QStackedWidget, QWidget)

from ana_panel import AnaPanel
from kayit_formu import KayitFormu
from kayit_listesi import KayitListesi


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
        panel = AnaPanel()
        sayfalar.addWidget(panel)
        liste = KayitListesi()
        sayfalar.addWidget(liste)
        sayfalar.addWidget(KayitFormu())
        sayfalar.addWidget(QLabel("Raporlar ve Hedef ekranı"))

        menu.currentRowChanged.connect(sayfalar.setCurrentIndex)
        menu.currentRowChanged.connect(panel.yenile)
        menu.currentRowChanged.connect(liste.yenile)
        menu.setCurrentRow(0)

        yerlesim = QHBoxLayout()
        yerlesim.addWidget(menu)
        yerlesim.addWidget(sayfalar)

        merkez = QWidget()
        merkez.setLayout(yerlesim)
        self.setCentralWidget(merkez)