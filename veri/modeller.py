class AtikKaydi:
    def __init__(self, tur, uygun, miktar_gram, kayit_tarihi,
                 durum, teslim_tarihi, aciklama):
        self.tur = tur
        self.uygun = uygun
        self.miktar_gram = miktar_gram
        self.kayit_tarihi = kayit_tarihi
        self.durum = durum
        self.teslim_tarihi = teslim_tarihi
        self.aciklama = aciklama

    def dogrula(self):
        if self.miktar_gram <= 0:
            raise ValueError("Miktar sıfırdan büyük olmalı.")

        if not self.uygun and self.durum != "Geri dönüştürülemez":
            raise ValueError("Bu tür için durum 'Geri dönüştürülemez' olmalı.")

        if self.durum == "Teslim edildi":
            if self.teslim_tarihi < self.kayit_tarihi:
                raise ValueError("Teslim tarihi kayıt tarihinden önce olamaz.")
        else:
            self.teslim_tarihi = None