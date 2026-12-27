from PyQt6.QtCore import Qt
from PyQt6.QtGui import QCursor
from PyQt6.QtWidgets import (QLabel, QMenu, QMessageBox, QPushButton,
                             QTableWidget, QTableWidgetItem, QVBoxLayout,
                             QWidget)

from veritabani import VeritabaniYoneticisi
from filtre import Filtre


class KayitListesi(QWidget):
    def __init__(self):
        super().__init__()
        self.db = VeritabaniYoneticisi()
        self.duzenle_istegi = None
        self.filtre = Filtre(self.yenile)

        self.tablo = self.tablo_olustur()
        self.tablo.cellClicked.connect(self.bekleyen_menusu)
        self.teslim_tablosu = self.tablo_olustur()
        self.teslim_tablosu.cellClicked.connect(self.teslim_menusu)

        sil_butonu = QPushButton("Sil")
        sil_butonu.clicked.connect(
            lambda: self.sil(self.tablo, self.idler))
        teslim_sil_butonu = QPushButton("Teslim Edilenlerden Sil")
        teslim_sil_butonu.clicked.connect(
            lambda: self.sil(self.teslim_tablosu, self.teslim_idler))

        yerlesim = QVBoxLayout(self)
        yerlesim.addWidget(self.filtre)
        yerlesim.addWidget(QLabel("Bekleyen Kayıtlar"))
        yerlesim.addWidget(self.tablo)
        yerlesim.addWidget(sil_butonu)
        yerlesim.addWidget(QLabel("Teslim Edilenler"))
        yerlesim.addWidget(self.teslim_tablosu)
        yerlesim.addWidget(teslim_sil_butonu)
        duzenle_butonu = QPushButton("Düzenle")
        duzenle_butonu.clicked.connect(self.duzenle)
        yerlesim.addWidget(duzenle_butonu)

        self.yenile()

    def tablo_olustur(self):
        tablo = QTableWidget()
        tablo.setColumnCount(7)
        tablo.setHorizontalHeaderLabels(
            ["", "Kayıt tarihi", "Atık türü", "Miktar (kg)",
             "Durum", "Teslim tarihi", "Açıklama"])
        tablo.setColumnWidth(0, 30)
        tablo.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        baslik = tablo.horizontalHeader()
        baslik.setSectionResizeMode(baslik.ResizeMode.ResizeToContents)
        baslik.setStretchLastSection(True)
        return tablo

    def satir_ekle(self, tablo, degerler):
        satir = tablo.rowCount()
        tablo.insertRow(satir)
        kutucuk = QTableWidgetItem()
        kutucuk.setCheckState(Qt.CheckState.Unchecked)
        tablo.setItem(satir, 0, kutucuk)
        for sutun, deger in enumerate(degerler, start=1):
            tablo.setItem(satir, sutun, QTableWidgetItem(deger))

    def yenile(self):
        self.tablo.setRowCount(0)
        self.teslim_tablosu.setRowCount(0)
        self.idler = []
        self.teslim_idler = []

        for kayit in self.db.kayitlari_getir():
            kayit_id, tarih, tur, gram, durum, teslim, aciklama = kayit
            degerler = [tarih, tur, f"{gram / 1000:.3f}", durum,
                        teslim or "", aciklama]
            if not self.filtre.uyuyor_mu(tarih, tur, durum, aciklama):
                continue

            if durum == "Teslim edildi":
                self.satir_ekle(self.teslim_tablosu, degerler)
                self.teslim_idler.append(kayit_id)
            else:
                self.satir_ekle(self.tablo, degerler)
                self.idler.append(kayit_id)

    def bekleyen_menusu(self, satir, sutun):
        if sutun != 4:  # yalnızca Durum sütunu
            return
        if self.tablo.item(satir, sutun).text() != "Biriktiriliyor":
            return

        menu = QMenu(self)
        menu.addAction("Teslim edildi")
        if menu.exec(QCursor.pos()):
            self.db.teslim_et(self.idler[satir])
            self.yenile()

    def teslim_menusu(self, satir, sutun):
        if sutun != 4:
            return

        menu = QMenu(self)
        menu.addAction("Biriktiriliyor")
        if menu.exec(QCursor.pos()):
            self.db.geri_al(self.teslim_idler[satir])
            self.yenile()

    def sil(self, tablo, idler):
        secilenler = []
        for satir, kayit_id in enumerate(idler):
            if tablo.item(satir, 0).checkState() == Qt.CheckState.Checked:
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

    def duzenle(self):
        secilenler = []
        for tablo, idler in [(self.tablo, self.idler),
                             (self.teslim_tablosu, self.teslim_idler)]:
            for satir, kayit_id in enumerate(idler):
                if tablo.item(satir, 0).checkState() == Qt.CheckState.Checked:
                    secilenler.append(kayit_id)

        if len(secilenler) != 1:
            QMessageBox.warning(self, "Döngü", "Tek bir kayıt işaretleyin.")
            return
        self.duzenle_istegi(secilenler[0])