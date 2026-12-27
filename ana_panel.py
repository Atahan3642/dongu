from pathlib import Path

from PyQt6 import uic
from PyQt6.QtCore import QDate, QLocale
from PyQt6.QtWidgets import (QHeaderView, QTableWidget, QTableWidgetItem,
                             QWidget)

from rapor_servisi import RaporServisi
from veritabani import VeritabaniYoneticisi


class AnaPanel(QWidget):
    def __init__(self):
        super().__init__()
        uic.loadUi(Path(__file__).with_name("ana_panel.ui"), self)
        self.db = VeritabaniYoneticisi()
        self.servis = RaporServisi(self.db)
        self.turkce = QLocale(QLocale.Language.Turkish,
                              QLocale.Country.Turkey)
        self.listeye_git = None
        self.idler = []

        tablo = self.son_kayitlar
        tablo.setColumnCount(4)
        tablo.horizontalHeader().hide()
        tablo.verticalHeader().hide()
        tablo.horizontalHeader().setSectionResizeMode(
            QHeaderView.ResizeMode.Stretch)
        tablo.setShowGrid(False)
        tablo.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        tablo.setSelectionBehavior(
            QTableWidget.SelectionBehavior.SelectRows)
        tablo.cellClicked.connect(self.kayit_secildi)

        self.ay.setDate(QDate.currentDate())
        self.ay.dateChanged.connect(lambda: self.yenile())
        self.yenile()

    def kg(self, gram):
        return self.turkce.toString(gram / 1000, "f", 2) + " kg"

    def kayit_secildi(self, satir, sutun):
        if self.listeye_git:
            self.listeye_git(self.idler[satir])

    def yenile(self):
        tarih = self.ay.date()
        self.donem.setText(
            "Dönem: " + self.turkce.toString(tarih, "MMMM yyyy"))
        ozet = self.servis.aylik_ozet(tarih.year(), tarih.month())
        self.toplam.setText(self.kg(ozet["toplam"]))
        self.teslim.setText(self.kg(ozet["ayda_teslim"]))
        self.oran.setText(f"%{ozet['oran']:.0f}")

        if ozet["hedef"]:
            yuzde = ozet["ayda_teslim"] * 100 / ozet["hedef"]
            self.hedef.setText(
                f"Aylık hedef: {self.kg(ozet['hedef'])} teslimat "
                f"(%{yuzde:.0f})")
            self.cubuk.setValue(min(round(yuzde), 100))
        else:
            self.hedef.setText("Hedef belirlenmedi")
            self.cubuk.setValue(0)

        kayitlar = self.db.son_degisenler()
        self.idler = [kayit[0] for kayit in kayitlar]
        self.son_kayitlar.setRowCount(len(kayitlar))
        for satir, kayit in enumerate(kayitlar):
            _, gun, tur, gram, durum, _, _ = kayit
            gun = QDate.fromString(gun, "yyyy-MM-dd").toString("dd.MM.yyyy")
            for sutun, deger in enumerate([gun, tur, self.kg(gram), durum]):
                self.son_kayitlar.setItem(satir, sutun,
                                          QTableWidgetItem(deger))