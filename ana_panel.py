from pathlib import Path

from PyQt6 import uic
from PyQt6.QtCore import QDate, QLocale
from PyQt6.QtWidgets import (QHeaderView, QTableWidget, QTableWidgetItem,
                             QWidget)

from rapor_servisi import RaporServisi
from veritabani import VeritabaniYoneticisi

KART_STILI = """
QGroupBox { background: white; border: 1px solid #C5D5CC;
            border-radius: 8px; padding-top: 26px; }
QGroupBox::title { subcontrol-origin: border; left: 10px; top: 8px; }
QGroupBox QLabel { background: transparent; font-size: 24px;
                   font-weight: bold; }
"""


class AnaPanel(QWidget):
    def __init__(self):
        super().__init__()
        uic.loadUi(Path(__file__).with_name("ana_panel.ui"), self)
        self.setStyleSheet(KART_STILI)

        self.db = VeritabaniYoneticisi()
        self.servis = RaporServisi(self.db)
        self.turkce = QLocale(QLocale.Language.Turkish,
                              QLocale.Country.Turkey)

        self.son_kayitlar.setColumnCount(4)
        self.son_kayitlar.setHorizontalHeaderLabels(
            ["Tarih", "Atık türü", "Miktar", "Durum"])
        self.son_kayitlar.horizontalHeader().setSectionResizeMode(
            QHeaderView.ResizeMode.Stretch)
        self.son_kayitlar.setEditTriggers(
            QTableWidget.EditTrigger.NoEditTriggers)

        self.ay.setDate(QDate.currentDate())
        self.ay.dateChanged.connect(lambda: self.yenile())
        self.yenile()

    def yenile(self):
        tarih = self.ay.date()
        self.donem.setText(
            "Dönem: " + self.turkce.toString(tarih, "MMMM yyyy"))
        ozet = self.servis.aylik_ozet(tarih.year(), tarih.month())

        self.toplam.setText(f"{ozet['toplam'] / 1000:.2f} kg")
        self.teslim.setText(f"{ozet['ayda_teslim'] / 1000:.2f} kg")
        self.oran.setText(f"%{ozet['oran']:.0f}")

        if ozet["hedef"]:
            yuzde = ozet["ayda_teslim"] * 100 / ozet["hedef"]
            self.hedef.setText(
                f"Aylık hedef: {ozet['hedef'] / 1000:.2f} kg (%{yuzde:.0f})")
            self.cubuk.setValue(min(round(yuzde), 100))
        else:
            self.hedef.setText("Hedef belirlenmedi")
            self.cubuk.setValue(0)

        kayitlar = self.db.son_degisenler()
        self.son_kayitlar.setRowCount(len(kayitlar))
        for satir, kayit in enumerate(kayitlar):
            _, gun, tur, gram, durum, _, _ = kayit
            degerler = [gun, tur, f"{gram / 1000:.3f} kg", durum]
            for sutun, deger in enumerate(degerler):
                self.son_kayitlar.setItem(satir, sutun,
                                          QTableWidgetItem(deger))