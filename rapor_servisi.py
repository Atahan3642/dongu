import csv


class RaporServisi:
    def __init__(self, db):
        self.db = db

    def aylik_ozet(self, yil, ay):
        donem = f"{yil}-{ay:02d}"
        toplam = 0
        teslim_olan = 0
        ayda_teslim = 0

        for kayit in self.db.kayitlari_getir():
            _, tarih, _, gram, durum, teslim_tarihi, _ = kayit

            if tarih.startswith(donem):
                toplam += gram
                if durum == "Teslim edildi":
                    teslim_olan += gram

            if teslim_tarihi and teslim_tarihi.startswith(donem):
                ayda_teslim += gram

        oran = teslim_olan * 100 / toplam if toplam else 0
        hedef = self.db.hedef_getir(yil, ay)
        ilerleme = ayda_teslim * 100 / hedef if hedef else 0
        return {"toplam": toplam, "oran": oran,
                "ayda_teslim": ayda_teslim,
                "hedef": hedef, "ilerleme": ilerleme}

    def csv_yaz(self, dosya_yolu, kayitlar):
        with open(dosya_yolu, "w", newline="", encoding="utf-8-sig") as dosya:
            yazici = csv.writer(dosya, delimiter=";")
            yazici.writerow(["Kayıt tarihi", "Atık türü", "Miktar (kg)",
                             "Durum", "Teslim tarihi", "Açıklama"])
            for kayit in kayitlar:
                _, tarih, tur, gram, durum, teslim, aciklama = kayit
                miktar = f"{gram / 1000:.3f}".replace(".", ",")
                yazici.writerow([tarih, tur, miktar, durum,
                                 teslim or "", aciklama])