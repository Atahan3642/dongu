from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import (QMessageBox, QPushButton, QTableWidget,
                             QTableWidgetItem, QVBoxLayout, QWidget)

from veritabani import VeritabaniYoneticisi


class KayitListesi(QWidget):
    def __init__(self):
        super().__init__()
        self.db = VeritabaniYoneticisi()

        self.tablo = QTableWidget()
        self.tablo.setColumnCount(7)
        self.tablo.setHorizontalHeaderLabels(
            ["", "Kayıt tarihi", "Atık türü", "Miktar (kg)",
             "Durum", "Teslim tarihi", "Açıklama"])
        self.tablo.setColumnWidth(0, 30)
        self.tablo.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)

        sil_butonu = QPushButton("Sil")
        sil_butonu.clicked.connect(self.sil)

        yerlesim = QVBoxLayout(self)
        yerlesim.addWidget(self.tablo)
        yerlesim.addWidget(sil_butonu)

        self.yenile()

    def yenile(self):
        kayitlar = self.db.kayitlari_getir()
        self.tablo.setRowCount(len(kayitlar))
        self.idler = []

        for satir, kayit in enumerate(kayitlar):
            kayit_id, tarih, tur, gram, durum, teslim, aciklama = kayit
            self.idler.append(kayit_id)

            kutucuk = QTableWidgetItem()
            kutucuk.setCheckState(Qt.CheckState.Unchecked)
            self.tablo.setItem(satir, 0, kutucuk)

            degerler = [tarih, tur, f"{gram / 1000:.3f}", durum,
                        teslim or "", aciklama]
            for sutun, deger in enumerate(degerler, start=1):
                self.tablo.setItem(satir, sutun, QTableWidgetItem(deger))

    def sil(self):
        secilenler = []
        for satir, kayit_id in enumerate(self.idler):
            if self.tablo.item(satir, 0).checkState() == Qt.CheckState.Checked:
                secilenler.append(kayit_id)

        if not secilenler:
            QMessageBox.warning(self, "Döngü", "Önce kutucuğu işaretleyin.")
            return

        cevap = QMessageBox.question(
            self, "Döngü", f"{len(secilenler)} kayıt silinsin mi?")
        if cevap == QMessageBox.StandardButton.Yes:
            for kayit_id in secilenler:
                self.db.kayit_sil(kayit_id)
            self.yenile()