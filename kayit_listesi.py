from pathlib import Path

from PyQt6 import uic
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QCursor
from PyQt6.QtWidgets import (QMenu, QMessageBox, QTableWidget,
                             QTableWidgetItem, QWidget)

from filtre import Filtre
from veritabani import VeritabaniYoneticisi


class KayitListesi(QWidget):
    def __init__(self):
        super().__init__()
        uic.loadUi(Path(__file__).with_name("kayit_listesi.ui"), self)

        self.db = VeritabaniYoneticisi()
        self.duzenle_istegi = None
        self.filtre = Filtre(self.yenile)
        self.layout().insertWidget(0, self.filtre)

        self.tabloyu_hazirla(self.tablo)
        self.tabloyu_hazirla(self.teslim_tablosu)

        self.tablo.cellClicked.connect(self.bekleyen_menusu)
        self.teslim_tablosu.cellClicked.connect(self.teslim_menusu)
        self.sil_butonu.clicked.connect(
            lambda: self.sil(self.tablo, self.idler))
        self.teslim_sil_butonu.clicked.connect(
            lambda: self.sil(self.teslim_tablosu, self.teslim_idler))
        self.duzenle_butonu.clicked.connect(self.duzenle)

        self.yenile()

    def tabloyu_hazirla(self, tablo):
        tablo.setColumnCount(7)
        tablo.setHorizontalHeaderLabels(
            ["", "Kayıt tarihi", "Atık türü", "Miktar (kg)",
             "Durum", "Teslim tarihi", "Açıklama"])
        tablo.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        baslik = tablo.horizontalHeader()
        baslik.setSectionResizeMode(baslik.ResizeMode.ResizeToContents)
        baslik.setStretchLastSection(True)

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
            if not self.filtre.uyuyor_mu(tarih, tur, durum, aciklama):
                continue
            degerler = [tarih, tur, f"{gram / 1000:.3f}", durum,
                        teslim or "", aciklama]
            if durum == "Teslim edildi":
                self.satir_ekle(self.teslim_tablosu, degerler)
                self.teslim_idler.append(kayit_id)
            else:
                self.satir_ekle(self.tablo, degerler)
                self.idler.append(kayit_id)

    def bekleyen_menusu(self, satir, sutun):
        if sutun != 4:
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

    def isaretliler(self, tablo, idler):
        return [kayit_id for satir, kayit_id in enumerate(idler)
                if tablo.item(satir, 0).checkState() == Qt.CheckState.Checked]

    def sil(self, tablo, idler):
        secilenler = self.isaretliler(tablo, idler)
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
        secilenler = (self.isaretliler(self.tablo, self.idler)
                      + self.isaretliler(self.teslim_tablosu,
                                         self.teslim_idler))
        if len(secilenler) != 1:
            QMessageBox.warning(self, "Döngü", "Tek bir kayıt işaretleyin.")
            return
        self.duzenle_istegi(secilenler[0])

    def sec(self, kayit_id):
        for tablo, idler in [(self.tablo, self.idler),
                             (self.teslim_tablosu, self.teslim_idler)]:
            if kayit_id in idler:
                tablo.selectRow(idler.index(kayit_id))