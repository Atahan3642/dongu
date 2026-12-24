from PyQt6.QtCore import QDate
from PyQt6.QtWidgets import (QComboBox, QDateEdit, QDoubleSpinBox,
                             QFormLayout, QLineEdit, QPushButton, QWidget)


class KayitFormu(QWidget):
    def __init__(self):
        super().__init__()

        self.tur = QComboBox()
        self.tur.addItems(["Kağıt / karton", "Plastik", "Cam",
                           "Metal", "Organik", "Diğer"])

        self.miktar = QDoubleSpinBox()
        self.miktar.setDecimals(3)
        self.miktar.setMaximum(10000)
        self.miktar.setSuffix(" kg")

        self.kayit_tarihi = QDateEdit(QDate.currentDate())
        self.kayit_tarihi.setMaximumDate(QDate.currentDate())

        self.durum = QComboBox()
        self.durum.addItems(["Biriktiriliyor", "Teslim edildi",
                             "Geri dönüştürülemez"])

        self.teslim_tarihi = QDateEdit(QDate.currentDate())
        self.teslim_tarihi.setMaximumDate(QDate.currentDate())
        self.teslim_tarihi.setEnabled(False)

        self.aciklama = QLineEdit()
        kaydet = QPushButton("Kaydet")

        form = QFormLayout(self)
        form.addRow("Atık türü:", self.tur)
        form.addRow("Miktar:", self.miktar)
        form.addRow("Kayıt tarihi:", self.kayit_tarihi)
        form.addRow("Durum:", self.durum)
        form.addRow("Teslim tarihi:", self.teslim_tarihi)
        form.addRow("Açıklama:", self.aciklama)
        form.addRow(kaydet)

        self.durum.currentTextChanged.connect(self.durum_degisti)

    def durum_degisti(self, durum):
        self.teslim_tarihi.setEnabled(durum == "Teslim edildi")