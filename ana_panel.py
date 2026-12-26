from PyQt6.QtCore import QDate, QLocale
from PyQt6.QtWidgets import (QDateEdit, QLabel, QProgressBar,
                             QVBoxLayout, QWidget)

from rapor_servisi import RaporServisi
from veritabani import VeritabaniYoneticisi


class AnaPanel(QWidget):
    def __init__(self):
        super().__init__()
        self.servis = RaporServisi(VeritabaniYoneticisi())
        self.turkce = QLocale(QLocale.Language.Turkish,
                              QLocale.Country.Turkey)

        self.donem = QLabel()
        self.donem.setStyleSheet("font-size: 20px; font-weight: bold;")

        self.ay = QDateEdit(QDate.currentDate())
        self.ay.setDisplayFormat("dd.MM.yyyy")
        self.ay.setCalendarPopup(True)
        self.ay.calendarWidget().setLocale(self.turkce)

        self.toplam = QLabel()
        self.teslim = QLabel()
        self.oran = QLabel()
        self.hedef = QLabel()
        self.cubuk = QProgressBar()

        yerlesim = QVBoxLayout(self)
        for parca in [self.donem, self.ay, self.toplam, self.teslim,
                      self.oran, self.hedef, self.cubuk]:
            yerlesim.addWidget(parca)
        yerlesim.addStretch()

        self.ay.dateChanged.connect(lambda: self.yenile())
        self.yenile()

    def yenile(self):
        tarih = self.ay.date()
        self.donem.setText(
            "Dönem: " + self.turkce.toString(tarih, "MMMM yyyy"))
        ozet = self.servis.aylik_ozet(tarih.year(), tarih.month())

        self.toplam.setText(f"Toplam atık: {ozet['toplam'] / 1000:.2f} kg")
        self.teslim.setText(
            f"Bu ay teslim edilen: {ozet['ayda_teslim'] / 1000:.2f} kg")
        self.oran.setText(f"Teslim oranı: %{ozet['oran']:.0f}")

        if ozet["hedef"]:
            yuzde = ozet["ayda_teslim"] * 100 / ozet["hedef"]
            self.hedef.setText(
                f"Aylık hedef: {ozet['hedef'] / 1000:.2f} kg (%{yuzde:.0f})")
            self.cubuk.setValue(min(int(yuzde), 100))
        else:
            self.hedef.setText("Hedef belirlenmedi")
            self.cubuk.setValue(0)