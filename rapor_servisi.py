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
        return {"toplam": toplam, "oran": oran,
                "ayda_teslim": ayda_teslim,
                "hedef": self.db.hedef_getir(yil, ay)}