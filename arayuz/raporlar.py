from pathlib import Path

from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg
from matplotlib.figure import Figure
from PyQt6 import uic
from PyQt6.QtCore import QDate, QLocale
from PyQt6.QtWidgets import (QFileDialog, QInputDialog, QMessageBox,
                             QVBoxLayout, QWidget)

from veri.rapor_servisi import RaporServisi
from veri.veritabani import VeritabaniYoneticisi


class Raporlar(QWidget):
    def __init__(self):
        super().__init__()
        uic.loadUi(Path(__file__).parent.parent.joinpath("ui", "raporlar.ui"), self)
        self.db = VeritabaniYoneticisi()
        self.servis = RaporServisi(self.db)
        self.turkce = QLocale(QLocale.Language.Turkish,
                              QLocale.Country.Turkey)

        self.sekil = Figure(layout="tight")
        self.grafik = FigureCanvasQTAgg(self.sekil)
        QVBoxLayout(self.grafik_alani).addWidget(self.grafik)
        self.layout().setStretch(3, 1)

        self.hedef_butonu.clicked.connect(self.hedef_duzenle)
        self.csv_butonu.clicked.connect(self.csv_aktar)
        self.ay.dateChanged.connect(lambda: self.ay_degisti())
        self.ay.setDate(QDate.currentDate())
        self.ay_degisti()

    def kg(self, gram):
        return self.turkce.toString(gram / 1000, "f", 2) + " kg"

    def ay_degisti(self):
        t = self.ay.date()
        self.baslangic.setDate(QDate(t.year(), t.month(), 1))
        self.bitis.setDate(QDate(t.year(), t.month(), t.daysInMonth()))
        self.yenile()

    def csv_aktar(self):
        ilk = self.baslangic.date().toString("yyyy-MM-dd")
        son = self.bitis.date().toString("yyyy-MM-dd")
        secilenler = [
            k for k in self.db.kayitlari_getir()
            if ilk <= k[1] <= son
            and self.tur.currentText() in ("Tümü", k[2])
            and self.durum.currentText() in ("Tümü", k[4])]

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
        t = self.ay.date()
        mevcut = self.db.hedef_getir(t.year(), t.month())
        kg, tamam = QInputDialog.getDouble(
            self, "Aylık Hedef", "Teslim hedefi (kg):",
            mevcut / 1000 if mevcut else 10, 0.001, 9999999, 3)
        if tamam:
            self.db.hedef_kaydet(t.year(), t.month(), round(kg * 1000))
            self.yenile()

    def yenile(self):
        t = self.ay.date()
        ozet = self.servis.aylik_ozet(t.year(), t.month())
        if ozet["hedef"]:
            self.hedef.setText(f"Hedef: {self.kg(ozet['hedef'])}")
            self.ilerleme.setText(f"İlerleme: %{ozet['ilerleme']:.0f}")
        else:
            self.hedef.setText("Hedef belirlenmedi")
            self.ilerleme.setText("")
        self.gerceklesen.setText(
            f"Gerçekleşen: {self.kg(ozet['ayda_teslim'])}")

        satirlar = []
        for gun in [t.addMonths(-1), t]:
            o = self.servis.aylik_ozet(gun.year(), gun.month())
            ad = self.turkce.toString(gun, "MMMM")
            satirlar.append(f"{ad}: {self.kg(o['toplam'])} toplam / "
                            f"{self.kg(o['ayda_teslim'])} teslim")
        self.karsilastirma.setText("\n".join(satirlar))
        self.grafik_ciz(t.toString("yyyy-MM"))

    def grafik_ciz(self, donem):
        toplamlar = {"Kağıt": 0, "Plastik": 0, "Cam": 0,
                     "Metal": 0, "Organik": 0, "Diğer": 0}
        for kayit in self.db.kayitlari_getir():
            _, gun, tur, gram, _, _, _ = kayit
            if gun.startswith(donem):
                ad = "Kağıt" if tur == "Kağıt / karton" else tur
                toplamlar[ad] += gram / 1000

        self.sekil.clear()
        eksen = self.sekil.add_subplot()
        sutunlar = eksen.bar(list(toplamlar.keys()),
                             list(toplamlar.values()), color="#5A9870")
        eksen.bar_label(sutunlar, fmt="%.1f")
        eksen.set_title("Atık türlerine göre miktar (kg)")
        eksen.margins(y=0.15)
        self.grafik.draw()