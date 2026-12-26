from PyQt6.QtCore import QDate
from PyQt6.QtWidgets import (QComboBox, QDateEdit, QDoubleSpinBox,
                             QFormLayout, QLabel, QLineEdit, QMessageBox,
                             QPushButton, QWidget)

from modeller import AtikKaydi
from veritabani import VeritabaniYoneticisi


class KayitFormu(QWidget):
    def __init__(self):
        super().__init__()
        self.db = VeritabaniYoneticisi()
        self.kayit_id = None   # None ise yeni kayıt
        self.bitince = None    # düzenleme bitince çalışacak fonksiyon

        self.baslik = QLabel()
        self.tur = QComboBox()
        self.tur.addItems(["Kağıt / karton", "Plastik", "Cam",
                           "Metal", "Organik", "Diğer"])
        self.tur.setPlaceholderText("Tür seçin")
        self.miktar = QDoubleSpinBox()
        self.miktar.setDecimals(3)
        self.miktar.setMaximum(10000)
        self.miktar.setSuffix(" kg")
        self.kayit_tarihi = QDateEdit()
        self.kayit_tarihi.setMaximumDate(QDate.currentDate())
        self.durum = QComboBox()
        self.durum.addItems(["Biriktiriliyor", "Teslim edildi",
                             "Geri dönüştürülemez"])
        self.teslim_tarihi = QDateEdit()
        self.teslim_tarihi.setMaximumDate(QDate.currentDate())
        self.aciklama = QLineEdit()
        kaydet = QPushButton("Kaydet")
        vazgec = QPushButton("Vazgeç")

        form = QFormLayout(self)
        form.addRow(self.baslik)
        form.addRow("Atık türü:", self.tur)
        form.addRow("Miktar:", self.miktar)
        form.addRow("Kayıt tarihi:", self.kayit_tarihi)
        form.addRow("Durum:", self.durum)
        form.addRow("Teslim tarihi:", self.teslim_tarihi)
        form.addRow("Açıklama:", self.aciklama)
        form.addRow(kaydet)
        form.addRow(vazgec)

        self.durum.currentTextChanged.connect(self.durum_degisti)
        kaydet.clicked.connect(self.kaydet)
        vazgec.clicked.connect(self.vazgec)
        self.temizle()

    def durum_degisti(self, durum):
        self.teslim_tarihi.setEnabled(durum == "Teslim edildi")

    def temizle(self):
        self.kayit_id = None
        self.baslik.setText("Yeni kayıt")
        self.tur.setCurrentIndex(-1)
        self.miktar.setValue(0)
        self.kayit_tarihi.setDate(QDate.currentDate())
        self.durum.setCurrentIndex(0)
        self.teslim_tarihi.setDate(QDate.currentDate())
        self.teslim_tarihi.setEnabled(False)
        self.aciklama.clear()

    def duzenle(self, kayit_id):
        for kayit in self.db.kayitlari_getir():
            if kayit[0] == kayit_id:
                _, tarih, tur, gram, durum, teslim, aciklama = kayit
                self.kayit_id = kayit_id
                self.baslik.setText("Kayıt düzenleniyor")
                self.tur.setCurrentText(tur)
                self.miktar.setValue(gram / 1000)
                self.kayit_tarihi.setDate(
                    QDate.fromString(tarih, "yyyy-MM-dd"))
                self.durum.setCurrentText(durum)
                if teslim:
                    self.teslim_tarihi.setDate(
                        QDate.fromString(teslim, "yyyy-MM-dd"))
                self.aciklama.setText(aciklama or "")

    def kaydet(self):
        tur = self.tur.currentText()
        if not tur:
            QMessageBox.warning(self, "Döngü", "Atık türü seçin.")
            return
        kayit = AtikKaydi(
            tur,
            self.db.uygun_mu(tur),
            round(self.miktar.value() * 1000),
            self.kayit_tarihi.date().toString("yyyy-MM-dd"),
            self.durum.currentText(),
            self.teslim_tarihi.date().toString("yyyy-MM-dd"),
            self.aciklama.text())
        try:
            if self.kayit_id is None:
                self.db.kayit_ekle(kayit)
            else:
                self.db.kayit_guncelle(self.kayit_id, kayit)
        except ValueError as hata:
            QMessageBox.warning(self, "Döngü", str(hata))
            return

        QMessageBox.information(self, "Döngü", "Kayıt kaydedildi.")
        self.vazgec()

    def vazgec(self):
        duzenleme = self.kayit_id is not None
        self.temizle()
        if duzenleme and self.bitince:
            self.bitince()