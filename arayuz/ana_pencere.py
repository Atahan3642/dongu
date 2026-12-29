from pathlib import Path

from PyQt6 import uic
from PyQt6.QtWidgets import QMainWindow

from arayuz.ana_panel import AnaPanel
from arayuz.kayit_formu import KayitFormu
from arayuz.kayit_listesi import KayitListesi
from arayuz.raporlar import Raporlar


class AnaPencere(QMainWindow):
    def __init__(self):
        super().__init__()
        uic.loadUi(Path(__file__).parent.parent.joinpath("ui", "ana_pencere.ui"), self)

        panel = AnaPanel()
        liste = KayitListesi()
        form = KayitFormu()
        raporlar = Raporlar()
        for sayfa in [panel, liste, form, raporlar]:
            self.sayfalar.addWidget(sayfa)

        self.menu.currentRowChanged.connect(self.sayfalar.setCurrentIndex)
        self.menu.currentRowChanged.connect(panel.yenile)
        self.menu.currentRowChanged.connect(liste.yenile)
        self.menu.currentRowChanged.connect(raporlar.yenile)

        def duzenlemeye_gec(kayit_id):
            form.duzenle(kayit_id)
            self.menu.setCurrentRow(2)

        liste.duzenle_istegi = duzenlemeye_gec
        form.bitince = lambda: self.menu.setCurrentRow(1)
        def yeni_kayit():
            form.temizle()
            self.menu.setCurrentRow(2)

        liste.yeni_istegi = yeni_kayit
        self.menu.setCurrentRow(0)

        def listeye_git(kayit_id):
            self.menu.setCurrentRow(1)
            liste.sec(kayit_id)

        panel.listeye_git = listeye_git