from pathlib import Path

from PyQt6 import uic
from PyQt6.QtCore import QDate, Qt
from PyQt6.QtWidgets import (QMessageBox, QTableWidget, QTableWidgetItem, QWidget)

from arayuz.filtre import kucult
from veri.veritabani import VeritabaniYoneticisi


class KayitListesi(QWidget):
    def __init__(self):
        super().__init__()
        uic.loadUi(Path(__file__).parent.parent.joinpath("ui", "kayit_listesi.ui"), self)
        self.db = VeritabaniYoneticisi()
        self.duzenle_istegi = None
        self.yeni_istegi = None
        self.baslangic.setDate(QDate(2020, 1, 1))
        self.bitis.setDate(QDate.currentDate())

        for tablo in [self.tablo, self.teslim_tablosu]:
            self.tabloyu_hazirla(tablo)
            tablo.itemChanged.connect(lambda: self.sayaci_yaz())

        self.filtrele_butonu.clicked.connect(lambda: self.yenile())
        self.arama.returnPressed.connect(self.yenile)
        self.yeni_butonu.clicked.connect(lambda: self.yeni_istegi())
        self.duzenle_butonu.clicked.connect(self.duzenle)
        self.sil_butonu.clicked.connect(self.sil)
        self.teslim_butonu.clicked.connect(self.teslim_et)
        self.yenile()

    def tabloyu_hazirla(self, tablo):
        tablo.setColumnCount(7)
        tablo.setHorizontalHeaderLabels(
            ["", "Kayıt tarihi", "Atık türü", "Miktar",
             "Durum", "Teslim tarihi", "Açıklama"])
        tablo.verticalHeader().hide()
        tablo.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        baslik = tablo.horizontalHeader()
        baslik.setSectionResizeMode(baslik.ResizeMode.ResizeToContents)
        baslik.setStretchLastSection(True)

    def tarih_yaz(self, tarih):
        if not tarih:
            return ""
        return QDate.fromString(tarih, "yyyy-MM-dd").toString("dd.MM.yyyy")

    def uyuyor_mu(self, tarih, tur, durum, aciklama):
        ilk = self.baslangic.date().toString("yyyy-MM-dd")
        son = self.bitis.date().toString("yyyy-MM-dd")
        return (self.tur.currentText() in ("Tümü", tur)
                and self.durum.currentText() in ("Tümü", durum)
                and ilk <= tarih <= son
                and kucult(self.arama.text()) in kucult(aciklama or ""))

    def yenile(self):
        self.idler = []
        self.teslim_idler = []
        for tablo in [self.tablo, self.teslim_tablosu]:
            tablo.blockSignals(True)
            tablo.setRowCount(0)

        for kayit in self.db.kayitlari_getir():
            kayit_id, tarih, tur, gram, durum, teslim, aciklama = kayit
            if not self.uyuyor_mu(tarih, tur, durum, aciklama):
                continue
            if durum == "Teslim edildi":
                tablo, idler = self.teslim_tablosu, self.teslim_idler
            else:
                tablo, idler = self.tablo, self.idler

            satir = tablo.rowCount()
            tablo.insertRow(satir)
            kutucuk = QTableWidgetItem()
            kutucuk.setCheckState(Qt.CheckState.Unchecked)
            tablo.setItem(satir, 0, kutucuk)
            miktar = f"{gram / 1000:.2f} kg".replace(".", ",")
            degerler = [self.tarih_yaz(tarih), tur, miktar, durum,
                        self.tarih_yaz(teslim), aciklama]
            for sutun, deger in enumerate(degerler, start=1):
                tablo.setItem(satir, sutun, QTableWidgetItem(deger))
            idler.append(kayit_id)

        for tablo in [self.tablo, self.teslim_tablosu]:
            tablo.blockSignals(False)
        self.sayaci_yaz()

    def isaretliler(self):
        secilenler = []
        for tablo, idler in [(self.tablo, self.idler),
                             (self.teslim_tablosu, self.teslim_idler)]:
            for satir, kayit_id in enumerate(idler):
                if tablo.item(satir, 0).checkState() == Qt.CheckState.Checked:
                    secilenler.append(kayit_id)
        return secilenler

    def sayaci_yaz(self):
        toplam = len(self.idler) + len(self.teslim_idler)
        self.sayac.setText(f"Seçili kayıt: {len(self.isaretliler())}   |   "
                           f"Filtre sonucu: {toplam} kayıt")

    def secim_al(self):
        secilenler = self.isaretliler()
        if not secilenler:
            QMessageBox.warning(self, "Döngü", "Önce kutucuğu işaretleyin.")
        return secilenler

    def duzenle(self):
        secilenler = self.secim_al()
        if len(secilenler) == 1:
            self.duzenle_istegi(secilenler[0])
        elif secilenler:
            QMessageBox.warning(self, "Döngü", "Tek bir kayıt işaretleyin.")

    def sil(self):
        secilenler = self.secim_al()
        if not secilenler:
            return
        cevap = QMessageBox.question(
            self, "Döngü", f"{len(secilenler)} kayıt silinsin mi?")
        if cevap == QMessageBox.StandardButton.Yes:
            for kayit_id in secilenler:
                self.db.kayit_sil(kayit_id)
            self.yenile()

    def teslim_et(self):
        secilenler = self.secim_al()
        if not secilenler:
            return
        sayi = sum(self.db.teslim_et(kayit_id) for kayit_id in secilenler)
        QMessageBox.information(self, "Döngü", f"{sayi} kayıt teslim edildi.")
        self.yenile()

    def sec(self, kayit_id):
        for tablo, idler in [(self.tablo, self.idler),
                             (self.teslim_tablosu, self.teslim_idler)]:
            if kayit_id in idler:
                tablo.selectRow(idler.index(kayit_id))