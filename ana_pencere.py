from PyQt6.QtWidgets import (QHBoxLayout, QListWidget, QMainWindow,
                             QStackedWidget, QWidget)

from ana_panel import AnaPanel
from kayit_formu import KayitFormu
from kayit_listesi import KayitListesi
from raporlar import Raporlar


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
        form = KayitFormu()
        sayfalar.addWidget(form)
        raporlar = Raporlar()
        sayfalar.addWidget(raporlar)

        menu.currentRowChanged.connect(sayfalar.setCurrentIndex)
        menu.currentRowChanged.connect(panel.yenile)
        menu.currentRowChanged.connect(liste.yenile)
        menu.currentRowChanged.connect(raporlar.yenile)
        def duzenlemeye_gec(kayit_id):
            form.duzenle(kayit_id)
            menu.setCurrentRow(2)

        liste.duzenle_istegi = duzenlemeye_gec
        form.bitince = lambda: menu.setCurrentRow(1)
        menu.setCurrentRow(0)

        yerlesim = QHBoxLayout()
        yerlesim.addWidget(menu)
        yerlesim.addWidget(sayfalar)

        merkez = QWidget()
        merkez.setLayout(yerlesim)
        self.setCentralWidget(merkez)