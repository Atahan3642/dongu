from PyQt6.QtCore import QDate
from PyQt6.QtWidgets import (QComboBox, QDateEdit, QHBoxLayout, QLabel,
                             QLineEdit, QWidget)


def kucult(yazi):
    return yazi.replace("İ", "i").replace("I", "ı").lower()


class Filtre(QWidget):
    def __init__(self, degisince):
        super().__init__()

        self.arama = QLineEdit()
        self.arama.setPlaceholderText("Ara: açıklama...")

        self.tur = QComboBox()
        self.tur.addItems(["Tümü", "Kağıt / karton", "Plastik", "Cam",
                           "Metal", "Organik", "Diğer"])

        self.durum = QComboBox()
        self.durum.addItems(["Tümü", "Biriktiriliyor", "Teslim edildi",
                             "Geri dönüştürülemez"])

        self.baslangic = QDateEdit(QDate(2020, 1, 1))
        self.bitis = QDateEdit(QDate.currentDate())

        yerlesim = QHBoxLayout(self)
        yerlesim.addWidget(self.arama)
        yerlesim.addWidget(QLabel("Tür:"))
        yerlesim.addWidget(self.tur)
        yerlesim.addWidget(QLabel("Durum:"))
        yerlesim.addWidget(self.durum)
        yerlesim.addWidget(QLabel("Tarih:"))
        yerlesim.addWidget(self.baslangic)
        yerlesim.addWidget(self.bitis)

        self.arama.textChanged.connect(lambda: degisince())
        self.tur.currentTextChanged.connect(lambda: degisince())
        self.durum.currentTextChanged.connect(lambda: degisince())
        self.baslangic.dateChanged.connect(lambda: degisince())
        self.bitis.dateChanged.connect(lambda: degisince())

    def uyuyor_mu(self, tarih, tur, durum, aciklama):
        if self.tur.currentText() not in ("Tümü", tur):
            return False
        if self.durum.currentText() not in ("Tümü", durum):
            return False
        ilk = self.baslangic.date().toString("yyyy-MM-dd")
        son = self.bitis.date().toString("yyyy-MM-dd")
        if not ilk <= tarih <= son:
            return False
        return kucult(self.arama.text()) in kucult(aciklama or "")