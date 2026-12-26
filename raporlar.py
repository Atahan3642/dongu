from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg
from matplotlib.figure import Figure
from PyQt6.QtCore import QDate
from PyQt6.QtWidgets import (QDateEdit, QFileDialog, QInputDialog, QLabel,
                             QMessageBox, QPushButton, QVBoxLayout, QWidget)

from filtre import Filtre
from rapor_servisi import RaporServisi
from veritabani import VeritabaniYoneticisi


class Raporlar(QWidget):
    def __init__(self):
        super().__init__()
        self.db = VeritabaniYoneticisi()
        self.servis = RaporServisi(self.db)

        self.ay = QDateEdit(QDate.currentDate())
        self.hedef = QLabel()
        self.karsilastirma = QLabel()
        hedef_butonu = QPushButton("Hedefi Düzenle")
        self.sekil = Figure()
        self.grafik = FigureCanvasQTAgg(self.sekil)
        self.filtre = Filtre(lambda: None)
        csv_butonu = QPushButton("CSV Dışa Aktar")

        yerlesim = QVBoxLayout(self)
        yerlesim.addWidget(self.ay)
        yerlesim.addWidget(self.hedef)
        yerlesim.addWidget(hedef_butonu)
        yerlesim.addWidget(self.grafik, 1)
        yerlesim.addWidget(self.karsilastirma)
        yerlesim.addWidget(QLabel("CSV için filtre"))
        yerlesim.addWidget(self.filtre)
        yerlesim.addWidget(csv_butonu)

        hedef_butonu.clicked.connect(self.hedef_duzenle)
        csv_butonu.clicked.connect(self.csv_aktar)
        self.ay.dateChanged.connect(lambda: self.yenile())
        self.yenile()

    def csv_aktar(self):
        secilenler = []
        for kayit in self.db.kayitlari_getir():
            _, tarih, tur, _, durum, _, aciklama = kayit
            if self.filtre.uyuyor_mu(tarih, tur, durum, aciklama):
                secilenler.append(kayit)

        yol, _ = QFileDialog.getSaveFileName(
            self, "CSV Kaydet", "atik_kayitlari.csv", "CSV (*.csv)")
        if not yol:
            return

        try:
            self.servis.csv_yaz(yol, secilenler)
            QMessageBox.information(
                self, "Döngü", f"{len(secilenler)} kayıt aktarıldı.")
        except OSError:
            QMessageBox.warning(
                self, "Döngü",
                "Dosya yazılamadı. Dosya Excel'de açıksa kapatın.")

    def hedef_duzenle(self):
        tarih = self.ay.date()
        mevcut = self.db.hedef_getir(tarih.year(), tarih.month())
        kg, tamam = QInputDialog.getDouble(
            self, "Aylık Hedef", "Teslim hedefi (kg):",
            mevcut / 1000 if mevcut else 10, 0.001, 9999999, 3)
        if tamam:
            self.db.hedef_kaydet(tarih.year(), tarih.month(),
                                 round(kg * 1000))
            self.yenile()

    def yenile(self):
        tarih = self.ay.date()
        ozet = self.servis.aylik_ozet(tarih.year(), tarih.month())

        if ozet["hedef"]:
            yuzde = ozet["ayda_teslim"] * 100 / ozet["hedef"]
            self.hedef.setText(
                f"Hedef: {ozet['hedef'] / 1000:.2f} kg  |  "
                f"Gerçekleşen: {ozet['ayda_teslim'] / 1000:.2f} kg  |  "
                f"İlerleme: %{yuzde:.0f}")
        else:
            self.hedef.setText("Hedef belirlenmedi")

        onceki = tarih.addMonths(-1)
        eski = self.servis.aylik_ozet(onceki.year(), onceki.month())
        self.karsilastirma.setText(
            f"Önceki ay: {eski['toplam'] / 1000:.2f} kg toplam / "
            f"{eski['ayda_teslim'] / 1000:.2f} kg teslim\n"
            f"Seçili ay: {ozet['toplam'] / 1000:.2f} kg toplam / "
            f"{ozet['ayda_teslim'] / 1000:.2f} kg teslim")

        self.grafik_ciz(tarih.toString("yyyy-MM"))

    def grafik_ciz(self, donem):
        toplamlar = {"Kağıt / karton": 0, "Plastik": 0, "Cam": 0,
                     "Metal": 0, "Organik": 0, "Diğer": 0}
        for kayit in self.db.kayitlari_getir():
            _, gun, tur, gram, _, _, _ = kayit
            if gun.startswith(donem):
                toplamlar[tur] += gram / 1000

        self.sekil.clear()
        eksen = self.sekil.add_subplot()
        eksen.bar(list(toplamlar.keys()), list(toplamlar.values()),
                  color="#4A9068")
        eksen.set_title("Atık türlerine göre miktar (kg)")
        self.grafik.draw()