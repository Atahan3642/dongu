from PyQt6.QtWidgets import (QTableWidget, QTableWidgetItem,
                             QVBoxLayout, QWidget)

from veritabani import VeritabaniYoneticisi


class KayitListesi(QWidget):
    def __init__(self):
        super().__init__()
        self.db = VeritabaniYoneticisi()

        self.tablo = QTableWidget()
        self.tablo.setColumnCount(6)
        self.tablo.setHorizontalHeaderLabels(
            ["Kayıt tarihi", "Atık türü", "Miktar (kg)",
             "Durum", "Teslim tarihi", "Açıklama"])

        yerlesim = QVBoxLayout(self)
        yerlesim.addWidget(self.tablo)

        self.yenile()

    def yenile(self):
        kayitlar = self.db.kayitlari_getir()
        self.tablo.setRowCount(len(kayitlar))

        for satir, kayit in enumerate(kayitlar):
            kayit_id, tarih, tur, gram, durum, teslim, aciklama = kayit
            degerler = [tarih, tur, f"{gram / 1000:.3f}", durum,
                        teslim or "", aciklama]
            for sutun, deger in enumerate(degerler):
                self.tablo.setItem(satir, sutun, QTableWidgetItem(deger))