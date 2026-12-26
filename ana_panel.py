from PyQt6.QtCore import QDate, QLocale
from PyQt6.QtWidgets import (QDateEdit, QFrame, QHBoxLayout, QHeaderView,
                             QLabel, QProgressBar, QTableWidget,
                             QTableWidgetItem, QVBoxLayout, QWidget)

from rapor_servisi import RaporServisi
from veritabani import VeritabaniYoneticisi

KART_STILI = """
QFrame#kart { background: white; border: 1px solid #C5D5CC;
              border-radius: 8px; }
QFrame#kart QLabel { background: transparent; }
"""


class AnaPanel(QWidget):
    def __init__(self):
        super().__init__()
        self.db = VeritabaniYoneticisi()
        self.servis = RaporServisi(self.db)
        self.turkce = QLocale(QLocale.Language.Turkish,
                              QLocale.Country.Turkey)
        self.setStyleSheet(KART_STILI)

        self.donem = QLabel()
        self.donem.setStyleSheet("font-size: 20px; font-weight: bold;")
        self.ay = QDateEdit(QDate.currentDate())

        kartlar = QHBoxLayout()
        self.toplam = self.kart_ekle(kartlar, "Toplam atık")
        self.teslim = self.kart_ekle(kartlar, "Bu ay teslim edilen")
        self.oran = self.kart_ekle(kartlar, "Teslim oranı")

        self.hedef = QLabel()
        self.cubuk = QProgressBar()

        self.son_kayitlar = QTableWidget(0, 4)
        self.son_kayitlar.setHorizontalHeaderLabels(
            ["Tarih", "Atık türü", "Miktar", "Durum"])
        self.son_kayitlar.horizontalHeader().setSectionResizeMode(
            QHeaderView.ResizeMode.Stretch)
        self.son_kayitlar.setEditTriggers(
            QTableWidget.EditTrigger.NoEditTriggers)

        yerlesim = QVBoxLayout(self)
        yerlesim.addWidget(self.donem)
        yerlesim.addWidget(self.ay)
        yerlesim.addLayout(kartlar)
        yerlesim.addWidget(self.hedef)
        yerlesim.addWidget(self.cubuk)
        yerlesim.addWidget(QLabel("Son kayıtlar"))
        yerlesim.addWidget(self.son_kayitlar)

        self.ay.dateChanged.connect(lambda: self.yenile())
        self.yenile()

    def kart_ekle(self, satir, baslik):
        kart = QFrame(objectName="kart")
        ic = QVBoxLayout(kart)
        deger = QLabel()
        deger.setStyleSheet("font-size: 24px; font-weight: bold;")
        ic.addWidget(QLabel(baslik))
        ic.addWidget(deger)
        satir.addWidget(kart)
        return deger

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
            self.cubuk.setValue(min(int(yuzde), 100))
        else:
            self.hedef.setText("Hedef belirlenmedi")
            self.cubuk.setValue(0)

        kayitlar = self.db.kayitlari_getir()[:5]
        self.son_kayitlar.setRowCount(len(kayitlar))
        for satir, kayit in enumerate(kayitlar):
            _, gun, tur, gram, durum, _, _ = kayit
            degerler = [gun, tur, f"{gram / 1000:.3f} kg", durum]
            for sutun, deger in enumerate(degerler):
                self.son_kayitlar.setItem(satir, sutun,
                                          QTableWidgetItem(deger))